#!/usr/bin/env python3
"""Compare LICENSE-3rdparty.csv files by (Component, License) pairs."""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

# DDLA may add repository self-rows on some runners; not third-party dependencies.
IGNORE_COMPONENTS = frozenset(
    {
        "github.com/DataDog/techstories-demo-app",
        "techstories_ci_testvisibility_workshop",
        "quotes-api",
    }
)

# Optional native npm bindings install host-specific OS/arch packages (e.g.
# @next/swc-darwin-arm64 on macOS vs @next/swc-linux-x64-gnu on Ubuntu CI).
PLATFORM_SUFFIX_RE = re.compile(
    r"-(?:darwin|linux|win32|freebsd|openbsd|sunos|android)"
    r"-(?:arm64|x64|ia32|arm|s390x|ppc64|riscv64)"
    r"(?:-(?:gnu|musl|msvc|eabi|eabihf))?$"
)


def canonical_component(component: str) -> str:
    return PLATFORM_SUFFIX_RE.sub("-<platform>", component)


def component_license_set(path: Path) -> set[tuple[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        pairs: set[tuple[str, str]] = set()
        for row in reader:
            component = row.get("Component", "").strip()
            if not component or component in IGNORE_COMPONENTS:
                continue
            license_name = row.get("License", "").strip()
            pairs.add((canonical_component(component), license_name))
        return pairs


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "Usage: compare-license-3rdparty-csv.py <committed.csv> <generated.csv>",
            file=sys.stderr,
        )
        return 1

    left = component_license_set(Path(sys.argv[1]))
    right = component_license_set(Path(sys.argv[2]))
    if left == right:
        return 0

    only_left = sorted(left - right)
    only_right = sorted(right - left)
    if only_left:
        print("Only in committed file:", file=sys.stderr)
        for component, license_name in only_left[:30]:
            print(f"{component} ({license_name})", file=sys.stderr)
        if len(only_left) > 30:
            print(f"... and {len(only_left) - 30} more", file=sys.stderr)
    if only_right:
        print("Only in generated file:", file=sys.stderr)
        for component, license_name in only_right[:30]:
            print(f"{component} ({license_name})", file=sys.stderr)
        if len(only_right) > 30:
            print(f"... and {len(only_right) - 30} more", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
