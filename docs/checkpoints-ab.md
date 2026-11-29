# Local checkpoints A and B

The supplied review instructions and diagnostics are directly in the parent
Documents directory. They remain untouched. All probes are synthetic development
material, not genuine annotations or held-out evaluation.

## A: narrow v1 follow-up

Added suffix postponement/parenthesised invalidation recognition, meeting-scoped
invitation handling and the exact longer cross-reference wording. Useful positive
controls remain known. Unsupported durations are bounded before float operations;
result/metadata decoding now belongs to invalid-prediction retention after integrity
checking. Invalid agreements, context mismatches and manifest damage remain outside
that boundary. The repair acceptance requires every diagnostic ID exactly once;
the legacy path demonstration is not misrepresented as the repaired implementation.

Executed `.venv/Scripts/python.exe scripts/check_checkpoints.py A` on Windows,
Python 3.12.14 (existing isolated venv and tzdata 2026.5): all three command groups
exited 0. This runs the unit suite, both original acceptance procedures and review
probes, plus the new supplied semantic and contract audits with asserted outcomes.
Exact argv and logs: `runs/checkpoint-A-20261105T165028532827Z/commands.json`.
Original failures: `runs/followup-A-before-semantic/` and
`runs/followup-A-before-contract/`. No Linux execution or fresh install is claimed.

Checkpoint A commit: **6a218a3** (59 tests at that checkpoint). The original
Documents review files/directories were read without modifications; supporting
snapshot identifies reviewed commit d88d6c8. Existing catalogue and annotation-v1
code and prior curated evidence are unchanged.

## B: opt-in v2 implementation

Selected schemas are documented in `v2-contract.md`. Implementation lives in
`v2.py` and `v2_io.py`; v1 CLI remains the default. CLI/verification/contracts/scoring
dispatch explicitly by version. `fixtures/v2/` has 12 original synthetic packets
and 12 supplied synthetic proposals. `make_v2_fixtures.py` regenerates them without
models. Both v2 paths use the same factual resolver and renderer.

The new baseline is **deterministic-v2-1**, with shared new extraction/contracts.
The alternative method is **supplied-synthetic-v2**, never described as a model
output. The supplied development example resolves an existing unassigned date as
deadline and selects the neutral “Vi ber kommuner ...” passage while the baseline
remains different. Both methods have model_calls=0. Improvements from independent
components or neutral evidence are code/contract changes, not model gains.

v2 date/time parsing is independent. Invalid dates preserve valid times; invalid
times preserve valid dates. Missing years stay unknown. Same-date time conflicts
keep the date, while competing dates stay unresolved without mixing components.
Oslo DST gaps/folds leave the literal local components known but the instant unknown.
Qualification blocks current deadline assertions. Explicit complete dispositions
prevent silent date dropping; missing-year uncertainty cannot be labelled invalid
to exclude a candidate. Overflow in count or encoded ledger bytes fails explicitly.

Full replay rebuilds and compares the exact ledger, validates the saved proposal
and recomputes result/card; deterministic mode additionally checks baseline equality.
Historical comparison validates saved structures/spans/proposal relationships but
does not extract, regenerate, infer, or require the current engine fingerprint.
Same-catalogue binding remains required. Actual wrong assertions still count as
wrong even if a review warning is present. Human annotation v1 and blank templates
are unchanged; no genuine human labels/adjudications were created.

A read-only reviewer subagent inspected the actual diff and reproduced three gaps:
encoded ledger size exceeding read limits; exclusion of missing-year uncertainty;
and missing historical proposal validation. All were fixed with regressions and
reproduced as fixed in the second bounded review pass. No further high-priority
supported finding was reported. This is assistant code review, not semantic/human
evaluation. No subagent edited code or historical evidence.

The checkpoint procedures execute exact CLI subprocesses and retain argv, stdout,
stderr and exit codes. Commands used:

```powershell
& .\.venv\Scripts\python.exe scripts/check_checkpoints.py A
& .\.venv\Scripts\python.exe scripts/make_v2_fixtures.py
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe scripts/check_checkpoints.py B
git diff --check
```

`check_checkpoints.py B` runs the entire v1 repair procedure (unit suite and both
acceptance procedures), both supplied independent v1 diagnostics with outcome
assertions, and the v2 CLI acceptance. Diagnostics are preserved and remain distinct
from assertions about passing behavior. The focused v2 tests cover rejection of
fabricated/missing/duplicate/wrong-kind/wrong-binding proposals, count/byte overflow,
historical schema validation, actual proposal-driven event roles, tampered artifacts
even after rehashing, stop/rejection behavior and invalid-output attribution.

The final delivered suite has **70 tests**. A normal Norwegian v2 card and the
supplied alternative card were inspected. Each shows the chosen method, independent
components, derived calendar, selected source links and zero model calls. Fresh
evidence paths and final executed command results are in `evidence/checkpoints-ab/`;
all original `runs/` folders remain intact. Older checkpoint artifacts require
their original source version for full verification; historical scoring is separate.

### Copy/paste opt-in demonstration (PowerShell, repository root)

```powershell
$python = '.\.venv\Scripts\python.exe'
$baseline = & $python -m horingsklar run-v2 fixtures/v2/alternative.json --clock '2026-11-05T12:00:00+01:00' --out runs | ConvertFrom-Json
$proposal = & $python -m horingsklar run-v2 fixtures/v2/alternative.json --clock '2026-11-05T12:00:00+01:00' --proposal fixtures/v2/alternative.proposal.json --out runs | ConvertFrom-Json
& $python -m horingsklar verify $baseline.directory
& $python -m horingsklar verify $proposal.directory
Get-Content -Encoding UTF8 (Join-Path $proposal.directory 'card.md')
```

### Remaining limits and stop condition

No actual model download/call, frozen evaluation, two-source processing or frontend.
These tests are synthetic development checks, not measured general semantic accuracy.
Source-span truth does not prove role correctness. Neutral line/paragraph passages
provide context but cannot establish that a chosen audience span includes every
semantically necessary qualification. The catalogue remains provisional. Real input
reviews and independent human annotations remain pending. Only Windows execution
was performed locally; the existing copied-dependency setup limitation remains.

The next task is **one bounded actual local Qwen development inference**, after
checking the selected runtime/assets/licence/hashes and tokenizer limits. It is
not executed or authorized implicitly by these checkpoints. Work stops here.
