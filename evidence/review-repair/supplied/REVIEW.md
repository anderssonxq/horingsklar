# Høringsklar independent source review

Date: 5 November 2026. Reviewed archive commit: `23c7cdba4f5658d00c5319bdbea9cda46239722b`.

## Outcome

The application is a working offline development prototype. Its existing 49 unit tests and all nine Phase 1 CLI acceptance outcomes reproduced successfully in this review environment. Additional original synthetic cases expose semantic errors that the current tests do not catch. These cases are development/regression evidence, not independent human gold, a frozen experiment, a user study, or model performance results.

No application source, existing fixture, human annotation or archived evidence file was modified. No model was run or downloaded. Air Brief was not accessed.

## What was executed

Review environment: Linux, Python 3.12.14, tzdata 2026.5 available. This is a fresh execution of the uploaded source in this environment, not a new test on the students' Windows PC or hardware.

| Check | Observed result |
|---|---|
| `python3 -m unittest discover -s tests -v` | 49 tests passed |
| `python3 scripts/check_phase1.py` | All nine expected CLI outcomes passed, including tampering, uncertainty and intentional rejection |
| `python3 scripts/check_annotations.py` | First 14 expected CLI outcomes passed; the 15th, historical prediction lookup, failed on Linux |
| Historical comparison with the actual archived run directory | Succeeded without rerunning extraction or changing application code |
| `python3 scripts/inspect_ledger.py` | Reproduced the documented alternative-role rejection |
| Included `reproduce_findings.py` | Reproduced ten defect observations in seven issue groups, plus the intentional model-interface limitation |
| Archived original Phase 1 prediction | Byte integrity passed; current-code full verification correctly refused with `engine_version_changed` |
| Archived annotation-phase prediction | Byte integrity and full current-code recomputation passed |

The independent online Windows dependency installation remains unverified. This review does not turn the recorded copied-package workaround into a successful downloaded installation.

## R1 — Negated and former deadlines can be asserted as current deadlines

Priority: high, because this affects a critical field.

Locations: `horingsklar/evidence.py`, `build_ledger()` (especially the qualifier-prefix construction at line 96 and check at line 105); `horingsklar/resolve.py`, `scalar()`.

The qualifier check sees only the span from the selected cue to the date. It misses negation before the cue and qualification after the date.

Synthetic examples replacing the normal deadline clause:

- `Det er ikke høringsfrist 20. november 2026 kl. 14.00.` followed by `Fristen blir kunngjort senere.`
- `Høringsfrist: 20. november 2026 kl. 14.00 er ikke lenger gyldig.` followed by `Fristen blir kunngjort senere.`
- `Tidligere høringsfrist: 20. november 2026 kl. 14.00.` followed by `Ny frist: 27. november 2026 kl. 14.00.`

Observed: the first two assert 20 November at 14:00 as known, mark the card `ready_for_review`, and pass saved-output verification. The third retains the former deadline as known and adds only a card-level warning about an unassigned date.

Required behavior: do not assert an explicitly negated, invalid or former date as the current deadline. Conservative withholding/uncertainty is acceptable while full amendment interpretation is unsupported. Preserve positive controls, including a valid deadline near an unrelated negative statement; do not fix this by rejecting any notice containing “ikke”.

## R2 — Meeting-only participation can become the consultation audience

Priority: high, because a genuine source clause receives the wrong role.

Locations: `horingsklar/evidence.py`, `CONSULT_AUDIENCE`, `EVENT_AUDIENCE` and the audience block in `build_ledger()`.

Synthetic example replacing both audience lines:

> Kun deltakere på folkemøtet inviteres til å gi uttalelse under møtet.

Observed: this is reported as a known consultation audience, with `ready_for_review` and a passing saved-output verifier. The source restricts participation during the meeting; it does not establish the consultation respondent audience.

Required behavior: interpret the invitation in its event/consultation context. Preserve it as event information or mark the relationship unresolved. Add a real consultation-invitation positive control so coverage is not reduced indiscriminately.

## R3 — An “also see” reference becomes the current consultation reference

Priority: high for the field's trustworthiness, though the example is deliberately small.

Locations: `horingsklar/evidence.py`, `REFERENCE` and reference extraction; `horingsklar/interpret.py`, reference selection.

Synthetic change: replace `Saksnummer: 2026/123.` with `Se også sak 2025/456.`.

Observed: `case_reference` is known as `2025/456`; the card is `ready_for_review`; saved verification passes.

Required behavior: distinguish the current consultation's identifier from a cross-reference, or withhold a current-case identifier where that relationship is unsupported. A date/reference string's presence alone does not establish its role.

## R4 — Uncertainty about the year discards an explicitly stated time

Priority: medium; an information-preservation and result-contract issue.

Locations: `horingsklar/resolve.py`, `scalar()` at line 66; `horingsklar/scoring.py`, `projected()` at line 20.

Synthetic source:

> Høringsfrist: 20. november kl. 14.00.

Observed: missing year causes the complete deadline value to become null, so the explicitly stated 14:00 disappears from the structured result. Scoring against explicitly artificial development labels correctly reports an abstention on the supported time. In the existing no-time fixture, the same coupling unnecessarily treats an unstated time as ambiguous.

Required behavior: represent date and time independently in the next versioned result contract. Preserve 14:00 while leaving the year/date unresolved and calculating no invented deadline instant. Preserve “time not stated” separately from “time ambiguous”. Do not make the scorer reread source text to reconstruct values omitted by the prediction.

## R5 — Historical scoring accepts unsupported/malformed result contracts

Priority: medium; important before adding another producer/model adapter.

Locations: `horingsklar/scoring.py`, `projected()` and `compare_prediction()`.

