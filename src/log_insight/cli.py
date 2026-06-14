from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analyzer import entries_to_dicts, filter_entries, summarize
from .exporter import export_data
from .parser import parse_lines


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="log-insight",
        description="Analyze system or server logs and extract useful insights.",
    )
    parser.add_argument("log_file", type=Path, help="Path to the log file to analyze.")
    parser.add_argument("--level", help="Show only logs matching a level, e.g. ERROR or INFO.")
    parser.add_argument("--ip", help="Show only logs from a specific IP address.")
    parser.add_argument("--contains", help="Show only log lines containing this text.")
    parser.add_argument("--errors-only", action="store_true", help="Show only error logs or 5xx responses.")
    parser.add_argument("--show", action="store_true", help="Print filtered log lines after the summary.")
    parser.add_argument("--top", type=int, default=10, help="Number of top IPs and paths to include.")
    parser.add_argument("--export", type=Path, help="Export summary to .json or .csv.")
    parser.add_argument("--export-filtered", type=Path, help="Export filtered log entries to .json or .csv.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if not args.log_file.exists():
        raise SystemExit(f"Log file not found: {args.log_file}")

    with args.log_file.open("r", encoding="utf-8", errors="replace") as file:
        entries = list(parse_lines(file))

    filtered_entries = filter_entries(
        entries,
        level=args.level,
        ip_address=args.ip,
        contains=args.contains,
        errors_only=args.errors_only,
    )
    summary = summarize(filtered_entries, top=args.top)

    print(json.dumps(summary, indent=2))

    if args.show:
        print("\nFiltered log lines:")
        for entry in filtered_entries:
            print(f"{entry.line_number}: {entry.raw}")

    if args.export:
        export_data(summary, args.export)
        print(f"\nSummary exported to {args.export}")

    if args.export_filtered:
        export_data(entries_to_dicts(filtered_entries), args.export_filtered)
        print(f"Filtered entries exported to {args.export_filtered}")


if __name__ == "__main__":
    main()
