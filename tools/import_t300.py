"""Reconstruct the private coffee-cup edit from the user's local clean master and two approved layers."""

import argparse
import json
import shutil
from pathlib import Path
from demo import Image, ImageDraw, font, math, project, sound
from studio.core import ff, save


def build(folder, source):
    p = project(folder)
    if p["product"] != "Tapo T300":
        raise ValueError("Initialize the t300 example first")
    for name in ("master.mp4", "alert.png", "ending-v2.png"):
        if not (source / name).is_file():
            raise ValueError(f"Missing {source / name}")
    clip = folder / "shots/master-30.mp4"
    ff(
        "-i",
        source / "master.mp4",
        "-map",
        "0:v",
        "-vf",
        "fps=30",
        "-frames:v",
        450,
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        15,
        clip,
    )
    start = 0
    for s in p["shots"]:
        s.update(file="shots/master-30.mp4", inFrame=start)
        start += s["frames"]
    ff(
        "-i",
        source / "master.mp4",
        "-map",
        "0:a",
        "-t",
        15,
        "-ar",
        48000,
        folder / "audio/master-bed.wav",
    )
    sound(
        folder / "audio/notification.wav",
        0.34,
        lambda t: (
            0.18
            * min(t / 0.009, 1)
            * math.exp(-15 * t)
            * (math.sin(2 * math.pi * 880 * t) + 0.5 * math.sin(2 * math.pi * 1320 * t))
        ),
    )
    img = Image.new("RGBA", (1920, 1080))
    ImageDraw.Draw(img).text(
        (105, 870),
        "Detects drips and leaks",
        font=font(48),
        fill="white",
        stroke_width=1,
        stroke_fill="#333333",
    )
    img.save(folder / "art/detection.png")
    shutil.copyfile(source / "alert.png", folder / "art/alert.png")
    shutil.copyfile(source / "ending-v2.png", folder / "art/ending.png")
    save(folder / "project.json", json.dumps(p, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    build(args.folder, args.source)
