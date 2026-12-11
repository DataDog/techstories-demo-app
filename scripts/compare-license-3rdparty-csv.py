#!/usr/bin/env python3
"""Compare LICENSE-3rdparty.csv files on Component, Origin, and License."""

from __future__ import annotations

import csv
import sys
from pathlib import Path


def license_rows(path: Path) -> list[tuple[str, str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            rows.append(
                (
                    row.get("Component", "").strip(),
                    row.get("Origin", "").strip(),
                    row.get("License", "").strip(),
                )
            )
    return sorted(rows)


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "Usage: compare-license-3rdparty-csv.py <committed.csv> <generated.csv>",
            file=sys.stderr,
        )
        return 1

    left = license_rows(Path(sys.argv[1]))
    right = license_rows(Path(sys.argv[2]))
    if left == right:
        return 0

    only_left = set(left) - set(right)
    only_right = set(right) - set(left)
    if only_left:
        print("Only in committed file:", file=sys.stderr)
        for row in sorted(only_left)[:20]:
            print(row, file=sys.stderr)
        if len(only_left) > 20:
            print(f"... and {len(only_left) - 20} more", file=sys.stderr)
    if only_right:
        print("Only in generated file:", file=sys.stderr)
        for row in sorted(only_right)[:20]:
            print(row, file=sys.stderr)
        if len(only_right) > 20:
            print(f"... and {len(only_right) - 20} more", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())