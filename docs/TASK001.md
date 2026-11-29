# Task 001 development record

## Real-runtime continuation (11 November 2026)

**Completed one attempt; retained rejection.** The live implementation was
committed before generation as `ab113fec974883569469d547c57db1c7e75bfa7e`.
The exact single command was:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m horingsklar qwen-live --out "C:\Users\Brage\Documents\horingsklar\runs\task001-completion-20261111T161807120933Z\real" --generate
```

Observed exit2, one reserved/sent/completed request, 3992 prompt and 297 generated
tokens (297 returned IDs), EOS, no truncation. Startup/setup 2.110s; generation
wall time 14.766s; total 17.078s. Cleanup verified. Verdict:
`unexpected_prompt_cache_reuse`. It rejected before the model proposal validator;
there is no accepted card/prediction or accepted-proposal replay.

The frozen validator expected tokens_cached=0, but the actual response has 4288,
while timings.cache_n=0. This does not demonstrate reuse of an earlier prompt.
The actual response also omits the n_ctx member expected by a subsequent check,
which was not reached. Audit those b12110 field semantics against pinned source
in a later offline task; do not change this historical verdict or claim success.
No code, prompt, schema, sampling setting or predicate changed after generation.
No second request or offline reclassification was performed.

Full raw response, returned usage/settings/IDs, source/ledger/messages/schema,
template/tokenizer/config/code fingerprints, journal and cleanup are retained at
`evidence/task001/real-attempt/task001-completion-20261111T161807120933Z/`.
The original run and ignored durable journal remain unchanged. Offline audit
verified all 28 manifest members and bounds/hashes, frozen bindings, journal
equality and consumed-budget blocking, with zero new inference. This is one
synthetic development observation, not accuracy, human evaluation, holdout
evidence or a speed comparison. Task001 now has **zero remaining completions**.

The following text records the earlier implementation/pre-generation stages.

The user reports pushing `f5e69b6160ad0e6e5dee0fa38f6f0d311bdbe684`;
the connector verified that exact PR #1 head. Its description was refreshed only
for pushed work. This continuation preserves the original single-request budget.
At recovery: clean branch, no unfinished Git operation, no real-attempt records;
only explicitly artificial mock records were found. No record is reset/deleted.

The host download receipt and all six files are present. Primary hashes match the
immutable pins. The original receipt includes signed redirect query strings and
stays ignored; versioned inspection uses query-redacted URLs plus original URL/
receipt hashes. No missing redirect URL is invented. No recovery download is needed.
Safe extraction compares before reuse, rejects unsafe paths and preserves files.

Live extension: a **v2 real-attempt journal** and **v2 real development envelope**
are separate from v1 mock envelopes. Proposal/result remain the documented v3
development contract and `local-qwen-cpu-dev-1`, with one historical request;
ordinary v1/v2 methods/scoring remain unchanged. Shared validation and resolution
retain model choices exactly. Replay reads retained evidence and sends zero new
requests. Failure artifacts are not ordinary scored predictions/cards.

The live controller durably reserves before send intent; any existing/malformed/
uncertain real record blocks another request. It captures bounded raw HTTP bytes
and available usage/stop/timing fields before strict validation. A partial/oversized
transport response is an explicit failure with retained available prefix, never
a fabricated successful proposal. Exact counted token IDs are sent once, without
retries. `--generate` is required; a setup-only call never reserves a completion.

The CPU server is bound to 127.0.0.1 with an ephemeral authentication key, one slot,
8192 context, eight generation/prompt threads, GPU layers 0/device none, warmup/
prompt-cache/idle-cache/context-shift disabled. No shell/proxy route is used for
HTTP. A suspended child is assigned to a private kill-on-close Windows Job Object
before resume; only that job is terminated. Cleanup queries the owned job until
zero active processes and verifies termination before success (parent-only waits
miss descendants such as Python's venv launcher). External startup/generation deadlines
and stop polling close transport and join the worker. These are application
controls, not an OS sandbox.

Before generation the driver saves loaded properties/template, actual formatted
prompt, tokenize request/pieces/IDs, detokenization roundtrip, slot context, default
and requested settings, schema, packet/ledger/messages and a frozen hash manifest.
Prompt whitespace is compacted losslessly before any generation; all candidates
remain reconstructable from the source and Unicode offsets. Only the temperature
sampler is active (seed42/temp0.2); full runtime defaults and request are retained.
Both runtime-reported generated count and returned ID count must fit the cap.
At EOS, a one-token difference for the terminal EOS is allowed and retained;
no count is inferred or replaced. A limit/truncation/malformed/unsupported response
remains unsuccessful. The exact Qwen assistant prefix and parsed special tokens
are checked, not guessed from characters.

The earlier preparation-stage record below remains historical.

Pre-generation verification actually executed:

- `scripts/inspect_qwen_runtime.py`: exit0; verified model 491400032 bytes and
  runtime archive 24708445 bytes, all receipt files, archive paths/CRC, licences,
  extracted executable/DLL hashes and actual version/help. Server executable
  SHA256 `00d50686815af38249d0218c91558fbd0e9093ac8c074bac86196907f4305e31`.
- `scripts/check_qwen_live.py --preflight`: final exit0; 21 artificial orchestration/
  HTTP checks, one harmless Windows process-tree check, actual non-generating
  model preflight. Final run `runs/live-checks-20261111T161348444417Z`:
  3992 prompt tokens, 1.859s startup including hash/setup, 0 reservations/requests.
  Native GlobalMemoryStatusEx measured 33463541760 physical RAM bytes without
  altering CIM permissions. Earlier process-test failure is retained, not hidden.
- `scripts/check_checkpoints.py B`: exit0 (110 tests before the final additional
  malformed-HTTP regression), both acceptance procedures and v1/v2 historical
  gates. `runs/checkpoint-B-20261111T160803959940Z`.
- `scripts/check_clean_export.py --tree 40cb139b802e9135195dde5e9b3f7048f7a650ca`:
  exit0, **111 tests**, both acceptance procedures, original diagnostics and v2
  acceptance, no parent-directory diagnostics/assets required. Final run
  `runs/clean-export-20261111T161335032570Z`.

Every command above used the project `.venv\Scripts\python.exe` (Python3.12.14).
Selected reports, receipts, raw bounded logs and AI review notes are versioned in
`evidence/task001/live-runtime/`; original runs/download files remain untouched.
No completion was spent on a test, preflight or warmup.

Commands for this live path:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/inspect_qwen_runtime.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_qwen_live.py --preflight
# Only the original authorized, unused attempt, after all prerequisites:
.\.venv\Scripts\python.exe -X utf8 -m horingsklar qwen-live --out runs\<new-directory> --generate
# Accepted evidence only; no model/runtime assets required and zero new inference:
.\.venv\Scripts\python.exe -X utf8 -m horingsklar qwen-live-replay <saved-directory>
```

