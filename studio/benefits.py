"""The shopper outcomes and priority chosen before scripting."""
import re
from .core import required


def choices(p):
    menu = p.get("benefitSelection")
    if not isinstance(menu, dict):
        raise ValueError("Prepare benefitSelection before pitching")
    required(menu, "market recommended reason")
    if p["audience"].startswith("填写"):
        raise ValueError("Identify the audience for this offer")
    candidates = menu.get("candidates")
    if not isinstance(candidates, dict) or len(candidates) < 2:
        raise ValueError("Find at least two verified benefits or report the evidence gap")
    seen = set()
    for name, item in candidates.items():
        if not name.strip() or not isinstance(item, dict):
            raise ValueError("Provide a benefit and its evidence")
        required(item, "benefit source limits")
        normalized = re.sub(r"[\W_]+", "", item["benefit"].casefold())
        if not normalized or normalized in seen:
            raise ValueError("Duplicate or empty benefit candidate")
        seen.add(normalized)
        if not re.fullmatch(r"(?:local:\s*\S.*|https?://[^/\s]\S*)", item["source"]):
            raise ValueError("Provide a benefit source URL or local: reference")
    options = menu.get("options")
    if (not isinstance(options, dict) or len(options) < 2
            or menu["recommended"] not in options):
        raise ValueError("Offer at least two benefit options and recommend one")
    priorities = set()
    for key, ids in options.items():
        if (not re.fullmatch("[A-Z]", key) or not isinstance(ids, list)
                or not 2 <= len(ids) <= 3
                or any(not isinstance(k, str) or k not in candidates for k in ids)
                or len(ids) != len(set(ids))):
            raise ValueError("Each option needs a lead and one or two distinct supporting benefits")
        priority = (ids[0], frozenset(ids[1:]))
        if priority in priorities:
            raise ValueError("Offer different benefit combinations or lead benefits")
        priorities.add(priority)
    return menu


def question(p):
    menu = choices(p)
    candidates = menu["candidates"]
    first = menu["recommended"]
    lines = [f"{p['product']} · {menu['market']} · {p['audience']}",
             "Which benefit should lead? The others support it."]
    for key in sorted(menu["options"], key=lambda k: (k != first, k)):
        labels = [candidates[x]["benefit"] for x in menu["options"][key]]
        tag = " (recommended)" if key == first else ""
        lines.append(f"{key} | {labels[0]}{tag} + " + " + ".join(labels[1:]))
    lines.append(menu["reason"])
    lines.extend(f"{c['benefit']} · {c['limits']} · {c['source']}" for c in candidates.values())
    return "\n".join(lines)


def selected(p, reply=None):
    menu = choices(p)
    key = menu.get("choice")
    if not isinstance(key, str) or key not in menu["options"]:
        raise ValueError("Wait for the user's benefit choice")
    if reply is not None:
        # Accept a button label or an explicit letter. Ambiguous prose needs clarification.
        match = re.fullmatch(r"(?:我?选(?:择)?\s*)?([A-Z])(?:\s*[|｜]\s*.+)?[。.!！]?", reply, re.I)
        if not match or match[1].upper() != key:
            raise ValueError("Confirm the chosen benefit option by its letter or button label")
    return [menu["candidates"][i] for i in menu["options"][key]]


def check_script(p):
    fields = ("benefit", "source", "limits")
    approved = selected(p)
    actual = [c for c in p["claims"] if c.get("supporting") is not True]
    if len(actual) != len(approved) or any(
        claim.get(field) != candidate[field]
        for claim, candidate in zip(actual, approved) for field in fields
    ):
        raise ValueError("Match the approved benefits, order, sources and limits before scripting")
