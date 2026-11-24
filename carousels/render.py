"""Tcg.rd carousel renderer.

  .venv\\Scripts\\python render.py workspace\\<folder> --check
  .venv\\Scripts\\python render.py workspace\\<folder>             slides\\slide-N.png + sheet.jpg + caption.txt
  .venv\\Scripts\\python render.py workspace\\<folder> --only 3,5
  .venv\\Scripts\\python render.py workspace\\<folder> --deliver   PNGs slide-01.png.., caption.txt, SOURCES.md
"""

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from lib.draw import mono
from lib.slides import Context, render_slide
from lib.spec import asset_paths, lint, load, master, resolve


def fingerprint(slide, spec, folder):
    """Changes when the slide, its assets, or the engine change."""
    h = hashlib.sha256(json.dumps([slide, spec.get("handle"), spec.get("format"), len(spec["slides"])], sort_keys=True, ensure_ascii=False).encode())
    for path in asset_paths(slide):
        h.update(master(resolve(path, folder)).read_bytes())
    for path in sorted((ROOT / "lib").glob("*.py")):
        h.update(path.read_bytes())
    return h.hexdigest()


def check(spec, folder, measure=True):
    """Lint, plus a dry render to catch overflow. Returns (errors, warnings)."""
    errors, warnings = lint(spec, folder)
    if measure and not errors:
        ctx = Context(spec, folder)
        for n, slide in enumerate(spec["slides"], start=1):
            drawn = render_slide(slide, ctx)
            warnings += [f"slide {n}: overflow: {o}" for o in drawn.overflows]
            warnings += [f"slide {n}: sparse: {o}" for o in drawn.sparse]
    return errors, warnings


def report(errors, warnings):
    for line in errors:
        print(f"ERROR   {line}")
    for line in warnings:
        print(f"WARNING {line}")
    print(f"{len(errors)} errors, {len(warnings)} warnings")


def render(spec, folder, out, only=None):
    """Writes slides that are asked for, or that changed. Returns the slides folder."""
    slides_dir = out / "slides"
    slides_dir.mkdir(parents=True, exist_ok=True)
    cache_file = slides_dir / "hashes.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    ctx = Context(spec, folder)
    for n, slide in enumerate(spec["slides"], start=1):
        path = slides_dir / f"slide-{n}.png"
        print_hash = fingerprint(slide, spec, folder)
        wanted = n in only if only else (not path.exists() or cache.get(str(n)) != print_hash)
        if wanted:
            render_slide(slide, ctx).save(path)
            cache[str(n)] = print_hash
            print(f"rendered {path.name}")
    total = len(spec["slides"])
    for stale in slides_dir.glob("slide-*.png"):
        if int(stale.stem.split("-")[1]) > total:
            stale.unlink()
    cache = {key: value for key, value in cache.items() if int(key) <= total}
    cache_file.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    sheet(slides_dir, total)
    (slides_dir / "caption.txt").write_text(spec["caption"] + "\n", encoding="utf-8")  # posted with these slides
    return slides_dir


def sheet(slides_dir, total):
    """Contact sheet, reviewed first."""
    tw, th, gap, cols = 432, 540, 20, min(total, 5)
    grid_rows = (total + cols - 1) // cols
    im = Image.new("RGB", (cols * (tw + gap) + gap, grid_rows * (th + gap + 34) + gap), (34, 35, 36))
    d = ImageDraw.Draw(im)
    for n in range(1, total + 1):
        path = slides_dir / f"slide-{n}.png"
        if not path.exists():
            continue
        x = gap + (n - 1) % cols * (tw + gap)
        y = gap + (n - 1) // cols * (th + gap + 34)
        d.text((x, y), str(n), font=mono(11, "b"), fill=(255, 255, 255))
        im.paste(Image.open(path).resize((tw, th), Image.LANCZOS), (x, y + 30))
    im.save(slides_dir / "sheet.jpg", quality=92)


def deliver(spec, slides_dir):
    target = ROOT / "delivery" / spec["slug"]
    target.mkdir(parents=True, exist_ok=True)
    for stale in target.glob("slide-*.png"):
        stale.unlink()
    for n in range(1, len(spec["slides"]) + 1):
        shutil.copyfile(slides_dir / f"slide-{n}.png", target / f"slide-{n:02d}.png")
    (target / "caption.txt").write_text(spec["caption"] + "\n", encoding="utf-8")
    lines = ["# Sources", "", f"Carousel: {spec['slug']}", ""]
    source = spec.get("source") or {}
    if source:
        lines += [f"Brief: {source.get('kind', '')}, {source.get('ref', '')}", ""]
    lines += ["| Asset | Provenance |", "|---|---|"]
    lines += [f"| `{s['asset']}` | {s.get('provenance', '')} |" for s in spec.get("sources", [])]
    (target / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"delivered to {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", help="carousel folder, or a .json spec")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--only", help="slide numbers, like 3,5")
    parser.add_argument("--deliver", action="store_true")
    args = parser.parse_args()
    spec, folder, out = load(args.target)
    errors, warnings = check(spec, folder)
    report(errors, warnings)
    if errors:
        return 1
    if args.check:
        return 0
    only = {int(n) for n in args.only.split(",")} if args.only else None
    slides_dir = render(spec, folder, out, only)
    print(f"sheet: {slides_dir / 'sheet.jpg'}")
    if args.deliver:
        deliver(spec, slides_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
