from __future__ import annotations

import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep
from typing import Any

from config import load_config
from scraper.models import ProductResult
from scraper.sample_provider import SampleProviderAdapter

LOGGER = logging.getLogger(__name__)
CSV_FIELDS = ("url", "stock_status", "price", "currency", "checked_at", "error")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_csv_urls(path: Path, limit: int | None) -> list[str]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        urls = [row["url"].strip() for row in csv.DictReader(handle) if row.get("url", "").strip()]
    return urls[:limit] if limit is not None else urls


def _write_csv(path: Path, results: list[ProductResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(result.as_dict() for result in results)


def _read_sheet_urls(settings: dict[str, Any], limit: int | None):
    import gspread

    client = gspread.service_account(filename=settings["credentials_file"])
    worksheet = client.open_by_key(settings["spreadsheet_id"]).worksheet(settings["worksheet"])
    urls = [value.strip() for value in worksheet.col_values(1)[1:] if value.strip()]
    return worksheet, urls[:limit] if limit is not None else urls


def _batch_write_sheet(worksheet, results: list[ProductResult]) -> None:
    if not results:
        return
    values = [[r.stock_status, r.price, r.checked_at, r.error] for r in results]
    worksheet.batch_update([{"range": f"B2:E{len(values) + 1}", "values": values}])


def run_job(mode: str, limit: int | None = None, config_path: str = "config.yaml") -> dict[str, Any]:
    started_at = _now()
    started = monotonic()
    config = load_config(config_path)
    adapter = SampleProviderAdapter()
    delay = float(config.get("monitor", {}).get("delay_seconds", 0.2))
    last_error = ""
    LOGGER.info("job_started")

    if mode == "csv":
        csv_config = config["csv"]
        urls = _read_csv_urls(Path(csv_config["input_file"]), limit)
        output_target = csv_config["output_file"]
        worksheet = None
    elif mode == "sheets":
        worksheet, urls = _read_sheet_urls(config["google_sheets"], limit)
        output_target = f"google_sheets:{config['google_sheets']['worksheet']}"
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    results: list[ProductResult] = []
    for index, url in enumerate(urls):
        try:
            results.append(adapter.fetch(url))
        except Exception as exc:  # Adapter errors stay isolated per URL.
            last_error = str(exc)
            results.append(ProductResult(url=url, checked_at=_now(), error=last_error))
            LOGGER.exception("product_update_failed")
        if delay and index + 1 < len(urls):
            sleep(delay)

    if mode == "csv":
        _write_csv(Path(output_target), results)
    else:
        _batch_write_sheet(worksheet, results)

    error_count = sum(bool(result.error) for result in results)
    summary = {
        "started_at": started_at,
        "finished_at": _now(),
        "duration_seconds": round(monotonic() - started, 3),
        "total_urls": len(urls),
        "success_count": len(urls) - error_count,
        "error_count": error_count,
        "output_target": output_target,
        "last_error": last_error,
    }
    summary_path = Path("storage/last_run.json")
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    LOGGER.info("job_finished", extra={key: summary[key] for key in (
        "total_urls", "success_count", "error_count", "duration_seconds"
    )})
    return summary
