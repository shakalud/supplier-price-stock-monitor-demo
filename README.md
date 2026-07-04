# Supplier Price & Stock Monitor Demo

A sanitized portfolio project demonstrating a reusable Python pipeline for reading product URLs, normalizing price and stock data, and updating CSV files or Google Sheets on a daily schedule.

This repository contains an offline sample provider. It does not contain a production scraper, supplier-specific API endpoints, customer data, or anti-bot implementation.

## Features

- Python 3.11 application with a small, beginner-readable module structure.
- Local CSV mode for safe offline demonstrations.
- Google Sheets mode using a service account.
- Batched Sheet writes instead of one API write per product.
- Per-product error isolation and a last-run summary.
- Structured JSON logging.
- Daily scheduler with configurable time zone.
- Docker and Docker Compose deployment examples.
- Example input and output using reserved `example.com` URLs.

## Architecture

```text
Input (CSV or Google Sheets column A)
                  |
                  v
          runner/job.py
                  |
                  v
      ProviderAdapter interface
                  |
                  v
   SampleProviderAdapter (offline mock)
                  |
                  v
Normalized ProductResult + per-URL errors
                  |
                  v
CSV output or one batched Google Sheets update
```

Key modules:

- `main.py` provides the CLI.
- `runner/job.py` owns orchestration, summaries, CSV I/O, and batched Sheets updates.
- `runner/scheduler.py` triggers a job once per day.
- `scraper/base.py` defines the provider interface.
- `scraper/sample_provider.py` supplies deterministic offline demo data.

The provider adapter is intentionally replaceable. A production integration should use an authorized API, export, feed, or site-specific implementation that complies with the target provider's terms.

## Google Sheet layout

The worksheet must have a header row and uses these columns:

| Column | Field |
| --- | --- |
| A | Product URL |
| B | Stock status |
| C | Price |
| D | Last checked (UTC) |
| E | Error |

The runner reads URLs from column A and sends the B:E result matrix with a batch update. This keeps API request counts low for larger URL lists.

## Local demo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config.example.yaml config.yaml
python main.py --mode csv --limit 3
```

On Windows, activate the environment with `.venv\Scripts\activate`.

The demo reads `sample_data/sample_urls.csv`, writes `output/results.csv`, and saves the latest summary to `storage/last_run.json`. Generated files are ignored by Git. A static output illustration is available at `sample_output/results.example.csv`.

## Google Sheets setup

1. Create a Google Cloud service account with Google Sheets API access.
2. Download its JSON credentials locally as `credentials.json`.
3. Share the target spreadsheet with the service account email.
4. Copy `.env.example` to `.env` and set `GOOGLE_SPREADSHEET_ID`.
5. Run `python main.py --mode sheets --limit 3`.

Never commit `.env` or `credentials.json`.

## VPS deployment example

For a small Ubuntu VPS with Docker installed:

```bash
git clone https://github.com/YOUR_USERNAME/supplier-price-stock-monitor-demo.git
cd supplier-price-stock-monitor-demo
cp .env.example .env
cp config.example.yaml config.yaml
docker compose build
docker compose up -d monitor
docker compose logs -f monitor
```

Run an immediate offline CSV test:

```bash
docker compose --profile tools run --rm one-shot
```

For Google Sheets deployment, place `credentials.json` on the VPS, restrict its file permissions, change the Compose command to `--mode sheets --schedule`, and keep the read-only credentials mount.

No ports are exposed because this application has no public web interface.

## Scheduler

Set `scheduler.daily_at` and `scheduler.timezone` in `config.yaml`. Start the process with:

```bash
python main.py --mode csv --schedule
```

The scheduler checks the clock every 30 seconds and launches at most one job per configured calendar day. For production, a system cron job is also a valid alternative:

```cron
0 6 * * * cd /opt/supplier-price-stock-monitor-demo && docker compose --profile tools run --rm one-shot
```

## Tech stack

- Python 3.11
- gspread and Google Auth
- Google Sheets API
- PyYAML
- Docker and Docker Compose
- Standard-library CSV, logging, scheduling, and data models

## Security notes

- Secrets, credentials, tokens, local configuration, runtime summaries, logs, caches, and generated output are excluded by `.gitignore`.
- `.env.example` contains names and empty placeholders only.
- The example URLs use the reserved `example.com` domain.
- Service account credentials should be mounted read-only and rotated if exposed.
- The project does not expose a port or public administration interface.

## Demo disclaimer

`SampleProviderAdapter` is a mock portfolio adapter. It generates reproducible values without making network requests and is not a real supplier integration. Customize or replace it for each authorized target site, API, export, or product feed.

## License

This demo project is released under the MIT License.
