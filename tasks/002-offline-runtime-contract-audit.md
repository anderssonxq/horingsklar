# Task 002: offline runtime-response correction and saved-response audit

Authorized scope: offline code, tests, source audit and documentation only. Work
on `bootstrap/github-workflow`, preserving Task001's consumed single-request budget.
No qwen-live execution, runtime process, model/tokenizer loading, tokenization,
preflight, generation, model assets, replacement response or attempt reset.
Harmless artificial HTTP/process tests and existing offline gates are allowed.

Starting clean commit: `4c578e228856780deb085927a8325b1ac36e9180`, verified on
existing private PR #1. No later work or unfinished Git operation was found.
Preserve the entire original run, committed Task001 evidence/manifests/verdict,
and `task-state/task001/attempt.json` byte-for-byte. Original response SHA256:
`66401209b8e49771c1d16ccd1369b0922570d4854e1f08e545b7140e3fe631a8`.

Audit official llama.cpp source commit
`cd959bae99ff4bed22bef2604f45241c09bbb8c8`: server-context.cpp,
server-task.cpp and server-common.cpp. Read-only source retrieval through the
GitHub connector is for code inspection, not runtime/model access. Retain exact
source copies and Git blob identities for reproducible offline review.

Implement separate **native-response contract v3** and a versioned **OFFLINE
reassessment v1**. Preserve the legacy Task001 response predicate and v1/v2,
mock, historical scoring/replay behavior. The new contract reads frozen saved
request, tokens, slot and properties evidence; it never inserts fields into a
response, changes payload choices or launches a runtime. Original engine identity
is historical provenance, not required to equal the correcting engine.

Mappings to correct: tokens_cached is final slot token history, timings.cache_n
is actual prompt reuse, timings.prompt_n is processed prompt count. Require
cache_n=0 and exact prompt accounting. Native generation_settings has no n_ctx;
require context through frozen slots/properties and matching request/response
slot IDs. Keep strict JSON, types (including rejecting booleans), bounds,
sampling, stop/truncation and token-list consistency checks.

Verify all saved manifests/bounds/frozen bindings before validation. Evaluate
the unchanged response with v3, then invoke the unchanged strict proposal adapter.
Determine duplicate/missing temporal IDs from the actual response and ledger,
never by substituting the expected answer. Do not repair or render a successful
card. Preserve the original unexpected_prompt_cache_reuse verdict and write the
new offline verdict separately with original commit/hash links and zero new calls.

Add focused positive and negative tests for native shape, temporal coverage,
cache reuse, missing/malformed/boolean/inconsistent counts and context, altered
response/context/frozen bindings and preserved consumed-budget evidence. Run
the existing relevant offline/mock gates and retain actual commands/exit logs.
Commit work and report full SHA, both verdicts, preservation, budget, evidence,
tests and Git status. PR updates describe verified pushed commits only; no Git
network retry through the known restricted shell route. Leave PR private/open/
unmerged, auto-merge off. No paid features, Actions, publication, tags, Air Brief
changes or further task. Current execution/results: docs/TASK002.md.

Completed result: corrected native runtime accounting/context accepts the original
saved shape; the unchanged strict adapter raises `v2_temporal_coverage`. The
original `unexpected_prompt_cache_reuse` verdict, every original byte and the
consumed budget are preserved. Zero new model calls/reservations/requests; no
runtime or tokenizer launch/load. No accepted card, prediction or score.

Executed checks: 12 focused regressions, offline CLI audit and tamper rejection;
123-test checkpoint B with both acceptance procedures and historical v1/v2 gates;
the same gate in a clean export. All passed. Final preservation: all 67 original
file sizes/hashes match. Versioned evidence/reassessment: `evidence/task002/`.
Exact commands/exit logs and remaining scope limits: `docs/TASK002.md`.
