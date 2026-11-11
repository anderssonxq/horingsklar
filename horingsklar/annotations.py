"""Independent labels and explicit adjudication. No parser imports or predictions."""
from __future__ import annotations

import copy
import re
from datetime import date, time
from pathlib import Path

from .admission import admit, bounded_string, privacy_backstop, require
from .catalogue import CATALOGUE, catalogue_hash
from .common import (MAX_ARTIFACT_BYTES, StopControl, canonical, read_json,
                     reference_clock, sha, write_json)

FIELDS = ("deadline", "deadline_time", "events", "audience", "case_reference", "subject")
STATES = ("unannotated", "not_stated", "ambiguous", "supported")
KINDS = ("HUMAN", "ARTIFICIAL_DEVELOPMENT")
ROLES = ("meeting", "site_visit", "webinar", "other")


def blank_labels():
    return {k: {"state": "unannotated", "value": None, "evidence": [], "note": None} for k in FIELDS}


def binding(packet, clock):
    return {"packet_id": packet["packet_id"], "packet_sha256": sha(canonical(packet)),
            "source_sha256": {s["source_id"]: s["text_sha256"] for s in packet["sources"]},
            "reference_clock": clock.isoformat(), "catalogue_version": CATALOGUE["version"],
            "catalogue_sha256": catalogue_hash()}


def catalogue_options():
    return {k: v["label"] for k, v in CATALOGUE["categories"].items()}


def template(packet, clock, reviewer, kind="HUMAN"):
    admit(packet, clock)
    require(reviewer in ("R1", "R2") and kind in KINDS, "invalid_annotation_identity")
    return {"schema_version": 1, "record_kind": kind, "reviewer_code": reviewer,
            "binding": binding(packet, clock), "packet": copy.deepcopy(packet),
            "catalogue_options": catalogue_options(), "completion": "pending",
            "completed_on": None, "independence_attestation": None, "labels": blank_labels()}


def exact_keys(value, keys, code):
    require(isinstance(value, dict) and set(value) == set(keys), code)


def evidence_spans(spans, packet, required=False):
    require(isinstance(spans, list) and len(spans) <= 64, "invalid_annotation_evidence")
    require(not required or bool(spans), "annotation_evidence_required")
    sources = {s["source_id"]: s["text"] for s in packet["sources"]}
    for span in spans:
        exact_keys(span, ("source_id", "start", "end", "quote"), "invalid_annotation_span")
        require(isinstance(span["source_id"], str) and span["source_id"] in sources, "unknown_annotation_source")
        text = sources[span["source_id"]]
        require(type(span["start"]) is int and type(span["end"]) is int and
                0 <= span["start"] < span["end"] <= len(text), "annotation_span_out_of_bounds")
        require(span["quote"] == text[span["start"]:span["end"]], "annotation_quote_mismatch")


def temporal(value, is_time=False):
    pattern = r"\d{2}:\d{2}" if is_time else r"\d{4}-\d{2}-\d{2}"
    require(isinstance(value, str) and re.fullmatch(pattern, value), "invalid_annotation_temporal_value")
    try:
        (time if is_time else date).fromisoformat(value)
    except ValueError as exc:
        from .common import Failure
        raise Failure("invalid_annotation_temporal_value") from exc


