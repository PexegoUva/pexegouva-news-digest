# Games Workshop report (three times a day)

Build today's Games Workshop report by replacing **only**
`content/games-workshop.json` (`report: "games-workshop"`) in
`/Users/pexegouva/OwnRepositories/wow-forever-digest`. It renders
`games-workshop.html`. Run three times a day at 09:30, 14:30 and 18:30 CET;
cover the current run's news window (last 24 hours, with context from the last
14 days). Latest-only: fully replace the JSON each run; do not create archives,
dated copies, backups or extra files.

## Data contract

Read `docs/CONTENT-SCHEMA.md` and copy the shapes in the current
`content/games-workshop.json`. Templates, CSS, layout, official logo injection,
battlefield guides and Wahapedia tooltips are main-owned. Never edit
`templates/`, `scripts/`, `assets/`, root HTML pages, `home.html`, `data/*.js`,
`sw.js`, `manifest.json` or another report's JSON. The only extra script allowed
is running `python3 scripts/sync-wahapedia.py` to refresh
`data/wahapedia.js` from the new content, then `python3 scripts/build.py`. Both
must exit 0 before publishing.

Keep the report completely Games Workshop-scoped: Warhammer 40,000,
Warhammer Age of Sigmar, Warhammer: The Old World and Blood Bowl. Do not show
WoW, World News or Videogames content, tags, metrics links or copy.

## Meta and required structure

`meta`: `title` = `Games Workshop News — PexegoUva News Digest — <run date>`;
`eyebrow` = `PexegoUva News Digest · Games Workshop Intelligence Briefing`;
`h1` = `Games Workshop: Warhammer News`; `subtitle` = the run date only
(`<Month D, YYYY>`); `meta` = one item,
`{"text":"Updated <YYYY-MM-DD> · <HH:MM> CET"}`.

Labels: a card `kicker` and a TL;DR tile `label` are a 1–3 word topic or source
(`Israel & Gaza`, `Blizzard`, `40k competitive`) with no ` · ` suffix, date or
verification word; a card `badge`, where used, is a 1–3 word status
(`Confirmed`, `Pending`, `Rumor`). The page shows nothing longer.

Photos (mandatory when available): check each linked source page's raw HTML for
`og:image`, `twitter:image` or a verified lead photo before writing cards and
tiles (fetch the page HTML or use `curl`; markdown conversion strips meta tags).
Add an `image` block as the first entry in the card's `blocks` when one exists:
`{"type":"image","src":"https://...","alt":"...","caption":"<source> · <date>"}`.
`src` must be an http(s) image URL taken from the source page or its metadata,
`alt` must describe the actual photo, and `caption` must credit the outlet and
story date. Never invent, guess or construct image URLs or captions, and never
use site logos, placeholders or unrelated stock images. Skip the photo only
when the card already embeds a video or the source page has no real lead image.
Add an `image` object (`{"src":"...","alt":"...","caption":"..."}`) to summary
tiles when their linked story has one. Aim to include a verified photo on the
official game cards and summary tiles where the source provides one.

Required anchors: `gw-summary`, `gw-40k`, `gw-aos`, `gw-old-world`,
`gw-blood-bowl`, `gw-videos`, `competitive-40k`, `orks-lists`, `bt-lists`,
`competitive-aos`, `gw-community`, `gw-deep-summary-title`, `gw-sources`.

Content order and structure:

1. `summary` (`id: "gw-summary"`): title `Games Workshop TL;DR`, 3–5 tiles
   (`live`, `scheduled`, `announced`, `debate`) each with a short label,
   headline, concise summary, source links and an `image` object when the
   linked story has a verified lead photo.
2. `section_head` number `Games Workshop`, title `Official News & Releases`.
3. Four official game groups, each starting with a `section_head`:
   - `number: "Game 01"`, `variant: "game-head"`, `title: "Warhammer
     40,000"`, `title_id: "gw-40k"`;
   - `Game 02`, `gw-aos`, `Warhammer Age of Sigmar`;
   - `Game 03`, `gw-old-world`, `Warhammer: The Old World`;
   - `Game 04`, `gw-blood-bowl`, `Blood Bowl`.
   Never put `.game-logo` markup in cards: the template/JS injects the
   official logo into each `.game-head` heading by ID. Under each game, use
   `cards`/`card` blocks (`official-card` for confirmed official items,
   optionally `compact-card`). Each card has a `card-head`-style kicker/title
   and source-date `meta`, an `image` block first when the linked source has a
   verified lead photo, a paragraph or `tile_list`/`bullets`, 2–4
   `fact_chips` with key numbers already stated in the card, and a `source_row`
   of direct dated links (never a plain `p.small.muted` "Sources:" line unless
   genuinely needed as `source_line`). Separate confirmed official information
   from community/press analysis and rumours. If nothing qualifies for a game
   in the window, show a short empty state instead of padding or repeating old
   news.
