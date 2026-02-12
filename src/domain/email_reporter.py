"""
Отправка отчётов по email.

Реализует контракт IEmailReporter. Принцип единственной ответственности:
модуль отвечает за логику отправки отчётов через API сервиса.
"""

import logging
import time
from typing import Any, Dict, List

from src.config.settings import Settings
from src.core.contracts import IApiClient, IEmailReporter

logger = logging.getLogger(__name__)


class EmailReporter(IEmailReporter):
    """Сервис отправки полных отчётов на email."""

    def __init__(
        self, api_client: IApiClient, settings: Settings
    ) -> None:
        self._api = api_client
        self._settings = settings

    def send_report(self, inn: str) -> Dict[str, Any]:
        """Отправить отчёт по одному ИНН."""
        logger.info("Отправка полного отчёта для ИНН: %s", inn)

        result = self._api.send_full_report_to_email(inn)

        if result and result.get("status") in ("sent", "accepted"):
            logger.info("Запрос для ИНН %s принят", inn)
            return {"inn": inn, "status": "sent", "result": result}

        logger.error("Ошибка отправки для ИНН %s", inn)
        return {"inn": inn, "status": "error", "result": result}

    def send_reports_batch(
        self, inn_list: List[str]
    ) -> List[Dict[str, Any]]:
        """Отправить отчёты по списку ИНН."""
        logger.info("Отправка отчётов для %d ИНН", len(inn_list))

        results: List[Dict[str, Any]] = []
        for inn in inn_list:
            results.append(self.send_report(inn))
            time.sleep(self._settings.request_delay)

        return results
