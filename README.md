# WoW: Forever Digest

Daily **World of Warcraft: Forever** news and hourly server metrics, published as static HTML.

- **News:** [`index.html`](index.html) — refreshed daily at 14:00 CET.
- **Metrics:** [`metrics.html`](metrics.html) — refreshed in the same daily run at 14:00 CET.

## Stack

- Plain static HTML/CSS plus a manifest and service worker, so Chrome can install it as a PWA.
- Solarized Dark theme with an embedded WoW favicon.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids).
- Local OpenCode automations regenerate the pages and push an `update/*` branch.
- GitHub Actions opens a PR for that branch and squash-merges it to `main`.
  Requires **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**.
- Git pushes use the `github-personal` SSH alias (PexegoUva), independent of the work identity on `github.com`.
- GitHub Pages serves the site from `main` at `https://pexegouva.github.io/pexegouva-news-digest/`.

## Publishing manually

```bash
./scripts/publish.sh news "Update daily news"
./scripts/publish.sh metrics "Refresh daily metrics"
./scripts/publish.sh all "Update news and metrics"
```

The script stages the changed page(s), commits, and pushes an `update/*` branch. GitHub Actions then opens and merges the PR.
