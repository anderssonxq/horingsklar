# Task002: OFFLINE native runtime contract and saved-response reassessment

Task001's original verdict remains `unexpected_prompt_cache_reuse`. Under the
separate corrected native contract, its recorded runtime accounting/context is
accepted, then its unchanged content fails the existing strict proposal adapter
with **v2_temporal_coverage**. No card or accepted prediction is created. Task001
reserved/sent/completed one request; its budget remains consumed. Task002 makes
zero new model calls, reservations or requests.

Scope: offline implementation, source inspection, saved-byte validation, tests
and documentation. No qwen-live command, server launch, model/tokenizer load,
runtime tokenization, preflight or generation was performed. The only source
retrieval was read-only GitHub connector access to the three pinned C++ files;
their upstream Git blob identities were verified locally. No shell network probe
or policy/permission/TLS/proxy/ownership change occurred.

## Implementation-backed source audit

All source references below are official ggml-org/llama.cpp at
`cd959bae99ff4bed22bef2604f45241c09bbb8c8` (b12110). Exact copies, SHA256/Git
blob identities, attribution and MIT licence are in `diagnostics/llama-b12110/`.
The pinned server README was reused from previously verified small metadata;
no model/tokenizer files or executables were opened by this audit.

- [server-context.cpp, final response](https://github.com/ggml-org/llama.cpp/blob/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/server-context.cpp#L2403):
  `n_tokens_cached` is assigned `slot.prompt.n_tokens()` at line2432.
  `n_prompt_tokens_cache` separately receives `slot.stats.n_prompt_cached`.
- [server-task.cpp, native serialization](https://github.com/ggml-org/llama.cpp/blob/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/server-task.cpp#L332):
  tokens_cached serializes n_tokens_cached; tokens_evaluated is the original
  task prompt count, tokens_predicted is n_decoded; id_slot is the actual slot ID.
  generation_settings serializes task_params::to_json(), whose explicit member
  list at lines30–152 contains no n_ctx. The response must not be edited to add it.
- [server-common.cpp, timing serialization](https://github.com/ggml-org/llama.cpp/blob/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/server-common.cpp#L141):
  cache_n maps to n_prompt_cached, prompt_n to n_prompt_processed, predicted_n to n_gen.
- [server-context.cpp, slots](https://github.com/ggml-org/llama.cpp/blob/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/server-context.cpp#L811)
  exposes id/n_ctx; [props](https://github.com/ggml-org/llama.cpp/blob/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/server-context.cpp#L5671)
  wraps parameters with the separately sourced actual slot context. These frozen
  observations bind context to the request/response slot rather than a guessed field.
- The [pinned README, line682](https://github.com/ggml-org/llama.cpp/blob/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/README.md#L682)
  describes tokens_cached as potentially reused prior-prompt tokens; this is
  misleading for the native implementation. Its line672 also says
  generation_settings includes n_ctx, contrary to the native serializer.

The new **llama-b12110-native-response-v3** contract requires actual cache_n=0,
processed prompt_n = counted prompt length = tokens_evaluated. It validates
strict integer types (booleans/floats/strings are rejected as counts), generated
count/IDs/timing count, EOS/no truncation, ASCII bounded content, sampling, schema,
model/build identity, and the single frozen 8192-token context. It cross-checks
request IDs/tokens against tokenization and prompt records, formatted prompt and
roundtrip, slots/props/ready evidence and requested sampling. Only JSON records
are read; no tokenizer is invoked.

For this specific non-speculative, no-reuse/no-shift, single-slot EOS method,
slot history = prompt count + generated count - 1. The sampled terminal EOS is
included in returned generated IDs (process_token at server-context.cpp:2144),
but the EOS stop returns the final response before the next decode batch appends
it to slot history (lines2254, 4886–4915). This is not a general rule for other
runtime builds, stop conditions, multimodal or speculative modes.

## Versioning and original evidence protection

`native_response.py` is a new offline v3 validator. Task001's legacy response
predicate, real-envelope v2 dispatch, mocks and ordinary v1/v2 contracts remain
unchanged. No new default live method is enabled; any future live work requires
separate authorization and versioning. This correction does not grant inference.

`offline_reassessment.py` writes a separate v1 OFFLINE_RUNTIME_REASSESSMENT.
It first checks the exact original manifest digest anchored to commit
`4c578e228856780deb085927a8325b1ac36e9180`, every artifact bound/digest, original
response hash, frozen manifest, original rejected attempt and source/ledger/clock/
catalogue bindings. This prevents altered context being blessed by a rewritten
manifest. Historical engine provenance stays bound to Task001; it need not equal
the correction engine. Copies/exported evidence work without Git or model assets.

Original raw-response SHA256:
`66401209b8e49771c1d16ccd1369b0922570d4854e1f08e545b7140e3fe631a8`.
Original manifest SHA256:
`b6fc4788f40e63fb0e383f56bcb065547de243302fe8271ae0b9ec37a39934f0`.
All original manifests, verdicts and the durable task-state record are read-only.
The output directory must be new and cannot be inside the original directory.

The executed reassessment obtains cache_n=0, processed/evaluated/count=3992,
generated/returned IDs=297, slot history=4288 and slot0/context8192. It then calls
the unchanged adapter on the exact original ASCII content. Computed inventory:
`ev-130cdba39938a5439d6e948b` occurs twice, as meeting and webinar;
`ev-e838aa81160ef1ba7d2f85b6` is missing. The actual adapter exception is
`v2_temporal_coverage`; this is not hard-coded as the report verdict. This first
structural failure does not establish the correctness of other choices. No roles
are repaired, no human labels are supplied and no score is computed.

## Windows execution and results

Use the existing project venv (Python3.12.14), without activation:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m horingsklar qwen-response-audit evidence/task001/real-attempt/task001-completion-20261111T161807120933Z/real --out runs\my-new-offline-audit
.\.venv\Scripts\python.exe -X utf8 scripts/check_task002.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_checkpoints.py B
```

Audit exit0 means a separate reassessment was successfully written, **not** that
the proposal is accepted. Failed input integrity exits1 and creates no audit/card.
`reassessment.json`, `unchanged-content.bin`, `report.md` and an output manifest
are written separately. Original data is never modified. No setup/generation
command is part of Task002. These are offline checks on one synthetic response,
not model accuracy, human evaluation, holdout evidence or a speed comparison.

Actual executed checks (project `.venv\Scripts\python.exe`):

- `-X utf8 -m unittest discover -s tests -p test_native_response.py -v`: exit0,
  **12 tests**, including subcases for missing/boolean/float/string counts,
  context, token/sampling mismatch, tampering and unchanged consumed budget.
- `-X utf8 scripts/check_task002.py`: exit0. Retained run
  `runs/task002-checks-20261111T164611423328Z`: focused tests exit0, actual audit
  exit0, tampered context exit1 (`offline_artifact_digest`) and no output report.
- `-X utf8 scripts/check_checkpoints.py B`: exit0. Run
  `runs/checkpoint-B-20261111T164619936756Z`: **123 tests**, both acceptance
  procedures, original semantic/contract diagnostics and v2 acceptance passed.
- `scripts/check_clean_export.py --tree fc216da4a4c7201f99c9dfdeb8f1fea02226471c`:
  exit0. Run `runs/clean-export-20261111T164739449952Z`: same 123-test checkpoint
  gate passes from an export without model assets or parent-directory diagnostics.

Execution receipts, exact argv/cwd/exit codes, bounded logs and the versioned
reassessment are retained under `evidence/task002/`; fresh runs remain under
`runs/`. The final preservation receipt confirms all 67 original file sizes/
SHA256 hashes still match (original run, committed copy and durable journal).
Git reports no changes to original Task001 evidence/reviews/fixtures/docs/task.
The unchanged payload SHA256 is
`626e4e74eeadf4a3ea3a1c14eb67f697fb71379586d2637a452d143b50aeb7bf`.

There are no environment-blocked application checks. Git command networking is
still managed/restricted; no probe/retry/escalation was attempted. Last verified
pushed head is `4c578e228856780deb085927a8325b1ac36e9180`; PR #1 describes only
that verified work. New Task002 work remains local until ordinary host push.
No additional generation or task is authorized by this completed offline audit.
