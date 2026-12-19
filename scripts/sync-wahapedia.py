#!/usr/bin/env python3
import csv
import html
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render  # noqa: E402

WH40K_BASE = "https://wahapedia.ru/wh40k11ed/"
AOS_BASE = "https://wahapedia.ru/aos4/"
ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "data" / "wahapedia.js"
CONTENT_FILE = ROOT / "content" / "games-workshop.json"

UNITS_40K = [
    ("Beastboss on Squigosaur", "ORK"),
    ("Mozrog Skragbad", "ORK"),
    ("Ghazghkull Thraka", "ORK"),
    ("Warboss", "ORK"),
    ("Warboss In Mega Armour", "ORK"),
    ("Big Mek", "ORK"),
    ("Big Mek In Mega Armour", "ORK"),
    ("Big Mek With Shokk Attack Gun", "ORK"),
    ("Battlewagon", "ORK"),
    ("Gunwagon", "ORK"),
    ("Kill Rig", "ORK"),
    ("Tankbustas", "ORK"),
    ("Boyz", "ORK"),
    ("Beast Snagga Boyz", "ORK"),
    ("Squighog Boyz", "ORK"),
    ("Breaka Boyz", "ORK"),
    ("Gretchin", "ORK"),
    ("Stormboyz", "ORK"),
    ("Deffkoptas", "ORK"),
    ("Trukk", "ORK"),
    ("Flash Gitz", "ORK"),
    ("Painboy", "ORK"),
    ("Meganobz", "ORK"),
    ("Nazdreg", "ORK"),
    ("Wazdakka Gutsmek", "ORK"),
    ("Wazbom Blastajet", "ORK"),
    ("Boss Snikrot", "ORK"),
    ("Kommandos", "ORK"),
    ("High Marshal Helbrecht", "SM"),
    ("Chaplain Grimaldus", "SM"),
    ("Castellan", "SM"),
    ("Judiciar", "SM"),
    ("Crusader Squad", "SM"),
    ("Scout Squad", "SM"),
    ("Incursor Squad", "SM"),
    ("Assault Intercessors With Jump Packs", "SM"),
    ("Sword Brethren Squad", "SM"),
    ("Eradicator Squad with Melta Rifles", "SM"),
    ("Gladiator Valiant", "SM"),
    ("Land Raider", "SM"),
    ("Repulsor Executioner", "SM"),
    ("Invader ATVs", "SM"),
    ("Storm Speeder Thunderstrike", "SM"),
    ("Impulsor", "SM"),
    ("Company Heroes", "SM"),
    ("Techmarine", "SM"),
    ("Emperor’s Champion", "SM"),
    ("Crusade Ancient", "SM"),
    ("Apothecary", "SM"),
    ("Callidus Assassin", "SM"),
]

UNIT_ALIASES = {
    "mozrog": "Mozrog Skragbad",
    "ghazghkull": "Ghazghkull Thraka",
    "boyz": "Boyz",
    "beast snagga boyz": "Beast Snagga Boyz",
    "kill rigs": "Kill Rig",
    "trukks": "Trukk",
    "tankbusta": "Tankbustas",
    "wazdakka": "Wazdakka Gutsmek",
    "wazbom blastajets": "Wazbom Blastajet",
    "snikrot": "Boss Snikrot",
    "helbrecht": "High Marshal Helbrecht",
    "grimaldus": "Chaplain Grimaldus",
    "crusader squads": "Crusader Squad",
    "scouts": "Scout Squad",
    "scout squads": "Scout Squad",
    "incursors": "Incursor Squad",
    "sword brethren": "Sword Brethren Squad",
    "eradicator squad": "Eradicator Squad with Melta Rifles",
    "melta eradicators": "Eradicator Squad with Melta Rifles",
    "eradicators": "Eradicator Squad with Melta Rifles",
    "melta eradicator squads": "Eradicator Squad with Melta Rifles",
    "gladiator valiants": "Gladiator Valiant",
    "invader atv": "Invader ATVs",
    "assault intercessors w/ jump packs": "Assault Intercessors With Jump Packs",
    "storm speeder thunderstrikes": "Storm Speeder Thunderstrike",
    "impulsors": "Impulsor",
    "emperor's champion": "Emperor’s Champion",
    "the emperor's champion": "Emperor’s Champion",
    "crusade ancients": "Crusade Ancient",
    "callidus": "Callidus Assassin",
}

