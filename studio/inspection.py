"""Build a blank human inspection record for the actual edit boundaries."""
from .core import digest, required
from .render import edit_segments


def template(folder, project):
    rows = []
    start = 0
    for segment in edit_segments(project):
        end = start + segment["frames"]
        rows.append(dict(shot=segment["id"], start=start, endExclusive=end,
                         visibility="", observation="", connection="", passed=False))
        start = end
    return dict(sha256=digest(folder / "build/ad.mp4"), segments=rows,
                endCard=dict(logoSource="", displayName="", conditions="", motion="", passed=False))


def validate(folder, project, audit):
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
