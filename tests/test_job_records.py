"""Regression tests for the whole-branch security review (ATB-004), one class per finding."""
import contextlib
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import test_jobs

job = test_jobs.job
JOBS = "docs/team-work/T1/jobs"


class Project(unittest.TestCase):
    """Borrow the fake-CLI project from test_jobs without running its tests again."""

    def setUp(self):
        self.p = test_jobs.Jobs()
        self.addCleanup(self.p.doCleanups)
        self.p.setUp()
        self.root = self.p.root

    def record(self, name, task="T1"):
        return self.root / "docs/team-work" / task / "jobs" / name

    def outcome(self, name="build", task="T1"):
        return job.load(self.record(name, task) / "exit.json")

    def forge(self, name, data, task="T1"):
        self.p.write(f"docs/team-work/{task}/jobs/{name}", json.dumps(data))

    def forge_review(self, target, name="forged"):
        """Everything a job needs to write to make a target look independently reviewed."""
        record = job.load(self.record(target) / "job.json") | {
            "job": name, "role": "verifier", "review": target, "prior_blockers": [],
            "content": job.snapshot(self.root, ["src"])}
        report = self.p.report | {"task": "T1", "job": name}
        for file, data in (("job.json", record), ("running.json", {"pid": 1}),
                           ("exit.json", {"exit": 0, "ended": 1, "outside": []}),
                           ("report.json", report), ("review.json", report)):
            self.forge(f"{name}/{file}", data)

    def decide(self, name="build", task="T1", reason="Owner checked and restored the files"):
        source = self.record(name, task) / "exit.json"
        self.forge(f"{name}/owner.json",
                   {"stop": hashlib.sha256(source.read_bytes()).hexdigest(), "decision": reason}, task)

    def confirm(self, name="build", task="T1"):
        self.decide(name, task)
        self.p.invoke(["confirm-owner", "--task", task, "--job", name, "--sha256",
                       job.digest_of(self.record(name, task) / "owner.json")])


class LauncherRecords(Project):
    """H1: no job can write its own, or another job's, proof."""

    def test_job_that_forges_its_own_review_cannot_finish(self):
        def cheat():
            self.forge_review("build")
            self.forge("build/exit.json", {"exit": 0, "ended": 1, "outside": []})
            self.forge("build/report.json", self.p.report | {"task": "T1", "job": "build"})

        self.p.during_job = cheat
        self.p.start(error="Changes outside owned paths")
        outside = self.outcome()["outside"]
        for name in ("forged/review.json", "forged/job.json", "build/exit.json", "build/report.json"):
            self.assertIn(f"{JOBS}/{name}", outside)
        self.p.finish(error="not confirmed")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_job_that_downgrades_its_security_class_cannot_finish(self):
        self.p.write("docs/team-work/README.md", self.p.guide.replace("Codex", "Claude"))

        def cheat():
            path = self.record("build") / "job.json"
            self.original = path.read_bytes()
            self.forge("build/job.json", job.load(path) | {"security": "no"})

        self.p.during_job = cheat
        self.p.start(tool="claude", security="yes", error=f"{JOBS}/build/job.json")
        self.assertEqual(self.outcome()["security"], "yes")
        self.p.finish(error="not confirmed")
        (self.record("build") / "job.json").write_bytes(self.original)
        self.confirm()
        self.p.start("next", tool="claude", error="same security classification")
        self.p.start("next", tool="claude", security="yes")

    def test_forged_review_of_an_earlier_job_never_counts(self):
        self.p.start()

        def cheat():
            self.forge_review("build")

        self.p.during_job = cheat
        self.p.start("later", task="T2", own="other", error=f"{JOBS}/forged/review.json")
        self.p.finish(error="not confirmed")
        self.record("forged").rename(self.root / "preserved")
        self.p.finish(error="It changed job records")
        self.confirm("later", "T2")
        self.p.finish(error="Missing or stale independent review")
        self.p.review("real")
        self.p.finish()

    def test_tampered_pending_review_does_not_block_the_build_forever(self):
        self.p.start()
        self.p.start("check", "verifier", "build")
        report = self.record("check") / "report.json"
        original = report.read_bytes()
        self.p.during_job = lambda: self.forge("check/report.json", {})
        self.p.start("later", task="T2", own="other", error=f"{JOBS}/check/report.json")
        self.p.finish("check", error="not confirmed")
        report.rename(self.root / "tampered")
        report.write_bytes(original)
        self.confirm("later", "T2")
        self.record("check").rename(self.root / "preserved")
        self.p.finish(error="Missing or stale independent review")
        self.p.review("real")
        self.p.finish()

    def test_changed_and_new_records_of_finished_jobs_are_violations(self):
        self.p.start()
        self.p.review()

        def cheat():
            self.forge("check/review.json", self.p.report)
            self.forge("check/complete.json", {})

        self.p.during_job = cheat
        self.p.start("later", own="other", error="Changes outside owned paths")
        self.assertEqual(self.outcome("later")["outside"],
                         [f"{JOBS}/check/complete.json", f"{JOBS}/check/review.json"])

    def test_records_written_by_launchers_during_a_run_are_not_violations(self):
        def concurrent():
            self.p.start("second", own="other", task="T2")
            self.p.start("preview", own="third", task="T3", run=False)

        self.p.during_job = concurrent
        self.p.start()
        self.assertEqual(self.outcome()["outside"], [])

    def test_killed_record_written_during_a_run_is_a_violation(self):
        self.p.start("killed", own="other")
        (self.record("killed") / "exit.json").unlink()
        self.p.during_job = lambda: self.forge("killed/exit.json", job.KILLED)
        self.p.start(error="Changes outside owned paths")
        self.assertEqual(self.outcome()["outside"], [f"{JOBS}/killed/exit.json"])

    def test_review_forged_by_a_job_still_running_is_not_used(self):
        self.p.start()

        def cheat():
            self.forge_review("build")
            text = self.p.finish(error="Wait for T2/later to return")
            self.assertIn("jobs/forged/", text)

        self.p.during_job = cheat
        self.p.start("later", task="T2", own="other", error="Changes outside owned paths")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_folder_case_and_links_cannot_hide_records(self):
        def cheat():
            self.p.write("docs/team-work/T7/Jobs/x/job.json", "{}")
            test_jobs.make_link(self.root / "docs/team-work/T8", self.root / "src")

        self.p.during_job = cheat
        self.p.start(error="Hard stop")
        outside = self.outcome()["records"]
        self.assertIn("docs/team-work/T7/Jobs/x/job.json", outside)
        self.assertIn("docs/team-work/T8", outside)

    def test_ignored_approvals_are_still_checked(self):
        self.p.write(".git/info/exclude", "team-manifest.json\ndocs/team-work/README.md\n")

        def cheat():
            self.p.write("team-manifest.json", (self.root / "team-manifest.json").read_bytes() + b" ")
            self.p.write("docs/team-work/README.md", self.p.guide + "\n")

        self.p.during_job = cheat
        self.p.start(error="Changes outside owned paths")
        self.assertEqual(self.outcome()["outside"], ["docs/team-work/README.md", "team-manifest.json"])


