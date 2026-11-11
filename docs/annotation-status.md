# Checkpoint and annotation extension — 5 November 2026

## Checkpoint and reproduction

Initial Git inspection found no commits, all 34 Phase 1 project files untracked,
an existing configured author identity, and no remote. No author identity was set.

- `fd9b2a2a25fdb9e8bdec8cdfcddf86ddbce1e8a3`: original Phase 1 implementation checkpoint.
- `9527ebf`: selected synthetic Phase 1 reproduction evidence and setup record.

The task stays local, with no publication, remote or exam tag. Original `runs/`
directories remain intact. [Versioned Phase 1 evidence](../evidence/phase1-checkpoint/README.md)
identifies the exact preserved run and its matching code checkpoint.

A new `.venv` was created with supported Python 3.12.14 from the available managed
installation. The documented pip install was attempted but failed with WinError
10013, forbidden socket access. `py`/`python` were not on PATH and no cached tzdata
wheel was found. A read-only copy of existing tzdata 2026.5 and its distribution
metadata into the new project's venv enabled offline execution; the managed Python
environment was not changed. `pip check` succeeded; `pip install --no-index -r
requirements.txt` confirmed the declared dependency was satisfied. The original
35-test acceptance procedure passed in the fresh venv before implementation changes.

Independent downloaded-package installation is still unverified. To complete that
check, on a network-enabled machine create another fresh project venv and run its
`python -m pip install -r requirements.txt`, then `python scripts/check_phase1.py`.
No other relevant test was blocked. No model runtime or weights were installed.

## Implementation changes

Four CLI subcommands add blank independent templates, completed-record validation
and disagreements, acceptance of supplied adjudication, and comparison with saved
predictions. [R1/R2 instructions](annotations.md) document the exact workflow.

Templates contain admitted source text and packet/source hashes, clock and catalogue
identity. All answers, evidence and notes start empty. Generation never consults the
parser. Human evidence uses source offsets and exact quotes, so omitted machine
candidates do not restrict annotation. Labels distinguish unannotated, not stated,
ambiguous and supported; date and time are separate, as are event roles and
consultation audience/qualifications. Subject IDs use the existing pending-review
catalogue. No real-review attestations were fabricated.

Both original annotation files and the supplied adjudication are preserved byte for
byte and hash-bound. Even identical independent records need explicit adjudication.
The tool never picks consensus answers. Mechanical validation cannot authenticate
the claimed human independence, authorship, review or semantic correctness.

Scoring consumes existing saved result assertions, checks artifact integrity and
matching packet/clock/catalogue, and never reruns extraction. It accepts historical
engine IDs and reports them rather than silently regenerating predictions. It
does not treat an old fingerprint as currently verified extraction. The original
full saved-output `verify` still requires matching code and recomputation.

Wrong assertions are reported even with `needs_review` or a field's `unclear`
warning. Output distinguishes missing information, abstention, correct absence and
appropriate/inappropriate uncertainty. Exact wording is used, not semantic similarity.
Event list order is ignored for comparison. Qualification omissions are listed.

The only existing verification change factors byte-integrity checking into a shared
function; the Phase 1 parser, ledger, resolver and rendering rules are unchanged.

## Executed checks and evidence

Commands run from `C:\Users\Brage\Documents\horingsklar`:

```powershell
git status --short
git log -5 --oneline
git config user.name
git config user.email
git remote -v
git add -- .gitattributes .gitignore AGENTS.md README.md docs fixtures horingsklar requirements.txt scripts tests
git commit -m 'Checkpoint Phase 1 offline deterministic foundation'
& 'C:\Users\Brage\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m pip cache list tzdata
```

The online pip command failed; cache search found no wheel. The explicit fallback:

```powershell
$phaseBaseSite = 'C:\Users\Brage\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\Lib\site-packages'
Copy-Item -LiteralPath (Join-Path $phaseBaseSite 'tzdata') -Destination '.venv\Lib\site-packages\tzdata' -Recurse -ErrorAction Stop
Copy-Item -LiteralPath (Join-Path $phaseBaseSite 'tzdata-2026.5.dist-info') -Destination '.venv\Lib\site-packages\tzdata-2026.5.dist-info' -Recurse -ErrorAction Stop
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m pip install --no-index -r requirements.txt
& .\.venv\Scripts\python.exe scripts/check_phase1.py
```

Then, after implementation:

```powershell
& .\.venv\Scripts\python.exe scripts/make_annotation_fixtures.py
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe scripts/check_phase1.py
& .\.venv\Scripts\python.exe scripts/check_annotations.py
& .\.venv\Scripts\python.exe scripts/inspect_ledger.py
git diff --check
```

All expected test/demo outcomes passed. The final Phase 1 procedure ran **49 tests**
in **0.602 s**, exit 0, and normal/uncertainty verification passed. Tamper verification
failed with expected exit 1; pending real review, two sources and stop requests
returned expected exit 2. The annotation procedure ran 15 CLI commands, including
expected exit 1 for blank/incomplete records and successful comparison against the
actual saved Phase 1 checkpoint. These are software checks, not human evaluation.

[Post-change commands and raw logs](../evidence/annotation-workflow/README.md)
are versioned while their original run directories are retained. Three artificial
fixture groups cover disagreement, ambiguity and a missed audience. The missing-year
comparison retains a real limitation: deadline uncertainty is appropriate, but the
saved parser has insufficient time information and reports unnecessary uncertainty
where the artificial label says time was not stated. This is not hidden as a success.

## Ledger inspection and remaining boundaries

[Ledger inspection](ledger-readiness.md) found competing dates retained, including
conflicting and unassigned candidates, but cue-gated audience extraction misses the
synthetic alternative wording. Current resolver permissions prohibit different role
selections from the parser. These are concrete limits for future model integration;
they were not redesigned here and are not population-level coverage measurements.

Genuine human annotation, adjudication and evaluation remain **pending**. Two-source
processing, model integration, downloads, frozen comparison and frontend remain
unsupported/out of scope. Record validators check shapes, hashes and literal evidence,
not semantic correctness. Clock and catalogue bindings prevent accidental cross-case
scoring but are not signed authenticity evidence. This is not an OS sandbox.

Next smallest task toward useful local inference: define and test a versioned model
decision contract allowing alternative role proposals over permitted evidence,
without changing code-owned facts or weakening the deterministic baseline. Then
prepare a separately authorized bounded local-runtime smoke test with verified
assets, actual tokenizer limits and retained inference evidence. No inference claim
has been made in this task.
