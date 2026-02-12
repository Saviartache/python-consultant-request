"""
Клиент API для consultant-so.ru.

Реализует контракт IApiClient. Принцип единственной ответственности:
модуль отвечает за HTTP-взаимодействие с внешним API.
"""

import json
import logging
import re
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from src.config.settings import Settings
from src.core.contracts import IApiClient

logger = logging.getLogger(__name__)


class ApiClient(IApiClient):
    """Реализация клиента API для работы с сайтом."""

    def __init__(self, session: requests.Session, settings: Settings) -> None:
        self._session = session
        self._settings = settings

    # ------------------------------------------------------------------
    # Публичный API (контракт IApiClient)
    # ------------------------------------------------------------------

    def search_by_inn(self, inn: str) -> Optional[Dict[str, Any]]:
        """Поиск контрагента по ИНН."""
        logger.info("Поиск по ИНН: %s", inn)

        try:
            url = f"{self._settings.base_url}/index.php?route=ct/ct/find"
            data = {"FindStr": inn}
            headers = self._ajax_headers(
                referer_path="/index.php?route=ct/ct&path=137"
            )

            response = self._session.post(url, data=data, headers=headers)
            logger.info("Статус ответа: %s", response.status_code)

            if response.status_code != 200:
                logger.error("Ошибка поиска: %s", response.status_code)
                return None

            try:
                result = response.json()
            except json.JSONDecodeError:
                logger.error("Ответ не является JSON")
                return None

            if result.get("errorFindStr"):
                logger.error("Ошибка поиска: %s", result.get("debug", ""))
                return None

            return result

        except Exception as exc:
            logger.error("Ошибка при поиске по ИНН: %s", exc)
            return None

    def send_full_report_to_email(self, inn: str) -> Optional[Dict[str, Any]]:
        """Отправить запрос на полный отчёт по email."""
        logger.info("Отправка полного отчёта для ИНН: %s", inn)

        try:
            url = f"{self._settings.base_url}/index.php?route=ct/ct/sendtock"
            data = {"FindStr": inn}
            headers = self._ajax_headers(
                referer_path="/index.php?route=ct/ct"
            )

            response = self._session.post(url, data=data, headers=headers)
            logger.info("Статус ответа: %s", response.status_code)

            if response.status_code != 200:
                logger.error("Ошибка отправки отчёта: %s", response.status_code)
                return None

            try:
                result = response.json()
                if "html" in result:
                    return {
                        "status": "accepted",
                        "message": "Запрос на полный отчёт принят",
                        "response": result,
                    }
                return result
            except json.JSONDecodeError:
                return {
                    "status": "accepted",
                    "message": "Запрос принят",
                    "response": response.text,
                }

        except Exception as exc:
            logger.error("Ошибка отправки полного отчёта: %s", exc)
            return None

    def get_contractor_page(self, url: str) -> Optional[str]:
        """Получить HTML-страницу контрагента."""
        try:
            full_url = self._ensure_absolute_url(url)
            logger.info("Получаем страницу контрагента: %s", full_url)

            response = self._session.get(full_url)
            if response.status_code == 200:
                return response.text

            logger.error("Ошибка получения страницы: %s", response.status_code)
            return None
        except Exception as exc:
            logger.error("Ошибка получения страницы контрагента: %s", exc)
            return None

    def get_page(self, url: str) -> Optional[str]:
        """Получить произвольную HTML-страницу."""
        try:
            full_url = self._ensure_absolute_url(url)
            logger.info("Получаем страницу: %s", full_url)

            response = self._session.get(full_url)
            response.raise_for_status()
            return response.text
        except Exception as exc:
            logger.error("Ошибка получения страницы %s: %s", url, exc)
            return None

    def extract_contractor_links(
        self, search_result: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Извлечь ссылки на контрагентов из результата поиска."""
        links: List[Dict[str, Any]] = []

        if not search_result or "html" not in search_result:
            return links

        try:
            soup = BeautifulSoup(search_result["html"], "html.parser")
            contractor_anchors = soup.find_all("a", href=True)

            logger.info("Найдено %d ссылок для анализа", len(contractor_anchors))

            for anchor in contractor_anchors:
                href = anchor.get("href", "")
                text = anchor.get_text(strip=True)

                if not any(
                    route in href
                    for route in ("route=ct/ip", "route=ct/contragent")
                ):
                    continue

                if "route=ct/fl" in href:
                    continue

                parent_text = ""
                if anchor.parent:
                    parent_text = anchor.parent.get_text(strip=True)

                link_info: Dict[str, Any] = {
                    "text": text,
                    "href": href,
                    "full_url": urljoin(self._settings.base_url, href),
                    "parent_text": parent_text[:200] if parent_text else "",
                    "type": self._determine_contractor_type(href),
                }

                inn_match = re.search(r"ИНН\s*(\d{10,12})", parent_text)
                ogrn_match = re.search(r"ОГРН\s*(\d{13,15})", parent_text)
                kpp_match = re.search(r"КПП\s*(\d{9})", parent_text)

                if inn_match:
                    link_info["inn"] = inn_match.group(1)
                if ogrn_match:
                    link_info["ogrn"] = ogrn_match.group(1)
                if kpp_match:
                    link_info["kpp"] = kpp_match.group(1)

                logger.info(
                    "Найдена ссылка: %s — %s", link_info["type"], text
                )
                links.append(link_info)

        except Exception as exc:
            logger.error("Ошибка извлечения ссылок: %s", exc)

        logger.info("Итого валидных ссылок на контрагентов: %d", len(links))
        return links

    # ------------------------------------------------------------------
    # Вспомогательные методы (приватные)
    # ------------------------------------------------------------------

    def _ajax_headers(self, referer_path: str) -> Dict[str, str]:
        """Сформировать заголовки для AJAX-запроса."""
        return {
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Content-Type": (
                "application/x-www-form-urlencoded; charset=UTF-8"
            ),
            "X-Requested-With": "XMLHttpRequest",
            "Origin": self._settings.base_url,
            "Referer": f"{self._settings.base_url}{referer_path}",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
        }

    def _ensure_absolute_url(self, url: str) -> str:
        """Преобразовать относительный URL в абсолютный."""
        if url.startswith("http"):
            return url
        return urljoin(self._settings.base_url, url)

    @staticmethod
    def _determine_contractor_type(href: str) -> str:
        """Определить тип контрагента по URL."""
        if "route=ct/ip" in href:
            return "Индивидуальный предприниматель"
        if "route=ct/contragent" in href:
            return "Юридическое лицо"
        return "Неизвестный тип"
