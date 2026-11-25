"""Scaffold a post: .venv\\Scripts\\python bin\\new_carousel.py <slug> [YYYY-MM-DD]

Creates posts/<date>-<slug>/ (date defaults to today; use the planned publish date) with carousel.json, source.txt and
caption.md (status line "Estado: idea").
"""

import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT.parent / "posts"


def main():
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 1
    slug = sys.argv[1]
    date = sys.argv[2] if len(sys.argv) == 3 else f"{datetime.date.today():%Y-%m-%d}"
    datetime.date.fromisoformat(date)
    folder = POSTS / f"{date}-{slug}"
    if folder.exists():
        print(f"already exists: {folder}")
        return 1
    (folder / "assets").mkdir(parents=True)
    (folder / "slides").mkdir()
    (folder / "source.txt").write_text("TODO: paste the idea or brief here\n", encoding="utf-8")
    (folder / "caption.md").write_text(f"Estado: idea\n\n# {slug}\n\n## A\n\nTODO\n\n## B\n\nTODO\n", encoding="utf-8")
    spec = {
        "slug": slug,
        "handle": "@tcg.rd",
        "format": "reel",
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
