"""
Обработка HTML-контента для сохранения.

Принцип единственной ответственности (SRP): модуль отвечает за
преобразование «сырого» HTML в форматированные отчёты и сохранение
файлов на диск.
"""

import logging
from typing import Any, Dict, Optional

from bs4 import BeautifulSoup

from src.rendering.templates import HTMLTemplates

logger = logging.getLogger(__name__)


class ContentProcessor:
    """Обработчик HTML-контента: извлечение, форматирование, сохранение."""

    @staticmethod
    def extract_and_format(
        html_content: str, url: str, link_info: Dict[str, Any]
    ) -> str:
        """Извлечь секцию #content и обернуть в шаблон."""
        try:
            soup = BeautifulSoup(html_content, "html.parser")

            section = (
                soup.find(id="content")
                or soup.find("main")
                or soup.find("div", class_="content")
                or soup.find("div", class_="main")
                or soup.find("body")
            )

            content_html = str(section) if section else html_content
            return HTMLTemplates.create_contractor_page(
                content_html, url, link_info
            )

        except Exception as exc:
            logger.error("Ошибка форматирования HTML: %s", exc)
            return HTMLTemplates.create_fallback_page(
                html_content, url, link_info
            )

    @staticmethod
    def save_html(html_content: str, filepath: str) -> bool:
        """Сохранить HTML-контент в файл."""
        try:
            with open(filepath, "w", encoding="utf-8") as fh:
                fh.write(html_content)
            return True
        except Exception as exc:
            logger.error("Ошибка сохранения %s: %s", filepath, exc)
            return False

    @staticmethod
    def create_index_html(report: Dict[str, Any]) -> Optional[str]:
        """Создать HTML для индексной страницы."""
        try:
            return HTMLTemplates.create_index_page(report)
        except Exception as exc:
            logger.error("Ошибка создания индексного HTML: %s", exc)
            return None

    @staticmethod
    def create_master_index_html(
        all_reports: Dict[str, Any],
    ) -> Optional[str]:
        """Создать HTML для общего индекса."""
        try:
            return HTMLTemplates.create_master_index_page(all_reports)
        except Exception as exc:
            logger.error("Ошибка создания общего индекса: %s", exc)
            return None
