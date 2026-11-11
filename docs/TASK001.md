# Task 001 development record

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
