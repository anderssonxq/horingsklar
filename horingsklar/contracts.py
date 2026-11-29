"""Structural v1 prediction contract, independent of extraction and engine version.

This validates all persisted result fields and processing metadata. It does not
certify semantic truth or reproduce the historical producer's decisions.
"""
import math
import re
from datetime import date, time, datetime

from .common import Failure
from .catalogue import CATALOGUE

STATES = ("known", "unspecified", "unclear")
STATUSES = ("ready_for_review", "needs_review", "abstain")
CALENDAR = ("unknown", "past_date", "future_date", "same_date_time_unspecified",
            "past", "future", "at_reference_time", "ambiguous_or_nonexistent_local_time")


def need(condition):
    if not condition:
        raise Failure("invalid_saved_prediction_contract")


def keys(obj, names):
    need(isinstance(obj, dict) and set(obj) == set(names.split()))


def string(value, maximum=20000):
    need(isinstance(value, str) and bool(value.strip()) and len(value) <= maximum)


def strings(value):
    need(isinstance(value, list) and len(value) <= 256)
    for item in value:
        string(item)


def optional_string(value):
    if value is not None:
        string(value)


def evidence_ids(value):
    strings(value)
    need(len(value) <= 128 and len(set(value)) == len(value))
    need(all(re.fullmatch(r"ev-[0-9a-f]{24}", item) for item in value))


def temporal(value, kind):
    if value is None:
        return
    string(value, 100)
    try:
        if kind == "date":
            need(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)))
            date.fromisoformat(value)
        elif kind == "time":
            need(bool(re.fullmatch(r"\d{2}:\d{2}", value)))
            time.fromisoformat(value)
        else:
            parsed = datetime.fromisoformat(value)
            need(parsed.tzinfo is not None and parsed.utcoffset() is not None)
    except ValueError as exc:
        raise Failure("invalid_saved_prediction_contract") from exc


def date_value(value):
    keys(value, "date time year_stated time_stated problem")
    temporal(value["date"], "date")
    temporal(value["time"], "time")
    need(type(value["year_stated"]) is bool and type(value["time_stated"]) is bool)
    need(value["problem"] in (None, "missing_year", "invalid_date_or_time"))
    need(value["date"] is None or value["year_stated"])
    need(value["time"] is None or value["time_stated"])
    need(value["date"] is not None or value["problem"] is not None)
    need(not value["time_stated"] or value["time"] is not None or value["problem"] == "invalid_date_or_time")
    if value["problem"] == "missing_year":
        need(value["date"] is None and not value["year_stated"])


def validate_result(result):
    if isinstance(result,dict) and type(result.get('schema_version')) is int and result['schema_version']==2:
        from .v2_io import validate_result as validate_v2
        return validate_v2(result)
    need(isinstance(result, dict))
    if type(result.get("schema_version")) is not int or result["schema_version"] != 1:
        raise Failure("unsupported_saved_result_version")
    keys(result, "schema_version packet_id input_kind status draft_only reference_clock timezone timezone_policy source_relationship deadline audience case_reference subject events publication_dates event_audience unassigned_dates issues warnings")
    string(result["packet_id"], 64)
    need(result["input_kind"] in ("SYNTHETIC", "REAL_EXCERPT"))
    need(result["status"] in STATUSES and result["draft_only"] is True)
    temporal(result["reference_clock"], "timestamp")
    need(result["reference_clock"] is not None)
    need(result["timezone"] == "Europe/Oslo" and result["timezone_policy"] == "unstated_source_timezone_assumed_Europe/Oslo")
    need(result["source_relationship"] == "single_source")
    for name in ("deadline", "audience", "case_reference"):
        item = result[name]
        keys(item, "state value evidence reasons" + (" calendar" if name == "deadline" else ""))
        need(item["state"] in STATES)
        evidence_ids(item["evidence"])
        strings(item["reasons"])
        need(item["state"] != "known" or item["value"] is not None)
        need(item["state"] != "unspecified" or item["value"] is None)
        if item["value"] is not None:
            if name == "deadline":
                date_value(item["value"])
                if item["state"] == "known":
                    need(item["value"]["date"] is not None and item["value"]["problem"] is None)
            else:
                string(item["value"])
    cal = result["deadline"]["calendar"]
    keys(cal, "status days instant")
    need(cal["status"] in CALENDAR)
    need(cal["days"] is None or type(cal["days"]) is int)
    temporal(cal["instant"], "timestamp")
    subject = result["subject"]
    keys(subject, "state category label evidence catalogue_review")
    need(subject["state"] in STATES and subject["catalogue_review"] == "pending")
    evidence_ids(subject["evidence"])
    optional_string(subject["category"])
    optional_string(subject["label"])
    need((subject["category"] is None) == (subject["label"] is None))
    if subject["category"] is not None:
        need(subject["category"] in CATALOGUE["categories"])
        need(subject["label"] == CATALOGUE["categories"][subject["category"]]["label"])
    need(subject["state"] != "known" or subject["category"] is not None)
    need(subject["state"] != "unspecified" or subject["category"] is None)
    for field in ("events", "publication_dates"):
        need(isinstance(result[field], list) and len(result[field]) <= 128)
        for event in result[field]:
            keys(event, "evidence role value state reason")
            evidence_ids([event["evidence"]])
            need(event["role"] in (("publication",) if field == "publication_dates" else ("meeting", "site_visit", "webinar")))
            need(event["state"] in ("known", "unclear"))
            optional_string(event["reason"])
            date_value(event["value"])
            if event["state"] == "known":
                need(event["value"]["date"] is not None and event["value"]["problem"] is None)
    need(isinstance(result["event_audience"], list) and len(result["event_audience"]) <= 128)
    for audience in result["event_audience"]:
        keys(audience, "evidence wording problem")
        evidence_ids([audience["evidence"]])
        string(audience["wording"])
        optional_string(audience["problem"])
    evidence_ids(result["unassigned_dates"])
    for field in ("issues", "warnings"):
        strings(result[field])


def validate_metadata(meta):
    if isinstance(meta,dict) and type(meta.get('schema_version')) is int and meta['schema_version']==2:
        from .v2_io import validate_metadata as validate_v2
        return validate_v2(meta)
    need(isinstance(meta, dict))
    if type(meta.get("schema_version")) is not int or meta["schema_version"] != 1:
        raise Failure("unsupported_saved_metadata_version")
    keys(meta, "schema_version run_id version python engine_sha256 catalogue_sha256 started_at reference_clock stages_completed model_calls status failure_code elapsed_seconds finished_at stop_checks")
    for field in ("run_id", "version", "python"):
        string(meta[field], 100)
    for field in ("engine_sha256", "catalogue_sha256"):
        need(isinstance(meta[field], str) and bool(re.fullmatch(r"[0-9a-f]{64}", meta[field])))
    for field in ("started_at", "reference_clock", "finished_at"):
        temporal(meta[field], "timestamp")
        need(meta[field] is not None)
    need(meta["status"] in STATUSES and meta["failure_code"] is None)
    need(type(meta["model_calls"]) is int and meta["model_calls"] == 0)
    need(type(meta["stop_checks"]) is int and meta["stop_checks"] == 6)
    need(meta["stages_completed"] == ["admission", "ledger", "interpretation", "resolution", "rendering"])
    elapsed = meta["elapsed_seconds"]
    need(type(elapsed) in (int, float) and 0 <= elapsed <= 1e12)
    need(math.isfinite(elapsed))
