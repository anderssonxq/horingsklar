"""Small synthetic candidate-retention inspection, not a model-coverage benchmark."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from horingsklar.common import Failure, read_json, reference_clock
from horingsklar.evidence import build_ledger
from horingsklar.interpret import interpret
from horingsklar.resolve import resolve


def main():
    results = []
    for name in ("normal", "conflicting_deadlines", "instruction_like", "annotations/missed_audience/packet"):
        packet = read_json(ROOT / "fixtures" / (name + ".json"))
        ledger = build_ledger(packet)
        results.append({"fixture": name, "dates": [{"quote": c["quote"], "role": c["role"]} for c in ledger["candidates"] if c["kind"] == "date"], "audience_candidates": [{"quote": c["quote"], "role": c["role"]} for c in ledger["candidates"] if c["kind"] == "audience"]})
    packet = read_json(ROOT / "fixtures/normal.json")
    ledger = build_ledger(packet)
    decision = copy.deepcopy(interpret(ledger))
    decision["deadline"] = decision["publication"]
    try:
        resolve(packet, ledger, decision, reference_clock("2026-11-05T12:00:00+01:00"))
        selection_check = "unexpectedly_accepted"
    except Failure as exc:
        selection_check = str(exc)
    print(json.dumps({"synthetic_development_only": True, "fixtures": results, "role_reassignment_probe": selection_check}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
