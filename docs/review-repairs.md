# Reviewed v1 repairs — 5 November 2026

Reviewed source: `23c7cdba4f5658d00c5319bdbea9cda46239722b`. Work continued on
`repair/review-findings`, preserving the existing uncommitted repairs after the
capacity interruption. `fce4c68` checkpoints the supplied review archive and local
pre-repair reproduction. No historical source or evidence was rewritten.

## Changes and boundaries

- **R1:** Date qualification now includes the local clause before the cue and
  immediately after the date. Explicit negation, invalidation and former-deadline
  wording withhold a current deadline. Sentence/semicolon/contrast boundaries keep
  unrelated negative wording from suppressing a valid deadline. This is conservative
  cue handling, not general amendment interpretation.
- **R2:** Generic invitations limited to speaking during an event are retained as
  event audiences. Explicit consultation/event mixtures remain unresolved; ordinary
  consultation invitations still resolve. Qualifications remain in the exact wording.
- **R3:** References have current/cross-reference roles. An “also see” reference is
  retained in the ledger but not selected as the consultation's identifier. A current
  identifier alongside a cross-reference remains useful.
- **R5:** `contracts.py` declares and validates the complete persisted v1 result and
  processing-metadata structures: exact keys, version, nested values/types, temporal
  formats and boolean flags, roles, category/label pairs, evidence ID formats,
  calendar fields and processing fields. Unknown versions and malformed structures
  are refused before historical scoring. Invalid attempts receive a fixed-code
  `invalid-prediction.json` and exit 1, without ordinary field scores. This is not
  a cryptographic authenticity check or semantic proof. Ledger/decision artifacts
  remain byte-integrity checked; historical scoring does not rerun extraction or
  reconstruct their producer's semantics. Full `verify` retains recomputation and
  the current-engine requirement. No result schema semantics were changed.
- **R6:** The shared `bounded_string` checks nonblank content separately from the
  original string's length. Source text, URL/provenance/rights strings and annotation
  wording/qualifications/notes/rationale retain their exact bytes and existing limits.
  All helper call sites were inspected. There is no silent stripping or rehashing.
- **R7:** Acceptance lookup prefers a portable `normal_run_id`; legacy Windows and
  POSIX paths are interpreted with the corresponding pure path syntax. New Phase 1
  summaries include an ID. Existing archived summaries remain unchanged.

The normal example remains `ready_for_review`, with its useful deadline, meeting,
audience, reference and category. Positive controls include genuine synthetic
consultation invitations and valid deadlines near unrelated negative wording.

**R4 remains deferred:** year uncertainty can still remove an independently known
time from v1 results. The supplied post-repair probe still reports that limitation.
The next versioned result/interpretation contract must preserve date/time states
independently and allow source-supported model role proposals with code-owned facts.
Parser-equivalence checks were not removed. No models, downloads, two-source work,
frontend, frozen comparison, publication or exam tag were added.

## Actual execution

Environment: Windows 11, Python 3.12.14 in the existing project `.venv`, tzdata
2026.5. No packages or managed-runtime files were changed during this repair.
The earlier online Windows setup limitation remains documented. Linux was not run
here. Pure Windows/POSIX path-format regressions passed on Windows; the supplied
review's Linux failure remains evidence of its own environment, not a new local run.

Commands executed from `C:\Users\Brage\Documents\horingsklar` include:

```powershell
git status --short
git diff --stat
git diff -- horingsklar/evidence.py horingsklar/admission.py horingsklar/interpret.py scripts/check_annotations.py scripts/check_phase1.py
& .\.venv\Scripts\python.exe -X utf8 evidence/review-repair/supplied/reproduce_findings.py --project .
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe scripts/check_review_repairs.py
git diff --check
```

The retained pre-repair Windows run reproduced R1–R3, R5 and R6 failures, plus R4.
The old path lookup happened to work natively on Windows. All those original failing
observations remain in `evidence/review-repair/before/` and the complete uploaded
archive remains under `supplied/` with a recorded SHA-256.

The final repair procedure ran these actual subprocess commands (all exit 0):

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -X utf8 scripts/check_phase1.py
& .\.venv\Scripts\python.exe -X utf8 scripts/check_annotations.py
& .\.venv\Scripts\python.exe -X utf8 evidence/review-repair/supplied/reproduce_findings.py --project C:\Users\Brage\Documents\horingsklar --out C:\Users\Brage\Documents\horingsklar\runs\review-repair-20261105T161915366063Z\probes
```

Observed: **56 tests passed** (final direct suite: 1.148 s). Phase 1 produced all
nine expected outcomes, including normal and uncertainty verification, tamper exit 1,
and admission/stop exits 2. Annotation acceptance produced all 15 expected outcomes,
including historical comparison. Eight targeted defect probes changed from observed
to not observed. R4 still reports observed; parser/model role disagreement is still
rejected as the documented next-phase boundary.

The 49 previous tests remain in the suite, covering blank templates, independent
records, supplied adjudication, source/hash/clock binding, warnings not erasing wrong
assertions, unsupported IDs, altered evidence and full saved-output verification.
New regressions use the original synthetic review packets and positive controls;
they are not human annotations or final evaluation data. No genuine review or label
completion was created.

## Retained evidence

- `evidence/review-repair/supplied/`: original uploaded ZIP, review/repair brief,
  reproduction script and source snapshot. Archive SHA recorded in `provenance.json`.
- `evidence/review-repair/before/`: pre-repair local failures, checkpointed at `fce4c68`.
- `evidence/review-repair/after/`: final command argv, stdout/stderr, probe artifacts
  and observations; copied from `runs/review-repair-20261105T161915366063Z/`.
- `evidence/review-repair/phase1-after/`: copied from `runs/phase1-20261105T161916805851Z/`.
- `evidence/review-repair/annotations-after/`: copied from `runs/annotations-20261105T161919419021Z/`.

All original run directories remain. Exact subprocess argv/environment/exit codes
are in the `commands.json` records; original absolute paths are retained honestly.
The supplied reviewer script is a diagnostic for reviewed v1 behavior; the tests and
repair runner assert the repaired expectations. These records support development
claims only, not independent accuracy, user benefit or local model performance.