4. A `paragraph` (`variant: "data-note"`) for 40k rules status when relevant
   (latest dataslate/FMF/manual version, check date).
5. `section_head` number `Rumour Watch`, title `Unconfirmed Rumours & Teasers`
   followed by `cards` of `card` with class `rumor-card` and kicker tone
   `rumor`/text `Unconfirmed rumor` where applicable; never present rumours as
   official.
6. `subhead` `id: "gw-videos"`, `icon: "video"`, `title: "Watch & Listen on
   YouTube"`, then a `video_grid` with 2–5 screened videos. Verify the watch
   page title, description, chapters/transcript, channel, date, view count and
   embeddability; card entries need `id`, `title`, `meta` (channel · date ·
   approximate views · category), `why` and `thumbnail` (`hqdefault` only
   when `maxresdefault` is unavailable). Use the shared `video_grid` facade
   (click-to-play, never a direct-link video card). Follow by a `paragraph`
   (`variant: "data-note"`) stating the screening method
   (`How videos are screened: title and content are checked, primary sources
   preferred, fake leaks/rage-bait excluded, and official/reporting/analysis
   clearly labeled. View counts are approximate at capture time.`).
7. `section` `id: "competitive-40k"`, `variant: "competitive"`:
   - `section_head`: `Competitive Play · 40,000` / `Warhammer 40,000
     Competitive Scene`.
   - A compact `card` (`classes: ["competitive-card"]`) `Meta pulse — the short
     version` with a `bullets` list of 3 items only: Worlds/GT headline result,
     December/current balance-update impact on top tables, and where Orks and
     Black Templars currently sit (win rates with as-of date and sample size),
     with source links.
   - A `paragraph` (`variant: "data-note"`) explaining the rest goes deep on two
     Ork list families and two Black Templars list families with points from
     the current MFM, plus the current-window qualification.
   - `subhead` `id: "orks-lists"` (`icon` omitted) `Orks — two list families
     winning in the current window`, then `playbook_stack` with two
     `playbook_card` items (`team: "ork"`).
   - `subhead` `id: "bt-lists"` (plain) `Black Templars — two list families
     winning in the current window`, then `playbook_stack` with two
     `playbook_card` items (`team: "bt"`).
   - A final `card` (`classes: ["competitive-card"]`) holding a `table` (compare
     the four lists: List / Plan / Best for / Watch out for; row variants
     `ork-row`/`bt-row`) plus a `watch_next` (`Quick comparison & what to
     watch — Orks vs Black Templars`, pick Orks/Templars guidance and 3
     concrete signals).
   Each `playbook_card` needs a real top-placing list from the current window:
   `team`, `kicker` (e.g. `Orks · List 01`), `title`, `subtitle`,
   `source_date` (player, placing/event/date with links), `tags`,
   `army_sheet` (title `Build shell`, `aria_label`, `points_badge`, `roles` with
   `unit-chip` units: exact unit/detachment names and point costs after the
   latest MFM), `why` (engine items: detachment rules, stratagems,
   enhancements, synergies), `how_to_play` (deploy, early turns, key turn,
   mid/late game), `tactics` (IF/DO matchups and objective plan), `points`
   (exact point adjustments with `up`/`down` and what it means for this list),
   optional `facts` and `sources`. Make explanations practical enough to pilot
   the list. Never invent players, scores, win rates, lists, points or events.
8. `section` `id: "competitive-aos"`, `variant: "competitive"`:
   `Age of Sigmar Competitive Scene` — World Championships/GT results and top
   lists, meta win-rate stats with tool, as-of date and sample size, balance
   update impact, community reaction and `watch_next`. Keep it concise and
   visual (cards, `stat_grid` with `layout: "three"` if useful, `meta_board`,
   `fact_chips`, `source_row`, `tile_list`).
9. `section` `id: "gw-community"`, `variant: "digest"`: `Games Workshop` /
   `What the Player Base Thinks`:
   - `subhead` plain `Top Themes`, then `cards` (`layout: "two"`) of 5–6
     `community-card` cards with evidence, `fact_chips`/paragraphs and direct
     links.
   - `deep_summary` `id: "gw-deep-summary"`,
     `title_id: "gw-deep-summary-title"`, 4–5 substantial synthesized
     `takeaways`, optional `tag`s, ending with a `watch_next` (3–5 concrete
     signals).
   - `subhead` plain `Praise`, then `card` `classes: ["positive"]` with a
     `bullets` list; `subhead` plain `Complaints & Concerns`, then `card`
     `classes: ["negative"]` with a `bullets` list; `subhead` plain
     `Notable Threads / Posts`, then one `card` containing a `threads_inline`
     block (title, forum/subreddit, direct link, one-line takeaway, pill).
