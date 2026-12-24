#!/usr/bin/env python3
import json
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "data" / "bosses.js"
SITE = "https://wowforeverprogress.com"
RAIDS_URL = SITE + "/en/raids"
LOCAL_RENDERS = ROOT / "assets" / "bosses"
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
QUALITY_BY_COLOR = {
    "#a335ee": "Epic",
    "#0070dd": "Rare",
    "#1eff00": "Uncommon",
    "#ff8000": "Legendary",
    "#9d9d9d": "Common",
}


class Node:
    def __init__(self, tag="", attrs=None, parent=None, text=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.children = []
        self.text = text

    def all_text(self):
        if self.tag == "#text":
            return self.text or ""
        return "".join(child.all_text() for child in self.children)

    def classes(self):
        return self.attrs.get("class", "").split()


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.current = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in VOID_TAGS:
            self.current = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)

    def handle_endtag(self, tag):
        node = self.current
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.current = node.parent

    def handle_data(self, data):
        if data:
            self.current.children.append(Node("#text", parent=self.current, text=data))


def parse_html(markup):
    builder = TreeBuilder()
    builder.feed(markup)
    return builder.root


def walk(node):
    yield node
    for child in node.children:
        yield from walk(child)


def find_all(node, predicate):
    return [item for item in walk(node) if predicate(item)]


def find_one(node, predicate):
    for item in walk(node):
        if predicate(item):
            return item
    return None


def norm(text):
    return " ".join(text.split())


def by_class(node, class_name):
    return find_all(node, lambda item: class_name in item.classes())


def child_elements(node):
    return [child for child in node.children if child.tag != "#text"]


def extract_b_label_pairs(container):
    pairs = []
    for child in child_elements(container):
        b = find_one(child, lambda item: item.tag == "b")
        span = find_one(child, lambda item: item.tag == "span")
        if b and span:
            pairs.append({"label": norm(span.all_text()), "value": norm(b.all_text())})
    return pairs


def table_rows(table_node):
    rows = []
    for tr in find_all(table_node, lambda item: item.tag == "tr"):
        cells = [cell for cell in tr.children if cell.tag in ("td", "th")]
        if cells:
            rows.append(cells)
    return rows


def absolute_url(href):
    if not href:
        return None
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return SITE + href


def slug_from_href(href, prefix):
    if not href or not href.startswith(prefix):
        return None
    return href[len(prefix):].strip("/").split("/")[0] or None


def fetch(url, attempts=3):
    request = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; PexegoUvaNewsDigest/1.0)",
    })
    last_error = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as error:  # noqa: BLE001 - retry any network failure
            last_error = error
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_error}")


def fetch_bytes(url, attempts=3):
    request = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; PexegoUvaNewsDigest/1.0)",
    })
    last_error = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return response.read()
        except Exception as error:  # noqa: BLE001 - retry any network failure
            last_error = error
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to download {url}: {last_error}")


def download_render(url, local_name):
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.(?:png|jpe?g|webp)", local_name, re.I):
        return None
    LOCAL_RENDERS.mkdir(parents=True, exist_ok=True)
    destination = LOCAL_RENDERS / local_name
    try:
        data = fetch_bytes(url)
    except RuntimeError:
        return None
    if not data:
        return None
    destination.write_bytes(data)
    return f"assets/bosses/{local_name}"


def discover_boss_paths(raids_html):
    root = parse_html(raids_html)
    paths = []
    seen = set()
    for anchor in find_all(root, lambda item: item.tag == "a"):
        href = anchor.attrs.get("href", "")
        match = re.fullmatch(r"/en/raids/([^/]+)/([^/]+)", href)
        if not match:
            continue
        raid_slug, boss_slug = match.groups()
        if raid_slug in {"release-dates", "preparation", "onyxia-attunement"}:
            continue
        if href in seen:
            continue
        seen.add(href)
        paths.append((raid_slug, boss_slug))
    return paths


def parse_firsts(section):
    firsts = []
    container = find_one(section, lambda item: "t2-bmadlar" in item.classes())
    if not container:
        return firsts
    for item in child_elements(container):
        label_node = find_one(item, lambda node: "t2-bmad__ad" in node.classes())
        guild_node = find_one(item, lambda node: "t2-bmad__guild" in node.classes())
        alt_node = find_one(item, lambda node: "t2-bmad__alt" in node.classes())
        if not label_node:
            continue
        guild = guild_node is not None and guild_node.tag == "a"
        href = guild_node.attrs.get("href") if guild else None
        firsts.append({
            "label": norm(label_node.all_text()),
            "guild": norm(guild_node.all_text()) if guild else None,
            "guildSlug": slug_from_href(href, "/en/g/"),
            "guildUrl": absolute_url(href) if guild else None,
            "detail": norm(alt_node.all_text()) if alt_node else "",
            "pending": not guild,
        })
    return firsts


