"""Synthetic saved-prediction diagnostics; not human gold or final evaluation.

Run against a source snapshot without editing application files:
  python3 runs/independent-contract/reproduce_contract_audit.py \
    --project . --out runs/independent-contract/reproduced

The script reports observations rather than requiring that defects remain present.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from unittest.mock import patch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.project.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root))

    from horingsklar.annotations import agree
    from horingsklar.common import Failure, read_json, sha, write_json
    from horingsklar.contracts import validate_metadata, validate_result
    from horingsklar.pipeline import run
    from horingsklar.scoring import compare_prediction

    clock = "2026-11-05T12:00:00+01:00"
    fixture = root / "fixtures/annotations/normal"
    agreement = out / "agreement"
    agree(fixture / "R1.json", fixture / "R2.json", fixture / "adjudication.json", agreement)
    prediction, status, failure = run(fixture / "packet.json", out / "baseline", clock)
    if failure is not None:
        raise RuntimeError("Baseline failed: " + str(failure))
    results = []

    def attempt(name, mutate, raw=False, expect_invalid=True):
        destination = out / name / "prediction"
        destination.parent.mkdir(parents=True, exist_ok=False)
        shutil.copytree(prediction, destination)
        if raw:
            mutate(destination)
        else:
            result = read_json(destination / "result.json")
            metadata = read_json(destination / "metadata.json")
            mutate(result, metadata)
            write_json(destination / "result.json", result)
            write_json(destination / "metadata.json", metadata)
        # Internally consistent artificial producer output, not undetected tampering.
        manifest = read_json(destination / "manifest.json")
        for filename in manifest:
            manifest[filename] = sha((destination / filename).read_bytes())
        write_json(destination / "manifest.json", manifest)
        comparison = out / name / "comparison"
        item = {"case": name, "classification": "ARTIFICIAL_DEVELOPMENT"}
        try:
            with patch("horingsklar.evidence.build_ledger", side_effect=AssertionError("No extraction")), patch("horingsklar.verify.build_ledger", side_effect=AssertionError("No extraction")):
                report = compare_prediction(destination, agreement, comparison)
            item.update(outcome="comparison_written", wrong_asserted_fields=report["wrong_asserted_fields"])
        except Exception as exc:
            item.update(outcome="exception", exception_type=type(exc).__name__, code=str(exc))
        item["invalid_output_record"] = (comparison / "invalid-prediction.json").exists()
        item["ordinary_comparison_record"] = (comparison / "comparison.json").exists()
        item["invalid_retention_gap_observed"] = expect_invalid and not item["invalid_output_record"]
        item["uncaught_exception_observed"] = item.get("exception_type") not in (None, "Failure")
        argv = [sys.executable, "-m", "horingsklar", "annotation-compare", str(destination), str(agreement), "--out", str(out / name / "cli-comparison")]
        process = subprocess.run(argv, cwd=root, capture_output=True, text=True, timeout=15)
        (out / name / "cli.stdout.txt").write_text(process.stdout, encoding="utf-8")
        (out / name / "cli.stderr.txt").write_text(process.stderr, encoding="utf-8")
        item["cli"] = {"argv": argv, "cwd": str(root), "returncode": process.returncode,
                       "stdout": process.stdout, "stderr": process.stderr}
        results.append(item)

    attempt("unknown_result_schema", lambda result, metadata: result.update(schema_version=999))
    attempt("bad_temporal_boolean", lambda result, metadata: result["deadline"]["value"].update(time_stated="true"))
    attempt("bad_metadata_boolean", lambda result, metadata: metadata.update(model_calls=False))
    attempt("big_elapsed_integer", lambda result, metadata: metadata.update(elapsed_seconds=10**400))
    attempt("malformed_result_json", lambda directory: (directory / "result.json").write_text('{"schema_version": 1,', encoding="utf-8"), raw=True)
    attempt("duplicate_result_key", lambda directory: (directory / "result.json").write_text('{"schema_version":1,' + (directory / "result.json").read_text(encoding="utf-8").lstrip()[1:], encoding="utf-8"), raw=True)
    attempt("malformed_metadata_json", lambda directory: (directory / "metadata.json").write_text('{"schema_version": 1,', encoding="utf-8"), raw=True)
    attempt("historical_engine_control", lambda result, metadata: metadata.update(engine_sha256="0" * 64), expect_invalid=False)

    bad_agreement = out / "bad-agreement"
    shutil.copytree(agreement, bad_agreement)
    labels = read_json(bad_agreement / "agreement.json")
    labels["labels"]["deadline"]["value"] = "2026-11-21"
    write_json(bad_agreement / "agreement.json", labels)
    try:
        compare_prediction(prediction, bad_agreement, out / "gold-failure")
        results.append({"case": "invalid_agreement_control", "outcome": "unexpected_acceptance"})
    except Failure as exc:
        results.append({"case": "invalid_agreement_control", "outcome": "rejected", "code": str(exc),
                        "invalid_output_record": (out / "gold-failure/invalid-prediction.json").exists()})

    fixture_checks = []
    for packet in sorted((root / "fixtures").glob("*.json")):
        directory, status, failure = run(packet, out / "producer-fixtures" / packet.stem, clock)
        row = {"fixture": packet.name, "producer_status": status, "failure_code": failure}
        if failure is None:
            try:
                validate_result(read_json(directory / "result.json", 2_000_000))
                validate_metadata(read_json(directory / "metadata.json", 2_000_000))
                row["contract"] = "accepted"
            except Exception as exc:
                row.update(contract="rejected", exception_type=type(exc).__name__, code=str(exc))
        fixture_checks.append(row)
    summary = {"classification": "ARTIFICIAL_DEVELOPMENT",
               "environment": {"python": platform.python_version(), "platform": platform.platform()},
               "prediction": str(prediction), "probes": results, "producer_fixtures": fixture_checks}
    write_json(out / "summary.json", summary)
    print(json.dumps({"output": str(out), "observations": [{key: value for key, value in item.items() if key != "cli"} for item in results]}, indent=2))


if __name__ == "__main__":
    main()
