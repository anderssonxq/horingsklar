"""Run the Phase 1 acceptance demonstration through real CLI subprocesses.

All saved input and output here is synthetic development material. No human gold.
Each invocation has a new directory; earlier records are never overwritten.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from horingsklar.common import code_fingerprint, write_json

CLOCK = "2026-11-05T12:00:00+01:00"


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = ROOT / "runs" / ("phase1-" + stamp)
    directory.mkdir(parents=True, exist_ok=False)
    records = []

    def execute(label, args, expected=0, environment=None):
        command = [sys.executable, *args]
        env = dict(os.environ)
        env["PYTHONUTF8"] = "1"
        if environment:
            env.update(environment)
        completed = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                   encoding="utf-8", errors="strict", timeout=60)
        (directory / (label + ".stdout.txt")).write_bytes(completed.stdout.encode("utf-8"))
        (directory / (label + ".stderr.txt")).write_bytes(completed.stderr.encode("utf-8"))
        records.append({"label": label, "argv": command, "cwd": str(ROOT),
                        "environment_overrides": {"PYTHONUTF8": "1", **(environment or {})},
                        "expected_exit": expected, "observed_exit": completed.returncode})
        write_json(directory / "commands.json", records)
        print(f"{label}: exit {completed.returncode} (expected {expected})")
        if completed.returncode != expected:
            raise RuntimeError(f"Acceptance command failed: {label}; inspect saved logs.")
        return json.loads(completed.stdout) if completed.stdout.strip().startswith("{") else None

    execute("tests", ["-m", "unittest", "discover", "-s", "tests", "-v"])
    normal = execute("normal", ["-m", "horingsklar", "run", "fixtures/normal.json", "--clock", CLOCK, "--out", str(directory / "normal")])
    assert normal["status"] == "ready_for_review"
    execute("verify", ["-m", "horingsklar", "verify", normal["directory"]])
    tampered = directory / "tampered-copy"
    shutil.copytree(normal["directory"], tampered)
    card = tampered / "card.md"
    card.write_bytes(card.read_bytes().replace(b"2026-11-20", b"2026-11-19", 1))
    tamper = execute("tamper_verify", ["-m", "horingsklar", "verify", str(tampered)], expected=1)
    assert tamper["verified"] is False and tamper["code"] == "artifact_digest_mismatch"
    uncertain = execute("missing_year", ["-m", "horingsklar", "run", "fixtures/missing_year.json", "--clock", CLOCK, "--out", str(directory / "missing-year")])
    assert uncertain["status"] == "needs_review"
    execute("verify_missing_year", ["-m", "horingsklar", "verify", uncertain["directory"]])
    rejection = execute("pending_review", ["-m", "horingsklar", "run", "fixtures/real_review_pending.json", "--clock", CLOCK, "--out", str(directory / "pending-review")], expected=2)
    assert rejection["failure_code"] == "human_review_incomplete"
    scope = execute("two_sources", ["-m", "horingsklar", "run", "fixtures/two_sources.json", "--clock", CLOCK, "--out", str(directory / "scope")], expected=2)
    assert scope["failure_code"] == "exactly_one_source_supported"
    stopped = execute("stop", ["-m", "horingsklar", "run", "fixtures/normal.json", "--clock", CLOCK, "--out", str(directory / "stopped")], expected=2, environment={"HORINGSKLAR_STOP": "1"})
    assert stopped["failure_code"] == "stop_requested"
    report = {"all_expected_outcomes_observed": True, "engine_sha256": code_fingerprint(),
              "normal_run_id": Path(normal["directory"]).name,
              "normal_run": normal["directory"], "uncertainty_run": uncertain["directory"],
              "tampered_copy": str(tampered), "rejected_run": rejection["directory"],
              "stopped_run": stopped["directory"], "independent_evaluation": False}
    write_json(directory / "summary.json", report)
    print("Evidence directory: " + str(directory))


if __name__ == "__main__":
    main()
