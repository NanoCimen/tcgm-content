"""Scaffold a carousel: .venv\\Scripts\\python bin\\new_carousel.py <slug>"""

import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    slug = sys.argv[1]
    folder = ROOT / "workspace" / f"{datetime.date.today():%Y-%m-%d}-{slug}"
    if folder.exists():
        print(f"already exists: {folder}")
        return 1
    (folder / "assets").mkdir(parents=True)
    (folder / "slides").mkdir()
    (folder / "source.txt").write_text("TODO: paste the idea or brief here\n", encoding="utf-8")
    spec = {
        "slug": slug,
        "handle": "@tcg.rd",
        "source": {"kind": "idea", "ref": "TODO", "transcript": "source.txt"},
        "caption": "TODO",
        "cta": "link",
        "sources": [],
        "slides": [
            {"type": "hook", "kicker": "TODO", "head": "TODO *accent*"},
            {"type": "statement", "head": "TODO", "sub": "Link en la bio"},
        ],
    }
    (folder / "carousel.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