def validate_labels(labels, packet, complete=True):
    exact_keys(labels, FIELDS, "invalid_annotation_fields")
    for field, item in labels.items():
        exact_keys(item, ("state", "value", "evidence", "note"), "invalid_annotation_label")
        state, value = item["state"], item["value"]
        require(state in STATES, "invalid_annotation_state")
        require(not complete or state != "unannotated", "annotation_incomplete")
        require(item["note"] is None or bounded_string(item["note"], 1000), "invalid_annotation_note")
        evidence_spans(item["evidence"], packet, required=state in ("supported", "ambiguous") and field != "events")
        if state != "supported":
            require(value is None, "unresolved_annotation_has_value")
            if state in ("unannotated", "not_stated"):
                require(not item["evidence"], "absent_annotation_has_evidence")
            if state == "unannotated":
                require(item["note"] is None, "unannotated_answer_has_hint")
            if state == "ambiguous":
                require(bounded_string(item["note"], 1000) and bool(item["evidence"]), "ambiguity_explanation_required")
            continue
        if field in ("deadline", "deadline_time"):
            temporal(value, field == "deadline_time")
        elif field == "case_reference":
            require(bounded_string(value, 100), "invalid_case_reference_label")
            require(any(value in s["quote"] for s in item["evidence"]), "reference_not_in_human_evidence")
        elif field == "subject":
            require(isinstance(value, str) and value in CATALOGUE["categories"], "unknown_subject_label")
        elif field == "audience":
            exact_keys(value, ("wording", "qualifications"), "invalid_audience_label")
            require(bounded_string(value["wording"], 20000), "invalid_audience_wording")
            require(any(value["wording"] in s["quote"] for s in item["evidence"]), "audience_not_in_human_evidence")
            require(isinstance(value["qualifications"], list) and len(value["qualifications"]) <= 32, "invalid_qualifications")
            require(all(bounded_string(q, 2000) and q in value["wording"] for q in value["qualifications"]), "qualification_not_in_wording")
        elif field == "events":
            require(isinstance(value, list) and 0 < len(value) <= 32, "invalid_event_labels")
            for event in value:
                exact_keys(event, ("role", "date", "date_state", "time", "time_state", "evidence"), "invalid_event_label")
                require(event["role"] in ROLES, "unknown_event_role")
                evidence_spans(event["evidence"], packet, required=True)
                for part in ("date", "time"):
                    require(event[part + "_state"] in STATES[1:], "invalid_event_state")
                    if event[part + "_state"] == "supported":
                        temporal(event[part], part == "time")
                    else:
                        require(event[part] is None, "unresolved_event_has_value")
    # Checks annotation free text, not hashes (hash digits are not contact data).
    privacy_backstop(labels)


def validate_record(record, complete=True):
    exact_keys(record, ("schema_version", "record_kind", "reviewer_code", "binding", "packet",
                        "catalogue_options", "completion", "completed_on", "independence_attestation", "labels"), "invalid_annotation_record")
    require(type(record["schema_version"]) is int and record["schema_version"] == 1, "invalid_annotation_version")
    require(record["record_kind"] in KINDS and record["reviewer_code"] in ("R1", "R2"), "invalid_annotation_identity")
    require(isinstance(record["binding"], dict), "invalid_annotation_binding")
    clock = reference_clock(record["binding"].get("reference_clock"))
    admit(record["packet"], clock)
    require(record["binding"] == binding(record["packet"], clock), "annotation_binding_mismatch")
    require(record["catalogue_options"] == catalogue_options(), "annotation_catalogue_mismatch")
    require(record["completion"] in ("pending", "complete"), "invalid_completion")
    if complete or record["completion"] == "complete":
        require(record["completion"] == "complete", "annotation_incomplete")
        temporal(record["completed_on"])
        expected = "independent_without_predictions_or_other_record" if record["record_kind"] == "HUMAN" else "artificial_test_data"
        require(record["independence_attestation"] == expected, "annotation_attestation_required")
    else:
        require(record["completed_on"] is None and record["independence_attestation"] is None, "pending_record_has_completion_attestation")
    validate_labels(record["labels"], record["packet"], complete or record["completion"] == "complete")
    return record


def digest_file(path):
    # Bounded read before retaining original bytes, even if file changes concurrently.
    with path.open("rb") as stream:
        raw = stream.read(MAX_ARTIFACT_BYTES + 1)
    require(len(raw) <= MAX_ARTIFACT_BYTES, "annotation_file_too_large")
    return raw, sha(raw)


def read_record(path):
    record = validate_record(read_json(path, MAX_ARTIFACT_BYTES))
    raw, digest = digest_file(path)
    # Do not bind validated contents to different original bytes after a file edit.
    from .common import no_duplicates
    import json
    require(json.loads(raw, object_pairs_hook=no_duplicates) == record, "annotation_changed_during_read")
    return record, raw, digest


def pair_records(r1_path, r2_path):
    r1, raw1, hash1 = read_record(r1_path)
    r2, raw2, hash2 = read_record(r2_path)
    require((r1["reviewer_code"], r2["reviewer_code"]) == ("R1", "R2"), "reviewers_must_be_R1_and_R2")
    require(r1["binding"] == r2["binding"] and r1["record_kind"] == r2["record_kind"], "reviewer_context_mismatch")
    return r1, r2, {"R1": raw1, "R2": raw2}, {"R1": hash1, "R2": hash2}


def adjudication_template(r1, hashes):
    return {"schema_version": 1, "record_kind": r1["record_kind"], "binding": r1["binding"],
            "original_sha256": hashes, "completion": "pending", "adjudicator_code": None,
            "completed_on": None, "decision_attestation": None, "rationale": None,
            "labels": blank_labels()}


