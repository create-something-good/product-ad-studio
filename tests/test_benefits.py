import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from studio.__main__ import main
from studio.approvals import check
from studio.benefits import question
from studio.core import save


class BenefitChoiceTests(unittest.TestCase):
    def cli(self, command, *args):
        with patch("sys.argv", ["studio", command, str(self.folder), *args]), \
                redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
            main()
        return out.getvalue()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "new"
        self.cli("init", "--product", "Reading light")
        self.path = self.folder / "project.json"
        self.p = json.loads(self.path.read_text(encoding="utf-8"))
        self.p["audience"] = "Night readers"
        self.menu = self.p["benefitSelection"]
        self.menu.update(market="US", candidates={
            "light": dict(benefit="Light the page", source="local:spec", limits="Needs power"),
            "aim": dict(benefit="Aim the light", source="local:guide", limits="One hinge"),
        }, options={"A": ["light", "aim"], "B": ["aim", "light"]},
            recommended="B", reason="Readers want to avoid glare.")
        save(self.path, json.dumps(self.p))

    def test_prompt_and_recommendation_do_not_approve_or_write_a_script(self):
        preview = self.cli("benefits")
        self.assertLess(preview.index("B |"), preview.index("A |"))
        self.assertFalse((self.folder / ".approvals").exists())
        for args in [("plan",), ("confirm", "concept", "--reply", "A")]:
            with self.assertRaisesRegex(ValueError, "approval for benefits"):
                self.cli(*args)
        self.assertFalse((self.folder / "storyboard.md").exists())

    def test_only_the_actual_choice_advances_to_concept(self):
        with self.assertRaisesRegex(ValueError, "choice"):
            self.cli("confirm", "benefits", "--reply", "A")
        self.menu["choice"] = "A"
        save(self.path, json.dumps(self.p))
        for reply in ("", "B", "Continue", "A or B", "A+B"):
            with self.assertRaises(ValueError):
                self.cli("confirm", "benefits", "--reply", reply)
        self.cli("confirm", "benefits", "--reply", "A｜Light the page + Aim the light")
        self.cli("gate", "benefits")
        with self.assertRaisesRegex(ValueError, "approval for concept"):
            self.cli("plan")
        self.p.update(benefit="Read comfortably", evidence="local:spec",
                      creative=dict(options={"A": "Desk", "B": "Bed"}, choice="B",
                                    hook="Book", audienceGoal="Read late"))
        check(self.folder, self.p, "concept", "B")
        self.p["claims"] = [dict(self.menu["candidates"][k], shot="action", proof=k,
                                 question=k, motion=k) for k in self.menu["options"]["A"]]
        save(self.path, json.dumps(self.p))
        self.cli("plan")
        self.assertTrue((self.folder / "storyboard.md").is_file())
        self.p["claims"][0]["limits"] = "Works without power"
        save(self.path, json.dumps(self.p))
        with self.assertRaisesRegex(ValueError, "approved benefits"):
            self.cli("plan")
        self.menu["market"] = "UK"
        with self.assertRaisesRegex(ValueError, "benefits changed"):
            check(self.folder, self.p, "concept")

    def test_broken_choices_and_sources(self):
        for ids in [["aim", "aim"], ["aim"], ["light", "missing"], ["aim", "light"]]:
            self.menu["options"]["A"] = ids
            with self.assertRaises(ValueError):
                question(self.p)
        self.menu["options"]["A"] = ["light", "aim"]
        self.menu["candidates"]["light"]["source"] = "unverified"
        with self.assertRaisesRegex(ValueError, "source"):
            question(self.p)
