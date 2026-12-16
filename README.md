# PexegoUva News Digest

Daily gaming news, community sentiment and competitive coverage, published as static HTML.

The site has a home page and two independent sections, each with its own pages, navigation and automation:

- **Home** — [`home.html`](home.html): up to five top news stories from each section, read live from the WoW: Forever and Games Workshop pages when opened.
- **WoW: Forever** — [`index.html`](index.html) (news) and [`metrics.html`](metrics.html) (server metrics).
- **Games Workshop** — [`games-workshop.html`](games-workshop.html): Warhammer 40,000, Warhammer Age of Sigmar, Warhammer: The Old World and Blood Bowl news, plus dedicated competitive-play sections for 40,000 (focused on Ork and Black Templars list guides) and Age of Sigmar.

## Stack

- Plain static HTML/CSS plus a manifest and service worker, so Chrome can install it as a PWA.
- Solarized Dark theme with an embedded WoW favicon.
- Competitive rules tooltips use the **Wahapedia** CSV data export via `data/wahapedia.js`, refreshed daily by `.github/workflows/sync-wahapedia.yml` and `scripts/sync-wahapedia.py`.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids).
- Boss detail modals (loot, race firsts, first 10 guild kills, Warcraft Logs intelligence) read `data/bosses.js`, generated from WoW Forever Progress boss pages by `scripts/sync-boss-details.py`.
- Local OpenCode automations regenerate the sections and push `update/*` branches:
  - **Daily WoW Forever news digest** (14:00 CET) — owns `index.html` and `metrics.html`.
  - **Daily Games Workshop news digest** (14:30 CET) — owns `games-workshop.html`, including competitive Age of Sigmar and the Ork / Black Templars 40k list guides.
- GitHub Actions opens a PR for each `update/*` branch and squash-merges it to `main`.
  Requires **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**.
- Git pushes use the `github-personal` SSH alias (PexegoUva), independent of the work identity on `github.com`.
- GitHub Pages serves the site from `main` at `https://pexegouva.github.io/pexegouva-news-digest/`.

## Publishing manually

```bash
./scripts/publish.sh news "Update WoW news"
./scripts/publish.sh metrics "Refresh WoW metrics"
./scripts/publish.sh gw "Update Games Workshop digest"
./scripts/publish.sh all "Update all pages"
```

The script stages the changed page(s), commits, and pushes an `update/*` branch. GitHub Actions then opens and merges the PR.