Do not rerun generation after any reservation, sent/unknown state or response.
The CLI inspects preserved records and blocks; the journal is never deleted/reset.

The user authorized both checkpoints on 11 November 2026, after migration.
Starting clean HEAD: `79d5ea765fde5ef9c14afcbf7381566de0c5d3ad` on
`bootstrap/github-workflow`. No unfinished Git operation or prior local attempt
record was found. The original review, task and historical receipts are immutable.

This is the narrow user-authorized opt-in exception to the older Phase 1
no-model/download rule: only the pinned 0.5B Q4_K_M and b12110 CPU assets, their
small required metadata/licences and at most one synthetic completion, subject to
all original prerequisites. It authorizes no other model, backend or study.

## Checkpoint 1: readiness

V2-01: every run-v2 artifact is encoded and bounded at 2,000,000 bytes before
writing. An oversized artifact retains `artifact_byte_limit_exceeded` and a
rejected outcome. Evidence is neither shortened nor silently dropped to produce
a successful result. The original reader limit is unchanged.

V2-02: `diagnostics/original-v1/` contains attributed byte-identical copies of
the imported originals. Checkpoint checks resolve these inside the repository.
`scripts/check_clean_export.py --tree <tree-or-commit>` exports a Git tree to a
temporary checkout, checks its parent has no diagnostic files, runs checkpoint B
and retains command/exit logs under `runs/clean-export-*`. It uses the invoking
Python environment, not a global installation. A staged tree may be tested with
`git write-tree` before committing.

