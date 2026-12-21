"""Director checks on physical plausibility and model-specific evidence."""
from .core import required


def validate_scale(notes):
    """Require a documented visual comparison for new image approvals."""
    scale = notes.get("productScale")
    if not isinstance(scale, dict):
        raise ValueError("Missing productScale review")
    required(scale, "dimensions source anchor comparison")
    if not scale["source"].startswith(("https://", "http://", "local:")):
        raise ValueError("Document the scale source URL or local: asset reference")


def validate_proof(p, notes):
    comparison = p.get("comparison", {})
    required(comparison, "baseline source shared difference proofShot observable limits")
    scenes = {shot["id"] for shot in p["shots"]}
    proof = comparison["proofShot"]
    if proof not in scenes or proof not in {claim["shot"] for claim in p["claims"]}:
        raise ValueError("Link the upgrade to a shot with a supported claim")
    if comparison["shared"].strip().lower() == comparison["difference"].strip().lower():
        raise ValueError("Distinguish common behavior from the upgrade")
    if not comparison["source"].startswith(("https://", "http://", "local:")):
        raise ValueError("Document the baseline source URL or local: asset reference")
    checks = notes.get("realism", {})
    if set(checks) != scenes:
        raise ValueError("Review physical realism for each shot")
    for sid in scenes:
        required(checks[sid], "scale mounting light motion continuity risk")
    required(notes, "upgradeReview")
