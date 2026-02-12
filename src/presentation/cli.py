"""
Командная строка — интерфейс пользователя.

Реализует контракт IUserInterface. Принцип единственной ответственности:
модуль отвечает только за ввод/вывод через терминал.
"""

import re
import logging
from typing import Optional, Dict, Any

from src.core.contracts import IUserInterface

logger = logging.getLogger(__name__)


class ConsultantCLI(IUserInterface):
    """CLI-интерфейс приложения."""

    # ------------------------------------------------------------------
    # Публичный API (контракт IUserInterface)
    # ------------------------------------------------------------------

    def print_header(self) -> None:
        """Вывести заголовок приложения."""
        print("=" * 50)
        print("  Парсер — анализ контрагентов")
        print("=" * 50)

    def get_inn_input(self) -> Optional[Dict[str, Any]]:
        """Получить от пользователя ИНН и тип отчёта."""
        print("\n" + "=" * 60)
        print("  ВВОД ИНН ДЛЯ АНАЛИЗА")
        print("=" * 60)

        report_type = self._get_report_type()
        if report_type is None:
            return None

        print("\nВведите ИНН для анализа:")
        print("  Один ИНН: 1234567890")
        print("  Несколько ИНН через /: 1234567890/0987654321")
        print("  Для выхода введите 'exit' или 'quit'")
        print("-" * 60)

        while True:
            try:
                raw = input("  Введите ИНН: ").strip()

                if raw.lower() in ("exit", "quit", "выход"):
                    return None

                if not raw:
                    print("  Пустой ввод! Попробуйте ещё раз.")
                    continue

                inn_list = [s.strip() for s in raw.split("/")]
                valid, invalid = self._validate_inn_list(inn_list)

                if invalid:
                    print(
                        f"  Невалидные ИНН: {', '.join(invalid)}\n"
                        "  ИНН должен быть длиной 10 или 12 цифр"
                    )

                if not valid:
                    print("  Нет валидных ИНН! Попробуйте ещё раз.")
                    continue

                label = (
                    "Блиц-отчёт (HTML)"
                    if report_type == "html"
                    else "Полный отчёт (Email)"
                )
                print(f"\n  Тип отчёта: {label}")
                print(f"  Валидные ИНН ({len(valid)} шт.):")
                for i, inn in enumerate(valid, 1):
                    print(f"    {i}. {inn}")

                confirm = (
                    input(
                        f"\n  Начать создание отчётов для "
                        f"{len(valid)} ИНН? (y/n): "
                    )
                    .strip()
                    .lower()
                )
                if confirm in ("y", "yes", "да", "д"):
                    return {"inn_list": valid, "report_type": report_type}

                print("  Отменено. Введите ИНН заново или 'exit'.")

            except KeyboardInterrupt:
                print("\n  Прерывание пользователем")
                return None
            except Exception as exc:
                print(f"  Ошибка ввода: {exc}")

    def print_credentials_help(self) -> None:
        """Показать справку по настройке учётных данных."""
        print("  Учётные данные не настроены!")
        print("  Создайте файл .env на основе .env.example:")
        print("    cp .env.example .env")
        print()
        print("  Затем заполните его реальными значениями:")
        print("    CONSULTANT_EMAIL=your_email@example.com")
        print("    CONSULTANT_PASSWORD=your_password")

    # ------------------------------------------------------------------
    # Приватные методы
    # ------------------------------------------------------------------

    @staticmethod
    def _get_report_type() -> Optional[str]:
        """Получить тип отчёта от пользователя."""
        print("\n  ВЫБОР ТИПА ОТЧЁТА:")
        print("  1. Блиц-отчёт (HTML) — быстрый анализ")
        print("  2. Полный отчёт (Email) — детальный отчёт на email")
        print("  3. Выход")
        print("-" * 60)

        while True:
            try:
                choice = input("  Выберите тип отчёта (1/2/3): ").strip()

                if choice == "1":
                    print("  Выбран: Блиц-отчёт (HTML)")
                    return "html"
                if choice == "2":
                    print("  Выбран: Полный отчёт (Email)")
                    return "email"
                if choice == "3" or choice.lower() in (
                    "exit",
                    "quit",
                    "выход",
                ):
                    return None

                print("  Неверный выбор! Введите 1, 2 или 3.")

            except KeyboardInterrupt:
                print("\n  Прерывание пользователем")
                return None
            except Exception as exc:
                print(f"  Ошибка: {exc}")

    @staticmethod
    def _validate_inn(inn: str) -> bool:
        """Валидация одного ИНН."""
        return bool(re.match(r"^\d{10}$|^\d{12}$", inn.strip()))

    @classmethod
    def _validate_inn_list(cls, inn_list):
        """Разделить список на валидные и невалидные ИНН."""
        valid, invalid = [], []
        for inn in inn_list:
            (valid if cls._validate_inn(inn) else invalid).append(inn)
        return valid, invalid
