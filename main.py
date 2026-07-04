from __future__ import annotations

import argparse
import json

from logging_setup import configure_logging
from runner.job import run_job
from runner.scheduler import run_scheduler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Supplier price and stock monitor demo")
    parser.add_argument("--mode", choices=("csv", "sheets"), default="csv")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--schedule", action="store_true", help="Run the daily scheduler loop")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    configure_logging()
    if args.schedule:
        run_scheduler(mode=args.mode, config_path=args.config, limit=args.limit)
        return 0
    summary = run_job(mode=args.mode, limit=args.limit, config_path=args.config)
    print(json.dumps(summary, indent=2))
    return 0 if summary["error_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
