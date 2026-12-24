# World News report (three times a day)

Build today's World News report by replacing **only**
`content/world-news.json` (`report: "world-news"`) in
`/Users/pexegouva/OwnRepositories/wow-forever-digest`. It renders
`world-news.html`. Refreshed three times a day at 09:15, 14:15 and 18:15 CET;
cover the previous 24 hours with verified context from the last 7 days where
useful. Latest-only: fully replace the JSON each run; do not create archives,
dated copies, backups or extra files.

## Data contract

Read `docs/CONTENT-SCHEMA.md` and copy the shapes in the current
`content/world-news.json`. Templates, CSS, layout, filter and scripts are
main-owned. Never edit `templates/`, `scripts/`, `assets/`, root HTML pages,
`home.html`, `data/*.js`, `sw.js`, `manifest.json` or another report's JSON.
Run `python3 scripts/build.py` after writing the JSON; it must exit 0. The build
validates blocks, links, required section IDs and template anchors.

## Meta and required anchors

`meta`: `title` = `World News — PexegoUva News Digest — <run date>`;
`eyebrow` = `PexegoUva News Digest · Global Intelligence Briefing`;
`h1` = `World News`; `subtitle` = the run date only (`<Month D, YYYY>`);
`meta` = one item, `{"text":"Updated <YYYY-MM-DD> · <HH:MM> CET"}`.

Labels: a card `kicker` and a TL;DR tile `label` are a 1–3 word topic or source
(`Israel & Gaza`, `Blizzard`, `40k competitive`) with no ` · ` suffix, date or
verification word; a card `badge`, where used, is a 1–3 word status
(`Confirmed`, `Pending`, `Rumor`). The page shows nothing longer.

Photos (mandatory when available): check each linked source page's raw HTML for
`og:image`, `twitter:image` or a verified lead photo before writing cards and
tiles (fetch the page HTML or use `curl`; markdown conversion strips meta tags).
Add an `image` block as the first entry in the card's `blocks` when one exists:
`{"type":"image","src":"https://...","alt":"...","caption":"<outlet> · <date>"}`.
`src` must be an http(s) image URL taken from the source page or its metadata,
`alt` must describe the actual photo, and `caption` must credit the outlet and
story date. Never invent, guess or construct image URLs or captions, and never
use outlet logos, placeholders or unrelated stock images. Skip the photo only
when the card already embeds a video or the source page has no real lead image.
Add an `image` object (`{"src":"...","alt":"...","caption":"..."}`) to summary
tiles when their linked story has one. Aim to include a verified photo on every
top story and summary tile where the source provides one.

Required anchors: `world-summary`, `world-top`, `investments`, `ai`,
`software`, `global`, `space-fusion`, `cybersecurity`, `world-deep`,
`world-sources`.

## Structure

1. `summary` (`id: "world-summary"`): title `World News TL;DR`, 4–6 tiles
   (`live`, `scheduled`, `announced`, `debate`) with a short label, headline,
   concise summary, 2–3 direct dated source links per tile and an `image` object
   when the linked story has a verified lead photo.
2. Section `world-top` (`Section 01`, `Top 5 World News`):
   - `topic-note` explaining verification.
   - `stat_grid` with 4 key numbers.
   - `top5` with exactly five `card` items (`classes: ["verified-card",
     "top-story"]`, `rank: "01"`…`"05"`). Each top card has kicker, title,
     `meta` source date, an `image` block when the linked source has a verified
     lead photo, an optional verified `media` block (YouTube story video inside
     the matching card), a paragraph, 2–4 `fact_chips` and a
     `source_row` of direct dated links. Use `analysis-card`/`context-card` only
     where labelled and appropriate; keep five verified top stories.
3. Section `investments` (`Section 02`, `Investments`): `topic-note` with
   not-investment-advice wording and capture time; `stat_grid` of market levels
   (S&P 500, Nasdaq, Dow, Treasury yield/oil) with source notes; `cards`
   (`compact-card`, `verified-card`) or single compact cards for market stories
   with `impact_row`, paragraphs/`tile_list` and `source_row`. Attribute every
   number and capture time.
4. Section `ai` (`Section 03`, `AI & LLMs`): topic note; optional `impact_row`;
   `cards` of `verified-card`/`compact-card` (or `analysis-card` where
   opinion) for model releases, agents, AI business/policy, each with kicker,
   title, source date, concise paragraph with company-claim attribution,
   `impact_row`, `fact_chips` where useful and `source_row`. No unsupported
   hype.
