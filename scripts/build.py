#!/usr/bin/env python3
"""Assemble the static pages from main-owned templates and daily data files.

The HTML shell (head, CSS, sidebar, footer, scripts, feature widgets) lives in
templates/. Report automations only write structured JSON data files at
content/<page>.json. This script validates those data files, renders their HTML
deterministically through scripts/render.py and builds the published pages at
the repository root.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import render

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
CONTENT = ROOT / "content"

PAGES = {
    "index.html": {
        "template": "index.html",
        "data": "index.json",
        "report": "wow-news",
    },
    "metrics.html": {
        "template": "metrics.html",
        "data": "metrics.json",
        "report": "wow-metrics",
    },
    "games-workshop.html": {
        "template": "games-workshop.html",
        "data": "games-workshop.json",
        "report": "games-workshop",
    },
    "world-news.html": {
        "template": "world-news.html",
        "data": "world-news.json",
        "report": "world-news",
    },
    "videogames.html": {
        "template": "videogames.html",
        "data": "videogames.json",
        "report": "videogames",
    },
}


class BuildError(Exception):
    pass


def validate_meta(page: str, data: dict) -> dict:
    meta = data.get("meta")
    if not isinstance(meta, dict):
        raise BuildError(f"content/{PAGES[page]['data']}: missing meta object")
    for field in ("title", "eyebrow", "h1", "subtitle"):
        if not isinstance(meta.get(field), str) or not meta[field].strip():
            raise BuildError(f"content/{PAGES[page]['data']}: meta.{field} must be a non-empty string")
    items = meta.get("meta")
    if not isinstance(items, list) or not items:
        raise BuildError(f"content/{PAGES[page]['data']}: meta.meta must be a non-empty list")
    for index, item in enumerate(items):
        if not isinstance(item, dict) or not isinstance(item.get("text"), str):
            raise BuildError(f"content/{PAGES[page]['data']}: meta.meta[{index}] needs text")
    return meta


def validate_body(page: str, body: str, rules: dict) -> None:
    errors: list[str] = []
    if "<section" not in body:
        errors.append(f"content/{rules['data']} renders no <section> content")
    if errors:
        raise BuildError("\n".join(errors))


def normalize_wahapedia(value: str) -> str:
    value = (value or "").lower().replace("’", "'").replace("–", "-").replace("—", "-")
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def extract_chip_labels(body: str) -> list[str]:
    labels = []
    for raw in re.findall(r'<span class="unit-chip[^"]*"[^>]*>(.*?)</span>', body, re.S):
        text = re.sub(r"<[^>]+>", "", raw)
        text = " ".join(html.unescape(text).split())
        if text and text not in labels:
            labels.append(text)
    return labels


def validate_games_workshop_tooltips(body: str) -> None:
    data_path = ROOT / "data" / "wahapedia.js"
    if not data_path.exists():
        raise BuildError("data/wahapedia.js is missing")
    raw = data_path.read_text()
    match = re.search(r"window\.WAHAPEDIA_DATA\s*=\s*(\{.*\})\s*;?\s*$", raw, re.S)
    if not match:
        raise BuildError("data/wahapedia.js does not contain WAHAPEDIA_DATA")
    try:
        data = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise BuildError(f"data/wahapedia.js is invalid JSON: {exc}") from exc
    wh40k = data.get("wh40k") or {}
    units = wh40k.get("units") or {}
    rules = wh40k.get("rules") or {}
    unit_aliases = [
        (term, key)
        for term, key in (wh40k.get("unitAliases") or {}).items()
        if key in units
    ]
    unit_aliases.sort(key=lambda item: len(item[0]), reverse=True)
    rule_aliases = [
        (normalize_wahapedia(term), key)
        for term, key in (wh40k.get("ruleTerms") or {}).items()
        if key in rules
    ]
    rule_aliases.sort(key=lambda item: len(item[0]), reverse=True)
    missing = []
    for label in extract_chip_labels(body):
        haystack = " " + normalize_wahapedia(label) + " "
        has_unit = any(f" {term} " in haystack for term, _ in unit_aliases)
        has_rule = any(f" {term} " in haystack for term, _ in rule_aliases)
        if not has_unit and not has_rule:
            missing.append(label)
    if missing:
        raise BuildError(
            "Wahapedia tooltip coverage missing for .unit-chip labels: "
            + ", ".join(missing)
            + " (run python3 scripts/sync-wahapedia.py)"
        )


def validate_games_workshop_media(body: str) -> None:
    if 'class="video-grid"' in body and 'id="gw-videos"' not in body:
        raise BuildError(
            'content/games-workshop.json has a video grid without the required <h3 id="gw-videos"> heading'
        )
    if re.search(r'<a\b[^>]*class="[^"]*\bvideo-card\b', body):
        raise BuildError(
            'content/games-workshop.json uses direct-link .video-card anchors; use video_grid media facades'
        )
    cards = len(re.findall(r'<[^>]*class="[^"]*\bvideo-card\b[^"]*"', body))
    embeds = re.findall(r'data-media-embed="([A-Za-z0-9_-]{11})"', body)
    if cards > len(embeds):
        raise BuildError(
            'content/games-workshop.json has .video-card elements without media-embed players'
        )
    for video_id in set(embeds):
        if f"/vi/{video_id}/" not in body:
            raise BuildError(
                f'content/games-workshop.json embeds {video_id} without an i.ytimg.com thumbnail'
            )


UPDATED_RE = re.compile(r"^(?:last\s+)?(?:updated|generated|data captured|refreshed)\s+(?:\d{4}-\d{2}-\d{2}|[A-Z][a-z]+ \d{1,2},)", re.I)
DATE_RE = re.compile(r"^[A-Z][a-z]+ \d{1,2}, \d{4}$")
TIME_RE = re.compile(r"\b\d{1,2}:\d{2}(?:\s+[A-Z]{2,4})?\b")


def hero_dateline(meta: dict) -> tuple[str, str]:
    """Return (subtitle, meta row): the date and refresh time only, never the method pills."""
    subtitle = meta["subtitle"]
    updated = [item for item in meta.get("meta", []) if UPDATED_RE.match(item.get("text", "")) or item.get("id")]
    day = subtitle.split(" · ")[0].strip()
    if DATE_RE.match(day):
        time = next((m.group(0) for m in (TIME_RE.search(item["text"]) for item in updated) if m), "")
        return html.escape(day + (f" · Updated {time}" if time else "")), ""
    spans = []
    for item in updated:
        id_attr = f' id="{html.escape(item["id"], quote=True)}"' if item.get("id") else ""
        spans.append(f"      <span{id_attr}>{html.escape(item['text'])}</span>")
    return html.escape(subtitle), "\n".join(spans)


def build_page(page: str, rules: dict) -> str:
    template = (TEMPLATES / rules["template"]).read_text()
    data_path = CONTENT / rules["data"]
    if not data_path.exists():
        raise BuildError(f"content/{rules['data']} is missing")
    try:
        data = json.loads(data_path.read_text())
    except json.JSONDecodeError as exc:
        raise BuildError(f"content/{rules['data']} is invalid JSON: {exc}") from exc

    meta = validate_meta(page, data)
    try:
        body = render.render_report(rules["report"], data)
    except render.RenderingError as exc:
        raise BuildError(f"content/{rules['data']}: {exc}") from exc

    validate_body(page, body, rules)
    if page == "games-workshop.html":
        validate_games_workshop_tooltips(body)
        validate_games_workshop_media(body)

    hero_subtitle, hero_meta = hero_dateline(meta)
    values = {
        "DOC_TITLE": html.escape(meta["title"]),
        "HERO_TITLE": html.escape(meta["h1"]),
        "HERO_SUBTITLE": hero_subtitle,
        "HERO_META": hero_meta,
        "CONTENT": body,
    }
    if "FOOTER_DATE" in template:
        values["FOOTER_DATE"] = html.escape(meta.get("footer_date", ""))
    output = template
    for key, value in values.items():
        output = output.replace("{{" + key + "}}", value)

    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", output)
    if leftover:
        raise BuildError(f"unresolved placeholders in {page}: {', '.join(sorted(set(leftover)))}")

    for anchor in re.findall(r'href="#([A-Za-z][\w-]*)"', template):
        if f'id="{anchor}"' not in output:
            raise BuildError(f"template {rules['template']} links to missing #{anchor} in {page}")

    return output


def main(argv: list[str]) -> int:
    check = "--check" in argv
    failures = []
    for page, rules in PAGES.items():
        try:
            output = build_page(page, rules)
        except BuildError as exc:
            failures.append(f"{page}: {exc}")
            continue
        target = ROOT / page
        if check:
            current = target.read_text() if target.exists() else ""
            if current != output:
                failures.append(f"{page}: file is out of sync with templates/ + content/ (run scripts/build.py)")
        else:
            target.write_text(output)
            print(f"built {page}")
    if failures:
        for failure in failures:
            print(failure, file=sys.stderr)
        return 1
    if check:
        print("content, templates and published pages are in sync")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
