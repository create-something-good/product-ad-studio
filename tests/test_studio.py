import argparse
import json
from PIL import Image
from studio.core import digest, save
from studio.direction import prepare
from studio.approvals import check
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
        self.product.update(model="test-model", stagedReview=True,
                            creative=dict(choice="A", options={"A":"Reading","B":"Writing"},
                                          hook="Dark page", audienceGoal="Read at night"),
                            claims=[dict(benefit="Light", source="local:fixture", proof="Page lit", shot="switch",
                                         question="Can I read?", motion="None", limits="No lux claim"),
                                    dict(benefit="Angle adjustment", source="local:fixture", proof="Head folds",
                                         shot="switch", question="Can I aim it?", motion="None", limits="No angle claim")])
        for shot in self.product["shots"]:
            shot["scene"] = "Desk"
            shot["framing"] = [dict(frames=shot["frames"], scale="close", detail="Hinge")]
        self.product["benefitSelection"] = dict(
            market="US", candidates={
                str(i): {k: c[k] for k in ("benefit", "source", "limits")}
                for i, c in enumerate(self.product["claims"])},
            options={"A": ["0", "1"], "B": ["1", "0"]},
            recommended="A", reason="Show the light first", choice="A")
        check(self.folder, self.product, "benefits", "A")
        for stage in ("concept", "storyboard"):
            check(self.folder, self.product, stage, "Approved test fixture")
        prepare(self.folder, self.product)
        notes = json.loads((self.folder / "review-template.json").read_text())
        self.product["comparison"] = dict(
            baseline="Desk lamp", source="local:fixture", shared="Illumination",
            difference="Folding head", proofShot="switch", observable="Hinge moves",
            limits="No brightness comparison")
        notes.update(upgradeReview="The hinge folds in frame.",
                     productScale=dict(dimensions="30 cm tall", source="local:fixture",
                                       anchor="15 cm ruler", comparison="Twice ruler height"))
        for row in notes["realism"].values():
            row.update(scale="Desk scale", mounting="Placed on desk", light="Constant",
                       motion="Hinge rotates", continuity="Same desk", risk="Inspect hinge")
        notes.update(scene="Same lamp", story="The lamp turns on", camera="Fixed axis")
        save(self.folder / "direction.json", json.dumps(notes))
        check(self.folder, self.product, "images", "Approved both frames for test")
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

    def test_changed_benefits_block_submissions_and_script(self):
        self.product["benefitSelection"]["choice"] = "B"
        self.args.submit = True
        with patch.object(ark, "request") as api:
            for action in (self.run_job, lambda: produce(self.folder, self.product, self.args)):
                with self.assertRaisesRegex(ValueError, "benefits changed"):
                    action()
            api.assert_not_called()
        check(self.folder, self.product, "benefits", "B")
        with self.assertRaisesRegex(ValueError, "concept changed"):
            check(self.folder, self.product, "storyboard")
        check(self.folder, self.product, "concept", "New concept")
        with self.assertRaisesRegex(ValueError, "approved benefits"):
            check(self.folder, self.product, "storyboard", "Wrong order")

    def test_split_shot_framing(self):
        shot = self.product["shots"][0]
        shot["framing"] = [dict(frames=12, scale="wide", detail="Desk", wideReason="Locate hinge",
                                wideApproval="User selected the desk overview"),
                           dict(frames=shot["frames"] - 12, scale="macro", detail="Hinge")]
        check(self.folder, self.product, "storyboard", "Approved fixture")
        report = board(self.product)
        self.assertIn("wide 0.40s", report)
        self.assertIn("0.00–0.40s · wide", report)
        self.assertIn("Why wide · Locate hinge", report)
        shot["framing"][0]["wideApproval"] = ""
        with self.assertRaisesRegex(ValueError, "wideApproval"):
            check(self.folder, self.product, "storyboard", "Invalid fixture")
        shot["framing"][0]["wideReason"] = " "
        with self.assertRaisesRegex(ValueError, "wideReason"):
            check(self.folder, self.product, "storyboard", "Invalid fixture")

    def test_invalid_framing(self):
        shot = self.product["shots"][0]
        base = shot["framing"][0]
        for parts in ([], [dict(base, frames=True)], [dict(base, frames=shot["frames"] - 1)],
                      [dict(base, scale="other")], [dict(base, detail="")]):
            shot["framing"] = parts
            with self.assertRaises(ValueError):
                check(self.folder, self.product, "storyboard", "Invalid fixture")

    def test_scale_anchor_needed_for_new_approval(self):
        path = self.folder / "direction.json"
        notes = json.loads(path.read_text())
        notes["productScale"]["anchor"] = ""
        save(path, json.dumps(notes))
        with self.assertRaisesRegex(ValueError, "anchor"):
            check(self.folder, self.product, "images", "Invalid fixture")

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
        with self.assertRaisesRegex(ValueError, "changed"):
            prepare(self.folder, self.product)

    def test_mismatched_edit_length_rejected(self):
        from studio.render import edit_segments
        self.product["edits"] = {"switch": [{"frames": 1}]}
        with self.assertRaisesRegex(ValueError, "exactly"):
            list(edit_segments(self.product))

    def test_director_review_does_not_authorize_paid_video(self):
        (self.folder / ".approvals/images.json").unlink()
        self.args.submit = True
        self.args.max_seconds = 60
        with patch.object(ark, "request") as api:
            for action in (self.run_job, lambda: produce(self.folder, self.product, self.args)):
                with self.assertRaisesRegex(ValueError, "approval for images"):
                    action()
        api.assert_not_called()

    def test_no_jump_to_later_approval(self):
        (self.folder / ".approvals/concept.json").unlink()
        with self.assertRaisesRegex(ValueError, "approval for concept"):
            check(self.folder, self.product, "images", "Test approval")
        with self.assertRaisesRegex(ValueError, "approval for concept"):
            prepare(self.folder, self.product)

    def test_take_or_model_switch_requires_new_approval(self):
        self.args.submit = True
        with patch.object(ark, "request") as api:
            self.args.take = "retake"
            with self.assertRaisesRegex(ValueError, "approved model"):
                self.run_job()
            self.args.take = "v1"
            with patch.dict("os.environ", {"ARK_MODEL":"another-model"}):
                with self.assertRaisesRegex(ValueError, "approved model"):
                    self.run_job()
        api.assert_not_called()

    def test_no_empty_response_or_stale_confirmation(self):
        with self.assertRaisesRegex(ValueError, "explicit"):
            check(self.folder, self.product, "images", "  ")
        check(self.folder, self.product, "concept", "Test change")
        with self.assertRaisesRegex(ValueError, "storyboard changed"):
            check(self.folder, self.product, "images")

    def test_unapproved_takes_block_render(self):
        from studio.render import render
        with self.assertRaisesRegex(ValueError, "approval for takes"):
            render(self.folder, self.product)

    def completed_inspection(self):
        save(self.folder / "build/ad.mp4", "fixture movie")
        from studio.inspection import template
        audit = template(self.folder, self.product)
        for claim in audit["benefitProof"]:
            claim.update(triggerFrame=9, resultFrame=15, visualProof="Hinge moves and page brightens",
                         phoneCheck="Hinge and pool of light visible")
        for row in audit["segments"]:
            row.update(scale="close", pacing="Grip releases without a pause", surroundings="Desk edge stable",
                       overlayCheck="Title clears hand", visibility="inScene",
                       observation="Lamp on table", connection="Hand movement",
                       anchor="desk", positionScale="stable", shapeDetails="base intact",
                       provenance="generated in take", passed=True)
        audit["endCard"].update(logoSource="brand.svg", displayName=self.product["product"],
                                conditions="none", motion="locked", passed=True)
        from studio.inspection import check_facts
        audit["factReview"].update(
            source="local:lamp manual, page 2", productMarket="US desk lamp",
            mechanism="The switch illuminates the page", conditions="Plugged in",
            claimsAndScreens="Hinge and light visible. No UI or measured lux.",
            sampleLabelsAbsent=True, recheck="Verified the switch precedes light at F15", passed=True)
        audit["tasteReview"].update(
            factsDigest=check_facts(self.folder, self.product, audit),
            composition="The page remains in focus", pacing="Cut after the release",
            typography="Model clear of the hinge", motionAndSound="One click on contact",
            mobile="Page reads on mute", recheck="F15 shows a clear pool of light", passed=True)
        from studio.inspection import taste_digest
        audit["physicsReview"].update(
            tasteDigest=taste_digest(audit, audit["tasteReview"]["factsDigest"]),
            recheck="Lamp base stays planted after release at F15", passed=True)
        for segment in audit["segments"]:
            segment["physics"].update(frame=segment["start"], contact="Lamp rests on desk",
                                      continuity="Cord stays behind the hinge", passed=True)
        return audit

    def test_physics_covers_every_segment_and_the_latest_taste_pass(self):
        from studio.inspection import validate
        audit = self.completed_inspection()
        row = audit["segments"][-1]
        original = row["physics"]
        for change in ({"passed": False}, {"frame": row["endExclusive"]}, {"frame": True},
                       {"frame": row["start"] - 1}, {"contact": " "}, {"continuity": ""}):
            row["physics"] = dict(original, **change)
            with self.assertRaises(ValueError):
                validate(self.folder, self.product, audit)
        row["physics"] = original
        audit["tasteReview"]["pacing"] = "Check the cut again"
        with self.assertRaisesRegex(ValueError, "physicsReview"):
            validate(self.folder, self.product, audit)

    def test_three_pass_template_is_unapproved(self):
        from studio.inspection import template
        self.completed_inspection()
        draft = template(self.folder, self.product)
        self.assertIs(draft["factReview"]["passed"], False)
        self.assertIs(draft["tasteReview"]["passed"], False)
        self.assertEqual(draft["tasteReview"]["factsDigest"], "")
        self.assertFalse(draft["physicsReview"]["passed"])
        self.assertTrue(all(not r["physics"]["passed"] for r in draft["segments"]))

    def test_both_reviews_are_required_and_must_be_complete(self):
        from studio.inspection import validate
        audit = self.completed_inspection()
        for key in ("factReview", "tasteReview"):
            row = audit[key]
            for bad in (None, {}, dict(row, passed=1), dict(row, passed=False)):
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    validate(self.folder, self.product, dict(audit, **{key: bad}))
            for field in row:
                with self.subTest(key=key, field=field), self.assertRaises(ValueError):
                    validate(self.folder, self.product, dict(audit, **{key: dict(row, **{field: " "})}))

    def test_facts_reject_sample_labels_and_unsourced_claims(self):
        from studio.inspection import check_facts
        audit = self.completed_inspection()
        for fields in (dict(source="local: "), dict(source="https://"), dict(source="not verified"),
                       dict(sampleLabelsAbsent=False), dict(sampleLabelsAbsent=1)):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                check_facts(self.folder, self.product, dict(audit, factReview=dict(audit["factReview"], **fields)))

    def test_taste_must_follow_current_facts_and_current_movie(self):
        from studio.inspection import check_facts, validate
        audit = self.completed_inspection()
        audit["factReview"]["conditions"] = "Requires wall power and a compatible bulb"
        with self.assertRaisesRegex(ValueError, "tasteReview"):
            validate(self.folder, self.product, audit)
        audit["tasteReview"]["factsDigest"] = check_facts(self.folder, self.product, audit)
        from studio.inspection import taste_digest
        with self.assertRaisesRegex(ValueError, "physicsReview"):
            validate(self.folder, self.product, audit)
        audit["physicsReview"]["tasteDigest"] = taste_digest(audit, audit["tasteReview"]["factsDigest"])
        validate(self.folder, self.product, audit)
        save(self.folder / "build/ad.mp4", "revised cut")
        with self.assertRaisesRegex(ValueError, "this export"):
            check_facts(self.folder, self.product, audit)
        audit["sha256"] = digest(self.folder / "build/ad.mp4")
        with self.assertRaisesRegex(ValueError, "tasteReview"):
            validate(self.folder, self.product, audit)

    def test_fact_check_is_read_only_and_does_not_require_taste_yet(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from studio.__main__ import main
        audit = self.completed_inspection()
        expected = audit.pop("tasteReview")["factsDigest"]
        path = self.folder / "inspection.json"
        save(path, json.dumps(audit))
        save(self.folder / "project.json", json.dumps(self.product))
        out = StringIO()
        with patch("sys.argv", ["studio", "audit", str(self.folder), "--check-facts"]), redirect_stdout(out):
            main()
        self.assertEqual(out.getvalue().strip(), expected)
        with patch("sys.argv", ["studio", "audit", str(self.folder), "--check"]):
            with self.assertRaisesRegex(ValueError, "tasteReview"):
                main()
        self.assertEqual(json.loads(path.read_text()), audit)
        self.assertFalse((self.folder / ".approvals/physics.json").exists())

    def test_benefit_frames_and_mobile_proof(self):
        from studio.inspection import validate
        audit = self.completed_inspection()
        row = audit["benefitProof"][0]
        for change in (dict(resultFrame=8), dict(triggerFrame=True), dict(resultFrame=450),
                       dict(phoneCheck=" "), dict(visualProof=""), dict(benefit="different")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(self.folder, self.product, dict(audit, benefitProof=[
                    dict(row, **change), *audit["benefitProof"][1:]]))
        with self.assertRaisesRegex(ValueError, "core benefit"):
            validate(self.folder, self.product, dict(audit, benefitProof=[]))
        row.update(triggerFrame=449, resultFrame=449)
        validate(self.folder, self.product, audit)

    def test_wide_exception_is_tied_to_approved_frames(self):
        from studio.inspection import validate
        shot = self.product["shots"][0]
        self.product["edits"] = {shot["id"]: [dict(frames=8), dict(frames=shot["frames"]-8)]}
        audit = self.completed_inspection()
        audit["segments"][0]["scale"] = "wide"
        with self.assertRaisesRegex(ValueError, "Wide shot"):
            validate(self.folder, self.product, audit)
        shot["framing"] = [dict(scale="wide", frames=8, wideApproval="Approved overview"),
                           dict(scale="close", frames=shot["frames"]-8)]
        totals = validate(self.folder, self.product, audit)
        self.assertEqual((totals["wide"], totals["close"]), (8, 442))
        audit["segments"][1]["scale"] = "wide"
        with self.assertRaisesRegex(ValueError, "frame 8"):
            validate(self.folder, self.product, audit)

    def test_legacy_review_is_readable_but_not_a_new_signoff(self):
        from studio.inspection import validate
        audit = self.completed_inspection()
        del audit["benefitProof"]
        validate(self.folder, self.product, audit, strict=False)
        with self.assertRaisesRegex(ValueError, "core benefit"):
            validate(self.folder, self.product, audit)

    def test_cut_approval_binds_exported_bytes(self):
        from studio.inspection import validate
        audit = self.completed_inspection()
        save(self.folder / "inspection.json", json.dumps(audit))
        for field in ("shapeDetails", "passed", "anchor", "positionScale", "pacing", "surroundings", "overlayCheck"):
            value = audit["segments"][0].pop(field)
            with self.assertRaises(ValueError):
                validate(self.folder, self.product, audit)
            audit["segments"][0][field] = value
        with self.assertRaisesRegex(ValueError, "every edit"):
            validate(self.folder, self.product, dict(audit, segments=[]))
        with self.assertRaisesRegex(ValueError, "full project"):
            validate(self.folder, self.product, dict(audit, endCard=dict(audit["endCard"], displayName="X")))
        report = dict(product="Lamp", problem="Dark desk", difference="Small",
                      recall="Light", nextAction="View", sha256=digest(self.folder / "build/ad.mp4"))
        save(self.folder / "consumer-review.json", json.dumps(report))
        self.product.update(audio=[], layers=[])
        with patch("studio.approvals.verify_take", return_value={"sha256":"test"}):
            check(self.folder, self.product, "takes", "Test approval")
            from studio.approvals import STAGES
            self.assertEqual(STAGES, ("benefits", "concept", "storyboard", "images", "takes",
                                      "facts", "taste", "physics"))
            with self.assertRaisesRegex(ValueError, "approval for facts"):
                check(self.folder, self.product, "cut", "Skip reviews")
            check(self.folder, self.product, "facts", "Claims verified")
            with self.assertRaisesRegex(ValueError, "approval for taste"):
                check(self.folder, self.product, "physics", "Skip Taste")
            check(self.folder, self.product, "taste", "Composition reviewed")
            with self.assertRaisesRegex(ValueError, "approval for physics"):
                check(self.folder, self.product, "cut")
            save(self.folder / "inspection.json", json.dumps(dict(audit, benefitProof=[])))
            with self.assertRaisesRegex(ValueError, "core benefit"):
                check(self.folder, self.product, "cut", "Incomplete review")
            self.assertFalse((self.folder / ".approvals/physics.json").exists())
            for review in ("factReview", "tasteReview", "physicsReview"):
                incomplete = {k: v for k, v in audit.items() if k != review}
                save(self.folder / "inspection.json", json.dumps(incomplete))
                with self.assertRaisesRegex(ValueError, review):
                    check(self.folder, self.product, "cut", "Incomplete review")
                self.assertFalse((self.folder / ".approvals/physics.json").exists())
            save(self.folder / "inspection.json", json.dumps(audit))
            check(self.folder, self.product, "physics", "Test approval")
            check(self.folder, self.product, "cut")
            audit["segments"][0]["physics"]["contact"] = "Revised contact observation"
            save(self.folder / "inspection.json", json.dumps(audit))
            with self.assertRaisesRegex(ValueError, "physics changed"):
                check(self.folder, self.product, "cut")
            check(self.folder, self.product, "physics", "Rechecked contact")
            check(self.folder, self.product, "cut")
            save(self.folder / "build/ad.mp4", "different movie")
            with self.assertRaisesRegex(ValueError, "facts for this export"):
                check(self.folder, self.product, "cut")

    def test_shared_feature_cannot_double_as_upgrade(self):
        c = self.product["comparison"]
        c["difference"] = c["shared"]
        with self.assertRaisesRegex(ValueError, "common behavior"):
            check(self.folder, self.product, "images", "Fixture")

    def test_unlinked_upgrade_is_blocked(self):
        self.product["comparison"]["proofShot"] = "absent"
        with self.assertRaisesRegex(ValueError, "supported claim"):
            check(self.folder, self.product, "images", "Fixture")

    def test_realism_requires_each_shot_before_charge(self):
        path = self.folder / "direction.json"
        notes = json.loads(path.read_text())
        del notes["realism"]["switch"]
        save(path, json.dumps(notes))
        self.args.submit = True
        with patch.object(ark, "request") as api, self.assertRaisesRegex(ValueError, "each shot"):
            self.run_job()
        api.assert_not_called()

    def test_changed_comparison_invalidates_user_signoff(self):
        self.product["comparison"]["limits"] = "Revised evidence"
        with self.assertRaisesRegex(ValueError, "images changed"):
            check(self.folder, self.product, "images")
