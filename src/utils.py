"""
Общие утилиты.

Содержит чистые функции без побочных эффектов,
переиспользуемые между модулями.
"""

import re
from datetime import datetime


def get_current_datetime() -> str:
    """Получить текущую дату и время в формате 'YYYY-MM-DD HH:MM:SS'."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_safe_filename(name: str, max_length: int = 50) -> str:
    """
    Создать безопасное имя файла из произвольной строки.

    Удаляет запрещённые символы, заменяет пробелы на подчёркивания,
    ограничивает длину.
    """
    safe = re.sub(r'[<>:"/\\|?*]', "_", name)
    safe = re.sub(r"\s+", "_", safe)
    if len(safe) > max_length:
        safe = safe[:max_length]
    safe = safe.strip(".")
    return safe or "contractor"
