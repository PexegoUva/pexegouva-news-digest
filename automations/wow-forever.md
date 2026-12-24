# WoW Forever report (three times a day)

Build today's World of Warcraft: Forever report by replacing **only** these two
data files in `/Users/pexegouva/OwnRepositories/wow-forever-digest`:

1. `content/index.json` (`report: "wow-news"`) → renders `index.html`
2. `content/metrics.json` (`report: "wow-metrics"`) → renders `metrics.html`

Run three times a day at 09:00, 14:00 and 18:00 CET.

Cover only the current run's news window (last 24 hours, with verified context
where useful). This is a latest-only report: each run fully replaces both JSON
files. Do not create archives, dated copies, backups or extra files.

## Data contract

Read `docs/CONTENT-SCHEMA.md` and copy the shapes in the current
`content/index.json` and `content/metrics.json`. The site shell, CSS, layout,
filter, boss modal, hero and footer live in `templates/`, `assets/` and
`scripts/render.py`. Never edit `templates/`, `scripts/`, `assets/`, root HTML
pages, `home.html`, `data/*.js`, `sw.js`, `manifest.json` or another report's
JSON. The only non-JSON write allowed is running
`python3 scripts/sync-boss-details.py` when refreshing boss detail data; it also
downloads missing figurine renders into `assets/bosses/`.

Run `python3 scripts/build.py` after writing the JSON. It must exit 0. The
build validates every block, rich-text link, percentage, required section ID
and template anchor.

Keep both reports completely WoW: Forever-scoped. Do not mix in Games
Workshop, World News or Videogames content. Stats belong only in
`metrics.json`, news only in `index.json`.

## `content/index.json` (WoW News)

Meta fields:

- `title`: `WoW: Forever News — PexegoUva News Digest — <run date>`
- `eyebrow`: `PexegoUva News Digest · Azeroth Intelligence Briefing`
- `h1`: `WoW: Forever`
- `subtitle`: the run date only (`<Month D, YYYY>`)
- `meta`: one item, `{"text":"Updated <YYYY-MM-DD> · <HH:MM> CET"}`.

Labels: a card `kicker` and a TL;DR tile `label` are a 1–3 word topic or source
(`Israel & Gaza`, `Blizzard`, `40k competitive`) with no ` · ` suffix, date or
verification word; a card `badge`, where used, is a 1–3 word status
(`Confirmed`, `Pending`, `Rumor`). The page shows nothing longer.

Photos (mandatory when available): check each linked source page's raw HTML
(Wowhead, Blizzard, forums and named outlets) for `og:image`, `twitter:image`
or a verified lead photo before writing cards and tiles (fetch the page HTML or
use `curl`; markdown conversion strips meta tags). Add an `image` block as the
first entry in the card's `blocks` when one exists:
`{"type":"image","src":"https://...","alt":"...","caption":"<source> · <date>"}`.
`src` must be an http(s) image URL taken from the source page or its metadata,
`alt` must describe the actual photo, and `caption` must credit the source and
story date. Never invent, guess or construct image URLs or captions, and never
use site logos, placeholders or unrelated stock images. Skip the photo when
the card already embeds a video or the source page has no real lead image. Add
an `image` object (`{"src":"...","alt":"...","caption":"..."}`) to summary
tiles when their linked story has one.

Required content anchors (the template sidebar links to them):
`summary`, `team`, `patch-notes`, `tuning`, `pvp-gear`, `videos`, `players`,
`themes`, `sentiment`, `threads`, `deep-summary`, `sources`.

Structure:

1. `summary` block (`id: "summary"`): title `TL;DR` with 3–5 `tiles` (`live`,
   `scheduled`, `announced` or `debate`), each with a short label, headline,
   concise summary, inline source links in `text` or `links` and an `image`
   object when the linked story has a verified lead photo. Add a short `This week at a glance`
   `timeline` when useful.
2. A `paragraph` with `variant: "data-note-lead"` linking to `metrics.html`
   (`Population, level bands and raid completion → WoW Metrics ...`).
3. `section` `id: "team"` (`Section 01`, `From the WoW: Forever Team`):
   - `subhead` `id: "patch-notes"`, `icon: "notes"`,
     `title: "Patch Notes & Hotfixes"`, then a `card` (id `tuning`,
     `official-card`) with kicker, title, badge/meta, an `image` block first
     when the linked source has a verified lead photo, `delta_strip` or
     `impact_row`, `tile_list` grouping changes by topic/class, and a source
     line/row.
   - `subhead` `icon: "news"`, `title: "News & Announcements"`, then a
     `cards` two-column grid with `official-card`/`community-card` cards; give
     the horizontal-progression/context card `id: "pvp-gear"`.
   - `subhead` `id: "videos"`, `icon: "video"`,
     `title: "Watch & Listen on YouTube"`, then a `video_grid` with 2–5
     screened videos, followed by a `paragraph` (`variant: "data-note"`)
     explaining screening. Videos use `video_grid` (click-to-play
     `media-embed` facade); never use direct-link video cards.
   - `subhead` `icon: "insights"`, `title: "Developer Insights"`, then a
     `cards` two-column grid of notable dev notes/quotes and what they signal.
