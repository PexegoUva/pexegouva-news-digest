# Report data schema

Report automations own **data**, not HTML. Each report is a single JSON file
under `content/`:

| Report | Data file | Generated page(s) |
| --- | --- | --- |
| `wow-news` | `content/index.json` | `index.html` |
| `wow-metrics` | `content/metrics.json` | `metrics.html` |
| `games-workshop` | `content/games-workshop.json` | `games-workshop.html` |
| `world-news` | `content/world-news.json` | `world-news.html` |
| `videogames` | `content/videogames.json` | `videogames.html` |

`scripts/render.py` owns every HTML component and renders the report body
deterministically from the JSON. `scripts/build.py` injects that body into the
main-owned `templates/<page>.html` shell, validates it and writes the root HTML
page. `home.html` reads the same JSON files for its top-story feeds.

The JSON files are the report database: replace the whole file on each run.
Do not create archives, backups or dated copies.

## Progressive disclosure

The renderer owns all folding; content JSON never adds `<details>` or toggle markup.

- Top-level `section` blocks whose first block is a `section_head` render as a native `<details>` fold; a collapsed fold shows its story count. `players`, `competitive-40k`, `competitive-aos` and `gw-community` start collapsed; every other section starts open. `section_head.number` is validated but not shown.
- `card` blocks render as glanceable stories: a one-line eyebrow (rank, the first ` · ` segment of `kicker`, the first segment of `badge`), the headline, the `meta` line and the first plain `paragraph` clamped to three lines. One "Read more" button per card reveals the rest (further paragraphs, `quote`, `fact_chips`, `tile_list`, `watch_next`, `source_row`, `source_line`). An `impact_row` stays visible only when every item is at most 28 characters (figures such as `S&P 500 +0.7%`); longer ones fold with the rest.
- `summary` tiles render as a headline list: the first segment of `label` and the `title`; "Read more" reveals `text` and `links`. `kicker`, `subtitle` and `snapshot` are not shown.
- The page header shows only `h1`, the date (the first ` · ` segment of `meta.subtitle` when it is a date such as `December 22, 2026`) and the refresh time read from the `meta.meta[]` item that starts with `Updated`, `Generated` or `Data captured`. `eyebrow`, the rest of the subtitle and every other `meta.meta[]` item are not shown. `update_banner` is validated but renders nothing.
- `deep_summary` and `note` blocks render as closed-by-default folds with their ids preserved for anchors and the sidebar TOC.
- `game_card` blocks render as closed compact tiles (logo, name, status and fact chips); opening one reveals its bullets, source note and sources.
- All ids, anchors and filter behaviour are unchanged: hash links and digest-filter matches auto-open the folds that contain them.

## Rules

- Write only the report JSON file(s) assigned to the automation. Never edit
  `templates/`, `scripts/`, `assets/`, `home.html`, root HTML pages, `sw.js`,
  `manifest.json` or another report's JSON.
- Keep the top-level shape: `report` (exact report name), `meta` and `content`.
- Rich text fields support only three inline forms: `**bold**`, `*italic*`
  and `[label](url)`. Raw HTML is rejected. External links must be `https://`
  or `http://`; internal links are relative page/anchor paths such as
  `metrics.html` or `index.html`.
- Only block types and CSS variants documented below are accepted. The build
  fails with a `RenderingError` path (for example
  `content[2].blocks[4].items[1].title`) for an unknown block, missing field,
  invalid class token, malformed percentage or invalid URL.
- Run `python3 scripts/build.py` after writing the JSON. It must exit 0 before
  publishing.
- Keep dates, source links, labels, numbers and editorial status labels
  (`Confirmed`, `Pending`, `Mixed`, `Unconfirmed rumor`, etc.) intact.

## `meta`

Every report has:

```json
{
  "report": "world-news",
  "meta": {
    "title": "World News — PexegoUva News Digest — December 19, 2026",
    "eyebrow": "PexegoUva News Digest · Global Intelligence Briefing",
    "h1": "World News",
    "subtitle": "December 19, 2026",
    "meta": [
      {"text": "Updated 2026-12-19 · 15:50 CET"}
    ]
  },
  "content": []
}
```