def new_output(path):
    require(not path.exists(), "annotation_output_already_exists")
    path.mkdir(parents=True, exist_ok=False)


def generate_templates(packet_path, clock_text, output, kind="HUMAN", stop=None):
    stop = stop or StopControl()
    stop.check()
    packet = admit(read_json(packet_path), reference_clock(clock_text))
    records = [template(packet, reference_clock(clock_text), r, kind) for r in ("R1", "R2")]
    stop.check()
    new_output(output)
    for record in records:
        write_json(output / (record["reviewer_code"] + ".json"), record)
    return {"completion": "pending", "directory": str(output), "substantive_answers_prefilled": False}


def disagreements(r1_path, r2_path, output, stop=None):
    stop = stop or StopControl()
    stop.check()
    r1, r2, originals, hashes = pair_records(r1_path, r2_path)
    differences = []
    for field in FIELDS:
        a, b = r1["labels"][field], r2["labels"][field]
        dimensions = [key for key in ("state", "value", "evidence", "note") if a[key] != b[key]]
        if dimensions:
            differences.append({"field": field, "dimensions": dimensions, "R1": a, "R2": b})
    report = {"status": "awaiting_human_adjudication", "record_kind": r1["record_kind"],
              "binding": r1["binding"], "original_sha256": hashes, "differences": differences,
              "labels_agreed": False}
    stop.check()
    new_output(output)
    for code, raw in originals.items():
        (output / (code + ".json")).write_bytes(raw)
    write_json(output / "disagreements.json", report)
    write_json(output / "adjudication-template.json", adjudication_template(r1, hashes))
    return report


def validate_adjudication(adjudication, r1, hashes):
    require(isinstance(adjudication, dict) and set(adjudication) == set(adjudication_template(r1, hashes)), "invalid_adjudication_fields")
    require(type(adjudication["schema_version"]) is int and adjudication["schema_version"] == 1, "invalid_adjudication_version")
    require(adjudication["record_kind"] == r1["record_kind"] and adjudication["binding"] == r1["binding"], "adjudication_context_mismatch")
    require(adjudication["original_sha256"] == hashes, "adjudication_originals_mismatch")
    require(adjudication["completion"] == "complete" and adjudication["adjudicator_code"] in ("R1", "R2"), "human_adjudication_required")
    temporal(adjudication["completed_on"])
    expected = "human_adjudicated_after_source_review" if r1["record_kind"] == "HUMAN" else "artificial_test_data"
    require(adjudication["decision_attestation"] == expected, "human_adjudication_required")
    require(bounded_string(adjudication["rationale"], 2000), "adjudication_rationale_required")
    privacy_backstop(adjudication["rationale"])
    validate_labels(adjudication["labels"], r1["packet"])
    return {"schema_version": 1, "record_kind": r1["record_kind"], "binding": r1["binding"],
            "original_sha256": hashes, "labels": adjudication["labels"],
            "status": "agreed_by_supplied_adjudication", "human_authenticity_verified": False}


def agree(r1_path, r2_path, adjudication_path, output, stop=None):
    stop = stop or StopControl()
    stop.check()
    r1, _, originals, hashes = pair_records(r1_path, r2_path)
    a = read_json(adjudication_path, MAX_ARTIFACT_BYTES)
    agreement = validate_adjudication(a, r1, hashes)
    raw, digest = digest_file(adjudication_path)
    import json
    from .common import no_duplicates
    require(json.loads(raw, object_pairs_hook=no_duplicates) == a, "adjudication_changed_during_read")
    agreement["adjudication_sha256"] = digest
    stop.check()
    new_output(output)
    for code, data in originals.items():
        (output / (code + ".json")).write_bytes(data)
    (output / "adjudication.json").write_bytes(raw)
    write_json(output / "agreement.json", agreement)
    return agreement


def load_agreement(directory):
    r1, _, _, hashes = pair_records(directory / "R1.json", directory / "R2.json")
    a = read_json(directory / "adjudication.json", MAX_ARTIFACT_BYTES)
    expected = validate_adjudication(a, r1, hashes)
    expected["adjudication_sha256"] = digest_file(directory / "adjudication.json")[1]
    require(canonical(expected) == digest_file(directory / "agreement.json")[0], "agreement_artifact_mismatch")
    return expected, r1["packet"]
