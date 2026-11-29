# Integration notes for the core/Task003 owner

Only material items. Nothing here blocked the package, and no core file was changed.

## 1. v2 card: event-audience line has no inline evidence link (minor)

- **Observed:** in every v2 card produced in the evaluation (C02, C04–C07, C12,
  C13), the `## Deltakere på arrangement` section prints the event-audience
  wording without its `[ev-…](#ev-…)` link. The anchor and passage exist further
  down the card, and `result.json` keeps the evidence ID
  (`event_audience[].evidence`). The v1 card does link it
  (`horingsklar/render.py:51` onwards).
- **Where:** `horingsklar/v2.py:212`:
  `lines+=['','## Deltakere på arrangement']+[safe(e['wording']) for e in result['event_audience']]`
- **Reproduce:** `python -X utf8 -m horingsklar run-v2 fixtures/v2/normal.json --clock 2026-11-05T12:00:00+01:00 --out runs`,
  then compare the card with `result.json` `event_audience[0].evidence`.
  `run_evaluation.py` reports it under "Observations (not scored)".
- **Suggested fix:** append `links([e['evidence']])` (or equivalent) to each line,
  plus a regression. Changing the renderer changes v2 card bytes and the engine
  fingerprint, so earlier v2 runs then need their source version for full
  `verify` (existing documented behaviour).
- **Effect on this pack:** none of the scored checks depend on it. After a fix,
  the observation list in `summary.md` should become empty.

## 2. Re-run after integration

After Task003 is merged into a combined commit, run from the repository root:

```powershell
python -X utf8 delivery/claude/run_evaluation.py
python -X utf8 delivery/claude/run_demo.py
python -X utf8 delivery/claude/check_harness.py
```

The pack uses only `run`, `run-v2`, `verify` and these artifacts: `result.json`,
`ledger.json`, `metadata.json`, `card.md` and `manifest.json`. If Task003 changes
any v2 result/ledger field names, the paths in `cases.json` and the generic checks
in `run_evaluation.py` need the matching migration. A new wire format that leaves
`run-v2` unchanged needs nothing.
