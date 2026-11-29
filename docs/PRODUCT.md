# Høringsklar product: official URL → preview → overview

Offline diagnostic: `python -m horingsklar.retrieval_evaluation validate|run`
checks explicitly supplied saved PDF records/question sets using the unchanged
production retriever. It freezes source/code/key identities, separates page hits
from required-span/multipart coverage, and reports typo families and optional
historical final context separately. No model/runtime/tokenizer, admission or
source fetch is involved. [Method, template and student handoff](RETRIEVAL-EVALUATION.md)
describe the provisional/verified gate and distinct synthetic diagnostic scores;
these do not establish answer correctness or user value.

## PDF prose checks and rejection guidance — 29 November 2026

Choose the local PDF normally, click **Klargjør PDF for gjennomgang**, open the
exact prepared copy and actually review it before confirming. Metadata preparation
does not remove visible page content or establish privacy clearance. No review is
automatically asserted, and preparation/viewing/refresh never generates an answer.

The PDF guard now accepts the technical expression **mobil forbrenning**, including
**Annen mobil forbrenning**, case changes and whitespace (LF/tab/NBSP) variants.
Only that individual keyword occurrence is excepted, in PDF page/question/answer
prose. A separate contact keyword, email or telephone/identifier pattern still
blocks the same text. Bare **mobil**, hyphenated or extended-word near matches
remain conservative. Metadata, page labels, filenames and review/provenance fields
retain the generic check; notice admission is unchanged. The existing labelled
PLAN-ID header handling is still page-only. This uses a validation decision, never
rewrites the source, questions, answers, document identity or evidence positions.

For a pattern rejection, the PDF interface shows the fixed category, physical
PDF page or input location and number of hits. Metadata labels come from a fixed
list; custom keys are shown generically. Diagnostics cover preparation/intake,
submitted questions, resolved answer points and review-form fields. Up to 12
location/category groups and 99 hits per group are displayed, with an explicit
truncation indication. Counts are pattern occurrences, not counts of people.
The code remains `privacy_pattern_flagged`; no suspect value, snippet, filename,
custom metadata key or rejected answer point is included in these diagnostics.
Other PDF errors keep their fixed preparation/unsupported/limit messages.

If intake rejects the document, inspect the original locally at the indicated
page/location. There is no viewer link to a rejected PDF. Repeating an upload
does not resolve a genuine flag. The app does not automatically remove visible
information or grant public-contact exceptions; teacher clarification on public
contact details remains pending. Pattern checks cannot establish that a document
is free of personal information. Genuine review of the exact prepared file is
still required, with the same expiry and identity binding as before.

The offline evaluator applies this same exception only to known authored prose
(question, expected answer, qualifications, unsupported-scope explanation).
Quotes must bind exactly and pass the complete source-page check. Identifiers,
unknown/extra fields and metadata keep generic checks; provisional cases remain
non-runnable/unassessable. No ranking, scoring, prompt or evaluation-input change.

## Focused interface pass — 28 November 2026

The start screen explains both functions under **Finn informasjon i høringen og
PDF-en.** **Spør om en PDF** is a keyboard-accessible jump to the existing local
document section. The normal URL preview still uses its explicit confirmation
action; manual/synthetic controls and actual PDF review requirements remain distinct.

Three secondary PDF question starters insert editable questions through the same
input handler as typing. They invalidate an older answer across refresh and do
not submit a question. **Spør valgt PDF** remains the generation action. The
helper says: **Velg og tilpass et spørsmål. Dokumentet inneholder ikke nødvendigvis
svaret.** Insufficient-support results retain their saved message and gain UI-only
recovery guidance plus **Se hentet tekst**, which opens/focuses the selected
document's existing extracted-text section. Its page text is loaded by ordinary
read-only GETs. Quotes, answer points and exported PDF JSON are unchanged.

Physical references now say **Side N i PDF-filen**. A differing optional page-label
metadata value is **PDF-ens sidemerke: L**, not a verified printed number.
User-supplied original-page mappings remain separate. A quote's existence on the
page does not prove that an answer is correct or complete.

