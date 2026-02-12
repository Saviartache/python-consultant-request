"""
Оркестратор приложения.

Координирует работу всех слоёв, реализуя паттерн «Composition Root»:
зависимости создаются в фабричном методе `create()` и передаются
в конструктор через интерфейсы (DIP — принцип инверсии зависимостей).
"""

import json
import logging
import os
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.config.settings import Settings
from src.core.contracts import (
    IAuthService,
    IEmailReporter,
    IReportBuilder,
    IUserInterface,
)
from src.core.exceptions import CredentialsError

logger = logging.getLogger(__name__)


class App:
    """
    Главный класс приложения.

    Зависит только от абстракций (контрактов), что обеспечивает
    слабую связанность и возможность замены любого компонента.
    """

    def __init__(
        self,
        settings: Settings,
        auth: IAuthService,
        report_builder: IReportBuilder,
        email_reporter: IEmailReporter,
        ui: IUserInterface,
    ) -> None:
        self._settings = settings
        self._auth = auth
        self._report_builder = report_builder
        self._email_reporter = email_reporter
        self._ui = ui
        self._ensure_reports_dir()

    # ------------------------------------------------------------------
    # Фабричный метод — Composition Root
    # ------------------------------------------------------------------

    @classmethod
    def create(cls) -> "App":
        """
        Создать экземпляр приложения со всеми зависимостями.

        Это единственное место, где конкретные реализации привязываются
        к абстрактным контрактам.
        """
        from src.domain.data_extractor import DataExtractor
        from src.domain.email_reporter import EmailReporter
        from src.domain.report_builder import ReportBuilder
        from src.infrastructure.api_client import ApiClient
        from src.infrastructure.auth import AuthService
        from src.infrastructure.session import SessionFactory
        from src.presentation.cli import ConsultantCLI

        settings = Settings.from_env()
        session = SessionFactory.create(settings)

        auth = AuthService(session, settings)
        api_client = ApiClient(session, settings)
        data_extractor = DataExtractor(api_client)

        report_builder = ReportBuilder(api_client, data_extractor, settings)
        email_reporter = EmailReporter(api_client, settings)
        ui = ConsultantCLI()

        return cls(
            settings=settings,
            auth=auth,
            report_builder=report_builder,
            email_reporter=email_reporter,
            ui=ui,
        )

    # ------------------------------------------------------------------
    # Основной цикл приложения
    # ------------------------------------------------------------------

    def run(self) -> bool:
        """Запустить приложение."""
        self._ui.print_header()

        try:
            if not self._authenticate():
                return False

            inn_input = self._ui.get_inn_input()
            if inn_input is None:
                print("  Работа отменена пользователем")
                return True

            inn_list: List[str] = inn_input["inn_list"]
            report_type: str = inn_input["report_type"]

            print(f"  Будет обработано ИНН: {len(inn_list)} шт.")
            print(f"  Тип отчёта: {report_type}")

            if report_type == "email":
                result = self._process_email_reports(inn_list)
            else:
                result = self._process_html_reports(inn_list)

            if result:
                print("  Отчёты созданы успешно!")
                return True

            print("  Ошибка при создании отчётов")
            return False

        except KeyboardInterrupt:
            print("\n  Прерывание пользователем")
            return False
        except Exception as exc:
            print(f"  Критическая ошибка: {exc}")
            logger.error("Критическая ошибка: %s", exc)
            return False
        finally:
            print("  Завершение работы парсера")

    # ------------------------------------------------------------------
    # Аутентификация
    # ------------------------------------------------------------------

    def _authenticate(self) -> bool:
        """Выполнить аутентификацию, используя cookies или логин."""
        print("  Начинаем аутентификацию...")

        cookies_path = self._settings.cookies_file
        if os.path.exists(cookies_path):
            print("  Найдены сохранённые cookies, загружаем...")
            if self._auth.restore_session(cookies_path):
                if self._auth.is_logged_in():
                    print("  Сессия активна, повторная авторизация не требуется")
                    return True
                print("  Сессия истекла, требуется повторная авторизация")

        email = self._settings.email
        print(f"  Авторизация с email: {email}")

        if self._auth.login(email, self._settings.password):
            print("  Авторизация успешна!")
            self._auth.save_session(cookies_path)
            return True

        print("  Ошибка авторизации!")
        return False

    # ------------------------------------------------------------------
    # Обработка отчётов
    # ------------------------------------------------------------------

    def _process_html_reports(
        self, inn_list: List[str]
    ) -> Optional[Dict[str, Any]]:
        """Создать HTML-отчёты."""
        print(f"\n  Создание HTML-отчётов для {len(inn_list)} ИНН...")

        if len(inn_list) == 1:
            result = self._report_builder.create_html_report(inn_list[0])
            return self._save_report_metadata(result, inn_list[0])

        result = self._report_builder.create_html_reports_batch(inn_list)
        return self._save_batch_metadata(result, inn_list)

    def _process_email_reports(
        self, inn_list: List[str]
    ) -> Optional[Dict[str, Any]]:
        """Отправить email-отчёты."""
        print(f"\n  Отправка email-отчётов для {len(inn_list)} ИНН...")

        results = []
        ok_count = 0

        for i, inn in enumerate(inn_list, 1):
            print(f"\n  Отправка {i}/{len(inn_list)}: ИНН {inn}")

            try:
                result = self._email_reporter.send_report(inn)
                if result and result.get("status") == "sent":
                    print("    Отчёт отправлен на email")
                    ok_count += 1
                else:
                    print("    Ошибка при отправке")
                results.append(result)
            except Exception as exc:
                print(f"    Ошибка: {exc}")
                results.append(
                    {"inn": inn, "status": "error", "error": str(exc)}
                )

            if i < len(inn_list):
                time.sleep(self._settings.request_delay)

        print(f"\n  Отправка завершена!")
        print(f"    Запрошено: {len(inn_list)}")
        print(f"    Успешно: {ok_count}")
        print(f"    Ошибок: {len(inn_list) - ok_count}")
        print("  Проверьте email для получения отчётов!")

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self._settings.reports_dir, f"email_reports_{ts}.json")
        self._write_json(results, path)

        return {
            "type": "email",
            "inn_list": inn_list,
            "total_requested": len(inn_list),
            "successful_count": ok_count,
            "results": results,
            "json_file": path,
            "timestamp": ts,
        }

    # ------------------------------------------------------------------
    # Вспомогательные
    # ------------------------------------------------------------------

    def _ensure_reports_dir(self) -> None:
        """Создать каталог отчётов."""
        os.makedirs(self._settings.reports_dir, exist_ok=True)

    def _save_report_metadata(
        self, result: Dict[str, Any], inn: str
    ) -> Optional[Dict[str, Any]]:
        """Сохранить метаданные одиночного отчёта."""
        if not result:
            print("  Не удалось создать HTML-отчёт")
            return None

        summary = result.get("summary", {})
        print(f"\n  HTML-отчёт для ИНН {inn}:")
        print(f"    Найдено контрагентов: {summary.get('total_found', 0)}")
        print(f"    Сохранено страниц: {summary.get('pages_saved', 0)}")
        print(f"    Ошибок: {summary.get('errors', 0)}")

        if result.get("index_file"):
            print(f"    Индексный файл: {result['index_file']}")

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(
            self._settings.reports_dir, f"html_report_{inn}_{ts}.json"
        )
        self._write_json(result, path)

        return {
            "type": "html_single",
            "inn": inn,
            "result": result,
            "json_file": path,
        }

    def _save_batch_metadata(
        self, result: Dict[str, Any], inn_list: List[str]
    ) -> Optional[Dict[str, Any]]:
        """Сохранить метаданные пакетного отчёта."""
        if not result:
            print("  Не удалось создать HTML-отчёты")
            return None

        gs = result.get("global_summary", {})
        print(f"\n  HTML-отчёты для {len(inn_list)} ИНН:")
        print(f"    Найдено: {gs.get('total_contractors_found', 0)}")
        print(f"    Сохранено: {gs.get('total_pages_saved', 0)}")
        print(f"    Ошибок: {gs.get('total_errors', 0)}")

        if result.get("master_index"):
            print(f"    Общий индекс: {result['master_index']}")

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(
            self._settings.reports_dir, f"html_reports_multiple_{ts}.json"
        )
        self._write_json(result, path)

        return {
            "type": "html_multiple",
            "inn_list": inn_list,
            "result": result,
            "json_file": path,
        }

    @staticmethod
    def _write_json(data: Any, filepath: str) -> None:
        """Записать данные в JSON-файл."""
        try:
            with open(filepath, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            print(f"    Метаданные сохранены: {filepath}")
        except Exception as exc:
            logger.error("Ошибка записи JSON %s: %s", filepath, exc)
