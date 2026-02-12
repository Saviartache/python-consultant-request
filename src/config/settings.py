"""
Настройки приложения — единая точка загрузки конфигурации из .env.

Принцип единственной ответственности (SRP): этот модуль отвечает
исключительно за чтение, валидацию и предоставление конфигурации.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from src.core.exceptions import CredentialsError

# Загружаем .env из корня проекта (рядом с main.py)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(_PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Неизменяемый объект конфигурации приложения."""

    # Учётные данные
    email: str
    password: str

    # URL-адреса
    base_url: str
    login_url: str

    # Парсинг
    request_delay: int
    request_timeout: int

    # Браузер
    user_agent: str

    # Логирование
    log_level: str

    # Пути
    cookies_file: str
    reports_dir: str

    @classmethod
    def from_env(cls) -> "Settings":
        """
        Фабричный метод — создаёт Settings из переменных окружения.

        Raises:
            CredentialsError: если email или password не заданы.
        """
        email = os.getenv("CONSULTANT_EMAIL", "").strip()
        password = os.getenv("CONSULTANT_PASSWORD", "").strip()

        if not email or not password:
            raise CredentialsError(
                "Учётные данные не настроены.\n"
                "Создайте файл .env на основе .env.example и заполните:\n"
                "  CONSULTANT_EMAIL=your_email@example.com\n"
                "  CONSULTANT_PASSWORD=your_password"
            )

        default_ua = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) "
            "Version/18.5 Safari/605.1.15"
        )

        return cls(
            email=email,
            password=password,
            base_url=os.getenv(
                "CONSULTANT_BASE_URL", "https://lk.consultant-so.ru"
            ),
            login_url=os.getenv(
                "CONSULTANT_LOGIN_URL",
                "https://lk.consultant-so.ru/index.php?route=account/login",
            ),
            request_delay=int(os.getenv("REQUEST_DELAY", "1")),
            request_timeout=int(os.getenv("REQUEST_TIMEOUT", "30")),
            user_agent=os.getenv("USER_AGENT", default_ua),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            cookies_file=os.getenv("COOKIES_FILE", "consultant_cookies.pkl"),
            reports_dir=os.getenv("REPORTS_DIR", "reports"),
        )
