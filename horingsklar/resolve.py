"""Selections are constrained to mechanically permitted candidates; code resolves facts."""
from __future__ import annotations

from datetime import date, datetime, timezone

from .admission import require
from .catalogue import CATALOGUE
from .common import oslo
from .evidence import build_ledger
from .interpret import interpret


def calendar(value, clock):
    if value["date"] is None or value["problem"]:
        return {"status": "unknown", "days": None, "instant": None}
    day = date.fromisoformat(value["date"])
    days = (day - clock.date()).days
    if value["time"] is None:
        return {"status": "past_date" if days < 0 else "future_date" if days > 0 else "same_date_time_unspecified",
                "days": days, "instant": None}
    naive = datetime.fromisoformat(value["date"] + "T" + value["time"])
    # Both DST folds must resolve to the same real instant, and round-trip.
    instants = set()
    for fold in (0, 1):
        aware = naive.replace(tzinfo=oslo(), fold=fold)
        utc = aware.astimezone(timezone.utc)
        if utc.astimezone(oslo()).replace(tzinfo=None) == naive:
            instants.add(utc)
    if len(instants) != 1:
        return {"status": "ambiguous_or_nonexistent_local_time", "days": days, "instant": None}
    instant = next(iter(instants))
    return {"status": "past" if instant < clock else "future" if instant > clock else "at_reference_time",
            "days": days, "instant": instant.isoformat()}


def resolve(packet, ledger, decision, clock):
    require(ledger == build_ledger(packet), "inconsistent_evidence_ledger")
    expected = interpret(ledger)
    require(isinstance(decision, dict) and set(decision) == set(expected), "invalid_decision_fields")
    by_id = {c["id"]: c for c in ledger["candidates"]}
    fields = ("deadline", "events", "publication", "audience", "event_audience", "case_reference", "subject")
    for field in fields:
        selection = decision[field]
        require(isinstance(selection, list) and all(isinstance(i, str) for i in selection), "invalid_selection")
        require(len(set(selection)) == len(selection), "duplicate_selection")
        require(all(i in by_id for i in selection), "unsupported_candidate_selection")
        require(set(selection) == set(expected[field]), "inconsistent_or_omitted_selection")
    for field in set(expected) - set(fields):
        require(decision[field] == expected[field], "inconsistent_decision_metadata")

    def items(field):
        return [by_id[i] for i in decision[field]]

    def scalar(field):
        selected = items(field)
        if not selected:
            return {"state": "unspecified", "value": None, "evidence": [], "reasons": []}
        values = [c["value"] for c in selected]
        problems = sorted({c["problem"] for c in selected if c["problem"]})
        same = all(v == values[0] for v in values)
        if not same:
            problems.append("multiple_distinct_candidates")
        if field == "deadline":
            problems.extend(c["value"]["problem"] for c in selected
                            if c["value"]["problem"] and c["value"]["problem"] not in problems)
        return {"state": "unclear" if problems else "known", "value": None if problems else values[0],
                "evidence": decision[field], "reasons": problems}

    deadline = scalar("deadline")
    deadline["calendar"] = {"status": "unknown", "days": None, "instant": None}
    if deadline["state"] == "known":
        deadline["calendar"] = calendar(deadline["value"], clock)
        if deadline["calendar"]["status"] == "ambiguous_or_nonexistent_local_time":
            deadline["state"] = "unclear"
            deadline["reasons"].append("ambiguous_or_nonexistent_local_time")
    audience = scalar("audience")
    reference = scalar("case_reference")
    categories = sorted({v for c in items("subject") for v in c["value"]})
    subject = {"state": "known" if len(categories) == 1 else "unclear" if categories else "unspecified",
               "category": categories[0] if len(categories) == 1 else None,
               "label": CATALOGUE["categories"][categories[0]]["label"] if len(categories) == 1 else None,
               "evidence": decision["subject"], "catalogue_review": "pending"}

    def date_items(field):
        return [{"evidence": c["id"], "role": c["role"], "value": c["value"],
                 "state": "unclear" if c["problem"] else "known", "reason": c["problem"]}
                for c in items(field)]

    issues = []
    for field, data in (("deadline", deadline), ("audience", audience), ("case_reference", reference), ("subject", subject)):
        if data["state"] != "known":
            issues.append(field + ":" + data["state"])
    if any(c["problem"] for c in items("events")):
        issues.append("events:unclear")
    unassigned = [c["id"] for c in ledger["candidates"] if c["kind"] == "date" and c["role"] == "unassigned"]
    if unassigned:
        issues.append("unassigned_dates")
    known = sum(x["state"] == "known" for x in (deadline, audience, reference, subject))
    status = "abstain" if known == 0 else "needs_review" if issues else "ready_for_review"
    return {"schema_version": 1, "packet_id": packet["packet_id"], "input_kind": packet["input_kind"],
            "status": status, "draft_only": True, "reference_clock": clock.isoformat(),
            "timezone": "Europe/Oslo", "timezone_policy": "unstated_source_timezone_assumed_Europe/Oslo",
            "source_relationship": "single_source", "deadline": deadline, "audience": audience,
            "case_reference": reference, "subject": subject, "events": date_items("events"),
            "publication_dates": date_items("publication"),
            "event_audience": [{"evidence": c["id"], "wording": c["quote"], "problem": c["problem"]} for c in items("event_audience")],
            "unassigned_dates": unassigned, "issues": issues,
            "warnings": ["catalogue_human_review_pending", "mechanical_verification_not_semantic_proof",
                         "human_review_required_before_use"]}
