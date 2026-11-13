# Local working prototype (issue #2)

The reusable notice ? Qwen3 ? validation ? Norwegian review-card workflow runs
at `D:\Projects\horingsklar`. The verified old C: duplicate is removed. This
product path is separate from preserved Task001/Task002 and their consumed
historical journal. Work branch: `feature/working-prototype`, existing PR #3.

## Launch and use

The current interface recovers a running or completed analysis when the same
browser tab refreshes. It restores input/method and reconnects to existing
progress, cancellation, evidence and downloads without sending another analysis.
Edits detach the old card. Only opaque IDs and a revision go into browser
session storage; drafts stay in the current app process's memory. Closing that
browser session or restarting the app ends automatic recovery. Admitted saved
run files remain intact. An unavailable job or unacknowledged last edit is
explained explicitly; uncertain delivery is never retried automatically.

The model indicator checks actual process liveness/readiness on initialization,
after job updates, failure and cancellation, on reconnect/focus and periodically.
It distinguishes loading, loaded and not loaded, and shows unavailable status
when the app cannot be reached.

New saved Markdown cards and fresh downloads use the product renderer. They
include Norwegian review/uncertainty wording, a neutrally labelled emnekategori,
exact selected quotes with inline evidence anchors and separate deduplicated
context. The file works without neighbouring JSON files. Downloading from an
existing retained job renders a fresh export without modifying its original
card, result, decision or manifest. Structured downloads remain available.

In ordinary PowerShell:

```powershell
& "D:\Projects\horingsklar\start-horingsklar.cmd"
```

Open `http://127.0.0.1:8501` manually. No browser opens automatically. The CMD
launcher uses the recreated D: `.venv`; no execution-policy change is needed.
Both launchers derive paths from their checkout. Temp files, extraction,
downloads and package/model caches stay under the ignored D: project paths.

Choose **Bibliotekplan**, confirm that the labelled example is synthetic, then
click **Analyser h?ring** once. Inspect the deadline, separate meeting, audience,
case reference and exact source links. Download Markdown or JSON. Select or edit
a different notice for the next deliberate analysis. Edits clear the previous
card. Model mode is the default. A successful model stays loaded across requests,
with one slot, no conversation history and prompt reuse disabled.

For a real excerpt, supply the actual public HTTPS source, publisher, capture
and review dates, anonymous reviewer code, terms/rights basis and the five actual
human confirmations. Do not paste personal data. Automatic pattern checks are
only a limited backstop. The app never fetches the URL. Admitted excerpts remain
in private local runs/downloads; rejected raw input is not retained.

The separately labelled **Deterministisk referanse** makes no model calls and
never substitutes for a model failure. Failure/cancellation shows no saved card.
Stop interrupts only the owned runtime tree; a later deliberate analysis can
start a fresh runtime. Root `STOP` and `HORINGSKLAR_STOP=1` are also supported.
No automatic publication, submission or cloud inference exists.

## Existing assets and fresh setup

Reuse `.venv`, `model-assets/prototype` and `runtime-assets` already copied to D:.
No new download or environment recreation is needed on this workstation.
For a fresh checkout only:

```powershell
Set-Location D:\Projects\horingsklar
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe scripts/download_prototype.py
```

The official downloads are pinned in `config/prototype-model.json`:

- Qwen/Qwen3-8B-GGUF, revision `7c41481f57cb95916b40956ab2f0b139b296d974`,
  Q4_K_M, 5,027,783,488 bytes, SHA-256
  `d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785`.
- llama.cpp b12110, commit `cd959bae99ff4bed22bef2604f45241c09bbb8c8`, official
  Windows x64 Vulkan archive; verified historical CPU archive is the bounded
  fallback. Model/archive hashes, extracted member bytes, version and supported
  flags are checked before execution/loading. Differing assets are preserved.
