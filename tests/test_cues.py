import copy
import unittest
from studio.cues import resolve, composite
from studio.approvals import validate_benefits


class Cues(unittest.TestCase):
    def setUp(self):
        self.p = dict(shots=[dict(id="a", frames=80), dict(id="b", frames=370)],
                      cues={"hit": dict(shot="b", frame=12)},
                      layers=[dict(cue="hit", delay=9, duration=60, motion=dict(fadeIn=6, fadeOut=5, rise=18))],
                      audio=[dict(cue="hit")])

    def test_shift_shot_and_lock_sound_and_label(self):
        for shift in (0, 15):
            p = copy.deepcopy(self.p)
            p["shots"][0]["frames"] += shift
            p["shots"][1]["frames"] -= shift
            resolve(p)
            layer = p["layers"][0]
            self.assertEqual(p["audio"][0]["start"], 92 + shift)
            self.assertEqual((layer["start"], layer["end"]), (101 + shift, 161 + shift))
            self.assertIn(f"setpts=PTS+{101+shift}", composite(1, "[0:v]", layer)[0])

    def test_reject_stale_or_ambiguous_time(self):
        for bad in [dict(delay=-1), dict(duration=359), dict(cue="missing"), dict(start=22),
                    dict(motion={"rise": 7}), dict(motion={"fadeOut": 60}), dict(motion={"rise": "4"})]:
            p = copy.deepcopy(self.p)
            p["layers"][0].update(bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                resolve(p)

    def test_reject_invalid_anchor(self):
        self.p["cues"]["hit"]["frame"] = 370
        with self.assertRaises(ValueError):
            resolve(self.p)

    def test_absent_duration_stops_at_cut(self):
        self.p["layers"][0].pop("duration")
        resolve(self.p)
        self.assertEqual(self.p["layers"][0]["end"], 450)


class Benefits(unittest.TestCase):
    def setUp(self):
        self.claims = [dict(benefit=f"Benefit {i}", question=f"Question {i}?", proof=f"Proof {i}",
                            shot="a", source="local:fixture", motion="None", limits="Illustration")
                       for i in range(4)]

    def test_shortlist_and_extra_evidence(self):
        for n in [2,3]:
            validate_benefits(dict(claims=self.claims[:n]))
        for n in [0,1,4]:
            with self.assertRaises(ValueError):
                validate_benefits(dict(claims=self.claims[:n]))
        self.claims[-1]["supporting"] = True
        validate_benefits(dict(claims=self.claims))

    def test_no_double_counting(self):
        for change in ({"question":"QUESTION 0"}, {"benefit":" Benefit 0!"}, {"proof":"Proof 0."},
                       {"source":"unverified"}, {"limits":""}, {"motion":""}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_benefits(dict(claims=[self.claims[0], dict(self.claims[1], **change)]))