HTML and newly rendered Markdown show one shared audience/feedback statement only
for one explicitly supported current feedback row, a known nonempty audience,
identical NFC/whitespace-normalised text and identical nonempty evidence-ID sets,
without withheld/unresolved feedback selections. Case, punctuation, numbers and
qualifications must match. Both source-use labels, structured JSON fields,
meeting participants and gap states remain distinct. Older results without a
current positive request assessment keep separate headings; no historical export
was overwritten.

### Inspected future candidates; not implemented

**Selected-passage explorer:** `pdf_answer.answer` saves initial bounded candidates
in `runs/pdf-questions/<run>/retrieval.json` before token fitting. Final supplied
IDs are `result.retrieved_passage_ids`; `result.citations` contains only cited
quotations. `pdf_web.PdfFeature.public` supplies that result through
`GET /api/pdf/session` and `/api/jobs/<id>`; the owner-checked `/api/jobs/<id>/json`
returns the original saved answer wrapper. It does not expose all selected bodies.
For retained synthetic answer `20261114T133555678802Z-748a4934`, initial/retained/
cited counts are 1/1/1; insufficient-support run `20261114T133613765773Z-06502562`
has 2/2/0. Retrieval or supply is not evidence of answer support. A small future
owner-checked read-only endpoint could resolve the retained IDs against the saved
retrieval, reverify document hash/page/offset binding against the current source,
and separately label initial, supplied and cited sets. Missing legacy IDs/artifacts
must be reported as unavailable, not inferred. No API/schema expansion was made.

**Preparation countdown:** `pdf_web.prepared_public` exposes no authoritative
expiry; a server timer starts after preparation publication and removes that exact
preparation after 900 seconds. A render/refresh-based countdown would be false.
The minimum future change is to record one deadline when publishing preparation,
return `expires_at` plus server time/remaining lifetime, and use elapsed client
time only between authoritative refreshes. Keep server enforcement, replacement,
restart behaviour and the existing 15-minute policy; older responses can retain
static help. Do not renew implicitly. A countdown would not establish that full
document review is feasible within that period. This change is deferred.

Response scaffolds/checklists, multi-PDF ingestion, attachment fetching, prediction
and search-only mode remain future candidates. Existing source-based response
instructions already cover part of the checklist purpose. No duplicate summary,
retrieval/model change or new completion was added.

Current setup: run `start-horingsklar.cmd` in CMD (PowerShell:
`.\start-horingsklar.cmd`). It bootstraps a fresh environment and verifies/reuses
the pinned assets before ordinary startup, without inference. See
[SETUP.md](SETUP.md) for prerequisites, CPU/enumerated Vulkan selection and cache
layout; [CURRENT-PRODUCT-EVALUATION.md](CURRENT-PRODUCT-EVALUATION.md) for the fixed
synthetic suite, actual results and unresolved PDF limitations. These current
commands supersede the older environment-specific setup examples below.

For narrowly recognized explicit multi-part PDF questions, retrieval now reserves
bounded per-clause coverage before filling from the whole-question BM25 ranking.
The six-passage/7000-character limits remain. Quotes, conditions, negations and
ordinary conjunctions conservatively retain whole-question retrieval. The later
user-operated retest `20261114T192918446489Z-37fb4925` answered both requested
parts with excerpt 5/11 support; this is one controlled development success,
not general model accuracy. See [current status](STATUS.md) and
[multi-part comparison and limits](PDF-MULTIPART-RETRIEVAL.md).

PDF retrieval now includes narrow `vegbredde`/`bredde` matching and a soft
preference away from explicit existing-condition headings for explicitly proposed
questions. Limits, source spans and model configuration are unchanged. This is
supported by the successful planned-width user retest, not a general accuracy estimate.
See [comparison and limitations](PDF-RETRIEVAL-WIDTH.md).

