"""Short, runnable Høringsklar demonstration (delivery/claude).

    python -X utf8 delivery/claude/run_demo.py [--pause]

Steps (all synthetic input, deterministic code, zero model calls):
  1  A prepared consultation notice becomes a Norwegian review draft (`run`).
  2  The saved run is re-checked from scratch (`verify`).
  3  Uncertainty: a deadline without a year stays unknown (needs_review).
  4  Rejection: a 'real excerpt' whose human review is pending is refused.
  5  Checking boundary: an edited copy of the draft, even with a recomputed
     hash, fails verification.
  6  Historical model evidence: the preserved, REJECTED Task001 Qwen attempt and
     its OFFLINE Task002 reassessment are only READ and hash-checked; nothing is
     replayed, rerun or turned into an accepted card.

Writes a NEW directory delivery/claude/runs/demo-<UTC>-<id>/ with transcript.md,
commands.json, exact stdout/stderr and the produced runs. --pause waits for
Enter between steps for a live presentation.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import (CLOCK, ROOT, identity, new_run_directory, read_json, rel, run_cli,
                     sha256_file, stop_preflight, write_json)

TASK001 = ROOT / "evidence/task001/real-attempt/task001-completion-20261111T161807120933Z"
TASK002 = ROOT / "evidence/task002/task002-checks-20261111T164611423328Z/reassessment"


class Demo:
    def __init__(self, directory: Path, pause: bool):
        self.dir, self.pause, self.lines, self.commands = directory, pause, [], []

    def say(self, text: str = ""):
        print(text)
        self.lines.append(text)

    def step(self, title: str):
        if self.pause and self.commands:
            input("\n[Enter for next step] ")
        self.say("")
        self.say("## " + title)
        self.say("")

    def cli(self, label, args, env=None):
        record = run_cli(args, self.dir, label, env)
        self.commands.append(record)
        shown = " ".join(["python -m horingsklar", *[rel(a) if isinstance(a, Path) else str(a) for a in args]])
        self.say(f"$ {shown}")
        self.say(f"exit {record['exit']}: {json.dumps(record['stdout_json'], ensure_ascii=False)}")
        if record["error"]:
            raise RuntimeError(f"{label}: {record['error']} (see {record['stdout_file']})")
        return record

    def card_excerpt(self, card: Path, stop_heading: str):
        text = card.read_text(encoding="utf-8")
        head = text.split(stop_heading)[0].rstrip()
        self.say("```markdown")
        self.say(head)
        self.say("```")

    def save(self):
        write_json(self.dir / "commands.json", self.commands)
        (self.dir / "transcript.md").write_bytes(("\n".join(self.lines) + "\n").encode("utf-8"))


def expect(condition: bool, message: str):
    if not condition:
        raise RuntimeError("demo expectation not met: " + message)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pause", action="store_true", help="wait for Enter between steps")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    blocked = stop_preflight()
    if blocked:
        print("Stop control active, demo not started: " + "; ".join(blocked))
        return 3
    directory = new_run_directory("demo")
    demo = Demo(directory, args.pause)
    ident = identity()
    demo.say("# Høringsklar demonstration (synthetic development material)")
    demo.say("")
    demo.say(f"HEAD `{ident['head_sha']}` · engine `{ident['engine_sha256'][:16]}…` · "
             f"Python {ident['python_version']} · reference clock `{CLOCK}` · model calls: 0")
    try:
        # 1 ---------------------------------------------------------------
        demo.step("1. Consultation notice -> Norwegian review draft")
        packet = read_json(ROOT / "fixtures/normal.json")
        demo.say("Input `fixtures/normal.json` (one synthetic source, hash-declared):")
        demo.say("```text")
        demo.say(packet["sources"][0]["text"].rstrip())
        demo.say("```")
        run = demo.cli("normal", ["run", ROOT / "fixtures/normal.json", "--clock", CLOCK, "--out", directory / "out"])
        normal = Path(run["stdout_json"]["directory"])
        expect(run["exit"] == 0 and run["stdout_json"]["status"] == "ready_for_review", "normal run ready_for_review")
        demo.say("")
        demo.say("Draft card (excerpt; full card with exact source passages in card.md):")
        demo.card_excerpt(normal / "card.md", "## Proveniens og beregning")
        result = read_json(normal / "result.json")
        ledger = {c["id"]: c for c in read_json(normal / "ledger.json")["candidates"]}
        deadline_ev = result["deadline"]["evidence"][0]
        span = ledger[deadline_ev]
        demo.say("")
        demo.say(f"Evidence link check: deadline {result['deadline']['value']['date']} {result['deadline']['value']['time']} "
                 f"-> {deadline_ev} = source[{span['start']}:{span['end']}] = \"{span['quote']}\" "
                 f"(context \"{span['context']}\").")
        demo.say("Code owned: spans, date/time parsing, Europe/Oslo calendar, roles, rendering. "
                 "Human review owned: whether the draft is right and may be used; the subject catalogue; "
                 "any real excerpt's rights/privacy. No model was involved in this card.")

        # 2 ---------------------------------------------------------------
        demo.step("2. Saved run is re-checked (re-admit, rebuild ledger, recompute result and card)")
        check = demo.cli("verify", ["verify", normal])
        expect(check["exit"] == 0 and check["stdout_json"]["verified"] is True, "verify passes")
        demo.say("verified=true means mechanical reproduction, not semantic proof "
                 f"(semantic_correctness_proven={check['stdout_json']['semantic_correctness_proven']}).")

        # 3 ---------------------------------------------------------------
        demo.step("3. Uncertainty: deadline '20. november' with no year")
        miss = demo.cli("missing_year", ["run", ROOT / "fixtures/missing_year.json", "--clock", CLOCK, "--out", directory / "out"])
        expect(miss["exit"] == 0 and miss["stdout_json"]["status"] == "needs_review", "missing year -> needs_review")
        miss_dir = Path(miss["stdout_json"]["directory"])
        card = (miss_dir / "card.md").read_text(encoding="utf-8")
        section = card.split("## Svarfrist")[1].split("## ")[0].strip()
        gaps = card.split("## Mangler og usikkerhet")[1].split("## ")[0].strip()
        demo.say("Svarfrist section of the draft:")
        demo.say("```markdown\n" + section + "\n```")
        demo.say("Mangler og usikkerhet:")
        demo.say("```markdown\n" + gaps + "\n```")
        expect("2026-11-20" not in json.dumps(read_json(miss_dir / "result.json")["deadline"]), "year not invented")
        demo.say("The year is not guessed (no 2026-11-20 in the deadline); a human must resolve it.")

        # 4 ---------------------------------------------------------------
        demo.step("4. Rejection: 'real excerpt' whose human privacy/rights review is pending")
        rej = demo.cli("pending_review", ["run", ROOT / "fixtures/real_review_pending.json", "--clock", CLOCK, "--out", directory / "out"])
        expect(rej["exit"] == 2 and rej["stdout_json"]["failure_code"] == "human_review_incomplete", "rejected")
        rej_dir = Path(rej["stdout_json"]["directory"])
        demo.say("Saved for the rejected run: " + ", ".join(sorted(p.name for p in rej_dir.iterdir()))
                 + " (fixed failure code + metadata only; the rejected text is not copied).")

        # 5 ---------------------------------------------------------------
        demo.step("5. Checking boundary: edit the draft's deadline in a COPY and recompute its hash")
        copy = directory / "tampered-copy"
        shutil.copytree(normal, copy)
        card_path = copy / "card.md"
        card_path.write_bytes(card_path.read_bytes().replace(b"2026-11-20", b"2026-11-19", 1))
        manifest = read_json(copy / "manifest.json")
        manifest["card.md"] = sha256_file(card_path)
        write_json(copy / "manifest.json", manifest)
        demo.say("card.md: 2026-11-20 -> 2026-11-19; manifest.json digest updated so a hash-only check would pass.")
        bad = demo.cli("tamper_verify", ["verify", copy])
        expect(bad["exit"] == 1 and bad["stdout_json"]["code"] == "rendering_recomputation_mismatch", "tamper caught")
        demo.say("Caught by recomputation: the card is re-rendered from the re-admitted packet and compared byte for byte.")

        # 6 ---------------------------------------------------------------
        demo.step("6. Model work so far: preserved historical evidence (read only)")
        outcome = read_json(TASK001 / "real/outcome.json")
        reassess = read_json(TASK002 / "reassessment.json")
        manifest = read_json(TASK002 / "manifest.json")
        intact = all(sha256_file(TASK002 / name) == digest for name, digest in manifest.items())
        inventory = reassess["proposal"]["temporal_inventory"]
        demo.say(f"Task001 (one real local Qwen request, synthetic input): status `{outcome['status']}`, "
                 f"verdict `{outcome['failure_code']}`, prompt {outcome['actual_prompt_tokens']} tokens, "
                 f"generation {outcome['actual_generation_tokens']} tokens, {outcome['elapsed_seconds']:.1f}s. Budget consumed.")
        demo.say(f"Task002 OFFLINE reassessment: corrected runtime contract `{reassess['runtime_contract']['status']}`; "
                 f"unchanged proposal `{reassess['proposal']['status']}` with `{reassess['proposal']['code']}` "
                 f"(duplicated IDs: {[d['id'] for d in inventory['duplicates']]}, missing IDs: {inventory['missing_ids']}).")
        demo.say(f"Reassessment manifest hashes intact: {intact}. accepted_prediction_created="
                 f"{reassess['accepted_prediction_created']}, new_model_calls={reassess['new_model_calls']}.")
        expect(intact and reassess["new_model_calls"] == 0, "historical evidence intact")
        demo.say("So the model path has produced no accepted card yet. The evaluation case "
                 "C14 feeds a SYNTHETIC proposal with the same temporal shape to show the validator refuses it; "
                 "that is not a model generation.")
        demo.say("")
        demo.say(f"All demo artifacts: `{rel(directory)}`")
    except Exception as exc:  # keep partial transcript; make failure visible
        demo.say("")
        demo.say(f"DEMO STOPPED: {exc}")
        demo.save()
        return 1
    demo.save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
