"""
Core — абстракции, контракты и исключения.
"""

from .contracts import (
    IAuthService,
    IApiClient,
    IDataExtractor,
    IReportBuilder,
    IEmailReporter,
    IUserInterface,
)
from .exceptions import (
    AppError,
    CredentialsError,
    AuthenticationError,
    ApiRequestError,
    ReportGenerationError,
)

__all__ = [
    "IAuthService",
    "IApiClient",
    "IDataExtractor",
    "IReportBuilder",
    "IEmailReporter",
    "IUserInterface",
    "AppError",
    "CredentialsError",
    "AuthenticationError",
    "ApiRequestError",
    "ReportGenerationError",
]
