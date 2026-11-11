# Phase 1 implementation status — 5 November 2026

Historical Phase 1 delivery record. Subsequent checkpoint commits, fresh-venv
reproduction and annotation support are recorded in [annotation-status.md](annotation-status.md).

This project was created from scratch at `C:\Users\Brage\Documents\horingsklar`.
The supplied project summary informed the design and the supplied five-page course
assignment informed the formal requirements. Neither supplied historical execution
claims nor Air Brief results are evidence for this implementation. Air Brief was
not cloned, inspected as code, imported, modified or tagged.

## Implemented

- Offline CLI with exact one-source JSON admission, source hashes, bounded input,
  explicit provenance and real-input human review requirements.
- Stable candidate IDs, exact source/context spans, deterministic interpretation,
  candidate validation and independent mechanical recomputation from saved input.
- Norwegian review cards, JSON results, source identity, clock and processing
  evidence. New directory per run; failure codes without rejected raw input.
- Separate deadline, event, publication and audience roles; missing/ambiguous
  values; negative-audience protection; provisional ten-category subject catalogue.
- Explicit reference clock, Europe/Oslo policy, date-only handling and DST ambiguity.
- Stop controls before admission and between stages, plus saved verifier checks.
- 12 original synthetic development fixtures and 35 development test methods.
- README, durable AGENTS constraints, Git exclusions and LF text conventions.
- Local Git repository initialized on `main`; no remote, commit or tag created.

## Observed execution

Environment: Windows, Python **3.12.14**, installed **tzdata 2026.5**. Python was not
on PATH; the existing managed runtime was used. No package installation or model
download was required. No relevant check was blocked by the environment.

Final full acceptance execution:

```powershell
Set-Location C:\Users\Brage\Documents\horingsklar
& 'C:\Users\Brage\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts/check_phase1.py
```

Observed exit: **0**. The script launched nine actual subprocess commands, with
their full exact argv, environment overrides and exit codes in
[commands.json](../runs/phase1-20261105T150129061124Z/commands.json).
The primary commands were `-m unittest discover -s tests -v`,
`-m horingsklar run ... --clock 2026-11-05T12:00:00+01:00 --out ...`, and
`-m horingsklar verify ...`; the JSON record preserves every actual path/argument.

Observed outcomes:

- Development suite: **35 tests passed**, reported duration **0.345 s**, exit 0.
- Normal synthetic CLI run: `ready_for_review`, exit 0.
- Normal saved-output verification: `verified: true`, zero model calls, exit 0.
- Altered card copy: `artifact_digest_mismatch`, verifier exit **1 as required**.
- Missing-year run: `needs_review`, null deadline and unknown calendar, exit 0;
  saved-output verification also passed.
- Pending-real-review policy probe: `human_review_incomplete`, exit **2**.
- Two-source packet: `exactly_one_source_supported`, exit **2**.
- `HORINGSKLAR_STOP=1`: `stop_requested`, exit **2**; stopped before input admission.

[Raw test log](../runs/phase1-20261105T150129061124Z/tests.stderr.txt) and
[acceptance summary](../runs/phase1-20261105T150129061124Z/summary.json) are retained.
This is an agent-authored development run, not a frozen comparison, independent
human evaluation or semantic accuracy estimate. Test execution time is not a
user time-saving measurement or model benchmark.

The inspected normal Norwegian card reports **20 November 2026 at 14:00** as the
response deadline, **10 November at 18:00** as a separate meeting, publication on
**2 November**, the explicit municipal/organisation audience with its qualification,
case **2026/123**, and provisional **Kultur og bibliotek**. The card is visibly
labelled synthetic and draft-only and includes exact passages and evidence links.
Inspection was of generated Markdown content; no browser screenshot is claimed.

- [Normal card](../runs/phase1-20261105T150129061124Z/normal/20261105T150130810394Z-4e5bbe2a/card.md)
- [Evidence ledger](../runs/phase1-20261105T150129061124Z/normal/20261105T150130810394Z-4e5bbe2a/ledger.json)
- [Structured result](../runs/phase1-20261105T150129061124Z/normal/20261105T150130810394Z-4e5bbe2a/result.json)
- [Missing-year card](../runs/phase1-20261105T150129061124Z/missing-year/20261105T150132454567Z-ed11aedb/card.md)

Final engine SHA-256:
`68543bfe1dc76812c438f707ecc7b807970c436c2142f0c5cf601f36f102a8a9`.
Earlier run directories remain intact. After code changes their verifier reports
an engine mismatch; use the final run above for the delivered source version.

## Actual development defects and corrections

The first test invocation failed during import because the renderer contained an
unclosed bracket. This was corrected. The next suite attempted 30 tests and reported
3 failures and 22 errors, primarily because a broad phone-number regex also matched
the required ISO provenance date. The phone patterns were narrowed to explicit
groupings; the normal path and all then-current 30 tests passed. This was a real
admission false positive, not a parser success hidden by abstention.

Further code inspection identified that the broad clause “Høringen gjelder …”
could describe a subject rather than an audience. That cue was removed and a
regression asserts that the subject can be known while the audience remains
unspecified. Additional checks cover wrapped qualifications, altered ledger facts,
photo-credit cues and unsupported time precision. The final full acceptance run
above includes these corrections. These records are development evidence, not a
completed course two-class live-model stress study.

## Unsupported or unverified

Two-source interpretation, amendment precedence, models, model downloads,
tokenization/cap calibration, frozen comparison, frontend and database are absent
by scope. Arbitrary Norwegian prose and implicit dates/audiences are not reliably
understood. Real-source admission gates exist, but **no actual real excerpt has
been cleared or run**. No completed reviews, rights decisions, lecturer confirmation,
interviews, independent labels, meetings, model measurements or benefit evidence
have been fabricated. Human catalogue review is pending.

Mechanical recomputation does not establish semantic truth or source authenticity;
manifests are not signed. Automated privacy checks are only a limited backstop.
OS isolation, hard realtime stop latency, fresh Python installation, Python 3.11
execution and other operating systems were not tested. The documented venv install
is a reproduction instruction, not an observed result.

## Formal assignment still outstanding

The assignment calls for an evaluation harness on a fixed, meaningful test set,
quantitative and qualitative analysis, two selected stress-test classes with causal
analysis and repairs/regression, documented safe operation, a mandatory live demo,
and an English 7–8-page NeurIPS-preprint white paper. Required appendices include
genuine prompt/evaluation evidence and at least eight genuine meeting reports.
The paper must describe the system as built and explain the domain pivot.

The official brief states 3 December 2026 at 11:59 AM via Wiseflow and a public
repository with the submitted commit tagged `exam`. Portal timezone and the actual
demo appointment remain outside this implementation's verification. The user
requested private development: no public repository or exam tag was created.
Phase 1 does not claim completion of these final-exam obligations.

## Next smallest implementation task

Add a **development annotation and discrepancy command** that accepts actual human
field/role judgements against the existing candidate IDs and reports disagreements
with this parser. Keep annotation records empty/pending until supplied by humans.
Review the catalogue and a few nonpersonal examples with that command before
expanding semantics or integrating either proposed Qwen model. This gives the next
phase an explicit check on semantic errors that recomputation cannot detect.
