#!/usr/bin/env python3
"""Normalize dd-license-attribution CSV to OSPO column layout."""

from __future__ import annotations

import ast
import csv
import sys
from pathlib import Path


def flatten_field(value: str) -> str:
    value = value.strip()
    if not value:
        return ""
    if value.startswith("["):
        try:
            parsed = ast.literal_eval(value)
        except (SyntaxError, ValueError):
            return value
        if isinstance(parsed, list):
            parts = [str(item).strip() for item in parsed if str(item).strip()]
            return "; ".join(parts)
    return value


def normalize(in_path: Path, out_path: Path) -> None:
    with in_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            key_map = {k.lower(): v for k, v in row.items()}
            rows.append(
                {
                    "Component": key_map.get("component", ""),
                    "Origin": key_map.get("origin", ""),
                    "License": flatten_field(key_map.get("license", "")),
                    "Copyright": flatten_field(key_map.get("copyright", "")),
                }
            )

    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["Component", "Origin", "License", "Copyright"],
            quoting=csv.QUOTE_MINIMAL,
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "Usage: normalize-license-3rdparty-csv.py <input.csv> <output.csv>",
            file=sys.stderr,
        )
        return 1
    normalize(Path(sys.argv[1]), Path(sys.argv[2]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())