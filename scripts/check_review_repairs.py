"""Retain actual repair commands/logs and fresh synthetic regression evidence."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from horingsklar.common import read_json, write_json


def assert_observations(observations):
    fixes = {"negated_before_cue", "negated_after_date", "former_deadline", "event_only_audience", "cross_reference", "raw_text_bound", "unknown_result_schema", "invalid_temporal_types"}
    expected = fixes | {"missing_year_known_time", "historical_path_portability", "model_boundary"}
    names = [r["case"] for r in observations]
    if set(names) != expected or len(names) != len(expected):
        raise RuntimeError("Missing, duplicate or unexpected probe IDs")
    for row in observations:
        if row["case"] in fixes and row.get("defect_observed") is not False:
            raise RuntimeError("Targeted repair probe failed")
        if row["case"] == "missing_year_known_time" and row.get("defect_observed") is not True:
            raise RuntimeError("Deferred v1 temporal behavior changed")
        if row["case"] == "model_boundary" and row.get("alternative_accepted") is not False:
            raise RuntimeError("v1 parser equivalence changed")
        if row["case"] == "historical_path_portability" and row.get("historical_compare_with_actual_path") != "completed":
            raise RuntimeError("Historical comparison failed")


def main():
    out = ROOT / "runs" / ("review-repair-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    out.mkdir(parents=True, exist_ok=False)
    commands = []
    jobs = [("unit-tests", ["-m", "unittest", "discover", "-s", "tests", "-v"]),
            ("phase1", ["scripts/check_phase1.py"]),
            ("annotations", ["scripts/check_annotations.py"]),
            ("review-probes", ["evidence/review-repair/supplied/reproduce_findings.py", "--project", str(ROOT), "--out", str(out / "probes")])]
    for name, args in jobs:
        argv = [sys.executable, "-X", "utf8", *args]
        completed = subprocess.run(argv, cwd=ROOT, env={**os.environ, "PYTHONUTF8": "1"}, capture_output=True, encoding="utf-8", timeout=60)
        (out / (name + ".stdout.txt")).write_bytes(completed.stdout.encode("utf-8"))
        (out / (name + ".stderr.txt")).write_bytes(completed.stderr.encode("utf-8"))
        commands.append({"argv": argv, "cwd": str(ROOT), "environment_overrides": {"PYTHONUTF8": "1"}, "observed_exit": completed.returncode})
        write_json(out / "commands.json", commands)
        print(name + ": exit " + str(completed.returncode))
        if completed.returncode != 0:
            raise RuntimeError("Repair check failed; inspect retained logs")
    observations = read_json(out / "probes/review_observations.json", 2_000_000)["observations"]
    fixes = ("negated_before_cue", "negated_after_date", "former_deadline", "event_only_audience", "cross_reference", "raw_text_bound", "unknown_result_schema", "invalid_temporal_types")
    assert_observations(observations)
    write_json(out / "summary.json", {"classification": "SYNTHETIC_DEVELOPMENT_REPAIR", "fixed_probe_cases": list(fixes), "R4": "deferred", "native_environment": sys.platform, "all_required_commands_passed": True})
    print("Evidence directory: " + str(out))


if __name__ == "__main__":
    main()
