"""Deterministic proposals contain IDs only, never invented replacement facts."""


def interpret(ledger):
    candidates = ledger["candidates"]
    def ids(kind, role=None):
        return [c["id"] for c in candidates if c["kind"] == kind and
                (role is None or c["role"] == role)]
    return {"schema_version": 1, "method": "deterministic-1",
            "source_sha256": ledger["source_sha256"],
            "deadline": ids("date", "deadline"),
            "events": [c["id"] for c in candidates if c["kind"] == "date" and
                       c["role"] in ("meeting", "site_visit", "webinar")],
            "publication": ids("date", "publication"),
            "audience": ids("audience", "consultation") + ids("audience", "mixed"),
            "event_audience": ids("audience", "event"),
            "case_reference": ids("reference", "current"), "subject": ids("subject"),
            "source_relationship": "single_source"}
