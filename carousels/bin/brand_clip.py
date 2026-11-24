"""Brand a clip Alejandro filmed himself: 1080x1920 reel with the Tcg.rd logo, a question hook and a closing ask.

    .venv\\Scripts\\python bin\\brand_clip.py <clip> <out.mp4> --hook "¿Cuánto pagarías por *esta carta*?"
        [--tag "Carta real · RD$1,200"] [--hook-for 3] [--cta "Link en la bio"] [--start 0] [--length 15] [--keep-audio]

Only for clips he records and hands over for reels (decided 2026-11-24). Never his photos or listing photos.

- The clip is scaled and cropped to fill 1080x1920 (portrait or landscape both work) and rotated as the phone recorded it.
  HDR phone video (HLG or PQ) is tone-mapped to normal SDR so it doesn't look washed out on Instagram.
- Top band, whole clip: a soft dark fade with the logo and @tcg.rd, under Instagram's top bar.
- Hook, from the first frame for --hook-for seconds (0 = whole clip): Inter heavy, white, with the *starred* words in
  brand green, like the slides. Keep it a question, 2 to 3 lines.
- --tag: a small mono line under the hook, e.g. the real price on the site. Prices are whole RD$, never USD.
- --cta: a green pill above Instagram's caption area for the last 2.5 s. "Link en la bio" by default; "" turns it off.
- No audio by default (the song is added in the Instagram app). --keep-audio keeps the clip's own sound.
Everything stays clear of Instagram's top bar, caption area and the buttons on the right.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib import theme as T  # noqa: E402
from lib.draw import S, inter, mono, rgb  # noqa: E402

W, H = 1080, 1920
LEFT, TEXT_W = 64, 860  # the text stays left of the like/comment/share column
LOGO_Y, LOGO_W = 236, 64
HOOK_Y = 340
CTA_Y = 1400  # above the caption area


def probe(clip):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=color_transfer:format=duration", "-of", "json", str(clip)],
                         capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    transfer = (info.get("streams") or [{}])[0].get("color_transfer", "")
    return float(info["format"]["duration"]), transfer in ("arib-std-b67", "smpte2084")


def canvas():
    return Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))


def save(im, path):
    im.resize((W, H), Image.LANCZOS).save(path)
    return path


def words(value):
    """Split into (word, accent) pairs. *a few words* are brand green, like the slides."""
    out, on = [], False
    for raw in value.split():
        accent = on or raw.startswith("*")
        if raw.count("*") % 2:
            on = not on
        out.append((raw.replace("*", ""), accent))
    return out


def wrap(pairs, font, room):
    space = font.getlength(" ")
    lines, line, used = [], [], 0
    for word, accent in pairs:
        w = font.getlength(word)
        if line and used + space + w > room:
            lines.append(line)
            line, used = [], 0
        used += (space if line else 0) + w
        line.append((word, accent, w))
    if line:
        lines.append(line)
    return lines, space


def top_band(path):
    """Dark fade behind the top text, then the logo and the handle."""
    im = canvas()
    fade = Image.new("L", (1, 256))
    fade.putdata([round(165 * (1 - i / 255) ** 1.6) for i in range(256)])
    shade = Image.new("RGBA", (W * S, 900 * S), (0, 0, 0, 255))
    shade.putalpha(fade.resize((W * S, 900 * S)))
    im.alpha_composite(shade)
    mark = Image.open(T.LOGO).convert("RGBA")
    h = round(LOGO_W * mark.height / mark.width)
    im.alpha_composite(mark.resize((LOGO_W * S, h * S), Image.LANCZOS), (LEFT * S, LOGO_Y * S))
    d = ImageDraw.Draw(im)
    d.text(((LEFT + LOGO_W + 18) * S, (LOGO_Y + h / 2) * S), "@tcg.rd", font=mono(30, "b"), fill=rgb(T.WHITE),
           anchor="lm")
    return save(im, path)


def hook(path, text, tag):
    im = canvas()
    size = 88
    while True:  # shrink until it fits in 3 lines
        font = inter(size, 900)
        lines, space = wrap(words(text), font, TEXT_W * S)
        if len(lines) <= 3 or size <= 60:
            break
        size -= 4
    line_h = size * 1.06
    shadow = canvas()
    sd = ImageDraw.Draw(shadow)
    d = ImageDraw.Draw(im)
    y = HOOK_Y
    for line in lines:
        x = LEFT * S
        for word, accent, w in line:
            for target, fill in ((sd, (0, 0, 0, 200)), (d, rgb(T.GREEN) if accent else rgb(T.WHITE))):
                target.text((x, y * S), word, font=font, fill=fill, anchor="la")
            x += w + space
        y += line_h
    if tag:
        y += 18
        for target, fill in ((sd, (0, 0, 0, 200)), (d, rgb(T.SOFT))):
            target.text((LEFT * S, y * S), tag, font=mono(32, "m"), fill=fill, anchor="la")
    shadow = shadow.filter(ImageFilter.GaussianBlur(14 * S))
    shadow.alpha_composite(im)
    return save(shadow, path)


def cta(path, text):
    im = canvas()
    font = mono(40, "b")
    w = font.getlength(text) / S + 2 * 34
    h = 84
    x = (W - w) / 2 - 30
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x * S, CTA_Y * S, (x + w) * S, (CTA_Y + h) * S], 12 * S, fill=rgb(T.GREEN))
    d.text(((x + w / 2) * S, (CTA_Y + h / 2) * S), text, font=font, fill=(0, 0, 0), anchor="mm")
    return save(im, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--hook", required=True, help='question hook, *starred* words in green')
    ap.add_argument("--tag", default="", help="small line under the hook")
    ap.add_argument("--hook-for", type=float, default=3.0, help="seconds the hook stays; 0 keeps it the whole clip")
    ap.add_argument("--cta", default="Link en la bio", help='closing pill for the last 2.5 s; "" for none')
    ap.add_argument("--start", type=float, default=0.0, help="skip this many seconds of the clip")
    ap.add_argument("--length", type=float, default=0.0, help="keep this many seconds (0 = to the end)")
    ap.add_argument("--keep-audio", action="store_true")
    args = ap.parse_args()
    if "USD" in args.hook + args.tag or "US$" in args.hook + args.tag:
        sys.exit("prices are whole RD$, never USD")

    duration, hdr = probe(args.clip)
    length = (args.length or duration - args.start)
    length = min(length, duration - args.start)
    hook_for = args.hook_for or length
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        layers = [top_band(tmp / "band.png"), hook(tmp / "hook.png", args.hook, args.tag)]
        if args.cta:
            layers.append(cta(tmp / "cta.png", args.cta))
        tone = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv," if hdr else "")
        chain = [f"[0:v]{tone}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
                 f"setsar=1,fps=30,format=yuv420p[v0]",
                 "[v0][1:v]overlay=0:0[v1]",
                 f"[2:v]format=rgba,fade=t=out:st={max(hook_for - 0.3, 0):.2f}:d=0.3:alpha=1[h]",
                 f"[v1][h]overlay=0:0:enable='lt(t,{hook_for:.2f})'[v2]"]
        last = "v2"
        if args.cta:
            start = max(length - 2.5, 0)
            chain += [f"[3:v]format=rgba,fade=t=in:st={start:.2f}:d=0.25:alpha=1[c]",
                      f"[v2][c]overlay=0:0:enable='gte(t,{start:.2f})'[v3]"]
            last = "v3"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{args.start}", "-t", f"{length}", "-i", str(args.clip)]
        for layer in layers:
            cmd += ["-loop", "1", "-t", f"{length}", "-i", str(layer)]
        cmd += ["-filter_complex", ";".join(chain), "-map", f"[{last}]"]
        cmd += ["-map", "0:a?", "-c:a", "aac", "-b:a", "192k"] if args.keep_audio else ["-an"]
        cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
                "-level", "4.2", "-t", f"{length}", "-movflags", "+faststart", str(args.out)]
        if subprocess.run(cmd).returncode:
            sys.exit("ffmpeg failed")
    print(f"{args.out} ({length:.1f} s{', HDR tone-mapped' if hdr else ''}{', with audio' if args.keep_audio else ''})")


if __name__ == "__main__":
    main()
