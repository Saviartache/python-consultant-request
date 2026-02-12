"""
HTML-шаблоны для генерации отчётов.

Принцип единственной ответственности (SRP): модуль содержит
исключительно HTML-разметку шаблонов, делегируя стили модулю styles.
"""

import os
from typing import Any, Dict

from src.rendering.styles import HTMLStyles
from src.utils import get_current_datetime


class HTMLTemplates:
    """Генератор HTML-шаблонов для отчётов."""

    @staticmethod
    def create_contractor_page(
        content_html: str, url: str, link_info: Dict[str, Any]
    ) -> str:
        """Создать страницу контрагента."""
        now = get_current_datetime()
        inn_block = ""
        if link_info.get("inn"):
            inn_block = (
                '<div class="header-item">'
                '<span class="header-label">ИНН:</span>'
                f'<span class="header-value">{link_info["inn"]}</span>'
                "</div>"
            )
        ogrn_block = ""
        if link_info.get("ogrn"):
            ogrn_block = (
                '<div class="header-item">'
                '<span class="header-label">ОГРН:</span>'
                f'<span class="header-value">{link_info["ogrn"]}</span>'
                "</div>"
            )

        styles = HTMLStyles.get_contractor_page_styles()

        return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Контрагент — {link_info.get('text', 'Информация')}</title>
    <style>{styles}</style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>{link_info.get('text', 'Информация о контрагенте')}</h1>
            <p>Детальная информация из базы consultant-so.ru</p>
            <div class="header-grid">
                <div class="header-item">
                    <span class="header-label">Тип:</span>
                    <span class="header-value">{link_info.get('type', 'Неизвестно')}</span>
                </div>
                <div class="header-item">
                    <span class="header-label">Сохранено:</span>
                    <span class="header-value">{now}</span>
                </div>
                {inn_block}
                {ogrn_block}
            </div>
        </header>

        <main class="content">
            <div class="content-section">{content_html}</div>
            <div class="content-section">
                <h2>Дополнительная информация</h2>
                <p><strong>Источник:</strong> consultant-so.ru</p>
                <p><strong>URL:</strong> <a href="{url}" target="_blank">{url}</a></p>
                <p><strong>Дата обработки:</strong> {now}</p>
            </div>
        </main>

        <footer class="footer">
            <p><strong>Парсер consultant-so.ru</strong></p>
            <p>Автоматический анализ контрагентов</p>
            <p style="margin-top:15px;font-size:.85em;opacity:.8;">Дата: {now}</p>
        </footer>
    </div>
</body>
</html>"""

    @staticmethod
    def create_fallback_page(
        html_content: str, url: str, link_info: Dict[str, Any]
    ) -> str:
        """Простой fallback-шаблон при ошибке форматирования."""
        now = get_current_datetime()
        styles = HTMLStyles.get_contractor_page_styles()

        return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Контрагент — {link_info.get('text', 'Информация')}</title>
    <style>{styles}</style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>Упрощённый отчёт</h1>
            <p>Контрагент: {link_info.get('text', 'Информация не найдена')}</p>
        </header>
        <main class="content">
            <!-- Сохранено: {now} | URL: {url} -->
            {html_content}
        </main>
        <footer class="footer">
            <p><strong>Парсер consultant-so.ru</strong></p>
        </footer>
    </div>
</body>
</html>"""

    @staticmethod
    def create_index_page(report: Dict[str, Any]) -> str:
        """Создать индексную страницу для одного ИНН."""
        now = get_current_datetime()
        cards = ""

        for contractor in report.get("found_contractors", []):
            si = contractor.get("search_info", {})
            status = contractor.get("status", "unknown")
            name = si.get(
                "text", f"Контрагент #{contractor.get('index', '?')}"
            )

            if status == "success":
                sc, st = "status-success", "Успешно"
            elif status == "error":
                sc, st = "status-error", "Ошибка"
            else:
                sc, st = "status-unknown", "Неизвестно"

            extras = ""
            if si.get("inn"):
                extras += f'<p><strong>ИНН:</strong> {si["inn"]}</p>'
            if si.get("ogrn"):
                extras += f'<p><strong>ОГРН:</strong> {si["ogrn"]}</p>'

            if status == "success" and contractor.get("html_file"):
                fn = os.path.basename(contractor["html_file"])
                btn = f'<a href="{fn}" class="btn" target="_blank">Открыть отчёт</a>'
            else:
                btn = '<button class="btn btn-secondary" disabled>Недоступен</button>'

            cards += f"""
                <article class="contractor-card">
                    <h3>{name}</h3>
                    <p>Статус: <span class="{sc}">{st}</span></p>
                    {extras}
                    {btn}
                </article>"""

        styles = HTMLStyles.get_index_page_styles()
        summary = report.get("summary", {})

        return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчёт по контрагентам — ИНН {report.get('search_inn', '')}</title>
    <style>{styles}</style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>Отчёт по контрагентам</h1>
            <p>Детальный анализ по ИНН <strong>{report.get('search_inn', '')}</strong></p>
        </header>

        <main class="content">
            <section class="summary">
                <h2>Сводная информация</h2>
                <div class="summary-grid">
                    <div class="summary-item">
                        <span class="summary-number">{summary.get('total_found', 0)}</span>
                        <div class="summary-label">Найдено контрагентов</div>
                    </div>
                    <div class="summary-item">
                        <span class="summary-number">{summary.get('pages_saved', 0)}</span>
                        <div class="summary-label">Сохранено страниц</div>
                    </div>
                    <div class="summary-item">
                        <span class="summary-number">{summary.get('errors', 0)}</span>
                        <div class="summary-label">Ошибок</div>
                    </div>
                </div>
            </section>

            <section>
                <h2>Детализация</h2>
                <div class="contractor-grid">{cards}</div>
            </section>
        </main>

        <footer class="footer">
            <p><strong>Парсер consultant-so.ru</strong></p>
            <p style="margin-top:15px;font-size:.85em;opacity:.8;">Отчёт создан: {now}</p>
        </footer>
    </div>
