"""Command-line tool and CSV/JSON helpers for Vaigai Parcel Service (VPS)."""

import argparse
import csv
import json
from pathlib import Path
import sys

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Gemini), checked by me
def load_bookings(path):
    """Load parcel bookings from CSV, returning (hub, rejected) with exact file line numbers."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        for line_no, row in enumerate(reader, start=1):
            if line_no == 1:
                continue
            if not row or all(cell.strip() == "" for cell in row):
                continue

            cleaned = [cell.strip() for cell in row]
            if len(cleaned) != 5:
                rejected.append(
                    {"line": line_no, "reason": f"Expected 5 values, got {len(cleaned)}"}
                )
                continue

            parcel_id, sender, destination, weight_text, service = cleaned
            try:
                weight_kg = float(weight_text)
            except ValueError:
                rejected.append(
                    {"line": line_no, "reason": f"Weight is not a number: {weight_text!r}"}
                )
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as exc:
                rejected.append({"line": line_no, "reason": str(exc)})

    return hub, rejected


def _load_roads(path):
    """Load road edges from CSV and return the undirected graph."""
    rows = []
    with open(path, mode="r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append((row["from"].strip(), row["to"].strip(), int(row["km"].strip())))
    return build_graph(rows)


def _cmd_summary(bookings_path):
    """Print the 4-line summary for a bookings CSV file."""
    hub, rejected = load_bookings(bookings_path)
    service_counts = {"express": 0, "fragile": 0, "standard": 0}
    for parcel in hub:
        service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1

    service_summary = ", ".join(
        f"{name}={service_counts[name]}" for name in sorted(service_counts)
    )
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {service_summary}")
    return 0


def _cmd_export(bookings_path, output_path):
    """Export valid bookings and rejected rows to JSON."""
    hub, rejected = load_bookings(bookings_path)
    payload = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],
    }

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, mode="w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)

    print(f"Wrote {output_path} ({len(hub)} parcels)")
    return 0


def _cmd_route(start_town, end_town, roads_path):
    """Find and print the shortest route between two towns."""
    graph = _load_roads(roads_path)
    total_km, path = shortest_route(graph, start_town, end_town)
    if total_km is None:
        print(f"No route from {start_town} to {end_town}")
    else:
        print(f"{' -> '.join(path)} ({total_km} km)")
    return 0


def _build_parser():
    """Build the argparse CLI parser for vps.py."""
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service (VPS) CLI tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Summarize a bookings CSV file")
    summary_parser.add_argument("bookings_csv", help="Path to bookings CSV file")

    export_parser = subparsers.add_parser("export", help="Export bookings report as JSON")
    export_parser.add_argument("bookings_csv", help="Path to bookings CSV file")
    export_parser.add_argument("output_json", help="Path to output JSON file")

    route_parser = subparsers.add_parser("route", help="Find shortest route between two towns")
    route_parser.add_argument("start_town", help="Origin town name")
    route_parser.add_argument("end_town", help="Destination town name")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv",
        help="Path to roads CSV file (default: data/roads.csv)",
    )

    return parser


def main(argv=None):
    """Run the VPS CLI and return an exit code (0 on success, 1 on error)."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            return _cmd_summary(args.bookings_csv)
        if args.command == "export":
            return _cmd_export(args.bookings_csv, args.output_json)
        if args.command == "route":
            return _cmd_route(args.start_town, args.end_town, args.roads)
    except FileNotFoundError as exc:
        missing = exc.filename or getattr(args, "bookings_csv", None) or getattr(args, "roads", "")
        print(f"Error: file not found: {missing}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
