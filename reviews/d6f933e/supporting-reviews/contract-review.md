# Independent v2 contract audit of d6f933e

Reviewed source: `d6f933e4d3a6efc10377896763b90f8c418bdaab`.
Environment: Linux 6.18.57 x86_64, Python 3.12.14.
All probes are synthetic development checks. No actual model inference, human
annotation, source fetch, or application modification occurred.

## Finding: a successful v2 run can produce an oversized, unverifiable card

**Priority: medium; concrete persistence/replay contract defect.**

The producer caps the encoded ledger at 2,000,000 bytes, but `v2_io.run` writes
the rendered card without applying the saved-artifact byte limit. `render.safe`
expands characters such as `&`, and v2 repeats paragraph context for many evidence
candidates. The normal packet plus 60 synthetic lines, each containing the fixed
text `Syntetisk avgrensning: ` and 200 ampersands, remains within admitted source,
packet, candidate-count and ledger limits.

Observed through actual CLI subprocesses:

| Measurement | Observed |
| --- | --- |
| Source length | 13,820 characters (20,000 permitted) |
| Input packet | 14,376 bytes |
| Saved ledger | 1,086,222 bytes |
| Saved card | **4,411,008 bytes** |
| `run-v2` exit/status | **0 / `ready_for_review`**, no failure code |
| Immediate `verify` | **exit 1 / `artifact_too_large`** |

Relevant code: the unbounded card write is in `horingsklar/v2_io.py` at line 166;
the per-artifact read limit is enforced by `horingsklar/verify.py` at lines 21–26.
The ledger bound therefore does not establish the size of the escaped card.

Expected behavior: every run declared successful must fit the verification read
limits. An oversized encoded artifact should cause a controlled, retained rejection
before success, or the rendering structure should be bounded so the same exact
evidence remains available without excessive repetition. Do not silently truncate
source evidence or raise the verifier limit merely to hide this mismatch. A shared
encoded-artifact check would also cover other persisted outputs.

This finding does not mean the small normal or alternative fixtures fail. Both
work; a single known-small development inference can avoid this input. It is a
small corrective gate before relying on the general successful-run/replay guarantee,
not a reason for a broader language-rule expansion.

## Confirmed contract behavior

The core diagnostic executed eight observations:

1. A normal v2 run is `ready_for_review`, verifies, and receives six correct-value
   outcomes against the existing artificial annotation fixture.
2. A well-formed but wrong saved deadline is scored as `wrong_asserted_value`.
   Historical scoring does not silently repair the producer's assertion.
3. A saved prediction with an artificial different engine fingerprint still scores
   historically; full verification correctly rejects `engine_version_changed`.
4. Unsupported saved-proposal version is rejected and retained as invalid output.
5. Altered saved source span is rejected and retained as invalid output.
6. Wrong JSON type for a saved date candidate's value is rejected and retained.
7. A duplicate key in saved proposal JSON is rejected and retained.
8. The output-size inconsistency described above is reproduced.

For the first seven observations, extraction and resolution entry points were
patched to raise if called during historical comparison. The comparisons succeeded
or failed with the expected controlled contract codes without calling those entry
points. Invalid contract cases wrote `invalid-prediction.json` and no ordinary
comparison score.

An additional focused subagent inspected and executed **84 proposal-validator
cases**: 3 valid controls accepted; 81 malformed/inconsistent proposals rejected
with controlled `Failure` codes; no accepted-invalid case or unexpected exception.
Seven representative wrapper runs preserved the same distinction and retained
fixed failure records for all six invalid proposals. This covers strict shape,
types, IDs, cardinality, temporal coverage, and binding. Permitted role alternatives
were correctly treated as interpretation choices, not as schema failures.

## Reproduction and artifacts

From the reviewed project root, use a fresh output directory:

```text
python3 runs/independent-contract-v2/reproduce_contract_v2.py --project . --out runs/independent-contract-v2/core-confirmation-NEW
python3 runs/independent-contract-v2/proposal-types/probe_proposal_types.py --project . --out runs/independent-contract-v2/proposal-types/results-NEW
```

Actual executed outputs:

- `core-confirmation/observations.json`: the eight core observations.
- `core-confirmation/commands.json`: exact CLI arguments, cwd and exit codes.
- `core-confirmation/render-byte-bound-input.json`: synthetic admitted source.
- `core-confirmation/render-byte-bound-run.stdout.txt` and corresponding verify
  stdout/stderr files: recorded process results.
- `core-confirmation/render-byte-bound-runs/`: exact saved oversized output.
- `proposal-types/REPORT.md` and `proposal-types/results/summary.json`: detailed
  validator and wrapper observations.

The full application acceptance suite, copied Windows artifacts, wrapper portability,
and cross-context/version attribution are reviewed separately by the parent agent.