- Thinking off, verified in the actual formatted prompt. Context 8192, measured
  complete prompt at most 6144, generation at most 2048, seed 42, temperature 0.2,
  at most 8 threads, one active request. Startup/preparation 120s each; generation
  600s. No automatic completion retry or response repair.

The RX 6950 XT was selected as Vulkan0. Native load logs confirm 37/37 layers
on GPU, model buffer 4455.34 MiB, KV buffer 1152 MiB and compute buffer 112.01 MiB.
The device API reports 16368 MiB total / 15569 MiB free; its free figure stayed
unchanged in a second process while loaded, so do not treat it as a reliable
post-load allocation measurement. See `evidence/product/vulkan-load.json`.
CPU fallback was unnecessary for the successful product runs.

## Actual retained product results

Latest wording checks: **Sykkelveg · kompakte datoer og merkekrav** and
**Miljøplan · kompakt dato uten år** are new original synthetic examples in the
interface. Compact day/month spelling is admitted without changing source text,
offsets or hashes; spaced/numeric/ISO forms still work. Explicit response-marking
instructions, with optional quotes or a reference/number label, admit a case ID.
Arbitrary bare numbers are not current references. Known cross-references remain
visible to the model but are excluded from current-reference choices and rejected
by the product adapter if returned. The model still selects an eligible ID or
none; no current reference is filled into the result by a baseline.

The actual HTTP model/validation/download path passed both examples on Vulkan:

- Sykkelveg: deadline 9 December 2026 at 14:30, separate 23 November meeting at
  18:15, current response-marking reference 2026/6421, distinct audiences;
  **22.094s**, including startup. Run `runs/product/20261113T203907428354Z-8f8d6fc0`.
- Miljøplan: “6.februar” retains missing year, absent time/audience, a separate
  28 January 2027 webinar at 16:45 and current reference 2027/258; **10.953s**.
  Run `runs/product/20261113T203929764075Z-1f409904`.

Two preceding real model cards selected the older citation despite correct date
extraction. They remain saved unchanged (requests 12/13) and are not counted as
useful successes. Prompt clarification alone did not fix that observed mistake;
the eligibility rule and adapter guard did. Requests 14/15 produced the useful
cards above. The model, runtime, catalogue/hash and output field structure stay
unchanged. Six wording regressions cover original spans, missing/invalid dates,
reference variants, negative/bare controls and current/cross-reference selection;
the HTTP regression exercises the new examples and exports without inference.
All 166 Python tests and the documented demo pass, including the later admission fix.

No admitted real excerpt with recorded human review was available. No real
notice was relabelled synthetic or supplied with invented confirmations; real
use remains behind the existing user review flow. These examples are development
checks, not evidence of broad real-world accuracy. Restart an older app instance
to load the new code and examples.

Four distinct synthetic notices passed through the actual CMD launcher and
HTTP analysis/poll/download routes on 13 November 2026:

- Library: deadline 1 December 2026 at 14:00, separate 20 November meeting and
  distinct consultation/event audiences; 22.469s including model startup.
- Transport: differently worded 15 December deadline at 12:00, 25 November
  webinar, current reference 2026/456 and separate attendees; 11.406s.
- Missing information: ?20. desember? retains unknown year, unspecified time
  and unspecified consultation audience; the meeting remains separate; 8.922s.
- Unsupported subject: 10 January 2027 deadline, absent time and unknown subject
  stay visible; 6.125s.

The same loaded model handled the sequential HTTP inputs. Real decoding measured
about 68?71 tokens/s. These are individual observations, not performance promises
or a model-quality study. `evidence/product/samples.json` records clocks, engine
fingerprints, token accounting, timings, original artifact hashes and the small
byte-preserved cards/packets/decisions/results. Full local model runs remain under
ignored `runs/product/`; logs under `runs/product-runtime/`.

Three earlier real responses were rejected and retained: conflicting audience
roles (twice) and a non-exclusion date with a reason. Prompt clarification and
structural role/reason constraints address these observed failures; the strict
validator still rejects them. ?V?r referanse? now yields an exact code-owned
reference span. No rejected answer was repaired or relabelled as successful.

