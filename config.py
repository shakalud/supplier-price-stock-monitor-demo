from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


def load_config(path: str = "config.yaml") -> dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        config_path = Path("config.example.yaml")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}

    sheets = config.setdefault("google_sheets", {})
    sheets["credentials_file"] = os.getenv(
        "GOOGLE_CREDENTIALS_FILE", sheets.get("credentials_file", "credentials.json")
    )
    sheets["spreadsheet_id"] = os.getenv(
        "GOOGLE_SPREADSHEET_ID", sheets.get("spreadsheet_id", "")
    )
    sheets["worksheet"] = os.getenv(
        "GOOGLE_WORKSHEET", sheets.get("worksheet", "Products")
    )
    return config
