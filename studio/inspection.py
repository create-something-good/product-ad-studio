"""Build a blank human inspection record for the actual edit boundaries."""
import hashlib
import json
from urllib.parse import urlsplit
from .core import TOTAL, digest, integer, required
from .lineage import local
from .render import edit_segments


def template(folder, project):
    rows = []
    start = 0
    for segment in edit_segments(project):
        end = start + segment["frames"]
        rows.append(dict(shot=segment["id"], start=start, endExclusive=end,
                         visibility="", observation="", connection="", passed=False,
                         scale="", pacing="", surroundings="", overlayCheck="",
                         physics=dict(frame=None, contact="", continuity="", passed=False)))
        start = end
    proof = [dict(benefit=c["benefit"], triggerFrame=None, resultFrame=None,
                  visualProof="", phoneCheck="")
             for c in project.get("claims", []) if c.get("supporting") is not True]
    return dict(sha256=digest(folder / "build/ad.mp4"), segments=rows, benefitProof=proof,
                factReview=dict(source="", productMarket="", mechanism="", conditions="",
                                claimsAndScreens="", sampleLabelsAbsent=False, recheck="", passed=False),
                tasteReview=dict(factsDigest="", composition="", pacing="", typography="",
                                 motionAndSound="", mobile="", recheck="", passed=False),
                physicsReview=dict(tasteDigest="", recheck="", passed=False),
                endCard=dict(logoSource="", displayName="", conditions="", motion="", passed=False))


def review_details(project, audit, expected):
    """Check recorded observations. The editor must still watch the export."""
    totals = dict.fromkeys(("wide", "medium", "close", "macro"), 0)
    approved_wide = set()
    offset = 0
    for shot in project["shots"]:
        pos = offset
        for part in shot.get("framing", []):
            end = pos + part["frames"]
            if part["scale"] == "wide" and str(part.get("wideApproval") or "").strip():
                approved_wide.update(range(pos, min(end, offset + shot["frames"])))
            pos = end
        offset += shot["frames"]
    for row in audit["segments"]:
        required(row, "scale pacing surroundings overlayCheck")
        start, end = row["start"], row["endExclusive"]
        scale = row["scale"]
        if scale not in totals:
            raise ValueError(f"Invalid framing scale at frame {start}")
        if scale == "wide" and not approved_wide.issuperset(range(start, end)):
            raise ValueError(f"Wide shot outside approved interval at frame {start}")
        totals[scale] += end - start
    proof = audit.get("benefitProof")
    claims = expected["benefitProof"]
    if not isinstance(proof, list) or len(proof) != len(claims):
        raise ValueError("Review each core benefit on the final timeline")
    for row, claim in zip(proof, claims):
        if not isinstance(row, dict) or row.get("benefit") != claim["benefit"]:
            raise ValueError("Match benefitProof to the approved core benefits in order")
        required(row, "visualProof phoneCheck")
        trigger, result = row.get("triggerFrame"), row.get("resultFrame")
        if not integer(trigger, 0, TOTAL - 1) or not integer(result, trigger, TOTAL - 1):
            raise ValueError(f"Check trigger and result frames for {claim['benefit']}")
    return totals


def check_facts(folder, project, audit):
    """Bind the second pass to the facts, advertised product and exact export."""
    if not isinstance(audit, dict) or audit.get("sha256") != digest(folder / "build/ad.mp4"):
        raise ValueError("Review the facts for this export")
    facts = audit.get("factReview")
    if not isinstance(facts, dict) or facts.get("passed") is not True:
        raise ValueError("Complete factReview before the Taste review")
    required(facts, "source productMarket mechanism conditions claimsAndScreens recheck")
    source = facts["source"].strip()
    if source.startswith("local:"):
        if not source[6:].strip():
            raise ValueError("Identify the local factReview source")
    else:
        url = urlsplit(source)
        if url.scheme not in ("http", "https") or not url.hostname:
            raise ValueError("Provide a factReview source URL or local: reference")
    if facts.get("sampleLabelsAbsent") is not True:
        raise ValueError("Remove generic sample labels and check the exported frames")
    evidence = [audit["sha256"], project["product"], project.get("displayName"),
                project.get("claims", []), facts]
    return hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()


def check_taste(audit, facts_digest):
    taste = audit.get("tasteReview")
    if not isinstance(taste, dict) or taste.get("passed") is not True:
        raise ValueError("Complete tasteReview on the fact-checked export")
    if taste.get("factsDigest") != facts_digest:
        raise ValueError("Run audit --check-facts and repeat tasteReview for these facts")
    required(taste, "composition pacing typography motionAndSound mobile recheck")


def taste_digest(audit, facts_digest):
    check_taste(audit, facts_digest)
    return hashlib.sha256(json.dumps(audit["tasteReview"], sort_keys=True).encode()).hexdigest()


def check_physics(audit, expected_digest):
    review = audit.get("physicsReview")
    if not isinstance(review, dict) or review.get("passed") is not True:
        raise ValueError("Complete physicsReview on the exported cut")
    if review.get("tasteDigest") != expected_digest:
        raise ValueError("Repeat physicsReview after the Taste review changes")
    required(review, "recheck")
    for row in audit["segments"]:
        start, end = row["start"], row["endExclusive"]
        note = row.get("physics")
        if not isinstance(note, dict) or note.get("passed") is not True:
            raise ValueError(f"Unresolved physics at frame {start}")
        if not integer(note.get("frame"), start, end - 1):
            raise ValueError(f"Check physics evidence within frames {start}–{end - 1}")
        required(note, "contact continuity")


def read_review(folder, project, *, strict):
    audit = json.loads(local(folder, "inspection.json").read_text(encoding="utf-8-sig"))
    totals = validate(folder, project, audit, strict=strict)
    return audit, totals


def validate(folder, project, audit, *, strict=True):
    expected = template(folder, project)
    if not isinstance(audit, dict) or audit.get("sha256") != expected["sha256"]:
        raise ValueError("Run audit for this export and complete visual inspection")
    rows = audit.get("segments")
    if not isinstance(rows, list) or len(rows) != len(expected["segments"]):
        raise ValueError("Inspect every edit segment")
    for row, ref in zip(rows, expected["segments"]):
        if not isinstance(row, dict) or any(row.get(k) != ref[k] for k in ("shot", "start", "endExclusive")):
            raise ValueError("Inspection timeline differs from edit")
        if row.get("passed") is not True or row.get("visibility") not in ("absent", "inScene", "graphic"):
            raise ValueError(f"Unresolved inspection at frame {ref['start']}")
        required(row, "observation connection")
        if row["visibility"] == "inScene":
            required(row, "anchor positionScale shapeDetails provenance")
    card = audit.get("endCard")
    if not isinstance(card, dict) or card.get("passed") is not True:
        raise ValueError("Inspect the end card")
    required(card, "logoSource displayName conditions motion")
    if card["displayName"] != project.get("displayName", project["product"]):
        raise ValueError("Use the full project product name")
    if strict:
        totals = review_details(project, audit, expected)
        check_physics(audit, taste_digest(audit, check_facts(folder, project, audit)))
        return totals
