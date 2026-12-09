"""asciitable — aligned terminal tables (ASCII / Markdown / Unicode)."""

from .table import render_table, table_from_csv, table_from_dicts, rows_from_json

__version__ = "0.2.0"

__all__ = ["render_table", "table_from_csv", "table_from_dicts", "rows_from_json", "__version__"]
