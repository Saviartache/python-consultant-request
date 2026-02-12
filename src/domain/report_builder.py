"""
Построение HTML-отчётов по контрагентам.

Реализует контракт IReportBuilder. Принцип единственной ответственности:
модуль координирует создание HTML-отчётов, делегируя рендеринг
и извлечение данных соответствующим модулям.
"""

import logging
import os
import time
from typing import Any, Dict, List

from src.config.settings import Settings
from src.core.contracts import IApiClient, IDataExtractor, IReportBuilder
from src.rendering.content_processor import ContentProcessor
from src.utils import get_current_datetime, create_safe_filename

logger = logging.getLogger(__name__)


class ReportBuilder(IReportBuilder):
    """Построитель HTML-отчётов."""

    def __init__(
        self,
        api_client: IApiClient,
        data_extractor: IDataExtractor,
        settings: Settings,
    ) -> None:
        self._api = api_client
        self._extractor = data_extractor
        self._settings = settings

    # ------------------------------------------------------------------
    # Публичный API (контракт IReportBuilder)
    # ------------------------------------------------------------------

    def create_html_report(
        self, inn: str, save_pages: bool = True
    ) -> Dict[str, Any]:
        """Создать HTML-отчёт для одного ИНН."""
        logger.info("Создание HTML-отчёта для ИНН: %s", inn)

        report: Dict[str, Any] = {
            "search_inn": inn,
            "search_date": get_current_datetime(),
            "found_contractors": [],
            "saved_pages": [],
            "summary": {"total_found": 0, "pages_saved": 0, "errors": 0},
        }

        try:
            search_result = self._api.search_by_inn(inn)
            if not search_result:
                report["error"] = "Поиск не дал результатов"
                return report

            processed = self._extractor.process_search_result(
                search_result, inn
            )
            report["search_result"] = processed

            if not processed.get("contractor_links"):
                report["error"] = "Не найдены ссылки на контрагентов"
                return report

            report["summary"]["total_found"] = len(
                processed["contractor_links"]
            )

            html_folder = (
                f"{self._settings.reports_dir}/html_pages_{inn}_"
                f"{get_current_datetime().replace(':', '-').replace(' ', '_')}"
            )
            if save_pages:
                os.makedirs(html_folder, exist_ok=True)

            self._process_contractors(
                processed["contractor_links"],
                report,
                html_folder,
                save_pages,
            )

            if save_pages and report["saved_pages"]:
                index_file = f"{html_folder}/index.html"
                content = ContentProcessor.create_index_html(report)
                if content and ContentProcessor.save_html(content, index_file):
                    report["index_file"] = index_file

        except Exception as exc:
            logger.error("Ошибка создания HTML-отчёта: %s", exc)
            report["error"] = str(exc)

        return report

    def create_html_reports_batch(
        self, inn_list: List[str], save_pages: bool = True
    ) -> Dict[str, Any]:
        """Создать HTML-отчёты для списка ИНН."""
        logger.info("Создание HTML-отчётов для %d ИНН", len(inn_list))

        all_reports: Dict[str, Any] = {
            "search_date": get_current_datetime(),
            "total_inn_searched": len(inn_list),
            "reports_by_inn": {},
            "global_summary": {
                "total_contractors_found": 0,
                "total_pages_saved": 0,
                "total_errors": 0,
            },
        }

        for i, inn in enumerate(inn_list):
            logger.info("ИНН %d/%d: %s", i + 1, len(inn_list), inn)
            report = self.create_html_report(inn, save_pages)
            all_reports["reports_by_inn"][inn] = report

            summary = report.get("summary", {})
            gs = all_reports["global_summary"]
            gs["total_contractors_found"] += summary.get("total_found", 0)
            gs["total_pages_saved"] += summary.get("pages_saved", 0)
            gs["total_errors"] += summary.get("errors", 0)

        if save_pages:
            master_path = (
                f"{self._settings.reports_dir}/master_index_"
                f"{get_current_datetime().replace(':', '-').replace(' ', '_')}.html"
            )
            content = ContentProcessor.create_master_index_html(all_reports)
            if content and ContentProcessor.save_html(content, master_path):
                all_reports["master_index"] = master_path

        return all_reports

    # ------------------------------------------------------------------
    # Приватные методы
    # ------------------------------------------------------------------

    def _process_contractors(
        self,
        links: List[Dict[str, Any]],
        report: Dict[str, Any],
        html_folder: str,
        save_pages: bool,
    ) -> None:
        """Обработать список контрагентов и сохранить их страницы."""
        for i, link_info in enumerate(links):
            name = link_info.get("text", f"contractor_{i + 1}")
            logger.info(
                "Страница %d/%d: %s", i + 1, len(links), name
            )

            try:
                url = link_info["full_url"]
                html = self._api.get_contractor_page(url)

                if html:
                    info: Dict[str, Any] = {
                        "index": i + 1,
                        "search_info": link_info,
                        "url": url,
                        "status": "success",
                    }

                    if save_pages:
                        safe = create_safe_filename(name)
                        path = f"{html_folder}/{i + 1}_{safe}.html"
                        formatted = ContentProcessor.extract_and_format(
                            html, url, link_info
                        )
                        if ContentProcessor.save_html(formatted, path):
                            info["html_file"] = path
                            info["file_size"] = len(html.encode("utf-8"))
                            report["summary"]["pages_saved"] += 1
                        else:
                            info["status"] = "save_error"
                            info["error"] = "Ошибка сохранения HTML"
                            report["summary"]["errors"] += 1
                    else:
                        info["html_content_length"] = len(html)

                    report["found_contractors"].append(info)
                    report["saved_pages"].append(
                        {
                            "name": name,
                            "url": url,
                            "file": info.get("html_file", "not_saved"),
                            "size": info.get(
                                "file_size", len(html.encode("utf-8"))
                            ),
                        }
                    )
                else:
                    report["found_contractors"].append(
                        {
                            "index": i + 1,
                            "search_info": link_info,
                            "url": url,
                            "status": "fetch_error",
                            "error": "Не удалось получить HTML",
                        }
                    )
                    report["summary"]["errors"] += 1

            except Exception as exc:
                logger.error("Ошибка обработки контрагента: %s", exc)
                report["found_contractors"].append(
                    {
                        "index": i + 1,
                        "search_info": link_info,
                        "url": link_info.get("full_url", ""),
                        "status": "error",
                        "error": str(exc),
                    }
                )
                report["summary"]["errors"] += 1

            time.sleep(self._settings.request_delay)
