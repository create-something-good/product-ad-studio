from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from studio.core import digest
from studio.music import duck_effects, excerpt, verify_music


class MusicTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("track", "terms"):
            (self.root / name).write_text(name)
        self.rights = dict(kind="stock", title="Example", artist="Composer",
                           source="https://example.org/track", license="Example terms",
                           licenseUrl="https://example.org/terms", checkedOn="2026-12-21",
                           placement="Online ad", credit="Included in video",
                           edits="Trim and fade", evidence="terms", freeCommercial=True,
                           adsAllowed=True, editingAllowed=True,
                           recordingSha256=digest(self.root / "track"),
                           evidenceSha256=digest(self.root / "terms"))
        self.cue = dict(role="music", file="track", start=0, rights=self.rights)
        self.p = dict(audio=[self.cue])

    def test_music_and_non_music(self):
        verify_music(self.root, self.p)
        verify_music(self.root, dict(audio=[dict(role="sfx")]))
        verify_music(self.root, dict(audio=[]))

    def test_reject_missing_or_unsuitable_rights(self):
        for bad in [None, {}, dict(self.rights, kind="generated"), dict(self.rights, adsAllowed=False),
                    dict(self.rights, checkedOn="unknown"), dict(self.rights, licenseUrl="no"),
                    dict(self.rights, editingAllowed=False), dict(self.rights, freeCommercial=False)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify_music(self.root, dict(audio=[dict(self.cue, rights=bad)]))

    def test_evidence_and_recording_are_bound(self):
        for name in ("track", "terms"):
            path = self.root / name
            path.write_text("changed")
            with self.assertRaisesRegex(ValueError, "changed music"):
                verify_music(self.root, self.p)
            path.write_text(name)

    def test_trim_and_fade_to_actual_end(self):
        cue = dict(self.cue, start=30, inSeconds=5, fadeInSeconds=.02, fadeOutSeconds=.4)
        self.assertIn("st=13.600000", excerpt(cue, 100))
        self.assertIn("st=4.600000", excerpt(cue, 10))
        for source in (5, 5.1, float("nan")):
            with self.assertRaises(ValueError):
                excerpt(cue, source)
        with self.assertRaises(ValueError):
            excerpt(dict(cue, inSeconds=-1), 100)

    def test_ducking_does_not_stack(self):
        self.assertEqual(duck_effects([]), "")
        self.assertIn("max(", duck_effects([(1, 1.4), (1.3, 1.5)]))
