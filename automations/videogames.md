# Videogames report (three times a day)

Build today's Videogames report by replacing **only**
`content/videogames.json` (`report: "videogames"`) in
`/Users/pexegouva/OwnRepositories/wow-forever-digest`. It renders
`videogames.html`. Run three times a day at 09:45, 14:45 and 18:45 CET; cover
the current run's news window (last 24 hours with rolling verified context from
the last 7 days). Steam Charts, review counts, launch data and the latest
Nairril transcript are captured fresh at run time. Latest-only: fully replace
the JSON each run; do not create archives, dated copies, backups or extra files.

## Data contract

Read `docs/CONTENT-SCHEMA.md` and copy the shapes in the current
`content/videogames.json`. Templates, CSS, layout, MMO board and scripts are
main-owned. Never edit `templates/`, `scripts/`, `assets/`, root HTML pages,
`home.html`, `data/*.js`, `sw.js`, `manifest.json` or another report's JSON.
Run `python3 scripts/build.py` after writing the JSON; it must exit 0.

## Meta and required anchors

`meta`: `title` = `Videogames — PexegoUva News Digest — <run date>`;
`eyebrow` = `PexegoUva News Digest · MMOs & Steam Desk`; `h1` = `Videogames`;
`subtitle` = the run date only (`<Month D, YYYY>`); `meta` = one item,
`{"text":"Data captured <YYYY-MM-DD> · <HH:MM> CET"}`.

Labels: a card `kicker` and a TL;DR tile `label` are a 1–3 word topic or source
(`Israel & Gaza`, `Blizzard`, `40k competitive`) with no ` · ` suffix, date or
verification word; a card `badge`, where used, is a 1–3 word status
(`Confirmed`, `Pending`, `Rumor`). The page shows nothing longer.

Photos (mandatory when available): check each linked source page's raw HTML
(Steam store/news pages, official studio posts and named outlets) for
`og:image`, `twitter:image` or the page's real lead image before writing cards
and tiles (fetch the page HTML or use `curl`; markdown conversion strips meta
tags). Add an `image` object
(`{"src":"https://...","alt":"...","caption":"<source> · <date>"}`) to the
`summary` tile when its linked story has a real lead photo, and/or an `image`
block as the first entry in a `card`'s `blocks` when that card has one. `src`
must be an http(s) image URL taken from the source page or its metadata, `alt`
must describe the actual photo, and `caption` must credit the outlet and story
date. Never invent, guess or construct image URLs or captions, and never use
game logos, placeholders or unrelated stock images. Skip the photo when the
card already embeds a video or the source page has no real lead image.

Required anchors: `vg-summary`, `steam-charts`, `patch-radar`, `mmo-pulse`,
`launches`, `vg-deep`, `vg-sources`.

## Editorial rules (mandatory)

- Steam Charts numbers are a point-in-time snapshot, not total players, owners
  or subscribers. State that Steam-only counts undercount games with standalone
  launchers and consoles. Label capture date and time.
- Separate chart rank from quality: show review health (percentage positive,
  all-time and recent counts with dates) beside concurrency and top-seller
  rank. Reviews are self-selected and can be affected by review bombing.
- Coverage follows a curated watchlist of Warhammer 40,000 and ARPG titles plus
  similar releases. Never publish a Steam profile link, username, playtime,
  achievements, library list or library stats on the page, and never phrase
  coverage as games the reader owns or plays.
- Track official Return of Reckoning news from
  https://returnofreckoning.com/en/news in the MMO pulse. Link patch notes,
  roadmaps and events to their official posts. Label Public Test Server (PTS)
  changes and roadmap plans Pending until they ship to the live server.
- Use Nairril / Nai News at https://www.youtube.com/@nairril as an additional
  lead source across MMO and patch coverage: read the latest weekly video's
  transcript (Spanish auto-generated captions are acceptable), translate and
  paraphrase relevant claims, and verify proper nouns, dates and claims against
  official studio, Steam or named reporting before labelling. Treat transcripts
  as leads, not confirmation. When a video conflicts with a primary source, the
  primary source wins and the claim stays Mixed or Pending. Never invent quotes,
  translations, video IDs, titles, durations or view counts.
- Label claims Confirmed, Pending or Mixed in story cards where a claim is
  made. Treat announced mergers and Early Access/beta dates as not shipped, and
  publisher exits as not closures.
- Prefer primary Steam/official-studio pages and named reporting (VGC, Variety,
  MassivelyOP, MMOHuts, MMORPG); exclude anonymous leaks, social-only claims,
  content farms and clickbait.
- Keep the page visual-first: stat tiles, bar comparisons, game cards,
  timelines and source chips linking to sources instead of long text.
