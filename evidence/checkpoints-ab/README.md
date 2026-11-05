# Checkpoint A/B evidence

This directory is marked `-text` in Git attributes to preserve exact artifact
bytes, including diagnostic CRLF and intentional malformed outputs. Trailing spaces
in generated historical v1 cards are retained as execution evidence, not edited.

All material is synthetic development evidence. Original review files remain in
Documents, and originals of copied execution folders remain under project `runs/`.
`locations.json` records an intermediate B execution; `final-locations.json` points
to the final delivered source execution after card inspection/localization.

- `A/`: checkpoint A's exact commands, diagnostic summaries, stdout/stderr.
- `B-final/`: final B wrapper commands, v1 diagnostics, assertions and logs.
- `v1-final/`: final unit suite, both v1 acceptance procedures and original probes.
- `v2-final/`: 26 successful v2 run/verify CLI commands, packets/ledgers/proposals/
  results/cards/metadata with zero model calls. `summary.json` identifies the
  differing baseline/supplied interpretation runs.
- `B/`, `v1-after-B/`, `v2-acceptance/`: retained earlier B development runs.

Final outcomes: 70 unit tests passed; all v1 gates and both supplied follow-up
audits passed; every v2 CLI run and replay succeeded. Negative/tamper/invalid-output
checks are in the unit suite, whose complete log is retained in `v1-final/`.
No assertion of genuine human labels, final evaluation or model inference is made.

Full verification requires the source version recorded in each run's fingerprint.
Historical comparison instead validates saved assertions/contracts. Nothing in the
historical artifacts was rewritten to make older fingerprints match current code.

The read-only reviewer subagent used two bounded inspection passes. It found and
reproduced ledger byte overflow, unsupported exclusion of missing-year uncertainty,
and missing saved-proposal validation in historical scoring. All three were fixed
and rechecked as rejected with fixed codes. The final pass reported no additional
high-priority supported issue. This is assistant review, not independent human
annotation or semantic accuracy evidence.
