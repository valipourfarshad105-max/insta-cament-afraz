import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from .storage import get_report_path


COLUMNS = ["time", "search_text", "post_url", "comment", "status", "message"]


def ensure_report_file(path: Path = None) -> Path:
    path = path or get_report_path()
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
    return path


def append_report_row(row: Dict[str, str], path: Path = None) -> Path:
    path = ensure_report_file(path)
    safe = {k: row.get(k, "") for k in COLUMNS}
    with path.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writerow(safe)
    return path


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
