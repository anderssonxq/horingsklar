# Bounded proposal type and coverage audit

Reviewed d6f933e without modifying application code, tests, fixtures, documentation,
or historical evidence. These probes are synthetic development checks and do not
measure semantic accuracy or actual model performance.

Executed from the project root:

```text
python3 runs/independent-contract-v2/proposal-types/probe_proposal_types.py --project . --out runs/independent-contract-v2/proposal-types/results
```

Observed **84 direct validator cases: 3 valid controls accepted and 81 malformed
or inconsistent proposals rejected with controlled Failure codes.** No unexpected
exception or accepted-invalid proposal was observed in this bounded set.

The three accepted controls were the normal supplied proposal, explicit optional
field abstentions, and an allowed alternative event role. Rejection cases covered
incorrect JSON value types, non-integer or unsupported schema versions, unknown
fields, binding mismatch, missing/duplicate temporal candidates, wrong-kind or
unknown evidence IDs, inconsistent audience roles, scalar selection cardinality,
and unknown or unsupported subject categories.

Seven representative proposals also ran through `v2_io.run`. The valid control
produced `ready_for_review`. Each of the six invalid proposals produced `rejected`,
a fixed failure code and `failure.json`, while saving neither `decision.json` nor
`result.json`. Exact observations and run paths are in `results/summary.json`.

**Conclusion:** no blocker identified within strict proposal types, coverage and
cardinality. Source-role alternatives remain permitted deliberately; this audit
does not claim that every permitted linguistic interpretation is correct. It also
does not review historical scoring or temporal resolution, which have separate
review owners.