New PDF answers merge only exact duplicate points after Unicode/whitespace
normalization, keeping all cited sources and original points for audit. Distinct
facts and overlapping longer points remain separate. Existing saved answers are
unchanged. [Observed retest and repetition audit](PDF-ANSWER-REPETITION.md) separates
the user's successful width retest from automatic checks and offline replay.

## Start and use

For clearly labelled saved backups/comparisons, use the separate read-only
`python -m horingsklar.saved_demo --port 59003` viewer. It resolves retained PDFs
by their original hashes, leaves results unchanged and makes no source/model
requests. [The demonstration guide](DEMO-GUIDE.md) lists exact saved URLs and
the required live workflow; saved examples must not be presented as new analysis.

The separate **Spør ett PDF-dokument** section below the notice card accepts one
reviewed local text PDF. **Prøv syntetisk PDF → Hva vil du finne ut? → Spør valgt
PDF** runs the included original synthetic example without asserting human review.
For a real file, select the original under **Velg en lokal PDF og gjennomgå den**,
then **Klargjør PDF for gjennomgang**. Open the exact prepared copy, review its
visible content/images and rights/coverage, describe excerpt mapping if applicable,
then explicitly **Bekreft og bruk denne PDF-en**. Only then can it answer questions. No remote
PDF downloader or automatic attachment ingestion is provided.

```powershell
.\start-horingsklar.cmd
```

Open the printed URL manually (default `http://127.0.0.1:8501`; current desktop
instance `http://127.0.0.1:8502` preserves an older session on 8501). Restart an older running app to load new
code. Existing environment/assets are verified and reused; fresh installations
are prepared automatically. Qwen3-8B Q4_K_M / llama.cpp b12110 pins are unchanged.
No browser opens automatically and setup does not generate.

The main action is **Lenke til høringen → Hent høring**. The title, publisher,
actual URL and retrieval time come from the fetch/extraction record. Read and
edit the large preview (with optional full width), remove identifying personal
data, then click **Bekreft og lag oversikt** once. This explicit click
records the exact preview hash/revision and action; there is no separate URL
privacy checkbox. An edit clears the
confirmation and previous card. The same browser tab recovers fetch/analysis
state and saved results without another inference; only opaque IDs/revisions
and presentation flags are stored in browser session storage. Text/drafts stay in app memory, ending
at app restart. Admitted runs remain private local files under ignored runs/.

**Lim inn tekst i stedet / prøv et eksempel** is secondary. Original synthetic
examples remain explicitly labelled. The historical manual REAL_EXCERPT route
retains its real provenance requirements in that secondary area. The normal URL
workflow has one privacy confirmation and no R1/R2, rights URL, reviewer dates
or five attestations. Machine retrieval is not a human rights/provenance review.

## Supported source and fetching bounds

PDF support is local and separate from this HTML fetch policy. Existing fetched
attachment URLs appear as unread links; no attachment is downloaded automatically.

## Automatic local PDF document-metadata preparation

Normal file uploads now prepare temporarily **before** the single review
confirmation. `pdf-metadata-preparation-2` fresh-writes neutral document Info
and removes document-level XMP and unreachable objects; no incremental history
is carried over. Removed values/snippets are never logged. The original upload
is removed with its owned intake directory, and never copied into accepted run
storage. The original user file is untouched. The bundled synthetic example
bypasses rewriting, retaining its pinned bytes and `human_review=null`.

Revision history itself now forces a fresh write, including when current Info
is empty or null. Both classic trailer `/Prev` and xref-stream history retained
in the pinned parser's object cache are detected; the output is checked for no
remaining history. Version 1 could copy an incremental file with empty current
Info unchanged and incorrectly claim a fresh-metadata check. Its historical
records are preserved, not retroactively corrected.

New provenance records `fresh_write`, `incremental_history_detected` and
`incremental_history_removed`. Only fresh writes claim
`fresh_metadata_and_reachability`; genuinely clean unchanged copies instead
verify and record `unchanged_bytes`. Both paths verify `no_incremental_history`.
No source marker or visible text is matched or removed to implement this rule.

