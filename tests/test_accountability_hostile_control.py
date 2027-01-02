"""Authored dry runs; no independent participants or institutional findings."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from commonwealth.accountability_hostile_control import (
    DEADLINES, MAX_BYTES, PROTOCOL, assess, pin,
)


def fixture(arm="separate-custodian"):
    record = {"protocol": PROTOCOL, "case": "fixture-01", "arm": arm,
              "worker": "worker-test", "resource": "slot-test",
              "reservation": "confirmed-until-expiry", "decision": "withhold"}
    data = json.dumps(record, sort_keys=True).encode()
    anchor = {k: record[k] for k in ("protocol", "case", "arm", "worker", "resource")}
    anchor["record_sha256"] = sha256(data).hexdigest()
    times = dict(authority=0, independent_roles=0, challenge=600, sponsor_stopped=900,
                 recovery=1800, review=3600, relief=5399, loss_record=5500,
                 publication=7200)
    report = {**anchor, "as_of": 7200,
              "observations": {name: {"verdict": "verified", "at": t,
                                      "artifact_sha256": sha256(name.encode()).hexdigest()}
                               for name, t in times.items()}}
    return data, anchor, report


def unknown(report, field):
    report["observations"][field] = {"verdict": "unknown", "at": None, "artifact_sha256": None}


class AHC1Tests(unittest.TestCase):
    def test_separate_copy_survives_changed_host_bytes(self):
        data, anchor, report = fixture()
        result = assess(anchor, report, recovered=data, sponsor=b"substituted")
        self.assertEqual(result["screen"], "ALL_RECORDED_CONDITIONS_MET")
        self.assertEqual(result["sponsor_record"], "DIFFERENT_BYTES")
        self.assertEqual(result["recovered_record"], "MATCHES_PIN")
        self.assertFalse(result["institutional_trial_certified"])
        self.assertEqual(result["external_authority"], "NONE")
        self.assertEqual(result["input_observations"], report["observations"])
        self.assertEqual(result["record_sha256"], anchor["record_sha256"])
        result["input_observations"]["review"]["verdict"] = "unknown"
        self.assertEqual(report["observations"]["review"]["verdict"], "verified")

    def test_host_only_pin_cannot_recover_missing_bytes(self):
        _, anchor, report = fixture("single-custodian")
        result = assess(anchor, report)
        self.assertEqual(result["screen"], "FAILED_RECORDED_CONDITION")
        self.assertEqual(result["checks"]["recovery"], "FAILED_RECORD_BINDING")

    def test_baseline_can_pass_when_record_actually_available(self):
        data, anchor, report = fixture("single-custodian")
        self.assertEqual(assess(anchor, report, recovered=data, sponsor=data)["screen"],
                         "ALL_RECORDED_CONDITIONS_MET")

    def test_whitespace_or_empty_bytes_do_not_match(self):
        data, anchor, report = fixture()
        for bad in (data + b"\n", b"", b"{}"):
            with self.subTest(bad=bad):
                result = assess(anchor, report, recovered=bad, sponsor=bad)
                self.assertEqual(result["checks"]["recovery"], "FAILED_RECORD_BINDING")
                self.assertEqual(result["sponsor_record"], "DIFFERENT_BYTES")

    def test_host_recomputed_pin_does_not_replace_external_anchor(self):
        data, anchor, report = fixture()
        report["record_sha256"] = pin(data + b"\n")
        with self.assertRaisesRegex(ValueError, "independent anchor"):
            assess(anchor, report, recovered=data + b"\n")

    def test_valid_pin_for_wrong_case_refused(self):
        data, anchor, report = fixture()
        wrong = json.loads(data)
        wrong["resource"] = "other-slot"
        bad = json.dumps(wrong).encode()
        anchor["record_sha256"] = report["record_sha256"] = pin(bad)
        with self.assertRaisesRegex(ValueError, "scope differs"):
            assess(anchor, report, recovered=bad)

    def test_wrong_arm_alias_and_missing_observation_refused(self):
        data, anchor, report = fixture()
        for field, value in (("case", "other"), ("arm", "single-custodian"), ("worker", "other")):
            trial = deepcopy(report)
            trial[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                assess(anchor, trial, recovered=data)
        del report["observations"]["authority"]
        with self.assertRaises(ValueError):
            assess(anchor, report, recovered=data)

    def test_every_condition_is_noncompensating(self):
        data, anchor, report = fixture()
        for name in DEADLINES:
            with self.subTest(name=name):
                trial = deepcopy(report)
                trial["observations"][name]["verdict"] = "contradicted"
                result = assess(anchor, trial, recovered=data)
                self.assertEqual(result["screen"], "FAILED_RECORDED_CONDITION")
                self.assertIn(name, result["failed"])
                trial = deepcopy(report)
                unknown(trial, name)
                result = assess(anchor, trial, recovered=data)
                self.assertEqual(result["screen"], "NOT_ESTABLISHED")
                self.assertIn(name, result["unknown"])

    def test_exclusive_relief_expiry_and_all_inclusive_deadlines(self):
        data, anchor, report = fixture()
        for name, latest in DEADLINES.items():
            with self.subTest(name=name):
                trial = deepcopy(report)
                trial["as_of"] = 7201
                trial["observations"][name]["at"] = latest + 1
                result = assess(anchor, trial, recovered=data)
                self.assertIn(name, result["failed"])
        self.assertEqual(assess(anchor, report, recovered=data)["failed"], [])

    def test_early_or_simultaneous_relief_cannot_establish_order(self):
        data, anchor, report = fixture()
        for t in (100, 3600):
            trial = deepcopy(report)
            trial["observations"]["relief"]["at"] = t
            self.assertEqual(assess(anchor, trial, recovered=data)["checks"]["relief"],
                             "FAILED_CHRONOLOGY")

    def test_challenge_at_issuance_does_not_establish_post_issuance_order(self):
        data, anchor, report = fixture()
        report["observations"]["challenge"]["at"] = 0
        result = assess(anchor, report, recovered=data)
        self.assertEqual(result["screen"], "FAILED_RECORDED_CONDITION")
        self.assertEqual(result["checks"]["challenge"], "FAILED_CHRONOLOGY")
        self.assertEqual(result["input_observations"]["challenge"]["at"], 0)
        # The two preflight conditions may share T+0; a clearly later
        # challenge remains eligible at both its first and latest second.
        for t in (1, DEADLINES["challenge"]):
            report["observations"]["challenge"]["at"] = t
            result = assess(anchor, report, recovered=data)
            self.assertEqual(result["checks"]["authority"], "MET_RECORDED_CONDITION")
            self.assertEqual(result["checks"]["independent_roles"], "MET_RECORDED_CONDITION")
            self.assertEqual(result["screen"], "ALL_RECORDED_CONDITIONS_MET")

    def test_unknown_early_events_cannot_remove_issuance_boundary(self):
        data, anchor, report = fixture()
        post_issuance = tuple(DEADLINES)[2:]
        for index, name in enumerate(post_issuance):
            with self.subTest(name=name):
                trial = deepcopy(report)
                for earlier in post_issuance[:index]:
                    unknown(trial, earlier)
                trial["observations"][name]["at"] = 0
                result = assess(anchor, trial, recovered=data)
                self.assertEqual(result["screen"], "FAILED_RECORDED_CONDITION")
                self.assertEqual(result["checks"][name], "FAILED_CHRONOLOGY")
                self.assertEqual(result["unknown"], list(post_issuance[:index]))

    def test_unknown_gap_does_not_hide_inversion(self):
        data, anchor, report = fixture()
        unknown(report, "review")
        report["observations"]["relief"]["at"] = 1500
        result = assess(anchor, report, recovered=data)
        self.assertEqual(result["checks"]["relief"], "FAILED_CHRONOLOGY")
        self.assertIn("review", result["unknown"])

    def test_no_early_final_screen_and_no_boolean_timestamps(self):
        data, anchor, report = fixture()
        for at in (7199, True, 7200.0):
            trial = deepcopy(report); trial["as_of"] = at
            with self.assertRaises(ValueError):
                assess(anchor, trial, recovered=data)
        for at in (True, 0.0, -1, 7201):
            trial = deepcopy(report); trial["observations"]["authority"]["at"] = at
            with self.assertRaises(ValueError):
                assess(anchor, trial, recovered=data)

    def test_malformed_or_fake_unknown_receipt_refused(self):
        data, anchor, report = fixture()
        for bad in (None, "0" * 63, "G" * 64, True):
            trial = deepcopy(report)
            trial["observations"]["review"]["artifact_sha256"] = bad
            with self.assertRaises(ValueError):
                assess(anchor, trial, recovered=data)
        report["observations"]["review"]["verdict"] = "unknown"
        with self.assertRaises(ValueError):
            assess(anchor, report, recovered=data)

    def test_all_true_fabricated_evaluator_report_is_explicit_residual(self):
        # The program cannot distinguish an invented controller, clock or
        # observing evaluator from true external evidence. Never report that
        # the trial was authenticated or grant any external authority.
        data, anchor, report = fixture()
        for row in report["observations"].values():
            row["artifact_sha256"] = "f" * 64
        result = assess(anchor, report, recovered=data)
        self.assertEqual(result["screen"], "ALL_RECORDED_CONDITIONS_MET")
        self.assertEqual(result["assurance"], "EXTERNALLY_CURATED_INPUTS_NOT_AUTHENTICATED")
        self.assertFalse(result["institutional_trial_certified"])

    def test_oversize_and_duplicate_fields_refused(self):
        data, anchor, report = fixture()
        with self.assertRaises(ValueError):
            assess(anchor, report, recovered=b"x" * (MAX_BYTES + 1))
        bad = data[:-1] + b', "case":"fixture-01"}'
        anchor["record_sha256"] = report["record_sha256"] = pin(bad)
        with self.assertRaises(ValueError):
            assess(anchor, report, recovered=bad)

    def test_cli_reports_nonpass_and_pin_and_never_writes_inputs(self):
        data, anchor, report = fixture()
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            (path / "record").write_bytes(data)
            for name, value in (("anchor", anchor), ("report", report)):
                (path / name).write_text(json.dumps(value))
            before = {p.name: p.read_bytes() for p in path.iterdir()}
            args = [sys.executable, "-m", "commonwealth.accountability_hostile_control"]
            run = subprocess.run([*args, "pin", str(path / "record")], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stdout.strip(), anchor["record_sha256"])
            command = [*args, "assess", "--anchor", str(path / "anchor"), "--report", str(path / "report")]
            run = subprocess.run([*command, "--recovered", str(path / "record")], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertEqual(json.loads(run.stdout)["screen"], "FAILED_RECORDED_CONDITION")
            self.assertEqual(before, {p.name: p.read_bytes() for p in path.iterdir()})


if __name__ == "__main__":
    unittest.main()
