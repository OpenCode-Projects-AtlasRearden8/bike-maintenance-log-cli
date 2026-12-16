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
pip install -r requirements.txt   # includes pytest, click (or just run python main.py)
python -m bike_maintenance.log --help
```

### Commute / Ride entry

```bash
python -m bike_maintenance.log add-bike "Road"
python -m bike_maintenance.log ride 2026-01-15 Road 12.5 250 350
```

- `add-bike <name>` registers a bike name (e.g., "Road", "Gravel").
- `ride <date> <name> <distance_mi> [chain_at_mi] [tire_at_mi]`
  - `distance_mi`: total miles for the ride.
  - `chain_at_mi`: miles since last chain change (optional).
  - `tire_at_mi`: miles since last full tire rotation (optional).
- `service <name> "<text>"` appends a service-note line (e.g., "Chain replaced, new lube").

### Check maintenance

```bash
python -m bike_maintenance.log maintenance check Road Gravel
```

Shows which bikes have a due task within the next interval.

### Cost estimate

```bash
python -m bike_maintenance.log cost per-mile Road
```

Prints estimated part cost per mile (chain, tires, pads).

### Export

```bash
python -m bike_maintenance.log export-csv out.csv
python -m bike_maintenance.log export-markdown out.md
```

### Summarize service notes (local Ollama, default endpoint)

```bash
python -m bike_maintenance.log summarize "Chain snapped after 2,500 mi"
```

Posts text to the configured Ollama-compatible endpoint (default: `http://localhost:11434/v1/messages`). No API keys needed; works offline when Ollama is running locally.

## Configuration

Edit `config.yaml` (defaults below) before first run:

```yaml
intervals:
  chain_mi: 1500
  tires_mi: 2000
  pad_mi: 3000
costs_per_mile:
  chain_set: 25
  tire_replacement: 40
  pad_replacement: 60
notes_endpoint: http://localhost:11434/v1/messages
```

## Usage Section (copy-paste commands)

```bash
# Register bikes
python -m bike_maintenance.log add-bike "Road"
python -m bike_maintenance.log add-bike "Gravel"

# Record a ride
python -m bike_maintenance.log ride 2026-06-02 Road 18.4 1200 1800

# Add a service note
python -m bike_maintenance.log service "Road" "Chain replaced, new lube, 1500 mi"

# Flag upcoming maintenance
python -m bike_maintenance.log maintenance check Road

# Estimate cost per mile
python -m bike_maintenance.log cost per-mile Road

# Export
python -m bike_maintenance.log export-csv rides.csv
python -m bike_maintenance.log export-markdown report.md

# Local Ollama summary of service notes
python -m bike_maintenance.log summarize "Chain snapped after 2,500 mi"
```

## Education

This tool teaches basic data tracking, interval planning, and free local AI assistance. All features are beginner-friendly; no personal data or API keys are stored.

## Credits

Bookkeeping and publishing credits go to **Asdale Dynamics, LLC**. This project is built under the MIT license.
