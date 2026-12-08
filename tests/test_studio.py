import argparse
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
        ref.write_bytes(b"input fixture")
        self.args = argparse.Namespace(
            shot="switch",
            take="v1",
            first=ref,
            last=None,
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
