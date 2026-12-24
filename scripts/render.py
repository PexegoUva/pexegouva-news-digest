#!/usr/bin/env python3
"""Deterministic renderer for the report data files.

Report automations write structured JSON only. This module turns that JSON into
the HTML fragments that live inside each page template.
"""

from __future__ import annotations

import html
import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
TAG_RE = re.compile(r"<\s*/?\s*[A-Za-z][^>]*>")
RICH_RE = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*|\[([^\]]+)\]\(([^)\s]+)\)")
YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
IMAGE_RE = re.compile(r"^assets/mmo/[A-Za-z0-9._-]+\.(?:png|jpe?g|webp)$")
BOSS_IMAGE_RE = re.compile(r"^assets/bosses/[A-Za-z0-9._-]+\.(?:png|jpe?g|webp)$")
PAGE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_./-]*\.html(?:#[A-Za-z0-9_-]+)?$")
ANCHOR_RE = re.compile(r"^#[A-Za-z][A-Za-z0-9_-]*$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
PCT_RE = re.compile(r"^\d+(?:\.\d+)?%$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

MMO_KINDS = {
    "patch": "Patch",
    "event": "Event",
    "launch": "Launch",
    "deadline": "Deadline",
    "industry": "Industry",
}
MMO_FILTERS = [
    ("all", "All"),
    ("week", "This week"),
    ("month", "Next 30 days"),
    ("patch", "Patches"),
    ("event", "Events"),
    ("launch", "Launches"),
    ("deadline", "Deadlines"),
    ("industry", "Industry"),
]
MMO_STATUS_LABELS = {"next": "Next up", "pending": "Pending", "done": "Done"}
MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
WEEKDAY_ABBR = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
GAME_EVENT_ALIASES = {
    "World of Warcraft: Forever": "WoW: Forever",
}
EXTRA_EVENT_LOGOS = {
    "Lost Ark": "assets/mmo/lost-ark.png",
    "Pirate Royalty": "assets/mmo/pirate-royalty.png",
}

ICONS = {
    "notes": '<path d="M4 5h13a2 2 0 0 1 2 2v12H6a2 2 0 0 1-2-2V5Z"/><path d="M19 9h1a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2h-1"/><path d="M8 9h7M8 13h7M8 17h4"/>',
    "news": '<path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h6M8 17h4"/>',
    "video": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9 5 3-5 3V9Z"/>',
    "insights": '<path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/><circle cx="12" cy="12" r="3.5"/>',
    "chat": '<path d="M4 5h16v10H9l-5 4V5Z"/><path d="M8 9h8M8 12h5"/>',
    "check": '<path d="m5 12 4 4 10-10"/>',
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
    "thread": '<path d="M8 10h8M8 14h5"/><path d="M4 6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 4V6Z"/>',
}

PILL_TONES = {"official", "community", "datamined", "good"}
BADGE_TONES = {"live", "scheduled", "announced", "debate", "neutral", "official", "community", "datamined", "good", "bad"}
KICKER_TONES = {"live", "scheduled", "announced", "debate", "community", "analysis", "rumor"}
CARD_CLASSES = {
    "official-card", "community-card", "verified-card", "compact-card",
    "analysis-card", "rumor-card", "context-card", "competitive-card",
    "positive", "negative", "theme-card", "top-story", "mt-16",
}
GAME_CLASSES = {
    "healthy", "caution", "pending", "mixed", "final-fantasy",
    "elder-scrolls", "guild-wars", "runescape", "throne-liberty",
}
IMPACT_TONES = {"up", "down", "fix", "warn"}
PARAGRAPH_VARIANTS = {
    "plain": "",
    "topic-note": "topic-note",
    "data-note": "data-note",
    "data-note-lead": "data-note lead",
    "mmo-note": "mmo-note",
    "small-muted": "small muted",
    "points-copy": "points-copy",
    "points-subtitle": "points-subtitle",
    "stats-sub": "stats-sub",
    "source-note": "source-note",
}

DEFAULT_COLLAPSED_SECTIONS = {
    "players",
    "competitive-40k",
    "competitive-aos",
    "gw-community",
}

FOLDED_CARD_BLOCKS = {"paragraph", "quote", "fact_chips", "impact_row", "tile_list", "source_row", "source_line", "watch_next"}
SOURCE_BLOCKS = {"source_row", "source_line"}
GLANCE_CHIP_MAX = 28
LABEL_SPLIT_RE = re.compile(r"\s+[·|—–]\s+")


class RenderingError(Exception):
    pass


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise RenderingError(message)


def text(value, where: str) -> str:
    expect(isinstance(value, str) and value.strip() != "", f"{where}: expected a non-empty string")
    return value


def check_url(url: str, where: str) -> str:
    expect(isinstance(url, str) and url.strip() != "", f"{where}: missing URL")
    url = url.strip()
    expect(not url.lower().startswith(("javascript:", "data:", "vbscript:")), f"{where}: unsafe URL {url!r}")
    if SCHEME_RE.match(url):
        expect(url.startswith(("http://", "https://", "mailto:")), f"{where}: unsupported URL scheme in {url!r}")
    else:
        expect(ANCHOR_RE.match(url) or PAGE_RE.match(url) or url.startswith(("assets/", "icons/", "data/")), f"{where}: unsupported relative URL {url!r}")
    return url


def anchor(label: str, url: str, where: str) -> str:
    url = check_url(url, where)
    external = url.startswith(("http://", "https://"))
    attrs = f'href="{esc(url)}"'
    if external:
        attrs += ' target="_blank" rel="noopener noreferrer"'
    return f"<a {attrs}>{render_rich(label, where)}</a>"


def render_rich(value, where: str = "text") -> str:
    expect(isinstance(value, str), f"{where}: expected text")
    expect(not TAG_RE.search(value), f"{where}: raw HTML is not allowed in text values")
    parts = []
    pos = 0
    for match in RICH_RE.finditer(value):
        if match.start() > pos:
            parts.append(esc(value[pos:match.start()]))
        bold, italic, label, url = match.groups()
        if bold is not None:
            parts.append(f"<strong>{esc(bold)}</strong>")
        elif italic is not None:
            parts.append(f"<em>{esc(italic)}</em>")
        else:
            parts.append(anchor(label, url, where))
        pos = match.end()
    if pos < len(value):
        parts.append(esc(value[pos:]))
    return "".join(parts)


def render_tokens(value, where: str, allowed: set[str]) -> str:
    expect(isinstance(value, list), f"{where}: expected list")
    tokens = []
    for item in value:
        expect(isinstance(item, str) and item in allowed, f"{where}: invalid class token {item!r}")
        if item not in tokens:
            tokens.append(item)
    return (" " + " ".join(tokens)) if tokens else ""


def render_links(links, where: str, css: str = "source-row") -> str:
    if not links:
        return ""
    expect(isinstance(links, list), f"{where}: links must be a list")
    items = []
    for index, link in enumerate(links):
        lw = f"{where}.links[{index}]"
        expect(isinstance(link, dict), f"{lw}: expected object")
        label = text(link.get("label"), f"{lw}.label")
        href = check_url(link.get("href"), f"{lw}.href")
        external = href.startswith(("http://", "https://"))
        target = ' target="_blank" rel="noopener noreferrer"' if external else ""
        items.append(f'<a href="{esc(href)}"{target}>{render_rich(label, lw)}</a>')
    return f'<div class="{css}">' + "\n".join(items) + "</div>"


def youtube_thumbnail(video_id: str, thumbnail, where: str) -> str:
    quality = thumbnail or "maxresdefault"
    expect(quality in {"maxresdefault", "hqdefault"}, f"{where}.thumbnail: expected maxresdefault or hqdefault")
    return f"https://i.ytimg.com/vi/{video_id}/{quality}.jpg"


def check_image_url(url: str, where: str) -> str:
    url = check_url(url, where)
    expect(
        url.startswith(("http://", "https://")) or url.startswith(("assets/", "icons/", "data/")),
        f"{where}: unsupported image URL {url!r}",
    )
    return url


def render_image(block, where: str, css: str = "card-photo") -> str:
    expect(isinstance(block, dict), f"{where}: expected object")
    src = check_image_url(block.get("src"), where + ".src")
    alt = text(block.get("alt"), where + ".alt")
    caption = block.get("caption")
    caption_html = f"<figcaption>{render_rich(caption, where + '.caption')}</figcaption>" if caption else ""
    return (
        f'<figure class="{css}">'
        f'<img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" decoding="async" referrerpolicy="no-referrer">'
        f"{caption_html}</figure>"
    )


def render_media(media, where: str) -> str:
    expect(isinstance(media, dict), f"{where}: expected object")
    video_id = text(media.get("id"), f"{where}.id")
    expect(bool(YOUTUBE_ID_RE.match(video_id)), f"{where}.id: invalid YouTube ID {video_id!r}")
    title = text(media.get("title"), f"{where}.title")
    meta = render_rich(media.get("meta", ""), f"{where}.meta")
    thumb = youtube_thumbnail(video_id, media.get("thumbnail"), where)
    return (
        '<div class="media-embed">'
        '<div class="media-frame">'
        f'<a class="media-play" href="https://www.youtube.com/watch?v={video_id}" data-media-embed="{video_id}" '
        f'target="_blank" rel="noopener noreferrer" aria-label="Play video: {esc(title)}">'
        f'<img src="{thumb}" alt="" loading="lazy" width="1280" height="720">'
        '<span class="media-play-icon" aria-hidden="true"></span>'
        "</a>"
        "</div>"
        f'<span class="media-meta">{meta}</span>'
        "</div>"
    )


def short_label(value: str) -> str:
    return LABEL_SPLIT_RE.split(value.strip(), maxsplit=1)[0]


def render_label(label: str, classes: str) -> str:
    short = short_label(label)
    title = f' title="{esc(label)}"' if short != label.strip() else ""
    return f'<span class="{classes}"{title}>{esc(short)}</span>'


def render_kicker(value, where: str) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return render_label(text(value, where), "card-kicker")
    expect(isinstance(value, dict), f"{where}: kicker must be text or object")
    label = text(value.get("text"), f"{where}.text")
    tone = value.get("tone")
    classes = "card-kicker"
    if tone:
        expect(tone in KICKER_TONES, f"{where}.tone: unsupported tone {tone!r}")
        classes += f" {tone}"
    return render_label(label, classes)


def render_badge(badge, where: str) -> str:
    if badge is None:
        return ""
    expect(isinstance(badge, dict), f"{where}: badge must be an object")
    label = text(badge.get("text"), f"{where}.text")
    style = badge.get("style", "status-badge")
    expect(style in {"status-badge", "pill"}, f"{where}.style: unsupported {style!r}")
    tone = badge.get("tone")
    classes = style
    if tone:
        allowed = PILL_TONES if style == "pill" else BADGE_TONES
        expect(tone in allowed, f"{where}.tone: unsupported tone {tone!r}")
        classes += f" {tone}"
    return f'<span class="{classes}">{esc(label)}</span>'


def render_status_label(badge, where: str) -> str:
    if badge is None:
        return ""
    expect(isinstance(badge, dict), f"{where}: expected an object")
    label = text(badge.get("text"), f"{where}.text")
    style = badge.get("style", "status-badge")
    expect(style in {"status-badge", "pill"}, f"{where}.style: unsupported {style!r}")
    tone = badge.get("tone")
    classes = "card-status"
    if tone:
        allowed = PILL_TONES if style == "pill" else BADGE_TONES
        expect(tone in allowed, f"{where}.tone: unsupported tone {tone!r}")
        classes += f" {tone}"
    return render_label(label, classes)


def render_paragraph(block, where: str) -> str:
    variant = block.get("variant", "plain")
    expect(variant in PARAGRAPH_VARIANTS, f"{where}.variant: unsupported paragraph variant {variant!r}")
    rich = render_rich(block.get("text"), where + ".text")
    if variant == "mmo-note":
        return (
            '<details class="mmo-also-fold fold">'
            '<summary><span class="mmo-pulse-label">Also noted</span>'
            '<span class="mmo-also-title">Also this week</span>'
            '<span class="mmo-also-hint">Smaller notes from the desk</span>'
            '<span class="fold-chevron" aria-hidden="true"></span></summary>'
            f'<div class="mmo-also-body"><p class="mmo-note">{rich}</p></div></details>'
        )
    css = PARAGRAPH_VARIANTS[variant]
    class_attr = f' class="{css}"' if css else ""
    return f"<p{class_attr}>{rich}</p>"


def render_fact_chips(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    chips = "".join(f'<span class="fact-chip">{render_rich(item, f"{where}.items[{i}]")}</span>' for i, item in enumerate(items))
    return f'<div class="fact-chips">{chips}</div>'


def render_impact_row(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    chips = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        label = item.get("text")
        tone = item.get("tone")
        classes = "impact-chip"
        if tone:
            expect(tone in IMPACT_TONES, f"{iw}.tone: unsupported {tone!r}")
            classes += f" {tone}"
        chips.append(f'<span class="{classes}">{render_rich(label, iw + ".text")}</span>')
    return '<div class="impact-row">' + "".join(chips) + "</div>"


def render_delta_strip(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    chips = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        label = esc(text(item.get("label"), f"{iw}.label"))
        body = render_rich(item.get("text", ""), f"{iw}.text")
        value = esc(text(item.get("value"), f"{iw}.value"))
        chips.append(f'<span class="delta-chip"><span class="delta-class">{label}</span> {body} <b>{value}</b></span>')
    return '<div class="delta-strip">' + "".join(chips) + "</div>"


def render_delta_chips(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    chips = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        body = render_rich(item.get("text"), f"{iw}.text")
        delta = esc(text(item.get("delta"), f"{iw}.delta"))
        tone = item.get("tone")
        expect(tone in {"up", "down"}, f"{iw}.tone: expected up or down")
        chips.append(f'<span class="delta-chip">{body} <span class="delta {tone}">{delta}</span></span>')
    return '<div class="delta-chips">' + "".join(chips) + "</div>"


def render_tile_list(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    rows = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        label = item.get("label")
        body = render_rich(item.get("text", ""), f"{iw}.text")
        prefix = f'<span class="tile-label">{esc(label)}</span> ' if label else ""
        rows.append(f"<li>{prefix}{body}</li>")
    return '<ul class="tile-list">' + "".join(rows) + "</ul>"


def render_bullets(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    rows = "".join(f"<li>{render_rich(item, f'{where}.items[{i}]')}</li>" for i, item in enumerate(items))
    return f"<ul>{rows}</ul>"


def render_source_line(block, where: str) -> str:
    return f'<p class="small muted">{render_rich(block.get("text"), where + ".text")}</p>'


def render_table(block, where: str) -> str:
    head = block.get("headers")
    rows = block.get("rows")
    expect(isinstance(head, list) and head, f"{where}.headers: expected list")
    expect(isinstance(rows, list) and rows, f"{where}.rows: expected list")
    ths = "".join(f"<th>{esc(render_plain(item))}</th>" for item in head)
    body = []
    for index, row in enumerate(rows):
        rw = f"{where}.rows[{index}]"
        expect(isinstance(row, dict), f"{rw}: expected object")
        variant = row.get("variant")
        attr = ""
        if variant:
            expect(variant in {"ork-row", "bt-row"}, f"{rw}.variant: unsupported {variant!r}")
            attr = f' class="{variant}"'
        cells = row.get("cells")
        expect(isinstance(cells, list) and len(cells) == len(head) - 1, f"{rw}.cells: expected {len(head) - 1} cells")
        body.append(
            f"<tr{attr}><th>{render_rich(row.get('header'), f'{rw}.header')}</th>"
            + "".join(f"<td>{render_rich(cell, f'{rw}.cells[{i}]')}</td>" for i, cell in enumerate(cells))
            + "</tr>"
        )
    return (
        '<div class="table-scroll"><table class="compare-table"><thead><tr>'
        + ths
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def render_plain(value) -> str:
    expect(isinstance(value, str), "expected plain text")
    return value


def render_watch_next(block, where: str) -> str:
    title = text(block.get("title"), f"{where}.title")
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected a non-empty list")
    rows = "".join(f"<li>{render_rich(item, f'{where}.items[{i}]')}</li>" for i, item in enumerate(items))
    return f'<div class="watch-next"><h4>{esc(title)}</h4><ul>{rows}</ul></div>'


def render_meta_board(block, where: str) -> str:
    groups = block.get("groups")
    expect(isinstance(groups, list) and groups, f"{where}.groups: expected non-empty list")
    out = ['<div class="meta-board">']
    for gi, group in enumerate(groups):
        gw = f"{where}.groups[{gi}]"
        expect(isinstance(group, dict), f"{gw}: expected object")
        title = text(group.get("title"), f"{gw}.title")
        items = group.get("items")
        expect(isinstance(items, list) and items, f"{gw}.items: expected non-empty list")
        rows = []
        for ii, item in enumerate(items):
            iw = f"{gw}.items[{ii}]"
            expect(isinstance(item, dict), f"{iw}: expected object")
            label = rich_plain(item.get("label"), f"{iw}.label")
            delta = item.get("delta")
            width = text(item.get("width"), f"{iw}.width")
            expect(PCT_RE.match(width) is not None, f"{iw}.width: expected a percentage")
            value = esc(text(item.get("value"), f"{iw}.value"))
            tone = item.get("tone")
            fill_class = "bar-fill"
            if tone:
                expect(tone in {"violet", "red", "green", "highlight"}, f"{iw}.tone: unsupported {tone!r}")
                fill_class += f" {tone}"
            delta_html = f' <span class="muted">{esc(delta)}</span>' if delta else ""
            rows.append(
                f'<div class="meta-bar-row"><span>{esc(label)}{delta_html}</span>'
                f'<div class="bar-track"><div class="{fill_class}" style="width:{width}"></div></div>'
                f'<span class="bar-value">{value}</span></div>'
            )
        out.append(f'<div class="meta-group"><h5>{esc(title)}</h5>{"".join(rows)}</div>')
    out.append("</div>")
    return "".join(out)


def rich_plain(value, where: str) -> str:
    expect(isinstance(value, str), f"{where}: expected text")
    expect("[" not in value and "**" not in value and "*" not in value, f"{where}: expected plain text")
    return value


def render_bar_chart(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    aria = block.get("aria_label")
    role = "img"
    attrs = f' role="{role}"'
    if aria:
        attrs += f' aria-label="{esc(aria)}"'
    rows = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        label = render_rich(item.get("label"), f"{iw}.label")
        width = text(item.get("width"), f"{iw}.width")
        expect(PCT_RE.match(width) is not None, f"{iw}.width: expected a percentage")
        fill_classes = ["bar-fill"] + [c for c in item.get("classes", [])]
        allowed_fill = {"red", "violet", "green", "highlight", "nonzero"}
        for c in item.get("classes", []):
            expect(c in allowed_fill, f"{iw}.classes: unsupported {c!r}")
        value = render_rich(item.get("value"), f"{iw}.value")
        count = item.get("count")
        count_html = f'<span class="bar-count">{render_rich(count, f"{iw}.count")}</span>' if count else ""
        row_class = item.get("row_class", "")
        if row_class:
            expect(row_class in {"raid-row"}, f"{iw}.row_class: unsupported {row_class!r}")
            row_class = " " + row_class
        rows.append(
            f'<div class="bar-row{row_class}"><div class="bar-label">{label}</div>'
            f'<div class="bar-track"><div class="{" ".join(fill_classes)}" style="width:{width}"></div></div>'
            f'<div class="bar-value">{value}{count_html}</div></div>'
        )
    return f'<div class="bar-list"{attrs}>' + "".join(rows) + "</div>"


def render_class_stack(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    aria = text(block.get("aria_label"), f"{where}.aria_label")
    segs = []
    legend = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        name = text(item.get("name"), f"{iw}.name")
        percent = text(item.get("percent"), f"{iw}.percent")
        width = text(item.get("width", percent), f"{iw}.width")
        expect(PCT_RE.match(width) is not None, f"{iw}.width: expected a percentage")
        color = text(item.get("color"), f"{iw}.color")
        expect(COLOR_RE.match(color) is not None, f"{iw}.color: expected #rrggbb")
        segs.append(f'<div class="class-seg" style="width:{width};background:{color}" title="{esc(name)} {esc(percent)}"></div>')
        legend.append(f'<div class="class-item"><span class="dot" style="background:{color}"></span>{esc(name)} <strong>{esc(percent)}</strong></div>')
    return (
        f'<div class="class-stack" role="img" aria-label="{esc(aria)}">'
        + "".join(segs)
        + '</div><div class="class-legend">'
        + "".join(legend)
        + "</div>"
    )


def boss_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("’", "'")).strip("-")


def render_raid_chart(block, where: str) -> str:
    bars = block.get("bars")
    raids = block.get("raids")
    expect(isinstance(bars, list) and bars, f"{where}.bars: expected non-empty list")
    expect(isinstance(raids, list) and raids, f"{where}.raids: expected non-empty list")
    bar_rows = []
    first = True
    for index, bar in enumerate(bars):
        bw = f"{where}.bars[{index}]"
        expect(isinstance(bar, dict), f"{bw}: expected object")
        label = text(bar.get("label"), f"{bw}.label")
        width = text(bar.get("width"), f"{bw}.width")
        expect(PCT_RE.match(width) is not None, f"{bw}.width: expected percentage")
        classes = ["bar-fill"] + list(bar.get("classes", []))
        for c in bar.get("classes", []):
            expect(c in {"red", "violet", "green", "highlight", "nonzero"}, f"{bw}.classes: unsupported {c!r}")
        aria = bar.get("aria_label")
        expect(isinstance(aria, str) and aria, f"{bw}.aria_label: required")
        pressed = "true" if first else "false"
        first = False
        bar_rows.append(
            f'<button type="button" class="bar-row raid-row" data-raid="{esc(bar.get("target"))}" aria-pressed="{pressed}" aria-label="{esc(aria)}">'
            f'<span class="bar-label">{esc(label)}</span>'
            f'<span class="bar-track"><span class="{" ".join(classes)}" style="display:block;width:{width}"></span></span>'
            f'<span class="bar-value">{esc(text(bar.get("value"), f"{bw}.value"))}<span class="bar-count">{esc(bar.get("count", ""))}</span></span></button>'
        )
    tabs = []
    panels = []
    for index, raid in enumerate(raids):
        rw = f"{where}.raids[{index}]"
        expect(isinstance(raid, dict), f"{rw}: expected object")
        raid_id = text(raid.get("id"), f"{rw}.id")
        expect(re.match(r"^[a-z0-9][a-z0-9-]*$", raid_id) is not None, f"{rw}.id: invalid slug")
        name = text(raid.get("name"), f"{rw}.name")
        meta = text(raid.get("meta"), f"{rw}.meta")
        selected = "true" if index == 0 else "false"
        tabindex = "0" if index == 0 else "-1"
        tabs.append(
            f'<button type="button" class="raid-tab" id="raid-tab-{raid_id}" role="tab" aria-selected="{selected}" '
            f'aria-controls="raid-panel-{raid_id}" tabindex="{tabindex}">'
            f'<span class="raid-tab-name">{esc(name)}</span><span class="raid-tab-meta">{esc(meta)}</span></button>'
        )
        summary_items = raid.get("summary")
        expect(isinstance(summary_items, list) and summary_items, f"{rw}.summary: expected non-empty list")
        summary_html = "".join(
            f'<span><strong>{esc(text(item.get("value"), f"{rw}.summary[{i}].value"))}</strong> {render_rich(item.get("text"), f"{rw}.summary[{i}].text")}</span>'
            if item.get("value") is not None
            else f'<span>{render_rich(item.get("text"), f"{rw}.summary[{i}].text")}</span>'
            for i, item in enumerate(summary_items)
        )
        bosses = raid.get("bosses")
        expect(isinstance(bosses, list) and bosses, f"{rw}.bosses: expected non-empty list")
        boss_cards = []
        for bi, boss in enumerate(bosses):
            bw = f"{rw}.bosses[{bi}]"
            expect(isinstance(boss, dict), f"{bw}: expected object")
            boss_name = text(boss.get("name"), f"{bw}.name")
            slug = boss.get("id") or boss_slug(boss_name)
            expect(re.match(r"^[a-z0-9][a-z0-9-]*$", slug) is not None, f"{bw}.id: invalid slug")
            number = text(boss.get("number"), f"{bw}.number")
            image = boss.get("image")
            if image:
                expect(BOSS_IMAGE_RE.match(image) is not None, f"{bw}.image: invalid boss image path")
                expect((ROOT / image).exists(), f"{bw}.image: missing file {image}")
                art = f'<img src="{esc(image)}" alt="{esc(boss_name)} figurine render" loading="lazy" decoding="async">'
            else:
                mark = text(boss.get("fallback_mark"), f"{bw}.fallback_mark")
                art = (
                    '<div class="boss-art-fallback">'
                    f'<span class="boss-fallback-mark">{esc(mark)}</span>'
                    '<span class="boss-fallback-label">No render yet</span>'
                    "</div>"
                )
            kills = text(boss.get("kills"), f"{bw}.kills")
            first_kill = text(boss.get("world_first"), f"{bw}.world_first")
            boss_cards.append(
                f'<article class="boss-card" role="button" tabindex="0" aria-haspopup="dialog" data-boss="{slug}">'
                f'<div class="boss-art">{art}<span class="boss-number">{esc(number)}</span></div>'
                f'<div class="boss-body"><h3 class="boss-card-name">{esc(boss_name)}</h3>'
                f'<div class="boss-stats"><div class="boss-stat"><span class="boss-stat-label">Guilds killed</span><span class="boss-stat-value">{esc(kills)}</span></div>'
                f'<div class="boss-stat"><span class="boss-stat-label">World first</span><span class="boss-stat-value">{esc(first_kill)}</span></div></div></div></article>'
            )
        hidden = " hidden" if index else ""
        panels.append(
            f'<section class="raid-panel" id="raid-panel-{raid_id}" role="tabpanel" aria-labelledby="raid-tab-{raid_id}" tabindex="0"{hidden}>'
            f'<div class="raid-panel-summary">{summary_html}</div><div class="boss-grid">{"".join(boss_cards)}</div></section>'
        )
    note = block.get("note")
    note_html = f'<p class="data-note">{render_rich(note, f"{where}.note")}</p>' if note else ""
    return (
        f'<div class="bar-list" role="group" aria-label="{esc(block.get("aria_label", "Choose a raid"))}">'
        + "".join(bar_rows)
        + '</div><div class="raid-tabs-shell"><div class="raid-tabs" role="tablist" aria-label="Raids">'
        + "".join(tabs)
        + "</div>"
        + "".join(panels)
        + "</div>"
        + note_html
    )


def render_chart_card(block, where: str) -> str:
    wide = " wide" if block.get("wide") else ""
    title = text(block.get("title"), f"{where}.title")
    subtitle = block.get("subtitle", "")
    head_parts = [f'<div><div class="chart-title">{esc(title)}</div><div class="chart-sub">{esc(subtitle)}</div></div>']
    if block.get("pill"):
        pill = block.get("pill")
        if isinstance(pill, dict):
            head_parts.append(render_badge({"text": pill.get("text"), "tone": pill.get("tone"), "style": "pill"}, f"{where}.pill"))
        else:
            head_parts.append(f'<span class="pill">{esc(pill)}</span>')
    if block.get("stats_sources"):
        links = []
        for index, source in enumerate(block["stats_sources"]):
            sw = f"{where}.stats_sources[{index}]"
            expect(isinstance(source, dict), f"{sw}: expected object")
            label = text(source.get("label"), f"{sw}.label")
            href = check_url(source.get("href"), f"{sw}.href")
            links.append(f'<a class="source-chip" href="{esc(href)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>')
        head_parts.append('<div class="stats-sources">' + "".join(links) + "</div>")
    blocks = block.get("blocks")
    expect(isinstance(blocks, list) and blocks, f"{where}.blocks: expected non-empty list")
    return (
        f'<article class="chart-card{wide}"><div class="chart-head">'
        + "".join(head_parts)
        + "</div>"
        + render_blocks(blocks, where + ".blocks")
        + "</article>"
    )


def render_stat_grid(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    layout = block.get("layout", "stat-grid")
    extra = render_tokens(block.get("classes", []), f"{where}.classes", {"mt-16"})
    if layout == "three":
        wrapper = f'<div class="grid three{extra}">'
    else:
        expect(layout == "stat-grid", f"{where}.layout: unsupported {layout!r}")
        aria = f' aria-label="{esc(block["aria_label"])}"' if block.get("aria_label") else ""
        wrapper = f'<div class="stat-grid{extra}"{aria}>'
    tiles = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        value = text(item.get("value"), f"{iw}.value")
        tone = item.get("tone")
        classes = "stat-value"
        if tone:
            expect(tone in {"accent", "up", "down", "warn"}, f"{iw}.tone: unsupported {tone!r}")
            classes += f" {tone}"
        label = render_rich(item.get("label"), f"{iw}.label")
        note = item.get("note")
        note_html = f'<span class="stat-note">{render_rich(note, f"{iw}.note")}</span>' if note else ""
        tiles.append(f'<div class="stat-tile"><span class="{classes}">{esc(value)}</span><span class="stat-label">{label}</span>{note_html}</div>')
    return wrapper + "".join(tiles) + "</div>"


def render_kpi_grid(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    cells = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        value = text(item.get("value"), f"{iw}.value")
        tone = item.get("tone")
        classes = "kpi-value"
        if tone:
            expect(tone == "accent", f"{iw}.tone: unsupported {tone!r}")
            classes += " accent"
        label = render_rich(item.get("label"), f"{iw}.label")
        cells.append(f'<div class="kpi"><div class="{classes}">{esc(value)}</div><div class="kpi-label">{label}</div></div>')
    return '<div class="kpi-grid">' + "".join(cells) + "</div>"


def count_stories(blocks) -> int:
    total = 0
    for block in blocks:
        if not isinstance(block, dict):
            continue
        kind = block.get("type")
        if kind in {"card", "thread_card", "game_card", "playbook_card"}:
            total += 1
        if kind == "video_grid" and isinstance(block.get("items"), list):
            total += len(block["items"])
        for key in ("blocks", "items", "columns", "games"):
            value = block.get(key)
            if isinstance(value, list):
                total += count_stories(value)
    return total


def render_section_preview(blocks, where: str) -> str:
    count = count_stories(blocks)
    if not count:
        return ""
    noun = "story" if count == 1 else "stories"
    return f'<span class="section-preview" aria-hidden="true">{count} {noun}</span>'


def render_section_head(block, where: str) -> str:
    text(block.get("number"), f"{where}.number")
    title = text(block.get("title"), f"{where}.title")
    variant = block.get("variant")
    classes = "section-head"
    if variant:
        expect(variant == "game-head", f"{where}.variant: unsupported {variant!r}")
        classes += " game-head"
    title_id = block.get("title_id")
    id_attr = f' id="{esc(title_id)}"' if title_id else ""
    return f'<div class="{classes}"><h2{id_attr}>{esc(title)}</h2></div>'


def render_stats_head(block, where: str) -> str:
    number = text(block.get("number"), f"{where}.number")
    title = text(block.get("title"), f"{where}.title")
    subtitle = text(block.get("subtitle"), f"{where}.subtitle")
    title_id = block.get("title_id", "stats-title")
    sources = block.get("sources")
    expect(isinstance(sources, list) and sources, f"{where}.sources: expected non-empty list")
    chips = []
    for index, source in enumerate(sources):
        sw = f"{where}.sources[{index}]"
        expect(isinstance(source, dict), f"{sw}: expected object")
        label = text(source.get("label"), f"{sw}.label")
        href = check_url(source.get("href"), f"{sw}.href")
        title_attr = f' title="{esc(source["title"])}"' if source.get("title") else ""
        chips.append(f'<a class="source-chip" href="{esc(href)}" target="_blank" rel="noopener noreferrer"{title_attr}>{esc(label)}</a>')
    pill = block.get("pill")
    pill_html = render_badge({"text": pill.get("text"), "tone": pill.get("tone", "community"), "style": "pill"}, f"{where}.pill") if pill else ""
    return (
        f'<div class="stats-head"><div><span class="section-num">{esc(number)}</span>'
        f'<h2 id="{esc(title_id)}">{esc(title)}</h2><p class="stats-sub">{esc(subtitle)}</p>'
        f'<div class="stats-sources">{"".join(chips)}</div></div>{pill_html}</div>'
    )


def render_subhead(block, where: str) -> str:
    title = text(block.get("title"), f"{where}.title")
    subhead_id = block.get("id")
    icon = block.get("icon")
    id_attr = f' id="{esc(subhead_id)}"' if subhead_id else ""
    if icon:
        expect(icon in ICONS, f"{where}.icon: unsupported icon {icon!r}")
        return (
            f'<h3{id_attr} class="subhead"><span class="h3-ico" aria-hidden="true">'
            f'<svg viewBox="0 0 24 24">{ICONS[icon]}</svg></span>{esc(title)}</h3>'
        )
    return f"<h3{id_attr}>{esc(title)}</h3>"


def glance_chips(block) -> bool:
    items = block.get("items")
    if not isinstance(items, list):
        return False
    return all(isinstance(item, dict) and isinstance(item.get("text"), str) and len(item["text"]) <= GLANCE_CHIP_MAX for item in items)


def render_story_toggle(extra_blocks) -> str:
    only_sources = bool(extra_blocks) and all(block.get("type") in SOURCE_BLOCKS for block in extra_blocks)
    label = "Sources" if only_sources else "Read more"
    return f'<button type="button" class="story-toggle" aria-expanded="false" data-more="{label}">{label}</button>'


def render_card(block, where: str) -> str:
    classes = render_tokens(block.get("classes", []), f"{where}.classes", CARD_CLASSES)
    card_id = block.get("id")
    id_attr = f' id="{esc(card_id)}"' if card_id else ""
    rank = block.get("rank")
    rank_html = f'<span class="rank-badge">{esc(rank)}</span>' if rank is not None else ""
    kicker = render_kicker(block.get("kicker"), f"{where}.kicker")
    status = render_status_label(block.get("badge"), f"{where}.badge")
    title = block.get("title")
    title_html = f"<h4>{render_rich(title, f'{where}.title')}</h4>" if title else ""
    meta = block.get("meta")
    meta_html = f'<p class="source-date">{render_rich(meta, f"{where}.meta")}</p>' if meta else ""
    eyebrow = rank_html + kicker + status
    eyebrow_html = f'<div class="card-eyebrow">{eyebrow}</div>' if eyebrow else ""
    head = f'<header class="card-head">{eyebrow_html}{title_html}{meta_html}</header>' if eyebrow or title_html or meta_html else ""

    blocks = block.get("blocks", [])
    expect(isinstance(blocks, list), f"{where}.blocks: expected list")
    photos = []
    glance = []
    lede = ""
    visible = []
    extra = []
    extra_blocks = []
    for index, item in enumerate(blocks):
        bw = f"{where}.blocks[{index}]"
        expect(isinstance(item, dict), f"{bw}: expected object")
        kind = item.get("type")
        if kind == "paragraph" and not lede and item.get("variant", "plain") == "plain":
            lede = f'<p class="story-lede">{render_rich(item.get("text"), bw + ".text")}</p>'
        elif kind == "image":
            photos.append(render_block(item, bw))
        elif kind == "impact_row" and glance_chips(item):
            glance.append(render_block(item, bw))
        elif kind in FOLDED_CARD_BLOCKS:
            extra.append(render_block(item, bw))
            extra_blocks.append(item)
        else:
            visible.append(render_block(item, bw))
    foldable = bool(lede or extra)
    story = " story" if foldable else ""
    parts = [f'<article class="card{classes}{story}"{id_attr}>', head, *photos, *glance, lede, *visible]
    if extra:
        parts.append('<div class="story-extra">' + "\n".join(extra) + "</div>")
    if foldable:
        parts.append(render_story_toggle(extra_blocks))
    parts.append("</article>")
    return "".join(parts)


def render_thread_card(block, where: str) -> str:
    href = check_url(block.get("href"), f"{where}.href")
    pill = block.get("pill")
    expect(isinstance(pill, dict), f"{where}.pill: expected object")
    pill_html = render_status_label({"text": pill.get("text"), "tone": pill.get("tone", "community"), "style": "pill"}, f"{where}.pill")
    title = render_rich(block.get("title"), f"{where}.title")
    meta = render_rich(block.get("meta"), f"{where}.meta")
    return (
        f'<a class="card thread-card" href="{esc(href)}" target="_blank" rel="noopener noreferrer">'
        f'<span class="thread-top">{pill_html}<span class="thread-arrow" aria-hidden="true">↗</span></span>'
        f'<span class="thread-title">{title}</span><span class="thread-meta">{meta}</span></a>'
    )


def render_game_card(block, where: str) -> str:
    classes = render_tokens(block.get("classes", []), f"{where}.classes", GAME_CLASSES)
    name = text(block.get("name"), f"{where}.name")
    logo = block.get("logo")
    expect(isinstance(logo, dict), f"{where}.logo: expected object")
    if logo.get("image"):
        image = text(logo["image"], f"{where}.logo.image")
        expect(IMAGE_RE.match(image) is not None, f"{where}.logo.image: invalid path")
        expect((ROOT / image).exists(), f"{where}.logo.image: missing file {image}")
        logo_html = f'<span class="game-logo" aria-hidden="true"><img src="{esc(image)}" alt="" width="30" height="30" loading="lazy"></span>'
    else:
        monogram = text(logo.get("monogram"), f"{where}.logo.monogram")
        logo_html = f'<span class="game-logo">{esc(monogram)}</span>'
    status = block.get("status")
    expect(isinstance(status, dict), f"{where}.status: expected object")
    status_tone = status.get("tone")
    expect(status_tone is None or status_tone in BADGE_TONES, f"{where}.status.tone: unsupported tone {status_tone!r}")
    status_html = render_label(text(status.get("text"), f"{where}.status.text"), "status-badge" + (f" {status_tone}" if status_tone else ""))
    bullets = block.get("bullets")
    expect(isinstance(bullets, list) and bullets, f"{where}.bullets: expected non-empty list")
    list_html = "".join(f"<li>{render_rich(item, f'{where}.bullets[{i}]')}</li>" for i, item in enumerate(bullets))
    facts_html = render_fact_chips({"items": block["facts"]}, where + ".facts") if block.get("facts") else ""
    parts = [
        f'<details class="game-card fold{classes}"><summary class="game-summary">'
        f'<div class="game-top"><h4 class="game-name">{logo_html}{esc(name)}</h4>'
        f'<span class="game-top-right">{status_html}<span class="fold-chevron" aria-hidden="true"></span></span></div>'
        f'{facts_html}</summary><div class="game-body"><ul class="game-list">{list_html}</ul>'
    ]
    if block.get("source_note"):
        parts.append(f'<p class="source-note">{render_rich(block["source_note"], where + ".source_note")}</p>')
    if block.get("sources"):
        parts.append(render_links(block["sources"], where + ".sources"))
    parts.append("</div></details>")
    return "".join(parts)


def _mmo_iso_date(value, where: str) -> date:
    expect(isinstance(value, str) and ISO_DATE_RE.match(value), f"{where}: expected YYYY-MM-DD date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise RenderingError(f"{where}: invalid date {value!r}") from exc


def _mmo_initials(name: str) -> str:
    words = re.sub(r"[^A-Za-z0-9 ]", " ", name).split()
    if not words:
        return "?"
    if len(words) == 1:
        word = words[0]
        return (word[:1] + (word[1:2] if len(word) > 1 else "")).upper()
    return "".join(word[0] for word in words[:2]).upper()


def _mmo_format_day(day: date) -> str:
    return f"{WEEKDAY_ABBR[day.weekday()]} {day.day} {MONTH_ABBR[day.month - 1]}"


def _mmo_format_short(day: date) -> str:
    return f"{MONTH_ABBR[day.month - 1]} {day.day}"


def _mmo_format_range(start: date, end: date) -> str:
    if start == end:
        return _mmo_format_short(start)
    if start.month == end.month and start.year == end.year:
        return f"{start.day}–{end.day} {MONTH_ABBR[start.month - 1]}"
    if start.year == end.year:
        return f"{start.day} {MONTH_ABBR[start.month - 1]}–{end.day} {MONTH_ABBR[end.month - 1]}"
    return f"{start.day} {MONTH_ABBR[start.month - 1]} {start.year}–{end.day} {MONTH_ABBR[end.month - 1]} {end.year}"


def _mmo_validate_step(step, where: str) -> dict:
    expect(isinstance(step, dict), f"{where}: expected object")
    date_label = text(step.get("date"), f"{where}.date")
    start = _mmo_iso_date(step.get("start"), where + ".start")
    end_raw = step.get("end")
    end = _mmo_iso_date(end_raw, where + ".end") if end_raw is not None else start
    expect(end >= start, f"{where}.end: must not precede start")
    status = step.get("status", "pending")
    expect(status in {"done", "next", "pending"}, f"{where}.status: unsupported {status!r}")
    kind = step.get("kind")
    expect(kind in MMO_KINDS, f"{where}.kind: unsupported {kind!r}")
    return {
        "date": date_label,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "status": status,
        "kind": kind,
        "game": text(step.get("game"), f"{where}.game"),
        "event": text(step.get("event"), f"{where}.event"),
        "state": text(step.get("state"), f"{where}.state"),
        "_start": start,
        "_end": end,
    }


def _mmo_game_marks(games: list) -> dict:
    marks = {}
    for game in games:
        if not isinstance(game, dict):
            continue
        name = game.get("name")
        logo = game.get("logo")
        if isinstance(name, str) and isinstance(logo, dict) and isinstance(logo.get("image"), str):
            marks[name] = logo["image"]
    for card_name, event_name in GAME_EVENT_ALIASES.items():
        if card_name in marks:
            marks.setdefault(event_name, marks[card_name])
    for name, image in EXTRA_EVENT_LOGOS.items():
        if IMAGE_RE.match(image) and (ROOT / image).exists():
            marks.setdefault(name, image)
    return marks


def _mmo_game_mark(game: str, marks: dict) -> str:
    image = marks.get(game)
    if image:
        return f'<img src="{esc(image)}" alt="" width="15" height="15" loading="lazy">'
    return esc(_mmo_initials(game))


def _mmo_event_row(event: dict, marks: dict) -> str:
    kind = event["kind"]
    status = event["status"]
    range_html = f'<span class="mmo-range-tag">{esc(event["date"])}</span>' if event["end"] != event["start"] else ""
    return (
        f'<li class="mmo-event" data-start="{esc(event["start"])}" data-end="{esc(event["end"])}" '
        f'data-status="{esc(status)}" data-kind="{esc(kind)}" data-game="{esc(event["game"])}" '
        f'data-title="{esc(event["event"])}" data-state="{esc(event["state"])}">'
        '<div class="mmo-event-top">'
        f'<span class="mmo-game-chip"><span class="mmo-game-mark" aria-hidden="true">{_mmo_game_mark(event["game"], marks)}</span>{esc(event["game"])}</span>'
        f'<span class="mmo-kind-tag mmo-kind-{esc(kind)}"><span class="mmo-kind-dot"></span>{MMO_KINDS[kind]}</span>'
        f'<span class="mmo-status-tag mmo-status-{esc(status)}">{MMO_STATUS_LABELS[status]}</span>'
        f'{range_html}</div>'
        f'<h4 class="mmo-event-title">{esc(event["event"])}</h4>'
        f'<p class="mmo-event-state">{esc(event["state"])}</p>'
        '</li>'
    )


def _mmo_agenda_html(events: list, marks: dict) -> str:
    months = {}
    for event in events:
        start = event["_start"]
        month_key = f"{start.year}-{start.month:02d}"
        months.setdefault(month_key, {})
        months[month_key].setdefault(event["start"], []).append(event)
    parts = []
    first_day = True
    for month_key, days in months.items():
        year, month = (int(part) for part in month_key.split("-"))
        month_count = sum(len(items) for items in days.values())
        month_name = f"{MONTH_FULL[month - 1]} {year}"
        parts.append(f'<div class="mmo-month" data-month="{month_key}">')
        parts.append(f'<h4 class="mmo-month-head">{month_name}<span>{month_count} {"entry" if month_count == 1 else "entries"}</span></h4>')
        for day_key, day_events in days.items():
            day = day_events[0]["_start"]
            next_class = " is-next" if first_day else ""
            first_day = False
            rows = "".join(_mmo_event_row(event, marks) for event in day_events)
            parts.append(
                f'<div class="mmo-day{next_class}" data-day="{day_key}">'
                f'<div class="mmo-day-rail"><time datetime="{day_key}"><span class="mmo-day-num">{day.day}</span>'
                f'<span class="mmo-day-wd">{WEEKDAY_ABBR[day.weekday()]}</span></time></div>'
                f'<ol class="mmo-day-events">{rows}</ol></div>'
            )
        parts.append("</div>")
    return "".join(parts)


def _mmo_pulse_cards_html(events: list) -> str:
    if not events:
        return (
            '<div class="mmo-pulse-card mmo-pulse-empty-card">'
            '<span class="mmo-pulse-label">MMO pulse</span>'
            '<p>No upcoming dated entries in this report.</p></div>'
        )
    anchor = events[0]["_start"]
    next_events = [event for event in events if event["_start"] <= anchor <= event["_end"]]
    next_items = "".join(
        f'<li><span class="mmo-dot mmo-dot-{esc(event["kind"])}"></span>'
        f'<div><strong>{esc(event["game"])} · {esc(event["event"])}</strong>'
        f'<span>{esc(event["state"])}</span></div></li>'
        for event in next_events[:3]
    )
    if len(next_events) > 3:
        next_items += f'<li class="mmo-next-more">+{len(next_events) - 3} more on this day</li>'
    next_card = (
        '<article class="mmo-pulse-card mmo-pulse-featured">'
        '<div class="mmo-pulse-head"><span class="mmo-pulse-label">Next up</span>'
        f'<span class="mmo-date-pill">{_mmo_format_day(anchor)} · {len(next_events)} {"event" if len(next_events) == 1 else "events"}</span></div>'
        f'<ul class="mmo-next-list">{next_items}</ul>'
        '</article>'
    )

    week_end = anchor + timedelta(days=6)
    week_events = [event for event in events if event["_start"] <= week_end and event["_end"] >= anchor]
    week_games = len({event["game"] for event in week_events})
    strip = []
    for offset in range(7):
        day = anchor + timedelta(days=offset)
        count = sum(1 for event in events if event["_start"] <= day <= event["_end"])
        classes = ["mmo-week-day"]
        if offset == 0:
            classes.append("is-next")
        if count:
            classes.append("has")
        strip.append(
            f'<div class="{" ".join(classes)}" aria-label="{_mmo_format_day(day)}: {count} {"event" if count == 1 else "events"}">'
            f'<span>{WEEKDAY_ABBR[day.weekday()]}</span><span>{count if count else "·"}</span></div>'
        )
    next_after = next((event for event in events if event["_start"] > anchor), None)
    if next_after:
        next_after_text = (
            f'Next after this day: {esc(next_after["game"])} · {esc(next_after["event"])} '
            f'on {WEEKDAY_ABBR[next_after["_start"].weekday()]} {next_after["_start"].day}.'
        )
    else:
        next_after_text = "No later date in this window."
    week_card = (
        '<article class="mmo-pulse-card">'
        '<div class="mmo-pulse-head"><span class="mmo-pulse-label">This week</span>'
        f'<span class="mmo-date-pill">{_mmo_format_range(anchor, week_end)}</span></div>'
        f'<div class="mmo-pulse-big"><strong>{len(week_events)}</strong><span>{"event" if len(week_events) == 1 else "events"} across {week_games} {"game" if week_games == 1 else "games"}</span></div>'
        f'<div class="mmo-week-strip">{"".join(strip)}</div>'
        f'<p class="mmo-pulse-note">{next_after_text}</p>'
        '</article>'
    )

    month_counts = {}
    for event in events:
        key = (event["_start"].year, event["_start"].month)
        month_counts[key] = month_counts.get(key, 0) + 1
    max_count = max(month_counts.values())
    bars = "".join(
        f'<span class="mmo-window-bar" style="height:{max(10, round(count / max_count * 100))}%"></span>'
        for count in month_counts.values()
    )
    legend = "".join(f'<span><strong>{count}</strong> {MONTH_ABBR[month - 1]}</span>' for (_, month), count in month_counts.items())
    busiest = max(month_counts.items(), key=lambda item: item[1])
    busiest_month = f"{MONTH_FULL[busiest[0][1] - 1]} {busiest[0][0]}"
    window_card = (
        '<article class="mmo-pulse-card">'
        '<div class="mmo-pulse-head"><span class="mmo-pulse-label">Window at a glance</span>'
        f'<span class="mmo-date-pill">{len(events)} upcoming</span></div>'
        f'<div class="mmo-window-chart" style="grid-template-columns:repeat({len(month_counts)}, minmax(0, 1fr))" aria-hidden="true">{bars}</div>'
        f'<div class="mmo-window-legend">{legend}</div>'
        f'<p class="mmo-pulse-note">{busiest_month} is the busiest month: {busiest[1]} {"entry" if busiest[1] == 1 else "entries"}.</p>'
        '</article>'
    )
    return f'<div class="mmo-pulse-grid" id="mmo-pulse-cards" aria-label="MMO pulse at a glance">{next_card}{week_card}{window_card}</div>'


def _mmo_next_for_game(game_name: str, events: list):
    if game_name == "Industry watch":
        return next((event for event in events if event["kind"] == "industry"), None)
    target = GAME_EVENT_ALIASES.get(game_name, game_name)
    return next((event for event in events if event["game"] == target), None)


def render_mmo_game_row(block, where: str, upcoming: list | None = None, open_by_default: bool = False) -> str:
    expect(isinstance(block, dict), f"{where}: expected object")
    classes = render_tokens(block.get("classes", []), f"{where}.classes", GAME_CLASSES)
    name = text(block.get("name"), f"{where}.name")
    logo = block.get("logo")
    expect(isinstance(logo, dict), f"{where}.logo: expected object")
    if logo.get("image"):
        image = text(logo["image"], f"{where}.logo.image")
        expect(IMAGE_RE.match(image) is not None, f"{where}.logo.image: invalid path")
        expect((ROOT / image).exists(), f"{where}.logo.image: missing file {image}")
        logo_html = f'<img src="{esc(image)}" alt="" width="34" height="34" loading="lazy">'
    else:
        logo_html = esc(text(logo.get("monogram"), f"{where}.logo.monogram"))
    status = block.get("status")
    expect(isinstance(status, dict), f"{where}.status: expected object")
    status_tone = status.get("tone")
    expect(status_tone is None or status_tone in BADGE_TONES, f"{where}.status.tone: unsupported tone {status_tone!r}")
    status_text = text(status.get("text"), f"{where}.status.text")
    tone = status_tone or "neutral"
    bullets = block.get("bullets")
    expect(isinstance(bullets, list) and bullets, f"{where}.bullets: expected non-empty list")
    bullets_html = "".join(f"<li>{render_rich(item, f'{where}.bullets[{i}]')}</li>" for i, item in enumerate(bullets))
    facts_html = ""
    if block.get("facts"):
        facts = block.get("facts")
        expect(isinstance(facts, list) and facts, f"{where}.facts: expected a non-empty list")
        chips = []
        for index, fact in enumerate(facts):
            fw = f"{where}.facts[{index}]"
            lower = text(fact, fw).strip().lower()
            fact_class = "mmo-fact"
            if lower.startswith("**pending") or lower.startswith("pending"):
                fact_class += " is-pending"
            elif lower.startswith("**confirmed") or lower.startswith("confirmed"):
                fact_class += " is-confirmed"
            chips.append(f'<li class="{fact_class}">{render_rich(fact, fw)}</li>')
        facts_html = f'<ul class="mmo-fact-row">{"".join(chips)}</ul>'
    next_event = _mmo_next_for_game(name, upcoming or [])
    if next_event:
        next_label = "Next"
        next_time = f'{_mmo_format_short(next_event["_start"])} · {next_event["event"]}'
        next_html = (
            f'<span class="mmo-game-next" data-game-next><span>{next_label}</span>'
            f'<time datetime="{esc(next_event["start"])}">{esc(next_time)}</time></span>'
        )
    else:
        next_html = '<span class="mmo-game-next is-empty" data-game-next><span>Watch</span><time>No dated event</time></span>'
    source_note_html = ""
    if block.get("source_note"):
        source_note_html = f'<p class="mmo-source-note">{render_rich(block["source_note"], where + ".source_note")}</p>'
    sources_html = render_links(block["sources"], where + ".sources", "mmo-source-row") if block.get("sources") else ""
    return (
        f'<details class="mmo-game-row fold{classes}" data-game-card="{esc(name)}"{" open" if open_by_default else ""}>'
        '<summary class="mmo-game-summary">'
        f'<span class="mmo-game-logo" aria-hidden="true">{logo_html}</span>'
        f'<span class="mmo-game-main"><span class="mmo-game-name-line"><strong class="mmo-game-name">{esc(name)}</strong></span>'
        f'<span class="mmo-game-status mmo-tone-{esc(tone)}"><span class="mmo-game-status-dot"></span>{esc(status_text)}</span></span>'
        f'{next_html}'
        '<span class="mmo-game-chev" aria-hidden="true">⌄</span>'
        '</summary>'
        f'<div class="mmo-game-body">{facts_html}<ul class="mmo-game-list">{bullets_html}</ul>{source_note_html}{sources_html}</div>'
        '</details>'
    )


def render_mmo_desk(block, where: str) -> str:
    timeline = block.get("timeline")
    expect(isinstance(timeline, dict), f"{where}.timeline: expected object")
    label = text(timeline.get("label"), f"{where}.timeline.label")
    steps = timeline.get("steps")
    expect(isinstance(steps, list) and steps, f"{where}.timeline.steps: expected a non-empty list")
    games = block.get("games")
    expect(isinstance(games, list) and games, f"{where}.games: expected a non-empty list")

    events = []
    for index, step in enumerate(steps):
        event = _mmo_validate_step(step, f"{where}.timeline.steps[{index}]")
        if event["status"] == "done":
            continue
        events.append(event)
    events.sort(key=lambda event: event["_start"])

    marks = _mmo_game_marks(games)
    rows = "".join(
        render_mmo_game_row(game, f"{where}.games[{index}]", events, open_by_default=(index == 0))
        for index, game in enumerate(games)
    )
    agenda_html = _mmo_agenda_html(events, marks)
    total = len(events)
    unique_games = len({event["game"] for event in events})
    if events:
        anchor = events[0]["_start"]
        anchor_text = anchor.isoformat()
        week_end = anchor + timedelta(days=6)
        month_end = anchor + timedelta(days=29)
        def count_filter(key: str) -> int:
            if key == "all":
                return total
            if key == "week":
                return sum(1 for event in events if event["_start"] <= week_end and event["_end"] >= anchor)
            if key == "month":
                return sum(1 for event in events if event["_start"] <= month_end and event["_end"] >= anchor)
            return sum(1 for event in events if event["kind"] == key)
    else:
        anchor_text = ""
        count_filter = lambda key: 0
    chips = []
    for key, title in MMO_FILTERS:
        pressed = "true" if key == "all" else "false"
        chips.append(
            f'<button type="button" class="mmo-chip-btn" aria-pressed="{pressed}" data-mmo-filter="{key}">'
            f'{title} <span class="count">{count_filter(key)}</span></button>'
        )
    summary_text = (
        f'{total} upcoming {"entry" if total == 1 else "entries"} across {unique_games} '
        f'{"game" if unique_games == 1 else "games"} · dates shown in CET unless the source gives another zone'
    )
    result_text = f'<span><strong>{total}</strong> upcoming {"entry" if total == 1 else "entries"}</span><span>Counting from the day you open the page</span>'
    event_payload = [
        {key: event[key] for key in ("date", "start", "end", "status", "kind", "game", "event", "state")}
        for event in events
    ]
    data_json = json.dumps(event_payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        '<div class="mmo-desk" data-mmo-desk>'
        f'{_mmo_pulse_cards_html(events)}'
        '<div class="mmo-desk-board" id="mmo-board" data-mmo-board>'
        '<div class="mmo-board-head"><div class="mmo-board-title"><h3>The calendar</h3>'
        f'<p id="mmo-board-summary">{esc(summary_text)}</p></div>'
        '<div class="mmo-view-tabs" role="tablist" aria-label="Calendar view">'
        '<button type="button" role="tab" id="mmo-tab-agenda" aria-controls="mmo-view-agenda" aria-selected="true" data-mmo-view="agenda">Agenda</button>'
        '<button type="button" role="tab" id="mmo-tab-calendar" aria-controls="mmo-view-calendar" aria-selected="false" data-mmo-view="calendar">Calendar</button>'
        '<button type="button" role="tab" id="mmo-tab-games" aria-controls="mmo-view-games" aria-selected="false" data-mmo-view="games">By game</button>'
        '</div></div>'
        '<div class="mmo-controls" data-mmo-controls>'
        f'<div class="mmo-filter-chips" role="group" aria-label="Filter calendar">{"".join(chips)}</div>'
        '<label class="mmo-search-box"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
        '<input id="mmo-event-search" type="search" placeholder="Filter events or games…" aria-label="Filter events or games" autocomplete="off" spellcheck="false">'
        '<kbd>/</kbd></label></div>'
        f'<div class="mmo-result-line" id="mmo-result-line" aria-live="polite">{result_text}</div>'
        '<div class="mmo-view is-active" id="mmo-view-agenda" role="tabpanel" aria-labelledby="mmo-tab-agenda">'
        f'<div class="mmo-agenda" id="mmo-agenda" aria-label="{esc(label)}">{agenda_html}</div>'
        '<div class="mmo-empty" id="mmo-agenda-empty" hidden><strong>No events match this view.</strong><span>Try another filter or clear the search.</span><button type="button" class="mmo-empty-clear" id="mmo-empty-clear">Clear filters</button></div>'
        '</div>'
        '<div class="mmo-view" id="mmo-view-calendar" role="tabpanel" aria-labelledby="mmo-tab-calendar" hidden>'
        '<div class="mmo-cal-toolbar"><div class="mmo-cal-months" id="mmo-cal-months" role="group" aria-label="Month"></div>'
        '<div class="mmo-cal-legend" aria-label="Category legend">'
        '<span><i class="mmo-legend-dot mmo-dot-patch"></i>Patch</span>'
        '<span><i class="mmo-legend-dot mmo-dot-event"></i>Event</span>'
        '<span><i class="mmo-legend-dot mmo-dot-launch"></i>Launch</span>'
        '<span><i class="mmo-legend-dot mmo-dot-deadline"></i>Deadline</span>'
        '<span><i class="mmo-legend-dot mmo-dot-industry"></i>Industry</span>'
        '</div></div>'
        '<div class="mmo-cal-layout"><div class="mmo-cal-scroll"><div class="mmo-cal-grid-wrap"><div class="mmo-cal-grid" id="mmo-cal-grid"></div></div></div>'
        '<aside class="mmo-cal-side" aria-live="polite"><div class="mmo-cal-side-head"><span class="mmo-pulse-label">Selected day</span>'
        '<h4 id="mmo-cal-side-title">—</h4></div><ul class="mmo-cal-side-list" id="mmo-cal-side-list"></ul></aside></div>'
        '</div>'
        '<div class="mmo-view" id="mmo-view-games" role="tabpanel" aria-labelledby="mmo-tab-games" hidden>'
        f'<div class="mmo-games-intro"><p>One row per tracked game. Click a row for facts, the short read and sources.</p><span>{len(games)} rows · status as captured in this report</span></div>'
        f'<div class="mmo-game-rows">{rows}</div>'
        '</div>'
        '</div>'
        f'<script type="application/json" id="mmo-events-data" data-anchor="{esc(anchor_text)}">{data_json}</script>'
        '</div>'
    )


def render_unit_chip(unit, where: str) -> str:
    expect(isinstance(unit, dict), f"{where}: expected object")
    name = text(unit.get("name"), f"{where}.name")
    cost = unit.get("cost")
    note = unit.get("note")
    if cost is not None:
        expect(note is None or isinstance(note, str), f"{where}.note: expected text")
        note_html = f"<em>{esc(note)}</em>" if note else ""
        return f'<span class="unit-chip"><span>{esc(name)}</span><span class="unit-cost">{esc(cost)}</span>{note_html}</span>'
    if note:
        return f'<span class="unit-chip">{esc(name)} <em>{esc(note)}</em></span>'
    return f'<span class="unit-chip">{esc(name)}</span>'


def render_playbook_card(block, where: str) -> str:
    team = block.get("team")
    expect(team in {"ork", "bt"}, f"{where}.team: expected ork or bt")
    kicker = text(block.get("kicker"), f"{where}.kicker")
    title = text(block.get("title"), f"{where}.title")
    subtitle = render_rich(block.get("subtitle"), f"{where}.subtitle")
    source_date = render_rich(block.get("source_date"), f"{where}.source_date")
    tags = block.get("tags")
    expect(isinstance(tags, list) and tags, f"{where}.tags: expected non-empty list")
    tag_html = []
    for index, tag in enumerate(tags):
        tw = f"{where}.tags[{index}]"
        expect(isinstance(tag, dict), f"{tw}: expected object")
        label = text(tag.get("text"), f"{tw}.text")
        accent = " accent" if tag.get("accent") else ""
        tag_html.append(f'<span class="tag{accent}">{esc(label)}</span>')
    sheet = block.get("army_sheet")
    why = block.get("why")
    expect(isinstance(sheet, dict) and isinstance(why, dict), f"{where}: army_sheet and why are required")
    roles = sheet.get("roles")
    expect(isinstance(roles, list) and roles, f"{where}.army_sheet.roles: expected non-empty list")
    role_html = []
    for ri, role in enumerate(roles):
        rw = f"{where}.army_sheet.roles[{ri}]"
        expect(isinstance(role, dict), f"{rw}: expected object")
        label = text(role.get("label"), f"{rw}.label")
        units = role.get("units")
        expect(isinstance(units, list) and units, f"{rw}.units: expected non-empty list")
        chips = "".join(render_unit_chip(unit, f"{rw}.units[{i}]") for i, unit in enumerate(units))
        role_html.append(f'<div class="roster-role"><span class="role-label">{esc(label)}</span><div class="unit-chips">{chips}</div></div>')
    sheet_title = text(sheet.get("title"), f"{where}.army_sheet.title")
    sheet_aria = text(sheet.get("aria_label"), f"{where}.army_sheet.aria_label")
    sheet_badge = text(sheet.get("points_badge"), f"{where}.army_sheet.points_badge")
    why_items = why.get("items")
    expect(isinstance(why_items, list) and why_items, f"{where}.why.items: expected non-empty list")
    engine_html = []
    for wi, item in enumerate(why_items):
        ww = f"{where}.why.items[{wi}]"
        expect(isinstance(item, dict), f"{ww}: expected object")
        engine_html.append(
            f'<div class="engine-item"><h6>{esc(text(item.get("title"), f"{ww}.title"))}</h6>'
            f'<p>{render_rich(item.get("text"), f"{ww}.text")}</p></div>'
        )
    how = block.get("how_to_play")
    expect(isinstance(how, dict), f"{where}.how_to_play: expected object")
    phases = how.get("phases")
    expect(isinstance(phases, list) and phases, f"{where}.how_to_play.phases: expected non-empty list")
    phase_html = []
    for pi, phase in enumerate(phases):
        pw = f"{where}.how_to_play.phases[{pi}]"
        expect(isinstance(phase, dict), f"{pw}: expected object")
        phase_html.append(
            f'<div class="phase-card"><span class="phase-kicker">{esc(text(phase.get("kicker"), f"{pw}.kicker"))}</span>'
            f'<h6>{esc(text(phase.get("title"), f"{pw}.title"))}</h6>'
            f'<p>{render_rich(phase.get("text"), f"{pw}.text")}</p></div>'
        )
    tactics = block.get("tactics")
    expect(isinstance(tactics, dict), f"{where}.tactics: expected object")
    tactical_items = tactics.get("items")
    expect(isinstance(tactical_items, list) and tactical_items, f"{where}.tactics.items: expected non-empty list")
    tactic_html = []
    for ti, item in enumerate(tactical_items):
        tw = f"{where}.tactics.items[{ti}]"
        expect(isinstance(item, dict), f"{tw}: expected object")
        open_attr = " open" if item.get("open") else ""
        tactic_html.append(
            f'<details class="tactic-card"{open_attr}><summary><span class="tactic-if">IF</span> {render_rich(item.get("if"), f"{tw}.if")}</summary>'
            f'<div class="tactic-body"><span class="tactic-do">DO</span><p>{render_rich(item.get("do"), f"{tw}.do")}</p></div></details>'
        )
    points = block.get("points")
    expect(isinstance(points, dict), f"{where}.points: expected object")
    adjustments = points.get("adjustments")
    expect(isinstance(adjustments, list) and adjustments, f"{where}.points.adjustments: expected non-empty list")
    delta_items = []
    for di, item in enumerate(adjustments):
        dw = f"{where}.points.adjustments[{di}]"
        expect(isinstance(item, dict), f"{dw}: expected object")
        tone = item.get("tone")
        expect(tone in {"up", "down"}, f"{dw}.tone: expected up or down")
        delta_items.append(f'<span class="delta-chip">{render_rich(item.get("text"), f"{dw}.text")} <span class="delta {tone}">{esc(text(item.get("delta"), f"{dw}.delta"))}</span></span>')
    parts = [
        f'<article class="card competitive-card playbook-card {team}">'
        f'<div class="playbook-head"><div><span class="playbook-kicker">{esc(kicker)}</span>'
        f'<h4 class="playbook-title">{esc(title)}</h4><p class="playbook-subtitle">{subtitle}</p></div>'
        f'<span class="source-date">{source_date}</span></div>'
        f'<div class="playbook-tags">{"".join(tag_html)}</div>'
        '<div class="playbook-grid">'
        f'<section class="playbook-panel" aria-label="{esc(sheet_aria)}">'
        f'<div class="panel-head"><h5>{esc(sheet_title)}</h5><span class="points-badge">{esc(sheet_badge)}</span></div>'
        + "".join(role_html)
        + f'</section><section class="playbook-panel" aria-label="{esc(text(why.get("aria_label"), f"{where}.why.aria_label"))}">'
        f'<div class="panel-head"><h5>{esc(text(why.get("title"), f"{where}.why.title"))}</h5></div>'
        f'<div class="engine-list">{"".join(engine_html)}</div></section></div>'
        f'<div class="playbook-block"><h5 class="block-title">{esc(text(how.get("title"), f"{where}.how_to_play.title"))}</h5>'
        f'<div class="game-plan">{"".join(phase_html)}</div></div>'
        f'<div class="playbook-block"><h5 class="block-title">{esc(text(tactics.get("title"), f"{where}.tactics.title"))}</h5>'
        f'<div class="tactics-grid">{"".join(tactic_html)}</div></div>'
        f'<div class="points-panel"><div class="points-head"><h5>{esc(text(points.get("title"), f"{where}.points.title"))}</h5>'
        f'<span class="points-badge">{esc(text(points.get("badge"), f"{where}.points.badge"))}</span></div>'
        f'<div class="points-grid"><div><p class="points-subtitle">{esc(text(points.get("adjustments_title"), f"{where}.points.adjustments_title"))}</p>'
        f'<div class="delta-chips">{"".join(delta_items)}</div></div>'
        f'<div><p class="points-subtitle">{esc(text(points.get("meaning_title"), f"{where}.points.meaning_title"))}</p>'
        f'<p class="points-copy">{render_rich(points.get("meaning"), f"{where}.points.meaning")}</p></div></div></div>'
    ]
    if block.get("facts"):
        parts.append(render_fact_chips({"items": block["facts"]}, where + ".facts"))
    parts.append(render_links(block.get("sources"), where + ".sources"))
    parts.append("</article>")
    return "".join(parts)


def render_cards_wrapper(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    layout = block.get("layout", "single")
    if layout == "single":
        return render_blocks(items, where + ".items")
    expect(layout in {"two", "three"}, f"{where}.layout: unsupported {layout!r}")
    extra = render_tokens(block.get("classes", []), f"{where}.classes", {"theme-grid", "thread-grid", "feedback-grid", "mt-16"})
    return f'<div class="grid {layout}{extra}">' + render_blocks(items, where + ".items") + "</div>"


def render_top5(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    return '<div class="top5-grid">' + render_blocks(items, where + ".items") + "</div>"


def render_mmo_board(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    return '<div class="mmo-board">' + render_blocks(items, where + ".items") + "</div>"


def render_video_grid(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    cards = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        video_id = text(item.get("id"), f"{iw}.id")
        expect(bool(YOUTUBE_ID_RE.match(video_id)), f"{iw}.id: invalid YouTube ID")
        title = text(item.get("title"), f"{iw}.title")
        meta = render_rich(item.get("meta", ""), f"{iw}.meta")
        why = render_rich(item.get("why", ""), f"{iw}.why")
        thumb = youtube_thumbnail(video_id, item.get("thumbnail"), iw)
        cards.append(
            f'<article class="video-card"><div class="media-embed"><div class="media-frame">'
            f'<a class="media-play" href="https://www.youtube.com/watch?v={video_id}" data-media-embed="{video_id}" '
            f'target="_blank" rel="noopener noreferrer" aria-label="Play video: {esc(title)}">'
            f'<img src="{thumb}" alt="" loading="lazy" width="1280" height="720">'
            '<span class="media-play-icon" aria-hidden="true"></span></a></div>'
            f'<span class="media-meta">{meta}</span></div>'
            f'<div class="video-body"><span class="video-title">{esc(title)}</span><span class="video-why">{why}</span></div></article>'
        )
    return '<div class="video-grid">' + "".join(cards) + "</div>"


def render_threads_inline(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    rows = []
    for index, item in enumerate(items):
        iw = f"{where}.items[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        pill = render_status_label({"text": item.get("pill_text", ""), "tone": item.get("pill_tone", "community"), "style": "pill"}, f"{iw}.pill")
        rows.append(
            f'<div class="thread"><div><div class="thread-title">{render_rich(item.get("title"), f"{iw}.title")}</div>'
            f'<div class="thread-meta">{render_rich(item.get("meta"), f"{iw}.meta")}</div></div>{pill}</div>'
        )
    return "".join(rows)


def render_feedback_grid(block, where: str) -> str:
    columns = block.get("columns")
    expect(isinstance(columns, list) and columns, f"{where}.columns: expected non-empty list")
    ident = block.get("id")
    id_attr = f' id="{esc(ident)}"' if ident else ""
    parts = []
    for index, column in enumerate(columns):
        cw = f"{where}.columns[{index}]"
        expect(isinstance(column, dict), f"{cw}: expected object")
        parts.append(
            '<section class="feedback-col">'
            + render_subhead(column.get("subhead"), cw + ".subhead")
            + render_card(column.get("card"), cw + ".card")
            + "</section>"
        )
    return f'<div{id_attr} class="grid two feedback-grid">' + "".join(parts) + "</div>"


def render_summary(block, where: str) -> str:
    ident = text(block.get("id"), f"{where}.id")
    title = text(block.get("title"), f"{where}.title")
    parts = [f'<section id="{esc(ident)}" class="summary">', f"<h2>{esc(title)}</h2>"]
    tiles = block.get("tiles")
    expect(isinstance(tiles, list) and tiles, f"{where}.tiles: expected non-empty list")
    tile_layout = block.get("tile_layout", "direct")
    expect(tile_layout in {"direct", "top"}, f"{where}.tile_layout: unsupported {tile_layout!r}")
    tile_html = []
    for index, tile in enumerate(tiles):
        tw = f"{where}.tiles[{index}]"
        expect(isinstance(tile, dict), f"{tw}: expected object")
        status = tile.get("status")
        expect(status in {"live", "scheduled", "announced", "debate"}, f"{tw}.status: unsupported {status!r}")
        label = text(tile.get("label"), f"{tw}.label")
        tile_title = text(tile.get("title"), f"{tw}.title")
        body = render_rich(tile.get("text"), f"{tw}.text")
        photo_html = render_image(tile["image"], tw + ".image") if tile.get("image") else ""
        links = tile.get("links")
        extra = f'<div class="story-extra">{render_links(links, f"{tw}.links")}</div>' if links else ""
        toggle = render_story_toggle([])
        tile_html.append(
            f'<article class="tl-card story {status}"><div class="card-eyebrow">{render_label(label, f"card-kicker {status}")}</div>'
            f'{photo_html}<h3>{esc(tile_title)}</h3><p class="story-lede">{body}</p>{extra}{toggle}</article>'
        )
    parts.append('<div class="tl-grid">' + "".join(tile_html) + "</div>")
    if block.get("timeline"):
        parts.append(render_timeline(block["timeline"], where + ".timeline"))
    parts.append("</section>")
    return "".join(parts)


def render_timeline(block, where: str) -> str:
    label = text(block.get("label"), f"{where}.label")
    steps = block.get("steps")
    expect(isinstance(steps, list) and steps, f"{where}.steps: expected non-empty list")
    rows = []
    for index, step in enumerate(steps):
        sw = f"{where}.steps[{index}]"
        expect(isinstance(step, dict), f"{sw}: expected object")
        status = step.get("status", "done")
        expect(status in {"done", "next", "pending"}, f"{sw}.status: unsupported {status!r}")
        rows.append(
            f'<li class="tl-step {status}"><span class="tl-date">{esc(text(step.get("date"), f"{sw}.date"))}</span>'
            '<span class="tl-dot" aria-hidden="true"></span>'
            f'<span class="tl-event">{esc(text(step.get("event"), f"{sw}.event"))}</span>'
            f'<span class="tl-state">{esc(text(step.get("state"), f"{sw}.state"))}</span></li>'
        )
    return f'<div class="timeline" aria-label="{esc(label)}"><span class="timeline-label">{esc(label)}</span><ol class="timeline-track">{"".join(rows)}</ol></div>'


def render_deep_summary(block, where: str) -> str:
    ident = text(block.get("id"), f"{where}.id")
    title_id = text(block.get("title_id"), f"{where}.title_id")
    title = text(block.get("title"), f"{where}.title")
    intro = render_rich(block.get("intro"), f"{where}.intro")
    takeaways = block.get("takeaways")
    expect(isinstance(takeaways, list) and takeaways, f"{where}.takeaways: expected non-empty list")
    cards = []
    for index, item in enumerate(takeaways):
        iw = f"{where}.takeaways[{index}]"
        expect(isinstance(item, dict), f"{iw}: expected object")
        num = str(item.get("num", index + 1))
        tag = f'<span class="takeaway-tag">{esc(item["tag"])}</span>' if item.get("tag") else ""
        cards.append(
            f'<div class="takeaway"><div class="takeaway-num">{esc(num)}</div><div>{tag}'
            f'<h4>{esc(text(item.get("title"), f"{iw}.title"))}</h4>'
            f'<p>{render_rich(item.get("text"), f"{iw}.text")}</p></div></div>'
        )
    watch = render_watch_next(block["watch_next"], where + ".watch_next") if block.get("watch_next") else ""
    noun = "takeaway" if len(takeaways) == 1 else "takeaways"
    return (
        f'<details id="{esc(ident)}" class="deep-summary fold deep-fold">'
        f'<summary class="deep-summary-summary"><span class="summary-kicker">Analysis</span>'
        f'<span class="deep-title" id="{esc(title_id)}" role="heading" aria-level="3">{esc(title)}</span>'
        f'<span class="fold-hint">{len(takeaways)} {noun}</span>'
        f'<span class="fold-chevron" aria-hidden="true"></span></summary>'
        f'<div class="deep-summary-body"><p>{intro}</p>'
        f'<div class="takeaway-grid">{"".join(cards)}</div>{watch}</div></details>'
    )


def render_note(block, where: str) -> str:
    ident = text(block.get("id"), f"{where}.id")
    parts = [
        f'<details id="{esc(ident)}" class="note fold note-fold">'
        '<summary class="note-summary"><span class="note-title">Sources &amp; method</span>'
        '<span class="fold-hint">Reference</span>'
        '<span class="fold-chevron" aria-hidden="true"></span></summary>'
        '<div class="note-body">'
    ]
    paragraphs = block.get("paragraphs")
    expect(isinstance(paragraphs, list) and paragraphs, f"{where}.paragraphs: expected non-empty list")
    parts.append("<br><br>".join(render_rich(item, f"{where}.paragraphs[{i}]") for i, item in enumerate(paragraphs)))
    sources_list = block.get("sources_list")
    if sources_list:
        expect(isinstance(sources_list, list), f"{where}.sources_list: expected list")
        rows = "".join(f"<li>{render_rich(item, f'{where}.sources_list[{i}]')}</li>" for i, item in enumerate(sources_list))
        parts.append(f'<ul class="sources-list">{rows}</ul>')
    parts.append("</div></details>")
    return "".join(parts)


def render_update_banner(block, where: str) -> str:
    text(block.get("strong"), f"{where}.strong")
    render_rich(block.get("text", ""), f"{where}.text")
    return ""


def render_blocks(blocks, where: str) -> str:
    expect(isinstance(blocks, list), f"{where}: expected list of blocks")
    rendered = []
    for index, block in enumerate(blocks):
        bw = f"{where}[{index}]"
        expect(isinstance(block, dict), f"{bw}: expected object")
        rendered.append(render_block(block, bw))
    return "\n".join(part for part in rendered if part)


def render_block(block, where: str) -> str:
    kind = block.get("type")
    expected = {
        "summary": render_summary,
        "update_banner": render_update_banner,
        "section": render_section,
        "section_head": render_section_head,
        "stats_head": render_stats_head,
        "subhead": render_subhead,
        "paragraph": render_paragraph,
        "tile_list": render_tile_list,
        "bullets": render_bullets,
        "fact_chips": render_fact_chips,
        "impact_row": render_impact_row,
        "delta_strip": render_delta_strip,
        "delta_chips": render_delta_chips,
        "source_row": lambda b, w: render_links(b.get("links"), f"{w}.links"),
        "source_line": render_source_line,
        "quote": lambda b, w: f'<p class="callout-quote">{render_rich(b.get("text"), f"{w}.text")}</p>',
        "media": render_media,
        "image": render_image,
        "table": render_table,
        "watch_next": render_watch_next,
        "meta_board": render_meta_board,
        "bar_chart": render_bar_chart,
        "class_stack": render_class_stack,
        "raid_chart": render_raid_chart,
        "chart_grid": render_chart_grid,
        "chart_card": render_chart_card,
        "stat_grid": render_stat_grid,
        "kpi_grid": render_kpi_grid,
        "cards": render_cards_wrapper,
        "card": render_card,
        "thread_card": render_thread_card,
        "game_card": render_game_card,
        "mmo_board": render_mmo_board,
        "mmo_desk": render_mmo_desk,
        "top5": render_top5,
        "playbook_stack": render_playbook_stack,
        "playbook_card": render_playbook_card,
        "video_grid": render_video_grid,
        "threads_inline": render_threads_inline,
        "feedback_grid": render_feedback_grid,
        "timeline": render_timeline,
        "deep_summary": render_deep_summary,
        "note": render_note,
    }
    expect(kind in expected, f"{where}.type: unsupported block type {kind!r}")
    return expected[kind](block, where)


def render_section(block, where: str) -> str:
    ident = text(block.get("id"), f"{where}.id")
    variant = block.get("variant")
    class_name = ""
    if variant:
        variants = {"competitive": "competitive-section", "digest": "digest-part", "stats": "stats-section"}
        expect(variant in variants, f"{where}.variant: unsupported {variant!r}")
        class_name = f' class="{variants[variant]}"'
    aria = block.get("aria_labelledby")
    aria_attr = f' aria-labelledby="{esc(aria)}"' if aria else ""
    blocks = block.get("blocks")
    expect(isinstance(blocks, list) and blocks, f"{where}.blocks: expected non-empty list")
    first = blocks[0]
    if isinstance(first, dict) and first.get("type") == "section_head" and "game-head" != first.get("variant"):
        open_attr = "" if ident in DEFAULT_COLLAPSED_SECTIONS else " open"
        preview = render_section_preview(blocks[1:], where + ".preview")
        body = render_blocks(blocks[1:], where + ".blocks")
        return (
            f'<section id="{esc(ident)}"{class_name}{aria_attr}>\n'
            f'<details class="section-fold fold"{open_attr}>'
            f'<summary class="section-summary">{render_section_head(first, where + ".blocks[0]")}{preview}'
            f'<span class="fold-chevron" aria-hidden="true"></span></summary>'
            f'<div class="section-body">{body}</div></details></section>'
        )
    return f'<section id="{esc(ident)}"{class_name}{aria_attr}>\n' + render_blocks(blocks, where + ".blocks") + "\n</section>"


def render_chart_grid(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    return '<div class="chart-grid">' + render_blocks(items, where + ".items") + "</div>"


def render_playbook_stack(block, where: str) -> str:
    items = block.get("items")
    expect(isinstance(items, list) and items, f"{where}.items: expected non-empty list")
    return '<div class="playbook-stack">' + render_blocks(items, where + ".items") + "</div>"


def render_report(report: str, data: dict) -> str:
    expect(isinstance(data, dict), f"{report}: top-level JSON must be an object")
    expect(data.get("report") == report, f"{report}: report field must be {report!r}")
    blocks = data.get("content")
    return render_blocks(blocks, "content")