The ONE durable autonomous allowance is **15/20 consumed** in
`task-state/prototype-development`. Never reset it. Task001 remains permanently
consumed and unchanged. Normal presentation launch has no lifetime request cap.
Codex development must use `--development` or the live example runner.
Every deliberate analysis action permits one completion. Polling, downloads and
repeated action IDs were checked to send no new completion. A missing synthetic
confirmation displayed an honest failure and consumed zero model requests.
Focused artificial tests cover cancellation, timeout and persistence failures.

## Reproduce checks

Focused presentation checks (no model calls):

```powershell
& .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p 'test_product*.py' -v
node --test tests/product_ui.test.cjs
```

Node is needed only for the controller tests, not for launching the app. Those
tests execute the shipped JavaScript with DOM/HTTP doubles and do not claim a
visual browser test. HTTP regressions cover recovery/cancellation, stale draft
ordering, server restart, process exit and new exports of recorded Qwen3 results.
The actual CMD launcher/session/download routes also passed a baseline smoke
check with zero model calls. Windows Computer Use could not connect to its
native pipe, so a human still needs to check refresh/progress/cancellation,
edited-input clearing, indicator wording, and downloaded Markdown visually.

```powershell
Set-Location D:\Projects\horingsklar
& .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -X utf8 scripts/check_checkpoints.py B
& .\.venv\Scripts\python.exe -X utf8 delivery/claude/run_demo.py
# Deliberate new inference only, inside the REMAINING shared development budget:
& .\.venv\Scripts\python.exe -X utf8 scripts/run_product_examples.py --live
# A selected subset is checked against that subset, without a three-result exit rule:
# ... scripts/run_product_examples.py --live --example transport
```

166 unit tests pass, including runtime accounting, exact reference/cross-reference
spans, observed invalid role combinations, action deduplication, sequential input,
stop/timeout, save failures and exclusive Windows port binding. The combined
checkpoint gate, both acceptance procedures, legacy semantic/contract diagnostics,
v2 checks and teammate demo/evaluation/harness pass. Those checks are synthetic
and do not add model calls. The teammate demo narrates historical Task001, not
these new product successes. All 67 historical size/hash pins still match.

## Limits and visual checking

The generated-ID privacy false positive is fixed. After validating the source
text and its complete SHA-256, admission derives the expected `notice_` ID and
exempts only an exactly matching root `packet_id` from the privacy scan. It does
not rewrite the ID, source, hashes or historical outputs. A similar-looking ID,
an ID from another source or a stale source hash does not receive that exception.
Titles/locators, source text, publishers, URLs, rights/provenance descriptions and
other user-controlled strings retain their existing checks. Generic privacy
checks used for annotations receive no generated-ID exception.

The exact no-final-newline synthetic reproducer producing
`notice_ef90795482e8c93d` now passes normal form admission and the actual CMD/HTTP
baseline route. Forged IDs and representative flagged source/metadata controls
still fail. Rejected input is not saved. These checks make zero model calls;
the original development allowance remains 15/20 consumed. Actual personal data
must still be removed and reviewed; the pattern checks are only a backstop.

All outputs are review drafts. One source, a limited provisional catalogue and
bounded date/reference extraction are supported. Exact evidence does not prove
the model chose the right role or that a notice was understood completely.
Long/unsupported inputs can be rejected. Accuracy, benefit and performance across
real notices are unvalidated; real provenance and rights require actual humans.
The app is for one local workstation/user, not a hosted service.

No Edge launch or failed browser automation was retried. The user previously
confirmed the interface opens manually; this continuation exercised the actual
CMD app and HTTP backend, not visual clicks. A final human visual check should
select an example, inspect its source links, download a card, then edit the input
and analyze again. No automated browser interaction is claimed.
