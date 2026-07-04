from __future__ import annotations

import logging
from datetime import datetime
from time import sleep
from zoneinfo import ZoneInfo

from config import load_config
from runner.job import run_job

LOGGER = logging.getLogger(__name__)


def run_scheduler(mode: str, config_path: str, limit: int | None = None) -> None:
    config = load_config(config_path)
    settings = config.get("scheduler", {})
    run_time = str(settings.get("daily_at", "06:00"))
    zone = ZoneInfo(str(settings.get("timezone", "UTC")))
    last_run_date = None
    LOGGER.info("scheduler_started")
    while True:
        now = datetime.now(zone)
        if now.strftime("%H:%M") == run_time and last_run_date != now.date():
            run_job(mode=mode, limit=limit, config_path=config_path)
            last_run_date = now.date()
        sleep(30)