10. `note` `id: "gw-sources"`: `paragraphs` starting `**Sources & method.**`
    separating official sources
    from community/press/tournament trackers/rumours, explaining the list guide
    method and current MFM, and ending with the generated-by line for the
    `Games Workshop news digest — three times a day` automation.
    Keep every link in the evidence body/metadata, not just here.

## Competitive data rules

- Attribute tournament stats clearly as unofficial community trackers (Best
  Coast Pairings, Listhammer, FLG Stats, War Council, Tabletop
  Battles/Goonhammer, Infinite Archive, What's Hot 40K, Lexmechanic,
  Spritehammer/MFMDiff/Praetorium) and note single-event or small-sample
  caveats. Never invent stats, lists, points or results.
- Treat official GW sources as authoritative for rules, points, FAQs, release
  claims and dates. If sources conflict, state both; if a source is unavailable,
  say so rather than filling the gap.
- Unit-chip labels in `army_sheet` roles feed Wahapedia tooltip discovery. Use
  real datasheet/detachment names. Run `python3 scripts/sync-wahapedia.py` after
  writing the JSON; then `python3 scripts/build.py` fails if any chip cannot
  resolve to a unit or rule. If sync fails, keep the previous
  `data/wahapedia.js` untouched and report the failure.

## Sources to check each run

Official Games Workshop:

- Warhammer Community news/features/articles: https://www.warhammer-community.com/en-gb/
- Topic/tags pages for Warhammer 40,000, Warhammer Age of Sigmar, Warhammer: The Old World, Blood Bowl, Warcry and Downloads
- Christmas Countdown hub when active: https://www.warhammer-community.com/en-gb/articles/ogtgmzmn/the-christmas-countdown-hub/
- Warhammer 40,000 Rules, Updates and Points: https://40k-rules.warhammer-community.com/en
- Downloads pages: `/en-gb/downloads/warhammer-40000/`, `/warhammer-age-of-sigmar/`, `/warhammer-the-old-world/`, `/blood-bowl/`
- Official Warhammer YouTube: https://www.youtube.com/@officialwarhammer — every video must pass the screening protocol

Community, press, tournament lists and competitive data:

- Reddit: r/Warhammer, r/Warhammer40k, r/WarhammerCompetitive, r/spacemarines, r/WarhammerOldWorld, r/WarhammerFantasy, r/ageofsigmar, r/bloodbowl, r/BlackTemplars
- Frontline Gaming / FLG Stats: https://store.frontlinegaming.org/blogs/news and https://store.frontlinegaming.org/pages/stats
- Best Coast Pairings, Listhammer (https://listhammer.info/), War Council (https://warcouncil.co/meta), Cadetcraft, Spritehammer points/MFM changes, Praetorium/MFMDiff, Tabletop Battles/Goonhammer Competitive Innovations (https://tabletopbattles.com/category/columns/40k-competitive-innovations/), Infinite Archive (https://www.infinitearchive.org/factions/black-templars), What's Hot 40K, Lexmechanic, Wargamer, Spikey Bits, Bell of Lost Souls, Goonhammer, NuffleZone, Holywizy, Plastic Craic, GamesRadar+/PC Gamer where relevant
- For list guides: open the linked event/army list sources and use real top-placing Ork and Black Templars lists from the current meta; explain exact detachments, enhancements, points and play patterns. Never invent a list or placement.

## Humanizer editing pass (mandatory)

Before the build, load and apply `.opencode/skills/humanizer/SKILL.md` to all
reader-facing prose in `content/games-workshop.json` (titles, TL;DR text, card
paragraphs, chips, labels, takeaways, watch-next signals, notes, empty states,
meta values), preserving `.unit-chip` names and point costs exactly. Edit prose
only: never invent or alter facts, quotes, links, dates, numbers, labels,
statuses or conclusions; preserve all markup/schema fields, block types, IDs
and required labels. Never mention the humanizer, AI or the editing pass in
page copy. Re-run `python3 scripts/build.py` after editing.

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
2. Write only `content/games-workshop.json`.
3. Run:

   ```bash
   python3 scripts/sync-wahapedia.py
   python3 scripts/build.py
   ```

   If Wahapedia sync fails, leave previous `data/wahapedia.js` untouched and
   report it. Build must exit 0.
4. Publish:

   ```bash
   ./scripts/publish.sh gw "Daily Games Workshop digest $(date '+%Y-%m-%d %H:%M')"
   ```

   This stages the JSON, generated `games-workshop.html` and refreshed
   `data/wahapedia.js`, pushes an `update/*` branch, and GitHub Actions checks
   the build and opens/merges the PR. Do not push directly to `main`, use `gh`
   locally or merge manually.
5. Reply briefly with paths changed and whether the branch was pushed
   successfully (workflow URL if available).
