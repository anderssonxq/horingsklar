# Task 001: one real request completed; rejection retained

Final continuation: live backend checkpoint
`ab113fec974883569469d547c57db1c7e75bfa7e`; original single request reserved,
sent and completed once. Exit2, `unexpected_prompt_cache_reuse`, no accepted
card or replay. Raw response/usage and durable consumed-budget record are retained
under `evidence/task001/real-attempt/` and original runs/state locations. No retry,
reset, response repair or validation change was performed. See docs/STATUS.md and
docs/TASK001.md for exact counts/timings, field-semantics limitations and evidence.
The original Task001 generation budget is exhausted. Earlier records below are
historical; the immutable task/specification remains unchanged.

Execution update, 11 November 2026: the separate launch instruction authorized
both checkpoints. Checkpoint 1 is committed as `200e48344ae8d5c2c94a5f483625702c7511dc9c`.
Checkpoint 2 has safe local/mock preparation but stops on absent pinned assets
and restricted command networking. No real request was reserved or sent. Actual
state, evidence, commands and remaining prerequisites: `docs/STATUS.md` and
`docs/TASK001.md`. The complete specification below and immutable original remain
binding. The following import-era authorization statements describe migration.

This repository-owned copy preserves the complete original task below.
Reading/importing it during migration does not authorize execution. Both checkpoints
require a separate explicit user instruction after migration. No attempt is
reserved or sent by this import. Inspect preserved attempt records before any
future task; a missing/uncertain record never resets a budget.

Original: `reviews/d6f933e/CODEX_FIRST_QWEN_TASK.txt` (immutable bytes).
Original review, runtime pins, sources, receipts and diagnostics are all under
`reviews/d6f933e/`; interpret their relative references against that directory.
Path adaptations below point to those repository-owned originals. All original
asset pins, hashes, budgets, validation requirements and stop conditions remain.

Authorization adaptation: when this development task is separately requested,
normal private branch pushes and ordinary open PR updates are permitted only to
https://github.com/anderssonxq/projectinwork. Keep GitHub Free, visibility private,
auto-merge off and PR unmerged. No Actions, Codespaces, paid features or automatic
AI reviews. This replaces the original blanket no-push restriction only for that
destination. It adds no generation permission during migration. The first checkpoint
is V2-01 plus V2-02 readiness; the second is the one bounded Qwen attempt, only if
its original prerequisites and preserved single-request budget permit it.

Adaptations: REVIEW path, original-diagnostics path, runtime-reference paths, and
the private-push/ordinary-PR exception just stated. No other task content is removed.

---

Continue Høringsklar in C:\Users\Brage\Documents\horingsklar.

Read AGENTS.md, the current commit/status/diff, and reviews/d6f933e/REVIEW.md.
Reviewed snapshot: d6f933e4d3a6efc10377896763b90f8c418bdaab. Preserve later work;
do not reset to the snapshot. Work on a task branch and use the existing Git identity.

This is an IMPLEMENTATION task with two local checkpoints. Complete checkpoint 1,
then checkpoint 2 if its prerequisites pass. Stop after one real generation attempt
or a concrete setup/budget failure. Do not stop merely after proposing a design.

AUTHORIZED SCOPE

This instruction authorizes the isolated download/use of the one pinned Qwen
0.5B Q4_K_M weight file and the pinned portable CPU runtime described below, plus
their small metadata/licence files, for ONE nonpersonal synthetic development
attempt. Record this narrow opt-in exception to the older Phase 1 no-model rule.
Default v1/v2 offline behavior and the other project constraints remain in force.

No 7B weights, GPU/driver setup, global installers, cloud inference, crawling,
frontend, agent board, final holdout evaluation, public publication, main-branch merge, exam/release tags,
or Air Brief changes are part of this task. Downloaded binaries/weights stay in
ignored local asset folders; commit provenance and code, not the assets.

CHECKPOINT 1 — TWO SMALL READINESS CORRECTIONS

1. Fix V2-01: run-v2 must not declare success for an artifact larger than the
   verifier's 2,000,000-byte read bound. The supplied reproduction produces a
   4,411,008-byte escaped card from an admitted 13,820-character source while
   its ledger is only 1,086,222 bytes. Enforce encoded byte limits before reporting
   success, with a fixed retained failure code, or bound duplicate rendering while
   keeping complete evidence available. Preserve raw rejected input restrictions.
   Never silently truncate evidence or weaken the reader's limit. Cover all
   successful persisted artifacts and add a regression plus a small positive control.

