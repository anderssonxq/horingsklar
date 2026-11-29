# Demonstrating Høringsklar — KIUA-2003

Demonstration date: **19 November 2026**. White paper due: **3 December 2026**.
No presentation duration is assumed. The university requires a **live workflow**;
saved views below are labelled backups/comparisons and do not satisfy that live
requirement. This readiness work makes no new Qwen requests.

## Start on the GPU desktop

Use ordinary PowerShell. The current owned main app is at
**http://127.0.0.1:59002**. Do not launch a second instance if `/health` already
identifies Høringsklar there. If stopped:

```powershell
Set-Location D:\Projects\horingsklar
& .\start-horingsklar.cmd --port 59002
```

Open the app manually. Leave its console open; Ctrl+C stops that owned app
gracefully when it is idle. The default launcher port without `--port` is 8501.
Use the actual console URL, not an assumed port. Reuse the existing desktop
`.venv`, Qwen3-8B Q4_K_M and llama.cpp b12110 Vulkan assets. No reinstall, model
download or CPU configuration from the laptop is needed.

In another PowerShell console, start the separate read-only saved viewer:

```powershell
Set-Location D:\Projects\horingsklar
& .\.venv\Scripts\python.exe -X utf8 -m horingsklar.saved_demo --port 59003
```

Open **http://127.0.0.1:59003**. Leave this console open too; Ctrl+C stops only
this viewer. It binds loopback, has no model/service/fetch actions, and serves
only the curated examples in `config/demo-examples.json`. Missing or changed
artifacts are reported unavailable; it never generates a replacement. Neither
opening, refreshing, downloading nor source navigation sends a completion.

## Suggested storyline

1. Explain the problem: a consultation notice is difficult to turn into a short,
   checkable overview. Show the input, review action and source-first result.
2. Perform the required deliberate **live notice workflow** when rehearsed and
   authorised by the operator. Fetching uses the internet; generation stays local.
3. Inspect one source citation, a date/event and the response instructions.
   Explain missing/withheld information instead of claiming the source lacks it.
4. Show the separate PDF question tool and the preserved successful two-part
   answer. A saved answer is explicitly a saved demonstration, not a live call.
5. Compare the original width and two-part failures with their actual user-run
   retests. Explain how retrieval coverage differs from citation validity.
6. End with limitations and the division between AI and deterministic code.

## Live notice: URL → review → overview

Supported known URL:

```text
https://innlandetfylke.no/politikk/horinger/horing-fv-33-skreia-bilitt-i-ostre-toten-kommune.82893.aspx
```

Paste in **Lenke til høringen**, choose **Hent høring**, read the editable cleaned
preview, and check it for identifying personal information. Use **Bekreft og lag
oversikt** only after actual review of this exact text. Editing invalidates the
confirmation/result. No confirmation is automatically asserted.

Point out **Svarfrist**, the next relevant meeting/event, **Kort om høringen**,
**Hvordan gir du innspill?**, case reference, and the compact review gaps.
Click a numbered reference to open/focus its quote. Summary references describe
the supplied group of passages; they are not verified per-sentence mappings.
Inspect **Kilder og utdrag** and **Analysemetode**. The notice overview uses the
notice HTML only: linked attachments have not been analysed. Download Markdown,
JSON or a calendar marker; a date-only value is not an invented 23:59 deadline.

One deliberate notice analysis can send two sequential requests (facts/passages,
then short summary). Do not double-click/retry after an uncertain send. Progress
is state-driven, not a claimed percentage. A saved card's successful validation
does not prove semantic accuracy.

## One PDF question and its sources

The main app's **Spør ett PDF-dokument** section is separate from notice facts.
For a safe live demonstration, use **Prøv syntetisk PDF**, clearly identifying it
as original synthetic material. A possible question is “Hva skal bygges ved
biblioteket?”. An operator's explicit **Spør valgt PDF** action can send one local
completion; this guide does not execute it.

For the reviewed real plan excerpt, first personally verify privacy, rights and
coverage. Do not check the confirmation simply because earlier records contain
someone's confirmation. The laptop source used by the saved comparisons is:

```text
D:\Projects\horingsklar\tmp\incoming-laptop\20261114\tmp\planbeskrivelse-lengre-utdrag.pdf
SHA-256: 0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706
Original physical PDF pages: 4,7,8,9,17,18,19,20,21,22,23,34
```

The older desktop `tmp\planbeskrivelse-lengre-utdrag.pdf` has a different hash;
neither copy has been overwritten. The saved viewer resolves the source by hash,
not filename or historical C: paths. It serves the matching retained PDF under
`runs/pdf-documents/`. A link **PDF-side N** always targets the physical excerpt
page. The original physical page and stored PDF page label are separate; the
stored label need not equal the printed footer visible on the page.

The successful saved question is:

> Hvorfor ble kort omlegging valgt, og hvilket forbehold gir planen om
> trafikantenes fartsnivå etter utbedringen?

The saved result has rationale evidence at excerpt 5 / original 17, plus a
supporting summary at excerpt 1 / original 4. Speed assumptions and risk cite
excerpt 11 / original 23. Open the quote and then its local PDF page. The answer
has both requested parts but its short rationale omits the farmland disadvantage
that remains in the supporting passage. This is not comprehensive impact analysis.

## Exact saved-example commands

Run the viewer first. These commands only open saved views:

