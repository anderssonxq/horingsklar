"""Self-check: show that the evaluation checker can FAIL (negative controls).

    python -X utf8 delivery/claude/check_harness.py

A checker that never fails proves nothing. This script, using only an isolated
system temporary directory, asserts that:
  1. check operators reject wrong values and handle missing paths as specified;
  2. the raw-input leak check flags a rejected run that contains source text;
  3. a deliberately wrong manifest (wrong deadline, rejection expected for a
     valid packet, missing input file) makes run_evaluation.py report exactly
     those cases as UNEXPECTED and exit 1, while an intact case still matches.
Exit 0 only if every negative control behaves as stated.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_evaluation as ev  # noqa: E402
from harness import ROOT, write_json  # noqa: E402

results = []


def claim(name: str, condition: bool):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def operators():
    doc = {"result": {"a": {"b": "x"}, "items": [1, 2], "none": None}}
    claim("eq rejects a wrong value", not ev.evaluate({"path": "result.a.b", "eq": "y"}, doc)["passed"])
    claim("eq on a missing path fails", not ev.evaluate({"path": "result.zz", "eq": None}, doc)["passed"])
    claim("eq null matches an explicit null", ev.evaluate({"path": "result.none", "eq": None}, doc)["passed"])
    claim("ne on a missing path passes", ev.evaluate({"path": "result.zz", "ne": "x"}, doc)["passed"])
    claim("len rejects wrong length", not ev.evaluate({"path": "result.items", "len": 3}, doc)["passed"])
    claim("not_contains_text detects text", not ev.evaluate({"path": "result.a", "not_contains_text": "x"}, doc)["passed"])


def leak_detection(tmp: Path):
    packet = ROOT / "fixtures" / "real_review_pending.json"
    line = next(l for l in json.loads(packet.read_text("utf-8"))["sources"][0]["text"].splitlines() if len(l) >= 20)
    run = tmp / "fake-rejected"
    run.mkdir()
    write_json(run / "metadata.json", {"stages_completed": []})
    (run / "failure.json").write_bytes(("{\"leak\": \"" + line + "\"}").encode("utf-8"))
    checks = ev.rejection_checks(run, packet, [])
    leak = next(c for c in checks if c["check"].startswith("rejected raw input"))
    claim("leak check flags source text saved in a rejected run", not leak["passed"])


def negative_manifest(tmp: Path):
    manifest = json.loads((HERE / "cases.json").read_text("utf-8"))
    by_id = {c["id"]: c for c in manifest["cases"]}
    wrong = json.loads(json.dumps(by_id["C01_v1_normal"]))
    wrong["id"] = "NEG_wrong_deadline"
    wrong["expect"]["checks"] = [{"path": "result.deadline.value.date", "eq": "2026-11-21"}]
    reject = json.loads(json.dumps(by_id["C08_v1_real_review_pending"]))
    reject.update(id="NEG_expects_rejection_of_valid_packet", packet="fixtures/normal.json")
    missing = json.loads(json.dumps(by_id["C09_v1_two_sources"]))
    missing.update(id="NEG_missing_input_file", packet="fixtures/does_not_exist.json")
    intact = by_id["C15_v1_tamper_card"]  # depends on the first case's run directory
    manifest["cases"] = [by_id["C01_v1_normal"], wrong, reject, missing, intact]
    cases = tmp / "negative-cases.json"
    cases.write_text(json.dumps(manifest, ensure_ascii=False), "utf-8")
    done = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "run_evaluation.py"), "--cases", str(cases),
                           "--out", str(tmp / "runs")], cwd=ROOT, capture_output=True, encoding="utf-8")
    claim("runner exits 1 when expectations are not met", done.returncode == 1)
    report = json.loads(next((tmp / "runs").glob("eval-*/results.json")).read_text("utf-8"))
    unexpected = set(report["summary"]["cases_unexpected"])
    claim("exactly the three broken cases are UNEXPECTED",
          unexpected == {"NEG_wrong_deadline", "NEG_expects_rejection_of_valid_packet", "NEG_missing_input_file"})
    claim("missing input is a recorded harness error, later cases still run",
          report["summary"]["cases_with_errors"] == ["NEG_missing_input_file"]
          and any(c["id"] == "C15_v1_tamper_card" and c["matched"] for c in report["cases"]))


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    with tempfile.TemporaryDirectory(prefix="horingsklar-harness-") as name:
        tmp = Path(name)
        operators()
        leak_detection(tmp)
        negative_manifest(tmp)
    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} negative controls behaved as stated")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