</body>
</html>"""

    @staticmethod
    def create_master_index_page(all_reports: Dict[str, Any]) -> str:
        """Создать общий индекс для нескольких ИНН."""
        cards = ""

        for inn, report in all_reports.get("reports_by_inn", {}).items():
            summary = report.get("summary", {})
            index_file = report.get("index_file", "")
            has_pages = summary.get("pages_saved", 0) > 0

            status_icon = "+" if has_pages else "-"
            status_text = "Обработан" if has_pages else "Не обработан"

            if index_file and os.path.exists(index_file):
                folder = os.path.basename(os.path.dirname(index_file))
                btn = (
                    f'<a href="{folder}/index.html" class="btn" '
                    f'target="_blank">Открыть отчёт по {inn}</a>'
                )
            else:
                btn = '<button class="btn btn-secondary" disabled>Недоступен</button>'

            cards += f"""
                <article class="inn-card">
                    <div class="inn-header">
                        <div class="inn-title">{status_icon} ИНН: {inn}</div>
                    </div>
                    <div class="inn-stats">
                        <p><strong>Статус:</strong> {status_text}</p>
                        <p><strong>Найдено:</strong> {summary.get('total_found', 0)}</p>
                        <p><strong>Сохранено:</strong> {summary.get('pages_saved', 0)}</p>
                        <p><strong>Ошибок:</strong> {summary.get('errors', 0)}</p>
                    </div>
                    {btn}
                </article>"""

        styles = HTMLStyles.get_master_index_styles()
        gs = all_reports.get("global_summary", {})

        return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Общий отчёт по всем ИНН</title>
    <style>{styles}</style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>Общий отчёт по всем ИНН</h1>
            <p>Сводная информация по всем обработанным ИНН</p>
        </header>

        <main class="content">
            <section class="summary">
                <h2>Общая статистика</h2>
                <div class="summary-grid">
                    <div class="summary-item">
                        <span class="summary-number">{all_reports.get('total_inn_searched', 0)}</span>
                        <div class="summary-label">Обработано ИНН</div>
                    </div>
                    <div class="summary-item">
                        <span class="summary-number">{gs.get('total_contractors_found', 0)}</span>
                        <div class="summary-label">Найдено контрагентов</div>
                    </div>
                    <div class="summary-item">
                        <span class="summary-number">{gs.get('total_pages_saved', 0)}</span>
                        <div class="summary-label">Сохранено страниц</div>
                    </div>
                    <div class="summary-item">
                        <span class="summary-number">{gs.get('total_errors', 0)}</span>
                        <div class="summary-label">Ошибок</div>
                    </div>
                </div>
            </section>

            <section class="inn-section">
                <h2>Отчёты по ИНН</h2>
                <div class="inn-grid">{cards}</div>
            </section>
        </main>

        <footer>
            <p><strong>Парсер consultant-so.ru — отчёт создан автоматически</strong></p>
            <p style="margin-top:15px;font-size:.9em;opacity:.8;">
                Дата: <strong>{all_reports.get('search_date', '')}</strong>
            </p>
        </footer>
    </div>
</body>
</html>"""