```powershell
Start-Process 'http://127.0.0.1:59003/example/notice'
Start-Process 'http://127.0.0.1:59003/example/width-before'
Start-Process 'http://127.0.0.1:59003/example/width-after'
Start-Process 'http://127.0.0.1:59003/example/speed-before'
Start-Process 'http://127.0.0.1:59003/example/speed-after'
Start-Process 'http://127.0.0.1:59003/example/width-replay'
```

- **notice**: real fv. 33 notice, saved user analysis
  `20261114T130524711824Z-ca6dcf9b`, 37.438 seconds, two requests. The stored result
  did not extract the general feedback request; do not describe that as absent
  from the notice. Its clock is explicitly historical, not today's countdown.
- **width-before**: `20261114T174551378212Z-f33cc145`, 140.026 seconds. Existing
  width was returned for a proposed-width question. Planned-width evidence had
  ranked seventh and did not reach the model.
- **width-after**: `20261114T182045040319Z-31fe414e`, 117.928 seconds. Actual retest
  after repair `128ee23a377d155d76efe8cc356a4702153c4a44` finds 7.5 m on excerpt 1
  / original 4. Its original three overlapping/repeated points are preserved.
- **speed-before**: `20261114T183518099793Z-09493fe6`, 166.237 seconds. The original
  answer supplied rationale but omitted the speed qualification. The speed
  passage ranked eighth and was outside context.
- **speed-after**: `20261114T192918446489Z-37fb4925`, 153.686 seconds. The actual
  user retest after repair/checkpoint
  `f750954141505a34402296b9e7c2f4faf9c5d29d` includes both parts, with speed
  evidence selected fourth. This was laptop **CPU** time, not a GPU benchmark.
- **width-replay**: an already retained, offline deterministic replay of the
  width response after exact duplicate removal. Three original points become two;
  overlapping distinct wording remains. This is **not another model retest**.

PDF runs record raw response/payload, retrieval and final result, but do not
self-record a Git SHA. Code version above is the documented repair/handoff
checkpoint, corroborated by the committed selection and saved request artifacts;
do not claim it is a Git field inside the request. All six views say
**“Lagret demonstrasjonsresultat – ikke ny analyse.”** Dates, durations, source
hashes and the old failures remain original. JSON/Markdown downloads are served
read-only; the original saved files are never rewritten. Raw runtime/request
metadata and machine paths are not exposed by the viewer. To keep a PDF alongside
downloaded Markdown, also download its exact `source.pdf` from that example.

## Backups and recovery

- **Slow inference:** keep the original action running and show its actual state.
  Switch to the clearly labelled saved viewer in another tab. Do not double-send.
  Desktop GPU latency still needs a rehearsal; laptop timings are not predictions.
- **Source fetch fails:** show the error and the real saved notice. Do not claim
  a saved snapshot was just fetched. Paste input is an alternative only after
  genuine review through its applicable input route; do not bypass provenance.
- **Timeout/cancellation:** show the failure/cancelled state; retain its attempt.
  No automatic retry is permitted. Only a later explicit operator action may send
  a new question, after establishing that the first is not still active/unknown.
- **Connection loss:** use the app's reconnect/status action in the same tab.
  Refresh recovers the existing job instead of resubmitting. Unknown delivery
  stays blocked rather than granting a free retry.
- **App restart:** first confirm no question is active. Stop only the verified
  owned app via its existing graceful mechanism or Ctrl+C in its known console.
  Restart with the command above. Drafts, selected PDF and confirmation are
  process-local: select/review again, without automatic generation. Historical
  answers remain on disk and accessible through the separate saved viewer.
- **Viewer restart:** Ctrl+C its own console, repeat its launch command, refresh
  the saved URL. No source fetch, review assertion or model load occurs.
- **Missing/corrupt saved artifact:** the viewer fails closed. Consult
  `tmp\incoming-laptop\20261114-receiver.txt` for path/collision mapping. Do not
  substitute a similar PDF, rewrite records or generate a favourable replacement.

## AI versus deterministic code; limits and rehearsal

Qwen selects factual/passages decisions and writes a short notice summary, or
answers one PDF question from bounded retrieved text. Code performs URL policy
checks, HTML/PDF extraction, privacy backstop and exact-revision binding, BM25
retrieval, span/hash verification, date/calendar handling, rendering and exact
duplicate normalization. Citation validity establishes source binding, not the
truth or completeness of the model's interpretation.

Limits: supported Innlandet HTML only; no automatic attachment reading. One
reviewed local text PDF, 8 MB/80 pages; no OCR, embeddings, multi-PDF, maps/images
or table-relationship reasoning. Retrieval can omit necessary context; clause
balancing recognises only narrow explicit constructions. Missing extraction is
not proof of absence. Conditions and negations need human inspection. The known
cases were used during development; they are not held-out tests, human gold,
general accuracy estimates or proof of user benefit. Private evidence stays
local; repository publication/exam tag is not authorised yet.

Before 19 November, rehearse on the actual GPU desktop and projector: the required
live notice fetch/review/analysis, actual Vulkan loading and latency, fonts/source
navigation, downloads, network failure and operator cancellation. A live PDF call
is optional unless required by the agreed demonstration. The receiving/readiness
checks alone do not demonstrate GPU inference. Confirm presentation duration
with the course/operator before assigning timings. Saved examples are backups,
never evidence that a live workflow was performed in front of the audience.
