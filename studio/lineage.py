"""Check the local photo -> image edit -> Seedance chain before spending or cutting."""
import json
import re
from .core import digest, media_path, required, save


def local(folder, name):
    media_path(name)
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()) or not path.is_file():
        raise ValueError(f"Missing or external project file: {name}")
    return path


def check_frames(folder, first, last=None):
    manifest = folder / "references" / "lineage.json"
    if not manifest.is_file():
        raise ValueError("Missing references/lineage.json. Start from a real scene photo.")
    records = json.loads(manifest.read_text(encoding="utf-8-sig"))
    result = {}
    for role, frame in (("first", first), ("last", last)):
        if role == "last" and frame is None:
            continue
        if not frame or not frame.is_file() or not frame.resolve().is_relative_to(folder.resolve()):
            raise ValueError(f"Missing project {role} frame")
        name = frame.resolve().relative_to(folder.resolve()).as_posix()
        row = records.get(name, {})
        required(row, "source origin sourceSha256 editTool editPrompt frameSha256")
        if (row.get("sourceKind") != "scene-photo" or row.get("method") != "image-to-image"
                or row.get("reviewed") is not True):
            raise ValueError(f"{name}: verify a real scene photo and reviewed image-to-image edit")
        source = local(folder, row["source"])
        if source.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise ValueError("Expected a scene image")
        original, edited = digest(source), digest(frame)
        if original == edited or (original, edited) != (row["sourceSha256"], row["frameSha256"]):
            raise ValueError(f"{name}: changed or unedited input. Review the image pair again.")
        from PIL import Image
        with Image.open(source) as original_image, Image.open(frame) as edited_image:
            if original_image.size == edited_image.size and (
                    original_image.convert("RGB").tobytes() == edited_image.convert("RGB").tobytes()):
                raise ValueError(f"{name}: pixels unchanged from source")
            if abs(edited_image.width / edited_image.height - 16 / 9) > .025:
                raise ValueError(f"{name}: expected a 16:9 frame")
        result[role] = dict(row, frame=name)
    return result


def verify_take(folder, shot):
    sid = shot["id"]
    take = shot.get("take", "v1")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", take):
        raise ValueError("Invalid take")
    expected = f"takes/{sid}/{take}.mp4"
    if shot["file"] != expected:
        raise ValueError(f"{sid}: expected a Seedance take at {expected}")
    state = folder / ".ark" / sid / take
    receipt = json.loads((state / "receipt.json").read_text(encoding="utf-8"))
    request = json.loads((state / "request.json").read_text(encoding="utf-8"))
    frames = check_frames(folder, local(folder, shot["first"]),
                          local(folder, shot["last"]) if shot.get("last") else None)
    if (not request.get("direction") or request.get("shot") != sid
            or request.get("first") != frames["first"]["frameSha256"]
            or request.get("last") != frames["last"]["frameSha256"]
            or frames != request.get("lineage") or receipt["task"] != (state / "task.txt").read_text().strip()
            or receipt["sha256"] != digest(local(folder, expected))
            or receipt["requestSha256"] != digest(state / "request.json")):
        raise ValueError(f"{sid}: take, request or reference changed since generation")
    return receipt


def record_download(state, task, video, status):
    save(state / "receipt.json", json.dumps(dict(task=task, sha256=digest(video),
         requestSha256=digest(state / "request.json"), model=status.get("model"),
         usage=status.get("usage")), indent=2))
