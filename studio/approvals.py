"""Versioned production sign-offs. Record only an explicit decision on the shown work."""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from .core import digest, framing_totals, required, save
from .lineage import local, verify_take
from .access import require_access
from .benefits import check_script, selected

STAGES = ("benefits", "concept", "storyboard", "images", "takes", "facts", "taste", "physics")


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def validate_benefits(p):
    """Check new storyboards while keeping prior sign-offs readable."""
    seen = {key: set() for key in ("benefit", "question", "proof")}
    for claim in p["claims"]:
        if claim.get("supporting") is True:
            continue
        required(claim, "benefit question proof source shot motion limits")
        if not re.match(r"^(?:local:|https?://)\S+", claim["source"]):
            raise ValueError("Provide a product source URL or local: reference")
        for key, values in seen.items():
            value = re.sub(r"[\W_]+", "", claim[key].casefold())
            if not value or value in values:
                raise ValueError(f"Duplicate or empty core {key}")
            values.add(value)
    if not 2 <= len(seen["benefit"]) <= 3:
        raise ValueError("Choose 2–3 core benefits. Mark any additional evidence as supporting.")


def evidence(folder, p, stage):
    if stage == "benefits":
        selected(p)
        return [p["product"], p.get("displayName", p["product"]), p["audience"], p["benefitSelection"]]
    if stage == "concept":
        creative = p["creative"]
        required(creative, "choice hook audienceGoal")
        if (not isinstance(creative["options"], dict) or len(creative["options"]) < 2
                or creative["choice"] not in creative["options"]
                or any(not isinstance(v, str) or not v.strip() for v in creative["options"].values())):
            raise ValueError("Present two creative routes and record the selected option")
        if any(p[k].startswith("填写") for k in ("audience", "benefit", "evidence")):
            raise ValueError("Complete the concept before approval")
        return [p["product"], p["benefit"], p["audience"], p["evidence"], creative]
    if stage == "storyboard":
        for shot in p["shots"]:
            required(shot, "scene camera prompt first last")
        for item in p["claims"]:
            required(item, "benefit source proof shot")
            if item["shot"] not in {s["id"] for s in p["shots"]}:
                raise ValueError("Link each claim to a visible shot")
        if not p["claims"]:
            raise ValueError("No selling point evidence")
        return [p.get("displayName", p["product"]), p["claims"], [{k:v for k,v in s.items() if k not in ("take", "file")} for s in p["shots"]]]
    if stage == "images":
        from .direction import reviewed
        from .ark import seconds
        reviewed(folder, p)
        from .proof import validate_proof
        validate_proof(p, json.loads(local(folder, "direction.json").read_text(encoding="utf-8-sig")))
        required(p, "model")
        return [p["model"], p["comparison"], digest(local(folder, "direction.json")),
                [(s["id"], s.get("take", "v1"), seconds(s)) for s in p["shots"]]]
    if stage == "takes":
        return [verify_take(folder, shot) for shot in p["shots"]]
    if stage in ("facts", "taste"):
        from .inspection import check_facts, taste_digest
        audit = json.loads(local(folder, "inspection.json").read_text(encoding="utf-8-sig"))
        facts = check_facts(folder, p, audit)
        if stage == "facts":
            return [facts, p, [digest(local(folder, item["file"])) for item in p["layers"] + p["audio"]]]
        return taste_digest(audit, facts)
    if stage == "physics":
        from .music import verify_music
        verify_music(folder, p)
        report = json.loads(local(folder, "consumer-review.json").read_text(encoding="utf-8-sig"))
        required(report, "product problem difference recall nextAction")
        movie = digest(local(folder, "build/ad.mp4"))
        if report.get("sha256") != movie:
            raise ValueError("Review this exact cut before approval")
        from .inspection import read_review
        audit, _ = read_review(folder, p, strict=True)
        return [movie, report, audit, p, [digest(local(folder, x["file"])) for x in p["layers"] + p["audio"]]]
    raise ValueError("Unknown review stage")


def check(folder, p, stage, record=None):
    # Legacy command spelling never bypasses the three separate review sign-offs.
    if stage == "cut":
        stage = "physics"
    previous = ""
    stages = STAGES[:STAGES.index(stage)+1]
    # Keep the original signature chain for local review of already approved takes.
    # A new pitch, script, frame approval or paid submission always requires the current upstream approvals.
    if (stage in ("takes", "facts", "taste", "physics") and "benefitSelection" not in p
            and (folder / ".approvals/takes.json").is_file()
            and not (folder / ".approvals/benefits.json").exists()
            and (record is None or stage != "takes")):
        stages = stages[1:]
    for current in stages:
        path = folder / ".approvals" / (current + ".json")
        if current == stage and record is not None:
            reply = record.strip()
            if not reply:
                raise ValueError("An explicit user decision is required")
            if current == "benefits":
                selected(p, reply)
            if current == "storyboard":
                check_script(p)
                validate_benefits(p)
                framing_totals(p)
            if current == "images":
                from .proof import validate_scale
                validate_scale(json.loads(local(folder, "direction.json").read_text(encoding="utf-8-sig")))
            key = fingerprint([previous, evidence(folder, p, current)])
            data = dict(stage=current, version=key, reply=reply,
                        at=datetime.now(timezone.utc).isoformat())
            save(path, json.dumps(data, ensure_ascii=False, indent=2))
            return key
        if not path.is_file():
            raise ValueError(f"Await explicit user approval for {current}")
        data = json.loads(path.read_text(encoding="utf-8"))
        required(data, "reply at")
        key = fingerprint([previous, evidence(folder, p, current)])
        if data.get("stage") != current or data.get("version") != key:
            raise ValueError(f"{current} changed. Get fresh user approval")
        previous = fingerprint(data)
    return previous


def before_submit(folder, p, shot, take):
    check(folder, p, "images")
    require_access("new")
    if os.environ.get("ARK_MODEL") != p["model"] or take != shot.get("take", "v1"):
        raise ValueError("Only the approved model and take may be submitted")
