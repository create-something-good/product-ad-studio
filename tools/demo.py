"""Generate original editorial test footage, titles and sound for Fold Desk Light."""

import argparse
import array
import os
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio.core import exe, project


def font(size):
    for name in (
        "DejaVuSans.ttf",
        "arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def sound(path, seconds, sample):
    with wave.open(str(path), "wb") as track:
        track.setparams((1, 2, 48000, 0, "NONE", ""))
        raw = array.array(
            "h",
            (
                round(max(-1, min(1, sample(i / 48000))) * 32767)
                for i in range(round(seconds * 48000))
            ),
        )
        if sys.byteorder != "little":
            raw.byteswap()
        track.writeframes(raw.tobytes())


def frame(sid, n, count):
    t = n / max(1, count - 1)
    lit = sid in ("result", "hero") or (sid == "switch" and n >= 34)
    bg = (27, 40, 48) if not lit else (42, 48, 52)
    im = Image.new("RGB", (640, 360), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 273, 640, 360), fill="#765744")
    if lit:
        d.polygon([(407, 117), (462, 122), (592, 278), (347, 278)], fill="#95866a")
    d.polygon(
        [(356, 267), (411, 260), (485, 267), (503, 290), (421, 282), (346, 288)],
        fill="#e1d3b3" if lit else "#9d9e91",
    )
    for row in range(3):
        d.line((368, 270 + row * 4, 406, 266 + row * 4), fill="#636967", width=1)
        d.line((426, 266 + row * 4, 477, 270 + row * 4), fill="#636967", width=1)
    d.rounded_rectangle((269, 261, 342, 276), radius=5, fill="#80aaa5")
    d.ellipse((304, 259, 314, 263), fill="#f9c779" if lit else "#496461")
    for a, b in [((284, 262), (301, 103)), ((301, 103), (427, 92))]:
        d.line((a, b), fill="#7ca5a0", width=10)
    d.ellipse((293, 95, 309, 111), fill="#bad1c8")
    d.polygon([(413, 88), (448, 91), (466, 123), (396, 120)], fill="#91b9b2")
    d.line((398, 119, 464, 122), fill="#ffd99c" if lit else "#b8bbb0", width=4)
    if sid != "hero":
        if sid == "routine":
            x, y = 447 - 103 * t, 275 - 25 * t
        elif sid == "switch":
            x, y = 320 - 11 * min(t * 2, 1), 239 + 23 * math.sin(min(t, 1) * math.pi)
        else:
            x, y = 327 + 110 * min(t * 2, 1), 249 + 22 * min(t * 2, 1)
        d.line([(x + 95, 320), (x + 29, y + 13), (x, y)], fill="#c49179", width=10)
        d.ellipse((x - 4, y - 4, x + 5, y + 5), fill="#c49179")
    if sid == "switch":
        im = im.crop((222, 174, 478, 318)).resize(im.size, Image.Resampling.LANCZOS)
    elif sid == "hero":
        im = im.transform(
            im.size,
            Image.Transform.AFFINE,
            (0.93, 0, -23, 0, 0.93, 17),
            resample=Image.Resampling.BICUBIC,
            fillcolor=bg,
        )
    return im


def build(folder):
    p = project(folder)
    if p["product"] != "Fold Desk Light":
        raise ValueError("Use the desk-light example project")
    for s in p["shots"]:
        target = folder / s["file"]
        command = [
            exe("ffmpeg"),
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "640x360",
            "-r",
            "30",
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-pix_fmt",
            "yuv420p",
            str(target),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
            for i in range(s["frames"]):
                proc.stdin.write(frame(s["id"], i, s["frames"]).tobytes())
            proc.stdin.close()
            if proc.wait():
                raise ValueError("Failed to encode demo")
    title = Image.new("RGBA", (1920, 1080))
    draw = ImageDraw.Draw(title)
    draw.text((106, 356), "Fold Desk Light", font=font(82), fill="#ffebcd")
    draw.text((110, 470), "Light for the page.", font=font(43), fill="#e1ece7")
    title.save(folder / "art/title.png")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        # Exercise the silent autoplay export in CI without synthesizing a score.
        p["audio"] = []
        (folder / "project.json").write_text(json.dumps(p, indent=2), encoding="utf-8")
        return
    sound(
        folder / "audio/press.wav",
        0.15,
        lambda t: 0.25 * math.sin(2 * math.pi * 650 * t) * math.exp(-60 * t),
    )
    notes = (196, 246.94, 293.66, 369.99, 329.63)

    def score(t):
        beat = t % 0.75
        hz = notes[int(t / 0.75) % len(notes)]
        envelope = min(1, beat / 0.035) * math.exp(-4 * beat) * min(1, (15 - t) / 1.2)
        return envelope * (
            0.12 * math.sin(2 * math.pi * hz * t)
            + 0.035 * math.sin(4 * math.pi * hz * t)
        )

    sound(folder / "audio/score.wav", 15, score)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    build(parser.parse_args().folder)