- Real game icons in MMO Pulse (MANDATORY): every game card in
  `section id="mmo-pulse"` must use `logo: {"image": "assets/mmo/<file>"}` with
  the existing file: Final Fantasy XIV `final-fantasy-xiv.png`, The Elder
  Scrolls Online `elder-scrolls-online.png`, Guild Wars 2 & Guild Wars 3
  `guild-wars-2.jpg`, Old School RuneScape `old-school-runescape.png`, RuneScape
  3 `runescape-3.png`, World of Warcraft: Forever `wow-forever.png`, Where Winds
  Meet `where-winds-meet.png`, Throne and Liberty `throne-and-liberty.png`,
  Return of Reckoning `return-of-reckoning.png`, Lost Ark `lost-ark.png`,
  ArcheAge Chronicles `archeage-chronicles.jpg`, Pirate Royalty
  `pirate-royalty.png`. If a new game appears and no icon exists in
  `assets/mmo/`, keep a `{"monogram": "XX"}` fallback and report the missing
  icon; do not invent image URLs, hotlink external icons or edit asset files.
  Non-game cards such as Industry watch keep monogram unless an existing asset
  exists.

## Structure

1. `summary` (`id: "vg-summary"`): title `Videogames TL;DR`, 5–7 tiles
   covering the day's biggest verified developments (Steam chart reality
   check, patch radar, MMO pulse, launches, launch-date check), each with a
   short label, headline, 1–2 sentences, 2–3 direct source links and an `image`
   object when the linked story has a verified lead photo.
2. Section `steam-charts` (`Section 01`, `Steam Charts · How MMOs Are Actually
   Doing`): `topic-note` caveat (Steam concurrency is a point-in-time
   snapshot, not total players or subscribers, and Steam-only numbers
   undercount MMOs with standalone launchers and consoles); `stat_grid` with 4 snapshot numbers;
   `chart_grid` with a wide concurrency `bar_chart` card, a regional top-sellers
   `chart_card` with `tile_list` and `source_row`, and a review-health
   `bar_chart` card with `paragraph` (`data-note`) and `source_row`. Re-capture
   from Steam public charts at run time. If Steam is unavailable, retain the
   previous `content/videogames.json` snapshot clearly labelled with its
   original capture date and report the failure; never invent or silently
   reuse old numbers as new.
3. Section `patch-radar` (`Section 02`, `Games Desk · Patch Radar`):
   `topic-note` explaining the Warhammer 40,000 / ARPG watchlist and that no
   Steam profile or library is shown or linked; `stat_grid` with 4 snapshot
   tiles; `mmo_board` with 5–6 `game_card` items (classes `healthy`, `caution`,
   `pending`, `mixed` as appropriate) covering official patches, hotfixes and
   announcements, each with `name`, `logo`, `status`, 2–3 concise `bullets`,
   optional `facts` and `sources`; optional `card` `analysis-card`/`mt-16` for a
   similar-games extended watchlist (`tile_list` + `source_row`). Verify every
   patch name, date and link.
4. Section `mmo-pulse` (`Section 03`, `MMO Pulse · Patches, Events and
   Calendar`): `topic-note` linking WoW: Forever daily coverage to
   `index.html`; one `mmo_desk` block and the trailing `mmo-note` paragraph.
   - `mmo_desk.timeline`: `label` `MMO calendar · next twelve weeks`; `steps`
     covering dates from the run date onward (`status` `next` for the current
     or next day, `pending` for later dates; `done` is accepted but not
     rendered). Every step needs `date` display text, `start` ISO
     `YYYY-MM-DD`, optional `end` ISO for multi-day ranges, `status`, `kind`
     (`patch|event|launch|deadline|industry`), `game`, `event` (short title
     without repeating the game name) and `state`. Do not include dates before
     the run date; the page counts only from the day it is opened.
   - `mmo_desk.games`: 5–7+ `game_card` items across FFXIV, ESO, Guild Wars 2,
     Old School RuneScape / RuneScape, Throne and Liberty, Return of
     Reckoning, World of Warcraft: Forever and other major MMOs with verified
     news, plus an industry watch card. Every game card must include its real
     `.game-logo` image via `logo.image` per the icon rule (monogram only for
     non-game cards or a game with no existing asset). Include official Return
     of Reckoning news with PTS and roadmap items labelled Pending. This
     replaces the old `stat_grid`, `mmo_board` and `timeline` blocks inside
     `mmo-pulse`; the pulse cards are computed from the timeline.
   - Trailing `paragraph` with `variant: "mmo-note"` renders folded as "Also
     this week" and keeps linking `index.html`.
5. Section `launches` (`Section 04`, `Steam Launch Radar`): `topic-note`
   explaining recent PC launches relevant to MMO/ARPG players from Steam store
   pages and Top New Releases; `mmo_board` with 4–5 `game_card` items with
   release status, price in EUR for the Spain store region, review health with
   counts and dates, concise bullets and sources. Do not present Early Access or
   beta as full launch.
6. `deep_summary` `id: "vg-deep"`, `title_id: "vg-deep-title"`: `Big picture`
   with three threads connecting Steam, the 40k watchlist and the MMO pulse;
   3 substantial `takeaways`; `watch_next` with 4–6 dated signals.
