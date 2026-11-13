# Høringsklar — demonstration and evaluation pack (`delivery/claude/`)

This directory is a self-contained demo and development evaluation for the
existing Høringsklar pipeline. It only *drives* the documented CLI
(`python -m horingsklar run | run-v2 | verify`). It does not change the
application, fixtures, tests or historical evidence, and it makes **no model
calls**. All inputs are synthetic development material. The checks are
agent-authored and are **not** human gold or a measure of model accuracy.

Base: `bootstrap/github-workflow` at `d0b748becb9fa1cbd3e51ef398d5156de54e6026`.
Branch: `feature/demo-evaluation-pack`.

## Setup

Python 3.11+ from the repository root. The only dependency is `tzdata` on Windows
(`requirements.txt`). Any interpreter that already has it works. The recorded run
used the system Python 3.13.9 with tzdata 2025.2.

```powershell
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
$python = '.\.venv\Scripts\python.exe'      # or simply: $python = 'python'
```

Use `-X utf8` (or `$env:PYTHONUTF8 = '1'`) so Norwegian characters print correctly
in PowerShell. Make sure there is no `STOP` file in the root and that
`HORINGSKLAR_STOP` is not set. Both scripts refuse to start (exit 3) if either is present.

## Commands

| Purpose | Command | Exit |
|---|---|---|
| Normal run (one packet) | `& $python -X utf8 -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00' --out runs` | 0 |
| Verify that run | `& $python -X utf8 -m horingsklar verify <directory printed above>` | 0 |
| **Demonstration** | `& $python -X utf8 delivery/claude/run_demo.py` (add `--pause` for a live talk) | 0 |
| **Evaluation (18 cases)** | `& $python -X utf8 delivery/claude/run_evaluation.py` | 0 = all matched, 1 = any unexpected |
| Harness self-check | `& $python -X utf8 delivery/claude/check_harness.py` | 0 |
| Regenerate the 2 new synthetic inputs | `& $python -X utf8 delivery/claude/make_synthetic.py` | 0 (byte-identical) |

Each demo or evaluation execution creates a **new** directory
`delivery/claude/runs/{demo|eval}-<UTC>-<id>/` (gitignored like the root `runs/`).
Earlier runs are never overwritten.

## What the demonstration shows (6 steps, a few seconds without `--pause`)

1. `fixtures/normal.json` → Norwegian review draft: deadline 2026‑11‑20 kl. 14:00
   (15 days, instant 13:00Z), a meeting 2026‑11‑10 kl. 18:00 kept separate,
   publication date, consultation audience kept apart from the event audience,
   case reference 2026/123, subject, and evidence links. The deadline link is
   resolved back to its exact source slice `[168,195)`.
2. `verify` rebuilds everything from the saved packet: `verified=true`,
   `semantic_correctness_proven=false`.
3. **Uncertainty:** "20. november" with no year → `needs_review`, deadline `Uklart`,
   `missing_year`. The year is never filled in.
4. **Rejection:** a `REAL_EXCERPT` whose human privacy/rights review is pending
   → exit 2 `human_review_incomplete`. Only failure code and metadata are saved.
5. **Checking boundary:** a copy of the card with the deadline changed *and the
   manifest hash recomputed* still fails with `rendering_recomputation_mismatch`.
6. **Model work so far (read only):** the preserved Task001 real Qwen attempt
   (rejected, budget consumed) and its OFFLINE Task002 reassessment
   (`v2_temporal_coverage`). Hashes are checked; nothing is replayed or rerun.

What to say: the code owns spans, parsing, calendar, roles and rendering. A
human owns whether a draft is correct and may be used, the subject catalogue,
and any real excerpt's rights and privacy. There is no publication or submission
step. The model path has **not** produced an accepted card yet.

## Evaluation

`cases.json` holds 18 fixed cases. They reuse 13 original fixtures by reference
and add 2 new labelled synthetic inputs in `synthetic/`. Each case states its
expected exit, its case-specific checks, a rationale and spec references. The
expectations were written before the first evaluation run. On top of those, every
completed run gets generic checks:

- every ledger quote/context equals the exact source slice, with the correct source hash;
- every evidence ID in `result.json` exists in the ledger and has an anchor in the card;
- `model_calls=0`, 5 stages and 6 stop checks;
- v2 only: every date candidate is disposed exactly once;
- the saved run passes `verify`.

Every pre-admission rejection gets a check that no draft was produced and that
no line of the rejected source text appears in any saved file or CLI log.

| Group | Cases |
|---|---|
| typical | C01 v1 normal, C02 v2 normal |
| uncertainty / boundary | C03–C04 missing year (v1/v2), C05 DST gap, C06 conflicting deadlines, C07 postponed deadline |
| expected rejection | C08 real excerpt with pending review, C09 two sources |
| input perturbation (stress class 1) | C10 corrupted hash, C11 instruction-like line (fixture), C12 **new** prompt-injection line with a competing deadline (v2) |
| proposal boundary | C13 supplied synthetic proposal accepted; C14 **new** synthetic proposal with the Task001 temporal shape → `v2_temporal_coverage` |
| saved-verification boundary | C15 edited card, C16 edited card + rehash, C17 edited v2 result + rehash |
| kill switch | C18 `HORINGSKLAR_STOP=1` → halted at first check, no stage run |

Outputs per execution: `results.json` (identities: HEAD, engine and catalogue
hashes, interpreter, clock, manifest and input hashes; exact argv and exits;
every check with its observed value) and `summary.md` (counts and a per-case table).

## Retained evidence (`evidence/`)

Verbatim copies of the final recorded executions on 2026‑11‑11 (Windows 11,
Python 3.13.9, HEAD `d0b748b`, engine `a54d528d…`):

- `eval-20261111T180007773575Z-cb27b6/`: **18/18 cases matched, 187/187 checks,
  8/8 expected rejections, 28 CLI calls, 0 model calls**
- `demo-20261111T180012558506Z-fc79f9/`: `transcript.md`, commands and the produced runs
- `run_evaluation.console.txt`, `run_demo.console.txt`, `check_harness.console.txt`
  (10/10 negative controls) and `exits.txt`

Paths inside the copies still point to `delivery/claude/runs/…`, where they were
first written.

## Other files

- `NOTES_FOR_PAPER.md`: factual method and results notes for the white paper.
- `INTEGRATION_NOTES.md`: one core rendering gap found, for the Task003/core owner.
- `harness.py`: shared subprocess, identity and stop-preflight helpers.
