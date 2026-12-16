# Bike Maintenance Log CLI

A local-first Python command-line tool for commuters and hobby cyclists who track **multiple bikes** (road, gravel, MTB, e-bike). It records rides, mileage, chain & tire wear, service history, flags upcoming maintenance by interval, estimates cost per mile, and can export CSV or Markdown.

## Problem

Commuters and hobby cyclists own two or more bikes but keep ride logs scattered across Strava, Google Sheets, or paper notes. Chain replacements are missed because they only track raw mileage, so brakes and tires fail unexpectedly and emergency repairs blow the budget.

## Who

Daily commuters and weekend hobby cyclists who drive a road bike, a gravel bike, and/or an MTB/e-bike, each tracked separately.

## Today

They manually enter rides into Strava, jot service details in disconnected notes, and forget interval-based tasks (e.g., "change chain at 2,400 mi"). Result: surprise failures, overspending on emergency parts, and no unified view of which bike needs what work next.

## Alternatives

1. **BikePro** (mobile) – tracks service but no multi-bike mileage aggregation, no cost-per-mile, no local LLM summarization, subscription required.
2. **Golden Cheetah** (desktop) – powerful but steep learning curve, desktop-only, no natural-language note summarization, no easy CSV export.

## Why this wins

Single local-first CLI that aggregates all bikes' rides, computes chain/tire-wear intervals, flags upcoming maintenance, calculates estimated cost per mile, supports CSV/Markdown export, and optionally summarizes messy service notes via a local Ollama endpoint (no cloud keys, education-only).

## Quick Start

```bash
# Run from repo root; src/ layout needs PYTHONPATH
PYTHONPATH=src python3 -m bike_maintenance.cli --help
```

### Commute / Ride entry

```bash
PYTHONPATH=src python3 -m bike_maintenance.cli add-bike "Road"
PYTHONPATH=src python3 -m bike_maintenance.cli ride 2026-01-15 Road 12.5 250 350
```

- `add-bike <name>` registers a bike name (e.g., "Road", "Gravel").
- `ride <date> <name> <distance_mi> [chain_at_mi] [tire_at_mi]`
  - `distance_mi`: total miles for the ride.
  - `chain_at_mi`: absolute chain wear after this ride (optional).
  - `tire_at_mi`: absolute tire wear after this ride (optional).
- `service <name> "<text>"` appends a service-note line (e.g., "Chain replaced, new lube").

### Check maintenance

```bash
PYTHONPATH=src python3 -m bike_maintenance.cli maintenance-check Road
```

Shows which bikes have a due task within the next interval.

### Cost estimate

```bash
PYTHONPATH=src python3 -m bike_maintenance.cli cost-per-mile Road
```

Prints estimated part cost per mile (chain, tires, pads).

### Export

```bash
PYTHONPATH=src python3 -m bike_maintenance.cli export-csv out.csv
PYTHONPATH=src python3 -m bike_maintenance.cli export-markdown out.md
```

### Summarize service notes (local Ollama, default endpoint)

```bash
PYTHONPATH=src python3 -m bike_maintenance.cli summarize "Chain snapped after 2,500 mi"
```

Posts text to the configured Ollama-compatible endpoint (default: `http://localhost:11434/v1/messages`). No API keys needed; works offline when Ollama is running locally.

## Configuration

No config file needed; intervals and costs have sensible defaults. Override via CLI flags (e.g., `--chain-mi 1500`) or environment variable `BIKE_LOG_FILE` to change the JSON data file location.

## Usage Section (copy-paste commands)

```bash
# Register bikes
PYTHONPATH=src python3 -m bike_maintenance.cli add-bike "Road"
PYTHONPATH=src python3 -m bike_maintenance.cli add-bike "Gravel"

# Record a ride
PYTHONPATH=src python3 -m bike_maintenance.cli ride 2026-06-02 Road 18.4 1200 1800

# Add a service note
PYTHONPATH=src python3 -m bike_maintenance.cli service "Road" "Chain replaced, new lube, 1500 mi"

# Flag upcoming maintenance
PYTHONPATH=src python3 -m bike_maintenance.cli maintenance-check Road

# Estimate cost per mile
PYTHONPATH=src python3 -m bike_maintenance.cli cost-per-mile Road

# Export
PYTHONPATH=src python3 -m bike_maintenance.cli export-csv rides.csv
PYTHONPATH=src python3 -m bike_maintenance.cli export-markdown report.md

# Local Ollama summary of service notes
PYTHONPATH=src python3 -m bike_maintenance.cli summarize "Chain snapped after 2,500 mi"
```

## Education

This tool teaches basic data tracking, interval planning, and free local AI assistance. All features are beginner-friendly; no personal data or API keys are stored.

## Credits

Bookkeeping and publishing credits go to **Asdale Dynamics, LLC**. This project is built under the MIT license.