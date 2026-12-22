import io
import os
import unittest
import urllib.error
from contextlib import redirect_stdout
from unittest.mock import patch

from studio.__main__ import main
from studio.access import guidance, missing
from studio.approvals import before_submit
from studio.ark import request


class FirstUseTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {}, clear=True)
        env.start()
        self.addCleanup(env.stop)

    @patch("urllib.request.urlopen")
    def test_setup_is_offline_without_a_project(self, network):
        out = io.StringIO()
        with patch("sys.argv", ["studio", "setup"]), redirect_stdout(out):
            main()
        for item in ("Seedance", "ARK_API_KEY", "ARK_MODEL"):
            self.assertIn(item, out.getvalue())
        network.assert_not_called()

    def test_only_request_missing_settings(self):
        os.environ.update(ARK_MODEL="private-endpoint", ARK_API_KEY="  ")
        self.assertEqual(missing("new"), ["ARK_API_KEY"])
        self.assertNotIn("ARK_MODEL", guidance("new"))
        os.environ["ARK_API_KEY"] = "secret-token"
        self.assertFalse(missing("new"))
        for mode in ("new", "resume", "local"):
            for value in ("private-endpoint", "secret-token"):
                self.assertNotIn(value, guidance(mode))
        del os.environ["ARK_MODEL"]
        self.assertEqual(missing("new"), ["ARK_MODEL"])
        self.assertNotIn("ARK_API_KEY", guidance("new"))
        self.assertFalse(missing("resume"))

    @patch("urllib.request.urlopen")
    def test_local_and_remote_resume_have_different_needs(self, network):
        self.assertFalse(missing("local"))
        self.assertNotIn("ARK_", guidance("local"))
        with self.assertRaisesRegex(ValueError, "ARK_API_KEY") as err:
            request("existing-task")
        self.assertNotIn("ARK_MODEL", str(err.exception))
        network.assert_not_called()

    @patch("studio.approvals.check")
    def test_submission_needs_both_settings_after_approval(self, approval):
        with self.assertRaisesRegex(ValueError, "ARK_API_KEY") as err:
            before_submit(None, {}, {}, "v1")
        self.assertIn("ARK_MODEL", str(err.exception))
        approval.assert_called_once_with(None, {}, "images")

    @patch("urllib.request.urlopen")
    def test_denied_access_never_echoes_provider_details(self, network):
        os.environ["ARK_API_KEY"] = "secret-token"
        for code in (401, 403):
            network.side_effect = urllib.error.HTTPError(
                "https://example.com", code, "secret-token", {}, io.BytesIO(b"secret-token")
            )
            with self.assertRaisesRegex(ValueError, "original task") as err:
                request("existing-task")
            self.assertNotIn("secret-token", str(err.exception))