2. Fix V2-02: scripts/check_checkpoints.py currently reads the two original
   diagnostics from ROOT.parent. Keep attributed, byte-preserved copies in a new
   repository-owned location and resolve paths there. Exact copies are in reviews/d6f933e/supplied-v1-diagnostics directory. Preserve their original content,
   existing Documents files, historical evidence, and explicit outcome assertions.
   Confirm the checkpoint command works from a temporary clean export that has no
   diagnostic scripts in its parent directory. Do not hide missing prerequisites
   by silently skipping those checks.

Run the existing relevant gates and new focused regressions, save actual logs,
and make a local checkpoint. The supplied observation scripts are development
diagnostics, not automatically updated acceptance tests for new behavior.

CHECKPOINT 2 — ONE ACTUAL LOCAL QWEN DEVELOPMENT ATTEMPT

Goal: establish whether the real small model can produce a proposal that the code
accepts, and preserve an honest result either way. This is not a model-accuracy
experiment or the final comparison. Do not require the model to beat the baseline.

A. Pin assets and inspect the host

Read reviews/d6f933e/RUNTIME_SOURCES.md and reviews/d6f933e/RUNTIME_PINS.json. Use:
- Official repository: Qwen/Qwen2.5-0.5B-Instruct-GGUF.
- Repository revision: 9217f5db79a29953eb74d5343926648285ec7e67.
- File: qwen2.5-0.5b-instruct-q4_k_m.gguf (about 491 MB).
- Expected SHA-256:
  74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db.
- Runtime: official ggml-org/llama.cpp b12110 Windows CPU x64 portable archive,
  llama-b12110-bin-win-cpu-x64.zip.
- Runtime source commit: cd959bae99ff4bed22bef2604f45241c09bbb8c8.
- Expected archive SHA-256:
  98901e327c252875accaf2d1bf364e10e868843b0b63468baad1aa945cdc5da2.

Reuse an existing byte-identical local asset if available. Otherwise download only
the named artifacts and small required metadata/licences from the official sources.
Check download hashes before execution/loading; record final URLs, revision, file
size, licences, runtime --version, executable hashes, OS/CPU/RAM, and free disk.
Use explicit local model paths; do not use a moving auto-download model alias.
If a pin is unavailable or a hash mismatches, stop with a retained setup failure
instead of silently choosing a different model/build. Do not install drivers,
change system settings, or resolve incompatibility with a large source build.

Use CPU only for this proof of life, one slot and at most eight CPU threads.
Inspect the pinned executable's --help and matching documentation for supported
flags. A short-lived llama-server bound only to 127.0.0.1 is preferred for exact
tokenization and structured responses. Keep it private to this task and always
terminate the process tree you started when the attempt finishes or stops.
Disable startup warmup and prompt-cache reuse with supported settings.
No persistent service, browser session, external inference, or web UI is needed.

B. Add a small, explicit model adapter and honest provenance

Keep existing deterministic-v2-1 and supplied-synthetic-v2 semantics and zero-call
behavior unchanged. Introduce an explicitly identified local-model development
method/attempt schema. Version any changed structure/meaning and retain dispatch
for old saved artifacts. Document the chosen small extension before implementing
it in this task; do not rebuild the temporal contract or change catalogue contents.

A real model completion must never be relabelled supplied-synthetic-v2 or shown
as zero calls. Record attempted/completed generation requests separately if needed;
an ambiguous timeout after sending consumes this task's attempt budget. Verification
must distinguish the one historical generation from zero new replay calls.

The model may choose only admitted evidence IDs, temporal dispositions, and allowed
role/category identifiers. Code may supply constant version/method/binding fields
in an explicit adapter; retain the original model payload and adapter mapping.
Code must not fill omitted interpretive decisions or repair a model's invalid IDs,
roles, exclusions, duplicate keys, or invented values. Keep the existing factual
validator/resolver shared with the deterministic method. Do not force model choices
to equal parser hints and do not weaken validation to make the attempt succeed.

If the model proposal is accepted, render through the shared code and support saved
proposal replay with no fresh inference. Retain original response/proposal hashes
and a portable binding to the model-attempt evidence. If it is rejected, retain
the attempt, fixed verdict, and available usage without creating an ordinary scored
prediction or a fabricated successful card. Preserve well-formed wrong assertions
for later comparison rather than rewriting them to agree with the parser.

C. Freeze this one development input and its prompt before generation

Use fixtures/v2/alternative.json and the reference clock
2026-11-05T12:00:00+01:00. Save its hash, the exact ledger, prompt messages, output
schema, chat template, tokenizer configuration, and code/config fingerprints.
Do not alter the fixture or its source to make the model's answer look better.