Preparation uses the existing cancellable child process, with **one overall
60-second deadline**, unchanged original/prepared file, page, decoded-content,
text and JSON limits. Output writes stop at the file-size ceiling. No extra
runtime dependency, rendering, OCR, retrieval or completion is involved. Encoded
image streams are compared byte-for-byte without decoding images to pixels.
Non-image streams retain the 2 MB decoding guard. Object/depth/traversal limits
also bound structural verification.

A canonical rooted-structure comparison verifies bookmarks, links/destinations,
page-level data, encoded streams/images and decoded non-image streams. Intermediate
page-tree nodes may flatten; every ordered effective page, physical number,
extracted text and page label must remain equal. Numerically identical PDF integer/
real representations are treated equally. The original PDF header is preserved.
Any unsupported or changed structure fails explicitly. Encrypted PDFs, signatures,
forms, active actions, embedded files and metadata outside the supported document
scope are rejected, not silently stripped. This is document-metadata preparation,
not full anonymisation or a guarantee for arbitrary PDFs.

`/api/pdf/upload` produces only a session-bound temporary preparation and exact-byte
viewer link. It expires after 15 minutes, replacement or graceful shutdown. The
user opens that copy, then `/api/pdf/confirm` binds the explicit review to its
preparation ID and SHA-256. Missing/stale/foreign confirmation cannot admit or ask.
Refresh restores the preparation, never a checked review box; editing review
information clears the checkbox. No questions are possible until admission.

Accepted document identity, page text/offsets, passage IDs, viewer bytes and new
answer exports bind to the **prepared SHA-256**. Original SHA-256, prepared SHA-256,
version and safe change/check categories are retained separately in `preparation`
(and `document_preparation` in new answer JSON). Historical outputs are untouched.
The unchanged privacy guard runs on prepared metadata, labels and page text before
review/admission and again before storage. A flag in visible text still rejects.
Preparation errors, unsupported structure, bounds and privacy rejection have
distinct codes/messages. Genuine human review remains required even after a pass.

## Local PDF contract and limits

`pdf-answer-1` extracts original text independently for each physical page with
pypdf 7.1.0 in a cancellable child process. The selected file's SHA-256, extraction
metadata, raw page text, printed page labels and exact passage offsets are retained.
For normal new uploads, this identity is the exact prepared file described above;
original hash provenance remains separate.
Quotation offsets refer to Python Unicode code points within that original page
text. Normalized BM25 text is stored separately. Each code-resolved quotation is
checked against the selected document hash, physical page, span and passage ID.
UI labels use **PDF-side N**, not inferred printed numbering. Optional original
page mappings are explicitly user-supplied and distinguished from physical pages.

Bounds in `config/pdf-product-policy.json`: 20,000,000 bytes, 200 physical pages,
60-second extraction, 8,000,000-byte extraction-result JSON, 60,000 characters per
page / 1,000,000 total, retained 2,000,000-byte decoded-stream guard, questions up
to 600 characters and at most six retrieved passages / 7,000 source characters.
The complete request is tokenized by the existing runtime and must fit 6,144 input
tokens; token-only preparation may remove low-ranked passages before any completion.
That fitting step is not a generation retry. BM25 k1=1.5/b=0.75 and the small
explicit Norwegian alias list are visible in `pdf_document.py`; no embeddings,
OCR, query-rewriting model, multi-document or table/map interpretation is added.
Base64 length is derived as `4 * ceil(max_file_bytes / 3)`; upload-body capacity
adds an explicit 16,384-byte metadata allowance. Other request routes retain
65,536-byte bodies. `/api/pdf/limits` supplies the UI's bounds. Session recovery
returns page summaries; authenticated per-page requests load exact raw text on
demand, with document/hash/session binding. Async extraction failures carry a
Norwegian explanation plus a stable failure code. See [LARGER-PDF.md](LARGER-PDF.md)
for the bounded original-synthetic validation method and measured coverage.
Wholly unreadable documents are rejected. Mixed unreadable/image pages are
disclosed; even readable pages do not imply that visual content was interpreted.

