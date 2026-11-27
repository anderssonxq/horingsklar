# Current product checks — 27 November 2026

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
