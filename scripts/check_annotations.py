"""CLI acceptance checks using ARTIFICIAL_DEVELOPMENT records only."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from horingsklar.common import Failure, read_json, write_json


def historical_run_name(summary):
    """Prefer portable IDs; interpret legacy path syntax explicitly, not by OS."""
    name = summary.get("normal_run_id")
    if name is None:
        path = summary.get("normal_run")
        if not isinstance(path, str):
            raise Failure("invalid_historical_run_identity")
        name = (PureWindowsPath(path) if "\\" in path else PurePosixPath(path)).name
    if not isinstance(name, str) or not re.fullmatch(r"\d{8}T\d{12}Z-[0-9a-f]{8}", name):
        raise Failure("invalid_historical_run_identity")
    return name


def main():
    directory = ROOT / "runs" / ("annotations-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    directory.mkdir(parents=True)
    commands = []
    def execute(name, args, expected=0):
        argv = [sys.executable, "-m", "horingsklar", *map(str, args)]
        completed = subprocess.run(argv, cwd=ROOT, env={**os.environ, "PYTHONUTF8": "1"}, capture_output=True, encoding="utf-8", timeout=30)
        (directory / (name + ".stdout.txt")).write_bytes(completed.stdout.encode("utf-8"))
        (directory / (name + ".stderr.txt")).write_bytes(completed.stderr.encode("utf-8"))
        commands.append({"name": name, "argv": argv, "cwd": str(ROOT), "environment_overrides": {"PYTHONUTF8": "1"}, "expected_exit": expected, "observed_exit": completed.returncode})
        write_json(directory / "commands.json", commands)
        print(f"{name}: exit {completed.returncode} (expected {expected})")
        if completed.returncode != expected:
            raise RuntimeError("Unexpected annotation CLI exit; inspect retained logs")
        return json.loads(completed.stdout)

    execute("blank", ["annotation-template", "fixtures/normal.json", "--clock", "2026-11-05T12:00:00+01:00", "--out", directory / "blank"])
    execute("pending_rejected", ["annotation-check", directory / "blank/R1.json", directory / "blank/R2.json", "--out", directory / "pending-check"], 1)
    summaries = []
    for name in ("normal", "missing_year", "missed_audience"):
        fixture = ROOT / "fixtures/annotations" / name
        destination = directory / name
        execute(name + "_check", ["annotation-check", fixture / "R1.json", fixture / "R2.json", "--out", destination / "checked"])
        execute(name + "_agreement", ["annotation-agree", fixture / "R1.json", fixture / "R2.json", fixture / "adjudication.json", "--out", destination / "agreed"])
        prediction = execute(name + "_prediction", ["run", fixture / "packet.json", "--clock", "2026-11-05T12:00:00+01:00", "--out", destination / "predictions"])
        execute(name + "_comparison", ["annotation-compare", prediction["directory"], destination / "agreed", "--out", destination / "comparison"])
        report = read_json(destination / "comparison/comparison.json")
        if name == "normal":
            assert report["wrong_asserted_fields"] == []
        expected = {"missing_year": ("deadline", "appropriate_uncertainty"), "missed_audience": ("audience", "missing_information")}
        if name in expected:
            field, outcome = expected[name]
            assert next(r for r in report["fields"] if r["field"] == field)["outcome"] == outcome
        summaries.append({"fixture": name, "record_kind": report["record_kind"], "outcomes": {r["field"]: r["outcome"] for r in report["fields"]}})
    # Also compare a genuinely existing checkpoint prediction without rerunning it.
    checkpoint = read_json(ROOT / "evidence/phase1-checkpoint/acceptance/summary.json")
    old_name = historical_run_name(checkpoint)
    execute("historical_prediction", ["annotation-compare", ROOT / "evidence/phase1-checkpoint/acceptance/normal" / old_name, directory / "normal/agreed", "--out", directory / "historical-comparison"])
    write_json(directory / "summary.json", {"artificial_development_only": True, "genuine_annotations": "pending", "cases": summaries})
    print("Evidence directory: " + str(directory))


if __name__ == "__main__":
    main()
