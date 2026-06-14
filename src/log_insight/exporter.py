from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def export_data(data: Any, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.suffix.lower() == ".csv":
        _export_csv(data, output_path)
        return

    output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _export_csv(data: Any, output_path: Path) -> None:
    if isinstance(data, list):
        rows = data
    elif isinstance(data, dict):
        rows = _summary_to_rows(data)
    else:
        rows = [{"value": data}]

    fieldnames = sorted({key for row in rows for key in row.keys()}) if rows else ["message"]
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows or [{"message": "No data"}])


def _summary_to_rows(summary: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for key, value in summary.items():
        if isinstance(value, dict):
            rows.extend({"section": key, "name": name, "count": count} for name, count in value.items())
        else:
            rows.append({"section": "summary", "name": key, "count": value})
    return rows