`meta.title`, `eyebrow`, `h1`, `subtitle` and a non-empty `meta` list are
required. `meta.meta[]` items accept `text`, optional `class` and optional
`id` (`wow-metrics` uses `id: "last-updated"`). `wow-metrics` also accepts
`footer_date`.

## `content` blocks

`content` is an ordered list of blocks. The canonical example for every block
is in the current `content/*.json` files; copy the nearest existing structure
instead of inventing new shapes.

### Page structure

- `summary`: page TL;DR section.
  - Required: `id`, `title`, `tiles`.
  - Optional: `kicker`, `subtitle`, `snapshot`, `tile_layout` (`direct` or
    `top`), `timeline`.
  - Tile fields: `status` (`live|scheduled|announced|debate`), `label`,
    `title`, `text`, optional `links` (`[{label, href}]`) and optional
    `image` (`{src, alt, caption?}`). `links` renders a source-row; `image`
    renders a lead photo above the headline. `src` must be an http(s) URL or
    local `assets/`/`icons/`/`data/` path; `alt` is required.
- `update_banner`: `strong` and `text`.
- `section`: `id`, optional `variant` (`competitive|digest|stats`),
  `aria_labelledby` and non-empty `blocks`.
- `section_head`: `number`, `title`, optional `title_id`, optional
  `variant: "game-head"`.
- `subhead`: `title`, optional `id`, optional `icon` (`notes`, `news`,
  `video`, `insights`, `chat`, `check`, `alert`, `thread`). Omit `icon` for a
  plain `<h3>`.
- `paragraph`: `text` plus optional `variant`: `plain` (default),
  `topic-note`, `data-note`, `data-note-lead`, `mmo-note`, `small-muted`,
  `points-copy`, `points-subtitle`, `stats-sub`, `source-note`.
- `deep_summary`: `id`, `title_id`, `title`, `intro`, `takeaways` and optional
  `watch_next`. Each takeaway has `num`, `title`, `text`, optional `tag`.
- `note`: `id`, `paragraphs`, optional `sources_list`.
- `stats_head`: `number`, `title`, `subtitle`, `sources` (`[{label, href,
  title?}]`), optional `title_id` (default `stats-title`) and optional `pill`
  (`{text, tone}`).

### Shared blocks

- `cards`: wrapper for card grids. `layout` is `single`, `two` or `three`;
  optional `classes` from `theme-grid`, `thread-grid`, `feedback-grid`,
  `mt-16`; `items` is a list of card/thread-card/game-card blocks. `single`
  renders items directly.
- `card`: generic editorial card.
  - Optional: `id`, `classes`, `rank` (renders a top-story rank), `kicker`
    (`string` or `{text, tone}`), `title`, `badge` (`{text, tone,
    style?}` with style `status-badge` default or `pill`), `meta` (source
    date), `blocks`.
  - Card classes: `official-card`, `community-card`, `verified-card`,
    `compact-card`, `analysis-card`, `rumor-card`, `context-card`,
    `competitive-card`, `positive`, `negative`, `theme-card`, `top-story`,
    `mt-16`.
  - Kicker tones: `live`, `scheduled`, `announced`, `debate`, `community`,
    `analysis`, `rumor`.
  - Badge tones: `live`, `scheduled`, `announced`, `debate`, `neutral`,
    `official`, `community`, `datamined`, `good`, `bad`; pill tones:
    `official`, `community`, `datamined`, `good`.
  - Body blocks: `paragraph`, `quote`, `media`, `image`, `impact_row`,
    `delta_strip`, `fact_chips`, `tile_list`, `bullets`, `source_row`,
    `source_line`, `stat_grid`, `meta_board`, `watch_next`, `table`,
    `threads_inline`.
- `thread_card`: `href`, `pill` (`{text, tone}`), `title`, `meta`.
- `game_card`: `name`, `logo` (`{image: "assets/mmo/file.png"}` or
  `{monogram: "DW4"}`), `status` (`{text, tone}`), `bullets`, optional
  `facts`, `sources`, `source_note`, and `classes` from `healthy`, `caution`,
  `pending`, `mixed`, `final-fantasy`, `elder-scrolls`, `guild-wars`,
  `runescape`, `throne-liberty`.
