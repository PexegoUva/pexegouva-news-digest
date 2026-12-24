# PexegoUva News Digest

Gaming news, community sentiment and competitive coverage, plus a global news section, published as static HTML.

The site has a home page and four independent sections, each with its own pages, data file and automation:

- **Home** — [`home.html`](home.html): up to five top news stories from each section, read live from the WoW: Forever, Videogames, Games Workshop and World News report data files when opened.
- **WoW: Forever** — [`index.html`](index.html) (news) and [`metrics.html`](metrics.html) (server metrics). The news page embeds its screened YouTube videos inline with click-to-play facades and the template-managed action bar (play/pause, mute, fullscreen, Watch on YouTube, share/copy link).
- **Videogames** — [`videogames.html`](videogames.html): MMO-first games desk with Steam Charts performance snapshots, a patch and news radar for a curated Warhammer 40,000 / ARPG watchlist (no Steam profile or library data shown or linked), Steam launch radar, and an interactive MMO pulse and calendar (Agenda, Calendar and By game views, filters and search; entries count only from the day the page is opened, past dates are hidden). [Nairril / Nai News](https://www.youtube.com/@nairril) transcripts are used as an additional lead source across MMO and patch coverage, with official posts taking precedence.
- **Games Workshop** — [`games-workshop.html`](games-workshop.html): Warhammer 40,000, Warhammer Age of Sigmar, Warhammer: The Old World and Blood Bowl news, plus dedicated competitive-play sections for 40,000 (focused on Ork and Black Templars list guides) and Age of Sigmar. Uses the shared editorial layer (TL;DR tiles, update banner, card kickers, fact chips and source chips), official game logos injected into the four game sections, and screened Watch & Listen videos embedded as click-to-play YouTube facades with thumbnails.
- **World News** — [`world-news.html`](world-news.html): top 5 world news, investments, AI & LLMs, software development, global-shaping news, a dedicated **Space & Fusion Energy** section (`#space-fusion`) covering spaceflight, space science, fusion research and fusion industry/policy, and a dedicated **Cybersecurity & Data Breaches** section (`#cybersecurity`) led by the Spanish public breach registry [brechas.es](https://brechas.es/) and checked against the AEPD, INCIBE, CCN-CERT, CISA, SecurityWeek, BleepingComputer, The Hacker News, The Record, SANS NewsBites and KrebsOnSecurity. Visual-first dashboard cards, stat tiles and source chips. Verified videos are embedded inline inside the relevant story cards (click-to-play YouTube facades using the native YouTube player controls, or direct HTML5 video when the publisher exposes a stable public source), and there is no separate videos section. Refreshed three times a day at 09:15, 14:15 and 18:15 CET by the `World news digest — three times a day` automation, with source verification and clickbait/fake-news screening.

## Stack

- Plain static HTML/CSS plus a manifest and service worker, so Chrome can install it as a PWA.
- Solarized Dark theme with a personal peach-and-grape newspaper favicon and PWA icons.
- Report data lives in structured JSON under `content/`; `scripts/render.py` turns it into HTML deterministically and `scripts/build.py` injects it into the page templates.
- Competitive rules tooltips use the **Wahapedia** CSV data export via `data/wahapedia.js`, refreshed daily by `.github/workflows/sync-wahapedia.yml` and `scripts/sync-wahapedia.py` (which also auto-discovers new Ork/Space Marine datasheet and detachment chip labels from `content/games-workshop.json`). Every `.unit-chip` must resolve to a unit or rule; `scripts/build.py` fails otherwise.
- Metrics sources: [DistillNote](https://distillnote.com/meta/population) (population, level bands, rulesets, factions, regions and census growth) and [WoW Forever Progress](https://wowforeverprogress.com/en/raids) (raids) plus its [class distribution](https://wowforeverprogress.com/en/class-distribution) page (class, role and top-spec mix).
- Boss detail modals (loot, race firsts, first 10 guild kills, Warcraft Logs intelligence) and the boss card figurine renders read `data/bosses.js` and `assets/bosses/`, generated from WoW Forever Progress boss pages by `scripts/sync-boss-details.py`; the sync script downloads missing figurine renders into `assets/bosses/` and stores local paths.

## Architecture decisions

- [ADR 0001 — Templates own the HTML, daily automations own the content](docs/adr/0001-templates-own-html-automations-own-content.md)
- [ADR 0002 — Wahapedia tooltip resolution must cover every competitive `.unit-chip`](docs/adr/0002-wahapedia-tooltip-coverage.md)
- [ADR 0003 — World News section refreshed daily at 14:15](docs/adr/0003-world-news-section-daily-at-1415.md)
- [ADR 0004 — Dedicated Videogames section for MMOs, Steam and fact-checking](docs/adr/0004-videogames-section.md)
- [ADR 0005 — Shared design system and editorial component layer](docs/adr/0005-shared-design-system.md)
- [ADR 0006 — Games Workshop editorial layer: embedded videos and official game logos](docs/adr/0006-games-workshop-editorial-layer.md)
- [ADR 0007 — Report JSON data files and deterministic renderer](docs/adr/0007-report-json-data-and-deterministic-renderer.md)
- [ADR 0008 — Refresh schedule on the Windows server](docs/adr/0008-three-times-daily-refresh-schedule.md)
- [ADR 0009 — Videogames MMO Pulse & Calendar desk: agenda-first, counted from the day it is opened](docs/adr/0009-videogames-mmo-desk.md)
- [Report data schema](docs/CONTENT-SCHEMA.md)

## Report data and deterministic rendering

The published root HTML pages are **generated**. They are never edited by hand or by an automation:

| Main-owned file | What it owns |
| --- | --- |
| `templates/<page>.html` | Full document shell: `<head>`, palette/CSS, sidebar, mobile bar, filter bar, hero, footer, inline JS, boss modal, service-worker registration, Wahapedia tooltip widget and battlefield-guide renderer. |
| `scripts/render.py` | Validation and deterministic HTML rendering of every content component from the JSON data. |
| `scripts/build.py` | Validates report JSON, renders it through `render.py` and assembles `templates/` + data into the root pages. |
| `content/<page>.json` | The report database for that page: `meta` plus structured content blocks. |
| `data/*.js` | External datasets (`bosses.js`, `wahapedia.js`). |

Which files feed each page:

- `index.html` ← `templates/index.html` + `content/index.json`
- `metrics.html` ← `templates/metrics.html` + `content/metrics.json`
- `games-workshop.html` ← `templates/games-workshop.html` + `content/games-workshop.json`
- `world-news.html` ← `templates/world-news.html` + `content/world-news.json`
- `videogames.html` ← `templates/videogames.html` + `content/videogames.json`

Build and verify:

```bash
python3 scripts/build.py          # rebuild the five HTML pages from content/*.json
python3 scripts/build.py --check  # fail if the root HTML is out of sync
```

`scripts/render.py` owns all HTML markup and validates the JSON contract: unknown block types, missing fields, raw HTML in text values, invalid links/percentages/colors and invalid class variants fail the build. It also renders progressive disclosure: every story card shows a short kicker, headline, source line and a three-line lede with one "Read more" for the rest; TL;DR tiles are a headline list; community and competitive sections are collapsed by default; deep summaries and Sources & method notes are closed by default; every game card is a compact icon/status/fact tile whose detail opens on demand; and the Videogames MMO Pulse & Calendar is an `mmo_desk` board with Agenda, Calendar and By game views that counts only entries from the day the page is opened (`assets/videogames.js`). `scripts/build.py` also checks template anchors and the Games Workshop tooltip/video rules.

### What scheduled automations may write

Automation definitions live in [`automations/`](automations/) (`wow-forever.md`, `games-workshop.md`, `world-news.md`, `videogames.md`). Each run reads its automation file, replaces its report JSON data file(s), runs `python3 scripts/build.py` and publishes with `scripts/publish.sh`.

- **WoW Forever news digest** (three times a day at 09:00, 14:00 and 18:00 CET): `content/index.json`, `content/metrics.json`, and `data/bosses.js` plus `assets/bosses/` when refreshed via `scripts/sync-boss-details.py`. The Metrics page charts level bands, raid clears, class mix, census growth, realms/factions/regions and roles/top specs. Videos in `content/index.json` use the `video_grid` block, which renders the same `media-embed`/`media-frame`/`media-play`/`media-meta` facade markup as World News so the template supplies the player and action bar.
- **Games Workshop news digest** (daily at 10:00 CET): `content/games-workshop.json`. Uses the shared editorial layer (summary tiles, update banner, card kickers, fact chips, source rows and shared stat tiles) and embeds screened YouTube videos as click-to-play `video_grid` facades with thumbnails under `#gw-videos`. Official game logos are injected from `assets/gw/*.svg` by the template/`assets/games-workshop.js`; the automation must not edit `assets/gw/` or add `.game-logo` markup. `scripts/build.py` rejects missing `#gw-videos`, direct-link video cards and video embeds without a matching thumbnail.
- **World news digest** (three times a day at 09:15, 14:15 and 18:15 CET): `content/world-news.json`. The automation verifies stories against primary sources and established newsrooms, labels analysis/context separately, excludes clickbait/fake news, embeds verified video inside the matching story cards from established newsrooms, keeps the dedicated `#space-fusion` section with dated space and fusion coverage plus the dedicated `#cybersecurity` section led by [brechas.es](https://brechas.es/) plus other breach/cybersecurity sources, and replaces the page on each run.
- **Videogames digest** (three times a day at 09:45, 14:45 and 18:45 CET): `content/videogames.json`. Steam Charts snapshots, Steam launches, patch and news radar for a curated Warhammer 40,000 / ARPG watchlist, the MMO pulse and official Return of Reckoning news (`returnofreckoning.com/en/news`, with Public Test Server changes labelled pending), with the latest [Nairril / Nai News](https://www.youtube.com/@nairril) transcript folded in as an additional lead source; every claim is labelled confirmed/pending/mixed and linked to its source.

They must not edit `templates/`, `scripts/`, `assets/`, `home.html`, the other section's data, `sw.js`, `manifest.json` or the generated root HTML pages. The fixed feature widgets stay in the templates:

- **Battlefield guides** for the four competitive playbook cards (`ork-wagon`, `ork-bully`, `bt-assault`, `bt-fist`) and the AoS primer are injected from the template renderer after the "How to play" block / AoS snapshot. The guide data lives in `templates/games-workshop.html`.
- **Wahapedia tooltips** and the "Rules synced from Wahapedia" section labels are injected by the template script; playbook unit chips are rendered from the JSON `army_sheet.roles[].units[]`.
- **Official game logos** on the Games Workshop page are injected into the four `.game-head` headings from `assets/gw/*.svg` by `assets/games-workshop.js`, so daily content cannot remove them.
- **Boss modals** on `metrics.html` are owned by the template.
- **Mobile/sidebar/filter/footer/PWA behavior** is owned by the templates.

See [docs/CONTENT-SCHEMA.md](docs/CONTENT-SCHEMA.md) for the complete JSON block reference and required anchors per report.

### Shared frontend architecture

The frontend shell is split so every page uses the same design system and behaviour:

- `assets/site.css` owns the shared design tokens, editorial layout, navigation/sidebar, filter, cards, media facades, photos, charts, TL;DR tiles, timeline, responsive rules, focus states and reduced-motion/print modes. `assets/pexegouva-logo.svg` is the pixel `PexegoUva` wordmark with the small `news` tagline shown at the top of the sidebar, `assets/pexegouva-favicon.svg` is the `P + news` badge used as the favicon, `assets/pexegouva-p.svg` is the standalone `P` mark used in the mobile bar, and `assets/pexegouva-app-icon.svg` generates the installable PWA icons `icons/pexegouva-app-192.png` and `icons/pexegouva-app-512.png`.
- `assets/site.js` owns the shared sidebar drawer and focus trap, reading progress, back-to-top, active TOC highlighting, digest filter, click-to-play media facades, editorial card enhancements (lead story layout, media detection, collapsible long paragraphs, broken-image fallbacks), progressive-disclosure folds (auto-opening folded sections for hash targets and filter matches) and service-worker registration. `templates/index.html` opts into the richer WoW video action bar with `<body data-media-actions="on">`.
- Each template keeps only its page-specific CSS (for example Games Workshop playbooks/Wahapedia/battlefield guides/game logos, WoW spec cards, boss modals on Metrics, and the MMO board on Videogames). Page-specific scripts live in `assets/wow-media.js` (WoW video action bar), `assets/metrics.js` (raid tabs + boss modal), `assets/games-workshop.js` (battlefield guides + Wahapedia tooltips + official game logo injection) and `assets/videogames.js` (MMO desk Agenda/Calendar/By game views, filters and the day-based count). `home.html` keeps only its live dashboard CSS and feed renderer, which reads the report JSON files directly.
- `scripts/publish.sh` stages only the files a report owns (plus synced data files); `site` stages the shared presentation files. `sw.js` caches the shell, data files and assets under the bumped cache version.
- See [ADR 0005 — Shared design system and editorial component layer](docs/adr/0005-shared-design-system.md) and [ADR 0007 — Report JSON data files and deterministic renderer](docs/adr/0007-report-json-data-and-deterministic-renderer.md).

### Prose style (Humanizer)

Every report generation runs the [Humanizer](https://github.com/blader/humanizer) skill, vendored at [`.opencode/skills/humanizer/SKILL.md`](.opencode/skills/humanizer/SKILL.md) (MIT), as a mandatory editing pass over all reader-facing prose and meta strings before building:

- The four scheduled automations (WoW Forever, Games Workshop, World News and Videogames) each require this pass in their automation file.
- Manual Videogames runs and any hand-authored data edits to the report JSON use the same pass.
- The pass edits text only: schema fields, block types, links, quotes, facts, numbers, dates and source labels stay unchanged, and `python3 scripts/build.py` runs after it.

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
./scripts/publish.sh site "Update site presentation"
./scripts/publish.sh all "Update all pages"
```

`publish.sh` runs `scripts/build.py` first, then stages that report's JSON data file, generated root page(s) and relevant synced dataset, commits and pushes an `update/*` branch. The auto-PR workflow runs `python3 scripts/build.py --check` before opening/merging.

## Publishing manually

```bash
./scripts/publish.sh news "Update WoW news"
./scripts/publish.sh metrics "Refresh WoW metrics"
./scripts/publish.sh wow "Update WoW news and metrics"
./scripts/publish.sh gw "Update Games Workshop digest"
./scripts/publish.sh world "Update World News digest"
./scripts/publish.sh games "Update Videogames digest"
./scripts/publish.sh site "Update templates and shared assets"
./scripts/publish.sh all "Update all pages"
```
