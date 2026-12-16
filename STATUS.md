# STATUS: bike-maintenance-log-cli

## What was built

A local-first Python CLI tool (`bike-log`) for commuters and hobby cyclists who track **multiple bikes** (road, gravel, MTB, e-bike). Features:

- **Record rides**: `bike-log add-bike <name>` / `bike-log ride <date> <name> <distance_mi> [chain_mi] [tire_mi]`
- **Service notes**: `bike-log service <name> "<description>"`
- **Maintenance flags**: `bike-log maintenance-check [bike]` flags chain (default 1500 mi), tire (2000 mi), pad (3000 mi) due intervals
- **Cost per mile**: `bike-log cost-per-mile <name>` estimates chain / tires / pads cost per mile
- **Export**: `bike-log export-csv <file>` and `bike-log export-markdown <file>`
- **Summarize**: `bike-log summarize "<text>" [--endpoint http://localhost:11434/v1/messages]` — uses a local Ollama-compatible endpoint (default) to summarize service notes; works offline with a note if endpoint unavailable
- **Data persistence**: JSON stored at `~/.bike_maintenance_log.json` (overrideable via `BIKE_LOG_FILE` env var)

## How to run

```bash
# Install
python3 -m pip install -r requirements.txt   # pytest for testing

# First run — register bikes
python3 -m bike_maintenance.cli add-bike "Road"
python3 -m bike_maintenance.cli add-bike "Gravel"

# Record a ride
python3 -m bike_maintenance.cli ride 2026-06-01 "Road" 12.5 1600.0 1800.0

# Add a service note
python3 -m bike_maintenance.cli service "Road" "Chain replaced, new lube"

# Check upcoming maintenance
python3 -m bike_maintenance.cli maintenance-check "Road"

# Estimate cost per mile
python3 -m bike_maintenance.cli cost-per-mile "Road"

# Export
python3 -m bike_maintenance.cli export-csv rides.csv
python3 -m bike_maintenance.cli export-markdown report.md

# Summarize via local Ollama (or offline fallback)
python3 -m bike_maintenance.cli summarize "Chain snapped after 2500 mi"
```

## Verification results

- **25/25 unit/integration tests pass** (`pytest` suite in `tests/`)
- All CLI commands run successfully end-to-end (tested with temp file `.bikes.json`)
- JSON persistence loads/saves correctly
- Summarize endpoint correctly returns original text with offline note when endpoint unreachable
- No external API keys required; all processing is local-first

## Known gaps

- No graphical interface (CLI only)
- No web dashboard
- No cloud sync (data stays local JSON)
- Ollama summarization requires a running local Ollama server for full AI summary; otherwise prints original text with offline note
- Cost per mile uses fixed config rates; does not auto-adjust based on actual parts purchased
- Export formats could include more detail (e.g., per-bike ride summaries)

## Who this is for

Commuters and hobby cyclists who own two or more bikes and want a simple, scriptable, privacy-respecting way to track mileage, wear intervals, service history, and cost estimates — all running offline on a laptop or single-board computer.

**Education only.** No API keys, no secrets, no personal data collected.