One explicit question can send at most one local completion, using the existing
Qwen/Vulkan process and shared ProductService lock. The response contains short
answer points with IDs; code attaches exact stored excerpts. Lack of support uses
the fixed insufficient-support message, never a claim about absence from the whole
PDF. Citation binding proves source identity, not paraphrase truth; answers remain
review drafts. Cancellation, timeout, unknown-send preservation and duplicate-action
guards apply. PDF jobs/sessions are separate from notice-card fields; question edits
hide old answers, and refresh does not resubmit. JSON answer download and same-origin
PDF links use no completions. `#page=N` targets physical pages in supporting viewers;
visible numbers remain usable if a viewer ignores the fragment.

Development request intents use the existing append-only journal with
`stage=pdf_answer`, `request_contract=pdf-answer-1` and one-completion authorization.
The old 20-request header, all earlier records, Task001/002 and notice prompts stay
unchanged. A real selected file requires an explicit user's review confirmation,
bound to its SHA; it is not a manufactured R1/R2 record. The included synthetic
fixture has its own authorship/hash manifest and `human_review=null`.

PDF admission recognises a narrow page-text header form: `PLAN-ID:` followed by
an eight-digit reference beginning with a year in 1900–2099, ending the line or
followed by `SAKSNUMMER:`. Case and horizontal spacing around the colon may vary.
Only that numeric span is exempted in a temporary privacy-check copy; original
PDF bytes, extracted text and quote positions remain unchanged. Other numbers,
emails, flagged wording, filenames, printed page labels and all metadata still
receive the ordinary check. Unlabelled references, other identifier formats and
ambiguous prose can still be rejected. This does not verify public provenance,
replace the person's review, or alter notice admission. Do not remove a public
identifier from the original PDF to work around a rejection.

Regenerate the original synthetic fixture only deliberately, with development
dependencies installed (`requirements-pdf-dev.txt`), using
`python -m scripts.make_synthetic_pdf`. Rendering/visual checking uses pypdfium2;
it is not an application extraction/OCR dependency. Private uploads, questions,
raw responses, runtime files and live screenshots remain ignored under runs/tmp.

The retained three actual synthetic Qwen/Vulkan answers were inspected: a proposed
120 m² reading room and purpose on physical PDF-side 2 (printed 1), an unsupported
cost question with the exact insufficient-support response, and booking/adult
accompaniment/scope conditions on physical PDF-side 3 (printed 2). Service times:
17.672s including startup, 0.891s and 3.656s. They were not regenerated on resume.
At the initial feature delivery, no real planning PDF had been admitted/reviewed.
In particular, the complete fv. 33 plan
still requires a person's privacy/rights/coverage review, removing identifying
material through a reviewed excerpt and supplying original-page mapping if known.

## Existing official HTML retrieval

The exact listing URL `https://innlandetfylke.no/politikk/horinger/` gets a
specific instruction to open a notice, plus an official listing link. It is
handled separately before the unchanged article-fetch policy; no picker/crawl.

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
states: **Basert på kunngjøringen. Vedlegg er ikke analysert.**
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
agent_development; normal explicit app confirmation actions use actor user. Neither is a
human gold annotation, rights review or fabricated legacy R1/R2 record.

The server retains the actual fetch record and binds the preview ID to its
browser session. A missing/foreign/stale preview or stale confirmation is
rejected before inference. User-controlled text/title/source fields keep the
privacy backstop; verified generated packet IDs retain the narrow hash-based
exception. Root packet IDs and historical hashes are never rewritten.

## Current two-stage product contract

Contract v10 / local-qwen3-two-stage-v1 uses two sequential local requests within
one deliberate analysis action. The first selects existing structured decisions,
up to four relevant proposal/purpose passages, exact feedback/submission wording,
and separately bookable conversations. Shared eligibility is used by prompt,
schema and adapter. General requests for comments count without a question list.
Conservative lexical eligibility can abstain on unfamiliar wording; missing
extraction never proves the source contains no instructions or requests.
All passage-selection lists permit [] even when keyword candidates exist. Current
requests/offers must be distinguished from historical, negated, hypothetical or
merely descriptive mentions, preserving qualifications on genuine offers/requests.
Feedback candidates are not excluded merely for containing "ikke". HTML and
Markdown introduce conversation quotations neutrally, without adding booking
availability. A subsequent live negative case still selected historical feedback
and unavailable booking despite abstention being possible; its original output
remains incorrect and unchanged.