RULE_GROUPS = [
    {
        "source": "detachments",
        "name": "Da Big Hunt",
        "kind": "Detachment",
        "terms": ["Da Big Hunt"],
    },
    {
        "source": "detachments",
        "name": "Bully Boyz",
        "kind": "Detachment",
        "terms": ["Bully Boyz"],
    },
    {
        "source": "detachments",
        "name": "Blitz Brigade",
        "kind": "Detachment",
        "terms": ["Blitz Brigade"],
    },
    {
        "source": "detachments",
        "name": "Wreckas",
        "kind": "Detachment",
        "terms": ["Wreckas"],
    },
    {
        "source": "detachments",
        "name": "Shoota Boyz",
        "kind": "Detachment",
        "terms": ["Shoota Boyz"],
    },
    {
        "source": "detachments",
        "name": "Vow-sworn Crusaders",
        "kind": "Detachment",
        "terms": ["Vow-sworn Crusaders"],
    },
    {
        "source": "detachments",
        "name": "Fist of the God-Emperor",
        "kind": "Detachment",
        "terms": ["Fist of the God-Emperor"],
    },
    {
        "source": "detachments",
        "name": "Assault Brethren",
        "kind": "Detachment",
        "terms": ["Assault Brethren"],
    },
    {
        "source": "detachment_abilities",
        "name": "Wreckin’ and Lootin’",
        "kind": "Detachment ability",
        "title": "Wreckin’ & Lootin’",
        "terms": ["Wreckin' & Lootin'", "Wreckin’ & Lootin’", "Wreckin' and Lootin'", "Wreckin’ and Lootin’"],
    },
    {
        "source": "detachment_abilities",
        "name": "Templar Vows",
        "kind": "Detachment ability",
        "title": "Templar Vows",
        "terms": [
            "Templar Vows",
            "Uphold the Honour of the Emperor",
            "Uphold the Honour",
            "Accept Any Challenge",
            "Abhor the Witch",
        ],
    },
    {
        "source": "enhancements",
        "name": "Targetin' Gizmos",
        "kind": "Enhancement",
        "terms": ["Targetin' Gizmos"],
    },
    {
        "source": "enhancements",
        "name": "Kaptin's Hat",
        "kind": "Enhancement",
        "terms": ["Kaptin's Hat"],
    },
    {
        "source": "enhancements",
        "name": "Supa-snazz Dakka",
        "kind": "Enhancement",
        "terms": ["Supa-snazz Dakka"],
    },
    {
        "source": "enhancements",
        "name": "Supa-glowy Fing",
        "kind": "Enhancement",
        "terms": ["Supa-glowy Fing"],
    },
    {
        "source": "enhancements",
        "name": "Righteous Fervour",
        "kind": "Enhancement",
        "terms": ["Righteous Fervour"],
    },
    {
        "source": "enhancements",
        "name": "Oathbound Exemplar",
        "kind": "Enhancement",
        "terms": ["Oathbound Exemplar"],
    },
    {
        "source": "stratagems",
        "name": "GROT SHIELDS",
        "kind": "Stratagem",
        "title": "Grot Shields",
        "terms": ["Grot Shields"],
    },
    {
        "source": "stratagems",
        "name": "GUN-CRAZY SHOW-OFFS",
        "kind": "Stratagem",
        "title": "Gun-crazy Show-offs",
        "terms": ["Gun-crazy Show-offs"],
    },
    {
        "source": "stratagems",
        "name": "AVOWED DESTRUCTION",
        "kind": "Stratagem",
        "title": "Avowed Destruction",
        "terms": ["Avowed Destruction"],
    },
    {
        "source": "stratagems",
        "name": "ANGELS DEFIANT",
        "kind": "Stratagem",
        "title": "Angels Defiant",
        "terms": ["Angels Defiant"],
    },
    {
        "source": "stratagems",
        "name": "DOCTRINAL FLEXIBILITY",
        "kind": "Stratagem",
        "title": "Doctrinal Flexibility",
        "terms": ["Doctrinal Flexibility"],
    },
    {
        "source": "stratagems",
        "name": "FOR THE EMPEROR'S HONOUR!",
        "kind": "Stratagem",
        "title": "For the Emperor's Honour!",
        "terms": ["For the Emperor's Honour", "For the Emperor's Honour!"],
    },
    {
        "source": "stratagems",
        "name": "DREAD CRUSADERS",
        "kind": "Stratagem",
        "title": "Dread Crusaders",
        "terms": ["Dread Crusaders"],
    },
    {
        "source": "stratagems",
        "name": "DEVOUT PUSH",
        "kind": "Stratagem",
        "title": "Devout Push",
        "terms": ["Devout Push"],
    },
    {
        "source": "stratagems",
        "name": "SPOOR OF THE UNHOLY",
        "kind": "Stratagem",
        "title": "Spoor of the Unholy",
        "terms": ["Spoor of the Unholy"],
    },
    {
        "source": "stratagems",
        "name": "GRAB IT",
        "kind": "Stratagem",
        "title": "Grab It!",
        "terms": ["Grab It!", "Grab It"],
    },
]