7. `note` `id: "vg-sources"`: `paragraphs` starting `**Sources &
   method.**` (Steam capture/review caveats, watchlist scope, no Steam
   profile/library, transcript-as-lead method, PTS pending policy,
   source-verification exclusions, and the generated-by line for the
   `Videogames digest — three times a day` automation) and `sources_list`
   grouping Additional source (Nairril / Nai News), Steam Charts, Watchlist
   official news, Game store pages, Official MMO sources and Reporting.

## Verification and source-checking protocol

- Verify every factual claim against the linked primary page or named outlet;
  open pages and transcripts when possible. Never rely on search snippets,
  social posts, anonymous leaks or AI-generated summaries alone.
- Never invent links, dates, quotes, prices, percentages, concurrent player
  counts, chart ranks, review counts, review percentages, patch notes, game
  events, video IDs, durations or view counts.
- Contested or significant facts need two independent reputable outlets or a
  primary source. If sources conflict, state each account explicitly and
  attribute it; do not pick a side. If a creator transcript conflicts with a
  primary source, the primary source wins and the claim is Mixed or Pending.
- Exclude fabricated stories, unverified rumours/leaks, social-only claims,
  content farms/AI slop, aggregators, rage-bait, clickbait headlines and
  speculation presented as fact. Label claims Confirmed (primary source),
  Pending (announced/approval/beta/PTS not shipped) or Mixed (conflicting or
  partial evidence). Announced mergers and Early Access/beta dates are not
  shipped; publisher exits are not closures.
- If no verified story qualifies for a section, use a short dated verified
  context card or empty state rather than padding. If every source fails, retain
  the previous `content/videogames.json` untouched and report the failure.

## Sources to check each run

- Steam Charts: https://store.steampowered.com/charts/mostplayed · Top Sellers
  US https://store.steampowered.com/charts/topselling/US · Top Sellers Spain
  https://store.steampowered.com/charts/topselling/ES · current weekly US chart
  https://store.steampowered.com/charts/topsellers/US/<YYYY-M-D> · current Top
  New Releases chart
  https://store.steampowered.com/charts/topnewreleases/<month>_<year> · Steam
  store app pages for review counts, prices and release status.
- Watchlist official Steam news hubs and studio pages, including Space Marine 2
  (app 2183900), Darktide (app 1361210), Dawn of War IV (app 2272360), Path of
  Exile 2 (app 2694490), Lost Ark (app 1599340), Valheim (app 892970), Wolcen 2,
  Erenshor, Farever, plus official Warhammer 40,000 / ARPG studio
  announcements.
- Return of Reckoning official news: https://returnofreckoning.com/en/news
  (patch notes, PTS notes, roadmaps, events).
- Official MMO sources: FFXIV Lodestone (na.finalfantasyxiv.com/lodestone), ESO
  news (elderscrollsonline.com), Guild Wars 2 news (guildwars2.com), Old School
  RuneScape / RuneScape news (secure.runescape.com), Throne and Liberty
  official/Steam news, Where Winds Meet, Palia, EverQuest / EverQuest Legends,
  Tibia (cipsoft.com), and other official studio/community posts.
- Additional lead source: https://www.youtube.com/@nairril and the latest Nai
  News video page + Spanish transcript (MMO and patch coverage leads only).
- Named reporting and verification: VGC, Variety, MassivelyOP, MMOHuts,
  MMORPG.com, GamesIndustry.biz; verify or add context, never repeat anonymous
  leaks.

## Humanizer editing pass (mandatory)

Before the build, load and apply `.opencode/skills/humanizer/SKILL.md` to all
reader-facing prose in `content/videogames.json` (headings, TL;DR tiles, card
paragraphs, chips, labels, takeaways, watch-next signals, notes, empty states,
human-readable meta strings). Edit prose only: never invent or alter facts,
quotes, links, dates, numbers, labels, statuses or conclusions; preserve all
block types, fields, IDs, chart data, icons and protected labels. Never mention
the humanizer, AI or the editing pass in page copy. Re-run
`python3 scripts/build.py` after editing.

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
2. Write only `content/videogames.json`, then run
   `python3 scripts/build.py` from the repo. Before publishing, verify every MMO
   Pulse game card uses its real `assets/mmo/` icon in `logo.image` (monogram
   only for non-game cards or a game with no existing asset).
3. After the build passes:

   ```bash
   ./scripts/publish.sh games "Daily Videogames digest $(date '+%Y-%m-%d %H:%M')"
   ```

   This stages the JSON and generated `videogames.html`, pushes an `update/*`
   branch, and GitHub Actions checks the build and opens/merges the PR. Do not
   push directly to `main`, use `gh` locally or merge manually.
4. Reply briefly with paths changed and whether the branch was pushed
   successfully (workflow URL if available).
