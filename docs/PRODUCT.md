# Local working-prototype path (issue #2)

This is the reusable product path, separate from the preserved Task001 one-shot
experiment and Task002 offline reassessment. Work branch: `feature/working-prototype`.
The app is implemented; actual Qwen3 execution remains blocked pending the host
downloads described below. Baseline and artificial test results are not live Qwen results.

## Windows setup and launch

In ordinary PowerShell, from `C:\Users\Brage\Documents\horingsklar`:

```powershell
py -3.12 -m venv .venv # only if the project environment does not already exist
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe scripts/download_prototype.py
.\start-horingsklar.cmd
```

The CMD launcher uses the project environment and prints `http://127.0.0.1:8501`.
Open that URL manually in your normal browser. Neither launcher automatically
opens Edge or another browser. An earlier startup check used `--open-browser`;
the user reported Edge breakpoint errors, so automatic opening was removed.
No browser/profile/driver settings were changed and no user browser was killed.
It does not need PowerShell script execution permissions. A `.ps1` launcher and
`scripts/setup-prototype.ps1` downloader are also supplied for hosts permitting
scripts; do not change managed execution policies to run them. For no automatic
browser opening, you can also run:

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m horingsklar.product_web
```

No new web framework dependency is needed. The interface uses the standard
library's loopback HTTP server and local HTML/CSS/JavaScript, without a CDN.
`tzdata` remains the Windows timezone dependency. Downloading does not launch the
runtime, reserve a completion or run a model. Downloads retain partials, resume
only an exact range, verify pins and preserve differing existing files. Allow
about 6 GB free disk for the weights/runtime. Weights/binaries stay ignored.

## Use

Select **Bibliotekplan**, inspect the labelled synthetic text, confirm that it is
synthetic, and click **Analyser høring** once. Default mode is the actual local
model, not the deterministic baseline. Inspect the deadline, separate meeting,
audience, exact source links and review warnings. Download Markdown or JSON.
Then choose another example or paste/edit a different notice and confirm its
input kind. Edits clear the previous result. Downloading/opening evidence does
not send another completion. Cancellation interrupts the owned runtime; a later
deliberate request starts a fresh runtime. A successful model stays loaded across
requests, with prompt caching/context history reuse disabled.

For a real excerpt, select that input kind and supply the actual public HTTPS
source, publisher, capture date, reviewer/date, terms and rights basis. Confirm
the five human checks yourself. Do not paste personal data. Automatic pattern
checks are only a limited backstop, and the program never fetches that URL.
Admitted real runs and downloaded JSON contain the excerpt; keep them private.
Rejected input text is not saved. All outputs remain review drafts.

The separately labelled **Deterministisk referanse** needs no model. It is useful
for checking the UI while downloads are pending, but is never an automatic
fallback and may miss differently worded deadlines. Model failures show no
successful card. Optional diagnostics identify the failure and run metadata.

## Pinned execution and bounds

`config/prototype-model.json` records official URLs, revision, size and SHA-256:

- Qwen/Qwen3-8B-GGUF, revision `7c41481f57cb95916b40956ab2f0b139b296d974`,
  `Qwen3-8B-Q4_K_M.gguf`, 5,027,783,488 bytes.
- llama.cpp b12110, source `cd959bae99ff4bed22bef2604f45241c09bbb8c8`;
  official Windows x64 Vulkan preferred for RX6950XT, verified CPU archive fallback.
- One bounded Vulkan startup attempt, then the same model on CPU. No drivers,
  source build, substitute small model, paid service or cloud inference.
- Thinking explicitly disabled by template kwargs and checked in the actual
  formatted prompt. Native `/completion` receives the exact counted token IDs.
- Context 8192, measured complete prompt at most 6144, generation at most2048,
  seed42, temperature0.2, at most8 threads, one slot, one active request.
- Startup/preparation each bounded120s, generation600s. Stop button, root `STOP`
  file and `HORINGSKLAR_STOP=1` are checked while waiting and between stages.
  Cleanup terminates only the process tree assigned to this app's Windows job.

The model sees exact quotes/contexts and all evidence candidates, with required
date-ID object keys. It selects roles and support, while code resolves facts,
unknowns, calendar calculations and rendering. Unsupported subjects remain
unknown. Duplicate JSON keys, unsupported IDs, incomplete coverage, runtime
accounting/sampling inconsistencies, actual prompt-cache reuse and truncation
are rejected. Slot-history `tokens_cached` is not confused with actual reuse
`timings.cache_n`. Actual context comes from `/props` and the bound slot.

Each deliberate action gets one completion, never an automatic retry. The app's
ordinary launch has **no lifetime request cap**. Autonomous development must use
`--development` or `scripts/run_product_examples.py --live`: they share ONE
durable20-request allowance in `task-state/prototype-development`, consuming
exclusive reservations before dispatch, including failures/uncertain delivery.
Do not delete/reset it. Task001's historical consumed journal is never reused.

## Checks and artifacts

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p 'test_product*.py' -v
& .\.venv\Scripts\python.exe -X utf8 scripts/check_checkpoints.py B
# Only after verified assets, inside the remaining shared development allowance:
& .\.venv\Scripts\python.exe -X utf8 scripts/run_product_examples.py --live
```

The first commands use offline/artificial tests, no real inference. Product
runs save admitted packet, ledger, prompt/schema, exact runtime/token evidence,
raw response before validation, decision/result/card, metadata and manifest in
`runs/product/<unique-id>/`. Failures retain honest bounded evidence and no
displayed success. Runtime logs are under `runs/product-runtime/` (private,
ignored). Tests/mocks are explicitly artificial. No genuine product-model sample
has yet been produced in this environment. HTTP smoke observations are in
`runs/product-http-smoke.json`; existing gate logs retain their actual commands.

The implementation machine reports32 GB RAM, Ryzen7 7700X (16 logical CPUs),
and about14 GB free disk. GPU offload/free VRAM cannot be claimed before the
official Vulkan binary reports the device and successfully loads these weights.
The app is local-only and intended for one workstation/user, not a hosted service.
One source, limited catalogue/ledger coverage, manually reviewed input only;
model accuracy, speed benefit and user benefit remain unvalidated. Human browser
interaction and at least three distinct live-model cards remain required before
claiming product completion. No historical results or annotations are relabelled.
