#!/usr/bin/env python3
"""Normalize dd-license-attribution CSV to OSPO column layout."""

from __future__ import annotations

import ast
import csv
import sys
from pathlib import Path


def canonical_origin(component: str, origin: str) -> str:
    component = component.strip()
    origin = origin.strip()
    if not origin:
        return component
    if origin.startswith("npm:"):
        return component
    if origin.startswith("git+") or origin.startswith("git://"):
        return component
    if "github.com" in origin:
        return component
    if origin.startswith("https://reactjs.org"):
        return component
    return origin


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


def normalize(in_paths: list[Path], out_path: Path) -> None:
    seen: set[tuple[str, str, str, str]] = set()
    rows = []
    for in_path in in_paths:
        with in_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                key_map = {k.lower(): v for k, v in row.items()}
                component = (
                    key_map.get("component", "") or key_map.get("Component", "")
                ).strip()
                origin = canonical_origin(
                    component,
                    key_map.get("origin", "") or key_map.get("Origin", ""),
                )
                license_name = flatten_field(key_map.get("license", ""))
                copyright_text = flatten_field(key_map.get("copyright", ""))
                dedup_key = (component, origin, license_name, copyright_text)
                if not component or dedup_key in seen:
                    continue
                seen.add(dedup_key)
                rows.append(
                    {
                        "Component": component,
                        "Origin": origin,
                        "License": license_name,
                        "Copyright": copyright_text,
                    }
                )

    rows.sort(
        key=lambda row: (
            row["Component"],
            row["Origin"],
            row["License"],
            row["Copyright"],
        )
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
    if len(sys.argv) < 3:
        print(
            "Usage: normalize-license-3rdparty-csv.py <input.csv> [input2.csv ...] <output.csv>",
            file=sys.stderr,
        )
        return 1
    in_paths = [Path(arg) for arg in sys.argv[1:-1]]
    out_path = Path(sys.argv[-1])
    normalize(in_paths, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())