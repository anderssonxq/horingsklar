# Relocation handoff: C: to D:

## Completed at destination, 13 November 2026

Codex reopened at `D:\Projects\horingsklar` and proved write access, Python 3.12.14,
tzdata 2026.5, project imports, dependency health and actual app startup. All 17,950
source files (5,701,322,693 logical bytes), Git refs/status and both journals
matched the copy receipt. The recreated environment was checked against the
original preserved under `tmp/relocation/copied-venv`. No later C: changes were
found, including an immediate full hash recheck before cleanup.

The exact verified old checkout `C:\Users\Brage\Documents\horingsklar` was removed
with native PowerShell `Remove-Item -LiteralPath`, after permission for its
sandbox-protected `.git` files. No parent or unrelated data was removed. Measured
C: free space went from 2,897,125,376 to 8,626,622,464 bytes: **5,729,497,088 bytes
(5.34 GiB) recovered**. Drive free space can subsequently vary with other activity.
Receipt: `evidence/product/relocation.json`; full local inventories remain under
`tmp/relocation/`. The original checkpoint 99adae5 and the teammate branch are
preserved as ancestors. Model work continued at D:; see PRODUCT.md and STATUS.md.

## Historical copy handoff (preserved)

Requested destination: `D:\Projects\horingsklar`. The current Codex session has
write permission only under `C:\Users\Brage`; D: is outside its writable roots,
and sandbox escalation is disabled. No workaround, permission/profile change or
source deletion has been attempted. **The actual copy has not yet run.**

In ordinary PowerShell (no execution-policy change needed):

```powershell
& "C:\Users\Brage\Documents\horingsklar\.venv\Scripts\python.exe" -X utf8 "C:\Users\Brage\Documents\horingsklar\scripts\relocate_project.py"
```

The helper refuses unrelated nonempty destinations. It copies ALL project files,
including hidden `.git`, local modifications/untracked files, ignored weights,
archives, partials, runs and journals. Existing differing files are preserved.
It compares every file's size/SHA-256 and Git HEAD/refs/remotes/status, detects
source changes, rechecks model/runtime pins, archives the copied nonportable venv
under `tmp/relocation/copied-venv`, and creates a fresh `.venv` using the original
Python 3.12.14 base. It reuses the installed tzdata 2026.5 package and its metadata
byte-for-byte, runs `pip check`, imports the destination project/timezone, and
checks the actual app on an OS-selected port. That health check sends no analysis,
loads no model, opens no browser, and cleans up its private Windows process job.
New temp/cache/log files go under the ignored destination `tmp/`.

The helper **never deletes C:**. It writes a local receipt, source fingerprints
and short continuation note under `D:\Projects\horingsklar\tmp\relocation\`.
If copying is interrupted before environment recreation, inspect the destination;
`--resume` accepts only its own ownership marker and byte-identical existing
files. If interrupted during/after environment recreation, preserve both copies
and inspect the receipt/copied environment; do not blindly rerun or erase it.

After it prints `COPY VERIFIED`, open **D:\Projects\horingsklar** as the Codex
project/workspace and continue issue#2 using `tmp/relocation/CONTINUE.txt`.
The new session must first prove it can write/work in D:. Inspect Git/current
changes and the receipt; recompare the original source fingerprints before
cleanup, accounting for the intentionally recreated destination `.venv` (the
copied original remains under `tmp/relocation/copied-venv`). Do not remove C: if
there is new source work or any unexplained difference. Once verified, remove
only the resolved exact old checkout with native PowerShell `Remove-Item
-LiteralPath`, and record actual C: free space after cleanup. Never delete its
parent Documents folder or unrelated files. The user authorizes this cleanup;
no additional confirmation is needed once checks pass in a permitted workspace.

Observed before move: C: free3,325,612,032 bytes; D: free1,169,209,004,032 bytes.
The destination and D:\Projects were absent. The checkout contained17,807 files,
5,698,601,361 bytes before helper/cache additions, with no reparse points. These
counts are observations, not fixed expectations for the later copy.

The Qwen3-8B Q4_K_M5,027,783,488-byte file and b12110 Vulkan archive match their
existing SHA-256 pins. Existing historical CPU assets remain in the checkout.
The authenticated app shutdown succeeded, model status was not loaded, and its
health endpoint subsequently refused connection. No unrelated process was killed.
No prototype completion/reservation exists; Task001 remains consumed/rejected.
The helper does not initialize/reset either allowance or journal.

Outside the checkout, the clearly named Høringsklar Downloads/Documents files
are small review/workflow archives/documents (roughly4MB in total), plus the
historical extracted review folder. No additional large model/runtime was found
in that top-level inventory. They are not needed to load the downloaded product
model and remain untouched; the repository already owns its byte-preserved review
references. Do not move unrelated Documents/Downloads content.

## Resume the actual product after verified move/cleanup

- Stay on `feature/working-prototype`, existing open unmerged PR#3:
  https://github.com/anderssonxq/projectinwork/pull/3. Connector-verified pushed
  head was `0df5a2a3cae6ec43f650a7e31d888d4d4103ddca`. Preserve later local work.
- The fetched `github/feature/demo-evaluation-pack` is
  `a7fde610312b7f6da6d3c8f8f9fe9a8c26dcd362`. Inspect and merge it normally from
  D:, preserving both histories and product changes. Do not repeat network probes.
- Update active README/WORKFLOW/STATUS paths to D: once it is the actual checkout;
  preserve historical evidence paths. Product paths already derive from the
  checkout; product startup configures ignored local temp/package/model caches.
- Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then open
  http://127.0.0.1:8501 manually. The user already confirmed the earlier interface
  works manually; browser automation had failed, so do not retry failing Edge
  launches. No automatic browser opening.
- Fix the example runner's selected-example exit criterion before interpreting
  a one-example exit2; or use the full set. Execute the real Qwen3 path in
  development mode, preserve the ONE20-request allowance, inspect at least three
  distinct useful cards and actual Vulkan offload/timings, with bounded CPU
  fallback if needed. No product real inference has yet been executed here.
- Commit local checkpoints, push only via permitted transport, update existing
  PR#3 only for verified pushed changes. If still blocked, exact host command:
  `git -C "D:\Projects\horingsklar" push github feature/working-prototype`.

Checks executed during preparation: three artificial filesystem regression
tests and17 existing product/HTTP tests passed. The real relocation, destination
venv, D: health and C: cleanup remain unexecuted until the host helper/new session.
