"""
Инструмент анализа контрагентов по данным consultant-so.ru.

Структура пакета:
    core/            — абстракции, контракты, исключения
    config/          — конфигурация из .env
    infrastructure/  — HTTP-сессии, аутентификация, API-клиент
    domain/          — бизнес-логика: извлечение данных, отчёты
    presentation/    — пользовательский интерфейс (CLI)
    rendering/       — генерация HTML-разметки и CSS-стилей
"""

from src.app import App

__all__ = ["App"]
__version__ = "2.0.0"
