"""Prepare a review board first. A separate visual review binds it to this exact brief."""
import hashlib
import json
from .core import digest, required, save, board
from .lineage import check_frames, local


def signature(folder, p):
    rows = []
    for s in p["shots"]:
        required(s, "first last camera prompt")
        if any(str(item).startswith("填写") for item in [p["audience"], p["benefit"], p["evidence"], *s.values()]):
            raise ValueError("Complete the production brief before review")
        proof = check_frames(folder, local(folder, s["first"]), local(folder, s["last"]))
        if proof["first"]["frameSha256"] == proof["last"]["frameSha256"]:
            raise ValueError("Use separate start and end edits for " + s["id"])
        if s.get("middle"):
            proof["middle"] = check_frames(folder, local(folder, s["middle"]))["first"]
        rows.append((s, proof))
    return hashlib.sha256(json.dumps([p["product"], p["benefit"], rows], sort_keys=True).encode()).hexdigest()


def prepare(folder, p):
    from PIL import Image, ImageDraw, ImageOps
    from .approvals import check
    check(folder, p, "storyboard")
    key = signature(folder, p)
    canvas = Image.new("RGB", (1200, 260 * len(p["shots"])), "#121c25")
    draw = ImageDraw.Draw(canvas)
    for i, s in enumerate(p["shots"]):
        for j, role in enumerate(("first", "middle", "last")):
            top = i * 260
            draw.text((j*400+8, top+6), f"{i+1}  {s['id']}  /  {role}", fill="white", font_size=16)
            if role in s:
                with Image.open(local(folder, s[role])) as image:
                    if abs(image.width / image.height - 16 / 9) > .025:
                        raise ValueError(f"{s[role]} must be landscape 16:9")
                    canvas.paste(ImageOps.contain(image.convert("RGB"), (396, 223)), (j*400+2, top+31))
    canvas.save(folder / "keyframes.jpg", quality=94)
    save(folder / "storyboard.md", board(p))
    data = dict(signature=key, sheet=digest(folder / "keyframes.jpg"), scene="", story="", camera="")
    data.update(productScale=dict(dimensions="", source="", anchor="", comparison=""),
                upgradeReview="", realism={
        s["id"]: dict(scale="", mounting="", light="", motion="", continuity="", risk="")
        for s in p["shots"]
    })
    save(folder / "review-template.json", json.dumps(data, indent=2))
    print("Inspect keyframes.jpg and storyboard.md. Save your notes as direction.json.")


def reviewed(folder, p):
    notes = json.loads(local(folder, "direction.json").read_text(encoding="utf-8-sig"))
    required(notes, "scene story camera")
    if notes.get("signature") != signature(folder, p) or notes.get("sheet") != digest(local(folder, "keyframes.jpg")):
        raise ValueError("Keyframes or direction changed. Rebuild and inspect the board.")
    return notes["signature"]