5. Section `software` (`Section 04`, `Software Development`): topic note;
   compact verified cards for platform changelogs, developer tooling,
   engineering practice and security; use `tile_list`, `impact_row`,
   `fact_chips`, `source_row`.
6. Section `global` (`Section 05`, `Global-Shaping News`): topic note;
   `stat_grid` snapshot and `cards` of compact verified cards for diplomacy,
   conflict, trade, climate/displacement and other global-shaping stories.
7. Section `space-fusion` (`Section 06`, `Space & Fusion Energy`): topic note
   separating verified reporting from company claims and model predictions;
   `stat_grid` snapshot of 4 dated figures; `cards` (`layout: two`,
   `verified-card`/`compact-card`, with `context-card` for dated context) for
   spaceflight, space science, fusion research and fusion industry/policy,
   each with kicker, title, source date, an `image` block when the linked
   source has a verified lead photo, concise paragraphs with
   agency/company/utility attribution, `fact_chips` and a `source_row` of
   direct dated links. Mark analysis, company claims, projected thresholds and
   older context from the last 7 days clearly; do not pad with empty or
   unverified space/fusion items.
8. Section `cybersecurity` (`Section 07`, `Cybersecurity & Data Breaches`):
   topic note explaining brechas.es and unconfirmed registry entries; a
   `stat_grid` snapshot (brechas.es/AEPD/CISA metrics with as-of dates);
   `card`s/`cards` for breach and cybersecurity stories. Lead with
   [brechas.es](https://brechas.es/), checked against company notices,
   regulators (AEPD, INCIBE, CCN-CERT) and specialist reporting (CISA,
   SecurityWeek, BleepingComputer, The Hacker News, The Record, SANS NewsBites,
   KrebsOnSecurity). Use `verified-card`, `context-card` or `analysis-card`
   appropriately. Never turn `Alcance por confirmar`, `Datos sin confirmar` or
   estimated counts into confirmed facts. Brechas.es dates are notice or
   publication dates and its risk levels are its own estimates; it states it
   cannot guarantee it lists every incident. AEPD notification counts reflect
   reporting/compliance too; one supplier failure can create multiple notices.
9. `deep_summary` `id: "world-deep"`, `title_id: "world-deep-title"`:
   `Big picture` connecting the day's threads, 4 substantial `takeaways`, then
   `watch_next` with 5–6 dated signals.
10. `note` `id: "world-sources"`: `paragraphs` starting `**Sources & method.**`,
    naming the `World news digest — three times a day` automation, source
    priority, market data/not-investment-advice, fake-news exclusion,
    space/fusion attribution and model-prediction labels,
    brechas.es/AEPD caveats and video verification.

## Verification and editorial rules

- Prefer primary sources (regulators, central banks, government releases,
  company announcements, official filings) and established newsrooms (AP,
  Reuters, BBC, Guardian, NYT, DW, Al Jazeera, CNBC, Bloomberg, Financial
  Times, SecurityWeek, TechCrunch, The Hacker News, InfoQ, OpenAI, GitHub and
  others linked on cards). Require two independent reputable outlets or a
  primary document for contested/significant facts.
- Exclude rumours, anonymous leaks, social-only claims, content farms, AI slop,
  clickbait, fake-news patterns and speculation presented as fact. Separate
  analysis/opinion (`analysis-card`) and older context (`context-card`) from
  verified reporting. For space and fusion stories, separate agency or company
  claims from independent confirmation and label model predictions or
  projected thresholds as predictions. Never invent numbers, prices, quotes,
  dates, video IDs, breach counts, affected people, exposed data fields or
  links. Record publication dates and capture/read times for market data.
- Videos: never invent video IDs, URLs, titles, channels, durations, dates or
  thumbnail URLs. Only include a video after opening its watch page or
  oEmbed/API metadata to confirm channel, title, publication date, duration,
  embeddability (prefer playableInEmbed true) and that content matches the
  story. Use a `media` block inside the matching card, at most one video per
  card; do not create a dedicated Videos section. Prefer the click-to-play
  YouTube facade; use `thumbnail: "hqdefault"` only when maxresdefault is
  missing. Never embed unknown channels, social reuploads, aggregators or
  AI-slop accounts. If no verified video exists, omit it rather than padding.
- If no verified story qualifies for a topic, use a short dated verified
  context card or empty state rather than padding. If every source fails,
  retain the previous `content/world-news.json` untouched and report the
  failure.

## Sources to check each run

World/general: AP News (world, business, technology), Reuters (world, markets,
technology, business), BBC World, The Guardian World, Al Jazeera, DW, Bloomberg,
UN News, WFP, WHO, official government/central-bank sites.

Investments/macro: Federal Reserve, ECB, BoE, BoJ, US BLS/BEA, Reuters markets,
Bloomberg markets wrap, CNBC, Yahoo Finance (Reuters syndication); attribute
every number and capture time.

AI/LLM: OpenAI, Anthropic, Google/DeepMind, Meta AI, DeepSeek, Mistral, Hugging
Face official blogs/changelogs; The Verge AI, TechCrunch AI, Reuters/Bloomberg
tech; court filings, state AG releases, NYT/BBC/Reuters legal coverage.

Software development: GitHub Blog/Changelog, InfoQ, official release notes (VS
Code, Node.js, Rust, Python, TypeScript, Java, AWS/Azure/GCP), security
advisories (CISA, vendor security blogs); GitHub Octoverse/Stack Overflow only
as dated context.

Space & fusion: NASA (news, blogs, science.nasa.gov), ESA, SpaceX, Rocket Lab,
Reuters/AP/BBC/CNN/Space.com/Spaceflight Now, ANS Nuclear Newswire Fusion
(https://www.ans.org/news/topic-fusion/), EPFL, ITER, IAEA, CEA, Fusion
Industry Association, World Nuclear News Fusion
(https://www.world-nuclear-news.org/fusion), Physical Review Letters/Nature and
company or utility press releases (Xcimer, Commonwealth Fusion Systems,
Helion, Type One Energy, Realta Fusion, Energy Singularity, Eta Space).
Attribute company and utility claims to them, label milestones and model
predictions as such, and never present projected ITER/SPARC thresholds or
target dates as measured results.

Cybersecurity & breaches: brechas.es (https://brechas.es/, RSS
https://brechas.es/rss.xml, https://brechas.es/estadisticas/, and exact
`/brecha/<slug>/` pages for individual incidents) as the leading Spanish public
breach registry; AEPD (https://www.aepd.es) official breach reports and
notices; INCIBE (017 help line), CCN-CERT; CISA Known Exploited
Vulnerabilities catalog and alerts
(https://www.cisa.gov/known-exploited-vulnerabilities-catalog), SecurityWeek
(https://www.securityweek.com/category/data-breaches/ and In Other News
roundups), BleepingComputer, The Hacker News, KrebsOnSecurity, The Record, SANS
NewsBites. Cross-check every brechas.es entry against the company notice,
regulator or reporting it cites; record the notice/publication date and the
registry risk level and keep Spanish registry wording distinct from verified
company statements.

Videos: official YouTube/newsroom channels from the outlets above (AP, Reuters,
BBC News, Al Jazeera English, CNN, CNBC, CBS News, Sky News, DW News, France 24,
The Guardian) and direct video players on publisher pages; verify metadata
through the watch page or oEmbed before embedding.

## Humanizer editing pass (mandatory)

Before the build, load and apply `.opencode/skills/humanizer/SKILL.md` to all
reader-facing prose in `content/world-news.json` (headings, tiles, paragraphs,
chips, labels, takeaways, watch-next signals, notes, empty states and
human-readable meta strings). Edit prose only: never invent or alter facts,
quotes, links, dates, numbers, labels, statuses or conclusions; preserve all
block types, fields, IDs and protected labels such as `not investment advice`,
`Sources & method` and unconfirmed-scope wording. Never mention the humanizer,
AI or the editing pass in page copy. Re-run `python3 scripts/build.py` after
editing.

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
2. Write only `content/world-news.json`, then run
   `python3 scripts/build.py`.
3. After the build passes:

   ```bash
   ./scripts/publish.sh world "World news digest $(date '+%Y-%m-%d %H:%M')"
   ```

   This stages the JSON and generated `world-news.html`, pushes an `update/*`
   branch, and GitHub Actions checks the build and opens/merges the PR. Do not
   push directly to `main`, use `gh` locally or merge manually.
4. Reply briefly with paths changed and whether the branch was pushed
   successfully (workflow URL if available).