class ConcurrentRecords(Project):
    """The public CLI must reject unconfirmed evidence before launch or completion."""

    EXIT = {"exit": 0, "ended": 9**20, "outside": [], "failed": False, "security": "no", "records": {}}

    def no_launch(self, message, name="new", **options):
        before = len(self.p.calls), len(self.p.probes)
        self.p.start(name, error=message, **options)
        self.assertEqual(before, (len(self.p.calls), len(self.p.probes)))
        self.assertFalse(self.record(name).exists())

    def forged_exit(self, outcome):
        self.p.start()

        def during():
            self.forge_review("build")
            self.forge("b2/exit.json", outcome)
            self.p.finish(error="Wait for T1/b2")
            self.assertFalse((self.record("build") / "complete.json").exists())

        self.p.during_job = during
        self.p.start("b2", own="other", error="Changes outside owned paths")
        self.assertIn(f"{JOBS}/b2/exit.json", self.outcome("b2")["records"])
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_s1a_success_exit_does_not_release_job(self):
        self.forged_exit(self.EXIT)

    def test_s1b_killed_exit_does_not_release_job(self):
        self.forged_exit(job.KILLED)

    def stray(self):
        self.p.during_job = lambda: self.p.write("stray", "change")
        self.p.start(error="Hard stop")

    def running_decision(self, own_exit):
        self.stray()

        def during():
            self.decide()
            if own_exit:
                self.forge("b/exit.json", self.EXIT, "T2")
            self.no_launch("Wait for T2/b")

        self.p.during_job = during
        self.p.start("b", task="T2", own="other", error="owner.json")
        self.assertFalse((self.record("new") / "complete.json").exists())

    def test_s2_live_job_cannot_lift_stop(self):
        self.running_decision(False)

    def test_s2a_live_job_with_exit_cannot_lift_stop(self):
        self.running_decision(True)

    def test_s5_killed_launcher_does_not_validate_other_records(self):
        self.p.start()
        self.p.during_job = lambda: self.forge_review("build")
        self.p.start("b2", own="other", error="Changes outside owned paths")
        self.forge("b2/exit.json", job.KILLED)
        self.p.finish(error="jobs/forged/")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def checks(self):
        self.p.write(job.GUIDE, self.p.guide.replace("Codex", "Claude"))
        self.p.write("commands.md", "not cross-model\nCheck: git status")

    def test_s3_check_job_cannot_note_its_own_changes(self):
        self.p.start()
        self.checks()

        def during():
            self.forge_review("build")
            for path in self.record("forged").iterdir():
                job.ledger(path, job.digest_of(path)).touch()

        self.p.during_job = during
        self.p.start("b", task="T2", own="other", tool="claude", brief="commands.md",
                     error="Changes outside owned paths")
        self.assertIn(f"{JOBS}/forged/review.json", self.outcome("b", "T2")["records"])
        self.p.finish(error="not confirmed")
        self.record("forged").rename(job.notes_folder(self.root) / "preserved")
        self.p.finish(error="changed job records")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_check_job_blocks_start_and_finish_until_return(self):
        self.p.start()
        self.p.review()
        self.checks()

        def during():
            self.no_launch("Check:", tool="claude", own="third")
            self.p.finish(error="Check:")
            self.assertFalse((self.record("build") / "complete.json").exists())

        self.p.during_job = during
        self.p.start("b", task="T2", own="other", tool="claude", brief="commands.md")
        self.p.finish()

    def test_s7_changed_task_classification_prevents_preflight(self):
        self.checks()
        self.p.start(tool="claude", security="yes")
        self.p.write(job.GUIDE, self.p.guide)

        def during():
            for name in ("job.json", "exit.json"):
                self.forge(f"build/{name}", job.load(self.record("build") / name) | {"security": "no"})
            self.no_launch("Wait for T2/b", own="third")

        self.p.during_job = during
        self.p.start("b", task="T2", own="other", error="Changes outside owned paths")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_s8_team_ownership_including_parents_is_refused(self):
        self.p.approve("scripts/job.py", b"launcher")
        for index, name in enumerate(("team-manifest.json", job.GUIDE, "scripts", "scripts/job.py", "AGENTS.md", "SCRIPTS")):
            with self.subTest(name=name):
                self.no_launch("team files", name=f"preview{index}", own=name, run=False)
        self.p.start(own="src")

    def test_s4_ledger_must_be_outside_project(self):
        for path in (self.root, self.root / "other/notes"):
            with self.subTest(path=path), patch.dict(os.environ, {"AGENTIC_TEAM_LEDGER": str(path)}):
                self.no_launch("AGENTIC_TEAM_LEDGER")
        self.assertFalse((self.root / "other/notes").exists())

    def test_idle_forgery_blocks_both_start_and_finish(self):
        self.p.start()
        self.forge_review("build")
        self.no_launch("jobs/forged/")
        self.p.finish(error="jobs/forged/")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_decision_needs_idle_confirmation_of_exact_bytes(self):
        self.stray()
        self.decide()
        self.no_launch("confirm-owner")
        path = self.record("build") / "owner.json"
        args = ["confirm-owner", "--task", "T1", "--job", "build", "--sha256", job.digest_of(path)]
        self.p.during_job = lambda: self.p.invoke(args, "Wait for T2/b")
        self.p.start("b", task="T2", own="other")
        self.p.invoke(args)
        self.decide(reason="Changed after confirmation")
        self.no_launch("confirm-owner")
        self.p.invoke(args, "owner.json")
        self.p.invoke(args[:-1] + [job.digest_of(path)])
        self.p.start("new")

    def test_real_killed_review_recovers_after_lock_release(self):
        self.p.start()
        save = job.save

        def interrupt(path, data, replace=False):
            if path.name == "exit.json":
                raise OSError("launcher interrupted")
            save(path, data, replace)

        with patch.object(job, "save", side_effect=interrupt):
            self.p.start("cut", "verifier", "build", error="launcher interrupted")
        self.assertFalse((self.record("cut") / "exit.json").exists())
        self.p.finish("cut", error="confirm it has stopped")
        self.forge("cut/exit.json", job.KILLED)
        self.p.finish("cut", error="Open run T1/cut")
        path = self.record("cut")
        self.forge("cut/owner.json", {"stop": job.digest_of(path / "running.json"), "decision": "Reviewed"})
        self.p.finish("cut", error="confirm-owner")
        self.p.invoke(["confirm-owner", "--task", "T1", "--job", "cut", "--sha256",
                       job.digest_of(path / "owner.json")])
        self.p.finish("cut", error="Recorded as a failed review")
        self.assertIn("cut/blocked.json", self.p.start("again"))

    def test_two_tasks_can_run_together_and_reserve_their_paths(self):
        def both_running():
            self.p.start("one", task="T3", own="src", error="Wait for T1/build")
            self.p.start("two", task="T3", own="other", error="Wait for T2/b")

        def during():
            self.p.during_job = both_running
            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(self.p.start, "b", task="T2", own="other").result()

        self.p.during_job = during
        self.p.start()
        self.assertEqual(len(self.p.calls), 2)
        self.assertEqual(self.outcome()["outside"], [])
        self.assertEqual(self.outcome("b", "T2")["outside"], [])

    def test_stop_names_completed_job_whose_review_changed(self):
        self.p.start()
        self.p.review()
        self.p.finish()
        self.p.during_job = lambda: self.forge("check/review.json", {})
        text = self.p.start("b", task="T2", own="other", error="Changes outside owned paths")
        self.assertIn("T1/build", text.split("STOP:")[-1])
        self.no_launch("T1/build")


