# Høringsklar product: official URL → preview → overview

## Start and use

```powershell
& "D:\Projects\horingsklar\start-horingsklar.cmd"
```

Open `http://127.0.0.1:8501` manually. Restart an older running app to load new
code. Reuse the existing D: environment and official Qwen3-8B Q4_K_M / llama.cpp
b12110 Vulkan assets. No browser opens automatically; no new model is needed.

The main action is **Lenke til høringen → Hent høring**. The title, publisher,
actual URL and retrieval time come from the fetch/extraction record. Read and
edit the compact preview, remove any identifying personal data, confirm that
specific preview, then click **Lag oversikt** once. An edit clears the
confirmation and previous card. The same browser tab recovers fetch/analysis
state and saved results without another inference; only opaque IDs/revisions
are stored in browser session storage. Text/drafts stay in app memory, ending
at app restart. Admitted runs remain private local files under ignored runs/.

**Lim inn tekst i stedet / prøv et eksempel** is secondary. Original synthetic
examples remain explicitly labelled. The historical manual REAL_EXCERPT route
retains its real provenance requirements in that secondary area. The normal URL
workflow has one privacy confirmation and no R1/R2, rights URL, reviewer dates
or five attestations. Machine retrieval is not a human rights/provenance review.

## Supported source and fetching bounds

The authoritative policy is `config/official-sources.json`: public HTTPS HTML
articles on the canonical Innlandet host under the consultation path. No host
variant is assumed official merely because it has a similar name. The actual
fv. 33 Skreia–Bilitt article structure was inspected before implementation.

The small official_source module validates each redirect and final URL, rejects
credentials/private destinations and unsupported URLs/types, resolves only
public addresses and pins the connection IP while retaining normal TLS hostname
verification. Query parameters are preserved. It limits response bytes, redirects
and wall time. It makes one notice request plus permitted redirects, never
crawls article links or downloads PDF/other attachments. HTTP errors, unsupported
pages/encodings, oversized articles and context limits produce Norwegian errors
with a paste/shorter-preview route; text is never silently truncated.

Article extraction keeps paragraphs and qualifications. Navigation, identifiable
contact/image-credit/byline blocks are omitted; email tokens are replaced with
an explicit source-link marker. This is preprocessing, not anonymisation proof.
The source preview and existing privacy backstop remain necessary. The result
states: **Oversikten gjelder kunngjøringssiden. Vedlegg er ikke analysert.**
Normal TLS/network protections stay on. A restricted agent sandbox may require
an explicitly approved network command; the application reports fetch failures
instead of bypassing restrictions.

## Truthful input provenance

Historical schema1 synthetic/real-excerpt packets and saved outputs stay intact.
The new product URL packet is schema2 with input_kind OFFICIAL_URL, one source
and review=null. It records the requested/actual URL, retrieval time, HTML and
extracted-text hashes, extraction/policy versions, preprocessing, attachment
count and attachments_analyzed=false. The preview hash, revision and limited
privacy-confirmation scope are recorded. Agent development uses actor
agent_development; normal app checkbox actions use actor user. Neither is a
human gold annotation, rights review or fabricated legacy R1/R2 record.

The server retains the actual fetch record and binds the preview ID to its
browser session. A missing/foreign/stale preview or stale confirmation is
rejected before inference. User-controlled text/title/source fields keep the
privacy backstop; verified generated packet IDs retain the narrow hash-based
exception. Root packet IDs and historical hashes are never rewritten.

## One completion and versioned overview

Product contract v5 / local-qwen3-overview-v2 uses the same completion for the
existing structured selections and summary, feedback_request and submission
arrays. Each narrative statement has bounded Norwegian text and 1–3 permitted
passage IDs. There are at most 3 summary and 2 statements in each other field.
Types, lengths, duplicate/unknown IDs and privacy patterns are checked in code.
The complete measured prompt must fit 6144 tokens plus at most 2048 generated
within the existing 8192 context. Literal quotes and context stay available;
redundant copied values/full schema are omitted, never source candidates.
Thinking off, sampling, pin verification and runtime accounting stay unchanged.

Shared audience eligibility admits explicit respondents or attendees, including
qualified/wrapped wording and sentences with dates. Pure deadlines, reference
marking and bare event headings are ineligible in schema AND adapter. Empty
selections remain possible. Submission citations must come from passages with
explicit response instructions, not an introduction or deadline-only sentence.
The adapter independently rejects unsupported selections; it never strips one
and relabels the altered response as a successful abstention.

Valid IDs do not establish paraphrase truth. Narrow date/reference citation
checks can mark a retained narrative as a partial review draft with specific
warnings. Such warnings retain the original text; they do not invent a corrected
sentence. Empty question/submission extraction is described honestly and links
to the official source. A rejected model response displays no accepted overview
and never falls back silently to the deterministic baseline.

HTML, standalone Markdown and structured JSON use the same overview/IDs. Facts,
unknown years/times, separate audiences and exact quotes remain inspectable.
Provisional category and runtime metadata sit below the useful overview/details.
Historical cards/decisions/results are not rewritten to add new narrative.

## Actual demonstration and precise remaining check

The actual CMD-launched development app fetched the supported fv. 33 URL in
0.422s, producing a 3268-character preview and counting 8 attachments without
fetching them. The agent inspected the exact cleaned preview and bound its own
recorded development confirmation to it; no human confirmation was fabricated.
One real-page completion saved in 38.578s and one original positive synthetic
completion in 10.796s, both on Vulkan with a persistent loaded model.

The real deadline 4 December 2026 (time unspecified), meeting 17 November at 18:00
and reference 2025/7314 were correct. Respondents stayed unknown. The full page's
qualified conversation audience and both explicit synthetic audiences remained
eligible. The original reported wrong audience output is preserved; both bad
selections are rejected by the new policy offline.

Both new responses attached submission prose to a non-submission passage and
returned no extracted feedback questions. The real summary repeated the deadline
with a valid date citation. Original runs 16/17 remain unchanged. Temporary
inspection exports under tmp/url-reviewed-exports retain the original prose and
explicit partial-review warnings. The final submission eligibility guard rejects
both old choices in offline checks. **No fresh live generation after that final
guard was run**: this combined continuation's two-request maximum is spent.
The retained outputs are not claimed as fully valid final-adapter successes.

The ONE original autonomous journal is 17/20 consumed; never reset it. Normal
presentation use has no lifetime request cap. Full private runs:
`runs/product/20261113T221213600826Z-93aec1aa` and
`runs/product/20261113T221252541815Z-243a24d0`. Real raw data remains ignored.

## Focused checks and visual limitation

```powershell
Set-Location D:\Projects\horingsklar
& .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_url_workflow.py -v
node --test tests/product_ui.test.cjs
& .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -X utf8 delivery/claude/run_demo.py
```

Focused tests cover extraction/metadata, redirect/destination/stream limits,
truthful provenance, confirmation edits, zero inference during fetch/refresh,
bounded evidence-linked narrative, audience negatives/positives and submission
citation rejection. HTML/Markdown/JSON review outputs are checked from recorded
results without another completion. Node is only a development-check dependency.

Browser inventory reported unavailable native pipe AND browser access host.
No Edge launch was retried. The actual app/API and shipped controller were
exercised; a human still needs to check new URL layout, preview edits,
confirmation, refresh, progress/cancellation and rendered downloads visually.
All results remain review drafts; source coverage and the provisional catalogue
are limited. No model training/download, paid inference or publication occurred.
