#!/usr/bin/env python3
"""Cut still images into a short animatic: holds, cross-fades and a slow push-in.

Separate frames:
    py -3 make_animatic.py --out <folder>\\<name> frame1.png frame2.png frame3.png frame4.png

One storyboard image with equal panels (reading order: left to right, top to bottom):
    py -3 make_animatic.py --out <folder>\\<name> --sheet board.png --grid 2x2

Writes <name>.mp4 and <name>.gif (and the cut panels as <name>_panel_N.png for a
sheet). The GIF is kept under --max-gif-mb by shrinking it. Options: --hold and
--fade in seconds per frame, --width of the result, --no-zoom, --trim to cut a
fraction off each panel edge (panel borders). Prints one JSON object.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args,
                       capture_output=True, text=True, creationflags=NO_WINDOW)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-800:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames", nargs="*")
    ap.add_argument("--out", required=True, help="output path without extension")
    ap.add_argument("--sheet")
    ap.add_argument("--grid", default="2x2", help="columns x rows of the sheet")
    ap.add_argument("--trim", type=float, default=0.01)
    ap.add_argument("--hold", type=float, default=1.5)
    ap.add_argument("--fade", type=float, default=0.5)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--no-zoom", action="store_true")
    ap.add_argument("--max-gif-mb", type=float, default=12.0)
    a = ap.parse_args()
    try:
        from PIL import Image
        if not shutil.which("ffmpeg"):
            raise RuntimeError("ffmpeg is not on PATH")
        out = Path(a.out).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        frames = [Path(f).resolve() for f in a.frames]
        if a.sheet:
            cols, rows = (int(x) for x in a.grid.lower().split("x"))
            with Image.open(a.sheet) as im:
                im = im.convert("RGB")
                cw, ch = im.width // cols, im.height // rows
                tx, ty = int(cw * a.trim), int(ch * a.trim)
                frames = []
                for i in range(cols * rows):
                    c, r = i % cols, i // cols
                    p = out.parent / f"{out.name}_panel_{i + 1}.png"
                    im.crop((c * cw + tx, r * ch + ty, (c + 1) * cw - tx, (r + 1) * ch - ty)).save(p)
                    frames.append(p)
        if len(frames) < 2:
            raise RuntimeError("Give at least two frames, or --sheet with a grid.")
        for f in frames:
            if not f.is_file():
                raise RuntimeError(f"No such frame: {f}")
        with Image.open(frames[0]) as im:
            w = a.width - a.width % 2
            h = int(w * im.height / im.width); h -= h % 2

        clip = a.hold + a.fade  # each clip overlaps the next by one fade
        n = int(clip * a.fps)
        args, chains = [], []
        for i, f in enumerate(frames):
            args += ["-loop", "1", "-t", f"{clip:.3f}", "-i", str(f)]
            fit = f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,crop={w * 2}:{h * 2}"
            move = (f"scale={w}:{h}" if a.no_zoom else
                    f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={a.fps}")
            chains.append(f"[{i}:v]{fit},{move},fps={a.fps},format=yuv420p,setsar=1[v{i}]")
        last = "v0"
        for i in range(1, len(frames)):
            chains.append(f"[{last}][v{i}]xfade=transition=fade:duration={a.fade}:offset={i * a.hold:.3f}[x{i}]")
            last = f"x{i}"
        mp4, gif = out.with_suffix(".mp4"), out.with_suffix(".gif")
        ffmpeg(args + ["-filter_complex", ";".join(chains), "-map", f"[{last}]", "-c:v", "libx264",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4)])
        gw = min(w, 560)
        while True:
            ffmpeg(["-i", str(mp4), "-vf", f"fps=12,scale={gw}:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];"
                    f"[b][p]paletteuse=dither=bayer:bayer_scale=4", str(gif)])
            if gif.stat().st_size <= a.max_gif_mb * 1_000_000 or gw <= 280:
                break
            gw = int(gw * 0.8)
        seconds = len(frames) * a.hold + a.fade
        print(json.dumps({"ok": True, "mp4": str(mp4), "gif": str(gif), "seconds": round(seconds, 1),
                          "gif_mb": round(gif.stat().st_size / 1e6, 1), "gif_width": gw,
                          "panels": [str(f) for f in frames] if a.sheet else None}))
        return 0
    except Exception as e:
        print(json.dumps({"ok": False, "message": str(e)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