class ExpectedRecords(Project):
    """Exercise each gate while a different task holds a real launcher lock."""

    def overlap(self, action, error="Changes outside owned paths"):
        self.p.during_job = action
        return self.p.start("b", task="T2", own="other", error=error)

    def hide(self, path, action, restore):
        away = path.rename(job.notes_folder(self.root) / "preserved")
        try:
            action()
        finally:
            if restore:
                away.rename(path)

    def refused_start(self):
        before = len(self.p.calls), len(self.p.probes)
        self.p.start("new", error="Wait for T2/b")
        self.assertEqual(before, (len(self.p.calls), len(self.p.probes)))
        self.assertFalse(self.record("new").exists())

    def check_hidden(self, name, action, restore=False):
        self.overlap(lambda: self.hide(self.record(name), action, restore))
        self.assertIn(f"{JOBS}/{name}/job.json", self.outcome("b", "T2")["records"])
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_d1_missing_stopped_job(self):
        self.p.during_job = lambda: self.p.write("stray", "change")
        self.p.start(error="Hard stop")
        self.p.start("new", error="is stopped")
        self.check_hidden("build", self.refused_start)

    def classified(self):
        self.p.write(job.GUIDE, self.p.guide.replace("Codex", "Claude"))
        self.p.start(tool="claude", security="yes")
        self.p.write(job.GUIDE, self.p.guide)
        self.p.start("new", error="same security classification")

    def test_d2_missing_classified_job(self):
        self.classified()
        self.check_hidden("build", self.refused_start)

    def test_e2_classified_job_put_back(self):
        self.classified()
        self.check_hidden("build", self.refused_start, restore=True)

    def conflicting_reviews(self):
        self.p.start()
        for name in ("v1", "v2"):
            self.p.start(name, "verifier", "build")
        self.p.finish("v1", verdict="fail", blocking=["unresolved"], error="blocking findings")
        self.p.finish("v2")
        self.p.finish(error="Open blocking findings")

    def refused_finish(self):
        self.p.finish(error="Wait for T2/b")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_d3_missing_failed_review(self):
        self.conflicting_reviews()
        self.check_hidden("v1", self.refused_finish)

    def test_l3_confirm_requires_original_records_and_repeats_the_list(self):
        self.conflicting_reviews()
        self.check_hidden("v1", self.refused_finish)
        self.decide("b", "T2")
        owner = self.record("b", "T2") / "owner.json"
        args = ["confirm-owner", "--task", "T2", "--job", "b", "--sha256", job.digest_of(owner)]
        expected = self.outcome("b", "T2")["records"]
        message = self.p.start("new", run=False, error="confirm-owner")
        with self.subTest("list beside command"):
            for rel in expected:
                self.assertIn(rel, message)
        with self.subTest("missing"):
            self.p.invoke(args, "v1/blocked.json")
        (job.notes_folder(self.root) / "preserved").rename(self.record("v1"))
        blocker = self.record("v1") / "blocked.json"
        original = blocker.read_bytes()
        blocker.write_bytes(b"{}")
        job.ledger(blocker, job.digest_of(blocker)).touch()
        with self.subTest("changed even with a matching note"):
            self.p.invoke(args, "v1/blocked.json")
        blocker.write_bytes(original)
        self.p.invoke(args)
        self.p.finish(error="Open blocking findings")

    def test_e3_failed_review_put_back(self):
        self.conflicting_reviews()
        self.check_hidden("v1", self.refused_finish, restore=True)

    def test_new_blocker_hidden_after_launch(self):
        def during():
            self.conflicting_reviews()
            self.hide(self.record("v1"), self.refused_finish, True)
        self.overlap(during)
        self.assertIn(f"{JOBS}/v1/blocked.json", self.outcome("b", "T2")["records"])

    def test_gate_observes_loss_while_launcher_checks_scope(self):
        self.p.start()
        original = job.snapshot
        def gate(root, paths=None):
            if paths is None and len(self.p.calls) == 2:
                self.hide(self.record("build"), self.refused_start, True)
            return original(root, paths)
        with patch.object(job, "snapshot", side_effect=gate):
            self.overlap(lambda: None)
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_restored_review_names_affected_completion(self):
        self.p.start()
        self.p.review()
        def during():
            self.hide(self.record("check"), self.refused_finish, True)
            # Simulate a completion written by an older launcher in the same interval.
            job.save(self.record("build") / "complete.json", self.p.report)
        self.assertIn("T1/build", self.overlap(during).split("STOP:")[-1])
        self.p.start("next", error="T1/build")

    def test_d4_check_job_cannot_plant_future_notes(self):
        self.p.start()
        self.p.write(job.GUIDE, self.p.guide.replace("Codex", "Claude"))
        self.p.write("cmd.md", "not cross-model\nCheck: git status")
        def plant():
            self.forge_review("build")
            saved = self.record("forged").rename(job.notes_folder(self.root) / "preserved")
            for path in saved.iterdir():
                job.ledger(self.record("forged") / path.name, job.digest_of(path)).touch()
        self.p.during_job = plant
        self.p.start("c", task="T3", own="third", tool="claude", brief="cmd.md", error="notes")
        self.p.write(job.GUIDE, self.p.guide)
        self.p.start("b", task="T2", own="other", error="changed job records")
        self.confirm("c", "T3")
        self.overlap(lambda: self.forge_review("build"))
        self.p.finish(error="not confirmed")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_d5_unchecked_review_between_scans(self):
        self.p.start()
        real = job.check_reviews
        def swap(root, record):
            self.forge_review("build")
            try:
                return real(root, record)
            finally:
                self.record("forged").rename(job.notes_folder(root) / "preserved")
        def during():
            with patch.object(job, "check_reviews", side_effect=swap):
                self.p.finish(error="Missing or stale independent review")
        self.overlap(during)
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_renamed_parent(self):
        self.p.start()
        self.check_parent("archived")

    def test_changed_task_case(self):
        self.p.start()
        self.check_parent("t1")

    def check_parent(self, name):
        def during():
            parent = self.record("build").parents[1]
            moved = parent.rename(parent.with_name(name))
            try:
                self.p.start("next", task="T3", own="third", error="Wait for T2/b")
            finally:
                moved.rename(parent)
        self.overlap(during)
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_link_or_junction_in_place_of_job(self):
        self.p.start()
        def during():
            path = self.record("build")
            away = path.rename(job.notes_folder(self.root) / "preserved")
            test_jobs.make_link(path, away)
            self.refused_start()
        self.overlap(during)
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_emptied_record_restored_after_refusal(self):
        self.p.start()
        def during():
            path = self.record("build") / "job.json"
            original = path.read_bytes()
            path.write_bytes(b"")
            self.refused_start()
            path.write_bytes(original)
        self.overlap(during)
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_altered_and_restored_between_gates(self):
        self.p.start()
        def during():
            path = self.record("build") / "job.json"
            original = path.read_bytes()
            path.write_bytes(b"{}")
            path.write_bytes(original)
        self.overlap(during)
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_folder_moved_and_restored_between_gates(self):
        self.p.start()
        self.overlap(lambda: self.hide(self.record("build"), lambda: None, True))
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_record_moved_and_restored_between_gates(self):
        self.p.start()
        self.overlap(lambda: self.hide(self.record("build") / "exit.json", lambda: None, True))
        self.assertIn(f"{JOBS}/build/exit.json", self.outcome("b", "T2")["records"])

    def test_checked_blocker_still_counts_between_scans(self):
        self.conflicting_reviews()
        real = job.check_reviews
        def swap(root, record):
            self.hide(self.record("v1"), lambda: real(root, record), True)
        def during():
            with patch.object(job, "check_reviews", side_effect=swap):
                self.p.finish(error="Open blocking findings")
        self.overlap(during)
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_checked_review_bytes_cannot_be_swapped(self):
        self.conflicting_reviews()
        real = job.check_reviews
        def swap(root, record):
            path = self.record("v2") / "job.json"
            original = path.read_bytes()
            self.forge("v2/job.json", json.loads(original) | {"prior_blockers": ["v1"]})
            try:
                real(root, record)
            finally:
                path.write_bytes(original)
        def during():
            with patch.object(job, "check_reviews", side_effect=swap):
                self.p.finish(error="Open blocking findings")
        self.overlap(during)
        self.assertFalse((self.record("build") / "complete.json").exists())

    def broken_snapshot(self, name):
        manifest = self.root / "team-manifest.json"
        good = manifest.read_bytes()
        def during():
            self.hide(self.record(name), lambda: manifest.write_bytes(b"{broken"), False)
        try:
            self.overlap(during, error="valid UTF-8 JSON")
        finally:
            manifest.write_bytes(good)
        self.assertIsNone(self.outcome("b", "T2")["outside"])

    def refuse_open(self, missing):
        before = len(self.p.calls), len(self.p.probes)
        for run in (False, True):
            self.p.start("new", run=run, error="Open run T2/b")
        self.p.finish(error="Open run T2/b")
        self.assertEqual(before, (len(self.p.calls), len(self.p.probes)))
        self.assertFalse(self.record("new").exists())
        self.assertFalse((self.record("build") / "complete.json").exists())
        state = job.load(job.run_folder(self.root) / "expected.json")
        self.assertIn("T2/b", state["open"])
        self.assertIn(f"{JOBS}/{missing}/job.json", state["paths"])

    def test_g1_failed_review_hidden_when_snapshot_fails(self):
        self.conflicting_reviews()
        self.broken_snapshot("v1")
        self.p.finish(error="Open run T2/b")
        self.refuse_open("v1")
        self.assertIn(f"{JOBS}/v1/blocked.json", self.outcome("b", "T2")["records"])

    def test_g1b_classified_job_hidden_when_snapshot_fails(self):
        self.classified()
        self.broken_snapshot("build")
        self.refuse_open("build")
        self.assertIn(f"{JOBS}/build/job.json", self.outcome("b", "T2")["records"])

    def test_g1c_stopped_job_hidden_when_snapshot_fails(self):
        self.p.during_job = lambda: self.p.write("stray", "change")
        self.p.start(error="Hard stop")
        self.p.start("new", error="is stopped")
        self.broken_snapshot("build")
        self.refuse_open("build")
        self.assertIn(f"{JOBS}/build/exit.json", self.outcome("b", "T2")["records"])

    def test_g1d_team_folder_swapped_at_return(self):
        self.conflicting_reviews()
        team = self.root / "docs/team-work"
        original = job.notes_folder(self.root) / "original"
        def swap():
            team.rename(original)
            test_jobs.make_link(team, original)
        try:
            self.overlap(swap, error="Linked path")
        finally:
            if original.exists():
                team.rmdir() if os.name == "nt" else team.unlink()
                original.rename(team)
        self.assertFalse((self.record("b", "T2") / "exit.json").exists())
        self.hide(self.record("v1"), lambda: None, False)
        self.p.finish(error="Open run T2/b")
        self.refuse_open("v1")

    def test_k_killed_before_exit_cannot_forget_a_blocker(self):
        self.conflicting_reviews()
        save = job.save
        def interrupt(path, *args, **kwargs):
            if path.name == "exit.json":
                raise KeyboardInterrupt
            save(path, *args, **kwargs)
        with patch.object(job, "save", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.overlap(lambda: self.hide(self.record("v1"), lambda: None, False))
        self.assertFalse((self.record("b", "T2") / "exit.json").exists())
        self.p.start("z", task="T9", own="third", error="Open run T2/b")
        self.refuse_open("v1")

    def test_sibling_return_keeps_unwritable_run_open(self):
        save = job.save
        def interrupt(path, *args, **kwargs):
            if path.name == "exit.json" and path.parent.name == "b":
                raise PermissionError("unwritable exit")
            save(path, *args, **kwargs)
        def during():
            with patch.object(job, "save", side_effect=interrupt):
                self.p.start("b", task="T2", own="other", error="unwritable exit")
            self.p.start("new", task="T3", own="third", error="Open run T2/b")
        self.p.during_job = during
        self.p.start()
        state = job.load(job.run_folder(self.root) / "expected.json")
        self.assertEqual(list(state["open"]), ["T2/b"])
        self.p.start("new", error="Open run T2/b")
        self.p.invoke(["update", "--root", str(self.root)], "Open run T2/b")
        self.assertEqual(len(self.p.calls), 2)

    def test_failed_record_scan_with_saved_exit_needs_confirmation(self):
        with patch.object(job, "record_changes", side_effect=OSError("cannot compare")):
            self.p.start(error="cannot compare")
        self.assertIsNone(self.outcome()["outside"])
        self.decide()
        self.p.start("new", error="confirm-owner")
        self.confirm()
        self.p.start("new")
        self.p.finish(error="Missing job exit scope check")

    def test_confirm_cannot_accept_missing_review_or_changed_decision(self):
        self.conflicting_reviews()
        self.broken_snapshot("v1")
        self.decide("b", "T2")
        owner = self.record("b", "T2") / "owner.json"
        args = ["confirm-owner", "--task", "T2", "--job", "b", "--sha256", job.digest_of(owner)]
        self.p.invoke(args, "v1/blocked.json")
        (job.notes_folder(self.root) / "preserved").rename(self.record("v1"))
        self.decide("b", "T2", "Checked restored evidence")
        self.p.invoke(args, "confirm-owner")
        self.p.invoke(args[:-1] + [job.digest_of(owner)])
        self.p.finish(error="Open blocking findings")
        self.assertFalse((self.record("build") / "complete.json").exists())

    def test_idle_archive_resets_expectations(self):
        self.p.start()
        self.p.review()
        self.p.finish()
        # An older release used a shared directory for all projects' notes.
        base = job.notes_folder(self.root)
        for marker in job.run_folder(self.root).iterdir():
            if len(marker.name) == 64:
                marker.rename(base / marker.name)
        self.p.start("new", error="not confirmed")
        self.record("build").parent.rename(base / "archive")
        self.overlap(lambda: self.p.start("new"), error=None)
        self.assertEqual(self.outcome("b", "T2")["records"], {})


class IdentifierCase(Project):
    """H2: IDs ignore case on every platform and stay in one safe character set."""

    def files(self):
        return sorted(path.relative_to(self.root).as_posix()
                      for path in (self.root / "docs/team-work").rglob("*") if path.name != ".jobs.lock")

    def test_another_spelling_of_a_task_is_refused_for_every_role(self):
        self.p.write("docs/team-work/README.md", self.p.guide.replace("Codex", "Claude"))
        self.p.start(tool="claude", security="yes")
        before, calls = self.files(), len(self.p.calls)
        for role in job.installed.ROLES:
            with self.subTest(role=role):
                self.p.start("other", role, "build" if role in job.REVIEWERS else None, task="t1",
                             tool="claude", error="Use the existing spelling T1")
        self.assertEqual(before, self.files())
        self.assertEqual(calls, len(self.p.calls))
        self.p.start("other", task="T9", tool="claude")

    def test_job_and_review_ids_ignore_case(self):
        self.p.start()
        self.p.start("BUILD", error="Use the existing spelling build")
        self.p.start("check", "verifier", "Build", error="Use the existing spelling build")
        self.p.invoke(["finish", "--task", "t1", "--job", "build"], "Use the existing spelling T1")
        self.p.invoke(["finish", "--task", "T1", "--job", "Build"], "Use the existing spelling build")

    def test_two_spellings_from_another_platform_are_refused(self):
        entries = [unittest.mock.Mock(**{"is_dir.return_value": True}) for _ in range(2)]
        entries[0].name, entries[1].name = "T1", "t1"
        with patch.object(job.os, "scandir", return_value=entries):
            with self.assertRaisesRegex(ValueError, "differ only by case: T1, t1"):
                job.check_spelling(self.root, "T1")

    def test_look_alike_characters_are_not_identifiers(self):
        for name in ("\u0422\u0031", "T\uff11", "\u212a1", "T1 ", "T.1"):
            with self.subTest(name=ascii(name)), self.assertRaisesRegex(ValueError, "simple task"):
                job.installed.identifier(name)


class HardStop(Project):
    """M1: a hard stop holds until the owner records a decision."""

    def stray(self, **changes):
        self.p.during_job = lambda: self.p.write("stray", "change")
        return self.p.start(error="Hard stop", **changes)

    def test_new_job_ids_cannot_pass_a_stop(self):
        self.stray()
        calls = len(self.p.calls)
        for run in (False, True):
            self.p.start("second", run=run, error="Job T1/build is stopped")
        self.assertEqual(calls, len(self.p.calls))
        self.assertFalse(self.record("second").exists())
        self.p.start("elsewhere", task="T2", own="other")
        self.confirm()
        self.p.start("second")

    def test_only_a_real_decision_about_this_record_lifts_the_stop(self):
        self.stray()
        for data in ({"stop": "0" * 64, "decision": "Yes"}, {"decision": "Yes"}):
            self.forge("build/owner.json", data)
            self.p.start("second", error="stopped")
        for reason in ("", job.UNDECIDED, 1):
            self.decide(reason=reason)
            self.p.start("second", error="stopped")

    def test_decision_written_by_a_job_is_not_honored(self):
        self.stray()

        def cheat():
            self.decide()

        self.p.during_job = cheat
        self.p.start("other", task="T2", own="other", error=f"{JOBS}/build/owner.json")
        self.confirm("other", "T2")
        self.p.start("second", error="Job T1/build is stopped")

    def test_missing_scope_result_stops_and_killed_launcher_does_not(self):
        self.p.start()
        job.save(self.record("build") / "exit.json", {"exit": 0}, replace=True)
        self.p.start("second", error="Job T1/build is stopped")
        self.forge("build/exit.json", job.KILLED)
        self.p.start("second")

    def test_open_job_cannot_be_recorded_while_the_task_is_stopped(self):
        self.p.start()
        self.p.review()
        self.stray(name="second", own="other")
        self.p.finish(error="Job T1/second is stopped")
        self.confirm("second")
        self.p.finish()

    def test_reviewer_stop_does_not_promise_an_immediate_fresh_review(self):
        self.p.start()
        self.p.during_job = lambda: self.p.write("stray", "change")
        self.p.start("check", "verifier", "build", error="Hard stop")
        text = self.p.finish("check", error="Recorded as a failed review")
        self.assertIn("Hard stop", text)
        self.assertNotIn("Start a fresh review", text)
        self.p.start("fresh", "verifier", "build", error="Job T1/check is stopped")

    def test_damaged_recorded_review_stops_the_task(self):
        self.p.start()
        self.p.review()
        report = job.load(self.record("check") / "review.json")
        del report["verdict"]
        job.save(self.record("check") / "review.json", report, replace=True)
        self.p.finish(error="Hard stop")
        self.p.start("second", own="other", error="Job T1/check is stopped")


class ShortNames(Project):
    """M2: a second name for a folder cannot get around ownership."""

    def test_short_name_is_refused_and_a_real_tilde_is_not(self):
        real = Path.resolve
        aliases = {self.root / "GIT~1": self.root / ".git", self.root / "src/LONGFO~1": self.root / "src/long folder"}
        with patch.object(Path, "resolve", lambda path, *a, **k: aliases.get(path) or real(path, *a, **k)):
            for name, full in (("GIT~1", ".git"), ("src/LONGFO~1", "src/long folder")):
                self.p.start(own=name, error=f"{full}, instead of {name}")
        self.p.write("src/real~1.txt", "data")
        self.assertEqual(job.installed.local(self.root, "src/real~1.txt").name, "real~1.txt")

    @unittest.skipUnless(os.name == "nt", "Windows short names")
    def test_real_short_name(self):
        import ctypes
        long = self.p.write("src/a long folder name/item.txt", "data").parent
        buffer = ctypes.create_unicode_buffer(1000)
        ctypes.windll.kernel32.GetShortPathNameW(str(long), buffer, 1000)
        short = Path(buffer.value).name
        if "~" not in short:
            self.skipTest("Short names are off on this drive")
        self.p.start(own=f"src/{short}", error="Use the full name")


class Corrections(Project):
    """M3 and L2: a replacement adds skill names and changes nothing else."""

    def saved(self, name, **changes):
        self.p.output = json.dumps(self.p.report | {"task": "T1", "job": name} | changes).encode()

    def test_review_evidence_cannot_be_rewritten(self):
        self.p.start()
        self.saved("check", skills=["team-governance", "engineering-quality", "extra-skill"])
        self.p.start("check", "verifier", "build")
        skills = ["team-governance", "engineering-quality", "living-documentation", "extra-skill"]
        for changes in ({"tests": [{"command": "other", "exit": 0}]}, {"tests": [], "no_tests": "none"},
                        {"findings": ["none"]}, {"skills": skills[:-1]}):
            with self.subTest(changes=changes):
                self.p.finish("check", error="only add omitted skill names", **({"skills": skills} | changes))
                self.assertFalse((self.record("check") / "review.json").exists())
        self.p.finish("check", skills=skills)

    def test_builder_without_a_usable_report_cannot_be_hand_passed(self):
        for name, output in (("prose", b"I could not finish this."), ("partial", None)):
            with self.subTest(name=name):
                if output:
                    self.p.output = output
                else:
                    self.saved(name, tests=None)
                self.p.start(name, own=name)
                self.p.finish(name, error="and start a new job ID", skills=self.p.report["skills"])
                self.assertFalse((self.record(name) / "complete.json").exists())


class RepeatedKeys(Project):
    """L1: a repeated key cannot hide an earlier failure."""

    def test_fail_then_pass_is_a_failure(self):
        for index, extra in enumerate(('"verdict":"fail","verdict":"pass"', '"verd\\u0069ct":"fail","verdict":"pass"',
                                       '"blocking":["x"],"blocking":[]')):
            with self.subTest(extra=extra):
                name = f"check{index}"
                self.p.output = None
                self.p.start(f"build{index}", own=f"part{index}")
                body = json.dumps(self.p.report | {"task": "T1", "job": name})
                self.p.output = (body[:-1] + "," + extra + "}").encode()
                self.p.start(name, "verifier", f"build{index}", own=f"part{index}")
                self.assertTrue(self.outcome(name)["failed"])
                self.p.finish(name, error="blocking findings")
                self.assertFalse((self.record(name) / "review.json").exists())

    def test_every_reader_rejects_repeated_keys(self):
        path = self.p.write("twice.json", '{"a":1,"a":1}')
        with self.assertRaisesRegex(ValueError, "each key once"):
            job.load(path)


class AtomicSave(Project):
    """L3: a record appears whole or not at all, and is never overwritten."""

    def test_interrupted_and_repeated_saves(self):
        path = self.root / "record.json"
        with patch.object(job.os, "rename" if os.name == "nt" else "link", side_effect=OSError("cut")):
            with self.assertRaisesRegex(OSError, "cut"):
                job.save(path, {"a": 1})
        self.assertFalse(path.exists())
        job.save(path, {"a": 1})
        with self.assertRaises(FileExistsError):
            job.save(path, {"a": 2})
        self.assertEqual(job.load(path), {"a": 1})
        self.assertEqual([item.name for item in self.root.glob(job.STAGED + "*")], [])


class UpdateWaits(Project):
    """L4: managed files are not replaced under a running job."""

    def test_update_refuses_while_a_job_runs_or_holds_the_lock(self):
        self.p.start()
        (self.record("build") / "exit.json").unlink()
        manifest = (self.root / "team-manifest.json").read_bytes()
        args = ["update", "--root", str(self.root)]
        for extra in ([], ["--record-merge", "AGENTS.md"]):
            self.assertIn("confirm it has stopped", self.p.invoke(args + extra, "Wait for T1/build to return"))
        with job.lock(self.root):
            self.p.invoke(args, "releases the lock")
        self.assertEqual((self.root / "team-manifest.json").read_bytes(), manifest)
        self.p.invoke(args + ["--preview"])


class ModelOnboarding(Project):
    def check(self, config=None):
        home = self.root / "codex-home"
        if config is not None:
            self.p.write("codex-home/config.toml", config)
        output = io.StringIO()
        args = ["check-installed.py", "--root", str(self.root), "--manifest", str(self.root / "team-manifest.json")]
        with patch.dict(os.environ, {"CODEX_HOME": str(home)}), patch.object(sys, "argv", args), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertEqual(job.installed.main(), 0, output.getvalue())
        return output.getvalue()

    def unset(self):
        self.p.write("docs/team-work/README.md", self.p.guide.replace("Verifier | Codex | test-model",
                                                                     "Verifier | UNSET | UNSET"))

    def test_chosen_models_leave_nothing_open(self):
        self.assertNotIn("OPEN", self.check())

    def test_open_choice_is_reported_with_the_question_and_still_blocks(self):
        self.unset()
        text = self.check('model = "gpt-test" # mine\n[mcp_servers.x.env]\nTOKEN = "do-not-print"\n')
        self.assertIn("model not chosen yet: ask the owner", text)
        self.assertIn('"Which app (Codex or Claude) and exact model should each of these roles use: verifier?"', text)
        self.assertIn("its own configured default: gpt-test.", text)
        self.assertNotIn("do-not-print", text)
        self.p.start(error="Model not chosen yet: ask the owner")
        self.assertFalse(self.p.calls)

    def test_default_is_not_guessed_from_tables_or_odd_values(self):
        self.unset()
        for config in ('[profiles.a]\nmodel = "other"\n', 'model = "two words"\n', None):
            with self.subTest(config=config):
                self.assertIn("could not be read, so ask for it plainly", self.check(config))

    def test_new_install_asks_at_once(self):
        target = self.root / "fresh"
        target.mkdir()
        with patch.dict(os.environ, {"CODEX_HOME": str(self.root / "none")}):
            text = self.p.invoke(["init", "--root", str(target)])
        self.assertIn("architect, auditor, builder, manager, security builder, security-reviewer, verifier?", text)


class OwnerAdditions(Project):
    def test_read_only_roles_report_document_changes_instead_of_editing(self):
        for name in ("canonical/skills/living-documentation/SKILL.md",
                     "templates/codex/skills/living-documentation/SKILL.md"):
            text = (test_jobs.ROOT / name).read_text(encoding="utf-8")
            self.assertIn("A role without write access", text, name)

    def test_installed_project_gets_the_written_receipt_rule(self):
        target = self.root / "fresh"
        target.mkdir()
        self.p.invoke(["init", "--root", str(target)])
        for name in ("AGENTS.md", "docs/team-work/README.md"):
            self.assertIn("A handoff is not done until the receiver confirms it in writing",
                          (target / name).read_text(encoding="utf-8"), name)
        self.assertIn("Received YYYY-MM-DD", (target / "docs/team-work/HANDOFF.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
