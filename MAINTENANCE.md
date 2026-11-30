# Maintenance

Pipeline: GitHub API → `scripts/update_analytics.py` → `data/github.json` → `scripts/generate_svgs.py` → `assets/**/*.svg` → README (dark/light `<picture>`). The portfolio site reads `data/github.json` from this repo's `main` branch.

- **Run locally:** `$env:GITHUB_TOKEN = (gh auth token); python scripts/update_analytics.py; python scripts/validate_data.py; python scripts/generate_svgs.py`
- **Workflows:** `analytics.yml` (every 6h + manual), `snake.yml` (contribution snake to `output` branch, every 12h + manual), `validate.yml` (PR checks). Run manually: Actions → workflow → Run workflow.
- **Token:** `GITHUB_TOKEN` is used by default. If the contribution calendar is unavailable with it, add a read-only fine-grained PAT as repo secret `ANALYTICS_TOKEN` (never commit it).
- **Failure behavior:** a failed section keeps its last good value; `errors` explains why; commits happen only if data/SVGs changed.
- **Snake action:** pin `Platane/snk` and `crazy-max/ghaction-github-pages` to full commit SHAs after reviewing them.
- **Edit README text:** edit `README.md` directly; all stats graphics are generated.
- **Why the portfolio needs no cross-repo write:** it fetches this repo's public raw JSON at build time.
- **Profile settings** (bio, website, pins) are manual; see `reports/repo-recommendations.md` in the workspace.
