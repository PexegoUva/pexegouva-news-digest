# PexegoUva News Digest

Gaming news, community sentiment and competitive coverage, plus a global news section, published as static HTML.

The site has a home page and four independent sections, each with its own pages, navigation and automation:

- **Home** — [`home.html`](home.html): up to five top news stories from each section, read live from the WoW: Forever, Videogames, Games Workshop and World News pages when opened.
- **WoW: Forever** — [`index.html`](index.html) (news) and [`metrics.html`](metrics.html) (server metrics). The news page embeds its screened YouTube videos inline with click-to-play facades and the template-managed action bar (play/pause, mute, fullscreen, Watch on YouTube, share/copy link).
- **Videogames** — [`videogames.html`](videogames.html): MMO-first games desk with Steam Charts performance snapshots, a patch and news radar for a curated Warhammer 40,000 / ARPG watchlist (no Steam profile or library data shown or linked), Steam launch radar, and the MMO pulse (including official [Return of Reckoning](https://returnofreckoning.com/en/news) news) and calendar moved from World News. [Nairril / Nai News](https://www.youtube.com/@nairril) transcripts are used as an additional lead source across MMO and patch coverage, with official posts taking precedence.
- **Games Workshop** — [`games-workshop.html`](games-workshop.html): Warhammer 40,000, Warhammer Age of Sigmar, Warhammer: The Old World and Blood Bowl news, plus dedicated competitive-play sections for 40,000 (focused on Ork and Black Templars list guides) and Age of Sigmar. Uses the shared editorial layer (TL;DR tiles, update banner, card kickers, fact chips, source chips and trust strip), official game logos injected into the four game sections, and screened Watch & Listen videos embedded as click-to-play YouTube facades with thumbnails.
- **World News** — [`world-news.html`](world-news.html): top 5 world news, investments, AI & LLMs, software development, global-shaping news and a dedicated **Cybersecurity & Data Breaches** section (`#cybersecurity`) led by the Spanish public breach registry [brechas.es](https://brechas.es/) and checked against the AEPD, INCIBE, CCN-CERT, CISA, SecurityWeek, BleepingComputer, The Hacker News, The Record, SANS NewsBites and KrebsOnSecurity. Visual-first dashboard cards, stat tiles and source chips. Verified videos are embedded inline inside the relevant story cards (click-to-play YouTube facades using the native YouTube player controls, or direct HTML5 video when the publisher exposes a stable public source), and there is no separate videos section. Refreshed daily at 14:15 CET by the `World news digest — daily at 14:15` automation, with source verification and clickbait/fake-news screening.

## Stack

- Plain static HTML/CSS plus a manifest and service worker, so Chrome can install it as a PWA.
- Solarized Dark theme with a personal peach-and-grape newspaper favicon and PWA icons.
- Competitive rules tooltips use the **Wahapedia** CSV data export via `data/wahapedia.js`, refreshed daily by `.github/workflows/sync-wahapedia.yml` and `scripts/sync-wahapedia.py` (which also auto-discovers new Ork/Space Marine datasheet and detachment chip labels from `content/games-workshop.html`). Every `.unit-chip` must resolve to a unit or rule; `scripts/build.py` fails otherwise.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids).
- Boss detail modals (loot, race firsts, first 10 guild kills, Warcraft Logs intelligence) read `data/bosses.js`, generated from WoW Forever Progress boss pages by `scripts/sync-boss-details.py`.

## Architecture decisions

- [ADR 0001 — Templates own the HTML, daily automations own the content](docs/adr/0001-templates-own-html-automations-own-content.md)
- [ADR 0002 — Wahapedia tooltip resolution must cover every competitive `.unit-chip`](docs/adr/0002-wahapedia-tooltip-coverage.md)
- [ADR 0003 — World News section refreshed daily at 14:15](docs/adr/0003-world-news-section-daily-at-1415.md)
- [ADR 0004 — Dedicated Videogames section for MMOs, Steam and fact-checking](docs/adr/0004-videogames-section.md)
- [ADR 0005 — Shared design system and editorial component layer](docs/adr/0005-shared-design-system.md)
- [ADR 0006 — Games Workshop editorial layer: embedded videos and official game logos](docs/adr/0006-games-workshop-editorial-layer.md)

## Templates own the HTML; automations own the content

The published root HTML pages are **generated**. They are never edited by hand or by an automation:

| Main-owned file | What it owns |
| --- | --- |
| `templates/<page>.html` | Full document shell: `<head>`, palette/CSS, sidebar, mobile bar, filter bar, hero, footer, inline JS, boss modal, service-worker registration, Wahapedia tooltip widget and battlefield-guide renderer. |
| `scripts/build.py` | Validates `content/` and assembles `templates/` + `content/` into the root pages. |
| `content/<page>.meta.json` | Per-run title/date/hero copy and meta pills. |
| `content/<page>.html` | Per-run `<main>` content sections only. |
| `data/*.js` | External datasets (`bosses.js`, `wahapedia.js`). |

Which files feed each page:

- `index.html` ← `templates/index.html` + `content/index.html` + `content/index.meta.json`
- `metrics.html` ← `templates/metrics.html` + `content/metrics.html` + `content/metrics.meta.json`
- `games-workshop.html` ← `templates/games-workshop.html` + `content/games-workshop.html` + `content/games-workshop.meta.json`
- `world-news.html` ← `templates/world-news.html` + `content/world-news.html` + `content/world-news.meta.json`
- `videogames.html` ← `templates/videogames.html` + `content/videogames.html` + `content/videogames.meta.json`

Build and verify:

```bash
python3 scripts/build.py          # rebuild the five HTML pages
python3 scripts/build.py --check  # fail if the root HTML is out of sync
```

`scripts/build.py` rejects automations that try to write a full document or touch the template contract: it refuses `<html>/<head>/<body>/<style>/<script>/<link>/<meta>` and inline event handlers in content, rejects unknown CSS classes and unsupported inline styles, checks that template anchors resolve, and requires the page metadata fields.

### What daily automations may write

Daily automations only replace these files each run:

- **Daily WoW Forever news digest** (14:00 CET): `content/index.html`, `content/index.meta.json`, `content/metrics.html`, `content/metrics.meta.json`, and `data/bosses.js` when refreshed. Videos in `content/index.html` use the same `media-embed`/`media-frame`/`media-play`/`media-meta` facade markup as World News so the template supplies the player and action bar.
- **Daily Games Workshop news digest** (14:30 CET): `content/games-workshop.html`, `content/games-workshop.meta.json`. Uses the shared editorial layer (summary tiles, update banner, card kickers, fact chips, source rows, trust strip and shared stat tiles) and embeds screened YouTube videos as click-to-play `media-embed` facades with `i.ytimg.com` thumbnails under `#gw-videos`. Official game logos are injected from `assets/gw/*.svg` by the template/`assets/games-workshop.js`; the automation must not edit `assets/gw/`, add `.game-logo` markup or revert to direct-link `.video-card` anchors. `scripts/build.py` rejects missing `#gw-videos`, direct-link video cards and video embeds without a matching thumbnail.
- **World news digest** (daily at 14:15 CET): `content/world-news.html`, `content/world-news.meta.json`. The automation verifies stories against primary sources and established newsrooms, labels analysis/context separately, excludes clickbait/fake news, embeds verified video inside the matching story cards from established newsrooms, keeps the dedicated `#cybersecurity` section led by [brechas.es](https://brechas.es/) plus other breach/cybersecurity sources, and replaces the page on each run.
- **Videogames digest** (manual / as data changes): `content/videogames.html`, `content/videogames.meta.json`. Steam Charts snapshots, Steam launches, patch and news radar for a curated Warhammer 40,000 / ARPG watchlist, the MMO pulse and official Return of Reckoning news (`returnofreckoning.com/en/news`, with Public Test Server changes labelled pending), with the latest [Nairril / Nai News](https://www.youtube.com/@nairril) transcript folded in as an additional lead source; every claim is labelled confirmed/pending/mixed and linked to its source.

They must not edit `templates/`, `scripts/`, `home.html`, the other section's content, or the generated root HTML pages. The fixed feature widgets stay in the templates:

- **Battlefield guides** for the four competitive playbook cards (`ork-wagon`, `ork-bully`, `bt-assault`, `bt-fist`) and the AoS primer are injected from the template renderer after the "How to play" block / AoS snapshot. The guide data lives in `templates/games-workshop.html`.
- **Wahapedia tooltips** and the "Rules synced from Wahapedia" section labels are injected by the template script; content only needs the usual `.unit-chip`, `.playbook-card`, `.rule-strip` and `.meta-bar-row` markup.
- **Official game logos** on the Games Workshop page are injected into the four `.game-head` headings from `assets/gw/*.svg` by `assets/games-workshop.js`, so daily content cannot remove them.
- **Boss modals** on `metrics.html` are owned by the template.
- **Mobile/sidebar/filter/footer/PWA behavior** is owned by the templates.

### Shared frontend architecture

The frontend shell is split so every page uses the same design system and behaviour:

- `assets/site.css` owns the shared design tokens, editorial layout, navigation/sidebar, filter, cards, media facades, charts, TL;DR tiles, timeline, responsive rules, focus states and reduced-motion/print modes.
- `assets/site.js` owns the shared sidebar drawer and focus trap, reading progress, back-to-top, active TOC highlighting, digest filter, click-to-play media facades, editorial card enhancements (lead story layout, media detection, collapsible long paragraphs, broken-image fallbacks) and service-worker registration. `templates/index.html` opts into the richer WoW video action bar with `<body data-media-actions="on">`.
- Each template keeps only its page-specific CSS (for example Games Workshop playbooks/Wahapedia/battlefield guides/game logos, WoW spec cards, boss modals on Metrics, and the MMO board on Videogames). Page-specific scripts live in `assets/wow-media.js` (WoW video action bar), `assets/metrics.js` (raid tabs + boss modal) and `assets/games-workshop.js` (battlefield guides + Wahapedia tooltips + official game logo injection). `home.html` keeps only its live dashboard CSS and feed renderer.
- `scripts/build.py` validates content classes against both the template and `assets/site.css`, so moving a shared component into the design system still lets daily content reference it.
- `scripts/publish.sh` stages the shared and page-specific JS/CSS assets with every publish, and `sw.js` caches them under the bumped cache version.
- See [ADR 0005 — Shared design system and editorial component layer](docs/adr/0005-shared-design-system.md).

### Prose style (Humanizer)

Every report generation runs the [Humanizer](https://github.com/blader/humanizer) skill, vendored at [`.opencode/skills/humanizer/SKILL.md`](.opencode/skills/humanizer/SKILL.md) (MIT), as a mandatory editing pass over all reader-facing prose and meta strings before building:

- The three scheduled automations (WoW Forever, Games Workshop, World News) each require this pass in their prompt.
- Manual Videogames runs and any hand-authored content edits to the section pages use the same pass.
- The pass edits text only: markup, classes, IDs, links, quotes, facts, numbers, dates and source labels stay unchanged, and `python3 scripts/build.py` runs after it.

### Publishing

GitHub Actions opens a PR for each `update/*` branch and squash-merges it to `main`.
Requires **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**.
Git pushes use the `github-personal` SSH alias (PexegoUva), independent of the work identity on `github.com`.
GitHub Pages serves the site from `main` at `https://pexegouva.github.io/pexegouva-news-digest/`.

```bash
python3 scripts/build.py
./scripts/publish.sh wow "Daily WoW Forever digest"
./scripts/publish.sh gw "Daily Games Workshop digest"
./scripts/publish.sh world "World news digest"
./scripts/publish.sh games "Videogames digest"
./scripts/publish.sh all "Update all pages"
```

`publish.sh` runs `scripts/build.py` first, then stages the content files, generated root pages and the relevant template, commits and pushes an `update/*` branch. The auto-PR workflow runs `python3 scripts/build.py --check` before opening/merging.

## Publishing manually

```bash
./scripts/publish.sh news "Update WoW news"
./scripts/publish.sh metrics "Refresh WoW metrics"
./scripts/publish.sh wow "Update WoW news and metrics"
./scripts/publish.sh gw "Update Games Workshop digest"
./scripts/publish.sh world "Update World News digest"
./scripts/publish.sh games "Update Videogames digest"
./scripts/publish.sh all "Update all pages"
```