- `mmo_board`, `top5`: wrappers around a list of cards/game cards.
- `threads_inline`: `items` with `title`, `meta`, `pill_text`, `pill_tone`.
- `feedback_grid`: optional `id`, `columns` with `subhead` and `card`.
- `video_grid`: `items` with `id` (11-character YouTube ID), `title`, `meta`
  (rich text), `why` (rich text) and optional `thumbnail` (`maxresdefault`
  default or `hqdefault`). Renders the shared click-to-play `media-embed`
  facade; never use direct-link video cards.
- `media`: `id`, `title`, `meta`, optional `thumbnail`; renders the same
  YouTube facade. Use inside a card for embedded story video.
- `image`: `src` (http(s) image URL or local `assets/`/`icons/`/`data/` path),
  required `alt`, optional `caption` (rich text, for outlet credit and date).
  Renders `<figure class="card-photo">` with a lazy-loaded 16:9 photo and
  caption; shown on the card and on home as its story image. Use when a story
  has a real lead photo; never invent image URLs or captions, and skip it when
  the card already embeds video.
- `fact_chips`: `items` (rich text).
- `impact_row`: `items` (`{text, tone?}` with tone `up|down|fix|warn`).
- `delta_strip`: `items` (`{label, text, value}`).
- `delta_chips`: `items` (`{text, delta, tone}` with tone `up|down`).
- `tile_list`: `items` (`{label?, text}`).
- `bullets`: `items` (rich text list).
- `source_row`: `links` (`[{label, href}]`).
- `source_line`: `text` (renders `p.small.muted`; use for inline source
  sentences).
- `quote`: `text` (renders `p.callout-quote`).
- `table`: `headers`, `rows` (`{header, cells, variant?}` with variant
  `ork-row` or `bt-row`).
- `watch_next`: `title`, `items`.
- `meta_board`: `groups` (`{title, items: [{label, width, value, delta?,
  tone?}]}`); width is a percentage; tone `violet|red|green|highlight`.
- `bar_chart`: `items` (`{label, width, value, count?, classes?,
  row_class?}`); width is a percentage; classes from `red`, `violet`,
  `green`, `highlight`, `nonzero`; `row_class` may be `raid-row`; optional
  `aria_label`.
- `class_stack`: `aria_label`, `items` (`{name, percent, width?, color}` with
  `color` as `#rrggbb`).
- `raid_chart`: `bars` (`{label, width, classes?, value, count, target,
  aria_label}`), `raids` (`{id, name, meta, summary, bosses}`), optional
  `aria_label` and `note`. Raid `id` values must match the bars' `target`
  (`raid-panel-<id>`) and the boss `id` values must match `data/bosses.js` keys.
- `chart_grid`: `items` of `chart_card`.
- `chart_card`: `title`, `subtitle`, `wide?`, `pill?`, `stats_sources?`,
  `blocks` (usually `bar_chart`, `class_stack`, `raid_chart`, `tile_list`,
  `paragraph`, `source_row`).
- `stat_grid`: `items` (`{value, label, tone?, note?}`), optional `layout`
  (`stat-grid` default or `three`), optional `classes` (`mt-16`) and
  `aria_label`. Tones: `accent`, `up`, `down`, `warn`.
- `kpi_grid`: `items` (`{value, label, tone?}`; tone `accent`).
- `timeline`: `label`, `steps` (`{date, status, event, state}`; status
  `done|next|pending`). Used by `summary` blocks such as WoW News.
- `mmo_desk`: the Videogames MMO Pulse & Calendar board. Requires `timeline`
  (`{label, steps}`) and `games` (a non-empty list of `game_card` blocks, same
  fields as `mmo_board`). Each timeline step needs `date` (display text),
  `start` (`YYYY-MM-DD`), optional `end` (`YYYY-MM-DD`), `status`
  (`done|next|pending`), `kind` (`patch|event|launch|deadline|industry`),
  `game`, `event` (short title without repeating the game name) and `state`.
  `done` steps are validated but never rendered or counted. The client also
  hides any entry whose `end` is before the day the page is opened, and builds
  the Today/Next up, This week and Window cards, filters, month calendar and
  counts from that day onwards. `games` renders the By game rows, with facts,
  bullets and sources inside the row. A `paragraph` with variant `mmo-note`
  renders as a folded "Also this week" note.