Using artificial copies of a normal saved prediction, with internally consistent artifact hashes:

1. Set `result.schema_version = 999`.
2. In a separate copy, set `year_stated` and `time_stated` to strings and `problem` to a dictionary.

Observed: historical comparison processes both and produces six `correct_value` field outcomes. The factual strings in those copies were deliberately left correct. Full current-code verification rejects both with `result_recomputation_mismatch`.

This is not a cryptographic tamper bypass, nor evidence that the current pipeline emitted these malformed results. The comparator is missing an independent, complete versioned prediction-contract check.

Required behavior: reject unsupported versions and malformed field types before ordinary semantic comparison. Validate historical contracts without rerunning extraction or requiring the current engine fingerprint. Distinguish invalid output from a valid but wrong answer, and retain invalid attempts in the denominator when the full experiment harness is implemented. A hash-consistent bundle does not by itself establish schema validity.

## R6 — Source-length validation measures stripped text

Priority: medium; a concrete declared-bound enforcement defect.

Location: `horingsklar/admission.py`, `bounded_string()` at line 23, used for the source at line 77.

The function uses `len(value.strip())` for its maximum. A normal synthetic packet with 20,001 leading LF characters has 20,381 source code points but is admitted, rendered as `ready_for_review`, and verified. Its canonical JSON is 40,871 bytes, still below the separate 65,536-byte packet bound.

Required behavior: check nonblank content separately from the original string length, for example `bool(value.strip()) and len(value) <= maximum`. Review every call site, since the helper also bounds metadata and annotation text. Preserve exact text and hashes; do not silently trim the source. This is not an unbounded-memory finding: the packet-byte bound still applies.

## R7 — Historical acceptance lookup is Windows-path dependent

Priority: medium for reproduction; localized to the acceptance helper.

Location: `scripts/check_annotations.py`, historical-run lookup at lines 49–51.

The archived `normal_run` is an absolute Windows path. `Path(saved_path).name` on Linux retains the backslashes and therefore returns the entire string rather than its final run ID. The helper constructs a nonexistent archived path and fails its last check.

Required behavior: use a portable stored run identity/relative location, with explicit legacy Windows-path handling where needed. Do not rewrite the archived evidence to make it appear native to the new machine. Supplying the actual archived directory to the existing comparison command succeeded during this review, isolating the failure to path lookup.

## Intended integration boundary: a model cannot yet disagree with the parser

This is documented Phase 1 behavior, not an undisclosed defect. Locations: `resolve()` reconstructs `interpret(ledger)` and requires exact selected-set equality at line 47; `verify()` also recomputes the parser decision at line 47.

Synthetic source:

> Skriftlige høringssvar må være kommunen i hende innen 20. november 2026 kl. 14.00.

The date survives in the ledger with a valid factual value but an `unassigned` role. An artificial proposal selecting that existing date as the deadline is rejected as `inconsistent_or_omitted_selection`. No real inference was involved.

Before model integration, separate evidence validity and factual resolution from parser role suggestions and interpretation proposals. Preserve a fixed baseline version for each actual comparison. Do not simply delete the equality check: candidate types, value validity, missing-year handling, duplicate/cardinality rules, source identity and explicit uncertainty still need enforcement. The ledger also needs bounded neutral spans where its current audience cues omit valid wording.

The eventual parser/model comparison should use the same admitted inputs, available evidence and substantive factual verifier. Any parser-only consistency check should be distinguished from checks applied to model proposals. Current and historical contracts should be versioned explicitly.

## What is already sound

- Exact evidence spans and source hashes are retained.
- Competing and unassigned date candidates survive.
- Missing years are not invented, and absent times do not default to midnight.
- Unsupported IDs, altered ledgers and changed rendered output are rejected by full verification.
- Blank annotation templates do not call the parser or prefill answers.
- Human evidence can identify spans missing from the machine ledger.
- Independent records are preserved and bound to source, clock and catalogue identity.
- Explicit supplied adjudication is required even when reviewers agree.
- Artificial records are not represented as genuine human labels.
- Wrong asserted values are not automatically forgiven by review warnings.
- Historical byte-integrity checks remain separate from current-code recomputation.
- Stop behavior and the absence of OS sandbox/authentication guarantees are described honestly.

## Recommended next sequence

1. Preserve the reviewed snapshot and this development evidence.
2. Repair R1–R3 and R5–R7 with focused regression cases and positive controls. This is the next bounded Codex task in `CODEX_NEXT_TASK.txt`.
3. Design and test the versioned interpretation/result contract, including R4's independent date/time states and the meaningful alternative-role proposal above. Preserve the baseline and historical verification rules.
4. Run a genuine bounded local Qwen development example promptly after the contract works. Human source review and independent annotation can proceed in parallel.

Do not expand this into an indefinitely growing parser-hardening project. These are concrete reviewed defects and a necessary integration boundary, not a demand for perfect semantic understanding before the first local model test.

## Using this review bundle

Extract the bundle outside the application source package. From any directory:

```text
python /path/to/reproduce_findings.py --project /path/to/horingsklar
```

On Windows, use the project's configured Python executable and Windows paths. The script creates a new `runs/review-probes-*` directory, leaves application source and historical evidence unchanged, and records `review_observations.json`. It is a diagnostic for the reviewed v1 interfaces; deliberate contract changes may require updating it. “Defect observed” describes the original reviewed snapshot, not a final research result.

Contents:
- This review.
- A ready-to-paste next Codex task.
- The executed reproduction script.
- Actual review observations and command output.
- Original synthetic review packets and generated probe evidence.
- A source-snapshot manifest.

All complete annotations used by the reproduction script come from the project's explicitly artificial development fixtures. This review contains no independent human annotation, real consultation intake, model inference or user-benefit claim.

