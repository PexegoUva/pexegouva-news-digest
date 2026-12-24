# ADR 0009: Videogames MMO Pulse & Calendar desk

- **Status:** Accepted
- **Date:** 2026-12-24
- **Decision owner:** PexegoUva
- **Related:** ADR 0004, ADR 0005, ADR 0007

## Context

The MMO Pulse section on `videogames.html` rendered a 2-column grid of
collapsed `game_card` folds, a `stat_grid` snapshot, a horizontal timeline and
a long "Also this week" paragraph. The timeline squeezed 31 entries into
7 equal columns, repeated the same events across three blocks, mixed past and
upcoming dates, and had no filtering or alternate views. The owner asked for a
UI/UX redesign that counts only from the day the page is opened because past
dates are already known.

## Decision

1. Add the deterministic `mmo_desk` block to `scripts/render.py`, rendered from
   `content/videogames.json` section `mmo-pulse`. It holds `timeline` (steps
   with `date`, `start`, optional `end`, `status`, `kind`, `game`, `event`,
   `state`) and `games` (the existing `game_card` items).
2. Render three views from the same data in `assets/videogames.js`:
   - **Agenda** (default): day-grouped entries with month/day headings,
     status and kind labels, plus quick pulse cards (Today/Next up, This week,
     Window at a glance).
   - **Calendar**: month grid and selected-day panel.
   - **By game**: compact one-row-per-game folds with status, next date, facts,
     bullets and sources.
3. The page counts only from the local day it is opened. The server omits
   `done` steps; the client also hides any entry whose `end` is before today
   and computes week/month windows, filters, counts, calendar months and the
   next date per game from today. Quick cards, filter chips, search and the
   result line always state the day used.
4. Replace the server-rendered `stat_grid`, `mmo_board` and timeline markup in
   `mmo-pulse` with `mmo_desk`; the automation brief and schema document the
   new shape. The trailing `mmo-note` paragraph renders as a folded "Also this
   week" note.
5. Remove the page-level `#digest-filter` bar from `templates/videogames.html`
   so the calendar has one scoped search (`/`) and filter bar. Add
   `assets/videogames.js` to `sw.js` and `scripts/publish.sh`, and bump the
   service-worker cache.

## Consequences

- Past entries are no longer rendered or counted; opening the same static
  snapshot on a later day naturally drops dates that have passed.
- The calendar and game rows are real HTML before JS runs; `assets/videogames.js`
  progressively filters, builds the Calendar view, and updates counts for the
  current day.
- Content automations must emit `start`/`end` ISO dates, `kind`, `game` and a
  short `event` title without the game name for each timeline step.
- The older `timeline` block remains for the WoW News summary timeline.