These are synthetic development checks, not independent evaluation. Original run
directories remain under `runs/`; selected logs are versioned under
`evidence/task001/readiness/`. Application fingerprints change with source;
historical replay rules and engine-independent historical scoring remain intact.

## Checkpoint 2 extension design (before implementation)

Keep v1/v2 contracts and their zero-inference methods unchanged. Add a separate
versioned development-attempt envelope, not an ordinary scored prediction. Its
adapter accepts exactly five JSON fields (`temporal`, `audience`,
`event_audience`, `case_reference`, `subject`). Only constant envelope fields
(version, method, packet/clock/catalogue binding) may be supplied by code. All
interpretive choices are passed unchanged to the shared v2 validator/resolver.
No answer fixture or baseline decision is used in the generation prompt.

Development preparation and mocks are explicitly separate from real inference.
A real attempt must use an exclusive durable record before sending; uncertain
send consumes the budget. A mock never creates or resets the real record. Accepted
development envelopes retain raw payload and adapter mapping; replay validates
and resolves the same choices without inference. They are not relabelled
`supplied-synthetic-v2` or admitted to historical scoring as ordinary v2 files.

The pinned assets are currently absent and command networking remains restricted.
The real-runtime launch/help/template/tokenizer integration must fail closed until
the pinned assets and all runtime prerequisites can be verified. Local mock
checks are preparation, not proof that a real runtime was loaded or ran.

### Implemented extension and concrete stop point

`model_dev.py` supplies version **3** development proposals/results with methods
`local-qwen-cpu-dev-1` (reserved name, live execution disabled) and
`mock-qwen-cpu-dev-1` (test doubles only). Version **1** development envelopes
contain raw ASCII payload/hash, constant adapter mapping, attempt record/hash,
proposal/hash, shared resolved result/card, binding and engine fingerprint.
The defaults and accepted methods of v2 remain unchanged. Development envelopes
are deliberately outside ordinary prediction/scoring directories; existing
historical scoring rejects unsupported versions rather than silently projecting
them. A later real backend must retain actual generation provenance and extend
this development dispatch before enabling live envelopes. No live implementation
or real accepted proposal is claimed in this checkpoint.

`model_attempt.py` implements an exclusive fsynced journal and externally timed
mock controller. Existing/malformed/unknown records cannot be reserved again;
send intent is durable before transport. It has no reset and no concrete real
transport. Mock counters are separate from actual model calls. Mock cleanup
checks prove the test backend's close/cancel contract only; they do not prove
Windows runtime process-tree cleanup. The real task's durable path is
`task-state/task001/attempt.json`; no such real reservation was made here. Retain
it across resumes if it is ever created. Check all prior/external evidence before
enabling real sending: absence alone is not permission to reset the budget.

`qwen-prepare --out <new-directory>` admits only the unchanged pinned synthetic
fixture at the fixed clock, retains the full ledger, messages, JSON decoding
schema, exact requested settings, fingerprints, host observations and asset checks.
It starts no process and performs no network request. Its fixed setup failure
is intentional. The prompt's compact source-plus-offset mapping reconstructs
every quote/context exactly; it retains every candidate, hint, qualification
and component. There is no baseline/answer/human-label input. Character length
is never presented as a token count. Chat template/tokenizer, actual tokens,
runtime flags/options and timings remain null/unverified until the real runtime
is available. Config fingerprints are the manifest's hashes of settings/messages/
schema; source identity, clock and catalogue are in the binding.

