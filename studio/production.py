"""Run the whole approved shot list, with a read-only default and resumable jobs."""
import json
import os
import re
from argparse import Namespace
from .ark import generate, reference, seconds
from .core import board, save
from .lineage import check_frames, local, verify_take
from .render import render
from .direction import reviewed


def produce(folder, p, args):
    if p.get("production") != "seedance":
        raise ValueError("Set production to seedance in project.json")
    reviewed(folder, p)
    jobs = []
    pending = 0
    for shot in p["shots"]:
        sid = shot["id"]
        take = shot.get("take", "v1")
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", take) or shot["file"] != f"takes/{sid}/{take}.mp4":
            raise ValueError(f"{sid}: choose a matching take and file")
        first = local(folder, shot["first"])
        last = local(folder, shot["last"]) if shot.get("last") else None
        proof = check_frames(folder, first, last)
        reference(first)
        if last:
            reference(last)
        state = folder / ".ark" / sid / take
        duration = seconds(shot)
        if state.exists():
            if not (state / "task.txt").is_file():
                raise ValueError(f"{sid}: reserved without task ID. Reconcile in Ark first.")
            saved = json.loads((state / "request.json").read_text(encoding="utf-8"))
            if (saved.get("lineage") != proof or saved["duration"] < duration
                    or not saved["prompt"].startswith(shot["prompt"] + " " + shot["check"] + " ")):
                raise ValueError(f"{sid}: references or length changed. Choose a new take.")
        else:
            if (folder / shot["file"]).exists():
                raise ValueError(f"{sid}: untracked video at output path")
            pending += duration
        jobs.append(Namespace(shot=sid, take=take, first=first, last=last,
                              resume=state.exists(), submit=not state.exists(), wait=0))
        print(sid, take, duration, "resume" if state.exists() else "new")
    save(folder / "storyboard.md", board(p))
    print(f"New generation: {pending} seconds")
    if not (args.submit or args.resume):
        return
    if pending and (not args.submit or pending > args.max_seconds):
        raise ValueError("No submission. Check unsubmitted shots and --max-seconds.")
    if pending:
        from .approvals import before_submit
        for job, shot in zip(jobs, p["shots"]):
            if job.submit:
                before_submit(folder, p, shot, job.take)
    if pending and not (os.environ.get("ARK_API_KEY") and os.environ.get("ARK_MODEL")):
        raise ValueError("Set ARK_API_KEY and ARK_MODEL in the calling process")
    for job in jobs:
        if job.submit:
            generate(folder, p, job)
    for job in jobs:
        job.submit, job.resume, job.wait = False, True, args.wait
        generate(folder, p, job)
    if not all((folder / s["file"]).is_file() for s in p["shots"]):
        raise ValueError("Generation pending. Run produce --resume later.")
    for shot in p["shots"]:
        verify_take(folder, shot)
    if p.get("stagedReview") or (folder / ".approvals").exists():
        from .approvals import check
        if not (folder / ".approvals/takes.json").is_file():
            print("Review all generated takes with the user before editing.")
            return
        check(folder, p, "takes")
    if not p["layers"]:
        print("Takes ready. Inspect movement, add benefit and product layers, then run produce --resume.")
        return
    print(render(folder, p))
