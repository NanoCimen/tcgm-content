"""Turn rendered carousel slides into a silent vertical reel (1080x1920, 30 fps, H.264) for Instagram.

    .venv\\Scripts\\python bin\\make_reel.py ..\\posts\\<folder>\\slides ..\\posts\\<folder>\\reel.mp4 [--hold 2.6] [--last 3.2]

Each 1080x1350 slide sits inside Instagram's reel safe area (clear of the top bar, the caption and buttons at the
bottom, and the action icons on the right) on a blurred copy of itself. A slide holds for --hold seconds with a slow
zoom, then pushes left while the next one slides and zooms in. No audio track: the song is added in the Instagram app.
Frames are drawn with Pillow and piped to ffmpeg, both free. Also writes portada.jpg next to <out> (the first frame) to use as
the reel cover.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

W, H, FPS = 1080, 1920, 30
SCALE = 0.80  # the 1080x1350 slide becomes 864x1080
TOP = 250  # below Instagram's top bar
SHIFT = 30  # left of centre, clear of the like, comment and share column on the right
RADIUS, PAD = 34, 60
ZOOM = 0.03  # slow push-in over a slide's time on screen
SWAP = 0.45  # seconds of the push transition


def slides_in(folder):
    found = [p for p in folder.glob("slide-*.png") if re.fullmatch(r"slide-\d+\.png", p.name)]
    return sorted(found, key=lambda p: int(re.search(r"\d+", p.name).group()))


def card(path):
    """The slide with rounded corners and a soft shadow, on a padded transparent canvas."""
    slide = Image.open(path).convert("RGBA")
    w, h = slide.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], RADIUS / SCALE, fill=255)
    slide.putalpha(mask)
    out = Image.new("RGBA", (w + 2 * PAD, h + 2 * PAD), (0, 0, 0, 0))
    shadow = Image.new("L", out.size, 0)
    ImageDraw.Draw(shadow).rounded_rectangle([PAD, PAD + 18, PAD + w, PAD + h + 18], RADIUS / SCALE, fill=170)
    out.putalpha(shadow.filter(ImageFilter.GaussianBlur(26)))
    out = Image.composite(Image.new("RGBA", out.size, (0, 0, 0, 255)), Image.new("RGBA", out.size, (0, 0, 0, 0)),
                          out.getchannel("A"))
    out.alpha_composite(slide, (PAD, PAD))
    return out


def backdrop(path):
    """The slide blown up to fill the frame, blurred and darkened, so the edges match its colours."""
    slide = Image.open(path).convert("RGB")
    s = max(W / slide.width, H / slide.height) * 1.1
    big = slide.resize((round(slide.width * s), round(slide.height * s)), Image.BICUBIC)
    x, y = (big.width - W) // 2, (big.height - H) // 2
    big = big.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(60))
    return ImageEnhance.Brightness(big).enhance(0.45)


def ease(p):
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def place(frame, im, cx, cy, s):
    """Draw im centred at (cx, cy) at scale s, with sub-pixel precision so slow motion doesn't wobble."""
    a = 1 / s
    data = (a, 0, im.width / 2 - cx * a, 0, a, im.height / 2 - cy * a)
    layer = im.transform((W, H), Image.AFFINE, data, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    frame.alpha_composite(layer)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--hold", type=float, default=2.6, help="seconds per slide, transition included")
    ap.add_argument("--last", type=float, default=3.2, help="seconds on the last slide")
    args = ap.parse_args()

    paths = slides_in(args.folder)
    if not paths:
        sys.exit(f"no slide-N.png in {args.folder}")
    cards = [card(p) for p in paths]
    backs = [backdrop(p) for p in paths]
    starts = [i * args.hold for i in range(len(paths))]
    total = starts[-1] + args.last
    slide_h = Image.open(paths[0]).height * SCALE
    cx, cy = W / 2 - SHIFT, TOP + slide_h / 2
    print(f"{len(paths)} slides, {total:.1f} s")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.2", "-r", str(FPS), "-movflags", "+faststart", str(args.out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = round(total * FPS)
    for n in range(frames):
        t = n / FPS
        i = max(k for k, s in enumerate(starts) if s <= t)
        swap_at = starts[i] + args.hold - SWAP
        p = ease((t - swap_at) / SWAP) if i + 1 < len(paths) and t >= swap_at else 0.0
        frame = (Image.blend(backs[i], backs[i + 1], p) if p else backs[i]).convert("RGBA")
        zoom = 1 + ZOOM * (t - starts[i]) / args.hold
        if p:
            place(frame, cards[i], cx - W * p, cy, SCALE * zoom * (1 - 0.08 * p))
            place(frame, cards[i + 1], cx + W * (1 - p), cy, SCALE * (0.92 + 0.08 * p))
        else:
            place(frame, cards[i], cx, cy, SCALE * zoom)
        if n == 0:
            frame.convert("RGB").save(args.out.with_name("portada.jpg"), quality=95)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    print(args.out)


if __name__ == "__main__":
    main()
