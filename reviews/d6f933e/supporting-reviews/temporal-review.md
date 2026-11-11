# Independent v2 temporal review of d6f933e

Classification: **synthetic development review**, not human annotation, unseen
evaluation, or model performance measurement. No model was invoked. The reviewed
application, tests, fixtures, and existing evidence were not changed.

## Conclusion

No new blocking defect was established in the narrowly reviewed temporal parsing,
component resolution, calendar calculation, or proposal-driven event roles.
The independently executed probes support the principal R4/v2 claims. Two policy
limitations below are worth recording; they are not hidden processing crashes or
failures of the supplied temporal test cases.

## Executed evidence

Final command, from the project root:

```text
python3 runs/independent-temporal/reproduce.py --out runs/independent-temporal/final-execution
```

Environment: Python 3.12.14, Linux 6.18.57 x86_64, glibc 2.39.

- 16 cases with explicit expected temporal outcomes all matched.
- One additional exclusion-policy example was recorded without a pass/fail oracle.
- All 17 generated outputs passed full saved-output verification.
- Every run had zero model calls and retained `semantic_correctness_proven=false`.
- Full packets, optional supplied proposals, manifests, results, and rendered cards
  are retained under `final-execution/`; the compact aggregate is
  `final-execution/observations.json`.

The script accepts `--out NEW_DIRECTORY` for a separate reproduction and refuses
to overwrite an existing output directory. An earlier exploratory execution is
also retained under `execution/`; use `final-execution/` as the reported result.

## Behavior confirmed

| Case | Observed behavior |
|---|---|
| Normal current deadline | Date 2026-11-20 and time 14:00 are known; derived instant 2026-11-20T13:00:00Z; 15 local calendar days |
| Missing year, stated 14:00 | Date unclear, time 14:00 retained, no instant |
| Invalid 31 November, stated 14:00 | Date unclear, time 14:00 retained, no instant |
| Valid date, stated 25:30 | Date 2026-11-20 retained, time unclear, no instant |
| Date without time | Time unspecified; no invented midnight |
| Explicit unsupported CET suffix | Literal date retained; time unclear; no derived instant |
| Extra seconds after minute precision | Date retained; time unclear; no silently truncated instant |
| Same date, 14:00 versus 15:00 | Date retained; time unclear; no instant |
| Different dates, both 14:00 | Date and time unresolved, rather than combining unrelated candidates |
| Same date in Norwegian and ISO notation | Same factual date/time retained without a spurious conflict |
| Supplied proposal choosing an explicitly qualified old deadline | Both current-deadline components remain unclear |
| Event with invalid date but valid 18:00 | Event time retained while date remains unclear |
| Publication date with invalid time | Publication date retained while time remains unclear |
| Event at Oslo DST gap | Literal date/time retained; derived instant unresolved |
| Publication at Oslo DST fold | Literal date/time retained; derived instant unresolved |
| Reference clock offset crossing the Oslo date boundary | Day difference uses the normalized Oslo date: 14 days, not 15 |

These confirm the shared temporal implementation, not general Norwegian language
understanding. Proposal role choices remain linguistic judgments, as intended.

## Two policy observations

### Publication uncertainty does not change overall readiness

`v2.resolve` includes deadline and event states in its readiness condition but
does not include `publication_dates`. With an invalid publication time, or with
a publication time in the Oslo DST fold, the result remains `ready_for_review`
when all principal fields are otherwise complete. The affected publication
component and derived instant are correctly shown as unresolved in the result
and card.

This is not a false factual assertion and the task did not define readiness as
requiring every publication component to be complete. Record the meaning of
`ready_for_review` clearly; it must not be described as a guarantee that no
uncertain supplementary field exists. No separate repair cycle is recommended
solely for this observation.

### Invalid-time exclusion can discard a valid conflicting date

The documented proposal policy permits excluding a whole temporal candidate if
either component is actually invalid. A constructed notice with both:

```text
Høringsfrist: 20. november 2026 kl. 14.00.
Høringsfrist: 21. november 2026 kl. 25.30.
```

accepts a supplied proposal that marks the second candidate `excluded` with
`qualified_or_invalid`. The result then asserts 20 November at 14:00 and becomes
`ready_for_review`. The valid 21 November component remains in the ledger and
the excluded disposition remains saved, but it does not constrain the deadline
group. Full replay passes because this behavior is permitted by the selected
contract.

This is a policy tradeoff in component-level conservation versus whole-candidate
exclusion, not an undisclosed implementation deviation from `docs/v2-contract.md`.
The requested independent-component preservation is correctly implemented for
selected candidates; the exclusion rule should not be presented as proof that
all source-supported competing components still constrain the final answer.
If stricter behavior is desired, define whether partially valid candidates may
be excluded, and preserve/mark the usable component accordingly. This is useful
development stress material, not independent gold.

## Review scope

The parent review handles proposal structural validation, persistence, historical
scoring, portability, and acceptance-suite execution. This report does not claim
those separate areas were comprehensively audited. It also does not claim a
fresh dependency installation, Windows execution, actual Qwen inference, or
genuine human labels.
