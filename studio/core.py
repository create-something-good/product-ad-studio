"""Project contract and media helpers. All timeline positions are 30 fps frames."""

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FPS = 30
TOTAL = 450
ROOT = Path(__file__).resolve().parents[1]


def save(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(body.encode("utf-8"))
    Path(f.name).replace(path)


def project(folder):
    value = json.loads((folder / "project.json").read_text(encoding="utf-8-sig"))
    from .cues import resolve
    resolve(value)
    validate(value)
    return value


def integer(value, lower, upper):
    return type(value) is int and lower <= value <= upper


def required(record, keys):
    for key in keys.split():
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"Missing text field {key}")


def media_path(value):
    p = Path(value)
    if p.is_absolute() or ".." in p.parts or ":" in value or "\\" in value:
        raise ValueError(f"Use a project-relative path with forward slashes: {value}")


def validate(p):
    required(p, "product audience benefit evidence")
    ids = set()
    count = 0
    for shot in p["shots"]:
        required(shot, "id beat action cut check file")
        sid = shot["id"]
        if sid in ids or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", sid):
            raise ValueError(f"Invalid or duplicate shot ID: {sid}")
        ids.add(sid)
        media_path(shot["file"])
        if not integer(shot["frames"], 1, TOTAL) or not integer(
            shot.get("inFrame", 0), 0, 9999999
        ):
            raise ValueError(f"Invalid frame range for {sid}")
        count += shot["frames"]
    if count != TOTAL:
        raise ValueError(f"The cut runs {count} frames. Expected 450 at 30 fps.")
    for layer in p["layers"]:
        media_path(layer["file"])
        if not integer(layer["start"], 0, TOTAL - 1) or not integer(
            layer["end"], layer["start"] + 1, TOTAL
        ):
            raise ValueError(f"Invalid overlay window: {layer}")
    for cue in p["audio"]:
        media_path(cue["file"])
        if cue["role"] not in {"vo", "music", "sfx", "ambience"} or not integer(
            cue["start"], 0, TOTAL - 1
        ):
            raise ValueError(f"Invalid audio cue: {cue}")
        if type(cue["gain"]) not in (float, int) or not 0 < cue["gain"] <= 4:
            raise ValueError(f"Invalid gain: {cue}")


def framing_totals(p):
    totals = dict.fromkeys(("wide", "medium", "close", "macro"), 0)
    for shot in p["shots"]:
        parts = shot.get("framing")
        if not isinstance(parts, list) or not parts:
            raise ValueError(f"{shot['id']}: missing framing")
        used = 0
        for part in parts:
            if not isinstance(part, dict) or part.get("scale") not in tuple(totals):
                raise ValueError(f"{shot['id']}: choose a framing scale from {tuple(totals)}")
            if not integer(part.get("frames"), 1, shot["frames"]):
                raise ValueError(f"{shot['id']}: invalid framing duration")
            required(part, "detail")
            if part["scale"] == "wide":
                required(part, "wideReason wideApproval")
            used += part["frames"]
            totals[part["scale"]] += part["frames"]
        if used != shot["frames"]:
            raise ValueError(f"{shot['id']}: framing durations must cover the shot exactly")
    return totals


def board(p):
    lines = [
        f"# {p['product']}",
        "",
        p["audience"],
        "",
        p["benefit"],
        "",
        p["evidence"],
        "",
    ]
    if p.get("creative"):
        c = p["creative"]
        lines += [c["options"][c["choice"]], c["hook"], ""]
    totals = None
    if any("framing" in shot for shot in p["shots"]):
        try:
            totals = framing_totals(p)
        except ValueError as exc:
            lines.extend([f"Framing incomplete · {exc}", ""])
        else:
            lines.extend(["Framing · " + " / ".join(
                f"{scale} {frames / FPS:.2f}s" for scale, frames in totals.items()), ""])
    priority = 0
    for claim in p.get("claims", []):
        if claim.get("supporting") is True:
            tag = "Supporting evidence"
        else:
            priority += 1
            tag = f"Core benefit {priority}"
        lines.extend([f"### {tag} · {claim['benefit']}", "", claim.get("question", ""),
                      f"- Evidence · {claim['shot']} · {claim['proof']}", f"- Source · {claim['source']}"])
        for key in ("motion", "limits"):
            if claim.get(key):
                lines.append(f"- {key.title()} · {claim[key]}")
        lines.append("")
    lines.append("")
    start = 0
    for s in p["shots"]:
        end = start + s["frames"]
        lines.extend(
            [
                f"## {start / FPS:.2f}–{end / FPS:.2f}s · {s['id']}",
                "",
                s.get("scene", ""),
                s["beat"],
                "",
                s["action"],
                s.get("camera", ""),
                "",
                "Cut · " + s["cut"],
                "",
                "Check · " + s["check"],
                "",
            ]
        )
        if totals:
            pos = start
            for part in s["framing"]:
                stop = pos + part["frames"]
                lines.append(f"- {pos / FPS:.2f}–{stop / FPS:.2f}s · {part['scale']} · {part['detail']}")
                if part["scale"] == "wide":
                    lines.append(f"  - Why wide · {part['wideReason']}")
                pos = stop
            lines.append("")
        start = end
    for layer in p["layers"]:
        lines.append(f"- {layer['start']/FPS:.2f}–{layer['end']/FPS:.2f}s · {layer.get('cue','layer')} · {layer['file']}")
    for cue in p["audio"]:
        lines.append(f"- {cue['start'] / FPS:.2f}s · {cue['role']} · {cue['file']}")
    return "\n".join(lines) + "\n"


def exe(name):
    path = os.getenv(name.upper()) or shutil.which(name)
    if not path:
        raise ValueError(f"Install {name} or set {name.upper()} to its executable.")
    return path


def ff(*args):
    subprocess.run(
        [
            exe("ffmpeg"),
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            *map(str, args),
        ],
        check=True,
    )


def streams(path):
    if not path.is_file():
        raise ValueError(f"Missing media: {path}")
    raw = subprocess.check_output(
        [
            exe("ffprobe"),
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(raw)


def stream(path, kind):
    meta = streams(path)
    for s in meta["streams"]:
        if s["codec_type"] == kind:
            duration = s.get("duration", meta["format"].get("duration"))
            return s, float(duration) if duration and duration != "N/A" else math.nan
    raise ValueError(f"{path} has no {kind} stream")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