AOS_FACTIONS = [
    "Sylvaneth",
    "Disciples of Tzeentch",
    "Kharadron Overlords",
    "Idoneth Deepkin",
    "Blades of Khorne",
    "Ossiarch Bonereapers",
    "Gloomspite Gitz",
    "Stormcast Eternals",
    "Flesh-eater Courts",
    "Hedonites of Slaanesh",
    "Sons of Behemat",
    "Nighthaunt",
    "Lumineth Realm-lords",
]


def extract_unit_chip_labels():
    if not CONTENT_FILE.exists():
        return []
    data = json.loads(CONTENT_FILE.read_text(encoding="utf-8"))
    markup = render.render_report("games-workshop", data)
    labels = []
    for raw in re.findall(r'<span class="unit-chip[^"]*"[^>]*>(.*?)</span>', markup, re.S):
        text = re.sub(r"<[^>]+>", "", raw)
        text = " ".join(html.unescape(text).split())
        if text and text not in labels:
            labels.append(text)
    return labels


def clean_chip_label(label):
    text = re.sub(r"^\s*(?:\d+\s*[x×]\s*)*\d*\s*", "", label or "")
    return " ".join(text.split())


def fetch_csv(base, filename):
    request = urllib.request.Request(
        base + filename,
        headers={"User-Agent": "PexegoUvaNewsDigest/1.0 (+https://github.com/PexegoUva/pexegouva-news-digest)"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        text = response.read().decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text), delimiter="|"))


def slugify(value):
    value = value.lower().replace("’", "'").replace("&", "and")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def normalize(value):
    value = html.unescape(value or "").replace("’", "'").replace("–", "-").replace("—", "-")
    value = re.sub(r"[^a-z0-9]+", " ", value.lower())
    return value.strip()


def html_to_text(value):
    value = value or ""
    value = re.sub(r"(?i)<br\s*/?>", "\n", value)
    value = re.sub(r"(?i)</(p|div|li|ul|ol)>", "\n", value)
    value = re.sub(r"(?i)<li[^>]*>", "• ", value)
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in value.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)


def human_cost_header(value):
    value = re.sub(r"(?i)^YOUR\s+", "", value or "")
    value = re.sub(r"(?i)\s+COSTS?$", "", value)
    value = value.strip().lower()
    if value == "unit":
        return "Unit cost"
    return value.capitalize() + " cost"


def build_unit(row, faction_name, models, costs, abilities):
    ds_id = row["id"]
    model_rows = [m for m in models if m["datasheet_id"] == ds_id]
    first_model = model_rows[0] if model_rows else {}
    stats = {
        "M": first_model.get("M", ""),
        "T": first_model.get("T", ""),
        "Sv": first_model.get("Sv", ""),
        "W": first_model.get("W", ""),
        "Ld": first_model.get("Ld", ""),
        "OC": first_model.get("OC", ""),
    }
    cost_items = []
    header = ""
    for item in costs:
        if item["datasheet_id"] != ds_id:
            continue
        description = item.get("description", "").strip()
        cost = item.get("cost", "").strip()
        if not cost:
            if description:
                header = human_cost_header(description)
            continue
        label = description
        if header:
            label = f"{header} · {description}"
        cost_items.append({"label": label, "value": cost})
    ability_items = []
    named = [a for a in abilities if a["datasheet_id"] == ds_id and a.get("name")]
    preferred = [a for a in named if a.get("type") != "Core"] or named
    for item in preferred[:4]:
        text = html_to_text(item.get("description"))
        if text:
            ability_items.append({"name": html.unescape(item["name"]), "text": text})
    return {
        "name": html.unescape(row["name"]),
        "faction": faction_name,
        "role": row.get("role", ""),
        "stats": stats,
        "profiles": len(model_rows),
        "costs": cost_items[:6],
        "abilities": ability_items,
        "link": row.get("link", ""),
    }


