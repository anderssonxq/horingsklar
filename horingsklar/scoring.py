"""Compare persisted assertions with supplied labels. Never rerun extraction."""
from pathlib import Path

from .admission import admit, require
from .annotations import FIELDS, binding, load_agreement, new_output
from .common import MAX_ARTIFACT_BYTES, Failure, StopControl, canonical, read_json, reference_clock, sha, write_json
from .verify import check_integrity
from .contracts import validate_result, validate_metadata

STATE = {"known": "supported", "unspecified": "not_stated", "unclear": "ambiguous"}


def projected(result):
    """Map existing result fields; preserve assertions even under needs_review/unclear."""
    validate_result(result)
    if result['schema_version']==2:
        return projected_v2(result)
    for name in ("deadline", "audience", "case_reference", "subject"):
        require(isinstance(result.get(name), dict) and result[name].get("state") in STATE, "invalid_prediction_contract")
    require(isinstance(result.get("events"), list), "invalid_prediction_contract")
    deadline = result["deadline"]
    value = deadline.get("value")
    require(value is None or isinstance(value, dict), "invalid_prediction_contract")
    time_state = STATE[deadline["state"]]
    if value is not None:
        require(set(value) == {"date", "time", "year_stated", "time_stated", "problem"}, "invalid_prediction_contract")
        time_state = "supported" if value["time"] is not None else "ambiguous" if value["time_stated"] else "not_stated"
    values = {
        "deadline": {"state": STATE[deadline["state"]], "value": value["date"] if value else None},
        "deadline_time": {"state": time_state, "value": value["time"] if value else None},
        "audience": {"state": STATE[result["audience"]["state"]], "value": result["audience"]["value"]},
        "case_reference": {"state": STATE[result["case_reference"]["state"]], "value": result["case_reference"]["value"]},
        "subject": {"state": STATE[result["subject"]["state"]], "value": result["subject"]["category"]},
    }
    events = []
    for event in result["events"]:
        require(isinstance(event, dict) and event.get("state") in STATE and isinstance(event.get("value"), dict), "invalid_prediction_contract")
        v = event["value"]
        events.append({"role": event["role"], "date": v["date"], "time": v["time"],
                       "date_state": "supported" if v["date"] else "ambiguous",
                       "time_state": "supported" if v["time"] else "ambiguous" if v["time_stated"] else "not_stated"})
    values["events"] = {"state": "ambiguous" if any(e["state"] == "unclear" for e in result["events"]) else "supported" if events else "not_stated", "value": events or None}
    return values


def projected_v2(result):
    def part(c):
        return {'state':STATE[c['state']],'value':c['value']}
    answer={'deadline':part(result['deadline']['date']),'deadline_time':part(result['deadline']['time'])}
    for field in ('audience','case_reference','subject'):
        answer[field]=part(result[field])
    events=[{'role':e['role'],'date':e['date']['value'],'date_state':STATE[e['date']['state']],
             'time':e['time']['value'],'time_state':STATE[e['time']['state']]} for e in result['events']]
    answer['events']={'state':'supported' if events else 'not_stated','value':events or None}
    return answer


def comparable(field, value, human=False):
    if value is None:
        return None
    if field == "audience" and human:
        return value["wording"]
    if field == "events":
        items = [{k: v for k, v in e.items() if k != "evidence"} for e in value]
        return sorted(items, key=canonical)
    return value


def differences(predictions, labels):
    rows = []
    for field in FIELDS:
        prediction, label = predictions[field], labels[field]
        require(label["state"] != "unannotated", "cannot_score_pending_labels")
        actual, expected = comparable(field, prediction["value"]), comparable(field, label["value"], True)
        # Warning/state flags cannot erase a concrete displayed assertion.
        if actual is not None:
            outcome = "correct_value" if label["state"] == "supported" and actual == expected else "wrong_asserted_value"
        elif label["state"] == "supported":
            outcome = "abstained_on_supported_value" if prediction["state"] == "ambiguous" else "missing_information"
        elif label["state"] == "ambiguous":
            outcome = "appropriate_uncertainty" if prediction["state"] == "ambiguous" else "missed_ambiguity"
        else:
            outcome = "correct_not_stated" if prediction["state"] == "not_stated" else "unnecessary_uncertainty"
        row = {"field": field, "outcome": outcome, "prediction": prediction,
               "label": {"state": label["state"], "value": label["value"]},
               "state_matches": prediction["state"] == label["state"]}
        if field == "audience" and label["state"] == "supported":
            row["missing_qualifications"] = [q for q in label["value"]["qualifications"] if not isinstance(actual, str) or q not in actual]
        rows.append(row)
    return rows


def compare_prediction(prediction_dir: Path, agreement_dir: Path, output: Path, stop=None):
    stop = stop or StopControl()
    stop.check()
    agreement, packet = load_agreement(agreement_dir)
    check_integrity(prediction_dir)
    saved_packet = read_json(prediction_dir / "packet.json")
    try:
        metadata = read_json(prediction_dir / "metadata.json", MAX_ARTIFACT_BYTES)
        result = read_json(prediction_dir / "result.json", MAX_ARTIFACT_BYTES)
        validate_metadata(metadata)
        validate_result(result)
        require(result['schema_version']==metadata['schema_version'],'prediction_version_mismatch')
        if result['schema_version']==2:
            require(result['binding']==metadata['binding'] and result['method']==metadata['method'],'v2_prediction_binding')
            from .v2_io import validate_saved_interpretation
            validate_saved_interpretation(saved_packet,metadata,result,
                read_json(prediction_dir/'ledger.json',MAX_ARTIFACT_BYTES),
                read_json(prediction_dir/'decision.json',MAX_ARTIFACT_BYTES))
    except Failure as exc:
        # Retain invalid producer attempts, without ordinary field scores/raw input.
        stop.check()
        new_output(output)
        write_json(output / "invalid-prediction.json", {
            "status": "invalid_output", "code": str(exc), "extraction_rerun": False,
            "prediction_result_sha256": sha((prediction_dir / "result.json").read_bytes())})
        raise
    clock = reference_clock(metadata["reference_clock"])
    admit(saved_packet, clock)
    require(binding(saved_packet, clock) == agreement["binding"] and saved_packet == packet, "prediction_annotation_context_mismatch")
    require(metadata["catalogue_sha256"] == agreement["binding"]["catalogue_sha256"], "prediction_catalogue_mismatch")
    require(result["packet_id"] == packet["packet_id"] and result["input_kind"] == packet["input_kind"] and result["reference_clock"] == clock.isoformat(), "prediction_result_context_mismatch")
    require(result["status"] in ("ready_for_review", "needs_review", "abstain") and metadata["status"] == result["status"] and metadata["failure_code"] is None, "prediction_run_unsuccessful")
    stop.check()
    rows = differences(projected(result), agreement["labels"])
    report = {"schema_version": 1, "record_kind": agreement["record_kind"],
              "binding": agreement["binding"], "prediction_status": result["status"],
              "prediction_engine_sha256": metadata["engine_sha256"],
              "prediction_result_sha256": sha((prediction_dir / "result.json").read_bytes()),
              "agreement_sha256": sha(canonical(agreement)), "fields": rows,
              "wrong_asserted_fields": [r["field"] for r in rows if r["outcome"] == "wrong_asserted_value"],
              "extraction_rerun": False, "semantic_equivalence_judged": False,
              "genuine_human_evaluation_verified": False}
    stop.check()
    new_output(output)
    write_json(output / "comparison.json", report)
    return report
