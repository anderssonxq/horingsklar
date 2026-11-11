# One retained synthetic local-model development observation

Implementation commit: `ab113fec974883569469d547c57db1c7e75bfa7e`.
Original run: `runs/task001-completion-20261111T161807120933Z/real`.
The control directory is copied byte-for-byte below. Original run and durable
`task-state/task001/attempt.json` remain in place. No record was reset or deleted.

One request was reserved, sent and completed. The original budget is consumed.
CLI exit **2**, retained verdict **unexpected_prompt_cache_reuse**. No accepted
envelope, ordinary scored prediction, card or accepted-proposal replay exists.

Actual observations: 3992 fully templated prompt tokens; 297 generated tokens;
297 returned generated IDs; EOS; truncated=false. Startup/setup 2.110 seconds,
generation wall time 14.766 seconds, total 17.078 seconds. Owned-job cleanup and
transport closure passed. Runtime usage/settings, raw response and original
interpretive payload are retained in `real/raw-response.bin`, not repaired.

Important limitation: the runtime reported tokens_cached=4288, while its
timings.cache_n=0 and prompt_n=3992. The validator required tokens_cached==0
and rejected before proposal validation. This does **not** establish that a
previous prompt was reused, or that the model's proposal was semantically wrong.
The meaning of b12110's response fields needs a pinned-source audit. Its actual
generation_settings also lacks the n_ctx member expected by a later validator
check; that check was not reached. No predicate, verdict or model output was
changed after seeing the response, and no second request was sent.

The offline audit verified all 28 original manifest members, every size/hash,
frozen hashes, original/retained journal equality, response binding, engine
fingerprint, one consumed request and future budget blocking. It made zero model
calls and did not reclassify the proposal. See offline-audit.json.

This is one synthetic development observation, not model accuracy, independent
human evaluation, held-out evidence or a speed comparison. A separate later task
may audit/correct future response-field contracts offline. It must preserve this
rejected historical observation; Task001 grants no further inference budget.
