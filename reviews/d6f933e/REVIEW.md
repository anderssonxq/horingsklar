# Independent review of Høringsklar v2

Reviewed on 5 November 2026. Source commit:
`d6f933e4d3a6efc10377896763b90f8c418bdaab`.

Uploaded ZIP SHA-256:
`785054a9fbd54bbe7524e009278c172ab449f229967660453e2567e3a129c8dc`.

## Decision

The v1 follow-up and the main v2 contract behavior are independently supported by
executed checks. Proceed toward the first bounded local model attempt, with two
narrow corrections at the beginning of that same implementation task:

1. Enforce the saved-artifact size limit before declaring a run successful.
2. Make the checkpoint procedure reproducible from the repository without loose
   diagnostic files in its parent directory.

The supplied next task implements those corrections and then, if the gates pass,
performs one real Qwen development generation. A rejected or unsuccessful model
response is an informative result to preserve, not a reason to keep retrying.

No new broad Norwegian-language repair phase is recommended by this review.

## What was executed

Environment: Linux 6.18.57 x86_64, Python 3.12.14, installed tzdata package 2026.5.
Unix zoneinfo may use the operating system database. No fresh dependency install
or Windows runtime/model execution was performed here.

| Check | Observed result |
| --- | --- |
| Delivered unit suite | 70 tests passed |
| Original Phase 1 acceptance | Passed |
| Annotation/historical acceptance | Passed |
| Original review probes | Required assertions passed |
| Exact v1 follow-up diagnostics | 10 semantic and 9 contract observations met the wrapper's explicit expectations |
| v2 CLI acceptance | All 26 run/verify commands passed |
| Final Windows v2 outputs | All 13 copied outputs fully verified on Linux |
| Focused temporal audit | 16 expected outcomes matched; one additional policy observation recorded; all 17 outputs replayed |
| Strict proposal audit | 3 valid controls accepted; 81 malformed/inconsistent cases rejected; six representative invalid wrapper attempts retained failure records |
| Historical v2 controls | Valid outputs scored; well-formed wrong assertions scored as wrong; malformed saved proposals/ledgers retained as invalid |
| Cross-version/context controls | Mixed versions retained as invalid; a valid prediction for a different reference clock rejected as a comparison-context mismatch |

These are synthetic development checks, not independent human labels or accuracy
estimates. The counts describe different procedures and should not be added into
a single performance sample size.

The documented `python scripts/check_checkpoints.py B` did **not** complete from
the clean export: its v1 group passed, then an external script was absent. The
two original supplied diagnostics and `scripts/check_v2.py` were subsequently
executed explicitly, and their required assertions passed. The failed wrapper
execution is retained rather than rewritten as a successful run.

## Finding V2-01 — successful output can exceed the replay limit

Priority: medium. This is an output-contract defect, not a linguistic judgment.

The new ledger has a 2,000,000-byte cap. The rendered card has no corresponding
write-side check. Escaping text such as ampersands and repeating paragraph context
can make the card much larger than its ledger.

A synthetic input containing the normal notice plus 60 lines of
`Syntetisk avgrensning: ` followed by 200 ampersands was admitted:

| Measurement | Observed |
| --- | --- |
| Source characters | 13,820, below the 20,000 limit |
| Packet bytes | 14,376 |
| Ledger bytes | 1,086,222, below the 2,000,000 limit |
| Card bytes | **4,411,008** |
| `run-v2` | Exit 0, `ready_for_review`, no failure code |
| Immediate `verify` | Exit 1, `artifact_too_large` |

The root reviewer independently reran this reproduction. Exact input, generated
files, process arguments, and results are in `contract-confirmation/`.

The correction should ensure that every artifact in a successful run fits the
reader's bound. Reject an oversized encoded output with a fixed retained failure
before reporting success, or reduce repeated rendering while preserving complete
exact evidence. Do not silently truncate evidence or increase read limits merely
to hide the inconsistency. Add a focused regression and a useful normal control.

