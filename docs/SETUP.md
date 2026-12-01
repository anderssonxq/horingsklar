# Windows setup and restart

Use the integrated [exam version](https://github.com/anderssonxq/projectinwork/tree/exam) after release. Before the tag exists, use this private candidate to review the same instructions. Extract the whole checkout to a writable directory. The development branch named in historical records predates paper integration.

[Paper PDF](../paper/horingsklar-exam-draft.pdf) · [Overleaf source](../paper/horingsklar-overleaf.zip) · [Fixed evaluation](CURRENT-PRODUCT-EVALUATION.md) · [Recorded checks](../paper/CANDIDATE-CHECKS.md) · [Verification ZIP](../evidence/exam-verification/candidate-checks.zip) · [Evidence access](EXAM-EVIDENCE.md)

Prerequisites: Windows x64, Windows PowerShell 5.1+, and accessible **CPython
3.11–3.14 x64 with pip, venv and ensurepip** (for example a normal python.org
installation). Reopen CMD after installing Python. A Store alias or denied
executable is insufficient. Codex, Claude and Git are not runtime prerequisites.
Allow about **6.1 GB free initially** (the launcher computes/checks current
headroom); the model alone is **5,027,783,488 bytes**. More space is needed for
saved runs and caches. Use 16 GB+ RAM; GPU acceleration needs a working Vulkan
driver and enough device memory for the model/context. Other GPUs are not certified.

From Command Prompt, in the extracted folder:

```bat
start-horingsklar.cmd
```

Double-clicking the same file also works. Failures remain visible with a pause.
From PowerShell use:

```powershell
.\start-horingsklar.cmd
```

The **same command on later starts** reuses the environment and verified assets.
Open the printed loopback URL, normally **http://127.0.0.1:8501**. The launcher
does not force a browser, fetch a notice, or generate an answer. Stop with Ctrl+C
in its console while idle. No unrelated process is killed. If the port is in
use, reuse the existing app or explicitly choose `--port 8502`.

The entry point locates files relative to itself, selects an installed Python,
creates `.venv`, installs `requirements.txt`, verifies/downloads pinned weights
and runtime archives, and starts the ordinary presentation app. Downloads print
progress, use bounded requests, and preserve partial files. Temporary data and
pip caches go under project `tmp/`. It does not install system software or
persistently change PATH, execution policy, drivers or GPU settings.

Explicit Python choice (CMD; only needed if discovery cannot find your install):

```bat
set "HORINGSKLAR_PYTHON=C:\Path\To\Python312\python.exe"
start-horingsklar.cmd
```

PowerShell equivalent: `$env:HORINGSKLAR_PYTHON='C:\Path\To\Python312\python.exe'`.
An existing healthy project environment is reused regardless of this override.
If an old/copied `.venv` cannot run, it is preserved; rename it yourself before
trying again. Pip/network failures report incomplete setup; rerun after fixing
access. A hash mismatch preserves the differing file: inspect/quarantine it
explicitly, then rerun. Do not bypass hash validation. No successful-setup claim
is printed until dependencies and all required assets pass.

## Backend and verified cache choices

```bat
start-horingsklar.cmd --backend vulkan --device Vulkan0
start-horingsklar.cmd --backend cpu
start-horingsklar.cmd --setup-only
start-horingsklar.cmd --help
```

`auto` selects the first **actually enumerated** Vulkan device, with a bounded
CPU startup fallback. `--device` accepts an enumerated ID or a unique device-name
substring; explicit Vulkan/device failure is reported rather than silently
changing to CPU. No vendor/model-name requirement remains. The actual runtime
backend/device is recorded after model loading; `/api/model` reports it with
local authentication. A ready website or downloaded archive alone proves no GPU
inference. On 27 November the live suite used Vulkan0 / AMD Radeon RX 6950 XT.
Other vendor enumeration and explicit CPU selection have focused mechanical
checks; this task did not run CPU completions or certify other GPUs.

For an existing **trusted, verified asset cache**, point to its root:

```bat
start-horingsklar.cmd --asset-cache "E:\Hooringsklar cache"
```

Its relative layout is `model-assets/prototype/` with the pinned GGUF, LICENSE
and README.md, and `runtime-assets/prototype/` with pinned Vulkan/CPU ZIPs.
The older `runtime-assets/task001/` CPU archive is also recognized. Weights and
archives are hash-checked and copied, never linked or altered in the cache.
Cache copies use an exclusively owned staging file, verify its complete size and
hash, then promote without overwriting an existing destination. A handled copy
interruption removes only that attempt's staging file; the same command can retry
without a truncated final asset. An abrupt OS/process kill may leave a uniquely
named staging file; later attempts do not overwrite it or mistake it for an asset.
License/readme are metadata, not cryptographically pinned content. `--backend
cpu` omits Vulkan downloading. `--offline` disallows asset/network downloads;
fresh offline dependency installation additionally needs compatible wheels in
`tmp/cache/wheels/`. It is not a claim that public-notice fetching works offline.

## Historical setup observations

Verified isolated export: `tmp/First run with spaces 20261127`, initially without
`.git`, `.venv` or `runs`. Independent CPython 3.12.10 x64 was prepared from the
installed Store distribution, separate from Codex. Actual pip installed pypdf
7.1.0/tzdata 2026.6. Model/runtime assets were explicitly copied via the verified
desktop cache: **a cold multi-GB network download was not tested**. Missing-Python
and blocked-pip failures, recovery, two ordinary CMD starts, occupied-port rejection,
idle authenticated shutdown/restart, bundled fixtures and PDF extraction passed.
The no-Git export's default evaluation made zero completions. Its own independent
Python also loaded the verified Vulkan model successfully, then closed it with
zero completions; this separately checks first-use runtime extraction/loading.
Details are in
[the full current-product output](../evaluation/results/20261127-full.json).

The included synthetic notice and three-page PDF require no imported evidence.
Saved real demonstration results are optional and remain clearly labelled backups.
For repeatable current-product checks see [CURRENT-PRODUCT-EVALUATION.md](CURRENT-PRODUCT-EVALUATION.md).

Closeout acceptance at committed source `ddbb40a5ba9e624cb61751b68b7503a9a6367979`
used a second, genuinely fresh no-environment/no-runs export. Its CMD setup and
actual browser notice/PDF actions succeeded on Vulkan0: **20.343s / two completions**
for the normal synthetic notice, **2.703s / one completion** for the supported
synthetic PDF question. Actual displayed sources, PDF-side 2 link, downloaded
results and refresh were checked. Assets again came from the explicit verified
cache. See [acceptance evidence](../evaluation/results/20261127-acceptance.md);
these two observations do not establish general accuracy or other GPU support.
