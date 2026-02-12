"""
CSS-стили для HTML-отчётов.

Принцип единственной ответственности (SRP): модуль содержит
исключительно определения CSS-стилей для разных типов страниц.
"""


class HTMLStyles:
    """Централизованное хранилище CSS-стилей."""

    @staticmethod
    def get_base_styles() -> str:
        """Базовые стили, общие для всех страниц."""
        return """
        :root {
            --primary-color: #2c3e50;
            --secondary-color: #34495e;
            --accent-color: #3498db;
            --background-color: #f8f9fa;
            --surface-color: #ffffff;
            --text-primary: #2c3e50;
            --text-secondary: #6c757d;
            --text-muted: #adb5bd;
            --border-color: #dee2e6;
            --border-light: #e9ecef;
            --shadow-light: rgba(0, 0, 0, 0.05);
            --shadow-medium: rgba(0, 0, 0, 0.1);
            --shadow-strong: rgba(0, 0, 0, 0.15);
            --success-color: #28a745;
            --error-color: #dc3545;
            --warning-color: #ffc107;
            --info-color: #17a2b8;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }
        html { scroll-behavior: smooth; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.7;
            color: var(--text-primary);
            background: var(--background-color);
            font-size: 16px;
            -webkit-font-smoothing: antialiased;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: var(--surface-color);
            min-height: 100vh;
            box-shadow: 0 0 30px var(--shadow-light);
        }

        .header {
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
            color: white !important;
            padding: 40px 35px;
            box-shadow: 0 2px 10px var(--shadow-medium);
        }

        .header * { color: white !important; }

        .header h1 {
            font-size: 1.75em;
            font-weight: 600;
            margin-bottom: 20px;
            text-shadow: 0 1px 2px rgba(0,0,0,0.3);
        }

        .header p { opacity: 0.95; font-size: 1em; margin-bottom: 15px; }

        .content { padding: 50px 40px; min-height: calc(100vh - 200px); }

        .btn, .button, a[class*="btn"] {
            display: inline-flex; align-items: center; justify-content: center;
            padding: 12px 24px; background: var(--primary-color);
            color: white !important; text-decoration: none !important;
            border-radius: 6px; font-weight: 500; font-size: 0.9em;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            margin: 5px 5px 5px 0; border: none; cursor: pointer;
            min-height: 44px; box-shadow: 0 2px 4px var(--shadow-light);
        }

        .btn:hover, .button:hover, a[class*="btn"]:hover {
            background: var(--secondary-color);
            transform: translateY(-2px);
            box-shadow: 0 4px 12px var(--shadow-medium);
        }

        .btn-secondary { background: var(--border-color); color: var(--text-primary) !important; }
        .btn-secondary:hover { background: var(--text-muted); color: white !important; }

        h1, h2, h3, h4, h5, h6 {
            color: var(--text-primary); font-weight: 700;
            margin: 40px 0 20px 0; line-height: 1.3;
        }

        h1 { font-size: 2.2em; }
        h2 { font-size: 1.7em; }
        h3 { font-size: 1.4em; }

        p { margin: 20px 0; line-height: 1.8; font-size: 16px; }

        a {
            color: var(--accent-color); text-decoration: underline;
            text-underline-offset: 2px; transition: all 0.2s ease;
        }
        a:hover { color: var(--primary-color); }

        ul, ol { margin: 20px 0; padding-left: 30px; }
        li { margin: 12px 0; font-size: 15px; line-height: 1.6; }

        details {
            background: var(--background-color);
            border: 1px solid var(--border-color);
            border-radius: 8px; margin: 20px 0;
            box-shadow: 0 2px 4px var(--shadow-light);
        }
        details[open] { border-color: var(--primary-color); }

        summary {
            background: var(--primary-color); color: white;
            padding: 15px 20px; border-radius: 7px; cursor: pointer;
            font-weight: 600; font-size: 1.1em; list-style: none;
        }
        summary::-webkit-details-marker { display: none; }
        summary:hover { background: var(--secondary-color); }
        details[open] summary { border-bottom-left-radius: 0; border-bottom-right-radius: 0; }
        details > *:not(summary) { padding: 20px; }

        table {
            width: 100%; border-collapse: collapse;
            margin: 25px 0; border: 1px solid var(--border-color); font-size: 13px;
        }
        th {
            background: var(--background-color); padding: 12px 15px;
            text-align: left; font-weight: 600; border-bottom: 2px solid var(--border-color);
            font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px;
        }
        td { padding: 12px 15px; border-bottom: 1px solid var(--border-light); vertical-align: top; }
        tr:nth-child(even) { background: var(--background-color); }
        tr:hover { background: #ecf0f1; }

        @media (max-width: 768px) {
            .container { margin: 0; box-shadow: none; }
            .header { padding: 25px 20px; }
            .content { padding: 30px 20px; }
            .btn { padding: 14px 20px; width: 100%; margin: 8px 0; }
        }
        """

    @staticmethod
    def get_contractor_page_styles() -> str:
        """Стили для страницы контрагента."""
        return HTMLStyles.get_base_styles() + """
        .header-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 25px; margin-top: 25px; padding: 20px 0;
        }

        .header-item {
            display: flex; align-items: center; font-size: 1.1em;
            padding: 18px 25px; background: rgba(255,255,255,0.12);
            border-radius: 12px; border: 2px solid rgba(255,255,255,0.2);
        }
        .header-item:hover { background: rgba(255,255,255,0.18); transform: translateY(-2px); }

        .header-label { font-weight: 500; margin-right: 12px; opacity: 0.9; min-width: 80px; }
        .header-value {
            font-weight: 700;
            font-family: 'SF Mono', Monaco, 'Cascadia Code', monospace;
            background: rgba(255,255,255,0.25); padding: 10px 18px;
            border-radius: 8px; border: 2px solid rgba(255,255,255,0.4);
        }

        .content-section {
            margin: 60px 0; padding: 45px; background: var(--surface-color);
            border-radius: 16px; border: 1px solid var(--border-light);
            box-shadow: 0 5px 25px var(--shadow-medium);
        }
        .content-section:hover { transform: translateY(-2px); box-shadow: 0 8px 35px var(--shadow-strong); }
        .content-section::before {
            content: ''; position: absolute; top: 0; left: 0; right: 0;
            height: 6px; background: linear-gradient(90deg, var(--accent-color), var(--primary-color));
            border-radius: 16px 16px 0 0;
        }

        .footer {
            background: var(--background-color); padding: 30px 35px;
            border-top: 1px solid var(--border-color);
            text-align: center; color: var(--text-secondary); font-size: 0.9em;
        }
        .footer p { margin: 8px 0; }
        .footer a { color: var(--accent-color); word-break: break-all; }

        @media (max-width: 768px) {
            .header-grid { grid-template-columns: 1fr; gap: 15px; }
            .content-section { padding: 20px; margin: 30px 0; }
        }
        """

    @staticmethod
    def get_index_page_styles() -> str:
        """Стили для индексной страницы."""
        return HTMLStyles.get_base_styles() + """
        .container { max-width: 1400px; }
        .header { padding: 50px 35px; }
        .header h1 { font-size: 2.5em; margin-bottom: 12px; }

        .summary {
            background: linear-gradient(135deg, var(--secondary-color) 0%, var(--primary-color) 100%);
            color: white; padding: 40px; border-radius: 12px;
            margin-bottom: 50px; box-shadow: 0 4px 20px var(--shadow-medium);
        }
        .summary * { position: relative; z-index: 1; }
        .summary h2 { color: white; border: none; margin-bottom: 30px; font-size: 1.6em; }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 25px;
        }
        .summary-item {
            background: rgba(255,255,255,0.15); padding: 25px;
            border-radius: 8px; text-align: center;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .summary-item:hover { transform: translateY(-2px); background: rgba(255,255,255,0.2); }
        .summary-number { font-size: 2.5em; font-weight: 700; display: block; margin-bottom: 10px; }
        .summary-label { font-size: 0.9em; opacity: 0.9; font-weight: 500; }

        .contractor-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px; margin-top: 40px;
        }
        .contractor-card {
            background: var(--surface-color); border: 1px solid var(--border-light);
            border-radius: 12px; padding: 30px;
            box-shadow: 0 2px 8px var(--shadow-light);
        }
        .contractor-card:hover {
            box-shadow: 0 8px 25px var(--shadow-medium);
            transform: translateY(-4px); border-color: var(--accent-color);
        }
        .contractor-card h3 { color: var(--primary-color); margin-bottom: 15px; font-size: 1.2em; }
        .contractor-card p { color: var(--text-secondary); margin-bottom: 20px; }

        .status-success { color: var(--success-color); font-weight: 600; }
        .status-error { color: var(--error-color); font-weight: 600; }
        .status-unknown { color: var(--text-muted); font-weight: 500; }

        @media (max-width: 768px) {
            .contractor-grid { grid-template-columns: 1fr; }
            .contractor-card { padding: 25px 20px; }
        }
        """

    @staticmethod
    def get_master_index_styles() -> str:
        """Стили для общего индекса."""
        return HTMLStyles.get_base_styles() + """
        .container { max-width: 1600px; }
        .header {
            padding: 60px 35px;
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 50%, var(--accent-color) 100%);
        }
        .header h1 { font-size: 2.8em; text-shadow: 0 2px 4px rgba(0,0,0,0.3); }

        .summary {
            background: linear-gradient(135deg, var(--secondary-color) 0%, var(--primary-color) 100%);
            color: white; padding: 50px; border-radius: 12px;
            margin-bottom: 60px; box-shadow: 0 6px 30px var(--shadow-medium);
        }
        .summary * { position: relative; z-index: 1; }
        .summary h2 { color: white; border: none; margin-bottom: 35px; font-size: 1.8em; }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 30px;
        }
        .summary-item {
            background: rgba(255,255,255,0.15); padding: 30px;
            border-radius: 10px; text-align: center;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .summary-item:hover { transform: translateY(-3px); background: rgba(255,255,255,0.25); }
        .summary-number { font-size: 3em; font-weight: 800; display: block; margin-bottom: 12px; }
        .summary-label { font-size: 1em; opacity: 0.95; font-weight: 500; }

        .inn-section { margin: 50px 0; }
        .inn-section h2 {
            font-size: 2em; color: var(--primary-color);
            margin-bottom: 35px; text-align: center;
        }

        .inn-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
            gap: 30px;
        }
        .inn-card {
            background: var(--surface-color); border: 1px solid var(--border-light);
            border-radius: 12px; padding: 35px;
            box-shadow: 0 3px 10px var(--shadow-light);
        }
        .inn-card:hover {
            box-shadow: 0 10px 30px var(--shadow-medium);
            transform: translateY(-5px); border-color: var(--accent-color);
        }
        .inn-header { margin-bottom: 25px; }
        .inn-title {
            font-size: 1.4em; font-weight: 700; color: var(--primary-color);
            font-family: 'SF Mono', Monaco, 'Cascadia Code', monospace;
        }
        .inn-stats { margin-bottom: 25px; }
        .inn-stats p { margin: 8px 0; color: var(--text-secondary); font-size: 0.95em; }
        .inn-stats strong { color: var(--text-primary); font-weight: 600; }

        footer {
            background: var(--background-color); padding: 40px 35px;
            text-align: center; color: var(--text-secondary);
            border-top: 1px solid var(--border-color); margin-top: 60px;
        }
        footer p { margin: 10px 0; }
        footer strong { color: var(--primary-color); }

        @media (max-width: 768px) {
            .inn-grid { grid-template-columns: 1fr; }
            .inn-card { padding: 25px 20px; }
        }
        """