- `playbook_stack`: `items` of `playbook_card`.
- `playbook_card`: `team` (`ork|bt`), `kicker`, `title`, `subtitle`,
  `source_date`, `tags` (`{text, accent?}`), `army_sheet`, `why`,
  `how_to_play`, `tactics`, `points`, optional `facts` and `sources`.
  - `army_sheet`: `title`, `aria_label`, `points_badge`, `roles` (`{label,
    units: [{name, cost?, note?}]}`). Unit chips feed Wahapedia tooltip
    discovery.
  - `why`: `title`, `aria_label`, `items` (`{title, text}`).
  - `how_to_play`: `title`, `phases` (`{kicker, title, text}`).
  - `tactics`: `title`, `items` (`{open?, if, do}`).
  - `points`: `title`, `badge`, `adjustments_title`, `adjustments` (`{text,
    delta, tone}` with tone `up|down`), `meaning_title`, `meaning`.

## Per-report required anchors

`scripts/build.py` checks every `href="#..."` in the page template resolves in
the rendered body. Keep these IDs (they are also used by the sidebar, filter
and scripts):

- `wow-news`: `summary`, `team`, `patch-notes`, `tuning`, `pvp-gear`,
  `videos`, `players`, `themes`, `sentiment`, `threads`, `deep-summary`,
  `sources`.
- `wow-metrics`: `stats`, `stats-title`; meta pill `id: "last-updated"`.
- `games-workshop`: `gw-summary`, `gw-40k`, `gw-aos`, `gw-old-world`,
  `gw-blood-bowl`, `gw-videos`, `competitive-40k`, `orks-lists`, `bt-lists`,
  `competitive-aos`, `gw-community`, `gw-deep-summary-title`, `gw-sources`.
  The four `gw-*` game headings must keep the `game-head` section_head shape
  so the template can inject official logos. `playbook_card` items in
  `competitive-40k` must stay in the four-card order (two Orks, two Black
  Templars) because the template injects battlefield guides by position.
- `world-news`: `world-summary`, `world-top`, `investments`, `ai`, `software`,
  `global`, `space-fusion`, `cybersecurity`, `world-deep`, `world-sources`.
- `videogames`: `vg-summary`, `steam-charts`, `patch-radar`, `mmo-pulse`,
  `launches`, `vg-deep`, `vg-sources`. MMO Pulse game cards must keep real
  `assets/mmo/*` icons where the asset exists.

## Editorial-specific checks

- `games-workshop`: every `unit-chip` must resolve to a unit or rule in
  `data/wahapedia.js`; run `python3 scripts/sync-wahapedia.py` before
  `python3 scripts/build.py`. Videos must be `video_grid`/`media` blocks (the
  build rejects direct-link `.video-card` markup and missing thumbnails).
- `world-news`: keep the dedicated `#cybersecurity` section led by
  `brechas.es` and the dedicated `#space-fusion` section with dated space and
  fusion cards; keep verified video inside matching cards, never a separate
  videos section.
- `wow-news`: keep the Metrics callout and `video_grid` for Watch & Listen.
- `wow-metrics`: keep the six charts (level bands, raid clears with boss tabs,
  level-60 class mix, census growth, realms/factions/regions, roles/top specs)
  and the as-of/read-date notes.

## Build and publish

```bash
python3 scripts/build.py          # render all pages from content/*.json
python3 scripts/build.py --check  # fail if committed HTML is out of sync
```

Publishing commands stage only the report's JSON + generated HTML (+ synced
data files where relevant):

```bash
./scripts/publish.sh wow "Daily WoW Forever digest"
./scripts/publish.sh gw "Daily Games Workshop digest"
./scripts/publish.sh world "World news digest"
./scripts/publish.sh games "Videogames digest"
./scripts/publish.sh site "Update site presentation"
./scripts/publish.sh all "Update all pages"
```
