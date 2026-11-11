# Phase 1 checkpoint evidence

Implementation checkpoint: `fd9b2a2a25fdb9e8bdec8cdfcddf86ddbce1e8a3`.
Created using the existing configured Git identity; no identity was invented.
No remote or tag was created.

`acceptance/` is a byte-preserving copy of
`runs/phase1-20261105T151345228827Z/`. The original remains intact.
All source text here is synthetic development material. The pending-real-review
packet is an artificial admission-policy probe, not a real excerpt. The intentionally
tampered copy is retained as failed-verification evidence, never a usable prediction.
Commands/summary contain the original absolute run paths; files were not rewritten
to disguise their origin. Each nested run's manifest still covers its original bytes.

Reproduction used a new project `.venv`, Python 3.12.14, created with:

```powershell
& 'C:\Users\Brage\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The second command FAILED: network socket access was denied (WinError 10013),
so pip could not reach the package index. No cached tzdata wheel was available.
For an explicitly offline fallback, the existing `tzdata` directory and
`tzdata-2026.5.dist-info` were copied, read-only at the source, from the managed
runtime's `Lib/site-packages` to `.venv/Lib/site-packages`. Nothing was installed
into or modified in the managed environment. The venv has no system-site-packages
access; it contains its own copy of the only declared runtime dependency.

Then these commands actually succeeded:

```powershell
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m pip install --no-index -r requirements.txt
& .\.venv\Scripts\python.exe scripts/check_phase1.py
```

35 tests passed; normal and uncertainty runs verified; tampering failed with exit 1;
pending review, two-source scope and stop requests returned expected exit 2.
See `acceptance/commands.json` for all exact subprocess argv and exit codes.

This demonstrates execution in a fresh isolated project environment with the
declared dependency, but **not** successful installation from an independent
download. To complete that remaining setup check on a network-enabled machine,
create a fresh venv and run its `python -m pip install -r requirements.txt`, then
`python scripts/check_phase1.py`. Do not change the managed runtime to do so.

Later source edits change the full engine fingerprint. To mechanically reverify
these historical artifacts, use the checkpoint source, not the newer implementation.
They are not independent labels, a frozen evaluation, or a model experiment.
