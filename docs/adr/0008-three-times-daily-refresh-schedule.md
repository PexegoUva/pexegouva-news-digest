# ADR 0008: Refresh schedule on the Windows server

- **Status:** Accepted
- **Date:** 2026-12-21
- **Updated:** 2026-12-22 (evening slot moved from 22:00 to 18:00 CET; Games
  Workshop moved to a single daily run at 10:00 CET and the repo checkout moved
  to `D:\projects\pexegouva-news-digest`)
- **Decision owner:** PexegoUva
- **Related:** ADR 0001, ADR 0003, ADR 0004, ADR 0006

## Context

The four section automations (WoW Forever, World News, Games Workshop and
Videogames) were defined as once-daily runs in the 14:00–14:45 CET window,
executed from a macOS checkout. The project now runs on the Windows server
(`D:\projects\pexegouva-news-digest`) and the digests refresh several times a
day: morning, afternoon and evening for WoW Forever, World News and Videogames,
and once in the morning for Games Workshop, whose news changes little during
the day.

## Decision

- Run WoW Forever, World News and Videogames three times a day in the 09:00,
  14:00 and 18:00 CET slots, staggered by 15 minutes inside each slot to avoid
  concurrent writes to the same checkout: WoW Forever at `:00`, World News at
  `:15` and Videogames at `:45`.
- Run Games Workshop once a day at 10:00 CET, after the morning slot.
- Scheduling is owned by the server's OpenCode automations (`Europe/Madrid`),
  which invoke the definitions in `automations/*.md`; each run still writes only
  its report JSON, applies the Humanizer pass, runs `scripts/build.py` and
  publishes through `scripts/publish.sh`.
- Update the reader-facing cadence labels (sidebar footers, generated-by lines,
  README and automation definitions) to match the schedule.

## Consequences

### Positive

- Readers get morning, afternoon and evening refreshes for the fast-moving
  sections without changing the template/content split or the publishing
  pipeline.
- Games Workshop runs once a day, saving nine scheduled runs per day for a
  section whose news changes little during the day.
- Exact times are visible in each page's sidebar footer.

### Negative / trade-offs

- Ten scheduled runs per day (3 + 3 + 3 + 1) instead of four on the original
  once-daily setup increase model usage and the chance of overlapping runs if a
  digest takes longer than 15 minutes.
- Each run still covers its existing news window (last 24 hours unless the
  automation says otherwise), so consecutive runs can overlap in coverage.
- The OpenCode server on the Windows host must be running for cron triggers to
  fire.
