"""
Сервис аутентификации на consultant-so.ru.

Реализует контракт IAuthService. Принцип единственной ответственности:
модуль отвечает исключительно за процесс аутентификации и управление
cookies-сессиями.
"""

import logging
import pickle
from typing import Optional

import requests
from requests_toolbelt.multipart.encoder import MultipartEncoder

from src.config.settings import Settings
from src.core.contracts import IAuthService

logger = logging.getLogger(__name__)


class AuthService(IAuthService):
    """Реализация сервиса аутентификации."""

    def __init__(self, session: requests.Session, settings: Settings) -> None:
        self._session = session
        self._settings = settings

    def login(self, email: str, password: str) -> bool:
        """Выполнить авторизацию на сайте."""
        try:
            login_page_url = (
                f"{self._settings.base_url}/index.php?route=account/login"
            )
            logger.info("Получаем страницу логина...")
            response = self._session.get(login_page_url)

            if response.status_code != 200:
                logger.error(
                    "Не удалось получить страницу логина: %s",
                    response.status_code,
                )
                return False

            multipart_data = MultipartEncoder(
                fields={
                    "email": email,
                    "password": password,
                    "redirect": (
                        f"{self._settings.base_url}"
                        "/index.php?route=account/logout"
                    ),
                }
            )

            headers = {
                "Content-Type": multipart_data.content_type,
                "Origin": self._settings.base_url,
                "Referer": login_page_url,
            }

            logger.info("Отправляем запрос авторизации...")
            response = self._session.post(
                self._settings.login_url,
                data=multipart_data,
                headers=headers,
                allow_redirects=False,
            )

            logger.info("Статус ответа: %s", response.status_code)

            if response.status_code == 302:
                location = response.headers.get("Location", "")
                if "common/home" in location:
                    logger.info("Успешная авторизация, переходим на главную...")
                    home_response = self._session.get(location)
                    if home_response.status_code == 200:
                        logger.info("Успешно вошли в систему")
                        return True
                    logger.error(
                        "Ошибка при переходе на главную: %s",
                        home_response.status_code,
                    )
                    return False
                logger.error("Неожиданный редирект после логина")
                return False

            logger.error(
                "Неожиданный статус при авторизации: %s", response.status_code
            )
            return False

        except Exception as exc:
            logger.error("Ошибка при авторизации: %s", exc)
            return False

    def is_logged_in(self) -> bool:
        """Проверить, авторизован ли пользователь."""
        try:
            url = f"{self._settings.base_url}/index.php?route=common/home"
            response = self._session.get(url)
            return (
                response.status_code == 200
                and "logout" in response.text.lower()
            )
        except Exception:
            return False

    def save_session(self, filepath: str) -> bool:
        """Сохранить cookies сессии в файл."""
        try:
            with open(filepath, "wb") as fh:
                pickle.dump(self._session.cookies, fh)
            logger.info("Cookies сохранены в %s", filepath)
            return True
        except Exception as exc:
            logger.error("Ошибка сохранения cookies: %s", exc)
            return False

    def restore_session(self, filepath: str) -> bool:
        """Восстановить cookies сессии из файла."""
        try:
            with open(filepath, "rb") as fh:
                cookies = pickle.load(fh)  # noqa: S301
                self._session.cookies.update(cookies)
            logger.info("Cookies загружены из %s", filepath)
            return True
        except Exception as exc:
            logger.error("Ошибка загрузки cookies: %s", exc)
            return False
