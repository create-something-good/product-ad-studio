"""Verify local evidence for stock BGM and trim a licensed excerpt in the video mix."""
from datetime import date
import math
from urllib.parse import urlsplit

from .core import FPS, TOTAL, digest, required
from .lineage import local


def verify_music(folder, p):
    for cue in p["audio"]:
        if cue["role"] != "music":
            continue
        rights = cue.get("rights")
        if not isinstance(rights, dict) or rights.get("kind") != "stock":
            raise ValueError("Use an existing stock recording with documented music rights")
        required(rights, "title artist source license licenseUrl checkedOn placement credit edits evidence")
        for key in ("freeCommercial", "adsAllowed", "editingAllowed"):
            if rights.get(key) is not True:
                raise ValueError(f"Confirm music permission: {key}")
        for key in ("source", "licenseUrl"):
            url = urlsplit(rights[key])
            if url.scheme not in ("http", "https") or not url.hostname:
                raise ValueError(f"Provide a public URL for {key}")
        date.fromisoformat(rights["checkedOn"])
        for name, field in ((cue["file"], "recordingSha256"), (rights["evidence"], "evidenceSha256")):
            path = local(folder, name)
            if not path.stat().st_size or digest(path) != rights.get(field):
                raise ValueError(f"Missing or changed music evidence: {name}")


def excerpt(cue, source_length):
    """Return the FFmpeg filters for one continuous excerpt, before timeline delay."""
    offset, head, tail = (cue.get(k, 0) for k in ("inSeconds", "fadeInSeconds", "fadeOutSeconds"))
    if any(type(x) not in (int, float) or not math.isfinite(x) or x < 0 for x in (offset, head, tail)):
        raise ValueError("Use finite, nonnegative seconds for the music edit")
    duration = min(source_length - offset, (TOTAL - cue["start"]) / FPS)
    if not math.isfinite(duration) or head + tail >= duration:
        raise ValueError("Check music length, in point and fades")
    result = f"atrim=start={offset}:duration={duration},asetpts=PTS-STARTPTS"
    if head:
        result += f",afade=t=in:d={head}"
    if tail:
        result += f",afade=t=out:st={duration-tail:.6f}:d={tail}"
    return result


def duck_effects(sounds):
    """Ease the music down briefly for on-screen events. Overlapping dips take the maximum."""
    dips = []
    for start, end in sounds:
        dips.append(f"clip(min((t-{start-0.09:.4f})/0.09,({end+0.26:.4f}-t)/0.26),0,1)")
    if not dips:
        return ""
    ramp = dips[0]
    for dip in dips[1:]:
        ramp = f"max({ramp},{dip})"
    return f",volume='1-0.38*{ramp}':eval=frame"
