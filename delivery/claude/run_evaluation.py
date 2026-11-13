"""Høringsklar development evaluation runner (delivery/claude).

    python -X utf8 delivery/claude/run_evaluation.py [--cases FILE] [--out DIR]

Runs every case in cases.json through the existing CLI (`run`, `run-v2`,
`verify`) with the current interpreter and the fixed reference clock, then
compares observed outcomes with the expectations written in the manifest.

Each execution writes a NEW directory delivery/claude/runs/eval-<UTC>-<id>/:
  results.json   machine-readable identities, commands, per-case checks
  summary.md     readable counts and per-case table
  cases/<id>/    exact stdout/stderr of every CLI call and the produced runs

Exit 0 only if every case matched its expectations; 1 otherwise; 3 if a stop
control is active before starting. Counts are synthetic development checks of
this deterministic pipeline, NOT model accuracy or a human-labelled evaluation.
No model, runtime, tokenizer or network is used.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import (CLOCK, HERE, ROOT, identity, new_run_directory, read_json, rel,
                     run_cli, sha256_bytes, sha256_file, stop_preflight, write_json)

EV_ID = re.compile(r"ev-[0-9a-f]{24}")
COMPLETED_FILES = {"packet.json", "ledger.json", "decision.json", "result.json",
                   "card.md", "metadata.json", "manifest.json"}
STAGES = ["admission", "ledger", "interpretation", "resolution", "rendering"]
MISSING = object()


# ---------------------------------------------------------------- expectations
def lookup(document: dict, path: str):
    node = document
    for part in path.split("."):
        if isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        elif isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return MISSING
    return node


def evaluate(check: dict, document: dict) -> dict:
    path = check["path"]
    value = lookup(document, path)
    op = next(k for k in check if k != "path")
    target = check[op]
    if op == "eq":
        ok = value is not MISSING and value == target
    elif op == "ne":
        ok = value is MISSING or value != target
    elif op == "in":
        ok = value is not MISSING and value in target
    elif op == "contains":
        ok = isinstance(value, str) and target in value
    elif op == "len":
        ok = isinstance(value, list) and len(value) == target
    elif op == "not_contains_text":
        ok = value is not MISSING and target not in json.dumps(value, ensure_ascii=False)
    elif op == "any_quote_contains":
        hits = [c for c in value if target in str(c.get("quote", ""))] if isinstance(value, list) else []
        ok = bool(hits)
        value = [{"id": c.get("id"), "kind": c.get("kind"), "quote": c.get("quote")} for c in hits]
    else:
        raise ValueError("unknown check operator " + op)
    return {"check": f"{path} {op} {json.dumps(target, ensure_ascii=False)}",
            "observed": None if value is MISSING else value, "passed": bool(ok),
            "source": "manifest"}


def generic(name: str, passed: bool, detail=None) -> dict:
    return {"check": name, "observed": detail, "passed": bool(passed), "source": "generic"}


# ---------------------------------------------------------------- generic checks
def evidence_checks(run_dir: Path, stdout: dict) -> list[dict]:
    """Relationships a correct completed run must satisfy, independent of the case."""
    out = []
    files = {p.name for p in run_dir.iterdir()}
    out.append(generic("completed run has exactly the 7 documented artifacts",
                       files == COMPLETED_FILES, sorted(files)))
    if not COMPLETED_FILES <= files:
        return out
    packet, ledger = read_json(run_dir / "packet.json"), read_json(run_dir / "ledger.json")
    result, meta = read_json(run_dir / "result.json"), read_json(run_dir / "metadata.json")
    card = (run_dir / "card.md").read_text(encoding="utf-8")
    text = packet["sources"][0]["text"]
    source_hash = sha256_bytes(text.encode("utf-8"))
    bad_slices = [c["id"] for c in ledger["candidates"]
                  if text[c["start"]:c["end"]] != c["quote"]
                  or text[c["context_start"]:c["context_end"]] != c["context"]
                  or c["source_sha256"] != source_hash]
    out.append(generic("every ledger quote/context equals the exact source slice and source hash",
                       not bad_slices, {"candidates": len(ledger["candidates"]), "mismatched": bad_slices}))
    ledger_ids = {c["id"] for c in ledger["candidates"]}
    used = sorted(set(EV_ID.findall(json.dumps(result))))
    out.append(generic("every evidence id in result.json exists in ledger.json",
                       set(used) <= ledger_ids, {"referenced": len(used),
                                                 "unknown": sorted(set(used) - ledger_ids)}))
    unanchored = [i for i in used if f'<a id="{i}"></a>' not in card]
    out.append(generic("every evidence id in result.json has an anchor with its passage in card.md",
                       not unanchored, {"missing_anchor": unanchored}))
    unlinked = [i for i in used if f"](#{i})" not in card]
    out.append(generic("[observation] evidence ids linked inline from card text (not scored)",
                       True, {"ids_without_inline_link": unlinked}))
    out.append(generic("metadata: model_calls=0, five stages, six stop checks, status matches stdout",
                       meta.get("model_calls") == 0 and meta.get("stages_completed") == STAGES
                       and meta.get("stop_checks") == 6 and meta.get("status") == stdout.get("status")
                       and meta.get("failure_code") is None,
                       {k: meta.get(k) for k in ("model_calls", "stages_completed", "stop_checks", "status")}))
    out.append(generic("result is a draft (draft_only=true) with review warning/semantics not proven",
                       result.get("draft_only") is True and (
                           result.get("semantic_correctness_proven") is False
                           or "human_review_required_before_use" in result.get("warnings", [])),
                       {"draft_only": result.get("draft_only")}))
    if result.get("schema_version") == 2:
        dates = sorted(c["id"] for c in ledger["candidates"] if c["kind"] == "date")
        disposed = sorted(r["id"] for r in result.get("temporal_dispositions", []))
        out.append(generic("v2: every date candidate has exactly one temporal disposition",
                           dates == disposed, {"date_candidates": len(dates), "dispositions": len(disposed)}))
    return out


def rejection_checks(run_dir: Path, packet_file: Path, log_files: list[Path]) -> list[dict]:
    out = []
    files = sorted(p.name for p in run_dir.iterdir())
    meta = read_json(run_dir / "metadata.json") if (run_dir / "metadata.json").exists() else {}
    out.append(generic("rejected run produced no draft (no result.json/card.md)",
                       "result.json" not in files and "card.md" not in files, files))
    pre_admission = meta.get("stages_completed") == []
    if pre_admission:
        out.append(generic("pre-admission rejection saved only fixed failure/metadata/manifest files",
                           set(files) <= {"failure.json", "metadata.json", "manifest.json"}, files))
        try:
            source = read_json(packet_file)["sources"][0]["text"]
        except (KeyError, IndexError, TypeError, ValueError):
            source = ""
        lines = [line for line in source.splitlines() if len(line) >= 20]
        scanned = [p for p in run_dir.rglob("*") if p.is_file()] + log_files
        leaks = sorted({rel(p) for p in scanned for line in lines
                        if line.encode("utf-8") in p.read_bytes()})
        out.append(generic("rejected raw input text does not appear in run files or CLI logs",
                           not leaks, {"lines_checked": len(lines), "files_scanned": len(scanned),
                                       "files_containing_input": leaks}))
    return out


# ---------------------------------------------------------------- case execution
def execute_case(case: dict, case_dir: Path, produced: dict) -> dict:
    record = {"id": case["id"], "group": case["group"], "stress_class": case.get("stress_class"),
              "new_synthetic": bool(case.get("new_synthetic")), "rationale": case["rationale"],
              "expected_exit": case["expect"]["exit"], "commands": [], "checks": [], "error": None}
    out_root = case_dir / "out"
    command = case["command"]
    if command in ("run", "run-v2"):
        packet = ROOT / case["packet"]
        record["inputs"] = {"packet": case["packet"], "packet_sha256": sha256_file(packet)}
        args = [command, packet, "--clock", CLOCK, "--out", out_root]
        if case.get("proposal"):
            proposal = ROOT / case["proposal"]
            record["inputs"].update(proposal=case["proposal"], proposal_sha256=sha256_file(proposal))
            args += ["--proposal", proposal]
        main = run_cli(args, case_dir, "cli", case.get("env"))
    elif command == "tamper-verify":
        source_dir = produced.get(case["from_case"])
        if source_dir is None:
            raise RuntimeError("dependency case produced no run directory: " + case["from_case"])
        copy = case_dir / "tampered-copy"
        shutil.copytree(source_dir, copy)
        mutation = case["mutation"]
        target = copy / mutation["file"]
        raw = target.read_bytes()
        find, replace = mutation["find"].encode("utf-8"), mutation["replace"].encode("utf-8")
        if find not in raw:
            raise RuntimeError("mutation text not found; tamper case cannot be constructed")
        target.write_bytes(raw.replace(find, replace, 1))
        if mutation["rehash"]:
            manifest = read_json(copy / "manifest.json")
            manifest[mutation["file"]] = sha256_file(target)
            write_json(copy / "manifest.json", manifest)
        record["inputs"] = {"copied_from": rel(source_dir), "mutation": mutation}
        main = run_cli(["verify", copy], case_dir, "cli")
    else:
        raise ValueError("unknown command " + command)
    record["commands"].append(main)
    record["observed_exit"] = main["exit"]
    stdout = main["stdout_json"] or {}
    document = {"stdout": stdout}
    run_dir = Path(stdout["directory"]) if command != "tamper-verify" and stdout.get("directory") else None
    if run_dir is not None and run_dir.is_dir():
        record["run_directory"] = rel(run_dir)
        for name in ("result", "metadata", "ledger"):
            if (run_dir / f"{name}.json").exists():
                document[name] = read_json(run_dir / f"{name}.json")
    record["checks"].append(generic("exit code", main["exit"] == case["expect"]["exit"],
                                    {"expected": case["expect"]["exit"], "observed": main["exit"]}))
    if main["error"]:
        record["checks"].append(generic("CLI produced parseable JSON without timeout", False, main["error"]))
    record["checks"] += [evaluate(c, document) for c in case["expect"]["checks"]]
    if run_dir is not None and run_dir.is_dir():
        if main["exit"] == 0:
            produced[case["id"]] = run_dir
            record["checks"] += evidence_checks(run_dir, stdout)
            verify = run_cli(["verify", run_dir], case_dir, "verify")
            record["commands"].append(verify)
            record["checks"].append(generic("saved run passes `verify` (exit 0, verified=true)",
                                            verify["exit"] == 0 and (verify["stdout_json"] or {}).get("verified") is True,
                                            verify["stdout_json"]))
        else:
            logs = [case_dir / "cli.stdout.txt", case_dir / "cli.stderr.txt"]
            record["checks"] += rejection_checks(run_dir, ROOT / case["packet"], logs)
    return record


def summarize(cases: list[dict]) -> dict:
    by_group: dict[str, dict] = {}
    for c in cases:
        g = by_group.setdefault(c["group"], {"cases": 0, "matched": 0})
        g["cases"] += 1
        g["matched"] += c["matched"]
    scored = [k for c in cases for k in c["checks"] if not k["check"].startswith("[observation]")]
    return {
        "cases_total": len(cases),
        "cases_matched": sum(c["matched"] for c in cases),
        "cases_unexpected": [c["id"] for c in cases if not c["matched"]],
        "cases_with_errors": [c["id"] for c in cases if c["error"]],
        "expected_rejections_total": sum(1 for c in cases if c["expected_exit"] != 0),
        "expected_rejections_observed": sum(1 for c in cases if c["expected_exit"] != 0
                                            and c.get("observed_exit") == c["expected_exit"]),
        "unexpected_rejections": [c["id"] for c in cases if c["expected_exit"] == 0
                                  and c.get("observed_exit") not in (0, None)],
        "checks_total": len(scored),
        "checks_passed": sum(k["passed"] for k in scored),
        "manifest_checks": sum(1 for k in scored if k["source"] == "manifest"),
        "generic_checks": sum(1 for k in scored if k["source"] == "generic"),
        "by_group": by_group,
        "stress_classes_exercised": sorted({c["stress_class"].split(" (")[0] for c in cases if c["stress_class"]}),
        "cli_invocations": sum(len(c["commands"]) for c in cases),
        "model_calls": 0,
        "interpretation": "Synthetic development checks of the deterministic pipeline; not model accuracy, not human gold.",
    }


def markdown(report: dict) -> str:
    s, ident = report["summary"], report["identity"]
    lines = [
        "# Høringsklar development evaluation",
        "",
        "SYNTHETIC development cases with agent-authored expectations. Not model accuracy,",
        "not an independent human-labelled evaluation. Zero model calls.",
        "",
        f"- Run directory: `{report['run_directory']}`",
        f"- HEAD: `{ident['head_sha']}` on `{ident['branch']}` (recorded base `{ident['recorded_base_sha']}`; base is ancestor: {ident['base_is_ancestor_of_head']})",
        f"- Uncommitted paths outside delivery/claude: {len(ident['uncommitted_paths_outside_delivery_claude'])}",
        f"- Engine SHA-256: `{ident['engine_sha256']}`; catalogue: `{ident['catalogue_sha256']}`",
        f"- Python {ident['python_version']} ({ident['platform']}); reference clock `{ident['reference_clock']}`",
        f"- Case manifest SHA-256: `{report['cases_sha256']}`",
        "",
        "## Counts",
        "",
        f"- Cases matched: **{s['cases_matched']} / {s['cases_total']}**; unexpected: {s['cases_unexpected'] or 'none'}",
        f"- Checks passed: **{s['checks_passed']} / {s['checks_total']}** ({s['manifest_checks']} case-specific, {s['generic_checks']} generic)",
        f"- Expected rejections observed: {s['expected_rejections_observed']} / {s['expected_rejections_total']}; unexpected rejections: {s['unexpected_rejections'] or 'none'}",
        f"- Harness errors: {s['cases_with_errors'] or 'none'}; CLI invocations: {s['cli_invocations']}; model calls: 0",
        f"- Stress class exercised: {', '.join(s['stress_classes_exercised']) or 'none'} (one class only; not the full two-class study)",
        "",
        "| Group | Cases | Matched |",
        "|---|---|---|",
    ]
    lines += [f"| {g} | {v['cases']} | {v['matched']} |" for g, v in s["by_group"].items()]
    lines += ["", "## Cases", "", "| Case | Group | Exit exp/obs | Status / code | Checks | Result |", "|---|---|---|---|---|---|"]
    for c in report["cases"]:
        out = (c["commands"][0]["stdout_json"] or {}) if c["commands"] else {}
        status = out.get("status") or out.get("code") or out.get("failure_code") or ""
        code = out.get("failure_code")
        label = status + (f" / {code}" if code and code != status else "")
        passed = sum(k["passed"] for k in c["checks"] if not k["check"].startswith("[observation]"))
        total = sum(1 for k in c["checks"] if not k["check"].startswith("[observation]"))
        lines.append(f"| {c['id']} | {c['group']} | {c['expected_exit']}/{c.get('observed_exit')} | {label} | {passed}/{total} | {'MATCH' if c['matched'] else '**UNEXPECTED**'} |")
    failed = [(c["id"], k) for c in report["cases"] for k in c["checks"] if not k["passed"]]
    lines += ["", "## Failed checks", ""]
    lines += [f"- {cid}: `{k['check']}` observed `{json.dumps(k['observed'], ensure_ascii=False)[:300]}`" for cid, k in failed] or ["None."]
    errors = [(c["id"], c["error"]) for c in report["cases"] if c["error"]]
    if errors:
        lines += ["", "## Harness errors", ""] + [f"- {cid}: {err.splitlines()[-1]}" for cid, err in errors]
    observations = [(c["id"], k["observed"]) for c in report["cases"] for k in c["checks"]
                    if k["check"].startswith("[observation]") and k["observed"].get("ids_without_inline_link")]
    if observations:
        lines += ["", "## Observations (not scored)", ""]
        lines += [f"- {cid}: evidence ids with an anchor but no inline link in card text: {', '.join(o['ids_without_inline_link'])}" for cid, o in observations]
    lines += ["", "Exact argv, exits, stdout/stderr paths and every check are in `results.json`.", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cases", type=Path, default=HERE / "cases.json")
    parser.add_argument("--out", type=Path, default=HERE / "runs")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    blocked = stop_preflight()
    if blocked:
        print("Stop control active, evaluation not started: " + "; ".join(blocked))
        return 3
    manifest_bytes = args.cases.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    run_dir = new_run_directory("eval", args.out)
    report = {"type": "claude-dev-evaluation", "schema_version": 1, "run_directory": rel(run_dir),
              "identity": identity(), "cases_file": rel(args.cases),
              "cases_sha256": sha256_bytes(manifest_bytes), "cases": []}
    produced: dict = {}
    for case in manifest["cases"]:
        case_dir = run_dir / "cases" / case["id"]
        case_dir.mkdir(parents=True)
        try:
            record = execute_case(case, case_dir, produced)
        except Exception:  # keep the failure visible, continue independent cases
            record = {"id": case["id"], "group": case["group"], "stress_class": case.get("stress_class"),
                      "new_synthetic": bool(case.get("new_synthetic")), "rationale": case["rationale"],
                      "expected_exit": case["expect"]["exit"], "commands": [],
                      "checks": [generic("case executed without harness error", False)],
                      "error": traceback.format_exc(limit=3)}
        record["matched"] = record["error"] is None and all(k["passed"] for k in record["checks"])
        report["cases"].append(record)
        print(f"{record['id']:<36} exit {record['expected_exit']}/{record.get('observed_exit')}  "
              f"{'MATCH' if record['matched'] else 'UNEXPECTED'}")
        write_json(run_dir / "results.json", report)  # incremental: partial runs stay inspectable
    report["summary"] = summarize(report["cases"])
    write_json(run_dir / "results.json", report)
    (run_dir / "summary.md").write_bytes(markdown(report).encode("utf-8"))
    s = report["summary"]
    print(f"\nCases matched {s['cases_matched']}/{s['cases_total']}; checks {s['checks_passed']}/{s['checks_total']}; "
          f"expected rejections {s['expected_rejections_observed']}/{s['expected_rejections_total']}; model calls 0")
    print("Evidence: " + rel(run_dir))
    return 0 if s["cases_matched"] == s["cases_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