def parse_first_kills(section):
    kills = []
    table = find_one(section, lambda item: "t2-bkesen" in item.classes())
    if not table:
        return kills
    rows = table_rows(find_one(table, lambda item: item.tag == "table"))
    for cells in rows[1:11]:
        if len(cells) < 6:
            continue
        rank_text = norm(cells[0].all_text())
        if not rank_text.isdigit():
            continue
        guild_anchor = find_one(cells[1], lambda item: item.tag == "a")
        region_node = find_one(cells[1], lambda item: item.tag == "small")
        guild_href = guild_anchor.attrs.get("href") if guild_anchor else None
        log_anchor = find_one(cells[5], lambda item: item.tag == "a")
        kills.append({
            "rank": int(rank_text),
            "guild": norm(guild_anchor.all_text()) if guild_anchor else norm(cells[1].all_text()),
            "guildSlug": slug_from_href(guild_href, "/en/g/"),
            "guildUrl": absolute_url(guild_href),
            "region": norm(region_node.all_text()) if region_node else "",
            "date": norm(cells[2].all_text()),
            "pull": norm(cells[3].all_text()),
            "length": norm(cells[4].all_text()),
            "log": log_anchor.attrs.get("href") if log_anchor else None,
        })
    return kills


def parse_loot(section):
    loot = []
    note = None
    table = find_one(section, lambda item: item.tag == "table")
    if not table:
        note_box = find_one(section, lambda item: "t2-bbos" in item.classes())
        if note_box:
            title = find_one(note_box, lambda item: item.tag == "b")
            body = find_one(note_box, lambda item: item.tag == "span")
            parts = [norm(node.all_text()) for node in (title, body) if node]
            note = " ".join(parts) or norm(note_box.all_text())
        return loot, note
    rows = table_rows(table)
    for cells in rows[1:]:
        if len(cells) < 2:
            continue
        anchor = find_one(cells[0], lambda item: item.tag == "a")
        image = find_one(cells[0], lambda item: item.tag == "img")
        name_span = find_one(cells[0], lambda item: item.tag == "span")
        name = norm((name_span or anchor or cells[0]).all_text())
        if not name:
            continue
        href = anchor.attrs.get("href") if anchor else None
        style = anchor.attrs.get("style", "") if anchor else ""
        color_match = re.search(r"color\s*:\s*(#[0-9a-fA-F]{3,8})", style)
        color = color_match.group(1).lower() if color_match else None
        loot.append({
            "name": name,
            "url": absolute_url(href),
            "itemSlug": href.rsplit("/", 1)[-1] if href else None,
            "icon": image.attrs.get("src") if image else None,
            "slot": norm(cells[1].all_text()),
            "color": color,
            "quality": QUALITY_BY_COLOR.get(color) if color else None,
        })
    return loot, note


def parse_spec_table(rows, has_rank):
    specs = []
    for cells in rows[1:]:
        values = [norm(cell.all_text()) for cell in cells]
        if has_rank:
            if len(values) < 5:
                continue
            specs.append({
                "rank": values[0],
                "spec": values[1],
                "players": values[2],
                "median": values[3],
                "p75": values[4],
            })
        else:
            if len(values) < 4:
                continue
            specs.append({
                "spec": values[0],
                "players": values[1],
                "median": values[2],
                "p75": values[3],
            })
    return specs


def parse_intelligence(section):
    if not section:
        return None
    kicker = find_one(section, lambda item: "t2-kicker" in item.classes())
    kills_match = re.search(r"([\d,.]+)\s+kills", norm(kicker.all_text())) if kicker else None
    stats_node = find_one(section, lambda item: "t2-bi__statlar" in item.classes())
    stats = extract_b_label_pairs(stats_node) if stats_node else []
    first_seen = None
    for note in by_class(section, "t2-bi__not"):
        match = re.search(r"First kill seen in logs\s*:\s*([^.]+)\.", norm(note.all_text()))
        if match:
            first_seen = match.group(1).strip()
            break
    dps, healing, deaths = [], [], []
    for table in by_class(section, "t2-raidtablo"):
        rows = table_rows(find_one(table, lambda item: item.tag == "table"))
        if not rows:
            continue
        headers = [norm(cell.all_text()) for cell in rows[0]]
        header_text = " | ".join(headers)
        if "Damage (DPS)" in header_text:
            dps = parse_spec_table(rows, has_rank=True)
        elif "Healing (HPS)" in header_text:
            healing = parse_spec_table(rows, has_rank=False)
        elif "Killing blow" in header_text:
            for cells in rows[1:]:
                values = [norm(cell.all_text()) for cell in cells]
                if len(values) >= 3:
                    deaths.append({
                        "ability": values[0],
                        "deaths": values[1],
                        "killsWithIt": values[2],
                    })
    return {
        "kills": kills_match.group(1) if kills_match else None,
        "stats": stats,
        "firstKillSeen": first_seen,
        "deaths": deaths,
        "dps": dps,
        "healing": healing,
    }


