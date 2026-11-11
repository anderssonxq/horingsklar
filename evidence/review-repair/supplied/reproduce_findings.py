"""Reproduce synthetic code-review observations on Høringsklar snapshot 23c7cdb.

No model runs, downloads, human annotations, or source-file edits occur.
Run from any directory with --project pointing to the extracted project root.
Outputs are newly created development evidence, not a frozen research evaluation.
"""
from __future__ import annotations

import argparse
import copy
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    root = args.project.resolve()
    out = args.out.resolve() if args.out else root / "runs" / ("review-probes-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root))

    from horingsklar.admission import admit
    from horingsklar.annotations import agree
    from horingsklar.common import Failure, canonical, code_fingerprint, read_json, reference_clock, sha, text_hash, write_json
    from horingsklar.evidence import build_ledger
    from horingsklar.interpret import interpret
    from horingsklar.pipeline import run
    from horingsklar.resolve import resolve
    from horingsklar.scoring import compare_prediction, projected
    from horingsklar.verify import verify

    clock_text = "2026-11-05T12:00:00+01:00"
    clock = reference_clock(clock_text)
    base = read_json(root / "fixtures/normal.json")
    deadline_line = "Høringsfrist: 20. november 2026 kl. 14.00."
    audience_line = "Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag."
    event_audience_line = "Folkemøtet er åpent for alle interesserte."
    assert deadline_line in base["sources"][0]["text"]
    records = []

    def change(old, new, text=None):
        text = base["sources"][0]["text"] if text is None else text
        assert old in text, "Fixture changed; inspect and adapt this review probe explicitly."
        return text.replace(old, new, 1)

    def packet_for(name, text):
        packet = copy.deepcopy(base)
        packet["packet_id"] = "review_" + name
        packet["sources"][0].update(text=text, text_sha256=text_hash(text), locator="Original synthetic review probe; not independent evaluation gold")
        return packet

    def execute(name, text):
        folder = out / name
        folder.mkdir()
        packet = packet_for(name, text)
        write_json(folder / "input.json", packet)
        directory, status, failure = run(folder / "input.json", folder / "runs", clock_text)
        result_path = directory / "result.json"
        result = read_json(result_path) if result_path.exists() else None
        validation = None
        if result is not None:
            try:
                validation = verify(directory)
            except Failure as exc:
                validation = {"verified": False, "code": str(exc)}
        return {"case": name, "source_text": text, "run_directory": str(directory), "status": status, "failure_code": failure, "verification": validation, "result": result}, packet, directory

    cases = {
        "negated_before_cue": change(deadline_line, "Det er ikke høringsfrist 20. november 2026 kl. 14.00.\nFristen blir kunngjort senere."),
        "negated_after_date": change(deadline_line, "Høringsfrist: 20. november 2026 kl. 14.00 er ikke lenger gyldig.\nFristen blir kunngjort senere."),
        "former_deadline": change(deadline_line, "Tidligere høringsfrist: 20. november 2026 kl. 14.00.\nNy frist: 27. november 2026 kl. 14.00."),
        "event_only_audience": change(event_audience_line, "", change(audience_line, "Kun deltakere på folkemøtet inviteres til å gi uttalelse under møtet.")),
        "cross_reference": change("Saksnummer: 2026/123.", "Se også sak 2025/456."),
        "missing_year_known_time": change(deadline_line, "Høringsfrist: 20. november kl. 14.00."),
        "raw_text_bound": "\n" * 20001 + base["sources"][0]["text"],
    }
    for name, text in cases.items():
        observation, packet, directory = execute(name, text)
        result = observation["result"]
        if name in ("negated_before_cue", "negated_after_date", "former_deadline"):
            value = result["deadline"]["value"] if result else None
            observation["defect_observed"] = bool(value and value.get("date") == "2026-11-20")
            observation["expected_boundary"] = "Do not assert the explicitly negated/invalid/former date as the current deadline. Conservative uncertainty is acceptable."
        elif name == "event_only_audience":
            observation["defect_observed"] = bool(result and result["audience"]["state"] == "known")
            observation["expected_boundary"] = "An event-only invitation must not become the consultation audience."
        elif name == "cross_reference":
            observation["defect_observed"] = bool(result and result["case_reference"]["value"] == "2025/456")
            observation["expected_boundary"] = "An also-see reference alone does not identify the current consultation."
        elif name == "missing_year_known_time":
            observation["projected_time"] = projected(result)["deadline_time"] if result else None
            observation["defect_observed"] = observation["projected_time"] != {"state": "supported", "value": "14:00"}
            observation["expected_boundary"] = "Keep the year/date unresolved but preserve the independently explicit time; calculate no invented instant."
        else:
            observation.update(actual_text_chars=len(text), declared_limit=20000, canonical_packet_bytes=len(canonical(packet)))
            observation["defect_observed"] = result is not None
            observation["expected_boundary"] = "Reject raw source text exceeding 20,000 code points, including leading/trailing whitespace."
        records.append(observation)

    # Reuse only explicitly artificial existing software-test labels.
    fixture = root / "fixtures/annotations/normal"
    agreement_dir = out / "artificial_agreement"
    agreement = agree(fixture / "R1.json", fixture / "R2.json", fixture / "adjudication.json", agreement_dir)
    assert agreement["record_kind"] == "ARTIFICIAL_DEVELOPMENT"
    clean_dir, _, _ = run(fixture / "packet.json", out / "clean_predictions", clock_text)
    for name in ("unknown_result_schema", "invalid_temporal_types"):
        altered = out / name
        shutil.copytree(clean_dir, altered)
        result = read_json(altered / "result.json")
        if name == "unknown_result_schema":
            result["schema_version"] = 999
        else:
            result["deadline"]["value"].update(year_stated="not-a-boolean", time_stated="not-a-boolean", problem={"not": "a string"})
        write_json(altered / "result.json", result)
        manifest = read_json(altered / "manifest.json")
        manifest["result.json"] = sha((altered / "result.json").read_bytes())
        write_json(altered / "manifest.json", manifest)
        observation = {"case": name, "note": "Simulated malformed producer output with internally consistent hashes; not a cryptographic-authenticity claim.", "expected_boundary": "Reject unsupported/malformed prediction contracts before ordinary semantic scoring, without rerunning extraction."}
        try:
            report = compare_prediction(altered, agreement_dir, out / (name + "_comparison"))
            observation.update(defect_observed=True, outcomes={r["field"]: r["outcome"] for r in report["fields"]}, wrong_asserted_fields=report["wrong_asserted_fields"])
        except Failure as exc:
            observation.update(defect_observed=False, comparison_rejected=str(exc))
        try:
            observation["full_verify"] = verify(altered)
        except Failure as exc:
            observation["full_verify"] = {"verified": False, "code": str(exc)}
        records.append(observation)

    checkpoint = read_json(root / "evidence/phase1-checkpoint/acceptance/summary.json")
    recorded = checkpoint["normal_run"]
    old_name = Path(recorded).name
    portable_name = PureWindowsPath(recorded).name
    parent = root / "evidence/phase1-checkpoint/acceptance/normal"
    observation = {"case": "historical_path_portability", "recorded_path": recorded, "platform_basename": old_name, "windows_basename": portable_name, "defect_observed": not (parent / old_name).is_dir(), "expected_boundary": "Use a portable stored run identity or explicitly interpret archived Windows paths; do not rewrite historical evidence."}
    report = compare_prediction(parent / portable_name, agreement_dir, out / "historical_correct_path")
    observation["historical_compare_with_actual_path"] = "completed"
    observation["wrong_asserted_fields"] = report["wrong_asserted_fields"]
    records.append(observation)

    text = change(deadline_line, "Skriftlige høringssvar må være kommunen i hende innen 20. november 2026 kl. 14.00.")
    packet = packet_for("model_boundary", text)
    admit(packet, clock)
    ledger = build_ledger(packet)
    decision = interpret(ledger)
    alternative = copy.deepcopy(decision)
    candidate = next(c for c in ledger["candidates"] if c["kind"] == "date" and c["value"]["date"] == "2026-11-20")
    alternative["deadline"] = [candidate["id"]]
    observation = {"case": "model_boundary", "classification": "Intentional current Phase1 contract; next-phase integration constraint, not an inference result.", "candidate_role": candidate["role"], "baseline_deadline_ids": decision["deadline"], "proposal": alternative}
    try:
        resolve(packet, ledger, alternative, clock)
        observation["alternative_accepted"] = True
    except Failure as exc:
        observation.update(alternative_accepted=False, rejection=str(exc))
    records.append(observation)

    report = {"classification": "ORIGINAL_SYNTHETIC_DEVELOPMENT_REVIEW", "reviewed_archive_commit": "23c7cdba4f5658d00c5319bdbea9cda46239722b", "executed_engine_sha256": code_fingerprint(), "python": sys.version, "clock": clock_text, "model_calls": 0, "independent_human_gold": False, "source_files_modified": False, "observations": records}
    write_json(out / "review_observations.json", report)
    for item in records:
        print(item["case"], "defect_observed=" + str(item.get("defect_observed", "integration-constraint")))
    print("Evidence:", out / "review_observations.json")


if __name__ == "__main__":
    main()
