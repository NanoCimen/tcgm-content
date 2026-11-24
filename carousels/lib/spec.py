"""Load, validate and lint one carousel.json."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# type: (required fields, optional fields)
TYPES = {
    "hook": (["kicker", "head"], ["sub", "hero"]),
    "image": (["src"], ["kicker", "accent", "focus"]),
    "card": (["src", "name", "price"], ["set", "head", "foot", "variant"]),
    "listing": (["rows"], ["head", "foot", "hover"]),
    "flow": (["head", "pieces"], ["sub", "steps", "foot"]),
    "steps": (["steps"], ["head", "foot"]),
    "compare": (["left", "right"], ["head", "foot", "labels"]),
    "rows": (["rows"], ["head", "foot"]),
    "recap": (["items"], ["head", "foot"]),
    "statement": (["head"], ["sub"]),
}
PIECES = {"subir_cartas", "offer_field", "whatsapp", "comprar", "offer_modal", "listing_row", "accepted_offer", "whatsapp_chat"}
STOPWORDS = {"para", "como", "cómo", "este", "esta", "tus", "con", "por", "una", "uno", "los", "las", "del", "que", "paso"}
ASKS = {"link": "Link en la bio", "follow": "Síguenos", "save": "Guarda este post"}
PLACEHOLDERS = re.compile(r"TODO|FIXME|XXX|(?i:lorem ipsum|foto de\s+tu carta)|<[^>]+>")  # capitals only: "Todo" is Spanish
PRICE = re.compile(r"^RD\$\d{1,3}(,\d{3})*$")
DECIMAL_PRICE = re.compile(r"RD\$\s?\d[\d,]*\.\d")
RAW_USD = re.compile(r"(?<!RD)\$\s?\d")


def load(target):
    """target is a carousel folder or a .json file. Returns (spec, folder, output folder)."""
    target = Path(target).resolve()
    if target.suffix == ".json":
        return json.loads(target.read_text(encoding="utf-8")), target.parent, ROOT / "workspace" / f"_{target.stem}"
    return json.loads((target / "carousel.json").read_text(encoding="utf-8")), target, target


def resolve(path, folder):
    """Assets resolve against the carousel folder first, then carousels/."""
    for base in (folder, ROOT):
        candidate = (base / path).resolve()
        if candidate.exists():
            return candidate
    return None


def master(path):
    """The 4x Real-ESRGAN master of a card (assets/cards/4x/, built by bin/upscale_cards.py) when there is one."""
    if path is not None:
        hires = path.parent / "4x" / path.name
        if path.parent.name == "cards" and hires.exists():
            return hires
    return path


def asset_paths(slide):
    """Every local file a slide uses."""
    found = []
    if slide.get("src"):
        found.append(slide["src"])
    hero = slide.get("hero") or {}
    for key in ("card", "src"):
        if hero.get(key):
            found.append(hero[key])
    if slide.get("type") == "listing":
        for row in slide.get("rows", []):
            if len(row) > 3 and row[3]:
                found.append(row[3])
    found += [piece["card"] for piece in slide.get("pieces", []) if piece.get("card")]
    return found


def _idea(slide):
    """The words a slide says, without filler. Two slides that share most of them say the same thing."""
    said = {key: slide[key] for key in ("head", "sub", "foot", "items", "rows", "steps", "left", "right", "accent") if key in slide}
    words = re.findall(r"\w+", " ".join(_strings(said)).lower())
    return {word for word in words if len(word) > 2 and word not in STOPWORDS}


def _same_idea(a, b):
    if a.get("type") != b.get("type"):
        return False
    pieces_a, pieces_b = a.get("pieces"), b.get("pieces")
    if pieces_a and [p["piece"] for p in pieces_a] == [p["piece"] for p in pieces_b or []]:
        return True
    words_a, words_b = _idea(a), _idea(b)
    return bool(words_a and words_b) and len(words_a & words_b) / len(words_a | words_b) >= 0.5


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _prices(slide):
    if "price" in slide:
        yield slide["price"]
    hero = slide.get("hero") or {}
    if "price" in hero:
        yield hero["price"]
    for piece in slide.get("pieces", []):
        for key in ("price", "list_price"):
            if key in piece:
                yield piece[key]
    if slide.get("type") == "listing":
        for row in slide.get("rows", []):
            if len(row) > 2:
                yield row[2]


def lint(spec, folder):
    errors, warnings = [], []
    for key in ("slug", "handle", "caption", "cta", "slides"):
        if key not in spec:
            errors.append(f"missing top-level field: {key}")
    slides = spec.get("slides", [])
    caption = spec.get("caption", "")
    if len(slides) > 20:
        errors.append(f"{len(slides)} slides, the limit is 20")
    if re.search(r"(^|\s)#\w", caption):
        errors.append("hashtag in the caption")
    for text in _strings(spec):
        if "—" in text:
            errors.append(f"em dash in: {text[:50]}")
        if PLACEHOLDERS.search(text):
            errors.append(f"scaffold placeholder left in: {text[:50]}")
        if DECIMAL_PRICE.search(text):
            errors.append(f"price with decimals in: {text[:50]}")
        if RAW_USD.search(text):
            errors.append(f"raw USD in: {text[:50]}")
    listed = {str(Path(s.get("asset", ""))).lower() for s in spec.get("sources", [])}
    for n, slide in enumerate(slides, start=1):
        kind = slide.get("type")
        if kind not in TYPES:
            errors.append(f"slide {n}: unknown type {kind!r}")
            continue
        required, optional = TYPES[kind]
        for field in required:
            if field not in slide:
                errors.append(f"slide {n} ({kind}): missing field {field}")
        for field in slide:
            if field != "type" and field not in required + optional:
                warnings.append(f"slide {n} ({kind}): unknown field {field}")
        for path in asset_paths(slide):
            if resolve(path, folder) is None:
                errors.append(f"slide {n}: asset not found: {path}")
            if str(Path(path)).lower() not in listed:
                errors.append(f"slide {n}: no sources entry for {path}")
        for price in _prices(slide):
            if not PRICE.match(str(price)):
                errors.append(f"slide {n}: price not in RD$ format: {price}")
        if kind == "image" and "assets/cards" in str(slide.get("src", "")).replace("\\", "/"):
            errors.append(f"slide {n}: card art can't be full-bleed; use a card or hook slide to show it whole")
        if kind == "hook" and slide.get("hero", {}).get("kind") not in (None, "listing", "photo", "logo"):
            errors.append(f"slide {n}: hero kind must be listing, photo or logo")
        if (kind == "steps" or slide.get("steps")) and not 2 <= len(slide.get("steps", [])) <= 4:
            errors.append(f"slide {n}: steps needs 2 to 4 items")
        if kind == "compare" and "labels" in slide:
            sizes = {len(slide["labels"]), len(slide.get("left", {}).get("items", [])), len(slide.get("right", {}).get("items", []))}
            if len(sizes) > 1:
                errors.append(f"slide {n}: labels and both columns need the same number of rows")
        for piece in slide.get("pieces", []):
            if piece.get("piece") not in PIECES:
                errors.append(f"slide {n}: unknown piece {piece.get('piece')!r}")
        for text in _strings(slide):
            if text.count("*") % 2:
                warnings.append(f"slide {n}: unbalanced * in: {text[:50]}")
    for n, (a, b) in enumerate(zip(slides, slides[1:]), start=1):
        if a.get("type") in TYPES and _same_idea(a, b):
            warnings.append(f"slides {n} and {n + 1}: same type and same idea back to back")
    if slides and slides[0].get("type") != "hook":
        warnings.append("first slide is not a hook")
    if slides and slides[-1].get("type") != "statement":
        warnings.append("last slide is not a closing statement")
    if slides and slides[-1].get("type") == "statement" and spec.get("cta") in ASKS:
        if slides[-1].get("sub") != ASKS[spec["cta"]]:
            warnings.append(f"closing ask doesn't match cta: expected {ASKS[spec['cta']]!r}")
    return errors, warnings
