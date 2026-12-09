import argparse
import json
from PIL import Image
from studio.core import digest, save
from studio.direction import prepare
from studio.production import produce
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import ark
from studio.core import ROOT, board, project, validate


class TimelineTests(unittest.TestCase):
    def setUp(self):
        self.product = project(ROOT / "examples" / "desk-light")

    def test_both_products_reach_end_of_fifteen_seconds(self):
        for example in ("t300", "desk-light"):
            self.assertIn("15.00s", board(project(ROOT / "examples" / example)))

    def test_rejects_one_extra_frame(self):
        self.product["shots"][0]["frames"] += 1
        with self.assertRaisesRegex(ValueError, "451"):
            validate(self.product)

    def test_duplicate_id_rejected(self):
        self.product["shots"][1]["id"] = self.product["shots"][0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate(self.product)

    def test_overlay_end_and_cue_start_use_different_bounds(self):
        self.product["layers"][0]["end"] = 450
        validate(self.product)
        self.product["audio"][0]["start"] = 450
        with self.assertRaisesRegex(ValueError, "audio"):
            validate(self.product)


class ShotJobTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.product = project(ROOT / "examples" / "desk-light")
        ref = self.folder / "first.png"
        last = self.folder / "last.png"
        source = self.folder / "source.png"
        records = {}
        Image.new("RGB", (160, 90), "gray").save(source)
        for file, color in [(ref, "blue"), (last, "green")]:
            Image.new("RGB", (160, 90), color).save(file)
            records[file.name] = dict(source="source.png", origin="test fixture", sourceKind="scene-photo",
                                      sourceSha256=digest(source), method="image-to-image", editTool="fixture",
                                      editPrompt=color, frameSha256=digest(file), reviewed=True)
        save(self.folder / "references/lineage.json", json.dumps(records))
        self.product["production"] = "seedance"
        for shot in self.product["shots"]:
            shot.update(first=ref.name, last=last.name, camera="fixed", prompt="Hold",
                        file=f"takes/{shot['id']}/v1.mp4")
        prepare(self.folder, self.product)
        notes = json.loads((self.folder / "review-template.json").read_text())
        notes.update(scene="Same lamp", story="The lamp turns on", camera="Fixed axis")
        save(self.folder / "direction.json", json.dumps(notes))
        self.args = argparse.Namespace(
            shot="switch",
            take="v1",
            first=ref,
            last=last,
            submit=False,
            resume=False,
            wait=0,
        )
        self.env = patch.dict(
            "os.environ", {"ARK_MODEL": "test-model", "ARK_API_KEY": "test-only"}
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def run_job(self):
        ark.generate(self.folder, self.product, self.args)

    def test_preview_has_no_network_or_state(self):
        with patch.object(ark, "request") as request:
            self.run_job()
            request.assert_not_called()
        self.assertFalse((self.folder / ".ark").exists())

    def test_timeout_and_resume_do_not_post_twice(self):
        self.args.submit = True
        with patch.object(
            ark, "request", side_effect=[{"id": "test-id"}, {"status": "running"}]
        ) as api:
            self.run_job()
            payload = api.call_args_list[0].kwargs["payload"]
            self.assertEqual(payload["content"][1]["role"], "first_frame")
            self.assertEqual(payload["duration"], 4)
            self.assertEqual(payload["content"][2]["role"], "last_frame")
            self.assertNotIn("ratio", payload)
            self.assertFalse(payload["generate_audio"])
        with patch.object(ark, "request") as api:
            with self.assertRaisesRegex(ValueError, "reserved"):
                self.run_job()
            api.assert_not_called()
        self.args.submit, self.args.resume = False, True
        with patch.object(ark, "request", return_value={"status": "running"}) as api:
            self.run_job()
            api.assert_called_once_with("test-id")

    def test_ambiguous_submission_preserves_reservation(self):
        self.args.submit = True
        with patch.object(ark, "request", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.run_job()
        with patch.object(ark, "request") as api:
            with self.assertRaisesRegex(ValueError, "reserved"):
                self.run_job()
            api.assert_not_called()

    def test_new_direction_invalidates_review_before_charge(self):
        self.product["shots"][-1]["camera"] = "Dolly"
        self.args.submit = True
        with patch.object(ark, "request") as api, self.assertRaisesRegex(ValueError, "changed"):
            self.run_job()
        api.assert_not_called()

    def test_no_single_frame_or_substituted_input(self):
        self.args.submit = True
        with patch.object(ark, "request") as api:
            for last in (None, self.args.first):
                self.args.last = last
                with self.assertRaises(ValueError):
                    self.run_job()
        api.assert_not_called()

    def test_changed_source_blocks_all_shots(self):
        (self.folder / "source.png").write_bytes(b"changed")
        with patch.object(ark, "request") as api, self.assertRaisesRegex(ValueError, "changed"):
            produce(self.folder, self.product, self.args)
        api.assert_not_called()

    def test_cap_and_resume_cannot_submit(self):
        self.args.max_seconds = 1
        with patch.object(ark, "request") as api:
            for self.args.submit, self.args.resume in [(True, False), (False, True)]:
                with self.assertRaisesRegex(ValueError, "No submission"):
                    produce(self.folder, self.product, self.args)
        api.assert_not_called()

    def test_missing_review_never_calls_provider(self):
        (self.folder / "direction.json").unlink()
        self.args.submit = True
        with patch.object(ark, "request") as api, self.assertRaises(ValueError):
            self.run_job()
        api.assert_not_called()

    def test_text_only_lineage_never_calls_provider(self):
        manifest = self.folder / "references/lineage.json"
        data = json.loads(manifest.read_text())
        data["last.png"]["method"] = "text-to-image"
        save(manifest, json.dumps(data))
        self.args.submit = True
        with patch.object(ark, "request") as api, self.assertRaises(ValueError):
            self.run_job()
        api.assert_not_called()

    def test_reused_first_frame_blocked_at_board(self):
        self.product["shots"][0]["last"] = "first.png"
        with self.assertRaisesRegex(ValueError, "separate"):
            prepare(self.folder, self.product)

    def test_mismatched_edit_length_rejected(self):
        from studio.render import edit_segments
        self.product["edits"] = {"switch": [{"frames": 1}]}
        with self.assertRaisesRegex(ValueError, "exactly"):
            list(edit_segments(self.product))
