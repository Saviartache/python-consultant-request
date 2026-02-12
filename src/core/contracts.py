"""
Контракты (абстрактные базовые классы) — определяют интерфейсы
для всех ключевых компонентов системы.

Принцип инверсии зависимостей (DIP): модули верхнего уровня
зависят от абстракций, а не от конкретных реализаций.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, List, Any


class IAuthService(ABC):
    """Контракт сервиса аутентификации."""

    @abstractmethod
    def login(self, email: str, password: str) -> bool:
        """Выполнить авторизацию с заданными учётными данными."""

    @abstractmethod
    def is_logged_in(self) -> bool:
        """Проверить, активна ли текущая сессия."""

    @abstractmethod
    def save_session(self, filepath: str) -> bool:
        """Сохранить cookies сессии в файл."""

    @abstractmethod
    def restore_session(self, filepath: str) -> bool:
        """Восстановить cookies сессии из файла."""


class IApiClient(ABC):
    """Контракт клиента API для взаимодействия с внешним сервисом."""

    @abstractmethod
    def search_by_inn(self, inn: str) -> Optional[Dict[str, Any]]:
        """Поиск контрагента по ИНН."""

    @abstractmethod
    def send_full_report_to_email(self, inn: str) -> Optional[Dict[str, Any]]:
        """Отправить запрос на полный отчёт по email."""

    @abstractmethod
    def get_contractor_page(self, url: str) -> Optional[str]:
        """Получить HTML-страницу контрагента."""

    @abstractmethod
    def get_page(self, url: str) -> Optional[str]:
        """Получить произвольную страницу."""

    @abstractmethod
    def extract_contractor_links(
        self, search_result: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Извлечь ссылки на контрагентов из результата поиска."""


class IDataExtractor(ABC):
    """Контракт для извлечения структурированных данных из HTML."""

    @abstractmethod
    def process_search_result(
        self, search_result: Dict[str, Any], inn: str
    ) -> Dict[str, Any]:
        """Обработать результат поиска по ИНН."""

    @abstractmethod
    def extract_detailed_contractor_info(self, soup: Any) -> Dict[str, Any]:
        """Извлечь детальную информацию о контрагенте из BeautifulSoup-объекта."""

    @abstractmethod
    def process_contractor_page(
        self, html: str, url: str
    ) -> Dict[str, Any]:
        """Обработать HTML-страницу контрагента."""


class IReportBuilder(ABC):
    """Контракт для построения отчётов."""

    @abstractmethod
    def create_html_report(
        self, inn: str, save_pages: bool = True
    ) -> Dict[str, Any]:
        """Создать HTML-отчёт для одного ИНН."""

    @abstractmethod
    def create_html_reports_batch(
        self, inn_list: List[str], save_pages: bool = True
    ) -> Dict[str, Any]:
        """Создать HTML-отчёты для списка ИНН."""


class IEmailReporter(ABC):
    """Контракт для отправки отчётов по email."""

    @abstractmethod
    def send_report(self, inn: str) -> Dict[str, Any]:
        """Отправить отчёт по одному ИНН."""

    @abstractmethod
    def send_reports_batch(self, inn_list: List[str]) -> List[Dict[str, Any]]:
        """Отправить отчёты по списку ИНН."""


class IUserInterface(ABC):
    """Контракт пользовательского интерфейса."""

    @abstractmethod
    def print_header(self) -> None:
        """Вывести заголовок приложения."""

    @abstractmethod
    def get_inn_input(self) -> Optional[Dict[str, Any]]:
        """Получить от пользователя ИНН и тип отчёта."""

    @abstractmethod
    def print_credentials_help(self) -> None:
        """Показать справку по настройке учётных данных."""
