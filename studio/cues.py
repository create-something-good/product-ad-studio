"""Place post-production layers and sound against observed, shot-local frames."""
import re


def resolve(p):
    spans = {}
    start = 0
    for shot in p["shots"]:
        end = start + shot["frames"]
        spans[shot["id"]] = start, end
        start = end
    anchors = {}
    for key, event in p.get("cues", {}).items():
        if not re.fullmatch(r"[a-z0-9-]+", key) or event["shot"] not in spans:
            raise ValueError(f"Invalid cue or shot for {key}")
        left, right = spans[event["shot"]]
        frame = event["frame"]
        if type(frame) is not int or not 0 <= frame < right - left:
            raise ValueError(f"Cue outside shot: {key}")
        anchors[key] = left + frame, right

    for group in ("layers", "audio"):
        for item in p[group]:
            if "cue" in item:
                key = item["cue"]
                if key not in anchors or "start" in item or "end" in item:
                    raise ValueError(f"Use a known cue without absolute timing: {key}")
                at, end = anchors[key]
                delay = item.get("delay", 0)
                if type(delay) is not int or delay < 0 or at + delay >= end:
                    raise ValueError(f"Invalid cue delay: {key}")
                item["start"] = at + delay
                if group == "layers":
                    length = item.get("duration", end - item["start"])
                    if type(length) is not int or length < 1 or item["start"] + length > end:
                        raise ValueError(f"Layer exceeds shot: {key}")
                    item["end"] = item["start"] + length
            if group == "layers" and "motion" in item:
                motion = item["motion"]
                if not isinstance(motion, dict) or set(motion) - {"fadeIn", "fadeOut", "rise"}:
                    raise ValueError("Unknown motion setting")
                fade, tail, rise = [motion.get(k, 0) for k in ("fadeIn", "fadeOut", "rise")]
                if (any(type(x) is not int or x < 0 for x in (fade, tail, rise))
                        or fade + tail >= item["end"] - item["start"]
                        or rise > 1080 or (rise and not fade)):
                    raise ValueError("Leave at least one settled frame and pair rise with fadeIn")


def composite(index, prev, layer):
    start, end = layer["start"], layer["end"]
    source = f"[{index}:v]"
    graph = []
    y = "0"
    motion = layer.get("motion")
    if motion:
        fade, tail, rise = [motion.get(k, 0) for k in ("fadeIn", "fadeOut", "rise")]
        length = end - start
        filters = ["format=rgba", f"loop=loop={length-1}:size=1:start=0", "settb=1/30", "setpts=N"]
        if fade:
            filters.append(f"fade=in:s=0:n={fade}:alpha=1")
        if tail:
            filters.append(f"fade=out:s={length-tail-1}:n={tail}:alpha=1")
        if rise:
            y = f"'{rise}*pow(1-clip((n-{start})/{fade},0,1),3)'"
        filters.append(f"setpts=PTS+{start}")
        graph.append(source + ",".join(filters) + f"[m{index}]")
        source = f"[m{index}]"
    graph.append(f"{prev}{source}overlay=y={y}:enable='between(n,{start},{end-1})'[v{index}]")
    return graph
