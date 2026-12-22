"""Optional, one-take-at-a-time Ark adapter. No third-party API proxy."""

import base64
import json
import os
import re
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path
from .direction import reviewed
from .access import require_access
from .lineage import check_frames, record_download
from .core import FPS, digest, save, stream

API = "https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks"


def request(task="", payload=None):
    require_access("resume" if task else "new")
    token = os.environ["ARK_API_KEY"]
    if task and not re.fullmatch(r"[a-zA-Z0-9_-]+", task):
        raise ValueError("Invalid Ark task id")
    req = urllib.request.Request(
        API + ("/" + task if task else ""),
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as result:
            return json.load(result)
    except urllib.error.HTTPError as err:
        if err.code in (401, 403):
            scope = "the original task" if task else "the approved Seedance model"
            raise ValueError(
                f"Ark HTTP {err.code}. Can your admin verify the Ark key and access to {scope}? "
                "Keep the key private. Check task status in Ark before retrying."
            ) from None
        try:
            detail = json.loads(err.read()).get("error", {})
        except (ValueError, AttributeError):
            detail = {}
        raise ValueError(
            f"Ark HTTP {err.code} {detail.get('code')}: {str(detail.get('message')).replace(token, '[redacted]')[:300]}"
        ) from None


def reference(file):
    if (
        file.suffix.lower() not in {".png", ".jpg", ".jpeg"}
        or file.stat().st_size > 15 * 1024 * 1024
    ):
        raise ValueError("Use a PNG or JPEG reference under 15 MiB")
    mime = "image/png" if file.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(file.read_bytes()).decode()


def seconds(shot):
    minimum = max(4, (shot["frames"] + shot.get("inFrame", 0) + FPS - 1) // FPS)
    value = shot.get("generateSeconds", minimum)
    if type(value) is not int or value < minimum:
        raise ValueError("Generation duration does not cover the selected edit")
    return value


def generate(folder, p, args):
    shot = next((s for s in p["shots"] if s["id"] == args.shot), None)
    if not shot or not re.fullmatch(r"[a-zA-Z0-9_-]+", args.take):
        raise ValueError("Unknown shot or invalid take name")
    state = folder / ".ark" / shot["id"] / args.take
    video = folder / "takes" / shot["id"] / (args.take + ".mp4")
    duration = seconds(shot)
    if not args.resume:
        if not args.first or not args.first.is_file():
            raise ValueError("Provide --first path/to/reference.png")
        key = reviewed(folder, p)
        if not args.last or any(frame.resolve() != (folder / shot[role]).resolve()
                                for frame, role in ((args.first, "first"), (args.last, "last"))):
            raise ValueError("Use both reviewed first and last frames")
        lineage = check_frames(folder, args.first, args.last)
        model = os.environ.get("ARK_MODEL", "")
        summary = {
            "direction": key,
            "lineage": lineage,
            "model": model or "<set ARK_MODEL>",
            "shot": shot["id"],
            "duration": duration,
            "resolution": "720p",
            "first": digest(args.first),
            "last": digest(args.last) if args.last else None,
            "prompt": shot.get("prompt", shot["action"])
            + " "
            + shot["check"]
            + " Single uninterrupted take. No lettering or soundtrack.",
        }
        if not args.submit:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return
        from .approvals import before_submit
        before_submit(folder, p, shot, args.take)
        content = [{"type": "text", "text": summary["prompt"]}]
        for role, path in (("first_frame", args.first), ("last_frame", args.last)):
            if path:
                content.append(
                    {
                        "type": "image_url",
                        "role": role,
                        "image_url": {"url": reference(path)},
                    }
                )
        # Exclusive creation prevents duplicate paid requests even after a network timeout.
        state.parent.mkdir(parents=True, exist_ok=True)
        if state.exists() or video.exists():
            raise ValueError(
                "Take already reserved. Use --resume; inspect Ark console if task ID is missing."
            )
        state.mkdir()
        save(state / "request.json", json.dumps(summary, indent=2, ensure_ascii=False))
        response = request(
            payload={
                "model": model,
                "content": content,
                "resolution": "720p",
                "duration": duration,
                "generate_audio": False,
                "watermark": False,
            }
        )
        save(state / "task.txt", response["id"])
    if video.exists():
        stream(video, "video")
        print(video)
        return
    id_file = state / "task.txt"
    if not id_file.is_file():
        raise ValueError(
            f"No saved task ID. Look up the submitted take in Ark, then save its ID in {id_file} and resume."
        )
    task = id_file.read_text().strip()
    deadline = time.monotonic() + args.wait
    while True:
        status = request(task)
        phase = status["status"]
        print(task, phase, flush=True)
        if phase == "succeeded":
            url = status["content"]["video_url"]
            if not url.startswith("https://"):
                raise ValueError("Expected an HTTPS result URL")
            video.parent.mkdir(parents=True, exist_ok=True)
            import tempfile

            with tempfile.TemporaryDirectory(dir=video.parent) as tmp:
                temp = Path(tmp) / "take.mp4"
                with (
                    urllib.request.urlopen(url, timeout=120) as src,
                    temp.open("wb") as dst,
                ):
                    shutil.copyfileobj(src, dst)
                _, length = stream(temp, "video")
                if length + 0.001 < (shot["frames"] + shot.get("inFrame", 0)) / FPS:
                    raise ValueError("Generated take shorter than cut")
                temp.replace(video)
            record_download(state, task, video, status)
            print(video)
            return
        if phase not in ("queued", "running", "pending"):
            raise ValueError(
                f"Ark task ended with status {phase}. Check its detail in the console."
            )
        if time.monotonic() >= deadline:
            print("Task continues on Ark. Use --resume with the same shot and take.")
            return
        time.sleep(min(10, max(0, deadline - time.monotonic())))
