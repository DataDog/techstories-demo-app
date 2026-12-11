#!/usr/bin/env bash
# Regenerate LICENSE-3rdparty.csv using Datadog's dd-license-attribution tool.
# See CONTRIBUTING.md and https://github.com/DataDog/dd-license-attribution
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VENV="${ROOT}/.venv-ddla"
if [[ ! -x "${VENV}/bin/dd-license-attribution" ]]; then
  echo "Create venv and install: python3 -m venv .venv-ddla && .venv-ddla/bin/pip install datadog-license-attribution" >&2
  exit 1
fi

if [[ -z "${GITHUB_TOKEN:-}" ]] && command -v gh >/dev/null 2>&1; then
  export GITHUB_TOKEN="$(gh auth token)"
fi

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "Set GITHUB_TOKEN or authenticate gh for private repo access." >&2
  exit 1
fi

export DYLD_LIBRARY_PATH="/opt/homebrew/lib:${DYLD_LIBRARY_PATH:-}"

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

mirror_args=()
if [[ -f "${ROOT}/.github/ddla-mirrors.json" ]] && [[ "${USE_DDLA_MIRRORS:-}" == "1" ]]; then
  mirror_args=(--use-mirrors "${ROOT}/.github/ddla-mirrors.json")
fi

"${VENV}/bin/dd-license-attribution" generate-sbom \
  --format csv \
  --output-dir "$tmpdir" \
  "${mirror_args[@]}" \
  --no-gopkg-strategy \
  "https://github.com/DataDog/techstories-demo-app"

raw="$(find "$tmpdir" -name '*.csv' | head -1)"
if [[ -z "$raw" ]]; then
  echo "No CSV produced by dd-license-attribution" >&2
  exit 1
fi

python3 "${ROOT}/scripts/normalize-license-3rdparty-csv.py" "$raw" "${ROOT}/LICENSE-3rdparty.csv"
echo "Wrote ${ROOT}/LICENSE-3rdparty.csv ($(wc -l < "${ROOT}/LICENSE-3rdparty.csv") lines)"