#!/usr/bin/env python3
"""
Точка входа в приложение.

Инициализирует логирование и запускает оркестратор через
фабричный метод App.create(), который связывает все зависимости
в единую цепочку (Composition Root).
"""

import sys
import logging

from src.app import App
from src.core.exceptions import CredentialsError


def _setup_logging() -> None:
    """Настройка логирования."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


def main() -> None:
    """Точка входа."""
    _setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Запуск парсера consultant-so.ru")

    try:
        app = App.create()
        success = app.run()
        sys.exit(0 if success else 1)

    except CredentialsError as exc:
        print(f"\n  {exc}")
        sys.exit(1)

    except KeyboardInterrupt:
        print("\n  Прерывание пользователем")
        sys.exit(1)

    except Exception as exc:
        logger.error("Критическая ошибка: %s", exc)
        print(f"  Критическая ошибка: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