Run on Windows from the repository (no activation required):

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/check_qwen_preparation.py
.\.venv\Scripts\python.exe -X utf8 -m horingsklar qwen-prepare --out runs\my-new-qwen-setup
.\.venv\Scripts\python.exe -X utf8 -m horingsklar qwen-mock-replay <accepted-mock-directory>
```

The setup command exits **2** for its retained setup blocker; mock replay exits
0 on intact evidence and 1 on tampering. All mock fixtures are agent-authored
artificial development material, not genuine annotations or model observations.

### Host-operated asset download (not executed here)

The exact official URLs, destinations and expected hashes are in
`scripts/download_task001_assets.ps1` and the immutable
`reviews/d6f933e/RUNTIME_PINS.json`. Destinations are ignored:

- `model-assets/task001/qwen2.5-0.5b-instruct-q4_k_m.gguf`:
  `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`.
- `runtime-assets/task001/llama-b12110-bin-win-cpu-x64.zip`:
  `98901e327c252875accaf2d1bf364e10e868843b0b63468baad1aa945cdc5da2`.

From ordinary PowerShell:

```powershell
& 'C:\Users\Brage\Documents\horingsklar\scripts\download_task001_assets.ps1'
```

The script uses HTTPS-only curl, retry 0, bounded connection/total time and file
sizes; differing existing files or partials stop without overwrite. It verifies
both pins before any later execution and fetches only small pinned licences/
metadata. Licence file availability was not tested here; an unavailable exact
URL stops without substitution. The handoff supplies no expected metadata hashes;
observed hashes must be retained and inspected. This command was **not run**.
No extraction, executable invocation, tokenizer request or inference is included.
Requested and final redirect URLs are recorded for new downloads. Reused assets
have no invented final URL. Do not execute a runtime merely because its archive
hash passes.

Next: after permitted downloads, inspect licence bytes/archive paths, record final
URLs and executable hashes, `--version`/`--help` and actual OS/CPU/RAM. Implement
and test the supported local CPU launch/owned-tree cleanup and exact non-generating
template/tokenization transport. Check warmup/cache/context shifting disable flags,
one slot, special tokens/assistant prefix and actual <=6144 prompt tokens; freeze
all resolved sampling options before reserving the sole completion. The single
real completion remains pending. No automatic resume or retry is provided.

Host RAM query `Get-CimInstance -ClassName Win32_ComputerSystem
-OperationTimeoutSec 5 | Select-Object TotalPhysicalMemory` reported Access denied
(HRESULT 0x80041003). The PowerShell process exited 0 despite the nonterminating
query error. RAM is unmeasured, not zero; no permission change was attempted.

## Observed final verification

Executed from the project using `.venv\Scripts\python.exe`:

- `scripts/check_checkpoints.py B`: exit 0 at readiness (73 tests plus both
  acceptance procedures, probes and v2) and development (88 tests before the final
  additional setup regression). Commands/logs remain under `runs/checkpoint-B-*`.
- `scripts/check_clean_export.py --tree 9032008c19b8bdb23172e6bc088ec0d7c22d89d7`:
  exit 0 at checkpoint 1. Its nested checkpoint B passed with no parent diagnostics.
- `-X utf8 scripts/check_qwen_preparation.py`: final exit 0, 16 focused tests,
  expected setup exit 2, mock replay exit 0, tamper exit 1. Final run:
  `runs/qwen-preparation-20261111T152337431040Z`.
- `scripts/check_clean_export.py --tree 1d84fb10b73885f4aebac73ccbe1fd6f1ed8d7a2`:
  final exit 0, **89 tests**, both acceptance procedures, review probes, original
  semantic/contract checks and v2 acceptance all exit 0. Run:
  `runs/clean-export-20261111T152326520762Z`.
- PowerShell Parser.ParseFile checked the download helper: exit 0, no syntax
  errors. No download command was executed. `git diff --cached --check`: exit 0.

Readiness and preparation receipts contain exact argv, working directories, exit
codes and bounded stdout/stderr. Original runs are retained. Original reviews,
fixtures/blank annotation templates and historical evidence have no changes from
the starting commit. No model observation is available; neither mock checks nor
the setup blocker measure model accuracy or speed.
