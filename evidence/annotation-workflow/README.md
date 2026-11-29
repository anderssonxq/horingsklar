# Annotation workflow development evidence

All completed labels/adjudications here are ARTIFICIAL_DEVELOPMENT software-test
records, not genuine student work. The HUMAN records under `acceptance/blank/`
remain entirely pending. No genuine agreement or evaluation was performed.

Selected byte-preserving copies (originals retained):

- `phase1-after/` from `runs/phase1-20261105T152448451624Z/`.
- `acceptance/` from `runs/annotations-20261105T152450202654Z/`.

Their `commands.json` files preserve exact subprocess argv, cwd, environment
overrides, expected/observed exit codes. Per-command stdout/stderr files are included.
Original absolute paths remain in the summaries; they refer to retained originals.
Nested run manifests cover the original files, not this explanatory README.

Commands actually executed from the repository root using the fresh project venv:

```powershell
& .\.venv\Scripts\python.exe scripts/make_annotation_fixtures.py
& .\.venv\Scripts\python.exe -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe scripts/check_phase1.py
& .\.venv\Scripts\python.exe scripts/check_annotations.py
& .\.venv\Scripts\python.exe scripts/inspect_ledger.py
```

After the final application change, `check_phase1.py` reran all **49** tests
(reported **0.602 s**, exit 0) and all nine expected CLI outcomes. The annotation
procedure executed **15** CLI commands: blank generation, pending-record rejection,
three artificial check/agreement/prediction/comparison paths, and comparison with
the actual retained Phase 1 checkpoint prediction. All expected exits were observed.

`ledger-inspection.json` is stdout from an additional execution of
`scripts/inspect_ledger.py`, saved as ASCII JSON using PowerShell `Set-Content
-Encoding ASCII`. Source passages are JSON Unicode escapes, with no lost characters.

The normal artificial labels match all six scored fields. The missing-year fixture
reports appropriate deadline uncertainty **and** unnecessary time uncertainty. The
missed-audience fixture reports missing information. No aggregate accuracy or
human-grounded benefit claim is inferred from these agent-authored examples.

Setup limitations and the Phase 1 checkpoint commits are documented in
`../phase1-checkpoint/README.md`; the online dependency install failed and an offline
copy into the fresh venv was used. These artifacts do not disguise that limitation.
