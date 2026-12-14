# WoW: Forever Digest

Daily **World of Warcraft: Forever** news and hourly server metrics, published as static HTML.

- **News:** [`index.html`](index.html) — refreshed daily at 14:00 CET.
- **Metrics:** [`metrics.html`](metrics.html) — refreshed hourly and auto-reloads every 60 minutes.

## Stack

- Plain static HTML/CSS (no build step, no external dependencies).
- Solarized Dark theme with an embedded WoW favicon.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids).
- Local OpenCode automations regenerate the pages and publish each update through a PR that is auto-merged to `main`.
- GitHub Pages serves the site from `main` at `https://pexegouva.github.io/wow-forever-digest/`.

## Publishing manually

```bash
./scripts/publish.sh news "Update daily news"
./scripts/publish.sh metrics "Refresh hourly metrics"
```

The script creates a timestamped branch, opens a PR, squash-merges it, and returns the local checkout to an up-to-date `main`.