## Finding V2-02 — checkpoint wrapper depends on files outside the repository

Priority: low for runtime behavior; material for reproducibility.

`scripts/check_checkpoints.py` constructs both diagnostic paths from `ROOT.parent`.
That happens to match the user's Documents layout. A repository export or another
developer's checkout does not contain those files. The clean Linux invocation
therefore stopped after the successful v1 group with the semantic subprocess
returning exit 2 for a missing script.

Store exact attributed copies of the two original diagnostics in a repository-owned
location and resolve them there. Keep original Documents files and historical
evidence unchanged. The unchanged scripts are included in
`supplied-v1-diagnostics/` so their bytes and provenance can be retained.

The final gate should run from a temporary export with no diagnostic files beside
it. This is a packaging correction, not a reason to reinterpret the original
observations or alter the diagnostic expected cases.

## Contract and temporal behavior confirmed

Missing or invalid dates preserve independently supported times; invalid times
preserve supported dates. Absent times stay absent. Same-date conflicts retain the
date, while distinct date candidates do not produce a misleading combined time.
The tested DST gaps/folds withhold derived instants while retaining literal
components. Explicit qualification still prevents a supplied proposal from
asserting a former deadline as the current deadline.

The supplied alternative interpretation genuinely differs from the deterministic
baseline while using the same ledger and factual resolver. This is a supplied
contract fixture, not a model result. Source-role interpretation remains a
linguistic judgment and `semantic_correctness_proven` remains false.

Historical scoring was checked with extraction and resolution entry points patched
to raise if called. Well-formed wrong assertions were preserved and scored as
wrong. Unsupported saved-proposal versions, altered source spans, wrong candidate
value types, and duplicate proposal keys produced retained invalid-output records
without ordinary scores. A different saved engine fingerprint remained eligible
for historical scoring, while full verification rejected it as intended.

## Two policy limits to keep visible

An uncertain publication component does not itself lower `ready_for_review` when
the principal fields and events are otherwise complete. The publication uncertainty
is still shown. Readiness therefore does not mean that every supplementary field
is certain.

The selected contract permits excluding an entire temporal candidate if either
component is actually invalid. Thus a proposal can exclude a second deadline with
a valid conflicting date but an invalid time. The valid date and exclusion remain
in the ledger/dispositions, but do not constrain the selected deadline. This is a
documented policy tradeoff, not a newly demonstrated implementation deviation.
The first model attempt should retain all dispositions for inspection. A stricter
component-conservation policy can be decided separately.

## Source and evidence preservation

The uploaded archive contains 1,712 files. Relative to d88d6c8, eight existing files
changed, no files were removed, and 1,244 files were added (1,211 are new evidence
files). All earlier evidence files, the catalogue, and the annotation implementation
are byte-identical to the earlier supplied snapshot. The complete comparison is
in `verification/archive-comparison.json`.

All 1,712 original uploaded files remained byte-identical after this review.
Fresh diagnostics were written only under new review run directories. This handoff
does not contain an edited application checkout.

The 13 final Windows artifacts passed integrity and full replay here. This supports
the final exported bytes; it does not independently establish the bytes in the
user's separate Windows working directory.

## Next task and remaining work

`CODEX_FIRST_QWEN_TASK.txt` authorizes a narrow implementation when the user sends
it to Codex: the two corrections, a separately identified local-model adapter,
and one small CPU inference. It preserves truthful method/call accounting and
existing v1/v2 historical behavior. Runtime sources and exact artifact pins are
in `RUNTIME_SOURCES.md`.

No model was downloaded or invoked in this review. No genuine human annotations,
catalogue review, source-provenance attestations, user-benefit evidence, or final
holdout results were created. The planned 7B comparison, GPU setup, broader
evaluation, user conversation, and genuine human labels remain later work.
