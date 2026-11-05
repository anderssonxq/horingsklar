"""ARTIFICIAL development annotations, never genuine student records.

All labels below are explicit test data. No parser/ledger/model is consulted.
"""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from horingsklar.annotations import adjudication_template, template
from horingsklar.common import read_json, reference_clock, sha, text_hash, write_json

CLOCK = "2026-11-05T12:00:00+01:00"


def span(packet, quote):
    s = packet["sources"][0]
    start = s["text"].index(quote)
    return {"source_id": s["source_id"], "start": start, "end": start + len(quote), "quote": quote}


def label(packet, value, quote, state="supported", note=None):
    return {"state": state, "value": value, "evidence": [span(packet, quote)] if quote else [], "note": note}


def artificial_record(packet, reviewer):
    record = template(packet, reference_clock(CLOCK), reviewer, "ARTIFICIAL_DEVELOPMENT")
    audience = next(line for line in packet["sources"][0]["text"].splitlines() if line.startswith(("Høringsinstanser:", "Vi ber kommuner")))
    missing_year = packet["packet_id"] == "missing_year"
    record["labels"] = {
        "deadline": label(packet, None if missing_year else "2026-11-20", "Høringsfrist: 20. november" if missing_year else "Høringsfrist: 20. november 2026 kl. 14.00.", "ambiguous" if missing_year else "supported", "År mangler i den kunstige testteksten." if missing_year else None),
        "deadline_time": label(packet, None if missing_year else "14:00", None if missing_year else "kl. 14.00", "not_stated" if missing_year else "supported"),
        "events": {"state": "supported", "value": [{"role": "meeting", "date": "2026-11-10", "date_state": "supported", "time": "18:00", "time_state": "supported", "evidence": [span(packet, "Folkemøte: 10. november 2026 kl. 18.00.")]}], "evidence": [], "note": None},
        "audience": label(packet, {"wording": audience, "qualifications": ["inkludert lokale biblioteklag"] if "inkludert lokale biblioteklag" in audience else []}, audience),
        "case_reference": label(packet, "2026/123", "Saksnummer: 2026/123."),
        "subject": label(packet, "culture", "Høring om bibliotekplan i Innlandet"),
    }
    record.update(completion="complete", completed_on="2026-11-05", independence_attestation="artificial_test_data")
    return record


def main():
    base = ROOT / "fixtures" / "annotations"
    for name in ("normal", "missing_year", "missed_audience"):
        packet = read_json(ROOT / "fixtures" / (("normal" if name == "missed_audience" else name) + ".json"))
        if name == "missed_audience":
            packet["packet_id"] = "artificial_missed_audience"
            s = packet["sources"][0]
            s["text"] = s["text"].replace("Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.", "Vi ber kommuner i Innlandet om skriftlige merknader.")
            s["text_sha256"] = text_hash(s["text"])
        directory = base / name
        directory.mkdir(parents=True, exist_ok=True)
        write_json(directory / "packet.json", packet)
        r1 = artificial_record(packet, "R1")
        r2 = artificial_record(packet, "R2")
        if name == "normal":
            # Deliberate role disagreement: the artificial R2 record uses meeting date.
            r2["labels"]["deadline"] = label(packet, "2026-11-10", "Folkemøte: 10. november 2026 kl. 18.00.")
        write_json(directory / "R1.json", r1)
        write_json(directory / "R2.json", r2)
        hashes = {code: sha((directory / (code + ".json")).read_bytes()) for code in ("R1", "R2")}
        a = adjudication_template(r1, hashes)
        a.update(completion="complete", adjudicator_code="R1", completed_on="2026-11-05",
                 decision_attestation="artificial_test_data",
                 rationale="Artificial software-test adjudication. Not a student annotation or human consensus.",
                 labels=copy.deepcopy(r1["labels"]))
        write_json(directory / "adjudication.json", a)
    print("Created three ARTIFICIAL_DEVELOPMENT fixture groups; no genuine human labels.")


if __name__ == "__main__":
    main()
