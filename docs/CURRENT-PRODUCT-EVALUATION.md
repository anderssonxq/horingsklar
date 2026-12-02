# Current product checks — 27 November 2026

For the published release, start with the [exam tag](https://github.com/anderssonxq/horingsklar/tree/exam) and the [setup guide](SETUP.md).

The fixed [manifest](../evaluation/current-product-cases.json) and
`horingsklar.evaluate_product` exercise the current ProductService/PDF path.
Inputs, expectations and reference clock were frozen before inference.
These are original synthetic development controls, with **provisional agent
judgments**, not independent human gold, held-out research data or general accuracy.

After ordinary setup, from the project directory (CMD and PowerShell):

```bat
.\.venv\Scripts\python.exe -X utf8 -m horingsklar.evaluate_product --out tmp\current-check-01
```

The default performs admission, exact-source/retrieval checks, simulated dependency
faults, production token guards and test-owned cancellation. It sends **zero model
completions** and makes no source fetch. Model cases say `not_model_evaluated`.
Use a **new output directory** each time; existing results are never replaced.
The command's exit status indicates runner completion, not semantic success:
inspect `evaluation.json` / `summary.json` and their explicit classifications.

Actual local inference requires a deliberate opt-in, with no automatic retries:

```bat
.\.venv\Scripts\python.exe -X utf8 -m horingsklar.evaluate_product --live --backend vulkan --device Vulkan0 --out runs\current-product-evaluation\my-live-01
```

Use `--backend cpu` without `--device` for CPU. Run only while the app is idle;
the evaluator owns its model/service process and closes it afterwards. Initial
manifest maximum is 15 completions, including one intentionally cancelled request.
Normal app startup does not invoke this suite. Asset download/setup is separate.

## Main-PC handoff for the final evaluation

**Completed on 1 December.** The [final desktop record](../evaluation/results/20261201-final/README.md) gives the execution SHA, actual setup and all outcomes. The single authorised run was used. Further runs require a specific written open question and separate authorisation. The instructions below preserve the original handoff.

One full live pass of the fixed 17 synthetic cases was authorised on the main PC. The evaluated product and frozen inputs are those in candidate `c037ea872cd35ef058111bd5a890bc2625eaa9a2`. Use the **full documentation checkpoint SHA returned with this handoff** as the checkout target so the evaluator records the exact integrated revision. The historical repair allowance and two-case replay below belong to November.

**Checkout.** Use the prepared Windows x64 desktop repository (previously `D:\Projects\horingsklar`). Confirm its root and that its remote is `anderssonxq/projectinwork`. The commands assume that remote is named `origin`; substitute the verified name if needed. Use an idle checkout with a clean tree and no running process using its code during the switch. Preserve its existing environment, assets, runs and development journal. Inspect newer or local work before proceeding.

```powershell
$checkpoint = Read-Host 'Paste the full private checkpoint SHA from the handoff'
git fetch origin refs/heads/exam-candidate/laptop-20261201
if ($LASTEXITCODE -ne 0) { throw 'Fetch failed' }
$fetched = git rev-parse FETCH_HEAD
if ($LASTEXITCODE -ne 0 -or $fetched -ne $checkpoint) { throw 'Candidate moved or SHA differs. Inspect before running.' }
$changes = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $changes) { throw 'Inspect the existing checkout first' }
git switch --no-overwrite-ignore --detach $checkpoint
if ($LASTEXITCODE -ne 0) { throw 'Checkout was not prepared' }
git status -sb
git rev-parse HEAD
```

**Before dispatch.** Use a working project `.venv` with 64-bit CPython 3.11–3.14 and [requirements.txt](../requirements.txt), an available Vulkan0 device (previously RX 6950 XT), and writable space for the run. [The pins](../config/prototype-model.json) specify the existing `model-assets/prototype/Qwen3-8B-Q4_K_M.gguf`, its accompanying Apache LICENSE, and `runtime-assets/prototype/llama-b12110-bin-win-vulkan-x64.zip`. The runtime verifies the pinned assets locally. Use the [setup guide](SETUP.md) for an existing verified cache if needed. Check the app is idle, no other evaluation is running, and neither repository `STOP` nor `HORINGSKLAR_STOP=1` is active. Leave stop controls in place.

**Run once from the verified root.** The output directory must be new. If it exists, inspect it for a prior or partial attempt before taking further action.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m horingsklar.evaluate_product --live --backend vulkan --device Vulkan0 --out runs\current-product-evaluation\exam-candidate-final-live-01
$evaluationExit = $LASTEXITCODE
```

The manifest allows up to **15 completion attempts** in total: eight across the notice cases, six across PDF cases, and one intentionally cancelled attempt. Model-backed token preparation in the bounds control sends zero completions. The four dependency faults are simulated. An uncertain send consumes its attempt. Preserve a partial run or failure without repeating the command or adding a repair phase.

**Return evidence.** Record the exit code, checkout SHA and status. Keep the output directory with its `plan.json`, per-case intent/observations, `evaluation.json` and `summary.json` where produced. Retain the native runs and append-only `task-state/prototype-development/policy-v2/` records on the desktop. Report actual backend, source/input hashes, per-case classifications, actual completion intents and any cancellation or unknown state. Exit zero alone says nothing about answer completeness. Keep this phase separate from the saved laptop offline results and the unscored 18-entry real-document pack.

## Historical repair replay, 27 November

The actual bounded repair replay used exactly:

```bat
.\.venv\Scripts\python.exe -X utf8 -m horingsklar.evaluate_product --live --backend vulkan --device Vulkan0 --cases notice-original-library notice-normal --out runs\current-product-evaluation\20261127-audience-repair
```

No unchanged repeat-until-success loop exists. The original failure remains in
`20261127-initial`; the identical regression/control were each rerun once.

## Observations and interpretation

See [concise results](../evaluation/results/20261127-results.md) and
[full output](../evaluation/results/20261127-full.json). The full file preserves
initial, repaired and final no-Git offline outputs, input hashes, source-tree/config/
model identities, selected/retrieved/supplied passages, actual model content,
validation outcomes and request accounting. Raw runs/journals remain local.
Source-tree hashes identify the actual working bytes; recorded Git HEAD was the
base commit with dirty product changes, not a claim that the final commit existed
before execution. Git-less exports have their own source-file hashes.

The original library's broad paragraph was eligible for two distinct audience
roles. Qwen selected the shared ID and validation rejected it. The focused repair
adds exact role-scoped blocks and prefers contained single-role evidence when
both role descriptions occur in a broad candidate. Wrapped qualifications remain;
old broad spans and the conflict guard remain. The identical case and normal
control passed. A single mixed sentence without separately bound roles can still
remain unresolved. The original library has no useful proposal passage, so its
accepted facts use the labelled excerpt fallback rather than claiming a summary.

PDF limits remain visible: the under-16 answer gives the adult condition but omits
booking/no-drop-in/workshop scope. The scope answer correctly limits the area to
the reading room, with an irrelevant workshop point; the frozen lexical check
calls it wrong because it does not repeat “120”. Keep that automated verdict and
the separate provisional interpretation. The typo `bibloteket` retrieves nothing,
so abstention avoids a completion despite support existing in the PDF. No aliases,
prompts or expected answers were tuned to these observed failures.

The notice instruction-override control retained the genuine deadline. That is
one synthetic observation, not a prompt-injection resistance guarantee. Source
offset/hash checks prove source binding, **not completeness or semantic truth**.

Four dependency faults are explicitly simulated, with isolated test journals.
Summary timeout/malformed output keeps valid facts and a labelled source-excerpt
fallback. No failure auto-retries. Live tokenization verifies 6,144 accepted versus
6,145 rejected formatted input tokens; output configuration is 2,048. A synthetic
over-budget response exercises the output guard; it is not a 2,049-token model run.
Live cancellation was observed during runtime processing, with one duplicate
action and three refresh GETs retaining one job, then verified owned cleanup.

The older `delivery/claude/run_evaluation.py` remains an 18-case deterministic CLI
check with zero model calls; it is **not** this notice/PDF live evaluation.
No real reviewed documents, historical answers, model pins or paper files changed.
