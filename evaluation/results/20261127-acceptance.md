# Clean-export normal-use acceptance — 27 November 2026

Two **agent-operated, explicitly user-authorised original-synthetic observations**
through the actual installed Edge browser/current UI. These are fresh local-model
results, not display fixtures, a broad suite rerun or an accuracy benchmark.
No real PDF, fabricated human review, prompt/retrieval/model change or retry.

Source commit: **`ddbb40a5ba9e624cb61751b68b7503a9a6367979`**, committed before
export/setup/analysis. A new Git archive was extracted into a separate path with
spaces, initially without `.git`, `.venv`, `runs`, task-state or model/runtime
assets. Every archived file still matched after acceptance. The later closeout
commit adds evidence/documentation; it does not retroactively identify model code.

The documented `start-horingsklar.cmd` route created its own environment with
independent CPython **3.12.10 x64**, pip-installed **pypdf 7.1.0 / tzdata 2026.6**,
and copied/verified assets through the explicit desktop cache. This was **cached
asset setup, not a cold network model download**. Explicit backend arguments were
`--backend vulkan --device Vulkan0 --port 59112`. The website was verified healthy
at `http://127.0.0.1:59112` before either deliberate analysis action.

Actual backend for both: **Vulkan0, AMD Radeon RX 6950 XT**, pinned Qwen3-8B
Q4_K_M / llama.cpp b12110. All **three** native completion intents completed and
were recorded: two notice stages, one `pdf_answer`. One notice POST, one PDF
extraction POST (zero completions), one PDF-question POST. No duplicate action,
automatic retry, network source fetch or new generation on refresh/download.
Normal presentation metadata says `deliberate_user_action`; this describes the
application route, not a claim that a human operated these acceptance clicks.
Desktop development journal remains **50**, unchanged; these normal-use attempts
are durably recorded in the new export's separate per-run request/stage files.

- **Notice:** bundled “Bibliotekplan · kort omtale og tydelige målgrupper”, run
  `20261127T153548303904Z-850feeef`. **20.343s service / 20.622s browser wall**,
  two completions, including cold model startup. Deadline **18 December 2026
  13:00**, meeting **2 December 17:30**, respondents **kommuner og frivillige
  organisasjoner**, meeting audience **lokale lag og foreninger**, disjoint
  audience evidence, case **2026/963**. `model_summary` explains longer opening
  hours, meeting places and access, supported by the selected passage group.
  Exact source offsets/result binding, visible deadline quotation focus,
  downloaded JSON/result equality and Markdown were checked.
- **PDF:** bundled original `synthetic-library.pdf`, SHA-256
  `a8faba22569513d32dd5654d35a73d95015e4869628bb5ba583b5e385597a0d3`, human review
  **null**. Question: **Hva skal bygges ved biblioteket?** Run
  `20261127T153610173538Z-521f70ab`. **2.703s service / 2.744s browser wall**, one
  completion. Answer retains the new **120 m² reading room**, purpose (quieter
  reading/independent work), and **reading room, not the rest of the library**
  limitation. Exact stored quotation binds to physical **PDF-side 2**, printed
  label **1**. The page link actually opened with `#page=2`; its HTTP response was
  200 and returned the exact selected PDF hash. Downloaded JSON/result matches the
  displayed points/citations; keyboard quote focus passed. The first point also
  incorporates the source heading, a minor editorial limitation.

Both saved results recovered after browser refresh with no further action POST.
The notice card, opened deadline source and PDF answer/source screenshots were
actually inspected. Images below are historical acceptance captures at the
recorded 27 November clock, not current countdown calculations.

- [Actual notice screenshot](20261127-acceptance-notice.png)
- [Actual PDF answer and quotation screenshot](20261127-acceptance-pdf.png)
- [Labelled reading copy of downloaded notice Markdown](20261127-acceptance-notice.md)
- [Shareable full acceptance/provenance JSON](20261127-acceptance.json)
- [Preserved initial console and encoding/provenance note](20261127-console-provenance.md)

The acceptance app's process ownership and both terminal saved jobs were checked,
then only that idle test app was gracefully shut down. Its original runs/downloads,
raw responses and session links remain under ignored local paths. The existing
desktop app/session at **http://127.0.0.1:8501** was left untouched and healthy.
Shareable JSON omits private runtime paths and the session capability URL; it is
explicitly a derived evidence record, not an unchanged raw download.
The original Markdown download includes a local runtime log path in its technical
trace. The committed reading copy omits that trace and labels the omission;
wording, source IDs, exact quotes and context remain. Its original download hash
and unmodified local file are retained. No application export behavior was changed.

Offline fixes: tiny interrupted-copy/recovery/hash-mismatch controls pass; the
final filename is promoted only after staged size/hash verification. Required
source/result binding failures now produce `execution_failure`, while the valid
control is unchanged. No historical case was rescored. **280 Python tests, 20
controller checks and documented historical demo pass.** Earlier full JSON,
frozen rubric, under-16/typo failures and “120” lexical mismatch remain unchanged.
Other hardware, cold network model download, abrupt OS/power-loss interruption,
real source-fetch availability and general model accuracy are not established.
