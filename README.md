# Høringsklar — from consultation notice to overview

Paste a link to an official Innlandet consultation notice to get a short Norwegian summary, the response deadline, submission instructions, meeting details and passages you can check against the source. Review every draft before using it.

## Exam submission

Open the [public exam tag](https://github.com/anderssonxq/horingsklar/tree/exam) for the published submission. The relative links below open the files in this checkout.

- [Read the paper (PDF)](paper/horingsklar-exam-draft.pdf) or [download its complete Overleaf source](paper/horingsklar-overleaf.zip).
- [Install and start the Windows application](docs/SETUP.md). Choose **Prøv et eksempel** to try a supplied notice.
- [Run the fixed product evaluation](docs/CURRENT-PRODUCT-EVALUATION.md). The default run uses synthetic inputs and sends zero model requests.
- [Inspect the executed checks](paper/CANDIDATE-CHECKS.md) and [download their verification supplement](evidence/exam-verification/candidate-checks.zip).
- [Find public inputs and the index of course-only evidence](docs/EXAM-EVIDENCE.md).

## Start on Windows

Extract the complete project to a writable folder. You need Windows x64, PowerShell 5.1+ and an accessible x64 CPython 3.11–3.14 installation with pip and venv. The launcher creates its own environment. You do not need Codex, Git, a copied `.venv` or previous runs.

Double-click the launcher, or run this in Command Prompt from the project folder:

```bat
start-horingsklar.cmd
```

From PowerShell in the same folder:

```powershell
.\start-horingsklar.cmd
```

Open the address printed by the launcher, normally `http://127.0.0.1:8501`. Setup installs `requirements.txt` in the project environment and downloads and verifies the pinned Qwen3 and llama.cpp assets as needed. Allow at least 6.1 GB free for first setup. The model alone is 5.03 GB. Later starts reuse verified files. Startup leaves the browser and analysis under your control. Use `--backend cpu` to select CPU or `--backend vulkan --device Vulkan0` for an enumerated GPU. See [setup, troubleshooting and verified asset caches](docs/SETUP.md).

## Make a notice overview

1. Paste a consultation article link from **innlandetfylke.no** and select **Hent høring**. One supported notice is [fv. 33 Skreia–Bilitt](https://innlandetfylke.no/politikk/horinger/horing-fv-33-skreia-bilitt-i-ostre-toten-kommune.82893.aspx).
2. Review the editable text. You can expand it to full width. The app fills in the title, publisher, actual source URL and retrieval time. Remove any identifying personal information.
3. Select **Bekreft og lag oversikt** once to confirm your review of that exact text revision. Read the summary and deadline, then follow the numbered references to check the evidence. Download the card as Markdown, JSON or a calendar file (.ics).

For a local example, select **Prøv et eksempel** and choose a synthetic notice. Choosing it does not start analysis. After an analysis the input collapses. **Endre** reopens it and **Ny høring** starts with a blank URL field. The card distinguishes missing information from passages withheld as evidence of a current request or offer.

The overview covers the notice page only. The app does not follow article links or download attachments. Its [official-source policy](config/official-sources.json) accepts public HTML notices under `/politikk/horinger/`. It rejects other hosts, PDFs, private destinations, unsuitable pages and oversized pages. It does not silently truncate them. URL parameters are retained and TLS verification is enabled.

**Lim inn tekst i stedet / prøv et eksempel** provides the secondary input routes. A manually supplied real excerpt still requires its provenance checks. A normal URL user confirms the reviewed preview without filling out five attestations or R1/R2 codes. The app records the fetch and review separately. Confirming a preview says nothing about usage rights or the correctness of an answer.

Refreshing the same browser tab restores the preview, active analysis or saved card without another model request. Editing clears the old result and invalidates the confirmation. The browser stores a random key and revision; the text stays in application memory. Restarting the app ends session recovery. Saved analyses remain local and Git ignores them.

### Read the result

An analysis uses up to two sequential local requests. The first selects facts and relevant passages. When suitable passages are available, the second receives only those passages and writes the short Norwegian summary. Code attaches the actual source passages. If the summary fails, validated facts remain available with a labelled source excerpt. There is no automatic retry or silent baseline replacement.

A source ID lets you check a claim. It does not prove the claim is true. If no feedback request is extracted, the card refers you to the notice. Unspecified years, times and audiences remain unknown. A general request for comments can appear without a separate list of questions. The card separates individual conversations from public meetings and places secondary qualifications in the details. For repeated facts, it shows one primary passage with further occurrences available to open. If the summary merely repeats the validated deadline, the card omits the repetition. JSON retains the original wording and the editorial reason.

The deadline and next upcoming event appear first. Norwegian dates include relative times calculated with the current Europe/Oslo clock, available under **Analysemetode**. A calendar download for a date without a time uses a labelled all-day marker. It does not supply a 23:59 cutoff. Missing or ambiguous dates produce no entry. Downloads do not modify an external calendar.

## Ask a question about one PDF

In **Spør ett PDF-dokument**, choose **Prøv syntetisk PDF**, enter a question under **Hva vil du finne ut?** and select **Spør valgt PDF** once. The answer includes exact quotations and links labelled **PDF-side N**. These count physical pages from one; PDF page labels appear separately. The PDF answer leaves the notice overview’s fields unchanged.

For your own file, open **Velg en lokal PDF og gjennomgå den**, select the original file and choose **Klargjør PDF for gjennomgang**. The app prepares a local copy with neutral document metadata when needed. Select **Åpne nøyaktig PDF som skal brukes** and review the whole file, including images, for identifying personal information, usage rights and coverage. Then select **Bekreft og bruk denne PDF-en**. Supported files need no external metadata editing. Preparation alone cannot establish privacy clearance. You can describe an excerpt and map its pages to the original PDF. The app never confirms review for you.

Limits are 20,000,000 bytes, 200 pages, 1,000,000 extracted characters in total and 60,000 characters per page. Preparation and extraction share a 60-second deadline. PDF stream complexity is also bounded. Page text opens on demand, and errors identify the limit reached. The app accepts local text PDFs; it does not fetch remote PDFs, perform OCR or interpret maps and table relationships. Loading, refreshing, opening a source page and downloading JSON use zero completions. Each submitted question uses at most one. See [larger PDFs and synthetic verification](docs/LARGER-PDF.md).

## Recorded checks and demonstrations

The fv. 33 notice took **0.422s** to fetch and **44.266s** to analyse, including startup. The source-linked summary covered road width, curvature, ditches and the roadside terrain. A synthetic library notice took **10.500s**. The deadline, meetings, case reference, feedback request and submission instructions were checked against the respective texts.

The [fixed synthetic suite and commands](docs/CURRENT-PRODUCT-EVALUATION.md), [November results and limitations](evaluation/results/20261127-results.md) and [final desktop results](evaluation/results/20261201-final/README.md) describe the evaluation. The default command sends no completions. Live evaluation requires explicit `--live` opt-in.

For a demonstration, see the [operator guide and saved examples](docs/DEMO-GUIDE.md). Running `python -m horingsklar.saved_demo --port 59003` serves a separate read-only local viewer. The examples are labelled as saved results. Viewing them makes no model request or network source fetch. The university’s live-workflow requirement is separate from showing saved results.

Headless Edge checks covered desktop, narrow and projector-sized layouts using saved results and synthetic URL fetching. Keyboard source navigation, downloads, editing and confirmation, reconnection and fetch cancellation were checked without new model calls. Physical projection, screen-reader operation and import into external calendar applications were outside those checks.

The 14 November instruction removed the lifetime quota for product development. The [current policy](config/product-development-policy.json) and append-only accounting preserve the original header and all 20 attempts. Historical experiment limits and saved results remain intact. See the [product status](docs/STATUS.md) and [product guide](docs/PRODUCT.md) for contracts, checks and limitations. The system uses the pinned model, runtime and catalogue, with no training or paid inference.

## Historical foundation documentation

The following Phase1/v2/Task001 instructions describe the preserved earlier paths;
their no-frontend/no-model statements do not describe the new opt-in product UI.

### Phase 1

Opt-in v2 is now available via `run-v2`. See [v2 contract](docs/v2-contract.md)
and [checkpoint A/B commands and limitations](docs/checkpoints-ab.md). The new
baseline is `deterministic-v2-1`; supplied synthetic proposals use the same ledger
and factual resolver. Neither path invokes a model. Run
`python scripts/check_checkpoints.py B` for the combined development gates.

The focused repairs from the independent review of `23c7cdb` are documented in
[review-repairs.md](docs/review-repairs.md). Run
`python scripts/check_review_repairs.py` for the unit suite, both acceptance
procedures and the supplied synthetic probes. Historical scoring now rejects
malformed/unsupported v1 result contracts and records invalid attempts separately.
Independent date/time representation (R4) remains next-phase work.

An offline, deterministic consultation-intake assistant for Innlandet. A manually
prepared UTF-8 JSON packet produces a Norwegian **review draft**, exact evidence
spans and machine-readable processing artifacts. This is a fresh implementation,
independent of Air Brief. No model, network request, website frontend or database
is used. Exactly **one source** is supported; two sources are explicitly rejected.

The synthetic normal example yields a useful card with response deadline,
separate meeting and publication dates, consultation audience, case reference and
provisional subject. Missing years and times are never filled in. User benefit
and model advantage remain unvalidated hypotheses.

### Historical Phase 1 setup on Windows (PowerShell)

Use Python 3.11 or newer. With a normal Python installation:

```powershell
# Run from the extracted project root.
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
$python = '.\.venv\Scripts\python.exe'
& $python -m unittest discover -s tests -v
& $python scripts/check_phase1.py
```

`tzdata` is the only runtime dependency on Windows: it supplies IANA timezone
data to the standard-library `zoneinfo`. The application itself works offline
after setup. On systems with an installed IANA database no package is needed.
No models or PDFs are downloaded. The supplied assignment PDF was read during
development using an existing `pypdf`; PDF tools are not application dependencies.

The historical Phase 1 checks used a managed Python 3.12.14 interpreter.

The managed runtime already includes timezone data. A subsequent checkpoint task
created a fresh project `.venv` with this interpreter. Online pip installation was
blocked by socket permissions; an explicitly documented offline copy of tzdata
2026.5 into the venv passed dependency checks and all acceptance tests. The managed
environment was not changed. Independent online installation was unverified at that checkpoint;
see [checkpoint evidence](evidence/phase1-checkpoint/README.md).

### Run and verify one historical packet

```powershell
$run = & $python -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00' --out runs | ConvertFrom-Json
$run.directory
Get-Content -Encoding UTF8 (Join-Path $run.directory 'card.md')
& $python -m horingsklar verify $run.directory

# Uncertainty, not an invented year:
& $python -m horingsklar run fixtures/missing_year.json --clock '2026-11-05T12:00:00+01:00' --out runs
# Expected rejection (exit 2):
& $python -m horingsklar run fixtures/real_review_pending.json --clock '2026-11-05T12:00:00+01:00' --out runs
```

`run` exits 0 for produced drafts (`ready_for_review`, `needs_review`, `abstain`),
2 for rejected/stopped runs, and 1 for command/storage failures. `verify` exits 0
only on mechanical success and 1 on failure. Always inspect the JSON status:
exit 0 is not a claim of completeness or publication approval.

Every invocation creates a new timestamp-plus-random-ID directory. Completed runs
contain `packet.json`, `ledger.json`, `decision.json`, `result.json`, `card.md`,
`metadata.json`, and `manifest.json`. Rejected input is not copied into run logs;
before-admission failures save only fixed failure codes and processing metadata.
Failures after admission preserve already-admitted artifacts and stage progress.
Input files supplied by the caller are never deleted or rewritten.

`scripts/check_phase1.py` executes the development suite, normal CLI run, saved
verification, an intentionally altered **copy** that must fail verification,
missing-year run and verification, pending-review rejection, two-source rejection,
and an environment stop request. It saves exact argv, exit codes, stdout, stderr,
and summary in a new `runs/phase1-*` directory. It is a development acceptance
procedure, **not** the final frozen experiment or independent human-labelled test.

### Phase 1 stop controls

Create a file named `STOP` in this project root, or pass `--stop-file PATH`, or:

```powershell
$env:HORINGSKLAR_STOP = '1'
& $python -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00'
Remove-Item Env:HORINGSKLAR_STOP
```

The condition is checked before input is read and between all stages (six checks
on a successful run), and during saved verification. A running stage finishes
before the next check; this is cooperative stopping, not a measured hard realtime
guarantee. The application bounds bytes, source length, line length and candidate
count. These controls are **not an OS sandbox**. The process retains the executing
account's filesystem permissions. There are no model calls or token costs.

### Human annotations (added after the Phase 1 checkpoint)

Use `annotation-template`, `annotation-check`, `annotation-agree` and
`annotation-compare` through the same `python -m horingsklar` CLI. See
[independent R1/R2 instructions](docs/annotations.md). Templates have no parser
answers. Reviewers may cite any exact source span; agreement requires supplied
human adjudication even when the two records match. Completed development fixtures
are explicitly artificial. Genuine annotations and their evaluation remain pending.

`scripts/check_annotations.py` exercises that workflow without model calls;
`scripts/inspect_ledger.py` records the bounded candidate-retention inspection.
The Phase 1 acceptance script is still the normal regression entry point and now
also discovers the annotation tests. [Ledger readiness](docs/ledger-readiness.md)
explains the existing model-interpretation boundary without changing the baseline.

### Earlier layout and further documentation

Task 001's separately authorized development preparation is documented in
[the development record](docs/TASK001.md). Its non-generating `qwen-prepare`
command retains a setup blocker while pinned assets/runtime checks are missing.
Mock adapter/replay checks perform zero real inference. Existing v1/v2 commands
and annotation contracts retain their behavior.

The later live CPU continuation performed exactly one synthetic Qwen completion
and retained a validator rejection. Its original budget is exhausted. The live
backend, evidence, actual counts/timings and response-field limitations are in
[the development record](docs/TASK001.md). No accepted real-model card or accuracy
result is claimed; ordinary v1/v2 behavior remains covered by the regression gates.

Task002 adds an [offline saved-response audit](docs/TASK002.md). Its versioned
native accounting/context correction accepts the recorded runtime shape, then
the unchanged strict adapter rejects the unchanged proposal for temporal coverage.
The original Task001 verdict and consumed budget are preserved; no new inference
or accepted card is authorized or produced.

- `horingsklar/`: small modules for admission, ledger, interpretation, resolution,
  rendering, run orchestration, verification and CLI.
- `fixtures/`: 12 original agent-authored development packets. The
  `real_review_pending` packet contains synthetic text and deliberately exercises
  the real-input gate; it is not an actual reviewed real excerpt.
- `tests/`: standard-library `unittest` development regressions.
- `scripts/`: fixture regeneration and executable acceptance demonstration.
- `docs/packet-format.md`: exact input contract, human prerequisites and hashes.
- `docs/architecture.md`: stage responsibilities, limitations and catalogue.
- `docs/implementation-status.md`: phase boundaries, observed execution and
  course-deliverable gaps.
- `docs/annotation-status.md`: checkpoint, reproduction and annotation implementation evidence.
- `evidence/`: selected versioned synthetic run evidence, retaining original `runs/` copies.
- `runs/`: local generated evidence, excluded from Git; retain explicitly selected
  synthetic evidence when preparing the eventual submission.

Phase 1 had no configured remote and remained private. The later integrated release is available at the public exam link above.
