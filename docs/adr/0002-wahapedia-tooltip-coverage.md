# ADR 0002: Wahapedia tooltip resolution must cover every competitive `.unit-chip`

- **Status:** Accepted
- **Date:** 2026-12-16
- **Decision owner:** PexegoUva
- **Related:** ADR 0001, `scripts/sync-wahapedia.py`, `templates/games-workshop.html`

## Context

The competitive section renders each unit/detachment as a `.unit-chip`. The Wahapedia widget binds hover/focus/click cards to those chips using `data/wahapedia.js`.

Coverage was partial in practice:

- `data/wahapedia.js` only contained a hand-picked `UNITS_40K` list. Newly featured datasheets were missing (for example `Boyz`, `Wazbom Blastajet`, `Ghazghkull Thraka`, `Warboss`, `Beast Snagga Boyz`, `Gladiator Valiant`, `Land Raider`, `Repulsor Executioner`, `Invader ATV`, `Assault Intercessors w/ Jump Packs`).
- Detachment chips such as `Blitz Brigade`, `Green Tide`, `Flyboyz`, `Ironstorm Spearhead` and `Marshal’s Household` were rendered as `.unit-chip` but were not units, so they never received a rule tooltip.
- A missing mapping failed silently: the chip simply rendered without `waha-ref` and had no affordance.
- `Eradicator Squad` is not a Wahapedia datasheet name (the datasheets are `Eradicator Squad with Melta Rifles` / `with Heavy Bolters`), so it needed an explicit alias rather than exact matching.

## Decision Drivers

- Every visible competitive `.unit-chip` should have a tooltip when a Wahapedia entry exists.
- New content should be able to introduce a new exact-named datasheet without a manual code change.
- Unsupported labels should fail loudly at build time instead of silently losing hover.
- Keep `data/wahapedia.js` local/static and small enough to embed.

## Decision

### Data generation (`scripts/sync-wahapedia.py`)

1. Expand the curated `UNITS_40K` catalogue and `UNIT_ALIASES` for the current Ork/Black Templars archetypes and common display-name variants (`Eradicator Squad`, `Invader ATV`, `Assault Intercessors w/ Jump Packs`, etc.).
2. Auto-discover active `.unit-chip` labels from `content/games-workshop.html`:
   - strip leading quantities (`10 Boyz` → `Boyz`, `2× Eradicator Squad` → `Eradicator Squad`, `3×10 Gretchin` → `Gretchin`),
   - match uniquely against ORK/SM datasheet names and add the unit + alias automatically,
   - match against ORK/SM detachments and add their detachment rules automatically.
3. Keep the configured aliases as the deterministic mapping for ambiguous display names (e.g. `Eradicator Squad` → `Eradicator Squad with Melta Rifles`).

### Client resolution (`templates/games-workshop.html`)

1. Resolve `.unit-chip` to a unit first: explicit `data-waha-unit`, then existing alias substring lookup with longest-normalized-term first (so `Beast Snagga Boyz` wins over `Boyz`, `Warboss in Mega Armour` over `Warboss`).
2. If no unit matches, resolve the chip to a rule/detachment (longest term first), including labels with trailing cost text such as `Blitz Brigade 1 DP`.
3. Bind the existing hover/focus/click tooltip card (`unit` or `rule`), adding `waha-ref` styling and keyboard accessibility.
4. Keep text-term tooltips (`waha-term`) and meta-board faction tooltips unchanged.

### Verification guard (`scripts/build.py`)

During every build, for `content/games-workshop.html`:

- parse `data/wahapedia.js`,
- extract every `.unit-chip` label,
- run the same normalized unit-then-rule lookup as the client,
- fail the build with the list of missing labels if any chip does not resolve.

Automation flow: the Games Workshop digest writes content, runs `python3 scripts/sync-wahapedia.py` to refresh discovered coverage in `data/wahapedia.js`, then runs `python3 scripts/build.py`; `publish.sh gw` stages the refreshed `data/wahapedia.js` with the page.

## Consequences

- Current page: all 59 `.unit-chip` elements resolve (previously 32/59); `Boyz`, `Ghazghkull Thraka`, `Warboss`, `Beast Snagga Boyz`, `Wazbom Blastajet`, `Eradicator Squad`, `Gladiator Valiant`, `Invader ATV`, `Land Raider`, `Repulsor Executioner`, `Assault Intercessors w/ Jump Packs` and all detachment chips now have tooltips.
- A new exact-named datasheet/detachment in future content is picked up by the next sync run automatically; ambiguous display names still require an explicit `UNIT_ALIASES` entry, which the build guard will report instead of silently dropping.
- `data/wahapedia.js` grows modestly (37 → 50 units currently) while remaining a static local script.

## Acceptance criteria

- [x] All `.unit-chip` elements in `content/games-workshop.html` resolve to a unit or rule in `data/wahapedia.js`.
- [x] `python3 scripts/build.py --check` fails if any chip cannot resolve.
- [x] `sync-wahapedia.py` discovers new ORK/SM datasheet and detachment chips from `content/games-workshop.html`.
- [x] `publish.sh gw` stages `data/wahapedia.js` alongside content/generated page.