The downstream current-mentions-1 assessment now gates only feedback_request and
individual_conversations. Direct current wording/qualifications is retained;
clear historical, unavailable or hypothetical relationships are withheld. Unknown,
descriptive or conflicting scope is unresolved. It reads local clauses and their
supplied context, not an entire-passage blacklist for "ikke", "hvis" or past tense.
The model proposal remains intact; result.current_field_assessment and a separate
field-assessment.json record derived decisions, reasons and source clause spans.
Non-promoted passages remain as clearly labelled source information with evidence
links; unresolved does not mean the source contains no relevant information.

The original negative/positive saved responses were replayed into new ignored
product-replays directories, preserving all original files. Negative current
fields are empty with separately retained historical/unavailable information;
the positive request/qualified offer and both summaries/deadlines remain. The
fv. 33 general request remains too. This is a product mitigation, not improved
model accuracy. No model, prompt/schema, runtime or development-policy changes,
and no new generation. Direct-pattern coverage is deliberately limited; indirect
language and complex references still require source review.
The checker does not discover relevant passages omitted by the model.

The second request receives ONLY the selected literal passages and writes 1–2
short Norwegian sentences. It does not choose hashed IDs or reproduce quotations.
Code binds each summary to the complete actually supplied basis. Dates/references
stay in validated fields. A supported, date-only deadline repetition is an
editorial omission, recorded alongside the original generated sentences; no
source-error warning is invented for it. A failed/unknown summary request retains
its raw attempt and valid facts with a clearly labelled source-excerpt alternative.
No automatic retry or baseline substitution occurs.

Per-stage artifacts include measured prompt, request intent, raw response,
payload and outcome. Aggregate model_calls/send/completion counts cover BOTH
stages; an unknown send remains unknown. Timeouts/cancellation and one active
generation at a time are preserved. Fetch/refresh/download make zero completions.
Each request still measures the full prompt against the existing 6144 + 2048
token bounds; source text is never truncated to fit. The model/runtime are unchanged.

Current policy: config/product-development-policy.json explicitly removes the
product-development lifetime cap under the 14 November user authorization. The
original DevelopmentAllowance implementation/header/20 attempts remain intact;
CurrentDevelopmentJournal appends policy activation, intents and immutable outcome
events under task-state/prototype-development/policy-v2. No increase of old LIMIT,
counter reset or Task001/002 experiment change. Requests 21–28 represent 8 actual
new completions during this implementation, with intermediate observations retained.

The revised real URL run took 44.266s including startup (facts 31.750s, summary
2.250s), plus 0.422s fetch. The original synthetic library notice took 10.500s
(facts 9.094s, summary 1.187s). Both actual app actions saved source-supported
summaries, correct practical fields and downloads. The final editorial display
rule was replayed offline against those retained payloads without another call.
The original model text, source selections and all historical results are intact.

The card separates public meeting dates/attendees, respondents and bookable
individual conversations. Compensation-type limitations appear in secondary
details. One primary link for a repeated fact has expandable other occurrences;
all evidence remains in JSON and the standalone export. Main dates are Norwegian,
structured dates ISO. Actual source basis gives traceability, not semantic proof.

## Historical v7 contract (saved results only)

