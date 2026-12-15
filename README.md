# WoW: Forever Digest

Daily **World of Warcraft: Forever** news and hourly server metrics, published as static HTML.

- **News:** [`index.html`](index.html) — refreshed daily at 14:00 CET.
- **Metrics:** [`metrics.html`](metrics.html) — refreshed in the same daily run at 14:00 CET.

## Stack

- Plain static HTML/CSS (no build step, no external dependencies).
- Solarized Dark theme with an embedded WoW favicon.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids).
- Local OpenCode automations regenerate the pages and push directly to `main`.
- Git pushes use the `github-personal` SSH alias (PexegoUva), independent of the work identity on `github.com`.
- GitHub Pages serves the site from `main` at `https://pexegouva.github.io/wow-forever-digest/`.

## Publishing manually

```bash
./scripts/publish.sh news "Update daily news"
./scripts/publish.sh metrics "Refresh daily metrics"
```

The script stages the changed page, commits it, and pushes `main`.
