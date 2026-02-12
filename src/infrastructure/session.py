"""
Фабрика HTTP-сессий.

Принцип единственной ответственности (SRP): модуль отвечает только
за создание и конфигурацию HTTP-сессии.
"""

import logging

import requests
import urllib3

from src.config.settings import Settings

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)


class SessionFactory:
    """Фабрика для создания настроенных HTTP-сессий."""

    @staticmethod
    def create(settings: Settings) -> requests.Session:
        """
        Создать и настроить HTTP-сессию в соответствии с конфигурацией.

        Args:
            settings: объект конфигурации приложения.

        Returns:
            Настроенный экземпляр requests.Session.
        """
        session = requests.Session()
        session.verify = False

        session.headers.update(
            {
                "User-Agent": settings.user_agent,
                "Accept": (
                    "text/html,application/xhtml+xml,"
                    "application/xml;q=0.9,*/*;q=0.8"
                ),
                "Accept-Language": "en-US,en;q=0.9",
                "Accept-Encoding": "gzip, deflate, br",
                "Sec-Fetch-Site": "same-origin",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Dest": "document",
            }
        )

        session.cookies.set("currency", "RUB")
        session.cookies.set("language", "ru-ru")
        session.timeout = settings.request_timeout  # type: ignore[assignment]

        logger.debug("HTTP-сессия создана и настроена")
        return session