Product contract v7 / local-qwen3-overview-v2 uses the same completion for the
existing structured selections and summary, feedback_request and submission
arrays. Each statement has bounded Norwegian text, a literal basis quote and
exactly one matching passage ID, bound together in the decoding schema and
independently checked by the adapter. There are at most 3 summary and 2 statements
in each other field. Types, lengths, duplicate/unknown IDs and privacy patterns
are checked in code. Summary support conservatively requires a punctuated
sentence-like passage of at least four words; fragments/headings may lead to
abstention. This is eligibility, not semantic verification.
The complete measured prompt must fit 6144 tokens plus at most 2048 generated
within the existing 8192 context. Literal quotes and context stay available;
redundant copied values/full schema are omitted, never source candidates.
Thinking off, sampling, pin verification and runtime accounting stay unchanged.
The actual messages expose compact eligible_evidence lists derived from the same
audience/submission/summary helpers as schema and adapter, without duplicating
quotes/schema or losing source context. Explicit requests for comments count as
feedback requests without a question mark. No fictional feedback topic is supplied
as a prompt example. App restart explicitly resets to URL input and clears old
preview, source metadata and confirmation; recoverable manual drafts are preserved.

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

## Historical v7 demonstration — 14 November 2026

The actual CMD-launched development app fetched fv. 33 in 0.406s; its 3268-character
preview matched the exact text inspected by the agent. No attachment was fetched
and the confirmation actor remained agent_development, not a fabricated user review.
Request 20 used final contract v7 with 5890 measured prompt tokens (limit 6144).
It passed the adapter and saved rendered HTML plus downloaded Markdown/JSON in
50.438s including startup, with 41.281s generation on the existing Vulkan model.
The actual HTTP action completed in 50.781s. Refresh and repeated action-ID checks
sent no additional completion. Owned app/model cleanup was verified.

Central facts and their exact evidence were inspected: deadline 4 December 2026,
time unspecified; meeting 17 November at 18:00; response reference 2025/7314;
respondents unspecified; affected landowners can reserve individual conversations.
Submission prose correctly cites the explicit marking/delivery paragraph and links
the official source. The bounded exact-submission alternative was not needed.

**The narrative goal is not fully met.** The first summary sentence mentions
accessibility/traffic safety but cites only the introduction, which states future
road improvements. Those purposes exist elsewhere in the source, not in its chosen
support. The second sentence correctly cites the deadline but repeats it; the
third correctly cites the county's inability to answer compensation-level questions
during consultation. feedback_request remained empty, with an honest source fallback.
The result is a partial review draft, not a fully supported narrative success.
Basis-to-ID binding cannot prove paraphrase truth. No citation was silently replaced.

Requests 18/19 remain intact: 18 was rejected for duplicate citation IDs and also
copied a fictional prompt example into feedback; 19 saved a technically accepted
draft whose summaries cited a bare heading. Contract v7 excludes that heading-only
choice and removes the contaminating example. All three requests consumed the ONE
original journal, now **20/20 used**; no autonomous completion remains. The final
synthetic control could only be checked offline; no fourth generation was sent.

Final private run: `runs/product/20261113T235111056516Z-8aa6cd6b`.
Real raw inputs/outputs remain local and ignored; historical model/runtime/catalogue
assets and results are unchanged. Temporary downloaded exports are under
`tmp/url-final-real-f7ecf6b29b2145b18720a9acc85573f7`.

## Previous demonstration (preserved historical observation)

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

At that previous checkpoint the original journal was 17/20 consumed. Normal
presentation use has no lifetime request cap. Full private runs:
`runs/product/20261113T221213600826Z-93aec1aa` and
`runs/product/20261113T221252541815Z-243a24d0`. Real raw data remains ignored.

## Card display and calendar downloads

The start screen explains a single Innlandet notice URL, PDF/listing boundaries,
internet retrieval and local analysis separately. Prøv et eksempel is a visible
secondary action that opens existing selection without analysing. Preview stays
open even with zero redactions, with host/character/redaction counts, detailed
preprocessing under source details, and user-controlled width expansion.

Only a newly completed analysis collapses input and focuses/scrolls the result
heading once. Endre reopens the preserved input; actual edits invalidate the old
result/confirmation. Ny høring clears incompatible state through draft revisions.
Opaque per-result presentation flags preserve reopening across refresh. Passive
recovery leaves focused saved-result input enabled and ignores a stale response
if an edit changes its revision; it cannot overwrite that edit or repeat focus.

