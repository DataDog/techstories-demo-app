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

workdir="$(mktemp -d)"
output_dir="$(mktemp -d)"
scan_branch="__ddla_head"
cleanup() {
  git update-ref -d "refs/heads/${scan_branch}" 2>/dev/null || true
  rm -rf "$workdir" "$output_dir"
}
trap cleanup EXIT

repo_url="https://github.com/DataDog/techstories-demo-app"
mirror_file="${workdir}/ddla-mirrors.json"
mirror_args=()

if [[ "${USE_WORKSPACE_MIRROR:-}" == "1" ]]; then
  if [[ ! -d "${ROOT}/node_modules" ]]; then
    echo "Run npm ci in the repository root before USE_WORKSPACE_MIRROR=1." >&2
    exit 1
  fi
  git update-ref "refs/heads/${scan_branch}" HEAD
  python3 - "${mirror_file}" "${repo_url}" "${ROOT}" "${scan_branch}" <<'PY'
import json
import sys

mirror_file, repo_url, root, scan_branch = sys.argv[1:5]
payload = [
    {
        "original_url": repo_url,
        "mirror_url": f"file://{root}",
        "ref_mapping": {"branch:main": f"branch:{scan_branch}"},
    }
]
with open(mirror_file, "w", encoding="utf-8") as handle:
    json.dump(payload, handle)
PY
  mirror_args=(--use-mirrors "${mirror_file}")
fi

mkdir -p "$output_dir/root" "$output_dir/quotes_api"

"${VENV}/bin/dd-license-attribution" generate-sbom \
  --format csv \
  --output-dir "$output_dir/root" \
  "${mirror_args[@]}" \
  --no-gopkg-strategy \
  --no-scancode-strategy \
  "${repo_url}"

"${VENV}/bin/dd-license-attribution" generate-sbom \
  --format csv \
  --output-dir "$output_dir/quotes_api" \
  "${mirror_args[@]}" \
  --no-gopkg-strategy \
  --no-scancode-strategy \
  "${repo_url}/tree/main/services/quotes_api"

root_raw="$(find "$output_dir/root" -name '*.csv' | head -1)"
quotes_raw="$(find "$output_dir/quotes_api" -name '*.csv' | head -1)"
if [[ -z "$root_raw" || -z "$quotes_raw" ]]; then
  echo "dd-license-attribution did not produce CSV reports for both root and services/quotes_api" >&2
  exit 1
fi

python3 "${ROOT}/scripts/normalize-license-3rdparty-csv.py" "$root_raw" "$quotes_raw" "${ROOT}/LICENSE-3rdparty.csv"
echo "Wrote ${ROOT}/LICENSE-3rdparty.csv ($(wc -l < "${ROOT}/LICENSE-3rdparty.csv") lines)"