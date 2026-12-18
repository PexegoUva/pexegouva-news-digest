#!/usr/bin/env python3
"""Assemble the static pages from main-owned templates and daily content files.

The HTML shell (head, CSS, sidebar, footer, scripts, feature widgets) lives in
templates/. Daily automations only write content/<page>.html and
content/<page>.meta.json. This script validates those inputs and builds the
published pages at the repository root.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
CONTENT = ROOT / "content"
SHARED_CSS = ROOT / "assets" / "site.css"

PAGES = {
    "index.html": {
        "template": "index.html",
        "body": "index.html",
        "meta": "index.meta.json",
    },
    "metrics.html": {
        "template": "metrics.html",
        "body": "metrics.html",
        "meta": "metrics.meta.json",
    },
    "games-workshop.html": {
        "template": "games-workshop.html",
        "body": "games-workshop.html",
        "meta": "games-workshop.meta.json",
    },
    "world-news.html": {
        "template": "world-news.html",
        "body": "world-news.html",
        "meta": "world-news.meta.json",
    },
    "videogames.html": {
        "template": "videogames.html",
        "body": "videogames.html",
        "meta": "videogames.meta.json",
    },
}

EXTRA_CLASSES = {
    "side-nav",
    "theme-grid",
    "thread-grid",
}

INLINE_STYLE_PATTERNS = (
    re.compile(r"^width:\d+(?:\.\d+)?%$"),
    re.compile(r"^display:block;width:\d+(?:\.\d+)?%$"),
    re.compile(r"^background:#[0-9a-fA-F]{6}$"),
    re.compile(r"^width:\d+(?:\.\d+)?%;background:#[0-9a-fA-F]{6}$"),
)

FORBIDDEN_BODY_PATTERNS = (
    (re.compile(r"<!doctype", re.I), "doctype"),
    (re.compile(r"<html\b", re.I), "<html>"),
    (re.compile(r"<head\b", re.I), "<head>"),
    (re.compile(r"<body\b", re.I), "<body>"),
    (re.compile(r"<style\b", re.I), "<style>"),
    (re.compile(r"<script\b", re.I), "<script>"),
    (re.compile(r"<link\b", re.I), "<link>"),
    (re.compile(r"<meta\b", re.I), "<meta>"),
    (re.compile(r"\son[a-z]+\s*=", re.I), "inline event handler"),
)


class BuildError(Exception):
    pass


def template_classes(template: str) -> set[str]:
    style = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", template, re.S | re.I))
    if SHARED_CSS.exists():
        style += "\n" + SHARED_CSS.read_text()
    classes = set(re.findall(r"\.([a-zA-Z_][\w-]*)", style))
    for attr in re.findall(r'class="([^"]*)"', template):
        classes.update(attr.split())
    classes.update(EXTRA_CLASSES)
    return classes


def validate_body(page: str, body: str, template: str, rules: dict) -> None:
    errors: list[str] = []
    for pattern, label in FORBIDDEN_BODY_PATTERNS:
        if pattern.search(body):
            errors.append(f"forbidden {label} in content/{rules['body']}")
    styles = re.findall(r'\sstyle="([^"]*)"', body)
    for value in styles:
        if not any(p.match(value) for p in INLINE_STYLE_PATTERNS):
            errors.append(f"inline style outside the whitelist in content/{rules['body']}: {value}")
    allowed = template_classes(template)
    used: set[str] = set()
    for attr in re.findall(r'class="([^"]*)"', body):
        used.update(attr.split())
    unknown = sorted(used - allowed)
    if unknown:
        errors.append(f"unknown classes in content/{rules['body']}: {', '.join(unknown)}")
    if "<section" not in body:
        errors.append(f"content/{rules['body']} has no <section> content")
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
            'content/games-workshop.html has .video-grid without the required <h3 id="gw-videos"> heading'
        )
    if re.search(r'<a\b[^>]*class="[^"]*\bvideo-card\b', body):
        raise BuildError(
            'content/games-workshop.html uses direct-link .video-card anchors; use the media-embed facade'
        )
    cards = len(re.findall(r'<[^>]*class="[^"]*\bvideo-card\b[^"]*"', body))
    embeds = re.findall(r'data-media-embed="([A-Za-z0-9_-]{11})"', body)
    if cards > len(embeds):
        raise BuildError(
            'content/games-workshop.html has .video-card elements without media-embed players'
        )
    for video_id in set(embeds):
        if f'/vi/{video_id}/' not in body:
            raise BuildError(
                f'content/games-workshop.html embeds {video_id} without an i.ytimg.com thumbnail'
            )


def render_meta(meta: dict) -> str:
    parts = []
    for item in meta.get("meta", []):
        attrs = []
        if item.get("class"):
            attrs.append(f'class="{html.escape(item["class"], quote=True)}"')
        if item.get("id"):
            attrs.append(f'id="{html.escape(item["id"], quote=True)}"')
        attr_text = (" " + " ".join(attrs)) if attrs else ""
        parts.append(f"      <span{attr_text}>{html.escape(item.get('text', ''))}</span>")
    return "\n".join(parts)


def build_page(page: str, rules: dict) -> str:
    template = (TEMPLATES / rules["template"]).read_text()
    body = (CONTENT / rules["body"]).read_text()
    meta = json.loads((CONTENT / rules["meta"]).read_text())

    validate_body(page, body, template, rules)
    if page == "games-workshop.html":
        validate_games_workshop_tooltips(body)
        validate_games_workshop_media(body)

    values = {
        "DOC_TITLE": html.escape(meta["title"]),
        "HERO_EYEBROW": html.escape(meta["eyebrow"]),
        "HERO_TITLE": html.escape(meta["h1"]),
        "HERO_SUBTITLE": html.escape(meta["subtitle"]),
        "HERO_META": render_meta(meta),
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