def build_rule(spec, source_rows, lookups, factions, detachments_by_id, detachment_abilities):
    row = None
    source = spec["source"]
    table = {
        "detachments": "Detachments",
        "detachment_abilities": "Detachment_abilities",
        "enhancements": "Enhancements",
        "stratagems": "Stratagems",
    }[source]
    for candidate in source_rows[table]:
        if normalize(candidate.get("name")) == normalize(spec["name"]):
            row = candidate
            break
    if row is None:
        raise RuntimeError(f"Missing Wahapedia entry: {spec['source']} / {spec['name']}")
    faction = factions.get(row.get("faction_id", ""), {"name": row.get("faction_id", ""), "link": ""})
    sections = []
    meta = [faction["name"]]
    if source == "detachments":
        meta.extend([f"{row.get('dp', '')} DP" if row.get("dp") else "", row.get("force_disposition", "")])
        related = [a for a in detachment_abilities if a.get("detachment_id") == row.get("id")]
        for ability in related:
            sections.append({"label": html.unescape(ability.get("name") or ""), "text": html_to_text(ability.get("description"))})
    elif source == "detachment_abilities":
        detachment = detachments_by_id.get(row.get("detachment_id"), {})
        if row.get("detachment"):
            meta.append(f"{row['detachment']} detachment")
        text = html_to_text(row.get("description"))
        if text:
            sections.append({"label": "", "text": text})
    elif source == "enhancements":
        if row.get("cost"):
            meta.append(f"{row['cost']} pts")
        if row.get("detachment"):
            meta.append(f"{row['detachment']} detachment")
        text = html_to_text(row.get("description"))
        if text:
            sections.append({"label": "", "text": text})
    elif source == "stratagems":
        if row.get("cp_cost"):
            meta.append(f"{row['cp_cost']} CP")
        if row.get("detachment"):
            meta.append(f"{row['detachment']} detachment")
        phase = " · ".join(x for x in [row.get("turn", ""), row.get("phase", "")] if x)
        if phase:
            meta.append(phase)
        text = html_to_text(row.get("description"))
        if text:
            sections.append({"label": "", "text": text})
    meta = [item for item in meta if item]
    return {
        "name": spec.get("title") or html.unescape(spec["name"]),
        "kind": spec["kind"],
        "faction": faction["name"],
        "meta": meta,
        "sections": [section for section in sections if section["text"]],
        "link": faction.get("link", ""),
    }