4. `section` `id: "players"` (`Section 02`, `What the Player Base Thinks`):
   - `subhead` `id: "themes"`, `icon: "chat"`, `title: "Top Themes"`, then a
     `cards` grid (`layout: "two"`, `classes: ["theme-grid"]`) of 3–6 theme
     cards with evidence and links.
   - `deep_summary` `id: "deep-summary"`, `title_id: "deep-summary-title"`:
     4–5 substantial synthesized takeaways (not restated theme bullets), each
     on meaning, stakes, who is affected and how themes connect. Put
     `What to watch next` (3–5 concrete signals) in `watch_next`.
   - `feedback_grid` `id: "sentiment"` with two columns: Praise
     (`praise-title`) and Complaints & Concerns (`concerns-title`), each a
     `positive`/`negative` card with a `bullets` list.
   - `subhead` `id: "threads"`, `icon: "thread"`, `title: "Notable Threads /
     Posts"`, then `cards` (`layout:"two"`, `classes:["thread-grid"]`) of
     `thread_card` items: title, forum/subreddit, direct link, rough
     engagement and one-line takeaway.
5. `note` `id: "sources"`: paragraphs separating official/confirmed sources,
   community & press, and rumours/datamined/speculation. Cite every claim with
   a direct dated link. Use empty states instead of padding. End the
   sources/method note in both reports with the generated-by line for the
   `WoW Forever digest — three times a day` automation.

## `content/metrics.json` (WoW Metrics)

Meta fields:

- `title`: `WoW: Forever Metrics — PexegoUva News Digest — <refresh date>`
- `eyebrow`: `PexegoUva News Digest · Azeroth Intelligence Briefing`
- `h1`: `WoW: Forever Metrics`
- `subtitle`: standard subtitle (`Population, level distribution, raid
  completion, census growth and roster mix — the server pulse side of the
  digest, refreshed three times a day alongside the news.`)
- `meta`: one item, `{"id":"last-updated","text":"Last updated <date/time>"}`
- `footer_date`: `<Month D, YYYY>`

Structure: one `section` `id: "stats"`, `variant: "stats"` (`Server pulse` /
`Azeroth by the Numbers`) containing:

1. `stats_head` with number `Server pulse`, title `Azeroth by the Numbers`
   (`title_id: "stats-title"`), subtitle, source chips (DistillNote
   population, realms and levels; WoW Forever Progress raids; class, role and
   spec distribution) and a pill with read dates.
2. `kpi_grid` with 4 KPIs: total tracked characters, share at level 60,
   median level, tracked guilds with at least one raid kill.
