"""Command-line interface for Bike Maintenance Log."""

import argparse
import os
import sys
from typing import List, Optional

from .storage import Storage
from .logic import MaintenancePlanner, DEFAULT_ENDPOINT, summarize_with_endpoint


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bike-log",
        description="Local-first CLI to track rides, mileage, chain/tire wear, "
                    "and service history across multiple bikes.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-bike", help="Register a bike name")
    p.add_argument("name", help="Bike name (e.g., Road, Gravel)")

    p = sub.add_parser("ride", help="Record a ride")
    p.add_argument("date", help="Ride date (YYYY-MM-DD)")
    p.add_argument("name", help="Bike name")
    p.add_argument("distance", type=float, help="Distance in miles")
    p.add_argument("chain_miles", type=float, nargs="?", default=None,
                   help="Absolute chain wear after this ride (optional)")
    p.add_argument("tire_miles", type=float, nargs="?", default=None,
                   help="Absolute tire wear after this ride (optional)")

    p = sub.add_parser("service", help="Add a service/maintenance note")
    p.add_argument("name", help="Bike name")
    p.add_argument("description", help="Service note text")

    p = sub.add_parser("maintenance-check", help="Flag upcoming maintenance")
    p.add_argument("name", nargs="?", help="Bike name (omit to check all bikes)")
    p.add_argument("--chain-mi", type=int, default=1500)
    p.add_argument("--tires-mi", type=int, default=2000)
    p.add_argument("--pads-mi", type=int, default=3000)

    p = sub.add_parser("cost-per-mile", help="Estimate cost per mile")
    p.add_argument("name", help="Bike name")
    p.add_argument("--chain-cost", type=float, default=25.0)
    p.add_argument("--tire-cost", type=float, default=40.0)
    p.add_argument("--pad-cost", type=float, default=60.0)
    p.add_argument("--chain-interval", type=int, default=1500)
    p.add_argument("--tires-interval", type=int, default=2000)
    p.add_argument("--pads-interval", type=int, default=3000)

    p = sub.add_parser("export-csv", help="Export rides to CSV")
    p.add_argument("file", help="Output file path")

    p = sub.add_parser("export-markdown", help="Export rides to Markdown")
    p.add_argument("file", help="Output file path")

    p = sub.add_parser("summarize", help="Summarize service notes via local endpoint")
    p.add_argument("text", help="Service note text to summarize")
    p.add_argument("--endpoint", default=DEFAULT_ENDPOINT,
                   help="OpenAI-compatible endpoint URL (default Ollama)")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    path = os.environ.get("BIKE_LOG_FILE")
    storage = Storage(path=path)
    planner = MaintenancePlanner(storage.load())

    if args.command == "add-bike":
        ok = planner.add_bike(args.name)
        storage.save(planner.bikes)
        if not ok:
            print(f"Bike '{args.name}' already exists.")
            return 1
        print(f"Added bike '{args.name}'.")
        return 0

    if args.command == "ride":
        ok = planner.add_ride(
            args.name, args.date, args.distance,
            chain_miles=args.chain_miles, tire_miles=args.tire_miles,
        )
        storage.save(planner.bikes)
        if not ok:
            print(f"Bike '{args.name}' not found.")
            return 1
        print(
            f"Ride logged for '{args.name}' on {args.date}: "
            f"{args.distance} mi"
            + (f", chain wear {args.chain_miles}" if args.chain_miles is not None else "")
            + (f", tire wear {args.tire_miles}" if args.tire_miles is not None else "")
        )
        return 0

    if args.command == "service":
        ok = planner.add_service(args.name, planner.today(), args.description)
        storage.save(planner.bikes)
        if not ok:
            print(f"Bike '{args.name}' not found.")
            return 1
        print(f"Service note added for '{args.name}'.")
        return 0

    if args.command == "maintenance-check":
        bikes = [args.name] if args.name else list(planner.bikes.keys())
        any_due = False
        for name in bikes:
            tasks = planner.check_maintenance(
                name, chain_mi=args.chain_mi, tires_mi=args.tires_mi, pads_mi=args.pads_mi
            )
            if tasks:
                any_due = True
                print(f"{name} is due:")
                for task in tasks:
                    print(f"  - {task}")
        if not any_due:
            if args.name:
                print(f"{args.name}: no maintenance due yet.")
            else:
                print("No bikes have maintenance due yet.")
        return 0

    if args.command == "cost-per-mile":
        result = planner.cost_per_mile(
            args.name,
            chain_cost=args.chain_cost,
            tire_cost=args.tire_cost,
            pad_cost=args.pad_cost,
            chain_mi=args.chain_interval,
            tires_mi=args.tires_interval,
            pads_mi=args.pads_interval,
        )
        if not result:
            print(f"Bike '{args.name}' not found.")
            return 1
        print(
            f"{args.name} estimated cost per mile: "
            f"chain ${result['chain']:.2f}, tires ${result['tires']:.2f}, "
            f"pads ${result['pads']:.2f}, total ${result['total']:.2f}/mi"
        )
        return 0

    if args.command == "export-csv":
        text = planner.export_csv()
        with open(args.file, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"Exported CSV to {args.file}")
        return 0

    if args.command == "export-markdown":
        text = planner.export_markdown()
        with open(args.file, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"Exported Markdown to {args.file}")
        return 0

    if args.command == "summarize":
        summary = summarize_with_endpoint(args.text, args.endpoint)
        print(summary)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
