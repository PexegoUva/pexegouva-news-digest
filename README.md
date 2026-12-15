# PexegoUva News Digest

Daily gaming news, community sentiment and competitive coverage, published as static HTML.

- **Digest:** [`index.html`](index.html) — WoW: Forever section and Games Workshop section, refreshed daily.
- **Metrics:** [`metrics.html`](metrics.html) — WoW: Forever server metrics, refreshed in the same daily run.

## Sections

- **World of Warcraft: Forever** — official news and hotfixes, community sentiment, deep summary, sources and method.
- **Games Workshop** — Warhammer 40,000, Warhammer Age of Sigmar, Warhammer: The Old World and Blood Bowl news, plus dedicated competitive-play sections for 40,000 and Age of Sigmar.
- **Metrics** — DistillNote and WoW Forever Progress population, level, raid and class data.

## Stack

- Plain static HTML/CSS plus a manifest and service worker, so Chrome can install it as a PWA.
- Solarized Dark theme with an embedded WoW favicon.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids).
- Local OpenCode automations regenerate the sections and push `update/*` branches:
  - **Daily WoW Forever news digest** (14:00 CET) — updates the WoW section between the `WOW_SECTION` markers and `metrics.html`.
  - **Daily Games Workshop news digest** (14:30 CET) — updates the Games Workshop section between the `GAMES_WORKSHOP_SECTION` markers, including competitive 40k and Age of Sigmar.
- GitHub Actions opens a PR for each `update/*` branch and squash-merges it to `main`.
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
