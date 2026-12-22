"""Offline guidance. Never read other projects, print values or probe billing."""
import os


def missing(mode):
    names = {"new": ("ARK_API_KEY", "ARK_MODEL"), "resume": ("ARK_API_KEY",), "local": ()}
    return [name for name in names[mode] if not os.getenv(name, "").strip()]


def guidance(mode):
    if mode == "local":
        return "Edit or export existing footage locally with FFmpeg. No generation API is needed."
    if mode == "resume":
        notes = ["Use Volcengine Ark access to the original video task. Resume with --resume."]
    else:
        notes = [
            "For new footage, use an approved image editor such as Codex imagegen for keyframes.",
            "We recommend the Volcengine Ark video generation API with Seedance 2.5 Flash "
            "if enabled for first and last frames at 720p. Otherwise ask for a compatible Seedance endpoint.",
            "Paid generation requires approval of the frames, model and maximum raw seconds.",
        ]
    needs = missing(mode)
    if needs:
        notes.append("Can you or your admin configure these in the calling process?")
        if "ARK_API_KEY" in needs:
            notes.append("ARK_API_KEY - an authorized Ark API key, supplied through a secret manager.")
        if "ARK_MODEL" in needs:
            notes.append("ARK_MODEL - the enabled model or endpoint ID for this account.")
        notes.append("Keep keys out of chat, email and Git.")
    else:
        notes.append("Required settings are present. Access and billing remain unverified.")
    notes.append("Offline check only. No network request or charge.")
    return "\n".join(notes)


def require_access(mode):
    if missing(mode):
        raise ValueError(guidance(mode))
