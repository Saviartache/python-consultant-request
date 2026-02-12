"""
Извлечение структурированных данных из HTML-страниц.

Реализует контракт IDataExtractor. Принцип единственной ответственности:
модуль отвечает только за парсинг и структурирование данных.
"""

import logging
import re
from typing import Any, Dict, List

from bs4 import BeautifulSoup

from src.core.contracts import IApiClient, IDataExtractor

logger = logging.getLogger(__name__)


class DataExtractor(IDataExtractor):
    """Извлечение данных из HTML-контента сайта consultant-so.ru."""

    def __init__(self, api_client: IApiClient) -> None:
        self._api = api_client

    # ------------------------------------------------------------------
    # Публичный API (контракт IDataExtractor)
    # ------------------------------------------------------------------

    def process_search_result(
        self, search_result: Dict[str, Any], inn: str
    ) -> Dict[str, Any]:
        """Обработать результат поиска по ИНН."""
        logger.info("Обработка результата поиска для ИНН: %s", inn)

        processed: Dict[str, Any] = {
            "inn": inn,
            "found": False,
            "contractor_links": [],
            "raw_html": search_result.get("html", ""),
            "debug_info": search_result.get("debug", ""),
            "error": search_result.get("errorFindStr", False),
        }

        if search_result.get("html"):
            processed["found"] = True
            links = self._api.extract_contractor_links(search_result)
            processed["contractor_links"] = links
            logger.info("Найдено %d ссылок на контрагентов", len(links))

        return processed

    def extract_detailed_contractor_info(
        self, soup: Any
    ) -> Dict[str, Any]:
        """Извлечь детальную информацию о контрагенте."""
        if isinstance(soup, str):
            soup = BeautifulSoup(soup, "html.parser")

        detailed: Dict[str, Any] = {
            "basic_info": {},
            "financial_data": {},
            "tax_info": {},
            "management": {},
            "founders": [],
            "activities": [],
            "addresses": {},
            "registration_info": {},
            "egrul_records": [],
            "connections": [],
            "additional_info": {},
        }

        try:
            page_text = soup.get_text()

            detailed["basic_info"] = self._extract_basic_info(soup, page_text)
            detailed["financial_data"] = self._extract_financial_data(page_text)
            detailed["tax_info"] = self._extract_tax_info(page_text)
            detailed["management"] = self._extract_management(page_text)
            detailed["founders"] = self._extract_founders(page_text)
            detailed["activities"] = self._extract_activities(page_text)
            detailed["addresses"] = self._extract_addresses(page_text)
            detailed["registration_info"] = self._extract_registration(page_text)
            detailed["egrul_records"] = self._extract_egrul(page_text)
            detailed["connections"] = self._extract_connections(page_text)
            detailed["additional_info"] = self._extract_additional(
                soup, page_text
            )

        except Exception as exc:
            logger.error("Ошибка извлечения детальной информации: %s", exc)

        return detailed

    def process_contractor_page(
        self, html: str, url: str
    ) -> Dict[str, Any]:
        """Обработать HTML-страницу контрагента."""
        logger.info("Обработка страницы контрагента: %s", url)

        soup = BeautifulSoup(html, "html.parser")

        return {
            "url": url,
            "title": soup.title.text if soup.title else "Без заголовка",
            "main_info": self._extract_main_info(soup),
            "detailed_info": self.extract_detailed_contractor_info(soup),
            "tables": self._extract_tables(soup),
            "additional_links": self._extract_additional_links(soup),
            "content_sections": self._extract_content_sections(soup),
        }

    # ------------------------------------------------------------------
    # Приватные методы — отдельная ответственность за каждый блок данных
    # ------------------------------------------------------------------

    @staticmethod
    def _extract_main_info(soup: BeautifulSoup) -> Dict[str, str]:
        """Извлечь основные реквизиты контрагента."""
        info: Dict[str, str] = {}

        try:
            for el in soup.find_all(string=re.compile(r"ИНН")):
                parent = el.parent
                if parent:
                    m = re.search(r"(\d{10,12})", parent.get_text())
                    if m:
                        info["inn"] = m.group(1)
                        break

            for el in soup.find_all(string=re.compile(r"ОГРН")):
                parent = el.parent
                if parent:
                    m = re.search(r"(\d{13,15})", parent.get_text())
                    if m:
                        info["ogrn"] = m.group(1)
                        break

            h1 = soup.find("h1")
            if h1:
                info["name"] = h1.get_text(strip=True)

            for kw in ("статус", "состояние", "действующ"):
                el = soup.find(string=re.compile(kw, re.IGNORECASE))
                if el and el.parent:
                    info["status"] = el.parent.get_text(strip=True)
                    break
        except Exception as exc:
            logger.error("Ошибка извлечения основной информации: %s", exc)

        return info

    @staticmethod
    def _extract_basic_info(
        soup: BeautifulSoup, page_text: str
    ) -> Dict[str, Any]:
        """Извлечь базовую информацию о компании."""
        basic: Dict[str, Any] = {}

        try:
            for tag in soup.find_all("h1") + soup.find_all("h2"):
                text = tag.get_text(strip=True)
                if any(
                    kw in text.upper()
                    for kw in ("ООО", "ИП", "АО", "ОБЩЕСТВО", "ПРЕДПРИНИМАТЕЛЬ")
                ):
                    basic["full_name"] = text
                    break

            patterns = {
                "inn": r"ИНН\s*(\d{10,12})",
                "ogrn": r"ОГРН\s*(\d{13,15})",
                "kpp": r"КПП\s*(\d{9})",
            }
            for key, pat in patterns.items():
                m = re.search(pat, page_text)
                if m:
                    basic[key] = m.group(1)

            period = re.search(
                r"период ведения деятельности\s*с\s*([\d.]+)\s*по\s*(.*?)(?=\n|регион)",
                page_text,
                re.IGNORECASE,
            )
            if period:
                basic["activity_period"] = {
                    "start_date": period.group(1),
                    "end_date": period.group(2).strip(),
                }

            region = re.search(
                r"регион\s*(.*?)(?=\n|организационно)",
                page_text,
                re.IGNORECASE,
            )
            if region:
                basic["region"] = region.group(1).strip()

            opf = re.search(
                r"организационно-правовая форма\s*(.*?)(?=\n|юридический)",
                page_text,
                re.IGNORECASE,
            )
            if opf:
                basic["legal_form"] = opf.group(1).strip()

            capital = re.search(
                r"уставный капитал\s*([\d\s]+)\s*руб",
                page_text,
                re.IGNORECASE,
            )
            if capital:
                basic["authorized_capital"] = capital.group(1).replace(" ", "")

            formation = re.search(
                r"способ образования\s*(.*?)(?=\n|виды)",
                page_text,
                re.IGNORECASE,
            )
            if formation:
                basic["formation_method"] = formation.group(1).strip()

            tax_sys = re.search(
                r"система налогообложения\s*c\s*([\d.]+)\s*по\s*(.*?)\s*-\s*(\w+)",
                page_text,
                re.IGNORECASE,
            )
            if tax_sys:
                basic["tax_system"] = {
                    "start_date": tax_sys.group(1),
                    "end_date": tax_sys.group(2).strip(),
                    "type": tax_sys.group(3),
                }

            employees: Dict[str, int] = {}
            for year, count in re.findall(r"(\d{4})\s+(\d+)", page_text):
                if year.isdigit() and int(year) >= 2020:
                    employees[year] = int(count)
            if employees:
                basic["employees"] = employees

        except Exception as exc:
            logger.error("Ошибка извлечения базовой информации: %s", exc)

        return basic

    @staticmethod
    def _extract_financial_data(page_text: str) -> Dict[str, Any]:
        """Извлечь финансовые показатели."""
        data: Dict[str, Any] = {}

        try:
            section = re.search(
                r"финансовые показатели(.*?)(?=сведения об уплате|система налогообложения)",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if section:
                years: Dict[str, Dict[str, str]] = {}
                for year, inc, exp, profit in re.findall(
                    r"(\d{4})\s+([\d\s]+)\s+([\d\s]+)\s+([\d\s]+)",
                    section.group(1),
                ):
                    years[year] = {
                        "income": inc.replace(" ", ""),
                        "expenses": exp.replace(" ", ""),
                        "profit": profit.replace(" ", ""),
                    }
                data["by_years"] = years
        except Exception as exc:
            logger.error("Ошибка извлечения финансовых данных: %s", exc)

        return data

    @staticmethod
    def _extract_tax_info(page_text: str) -> Dict[str, Any]:
        """Извлечь информацию о налогах."""
        info: Dict[str, Any] = {}

        try:
            section = re.search(
                r"сведения об уплате налогов и сборов(.*?)(?=система налогообложения|среднесписочная)",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if section:
                taxes: Dict[str, Dict[str, str]] = {}
                for line in section.group(1).split("\n"):
                    line = line.strip()
                    if not line or line.isdigit():
                        continue
                    if re.search(r"[А-Яа-я].*\d+.*\d+", line):
                        parts = re.split(r"\s+", line)
                        if len(parts) >= 3:
                            name = " ".join(parts[:-2])
                            if name and len(name) > 5:
                                taxes[name] = {
                                    "2023": parts[-2] if parts[-2].isdigit() else "0",
                                    "2022": parts[-1] if parts[-1].isdigit() else "0",
                                }
                info["taxes_by_type"] = taxes
        except Exception as exc:
            logger.error("Ошибка извлечения налоговой информации: %s", exc)

        return info

    @staticmethod
    def _extract_management(page_text: str) -> Dict[str, Any]:
        """Извлечь информацию о руководстве."""
        mgmt: Dict[str, Any] = {}

        try:
            m = re.search(
                r"директор\s+(.*?)\s+ИНН\s*(\d+)",
                page_text,
                re.IGNORECASE,
            )
            if m:
                mgmt["director"] = {
                    "name": m.group(1).strip(),
                    "inn": m.group(2),
                }

            for role in (
                "генеральный директор",
                "управляющий",
                "президент",
                "председатель",
            ):
                m = re.search(
                    rf"{role}\s+(.*?)\s+(?:ИНН|$)",
                    page_text,
                    re.IGNORECASE,
                )
                if m:
                    mgmt[role.replace(" ", "_")] = m.group(1).strip()
        except Exception as exc:
            logger.error("Ошибка извлечения руководства: %s", exc)

        return mgmt

    @staticmethod
    def _extract_founders(page_text: str) -> List[Dict[str, str]]:
        """Извлечь информацию об учредителях."""
        founders: List[Dict[str, str]] = []

        try:
            section = re.search(
                r"учредители(.*?)(?=финансовые показатели|сведения об уплате)",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if section:
                for amount, pct, name, inn in re.findall(
                    r"([\d\s]+)\s*руб\.\s*([\d,]+)%\s+(.*?)\s+\(ИНН\s*(\d+)\)",
                    section.group(1),
                ):
                    founders.append(
                        {
                            "name": name.strip(),
                            "inn": inn,
                            "share_amount": amount.replace(" ", ""),
                            "share_percent": pct.replace(",", "."),
                        }
                    )
        except Exception as exc:
            logger.error("Ошибка извлечения учредителей: %s", exc)

        return founders

    @staticmethod
    def _extract_activities(page_text: str) -> List[Dict[str, str]]:
        """Извлечь виды деятельности."""
        activities: List[Dict[str, str]] = []

        try:
            section = re.search(
                r"виды деятельности(.*?)(?=руководитель|дополнительные)",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if section:
                m = re.search(r"(\d+\.\d+)\s+(.*?)\s+\(", section.group(1))
                if m:
                    activities.append(
                        {
                            "code": m.group(1),
                            "name": m.group(2).strip(),
                            "type": "основной",
                        }
                    )

            additional = re.search(
                r"дополнительные \((\d+)\)(.*?)(?=руководитель|директор)",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if additional:
                for code, name in re.findall(
                    r"(\d+\.\d+(?:\.\d+)?)\s+(.*?)\s+\([\d.]+\)",
                    additional.group(2),
                ):
                    activities.append(
                        {
                            "code": code,
                            "name": name.strip(),
                            "type": "дополнительный",
                        }
                    )
        except Exception as exc:
            logger.error("Ошибка извлечения видов деятельности: %s", exc)

        return activities

    @staticmethod
    def _extract_addresses(page_text: str) -> Dict[str, str]:
        """Извлечь адресную информацию."""
        addresses: Dict[str, str] = {}

        try:
            m = re.search(
                r"юридический адрес\s+(.*?)\s+\(",
                page_text,
                re.IGNORECASE,
            )
            if m:
                addresses["legal_address"] = m.group(1).strip()

            m = re.search(
                r"фактический адрес\s+(.*?)\s+\(",
                page_text,
                re.IGNORECASE,
            )
            if m:
                addresses["actual_address"] = m.group(1).strip()
        except Exception as exc:
            logger.error("Ошибка извлечения адресов: %s", exc)

        return addresses

    @staticmethod
    def _extract_registration(page_text: str) -> Dict[str, Any]:
        """Извлечь регистрационную информацию."""
        reg: Dict[str, Any] = {}

        try:
            m = re.search(
                r"регистрирующий орган\s+(.*?)\s+\(.*?\)\s+\(",
                page_text,
                re.IGNORECASE,
            )
            if m:
                reg["registering_authority"] = m.group(1).strip()

            m = re.search(
                r"постановка на учет в фнс\s+([\d.]+)\s+(.*?)\s+\(",
                page_text,
                re.IGNORECASE,
            )
            if m:
                reg["fns_registration"] = {
                    "date": m.group(1),
                    "authority": m.group(2).strip(),
                }

            m = re.search(
                r"регистрация в фсс\s+([\d.]+)\s+№\s+(\d+)\s+(.*?)\s+\(",
                page_text,
                re.IGNORECASE,
            )
            if m:
                reg["fss_registration"] = {
                    "date": m.group(1),
                    "number": m.group(2),
                    "authority": m.group(3).strip(),
                }
        except Exception as exc:
            logger.error("Ошибка извлечения регистрации: %s", exc)

        return reg

    @staticmethod
    def _extract_egrul(page_text: str) -> List[Dict[str, str]]:
        """Извлечь записи ЕГРЮЛ."""
        records: List[Dict[str, str]] = []

        try:
            section = re.search(
                r"записи в егрюл \((\d+)\)(.*?)(?=связи|$)",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if section:
                for date, desc, grn in re.findall(
                    r"([\d.]+)\s+(.*?)\s+\(ГРН\s+(\d+)\)",
                    section.group(2),
                ):
                    records.append(
                        {
                            "date": date,
                            "description": desc.strip(),
                            "grn": grn,
                        }
                    )
        except Exception as exc:
            logger.error("Ошибка извлечения ЕГРЮЛ: %s", exc)

        return records

    @staticmethod
    def _extract_connections(page_text: str) -> List[Dict[str, Any]]:
        """Извлечь информацию о связях."""
        connections: List[Dict[str, Any]] = []

        try:
            section = re.search(
                r"связи \((\d+)\)(.*?)$",
                page_text,
                re.IGNORECASE | re.DOTALL,
            )
            if section:
                for (
                    org_type,
                    name,
                    ogrn,
                    inn,
                    close_date,
                    address,
                    act_code,
                    act_name,
                ) in re.findall(
                    r'(ООО|ИП|АО)\s+"([^"]+)"\s+ОГРН\s+(\d+)\s+ИНН\s+(\d+)'
                    r"(?:\s+не действует с ([\d.]+))?\s+(.*?)\s+([\d.]+)\s+(.*)",
                    section.group(2),
                ):
                    conn: Dict[str, Any] = {
                        "type": org_type,
                        "name": name,
                        "ogrn": ogrn,
                        "inn": inn,
                        "address": address.strip(),
                        "activity": {
                            "code": act_code,
                            "name": act_name.strip(),
                        },
                    }
                    if close_date:
                        conn["status"] = "не действует"
                        conn["close_date"] = close_date
                    else:
                        conn["status"] = "действует"
                    connections.append(conn)
        except Exception as exc:
            logger.error("Ошибка извлечения связей: %s", exc)

        return connections

    @staticmethod
    def _extract_additional(
        soup: BeautifulSoup, page_text: str
    ) -> Dict[str, str]:
        """Извлечь дополнительную информацию."""
        info: Dict[str, str] = {}

        try:
            m = re.search(
                r"Последнее обновление в\s*ЕГРЮЛ\s*([\d.]+)", page_text
            )
            if m:
                info["last_update"] = m.group(1)

            lower = page_text.lower()
            if "не действует" in lower:
                info["status"] = "не действует"
            elif "действует" in lower:
                info["status"] = "действует"
        except Exception as exc:
            logger.error("Ошибка извлечения доп. информации: %s", exc)

        return info

    @staticmethod
    def _extract_tables(soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Извлечь табличные данные."""
        tables_data: List[Dict[str, Any]] = []

        try:
            for i, table in enumerate(soup.find_all("table")):
                tbl: Dict[str, Any] = {"index": i, "headers": [], "rows": []}
                headers = table.find_all("th")
                if headers:
                    tbl["headers"] = [th.get_text(strip=True) for th in headers]
                for row in table.find_all("tr"):
                    cells = row.find_all(["td", "th"])
                    if cells:
                        tbl["rows"].append(
                            [c.get_text(strip=True) for c in cells]
                        )
                if tbl["rows"]:
                    tables_data.append(tbl)
        except Exception as exc:
            logger.error("Ошибка извлечения таблиц: %s", exc)

        return tables_data

    @staticmethod
    def _extract_additional_links(
        soup: BeautifulSoup,
    ) -> List[Dict[str, str]]:
        """Извлечь дополнительные ссылки со страницы контрагента."""
        links: List[Dict[str, str]] = []

        try:
            for a in soup.find_all("a", href=True):
                href = a.get("href", "")
                text = a.get_text(strip=True)
                if any(
                    kw in href
                    for kw in ("route=ct/", "route=ip/", "route=fl/")
                ):
                    links.append({"text": text, "href": href})
        except Exception as exc:
            logger.error("Ошибка извлечения ссылок: %s", exc)

        return links

    @staticmethod
    def _extract_content_sections(
        soup: BeautifulSoup,
    ) -> List[Dict[str, Any]]:
        """Извлечь основные секции контента."""
        sections: List[Dict[str, Any]] = []

        try:
            for selector in (
                "section",
                ".content-section",
                ".section",
                'div[class*="section"]',
            ):
                elements = soup.select(selector)
                if elements:
                    for el in elements:
                        title_el = el.find(
                            ["h1", "h2", "h3", "h4", "h5", "h6"]
                        )
                        title = (
                            title_el.get_text(strip=True)
                            if title_el
                            else "Без заголовка"
                        )
                        text = el.get_text(strip=True)
                        links = [
                            {
                                "text": lnk.get_text(strip=True),
                                "href": lnk.get("href"),
                            }
                            for lnk in el.find_all("a", href=True)
                        ]
                        sections.append(
                            {
                                "title": title,
                                "text": (
                                    text[:200] + "..."
                                    if len(text) > 200
                                    else text
                                ),
                                "links": links,
                            }
                        )
                    break
        except Exception as exc:
            logger.error("Ошибка извлечения секций: %s", exc)

        return sections
