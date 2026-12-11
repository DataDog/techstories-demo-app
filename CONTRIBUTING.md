# Contributing to techstories-demo-app

Thank you for your interest in contributing to techstories-demo-app. Please note that this repository is intended solely for demonstration and training purposes in conjunction with the [Datadog Learning Center](https://learn.datadoghq.com). As a result, we are not accepting external contributions at this time.

## Open source compliance (OSPO)

This repository follows [Datadog's open source release checklist](https://datadoghq.atlassian.net/wiki/spaces/OS/pages/6383534452/Repo+compliance+Claude+Plugin). Required artifacts in the tree include:

- `LICENSE` and `LICENSE.md` (MIT)
- `LICENSE-3rdparty.csv` with columns `Component`, `Origin`, `License`, `Copyright`
- `README.md`, `CONTRIBUTING.md`, and GitHub PR / issue templates under `.github/`

### Regenerating third-party licenses

After dependency changes, refresh `LICENSE-3rdparty.csv`:

1. Install OSPO tooling once (macOS also needs `brew install libmagic`):

   ```bash
   python3 -m venv .venv-ddla
   .venv-ddla/bin/pip install datadog-license-attribution
   ```

1. Authenticate GitHub (`gh auth login` or export `GITHUB_TOKEN`).

1. Run:

   ```bash
   ./scripts/regenerate-license-3rdparty.sh
   ```

The script calls [`dd-license-attribution`](https://github.com/DataDog/dd-license-attribution), then normalizes output to the OSPO CSV layout. Regeneration scans `https://github.com/DataDog/techstories-demo-app` on the default branch; merge dependency PRs to `main` before regenerating, or set `USE_DDLA_MIRRORS=1` when `.github/ddla-mirrors.json` maps `main` to your feature branch.

Pull requests that change `package-lock.json` run [`.github/workflows/license-3rdparty.yml`](.github/workflows/license-3rdparty.yml). The job runs `npm ci`, generates the SBOM with `dd-license-attribution` against the checked-out tree, normalizes it to the OSPO CSV layout, and fails if the set of dependency components drifts from the committed `LICENSE-3rdparty.csv` (license text and copyright may differ by runner). Regenerate locally with `USE_WORKSPACE_MIRROR=1 ./scripts/regenerate-license-3rdparty.sh` after `npm ci` (and `npm ci --prefix services/quotes_api`).

Optional: run the **repo-compliance** plugin (`oss-readiness . --dry-run --yes`) in Claude Code before requesting OSPO review in [#opensource](https://dd.enterprise.slack.com/archives/C5SQHB3LZ).
