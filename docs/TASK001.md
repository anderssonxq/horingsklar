# Task 001 development record

The user authorized both checkpoints on 11 November 2026, after migration.
Starting clean HEAD: `79d5ea765fde5ef9c14afcbf7381566de0c5d3ad` on
`bootstrap/github-workflow`. No unfinished Git operation or prior local attempt
record was found. The original review, task and historical receipts are immutable.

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
