"""
Иерархия исключений приложения.

Единая точка определения всех пользовательских исключений проекта.
"""


class AppError(Exception):
    """Базовое исключение приложения."""


class CredentialsError(AppError):
    """Учётные данные не настроены или невалидны."""


class AuthenticationError(AppError):
    """Ошибка аутентификации на внешнем сервисе."""


class ApiRequestError(AppError):
    """Ошибка при выполнении запроса к API."""


class ReportGenerationError(AppError):
    """Ошибка при генерации отчёта."""
