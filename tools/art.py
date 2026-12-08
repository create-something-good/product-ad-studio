"""Build replaceable 1080p end titles and notification graphics from native type."""

import argparse
from pathlib import Path
from PIL import Image, ImageDraw
from demo import font, project


def fitted(text, size, minimum, width, draw):
    while size >= minimum:
        face = font(size)
        if draw.textlength(text, font=face) <= width:
            return face
        size -= 2
    raise ValueError(f"Copy too long at readable size. Shorten: {text}")


def compose(args):
    p = project(args.folder)
    img = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(img)
    if args.mode == "title":
        x = 104 if args.side == "left" else 1016
        if args.logo:
            with Image.open(args.logo) as logo:
                logo = logo.convert("RGBA")
                logo.thumbnail((225, 85), Image.Resampling.LANCZOS)
                img.alpha_composite(logo, (x, 260))
        for text, y, size, minimum in (
            (p["product"], 360, 80, 50),
            (args.descriptor, 475, 46, 36),
            (args.detail, 634, 34, 30),
        ):
            if text:
                d.text(
                    (x, y),
                    text,
                    font=fitted(text, size, minimum, 795, d),
                    fill=args.color,
                    stroke_width=1,
                    stroke_fill="#333333",
                )
    else:
        x = 92 if args.side == "left" else 1136
        d.rounded_rectangle((x, 508, x + 690, 716), radius=32, fill="#f6f7f9")
        for text, y, size, minimum, color in (
            (args.app, 530, 26, 24, "#425564"),
            (args.headline, 575, 46, 38, "#14222a"),
            (args.body, 646, 32, 28, "#25343c"),
        ):
            d.text(
                (x + 32, y), text, font=fitted(text, size, minimum, 625, d), fill=color
            )
    target = args.folder / "art" / (args.mode + ".png")
    img.save(target)
    print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    for mode in ("title", "notice"):
        cmd = subs.add_parser(mode)
        cmd.add_argument("folder", type=Path)
        cmd.add_argument("--side", choices=["left", "right"], default="left")
        if mode == "title":
            cmd.add_argument("--logo", type=Path)
            cmd.add_argument("--descriptor", required=True)
            cmd.add_argument("--detail")
            cmd.add_argument("--color", default="white")
        else:
            for name in ("app", "headline", "body"):
                cmd.add_argument("--" + name, required=True)
    compose(parser.parse_args())