def build_wh40k():
    print("Fetching Warhammer 40,000 data…", file=sys.stderr)
    files = [
        "Last_update",
        "Factions",
        "Datasheets",
        "Datasheets_models",
        "Datasheets_abilities",
        "Datasheets_models_cost",
        "Detachments",
        "Detachment_abilities",
        "Enhancements",
        "Stratagems",
    ]
    rows = {name: fetch_csv(WH40K_BASE, f"{name}.csv") for name in files}
    factions = {row["id"]: {"name": row["name"], "link": row["link"]} for row in rows["Factions"]}
    detachments_by_id = {row["id"]: row for row in rows["Detachments"]}
    datasheets = rows["Datasheets"]
    units = {}
    unit_aliases = {}
    for name, faction_id in UNITS_40K:
        matches = [
            row
            for row in datasheets
            if normalize(row["name"]) == normalize(name) and row.get("faction_id") == faction_id
        ]
        if not matches:
            matches = [row for row in datasheets if normalize(row["name"]) == normalize(name)]
        if not matches:
            raise RuntimeError(f"Missing Wahapedia datasheet: {name}")
        row = matches[0]
        key = slugify(row["name"])
        faction = factions.get(row.get("faction_id", ""), {"name": row.get("faction_id", ""), "link": ""})
        units[key] = build_unit(
            row,
            faction["name"],
            rows["Datasheets_models"],
            rows["Datasheets_models_cost"],
            rows["Datasheets_abilities"],
        )
        unit_aliases[normalize(row["name"])] = key
    for alias, target in UNIT_ALIASES.items():
        matches = [
            row
            for row in datasheets
            if normalize(row["name"]) == normalize(target)
        ]
        if matches:
            unit_aliases[normalize(alias)] = slugify(matches[0]["name"])

    chip_labels = extract_unit_chip_labels()
    ork_sm_datasheets = [row for row in datasheets if row.get("faction_id") in ("ORK", "SM")]
    by_norm_name = {}
    for row in ork_sm_datasheets:
        by_norm_name.setdefault(normalize(row["name"]), []).append(row)
    for label in chip_labels:
        term = clean_chip_label(label)
        norm_term = normalize(term)
        if not norm_term:
            continue
        matches = by_norm_name.get(norm_term, [])
        if len(matches) != 1:
            continue
        row = matches[0]
        key = slugify(row["name"])
        if key not in units:
            faction = factions.get(row.get("faction_id", ""), {"name": row.get("faction_id", ""), "link": ""})
            units[key] = build_unit(
                row,
                faction["name"],
                rows["Datasheets_models"],
                rows["Datasheets_models_cost"],
                rows["Datasheets_abilities"],
            )
        unit_aliases[norm_term] = key
        unit_aliases[normalize(row["name"])] = key

    rules = {}
    rule_terms = {}
    for spec in RULE_GROUPS:
        title = spec.get("title") or html.unescape(spec["name"])
        key = slugify(title)
        if key not in rules:
            rules[key] = build_rule(
                spec,
                rows,
                {},
                factions,
                detachments_by_id,
                rows["Detachment_abilities"],
            )
        for term in spec["terms"]:
            rule_terms[term] = key

    detachments = [row for row in rows["Detachments"] if row.get("faction_id") in ("ORK", "SM")]
    for label in chip_labels:
        norm_label = normalize(label)
        if not norm_label:
            continue
        for row in detachments:
            norm_name = normalize(row["name"])
            if f" {norm_name} " not in f" {norm_label} ":
                continue
            key = slugify(row["name"])
            if key not in rules:
                rules[key] = build_rule(
                    {"source": "detachments", "name": row["name"], "kind": "Detachment", "terms": [row["name"]]},
                    rows,
                    {},
                    factions,
                    detachments_by_id,
                    rows["Detachment_abilities"],
                )
            rule_terms[row["name"]] = key

    last_update = (rows["Last_update"][0].get("last_update") or "").strip()
    return {
        "lastUpdate": last_update,
        "source": WH40K_BASE + "the-rules/data-export/",
        "units": units,
        "unitAliases": unit_aliases,
        "rules": rules,
        "ruleTerms": rule_terms,
    }


def build_aos():
    print("Fetching Age of Sigmar data…", file=sys.stderr)
    rows = {
        "Last_update": fetch_csv(AOS_BASE, "Last_update.csv"),
        "Factions": fetch_csv(AOS_BASE, "Factions.csv"),
    }
    factions = {}
    faction_aliases = {}
    for name in AOS_FACTIONS:
        matches = [row for row in rows["Factions"] if normalize(row["name"]) == normalize(name)]
        if not matches:
            raise RuntimeError(f"Missing AoS faction: {name}")
        row = matches[0]
        key = slugify(row["name"])
        factions[key] = {"name": row["name"], "link": row["link"]}
        faction_aliases[normalize(row["name"])] = key
    last_update = (rows["Last_update"][0].get("last_update") or "").strip()
    return {
        "lastUpdate": last_update,
        "source": AOS_BASE + "the-rules/data-export/",
        "factions": factions,
        "factionAliases": faction_aliases,
    }


def main():
    data = {
        "wh40k": build_wh40k(),
        "aos": build_aos(),
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    OUT_FILE.write_text("window.WAHAPEDIA_DATA = " + payload + ";\n", encoding="utf-8")
    print(f"Wrote {OUT_FILE.relative_to(ROOT)} ({OUT_FILE.stat().st_size:,} bytes)", file=sys.stderr)
    print(
        f"40k: {len(data['wh40k']['units'])} units, {len(data['wh40k']['rules'])} rules, "
        f"updated {data['wh40k']['lastUpdate'] or 'unknown'}",
        file=sys.stderr,
    )
    print(
        f"AoS: {len(data['aos']['factions'])} factions, updated {data['aos']['lastUpdate'] or 'unknown'}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