def parse_boss(markup, url, raid_slug, boss_slug):
    root = parse_html(markup)
    main = find_one(root, lambda item: item.tag == "main") or root
    h1 = find_one(main, lambda item: item.tag == "h1")
    name = norm(h1.all_text()) if h1 else boss_slug.replace("-", " ").title()
    kicker = find_one(main, lambda item: "t2-kicker" in item.classes())
    kicker_text = norm(kicker.all_text()) if kicker else ""
    order_match = re.search(r"Boss\s+(\d+)\s*/\s*(\d+)", kicker_text)
    players_match = re.search(r"(\d+)\s+players?", kicker_text)
    raid_anchor = find_one(main, lambda item: item.tag == "a" and item.attrs.get("href") == f"/en/raids/{raid_slug}")
    raid_name = norm(raid_anchor.all_text()) if raid_anchor else kicker_text.split("·")[0].strip()

    summary_node = find_one(main, lambda item: "t2-ozet" in item.classes())
    summary = norm(summary_node.all_text()) if summary_node else ""

    hero_stats = find_one(main, lambda item: "t2-bhero__statlar" in item.classes())
    stats = extract_b_label_pairs(hero_stats) if hero_stats else []
    firsts = parse_firsts(main)
    first_kills = parse_first_kills(main)

    loot_section = find_one(main, lambda item: item.attrs.get("id") == "loot")
    loot, loot_note = parse_loot(loot_section) if loot_section else ([], None)
    intel_section = find_one(main, lambda item: item.attrs.get("id") == "istihbarat")
    intelligence = parse_intelligence(intel_section)

    render = None
    render_node = find_one(main, lambda item: "t2-bhero__figur" in item.classes())
    if render_node:
        src = render_node.attrs.get("src") or ""
        local_name = src.split("?", 1)[0].rsplit("/", 1)[-1]
        if local_name and (LOCAL_RENDERS / local_name).exists():
            render = f"assets/bosses/{local_name}"
        elif src:
            remote_url = absolute_url(src)
            render = download_render(remote_url, local_name) or remote_url

    return {
        "id": boss_slug,
        "name": name,
        "raid": raid_name,
        "raidSlug": raid_slug,
        "bossOrder": int(order_match.group(1)) if order_match else None,
        "bossCount": int(order_match.group(2)) if order_match else None,
        "players": int(players_match.group(1)) if players_match else None,
        "url": url,
        "render": render,
        "summary": summary,
        "stats": stats,
        "firsts": firsts,
        "firstKills": first_kills,
        "loot": loot,
        "lootNote": loot_note,
        "intelligence": intelligence,
    }


def main():
    raids_html = fetch(RAIDS_URL)
    paths = discover_boss_paths(raids_html)
    if not paths:
        raise SystemExit("No boss pages discovered on the raids page.")

    def build_path(entry):
        raid_slug, boss_slug = entry
        url = f"{SITE}/en/raids/{raid_slug}/{boss_slug}"
        return parse_boss(fetch(url), url, raid_slug, boss_slug)

    with ThreadPoolExecutor(max_workers=6) as pool:
        bosses = list(pool.map(build_path, sorted(paths, key=lambda item: (item[0], item[1]))))

    order = {"barrow-deeps": 0, "hyjal-summit": 1, "onyxias-lair": 2}
    bosses.sort(key=lambda item: (
        order.get(item["raidSlug"], 99),
        item["bossOrder"] if item["bossOrder"] is not None else 99,
        item["name"],
    ))

    payload = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": RAIDS_URL,
        "bosses": {boss["id"]: boss for boss in bosses},
    }
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    OUT_FILE.write_text("window.WOW_BOSS_DETAILS = " + serialized + ";\n", encoding="utf-8")
    print(f"Wrote {len(bosses)} bosses to {OUT_FILE.relative_to(ROOT)} ({len(serialized):,} bytes)")


if __name__ == "__main__":
    main()