Source headings list actual field uses, including withheld/unresolved uses.
Short spans show stored sentence context by default with the exact recorded span
highlighted, never located by word overlap. IDs/offsets live in Tekniske detaljer.
Summary support remains a shared source group. Missing submission extraction has
one dedicated fallback, linking the official URL or the supplied original text.
Other gaps appear in Sjekk før du bruker oversikten. Existing reason codes explain
withheld and genuinely unresolved wording separately, without changing JSON
assessment decisions/states. New Markdown uses the same wording/context; old
exports are preserved. Mobile calendar buttons are full width, say Last ned
kalenderfil, have distinct accessible names, and label date-only all-day markers.

The card puts title/source, one draft statement and attachment scope first,
then deadline/next upcoming event, summary, practical information, compact
missing/unclear lines, sources and analysis method. Missing extraction and
withheld/unresolved information stay separate and never imply source absence.
The existing downstream assessment, model, prompts and two-stage requests are
unchanged. Ordinary empty headings are omitted. Technical runtime information
is under Analysemetode, including specific diagnostics when needed.

Stable numbered references are assigned in source-span order. Individual facts
retain a primary quote and expandable additional occurrences. Summary references
show the complete stored group; no clause-level support mapping is invented.
References open and focus exact quotes, with keyboard activation and wider
context. Kilder og utdrag also contains withheld reasons, secondary information
and the complete cleaned text. Markdown uses corresponding numbers, anchors,
quotes/context and full text without adjacent-file dependencies. JSON preserves
the original result, ISO dates, proposal and evidence; derived `display` data is
separate. Historical exports are never overwritten.

Live display calculations use an explicit current Europe/Oslo clock, shown
under Analysemetode and in JSON display.reference_clock. The original analysis
clock remains. Saved cards recalculate on GET/refresh, focus and once per visible
minute (deferred while interacting with the card), with no model calls.
Only future/current-day relevant meeting/befaring/webinar dates qualify as the
next event; publication and past events stay in other dates. Missing years and
times remain unknown. A date-only deadline remains I dag throughout that date;
there is no invented 23:59 cutoff.

Eligible calendar buttons download RFC 5545 .ics files. Date-only values are
explicit transparent all-day markers. Unambiguous Europe/Oslo times convert to
UTC, respecting summer/winter time. Missing/ambiguous dates or times, including
DST gaps/folds, have no calendar entry. No DTEND/DURATION, invitation, attendee
or external-account action is added. Calendar clients may render their own
default marker duration; no actual meeting duration is claimed. UID is stable
for repeated exports of the same record; DTSTAMP uses its original clock. TEXT
escaping, UTF-8 octet folding and CRLF follow
[RFC 5545](https://www.rfc-editor.org/info/rfc5545/). Source/title and relevant
time/scope uncertainty travel with the file. Exports are not calendar imports.

Loading shows actual fetch/facts/summary/save backend states with an
indeterminate active step. Empty-state copy is hidden while running. Fetch
cancellation prevents a late preview from being published; existing analysis
cancellation, duplicate-action and unknown-delivery safeguards remain.

## Focused checks and browser inspection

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

The standard browser-control kernel still fails initialization (assets path,
os error 3). An alternative using installed Edge, a temporary profile and
Playwright-core succeeded. Saved results and an original synthetic HTML fetch
fixture were served through the real app/controller; inference was prohibited.
Screenshots were inspected at 1440x1000, 390x844 and 1920x1080, without horizontal
overflow. Keyboard quote focus, all downloads, listing guidance, full-width
editing, explicit confirmation/revision invalidation, refresh, offline/online
recovery and fetching/cancellation were exercised. Representative normal text
contrast measured 6.59:1–12.63:1. An independent icalendar parser accepted actual
downloaded and generated markers. Actual running model-stage rendering is
covered by controlled controller checks, without fresh inference. Physical
projector, screen-reader and third-party calendar import behavior remain untested.
All results remain review drafts; source coverage and the provisional catalogue
are limited. No model training/download, paid inference or publication occurred.
