"""Build 4x masters of the official card images so slides draw them crisp.

Real-ESRGAN (free, local, ncnn/Vulkan build in tools/realesrgan) upscales each assets/cards/<name>.png 4x into
assets/cards/4x/<name>.png. The engine then prefers the 4x master and Lanczos-downsamples it to the drawn size,
which is sharper than enlarging the 600-733 px source directly. Originals are never modified.

    .venv\\Scripts\\python bin\\upscale_cards.py            # only cards without a master
    .venv\\Scripts\\python bin\\upscale_cards.py --force    # redo all
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "assets" / "cards"
OUT = CARDS / "4x"
EXE = ROOT / "tools" / "realesrgan" / "realesrgan-ncnn-vulkan.exe"
MODEL = "realesrgan-x4plus-anime"  # card art is illustration: the anime model keeps outlines and text clean


def upscale(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".tmp.png")
    # Cards are RGB; flatten any alpha so the model never sees transparent edges.
    flat = dst.with_suffix(".in.png")
    Image.open(src).convert("RGB").save(flat)
    try:
        subprocess.run([str(EXE), "-i", str(flat), "-o", str(tmp), "-n", MODEL, "-s", "4", "-t", "160", "-f", "png"],
                       check=True, capture_output=True, cwd=EXE.parent)
        tmp.replace(dst)
    finally:
        flat.unlink(missing_ok=True)
        tmp.unlink(missing_ok=True)


def main():
    if not EXE.exists():
        sys.exit(f"Missing {EXE}. Download realesrgan-ncnn-vulkan (Windows) from github.com/xinntao/Real-ESRGAN/releases.")
    force = "--force" in sys.argv
    for src in sorted(CARDS.glob("*.png")):
        dst = OUT / src.name
        if dst.exists() and not force:
            continue
        upscale(src, dst)
        w, h = Image.open(src).size
        W, H = Image.open(dst).size
        print(f"{src.name}: {w}x{h} -> {W}x{H}")


if __name__ == "__main__":
    main()
