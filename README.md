# Høringsklar — Phase 1

An offline, deterministic consultation-intake assistant for Innlandet. A manually
prepared UTF-8 JSON packet produces a Norwegian **review draft**, exact evidence
spans and machine-readable processing artifacts. This is a fresh implementation,
independent of Air Brief. No model, network request, website frontend or database
is used. Exactly **one source** is supported; two sources are explicitly rejected.

The synthetic normal example yields a useful card with response deadline,
separate meeting and publication dates, consultation audience, case reference and
provisional subject. Missing years and times are never filled in. User benefit
and model advantage remain unvalidated hypotheses.

## Run on Windows (PowerShell)

Use Python 3.11 or newer. With a normal Python installation:

```powershell
Set-Location C:\Users\Brage\Documents\horingsklar
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
$python = '.\.venv\Scripts\python.exe'
& $python -m unittest discover -s tests -v
& $python scripts/check_phase1.py
```

`tzdata` is the only runtime dependency on Windows: it supplies IANA timezone
data to the standard-library `zoneinfo`. The application itself works offline
after setup. On systems with an installed IANA database no package is needed.
No models or PDFs are downloaded. The supplied assignment PDF was read during
development using an existing `pypdf`; PDF tools are not application dependencies.

The runtime actually found and used in this development session is Python 3.12.14:

```powershell
$python = 'C:\Users\Brage\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
Set-Location C:\Users\Brage\Documents\horingsklar
& $python scripts/check_phase1.py
```

The managed runtime already includes timezone data. A fresh venv installation is
a reproduction instruction, not a claim that it was tested in this session.

## Run and verify one packet

```powershell
$run = & $python -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00' --out runs | ConvertFrom-Json
$run.directory
Get-Content -Encoding UTF8 (Join-Path $run.directory 'card.md')
& $python -m horingsklar verify $run.directory

# Uncertainty, not an invented year:
& $python -m horingsklar run fixtures/missing_year.json --clock '2026-11-05T12:00:00+01:00' --out runs
# Expected rejection (exit 2):
& $python -m horingsklar run fixtures/real_review_pending.json --clock '2026-11-05T12:00:00+01:00' --out runs
```

`run` exits 0 for produced drafts (`ready_for_review`, `needs_review`, `abstain`),
2 for rejected/stopped runs, and 1 for command/storage failures. `verify` exits 0
only on mechanical success and 1 on failure. Always inspect the JSON status:
exit 0 is not a claim of completeness or publication approval.

Every invocation creates a new timestamp-plus-random-ID directory. Completed runs
contain `packet.json`, `ledger.json`, `decision.json`, `result.json`, `card.md`,
`metadata.json`, and `manifest.json`. Rejected input is not copied into run logs;
before-admission failures save only fixed failure codes and processing metadata.
Failures after admission preserve already-admitted artifacts and stage progress.
Input files supplied by the caller are never deleted or rewritten.

`scripts/check_phase1.py` executes the development suite, normal CLI run, saved
verification, an intentionally altered **copy** that must fail verification,
missing-year run and verification, pending-review rejection, two-source rejection,
and an environment stop request. It saves exact argv, exit codes, stdout, stderr,
and summary in a new `runs/phase1-*` directory. It is a development acceptance
procedure, **not** the final frozen experiment or independent human-labelled test.

## Stop controls

Create a file named `STOP` in this project root, or pass `--stop-file PATH`, or:

```powershell
$env:HORINGSKLAR_STOP = '1'
& $python -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00'
Remove-Item Env:HORINGSKLAR_STOP
```

The condition is checked before input is read and between all stages (six checks
on a successful run), and during saved verification. A running stage finishes
before the next check; this is cooperative stopping, not a measured hard realtime
guarantee. The application bounds bytes, source length, line length and candidate
count. These controls are **not an OS sandbox**. The process retains the executing
account's filesystem permissions. There are no model calls or token costs.

## Layout and further documentation

- `horingsklar/`: small modules for admission, ledger, interpretation, resolution,
  rendering, run orchestration, verification and CLI.
- `fixtures/`: 12 original agent-authored development packets. The
  `real_review_pending` packet contains synthetic text and deliberately exercises
  the real-input gate; it is not an actual reviewed real excerpt.
- `tests/`: standard-library `unittest` development regressions.
- `scripts/`: fixture regeneration and executable acceptance demonstration.
- `docs/packet-format.md`: exact input contract, human prerequisites and hashes.
- `docs/architecture.md`: stage responsibilities, limitations and catalogue.
- `docs/implementation-status.md`: phase boundaries, observed execution and
  course-deliverable gaps.
- `runs/`: local generated evidence, excluded from Git; retain explicitly selected
  synthetic evidence when preparing the eventual submission.

No remote repository is configured by this phase. Development should remain
private as requested. The supplied assignment separately requires a publicly
accessible repository and an immutable `exam` tag for the final submission;
neither publication nor tagging is performed here.
