"""Synthetic development audit of d6f933e temporal behavior; no human labels.

Run from the project root:
  python3 runs/independent-temporal/reproduce.py
This writes fresh observations. It never modifies project source or fixtures.
"""
import argparse
import copy
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from horingsklar import v2
from horingsklar.common import read_json, write_json, text_hash, reference_clock
from horingsklar.v2_io import run
from horingsklar.verify import verify

CLOCK = "2026-11-05T12:00:00+01:00"
BASE = read_json(ROOT / "fixtures/v2/normal.json")
DEADLINE = "Høringsfrist: 20. november 2026 kl. 14.00."
MEETING = "Folkemøte: 10. november 2026 kl. 18.00."
PUBLICATION = "Publisert: 2. november 2026."


def packet(name, replacements=(), append=""):
    p = copy.deepcopy(BASE)
    p["packet_id"] = "temporal_" + name
    source = p["sources"][0]
    for old, new in replacements:
        assert old in source["text"]
        source["text"] = source["text"].replace(old, new)
    source["text"] += append
    source["text_sha256"] = text_hash(source["text"])
    return p


def summary(g):
    return {"date": g["date"], "time": g["time"], "calendar": g["calendar"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "execution")
    OUT = parser.parse_args().out.resolve()
    OUT.mkdir(exist_ok=False)
    rows = []

    def execute(name, p, expected, group="deadline", change=None, clock=CLOCK):
        case = OUT / name
        case.mkdir()
        write_json(case / "input.json", p)
        proposal_path = None
        if change is not None:
            book = v2.ledger(p, reference_clock(clock))
            proposal = v2.baseline(book)
            proposal["method"] = v2.METHODS[1]
            change(proposal, book)
            proposal_path = case / "proposal.json"
            write_json(proposal_path, proposal)
        directory, status, failure = run(case / "input.json", case / "runs", clock, proposal_path)
        entry = {"case": name, "group": group, "expected": expected, "directory": str(directory),
                 "status": status, "failure": failure}
        if failure is None:
            result = read_json(directory / "result.json")
            value = result["deadline"] if group == "deadline" else result[group][0]
            observed = summary(value)
            entry.update(observed=observed, verify=verify(directory))
            entry["matches_expected"] = all(
                observed[k][f] == wanted
                for k, fields in expected.items() for f, wanted in fields.items()
            ) if expected else None
        rows.append(entry)

    execute("normal_control", packet("normal_control"), {
        "date": {"state": "known", "value": "2026-11-20"},
        "time": {"state": "known", "value": "14:00"},
        "calendar": {"status": "future", "instant": "2026-11-20T13:00:00+00:00", "days": 15},
    })
    temporal_cases = [
        ("missing_year", "20. november kl. 14.00", "unclear", None, "known", "14:00"),
        ("invalid_date", "31. november 2026 kl. 14.00", "unclear", None, "known", "14:00"),
        ("invalid_time", "20. november 2026 kl. 25.30", "known", "2026-11-20", "unclear", None),
        ("no_time", "20. november 2026", "known", "2026-11-20", "unspecified", None),
    ]
    for name, wording, ds, dv, ts, tv in temporal_cases:
        execute(name, packet(name, [(DEADLINE, "Høringsfrist: " + wording + ".")]), {
            "date": {"state": ds, "value": dv}, "time": {"state": ts, "value": tv},
            "calendar": {"instant": None},
        })

    for name, suffix in [("explicit_zone", " CET"), ("extra_seconds", ":30")]:
        execute(name, packet(name, [(DEADLINE, "Høringsfrist: 20. november 2026 kl. 14.00" + suffix + ".")]), {
            "date": {"state": "known", "value": "2026-11-20"},
            "time": {"state": "unclear", "value": None}, "calendar": {"instant": None},
        })

    execute("same_date_time_conflict", packet("same_date_time_conflict", append="Høringsfrist: 20. november 2026 kl. 15.00.\n"), {
        "date": {"state": "known", "value": "2026-11-20"},
        "time": {"state": "unclear", "value": None}, "calendar": {"instant": None, "days": 15},
    })
    execute("distinct_dates_same_time", packet("distinct_dates_same_time", append="Høringsfrist: 21. november 2026 kl. 14.00.\n"), {
        "date": {"state": "unclear", "value": None},
        "time": {"state": "unclear", "value": None}, "calendar": {"instant": None},
    })
    execute("same_date_different_notation", packet("same_date_different_notation", append="Høringsfrist: 2026-11-20 kl. 14:00.\n"), {
        "date": {"state": "known", "value": "2026-11-20"},
        "time": {"state": "known", "value": "14:00"}, "calendar": {"instant": "2026-11-20T13:00:00+00:00"},
    })

    def force_current(proposal, book):
        for row in proposal["temporal"]:
            c = next(c for c in book["candidates"] if c["id"] == row["id"])
            if c["problem"] == "qualified_date":
                row["role"] = "deadline"

    execute("qualified_supplied_deadline", packet("qualified_supplied_deadline", [(DEADLINE, "Høringsfrist: 20. november 2026 kl. 14.00 (utgått).")]), {
        "date": {"state": "unclear", "value": None},
        "time": {"state": "unclear", "value": None}, "calendar": {"instant": None},
    }, change=force_current)

    for name, old, new, target, expected in [
        ("event_invalid_date", MEETING, "Folkemøte: 31. november 2026 kl. 18.00.", "events", {
            "date": {"state": "unclear", "value": None}, "time": {"state": "known", "value": "18:00"}, "calendar": {"instant": None}}),
        ("publication_invalid_time", PUBLICATION, "Publisert: 2. november 2026 kl. 25.30.", "publication_dates", {
            "date": {"state": "known", "value": "2026-11-02"}, "time": {"state": "unclear", "value": None}, "calendar": {"instant": None}}),
        ("event_dst_gap", MEETING, "Folkemøte: 29. mars 2026 kl. 02.30.", "events", {
            "date": {"state": "known", "value": "2026-03-29"}, "time": {"state": "known", "value": "02:30"}, "calendar": {"instant": None, "status": "ambiguous_or_nonexistent_local_time"}}),
        ("publication_dst_fold", PUBLICATION, "Publisert: 25. oktober 2026 kl. 02.30.", "publication_dates", {
            "date": {"state": "known", "value": "2026-10-25"}, "time": {"state": "known", "value": "02:30"}, "calendar": {"instant": None, "status": "ambiguous_or_nonexistent_local_time"}}),
    ]:
        execute(name, packet(name, [(old, new)]), expected, group=target)

    execute("reference_clock_oslo_date", packet("reference_clock_oslo_date"), {
        "date": {"state": "known", "value": "2026-11-20"},
        "time": {"state": "known", "value": "14:00"}, "calendar": {"days": 14},
    }, clock="2026-11-05T23:30:00-05:00")

    # Observations about two explicit contract policies, not regression assertions.
    conflicting = packet("invalid_time_exclusion", append="Høringsfrist: 21. november 2026 kl. 25.30.\n")
    def exclude_invalid(proposal, book):
        for row in proposal["temporal"]:
            c = next(c for c in book["candidates"] if c["id"] == row["id"])
            if "invalid_time" in c["value"]["time"]["reasons"]:
                row.update(role="excluded", reason="qualified_or_invalid")
    execute("invalid_time_exclusion_policy", conflicting, {}, change=exclude_invalid)

    write_json(OUT / "observations.json", {
        "classification": "SYNTHETIC_DEVELOPMENT_REVIEW",
        "command": [sys.executable, "runs/independent-temporal/reproduce.py", "--out", str(OUT)],
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "observations": rows,
    })
    print(json.dumps({"cases": len(rows), "failed_expectations": [r["case"] for r in rows if r.get("matches_expected") is False],
                      "processing_failures": [r["case"] for r in rows if r["failure"]],
                      "verified_cases": sum(r.get("verify", {}).get("verified") is True for r in rows),
                      "publication_uncertainty_status": {r["case"]: r["status"] for r in rows if r["group"] == "publication_dates"},
                      "output": str(OUT / "observations.json")}, indent=2))


if __name__ == "__main__":
    main()