3. `chart_grid` with six `chart_card` items (all `wide: true`):
   - `Characters by level band` (`bar_chart`): 10–19, 20–29, 30–39, 40–49,
     50–59, 60 with percentages and counts; highlight level 60. Use the latest
     DistillNote census.
   - `Who has finished the first raids?` (`raid_chart`): raid clear bars
     (Barrow Deeps, Hyjal Summit, Onyxia's Lair) plus tabs/panels and boss
     cards (guilds killed, world first and date) matching `data/bosses.js`
     boss IDs, with local figurine renders for all listed bosses. Include the
     tracker data note. Run `python3 scripts/sync-boss-details.py` if boss
     details or renders are refreshed; the script downloads missing figurines
     into `assets/bosses/` and stores local paths.
   - `Class mix at level 60` (`class_stack`): all nine classes with
     percentages and Solarized palette colors; include the legend data.
   - `Census growth since launch` (`bar_chart`): selected DistillNote daily
     ruleset totals (PvE + PvP + RP + RP-PvP) from the first reading to the
     latest, widths scaled to the latest total, plus a data note with the
     absolute gain, percentage gain and days with no reading.
   - `Realms, factions and regions` (`bar_chart` blocks): ruleset shares and
     character counts, overall Alliance/Horde split, and EU/US/KR/TW counts
     and shares (note that CN is not counted), with captions above each
     `bar_chart` block.
   - `Roles and top specs at level 60` (`bar_chart` blocks): tank, healer and
     damage shares among characters with a known role (damage as the
     remainder), then the top 10 specs with percentages and character counts;
     scale spec bars to the top spec and note that specs are estimated from
     Armory talent trees. Use the same WFP roster capture as the class chart.
   End with a `paragraph` (`variant: "data-note"`) explaining how to read the
   censuses: characters ≠ unique players, independent fan sites with different
   samples, as-of/read dates, and not official Blizzard population totals.

If every stats source fails, retain the previous metrics numbers with their
original as-of label and update only the refresh attempt time in the
data files. Never invent numbers or edit templates/root pages.

## YouTube screening protocol (both reports)

1. Open the video watch page and inspect actual title, description, chapters
   and transcript/captions when available. Judge title AND content; never rely
   only on a search snippet or thumbnail.
2. Prefer the official World of Warcraft/Blizzard channel, established
   outlets/creators doing original reporting, and videos citing Blizzard
   posts, patch notes, build IDs/dates, in-game tests, Warcraft Logs or direct
   developer quotes.
3. Exclude fabricated patch notes/leaks with no primary source, AI-slop,
   reuploads/compilations, rage-bait, misleading titles, claims contradicted
   by official sources, speculation presented as fact and videos that only
   cite another video.
4. Treat ALL CAPS, `WARNING`, `INSANE`, `BROKEN`, `YOU WON'T BELIEVE`, `THIS
   CHANGES EVERYTHING`, `EXPOSED`, `FAKE`, `SCAM`, `SECRET`, `NOBODY`, excessive
   punctuation, `100%` and `must see` as yellow flags requiring stronger
   evidence.
5. Classify each included video as Official, Reporting, Analysis/Opinion or
   Community reaction; label opinion/reaction clearly.
6. Verify the YouTube ID, title, channel, date and approximate views. The
   renderer uses `https://i.ytimg.com/vi/<id>/maxresdefault.jpg`; verify it
   exists and set `"thumbnail": "hqdefault"` only when maxres is missing.
   Never invent video IDs, view counts or quotes. Fewer good videos is better
   than one fake or clickbait link.

## Sources to check

Official WoW Forever team:

- Blizzard News / World of Warcraft feed: https://news.blizzard.com/en-us/feed/world-of-warcraft
- https://worldofwarcraft.blizzard.com/en-us/news
- Official WoW US/EU forums, blue posts and Drustvar Blue Tracker: https://drustvar.com/blue-tracker
- Official World of Warcraft YouTube channel

Community and press:

- Reddit r/wowforever and r/classicwow
- Wowhead, Icy Veins, Warcraft Tavern (https://www.warcrafttavern.com/forever/news/), MMO-Champion, Blizzard Watch, Massively Overpowered, GamesRadar/PC Gamer, Vice
- WoW Forever News https://wow-forever.news/, halfbakedwarcraft.com, foreverchanges.pro, maxdps.com/forever/patch-notes/unlisted (label datamined/unconfirmed)
- YouTube creators covering Forever news, reactions, raids, guides and sentiment — every candidate must pass the screening protocol
- Interviews with Blizzard leadership

Statistics (fetch fresh each run):

- https://distillnote.com/meta/population
- https://wowforeverprogress.com/en/raids
- https://wowforeverprogress.com/en/class-distribution

For the extra charts, read DistillNote's ruleset and region tables (PvE, PvP,
RP, RP-PvP; EU/US/KR/TW; daily totals for growth) and WoW Forever Progress's
role and top-spec rows on the class-distribution page. Keep their capture times
with the existing read dates; if a sub-table is unavailable, omit that metric
rather than inventing numbers.

Treat official Blizzard sources as authoritative. Never invent video IDs, view
counts, stats, quotes or sources. For stats, record each site's as-of/read
date and keep datasets separate.

## Humanizer editing pass (mandatory)

Before building, load and apply `.opencode/skills/humanizer/SKILL.md` to all
reader-facing prose strings in both JSON files: headings, tiles, paragraphs,
chips, labels, takeaways, watch-next signals, notes, empty states and
human-readable meta values. Edit prose only: do not invent facts, quotes,
links, dates, numbers, names or conclusions; preserve every claim, attribution,
date, uncertainty label and link target exactly. Do not change structure, block
types, IDs or required labels. Never mention the humanizer, AI or editing pass
in page copy. Re-run `python3 scripts/build.py` after editing.

## Publishing

1. Sync the repo first:

   ```bash
   cd /Users/pexegouva/OwnRepositories/wow-forever-digest
   git fetch origin
   git checkout main
   git pull --ff-only origin main
   ```

   If checkout fails because of local changes, stop and report; do not discard
   files.
2. Write only `content/index.json` and `content/metrics.json` (plus optionally
   run `python3 scripts/sync-boss-details.py` when refreshing bosses, which may
   add renders under `assets/bosses/`), then run `python3 scripts/build.py`.
3. After the build passes:

   ```bash
   ./scripts/publish.sh wow "Daily WoW Forever digest $(date '+%Y-%m-%d %H:%M')"
   ```

   This stages the two JSON data files, generated `index.html` and
   `metrics.html`, and `data/bosses.js` plus `assets/bosses/` when changed,
   pushes an `update/*` branch, and GitHub Actions checks the build and
   opens/merges the PR. Do not push directly to `main`, use `gh` locally or
   merge manually.
4. Reply briefly with paths changed and whether the branch was pushed
   successfully (workflow URL if available).
