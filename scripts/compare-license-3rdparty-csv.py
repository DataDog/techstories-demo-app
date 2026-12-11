#!/usr/bin/env python3
"""Compare LICENSE-3rdparty.csv files by third-party component name."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

# DDLA may add a root-repository row on some runners; not a lockfile dependency.
IGNORE_COMPONENTS = frozenset(
    {
        "github.com/DataDog/techstories-demo-app",
        "techstories_ci_testvisibility_workshop",
        "string-width-cjs",
        "strip-ansi-cjs",
        "wrap-ansi-cjs",
    }
)


def component_set(path: Path) -> set[str]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return {
            row.get("Component", "").strip()
            for row in reader
            if row.get("Component", "").strip() not in IGNORE_COMPONENTS
        }


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "Usage: compare-license-3rdparty-csv.py <committed.csv> <generated.csv>",
            file=sys.stderr,
        )
        return 1

    left = component_set(Path(sys.argv[1]))
    right = component_set(Path(sys.argv[2]))
    if left == right:
        return 0

    only_left = sorted(left - right)
    only_right = sorted(right - left)
    if only_left:
        print("Only in committed file:", file=sys.stderr)
        for name in only_left[:30]:
            print(name, file=sys.stderr)
        if len(only_left) > 30:
            print(f"... and {len(only_left) - 30} more", file=sys.stderr)
    if only_right:
        print("Only in generated file:", file=sys.stderr)
        for name in only_right[:30]:
            print(name, file=sys.stderr)
        if len(only_right) > 30:
            print(f"... and {len(only_right) - 30} more", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())