Give the model all ledger candidates and their exact context, qualifications,
component states, and permitted choices. A lossless compact prompt view may avoid
repeating identical contexts, but must preserve all candidates and a documented
mapping to the saved full ledger. Treat source text as data. Do not include the
answer fixture, human annotations, adjudications, or a baseline decision as the
model's answer key. Catalogue choices come from the fixed code catalogue.

Use a strict bounded JSON schema for ASCII IDs/roles/categories and explicit nulls.
Build its fields and instructions from the actual proposal validator. Require
temporal, audience, event_audience, case_reference, and subject, with their existing
cardinality. Every temporal candidate must receive exactly one disposition. Explain
when unresolved/excluded is permitted and the required reason/null values. Code may
inject only the documented constant envelope fields.
Grammar guidance may constrain shape and permitted identifiers; it must not encode
the desired semantic answer. Explain the output format in the prompt too; the
runtime does not automatically teach the model the decoding schema. Independently
validate the generated JSON afterward.
Record schema-constrained decoding as part of the method. No tools or free-text
generated factual values are needed for this attempt.

D. Enforce and measure limits in the driver

One logical development attempt across interruptions/resumes, with at most ONE
completion request. Persist an exclusive attempt record before sending. A resumed
task must inspect that record and not start another generation after an uncertain
or completed request. Unit tests and dry setup checks must use mocks and must not
consume hidden real generations. Do not run a separate "hello" generation.

Configuration for the attempt:
- Context: 8,192 tokens, one slot, context shifting/truncation disabled.
- Actual fully templated prompt: at most 6,144 tokens.
- Maximum generation budget: 2,048 tokens; prompt plus generation at most 8,192.
- Seed 42; temperature 0.2. Save the complete resolved sampling settings.
- Model startup deadline: 120 seconds. Generation wall-clock deadline: 600 seconds.
- Respect STOP/HORINGSKLAR_STOP between stages and while waiting; cancel promptly
  and terminate only the runtime process tree owned by this attempt.

Use the loaded model's real tokenizer on the fully formatted chat prompt, including
control/special tokens and the assistant generation prefix. Do not estimate tokens
from characters. Non-generating template/tokenization requests are permitted. Prefer
sending the exact counted token IDs to the single completion request. Verify actual
prompt accounting, special-token behavior, slot context, and all supported options
against the pinned runtime before generation. Do not silently drop source content
to fit the budget: stop with a recorded budget failure if it does not fit.

Retain runtime-reported prompt/generation token counts, generated token IDs when
available, stop reason, truncation flag, raw response and elapsed time. A token-limit
stop, context truncation, exceeded budget, partial JSON, schema failure, or timeout
must be an explicitly retained unsuccessful attempt. Runtime n_predict has a
documented multibyte caveat: keep this schema's payload ASCII and verify observed
counts; do not claim a cap was met based on configuration alone. Use an external
wall-clock controller rather than relying solely on a runtime timeout flag.

For this single-model development attempt, measure the actual selected tokenizer.
The planned two-model/common-input token-budget freeze remains later work.

E. Test without extra real model calls, then execute once

Before the real request, run focused mock-based tests for attempt-budget reservation,
no automatic retry, stop/timeout cleanup, strict response handling, token-budget
rejection, truthful call accounting, and offline replay. Verify the new method does
not break existing v1/v2 gates and historical scoring or change blank human templates.
Use one read-only reviewer if available for these boundaries before generation,
with at most one focused correction pass.

Then execute the one actual request. A valid proposal, a rejected proposal, an
unsuccessful generation, or a clearly recorded setup blocker is a reportable result.
Do not fix the prompt/grammar and retry after seeing the response. Do not fall back
to the supplied answer fixture, another model, GPU backend, seed, or cloud service.

Save the admitted synthetic input and generated response in bounded evidence
artifacts, not raw terminal dumps. Never execute source text or model output.
Record asset loading, generation, validation and replay separately. Keep external
downloads separate from local-only inference and from genuine project source data.

Finish with a local checkpoint and a concise report containing:
- Both checkpoint commits and any later changes preserved at the start.
- Actual commands, environment, asset pins/hashes, tests and evidence paths.
- Whether a request was sent/completed, actual counts/timing/stop reason, and verdict.
- If accepted: derived card/proposal and saved replay result with zero new calls.
- If unsuccessful: the exact retained failure category and what remains to fix.
- An explicit statement that this is one synthetic development observation, not
  model accuracy, human evaluation, a held-out result, or a speed comparison.

Do not create a success claim to satisfy the task. Stop after preserving this one
attempt and report. Do not automatically proceed into the 7B or multi-seed study.
