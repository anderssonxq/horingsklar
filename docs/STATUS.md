# Current status — narrow PDF prose fix and safe diagnostics, 29 November 2026

The shared matcher ignores only the individual **mobil** contact-keyword hit
followed by whitespace and the whole word **forbrenning**, case-insensitively.
Spaces, tabs, extracted line breaks and NBSP are supported. This PDF-only policy
applies to page prose, submitted questions, resolved answer points and the offline
evaluator's known authored prose. Stored text, questions, point wording, hashes,
offsets and citations are unchanged. Other hits in the same string still reject.
Notice checks, metadata, page labels, filenames and review fields remain generic;
the existing PLAN-ID exception remains restricted to labelled page headers.

`privacy_pattern_flagged` now carries bounded, value-free PDF diagnostics:
category, physical page/fixed input location, recognised metadata label (unknown
keys become **Other**) and capped counts. The API/browser cover intake/preparation,
question, answer-point and review-form rejection. No matched text, custom keys,
suspect filenames or rejected answer wording is echoed. A failed intake publishes
no document/viewer. Non-pattern PDF failures retain their existing fixed errors.

**327 Python tests, 26 controller checks and the documented synthetic CLI
run/verify pass.** Original synthetic controls exercise all prose paths, exact
bindings, remaining contacts, unchanged generic contexts/PLAN-ID, evaluator
provisional gates, bounded diagnostics and real HTTP upload/error/recovery routes.
An offline answer-response replay verifies safe answer-point failure metadata;
it is not a new model result. Edge checked actual synthetic uploads, refresh,
unchecked prepared review and the exact PDF link; desktop/390px error renderings
and desktop prepared-file screen were visually inspected. An isolated harness
forbids analysis/review actions and reports zero model-boundary calls.

The exact locally retained 38-page transport-strategy PDF was rechecked **read-only**
(SHA-256 `0639592b82f084ae86c13cb628d3c7b5ecdc5dd3d9a3aa60085f852e9a7412a9`).
Generic contact-keyword hits occurred on physical pages 25 (one) and 26 (two).
The revised PDF guard passes; extraction/check took 1.031 seconds. Original bytes
are unchanged. It was not prepared, admitted, reviewed or sent to a model.
This is neither privacy clearance nor an answer/retrieval evaluation.

Local-only checks/screenshots: `tmp/pdf-privacy-20261129/`. Matching/consistency
commit: `566f90f`. Prior student-review files remain provisional and untouched;
their human verification and the first frozen real retrieval run are separate
next steps. Teacher clarification about public contact details is still pending.
No public-email allowance, automatic redaction, review renewal or retry was added.
A pattern pass does not establish absence of personal information. No task model,
runtime/tokenizer or completion request; the normal app startup is checked
separately without loading the model. No prompt/retrieval/runtime/paper change.

## Previous checkpoint — evaluator consistency and provisional student pack

`retrieval-evaluation-2` makes every provisional case unassessable regardless of
origin, retaining it with a clear exclusion. Exact-bound quotations use their
actual full-page context and the unchanged PDF privacy policy; questions/key
prose, other page content and metadata remain checked. Both CSV modes retain
case status. Mixed-file aggregates combine eligible statuses; they are not
independent generalisation evidence. Production retrieval/aliases, prompts,
privacy rules, PDF/notice UI, runtime, paper and old evaluation bytes are unchanged.

**16 focused evaluator checks, all 319 Python tests, 24 controller checks and
documented synthetic CLI run/verify pass.** The four previously eligible synthetic
cases have identical coverage when reassessed against their retained selection;
no new retrieval was needed. Old version-1 runs/manifests remain untouched.

The local student pack is `tmp/evaluation-followup-20261128/student-review-v1/`:
`new-candidates.provisional.json` (nine bases + three spelling variants),
`regressions.provisional.json` (six familiar bases), `STUDENT-REVIEW.md/.html` and
`SOURCE-AND-NEXT-STEPS.md`. Total: 15 base families, 18 entries. Every material
qualification has actual required source groups; OR alternatives remain distinct
from ALL-required components. These are agent-prepared candidates on a familiar
document, not a verified key or independent held-out evidence.

The selected retained 74-page Planbeskrivelse has exact matching bytes and an
existing hash-bound user-review record. Its internal preparation/original mapping
is absent, not retrofitted. A matched prior external preparation report supplies
the original-byte identity and 1→1 physical mapping, checked against all 74 saved
text hashes. No excerpt/source was substituted, prepared or admitted now; the
rejected strategy document was not used. Real source material stays ignored/local.

Both real files passed validation-only at clean code
`29ee541c8acf295c544967d3180cc32c0fb0b0fd`: `run_allowed=false`, zero verified
human cases, no selection/metrics. No real retrieval evaluation or model/runtime/
token-preparation/source request was performed. Worksheet HTML has 18 correctly
bound question sections/whole quotations and resolving PDF links; representative
renderings were visually inspected. Content/answerability still require students.
The local continuation note `tmp/evaluation-followup-20261128/CONTINUE.md` records
the delivery SHA, local-only files, pending review and final operator shutdown state.

## Previous checkpoint — offline retrieval-evaluation harness

`horingsklar.retrieval_evaluation` adds validation-only and retrieval-only CLI
modes, fresh-output refusal, JSON/CSV, explicit PDF/record/original hash and page
mapping binding, and a freeze manifest written before unchanged production
retrieval. Page hit, exact union-of-interval span coverage, all required multipart
components and typo families have explicit denominators. Optional saved-context
audit distinguishes initial candidates, final retained IDs and actual citations;
missing historical code identity remains unknown. This is not model evaluation.

The committed original synthetic record/questions and incomplete human template
assert no human review. Synthetic control diagnostics are separate from human-key
metrics; unknown/unverified human cases are unassessable. Real run mode requires
a bound existing source review and a genuinely verified/frozen question set.
The available real Planbeskrivelse key remains provisional (`human_review=null`);
no new real-document benchmark or fabricated verification was performed.

**12 focused evaluator controls, all 315 Python tests, 24 controller checks and
the documented synthetic CLI run/verify pass.** Controls include wrong-text page
hits, partial/all multipart coverage, OR alternatives, adjacent/gapped spans,
source/hash/mapping rejection, unknown keys, paired accounting and historical
final-context separation. Source inputs, prior answers and journals stay read-only.
No real model/runtime/tokenizer/source requests, admission or service restart.
No retrieval, aliases, prompts, PDF policy, interface or paper changes in this task.

Validation and retrieval CLI commands also passed at clean code commit
`9fe7083519854da0af1c2f661498b8a4b75bd7d0`. Six original synthetic cases represent
five base families and one spelling variant. Three assessable bases have page
hits 3/3, required evidence groups 12/12, and complete multipart coverage 1/1;
the typo pair retains complete coverage. Unsupported/unknown cases are excluded,
and there are **zero human-gold cases**. Historical synthetic retained-context
IDs/text were checked against saved request messages without rerunning answers.
Results: `tmp/retrieval-evaluation-20261128/committed-run/`; identities and limits
are in its pre-execution freeze manifest. LF fixture bytes/pins are regression
checked for portable Git checkout; earlier diagnostic outputs remain separate.
Fourteen selected original input/run/code files remain byte-identical. The app
independently logged two `deliberate_user_action` PDF runs (intent count 96→98)
during this task; the evaluator did not initiate them or alter their records.

See [method and student handoff](RETRIEVAL-EVALUATION.md) for the 12–15 base-question
plan plus spelling pairs, exact inputs still needed and a separate exploratory
human task comparison. Answer correctness, usability/time saved and superiority
to another tool remain unvalidated. The running app was left untouched; this
standalone offline command does not require an app restart.

## Previous checkpoint — focused interface pass

Both notice/PDF functions are explained on entry, with the user's final heading
**Finn informasjon i høringen og PDF-en.** and a keyboard PDF jump. PDF starters
follow typing invalidation (including refresh); no starter submits. Supplemental
insufficient-support help opens the selected document's extracted text without
rewriting the saved message. Physical pages and optional PDF metadata labels are
distinguished. The awkward original answer/source wording remains unchanged.

One known audience and one positively assessed current feedback row share a
display heading only when text (NFC/whitespace only) and evidence sets match.
Withheld/unresolved feedback blocks grouping; historical unassessed results stay
separate. HTML/Markdown agree; JSON, source uses, meeting roles and gaps stay intact.

**303 Python tests, 24 Node controller checks and the documented synthetic CLI
run/verify pass.** Seven isolated Edge/Playwright checks pass, with desktop and
390px mobile images visually inspected. Three copied before images and six new
after images, labelled saved/fixture origin, are under ignored
`tmp/focused-ui-20261128/`. Selected original fixture/run hashes stayed identical;
PDF JSON and historical notice Markdown downloads match the prior capture bytes.
Zero real model/token-preparation requests, zero source fetches and no real PDF
admission/human-review assertion. Test models are doubles. No prompts, retrieval,
privacy, runtime, policy or paper files changed. User benefit remains unmeasured.

The selected-passage explorer and honest preparation-expiry countdown were
inspected only; smallest compatible approaches are recorded in PRODUCT.md.
Other larger candidates remain deferred. No physical-phone, screen-reader,
200% zoom, fresh public fetch or live-inference verification was performed here.
The owned main app at **http://127.0.0.1:8502** was left running, not restarted.
An owned, idle graceful restart is still needed for the new Python grouping code;
reload the browser afterwards. Use `.\start-horingsklar.cmd --port 8502` only after
stopping that verified idle instance through its existing mechanism.

## Previous checkpoint — incremental PDF metadata history repaired

Reproduced at `046a341`: the supplied original synthetic PDF (SHA-256 pinned in
`tests/test_pdf_incremental_metadata.py`) has empty current Info and an earlier
author-bearing revision. Version 1 returned `changed=false`, retained `/Prev`
and the historical marker, and falsely listed a fresh-metadata check.

`pdf-metadata-preparation-2` makes revision history force the existing bounded
fresh rewrite. Detection covers classic trailers and xref-stream history in
pypdf 7.1.0's cached objects. Output must contain no remaining history. Explicit
fresh-write/history flags and path-specific checks distinguish fresh rewriting
from a clean byte-identical copy. No marker-specific production rule was added;
original bytes, source text, images, labels, navigation and limits stay intact.

Five new pinned synthetic regressions pass: supplied empty Info, null Info /
omitted Info inherited by the parser, incremental xref streams, genuinely clean
non-incremental input, and visible-marker preservation with unchanged visible
privacy rejection. Exact source hash, text, prepared page/quote bindings and
provenance are checked. The supplied page renders pixel-identically at 144 dpi;
preparation took 0.015s. The retained 74-page plan passed preparation/integrity/
privacy only in 5.796s total (5.765s worker); it was not admitted or reviewed.

**300 Python tests, 20 controller checks and the documented historical demo pass.**
No model requests or real human-review assertions. Prior answers/journals and
version-1 records remain unchanged. Review/confirmation UI, 15-minute expiry,
retrieval, prompts and request policy are unchanged. Unsupported structures and
semantic/retrieval limitations remain as previously documented.

The existing launcher already configures local temp/cache paths before Python.
It was reused unchanged. Direct development Python commands received checkout-
relative TEMP/TMP, PIP_CACHE_DIR and PYTHONPYCACHEPREFIX before interpreter start;
no global settings, Codex installation, model locations or assets were changed.
No further cleanup or large clean-install/model copies were performed.
Normal launch remains `start-horingsklar.cmd --port 8502`,
**http://127.0.0.1:8502**; model loading is unnecessary for preparation.

## Previous checkpoint (preserved)

# Automatic PDF document-metadata preparation, 28 November 2026

Normal original-file selection now uses **Klargjør PDF for gjennomgang → open
the exact prepared PDF → genuine review → Bekreft og bruk denne PDF-en**.
Supported PDFs need no external metadata script/editing. A fresh local copy
neutralises document Info/XMP and removes unreachable objects; original files,
visible content and prior outputs stay unchanged. Original/prepared SHA-256,
preparation version and safe change categories follow the prepared document's
identity into new source/citation exports. No removed values enter diagnostics.

Preparation precedes admission, inside the existing cancellable child and one
60-second overall deadline, with unchanged file/page/text/content-stream/JSON
ceilings and a bounded output writer. The unchanged privacy guard still rejects
flagged page text. Preparation/integrity/unsupported/privacy failures are distinct.
Prepared copies expire after 15 minutes/replacement/graceful shutdown. Refresh
never restores a checked review box. Bundled synthetic bytes and null review stay
unchanged. Qwen, prompts, retrieval, notice pipeline and request policy are intact.

**295 Python tests, 20 controller checks and the documented historical demo pass.**
Seven new synthetic controls cover original Info/XMP `/Order` pattern, obsolete
metadata, visible rejection, labels/bookmarks/internal links, structural mutation,
original/prepared limits, malformed/active/encrypted/form rejection, child
cancellation/timeout cleanup, exact review/viewer/citation binding and expiry.
Three synthetic pages, including an image, render identically at 144 dpi.
Edge/Playwright exercised real HTTP/UI prepare/open/review/confirm, checkbox edit
invalidation, refresh, lazy page text/keyboard opening, visible-pattern rejection,
bundled PDF and synthetic notice baseline save/refresh. Desktop and 390px mobile
screenshots were visually inspected; no horizontal overflow or JS errors observed.
Browser confirmations were simulated only on original synthetic controls, never
on a real source. Tests used test doubles/baseline, not Qwen completions.

The locally retained **74-page full plan** passed preparation-only through the
actual bounded worker: **4.547s worker / 4.578s total** on the final source check,
prepared **4,557,504 bytes**,
extraction JSON **176,151 bytes**. All text/page/label/root-structure/stream checks
and unchanged privacy check passed. An earlier concurrent-check observation was
6.078s / 6.984s; neither is a performance guarantee. No real PDF was admitted or marked reviewed. Full
page rendering is not performed during ordinary uploads; representative original
synthetic fixtures provided rendering checks. Source/earlier derivatives remain.
All **13,700** snapshotted existing run/journal files remained byte-identical;
development count remains **52**, with **zero new model requests**.

Limitations: encrypted/signed/form/active/embedded-content PDFs and unsupported
metadata/structures fail explicitly. Existing ceilings can reject complex files
below 20 MB. Image pixels are not decoded in preparation; encoded image bytes are
preserved. Passing checks does not establish visible-content privacy, rights or
semantic answer accuracy. Real human review remains essential. The known multipart
retrieval issue is separate and unchanged.

Normal desktop launch: `start-horingsklar.cmd --port 8502`, browser
**http://127.0.0.1:8502**. Loading a model is unnecessary for preparation/review.

## Previous checkpoint (preserved)

# Bounded larger local PDFs, 27 November 2026

One reviewed text-PDF now allows **20,000,000 bytes / 200 physical pages**,
**1,000,000 text characters total / 60,000 per page**, **60-second extraction**
and **8,000,000-byte result JSON**. The **2,000,000-byte decoded-stream guard**
remains. Encoded/body/mapping/UI limits derive from the server policy; other
request routes remain 65,536 bytes. Friendly asynchronous Norwegian errors and
on-demand exact page text replace raw failure codes and eager document previews.
Review/privacy/source offsets and the six-passage/7,000-character retrieval,
6,144 formatted-input/2,048 output bounds and one completion/question stay intact.

[Larger-PDF method/results](LARGER-PDF.md) and
[shareable evidence](../evidence/product/larger-pdf-20261127.json) record the
committed source `dadb35b520ae70301e4b3f9d82de501669b2000b` and exact generator.
Actual original-synthetic fixture **9,103,341 bytes / 100 pages / 35,968 text
characters**, all readable, with disclosed uncompressed comments accounting for
most file bytes. This exercises transport/text pages, not image-heavy capacity.
Actual browser upload **12,138,028 bytes**, extraction **0.890s**. The beyond-page-80
question answered four metres on **PDF-side 91**, printed label 90, in **9.359s**;
unchanged library control passed on **PDF-side 2** in **3.062s**. Exactly **2/2**
completed local Qwen/Vulkan0 RX 6950 XT requests, journal **50 → 52**, no retries.

The actual browser file-input path used an **isolated hash-bound synthetic harness**
in place of real-upload review for that one exact fixture, with **human_review=null**
and unchecked review control. Production has no arbitrary synthetic upload bypass.
Exact quotes/hash/page links, JSON/display, keyboard focus, lazy pages and refresh
passed; live answer screenshots and the source answer page were visually inspected.
Eight focused controls include actual 200-page/201-page bounds, small artificial
limits, mapping, friendly errors and owned extraction cancellation/timeout cleanup.
**288 Python tests, 20 controller checks and documented historical demo pass.**

Prior source responses, journals, frozen evaluation inputs/labels and successful
clean-export evidence remain unchanged. Of 13,611 compared files, 13,610 were
identical; the preserved running desktop runtime appended 55 log bytes with its
original prefix verified unchanged. No real source was admitted/reviewed by the
agent; the original fv.33 file already fitted the old bounds and is not made
eligible by this change. Earlier semantic PDF limitations remain.

Updated normal app: **http://127.0.0.1:8502**, verified healthy from
`start-horingsklar.cmd --port 8502`; ownership in
`tmp/product-larger-pdf-20261127/ownership.json`. The user's older loaded session
on 8501 was preserved instead of restarted. Normal review rejection, bundle/lazy
page extraction, current limits and notice navigation passed with zero additional
completions; new normal model is not loaded. The owned idle validation server was
closed. Multi-PDF, remote attachments, OCR and map/table reasoning remain absent.

## Previous checkpoint (preserved)

# Setup acceptance closeout, 27 November 2026

Original 17-case console capture is preserved unchanged under
`evaluation/results/20261127-initial-console.txt` (UTF-16LE/BOM, 2,620 bytes,
SHA-256 `8e0d5ed92acf8717924ceeb2f8fcb688aba4a616efc354cfd7edb56540e90a12`).
All case outcomes/timings and final path match the original full JSON. A separately
labelled UTF-8 reading copy and provenance note support paper-session reading;
no missing repair console was reconstructed and old results remain unchanged.

Two offline repairs: cache copies use owned staging, complete size/hash verification
and non-overwriting promotion, with tiny interruption/recovery/mismatch controls.
Evaluation source/result binding failure now prevents a passing classification;
the valid control is unchanged. No model prompts/retrieval/rubric changes.
**280 Python tests, 20 controller checks and the documented historical demo pass.**

Source **`ddbb40a5ba9e624cb61751b68b7503a9a6367979`** was committed before a new
clean tracked-file export, preserving the earlier export. Independent CPython
3.12.10 and actual pip installation plus the explicit verified asset cache worked
through `start-horingsklar.cmd`. Exactly two deliberate synthetic browser actions
succeeded: notice **20.343s / two completions**, PDF proposal question **2.703s /
one completion**. Actual backend: **Vulkan0 / AMD Radeon RX 6950 XT**, unchanged
Qwen/llama.cpp pins. Notice deadline/meeting/separate audiences/reference/summary
and the PDF reading room/120 m²/purpose/scope with exact physical-page-2 quote all
pass. Actual PDF page-link opening, JSON downloads, Markdown, keyboard sources and
refresh were checked; screenshots were visually inspected. No retries or new
under-16/typo/scope experiments. Desktop development journal remains **50**;
normal-use request records are separate in the new export. All 13,574 captured
pre-existing run/journal/result files retain their hashes. `paper/` is untouched.

[Acceptance results, screenshots and full shareable provenance](../evaluation/results/20261127-acceptance.md)
are two observations, not a benchmark. The owned idle acceptance app was gracefully
closed after checking completed jobs; original desktop app remains healthy at
**http://127.0.0.1:8501**. Earlier PDF limits, cold downloads/other hardware and
real-source fetch availability remain unestablished; no ordinary-use blocker
was observed in these two tested paths.

## Previous checkpoint (preserved)

# Setup and bounded product evaluation, 27 November 2026

`start-horingsklar.cmd` now handles first setup and later starts relative to the
checkout: installed independent Python prerequisite, project venv/dependencies,
pinned asset verification/download/cache reuse, and ordinary presentation startup.
See [SETUP.md](SETUP.md). A no-Git export in a path with spaces created its own
environment using independent CPython 3.12.10, installed pypdf 7.1.0/tzdata 2026.6
through pip and reused explicitly supplied verified desktop assets. Two CMD
launches, reuse, clear missing-prerequisite/offline-asset/hash failure, recovery,
occupied-port rejection, idle graceful restart, fixtures and extraction passed.
The isolated export also loaded Vulkan0 successfully and closed it without any
completion. Cold model downloading was not tested. Other GPU vendors/CPU completion speed are
not verified; the actual local live suite used Vulkan0 / AMD Radeon RX 6950 XT.
The old 6950-name requirement is removed; enumerated device/explicit CPU selection
is available. The website is running at **http://127.0.0.1:8501** in presentation
mode; model loading remains deferred until deliberate analysis.

The frozen [17-case manifest](../evaluation/current-product-cases.json), reusable
opt-in runner and [concise/full results](../evaluation/results/20261127-results.md)
separate actual inference from offline/simulated checks. Initial requests: 12;
one explicit audience repair/control replay: 3. Policy-v2 journal **35 → 50**,
14 completed and one intentionally cancelled with unknown send state retained.
All 13,044 pre-existing run/journal files retain their captured hashes; historical
quotas/results and `paper/` are unchanged. No PDF answer was regenerated.

The original library notice reproduced `v2_conflicting_audience_roles`: the
whole-notice candidate was selected for both roles. Exact role-scoped blocks now
preserve wrapped qualifications and remove that broad eligibility when separate
role evidence exists. Conflict validation stays enabled. The identical original
and normal control pass; normal overview has generated summary, original uses
honestly labelled source-excerpt fallback. Missing year stays unknown; admission
rejection and genuine deadline despite injected override pass. PDF proposal and
wording variation pass; cost correctly abstains. Remaining PDF limits: under-16
answer omits booking/no-drop-in/scope qualifications; typo retrieves no passage.
The scope answer correctly limits the area to the reading room but adds an
irrelevant workshop point; frozen lexical grading marks it wrong for omitting
“120”. That verdict and the separate provisional interpretation are both kept.
These synthetic checks are not general model accuracy or independent human gold.

Four simulated dependency faults propagate without retries; both summary faults
retain facts and a labelled excerpt. Actual local tokenization accepts 6,144 and
rejects 6,145 formatted input tokens; 2,048 output limit and simulated overflow
guard pass. Actual processing cancellation took 0.578s with verified owned cleanup;
double action and three refresh GETs retained one dispatch. **277 Python tests**,
**20 controller checks** and the documented historical demo pass. Exact offsets,
page quotations and current PDF renderer were checked mechanically. Actual Edge
exercised initial/example/return-to-URL and synthetic PDF extraction without
generation; initial screen and labelled saved card/source focus at desktop/390px
were visually inspected. That card was a render preview, not fresh inference.
No physical projector, other GPU or cold-download success is claimed.

## Previous checkpoint (preserved)

# Saved demonstration readiness, 14 November 2026

The completed user-operated two-part retest is available at
`runs/pdf-questions/20261114T192918446489Z-37fb4925`: **153.686 seconds on the
laptop CPU**, one request. The actual raw response/payload and saved final answer
include realignment rationale (excerpt 5 / original 17, plus summary 1 / 4) and
the speed-limit-compliance assumption/risk of higher speeds (excerpt 11 / original
23). Saved retrieval/request passages agree; exact quotations bind to PDF SHA
`0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706`.
Earlier failure `20261114T183518099793Z-09493fe6` (166.237 seconds) has no speed
passage in its request and omits the warning. Neither answer was regenerated.
Repair/handoff checkpoint: `f750954141505a34402296b9e7c2f4faf9c5d29d`;
the request format itself does not record Git SHA. This controlled development
case is successful, not a general model-accuracy claim. Its short rationale still
omits the farmland disadvantage present in the source quote.

`python -m horingsklar.saved_demo --port 59003` provides a separate read-only
loopback viewer: real saved fv. 33 notice, width failure/retest, speed failure/
retest, and the already saved offline duplicate-removal replay. Every view is
labelled **Lagret demonstrasjonsresultat – ikke ny analyse.** Source PDFs are
selected by exact hash/pinned document record, ignoring old C: paths and similar
filenames. Notice dates use an explicitly historical clock. Source links,
Markdown/JSON and eligible calendar downloads use no completion or source fetch.
Raw runtime metadata is not exposed. The normal app/workflow is unchanged.

See [DEMO-GUIDE.md](DEMO-GUIDE.md) for all launch/open commands, live versus saved
storyline, source checking, fallbacks and remaining desktop/projector rehearsal.
The university's live workflow requirement remains; saved views are backups.
No real completion was made in readiness work. Desktop journal remains 35 and
all original evidence is preserved. GPU loading/inference still needs an actual
rehearsal; laptop CPU timings are not GPU measurements.

Readiness checks: **264 Python tests**, **20 notice-controller checks**, and the
documented demo pass. Actual Edge inspected all six saved pages, keyboard quote
focus, matching PDF-page links, JSON/Markdown and historical calendar downloads,
refresh and desktop/390px layout. All six desktop views and notice/speed-answer
mobile screenshots were visually reviewed; the main app's initial/example/return-to-URL flow was also
checked without analysis. No external request or model/fetch action was made.
Read-only HTTP server stop/restart is checked in temporary fixtures; main-app
restart recovery is covered by the existing controller tests. No main-app
restart was needed, and no actual main-app restart is claimed for this task.

## Previous checkpoint (preserved)

# Bounded explicit-clause retrieval, 14 November 2026

The preserved two-part realignment/speed failure is reproduced against the
unchanged f674bf7 whole-question BM25 baseline. Speed remains global rank 8, but
balanced clause selection includes it at context position 4 alongside the choice
rationale at position 1. Five of six baseline passages retained; 5875 characters.
One-result-per-clause candidate failed; two per clause recovers complete source
spans for the rationale/trade-off and speed assumption/risk/enforcement scope.
Seven other real controls retain exactly the same context. Two additional
synthetic cases preserve both facts; baseline already covered them. Strict
comma/interrogative recognition falls back for quotes, conditions and negations.
37 focused PDF tests, all 255 Python tests and documented demo pass. All 136
original run/PDF/key/journal files unchanged. Zero new model completions; no app
restart. A separate restart and one user-operated retest are justified, not
performed. White-paper evidence: docs/PDF-MULTIPART-RETRIEVAL.md. Private PR #3
must remain open/unmerged; no model-answer accuracy claim.

## Previous checkpoint (preserved)

# PDF exact duplicate points, 14 November 2026

Preserved user-operated retest `20261114T182045040319Z-31fe414e` used updated
retrieval and cited planned width on excerpt 1 / original 4. Its raw Qwen response
already contains three overlapping points, including an exact duplicate. Parsing
and rendering preserve those; citation binding correctly creates one source entry.
New resolution merges exact NFC/whitespace-equal points only, retaining all
citations, original_points and a versioned normalization audit. Offline replay
renders two points, preserving the longer curvature statement; semantic overlap
remains. Old runs/results are not rewritten. No prompt/retrieval/model changes.
29 focused PDF tests, 247 full Python tests and documented demo pass; all 97
pre-task evidence fingerprints unchanged. Zero new completions. White-paper
observations and limitations: docs/PDF-ANSWER-REPETITION.md. PR #3 stays open/private.

## Previous checkpoint (preserved)

# Offline width retrieval repair, 14 November 2026

Second PC checkout: C:\Users\brage\horingsklar, feature/working-prototype.
Narrow compound matching plus soft existing-heading weighting moves the exact
planned-width passage from rank 7 to rank 1. Existing width stays first for the
explicit existing-width question. Six other fixed control rankings are unchanged.
All 241 Python tests and the documented demo pass; exact original retrieval was
reproduced from both saved runs. Full comparison: docs/PDF-RETRIEVAL-WIDTH.md.
No model completions; original saved failure, PDFs and journals are preserved.
The speed-caveat retrieval miss remains unresolved; no model-accuracy improvement
is claimed. One separately authorized model retest is justified, not performed.
PR #3 must remain open/unmerged, with the repository private.

## Previous checkpoint (preserved)

# PDF planning-reference admission, 14 November 2026

PDF page text now accepts a standalone `PLAN-ID:` header with a year-prefixed
eight-digit reference (1900–2099), ending the line or followed by `SAKSNUMMER:`.
Only its numeric span is exempted in a temporary validation copy. Original PDF
bytes, text, hashes, passage IDs, offsets and page bindings are preserved. Other
numbers on the same page, emails, flagged wording, filenames, printed labels and
all metadata retain the ordinary privacy guard. Notice admission and explicit
human review are unchanged. Ambiguous text and other identifier formats remain
conservatively blocked; recognising a label does not verify public provenance.

Checks: **233 Python tests**, including five new synthetic planning-reference
controls, **20 controller checks**, and the documented demo pass. Controls
reproduce the original guard failure, accept different labelled references,
reject genuine phone numbers elsewhere on the same page, ambiguous numbers and
flagged metadata, and verify unchanged source/quotation bindings and review
requirements. No fresh model generation, no real-document admission and no
human-review record were made. Development journal remains **35**. The user's
four reviewed-excerpt answers and all earlier saved results were left untouched.

## Previous checkpoint (preserved)

# First local PDF questions, 14 November 2026

The browser now supports one reviewed local text PDF, or the included original
synthetic-library.pdf, in a separate document-answer section. Per-page extraction,
document SHA, printed/physical page distinction, exact quote offsets, BM25 and
bounded token preparation lead to at most one local completion per explicit
question. Code attaches verified exact excerpts labelled PDF-side N. The notice
card remains separate; known attachment links are unread links only. Existing UI,
notice prompts, runtime, calendar exports and downstream assessment are preserved.

Actual retained Qwen3/Vulkan results, run once each: proposal/120 m² reading room
and purpose supported by physical PDF-side 2 (printed 1), **17.672s** including
startup; unsupported cost returned the required insufficient-support message,
**0.891s**; workshop booking/adult-accompaniment/scope conditions supported by
physical PDF-side 3 (printed 2), **3.656s**. The first answer awkwardly includes
some heading wording, but its claims are supported. These are synthetic live
demonstrations, not evidence of general model accuracy or a real-document review.

Retained runs: `runs/pdf-questions/20261114T133555678802Z-748a4934`,
`20261114T133613765773Z-06502562`, `20261114T133615161109Z-c1ea9905`.
Raw responses/results and screenshots under `tmp/pdf-live-current` are preserved.
Resume re-resolved their original payloads and checked every quote/page binding;
all 60 retained run files and all 58 prior journal files were unchanged. Exactly
three new requests (33–35), stage **pdf_answer**: journal count **35**, with no
regeneration on resume and no reset/reclassification of earlier attempts.

Checks: **228 Python tests** passed in the retained current-source run; a fresh
**20 notice-controller checks** and documented demo pass. Focused PDF checks cover
hash/page/span binding, scanned/mixed/encrypted input, bounds, explicit review,
excerpt mappings, context fitting, insufficient support, cancellation, single
generation and session/double-action guards. Real Edge live checks covered three
questions, double click, running refresh, downloads and mobile source navigation.
Resume Edge checks blocked PDF-question POSTs: notice baseline save/download/
refresh, PDF selection, review guard, retained-answer rendering, original PDF
route, edited-question refresh and desktop/mobile keyboard navigation all pass.

No real PDF was eligible with a completed human review. The fv. 33 plan was not
ingested. A person must review any real selected file/excerpt for identifying
material (including visual/metadata content), rights and coverage before use.
Limits: one local PDF, 8 MB/80 pages; no OCR, embeddings, remote PDF download,
multi-PDF or map/table reasoning. Extraction/retrieval can miss material and
citations alone do not establish semantic correctness. App: **http://127.0.0.1:59002**.

## Previous checkpoint (preserved)

# Input/result usability, 14 November 2026

The start screen now explains URL/PDF limits, internet retrieval vs local
analysis, expected outputs and visible example selection. Preview has readable
source/count wording, correct zero/singular/plural redactions, explicit character
limit, shorter confirmation and user-controlled expansion. Exact confirmation
hash/revision handling and the return-to-URL fix remain.

New completion collapses preserved input with Endre/Ny høring and focuses the
result once. Reopening survives refresh/passive GETs. Saved-result recovery no
longer disables focused input, and cannot overwrite an edit made during the GET.
Sources show their actual uses and stored sentence context with exact span
highlighting; technical IDs/offsets are collapsed. Submission fallback is always
available, with official-source or original-text links. Review gaps distinguish
missing extraction, withheld wording and genuinely unresolved interpretation in
HTML/new Markdown; underlying assessment states and historical exports stay intact.
Mobile calendar buttons/tap targets are clearer; calendar semantics are unchanged.

Checks: **218 Python tests**, **20 controller checks**, documented demo, and Edge
desktop/mobile interactions with synthetic HTTP/display fixtures and deliberate
no-model baseline saves. Confirmed exact privacy binding, completion focus once,
reopen/new hearing, refresh/passive updates/edit races, source/context navigation,
no-URL fallback and missing/withheld/unresolved wording. Representative inspected
PNGs and fixture notes: `tmp/ui-feedback/usability/`. No fresh model output or
model-accuracy claim: **zero new generations**, journal **32**. Prompts, extraction,
downstream decisions, runtime and request handling remain unchanged. Physical
projector and screen-reader use are not verified. App: **http://127.0.0.1:59002**.

## Previous checkpoint (preserved)

# Clearer cards and calendar downloads, 14 November 2026

Navigation follow-up: manual/example input now offers **Bruk lenke i stedet**.
It clears incompatible text, preview/confirmation and result through the existing
draft revision, focuses the URL field and never fetches/analyses by itself.
Both return-to-URL → explicit fetch → new-preview paths and route/preview refresh
passed controller, real HTTP fixture and Edge keyboard checks. Busy/recovery/
pending-action guards remain. **215 Python tests**, **16 controller checks** and
the documented demo pass; no new model generation (journal still 32).

The URL workflow now has one primary action at a time: Hent høring, then a large
editable preview and Bekreft teksten og lag oversikt. That explicit click records
the exact revision/hash and confirmation action. Edits/replacement/URL changes
invalidate confirmation; app restart defaults to blank URL input. Full-width
preview, preprocessing counts/placeholders and specific listing-page guidance
are available. Fetch/analysis recovery, deduplication and cancellation remain.

Cards put title/source, one draft statement and attachment scope before deadline,
next upcoming event, summary and practical information. Ordinary missing fields
and withheld/unresolved fields have separate compact lines. Numbered references
open/focus exact quotations; summary references retain the actual grouped source
basis. Sources, complete cleaned text and withheld reasons share Kilder og utdrag.
Model/runtime/time/diagnostics are under Analysemetode. Markdown/JSON remain
visible, complete and standalone; old results/exports are never rewritten.

Current Europe/Oslo display clocks drive relative dates independently of the
saved analysis clock, without inference. Publication/past events are not next
events. Eligible .ics downloads use explicit all-day markers for date-only
values or correct UTC instants for unambiguous Oslo times. Missing/ambiguous
dates/times produce no entry. No invented cutoff, end time/duration, invitation
or external-calendar action. Identity stays stable across repeated exports.

Checked: **214 Python tests**, **13 controller checks**, documented demo, actual
HTTP/Markdown/JSON and independent icalendar parsing of seven exported markers
plus the browser download. Focused cases cover missing/unclear/withheld fields,
missing years/times, passed dates, summer/winter/DST, escaping/folding, source
navigation and GET-only refresh/download. Models, prompts, two-stage analysis,
downstream assessment and policy are unchanged: **zero new generations**, journal
still **32**. All 76 original negative/positive run files checked byte-identical.

The standard browser-control kernel still fails (assets path, os error 3), but
installed Edge worked through a temporary Playwright-core profile. Screenshots
were inspected at desktop 1440x1000, narrow 390x844 and projector-format 1920x1080,
without horizontal overflow. Saved complete/withheld/missing/missing-year/past
cards, keyboard quote focus, downloads, synthetic URL fetch/preview, explicit
confirmation/edit invalidation, draft refresh, offline/online reconnection and
fetch cancellation were exercised. Measured main text contrast: **6.59–12.63:1**.
Model-stage loading/cancellation is covered by controlled backend/controller
checks; no fresh live generation was used for this interface change. Physical
projector, screen-reader and third-party calendar import behavior remain untested.

Only the recorded Høringsklar-owned app was restarted. The current presentation
app is healthy at **http://127.0.0.1:59002**; Qwen is available to load on deliberate
analysis. Future launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`
(default http://127.0.0.1:8501). PR #3 remains open/unmerged, auto-merge off.

## Previous checkpoint (preserved)

# Downstream request/offer mitigation, 14 November 2026

A bounded clause/context assessment now runs after model selection, before selected
passages enter current feedback_request / individual_conversations fields. It
retains direct current requests/offers with their full qualifications, withholds
clear historical receipt/unavailability/hypothetical offers, and uses unresolved
source information for unclear, descriptive or conflicting wording. It does not
blanket-reject "ikke", "hvis" or past tense. No other factual fields are assessed.

The original model proposal stays unchanged. Derived decisions, reasons, source
clause spans/context and field states are separate in result JSON and
field-assessment.json. Withheld/unresolved selections stay as exact, clearly
labelled source information in HTML/Markdown/JSON. Empty current fields say
"Ikke avklart", not that the source contains no relevant information. This is a
product mitigation of model errors, not evidence of correct model selection.

Offline replay of the actual unchanged saved negative response now withholds
historical feedback and unavailable booking (historical_receipt /
explicitly_unavailable). Proposal summary, deadline and other valid fields match
the original. The saved positive response retains the actual request AND complete
qualified offer; it is not all-empty. The earlier fv. 33 general plan-comments
request and landowner offer also remain under the same downstream assessment.

New replay exports, unchanged raw requests/responses/proposals, separate derived
assessments and replay metadata are under ignored
`runs/product-replays/current-fields-20261114T020335Z-2d105b35/negative` and
`.../positive`. Original negative/positive files remain byte-identical. Their
schema, messages and summary inputs match the current unmodified model-facing
functions. No prompt, model, runtime or development-policy change; **zero new
generations**, journal still **32**.

Checks: **202 Python tests**, **10 controller checks**, documented demo pass.
Focused original synthetic controls cover different negated booking/receipt
wording, mixed historical/current requests, qualified offers, unrelated negatives
and past events, governing future conditions, context-bound fragments, conflicting
clauses and unresolved descriptive wording. Actual replayed HTML visible text,
Markdown, JSON, source spans and standalone anchors were inspected.

Coverage is intentionally limited to recognised direct wording and clause
relationships. Indirect references, complex scope/co-reference and unfamiliar
forms require review; the assessment is not a general Norwegian semantic parser.
It assesses selected passages and does not recover requests/offers the model omitted.
No new live model-accuracy claim is made. Visual controls still fail initialization
(kernel-assets path error, os error 3). Only the recorded Høringsklar-owned app was
restarted through its authenticated shutdown endpoint. The repaired presentation
app is healthy at **http://127.0.0.1:61107** for this session's browser check.
Standard future launch remains `& "D:\Projects\horingsklar\start-horingsklar.cmd"`.
PR #3 remains open/unmerged.

## Previous checkpoint (preserved)

# One-shot live selection check, 14 November 2026

Code checked: 0c8ad0c3087ce4eea8ff8b1d5e70e9eaf7fa7e99, current product service
via actual app HTTP, Qwen3-8B Q4_K_M / Vulkan. Two clearly labelled original
synthetic library notices ran ONCE each. Both propose longer opening hours and
a new reading room, with deadline 18 December 2026 at 13:00.

- **Negative/historical: FAILED**, despite saved/structurally accepted status.
  feedback_passages selected "Vi mottok innspill til planforslaget i forrige
  runde."; conversation_passages selected "Det er ikke mulig å reservere tidspunkt
  for egen samtale." Neither supports a current request/offer. HTML, Markdown and
  JSON retain these wrong field selections. Neutral rendering adds no booking
  availability, but the model did not abstain. Supported proposal summary and
  deadline were correct. **20.735s service**, including startup; **21.094s HTTP**.
- **Positive/qualified: PASSED**. The opening-hours feedback request, including
  "også om tiltak som ikke omtales særskilt", and the full offer beginning "Hvis
  du ikke kan delta på møtet" were retained with exact source passages. Proposal
  summary and deadline were correct; the result was not all-empty.
  **6.609s service**, loaded model; **6.969s HTTP**.

Each action sent exactly **2 requests** (facts + summary): **4 new completions**,
append-only records 29–32; total recorded attempts 32. No repeated generation,
implementation/prompt change or retrofit of the failed result. Both summaries
use only the supplied proposal paragraph. Source spans/quotes and export anchors
match; this mechanical traceability does not make the negative selections valid.
Actual HTML visible text, downloaded Markdown and JSON, raw factual and summary
responses were inspected. Older journals/records remain byte-preserved.

Private retained runs:
`runs/product/20261114T013433586012Z-14388b10` (negative),
`runs/product/20261114T013454716452Z-541508b5` (positive).
Inputs and downloaded exports are under ignored
`tmp/live-abstention-114782b741cf4c9d8afd0d29d879d818`.

The development app/model was closed after the checks. A presentation-mode app
was left running for manual browser inspection at **http://127.0.0.1:65363**
(this session's address), with health/UI/model-status endpoints verified.
No visual browser check or new unit-suite run is claimed for this documentation-
only continuation. Remaining concrete problem: live negative/historical field
selection despite the abstention-capable schema/prompt. PR #3 remains unmerged.

## Previous checkpoint (preserved)

# Passage-selection abstention, 14 November 2026

Contract v10 permits empty summary/feedback/conversation selections in schema AND
adapter even when keyword candidates exist. Candidates are explicitly not proof;
the prompt distinguishes current requests/offers from historical, negated,
hypothetical and descriptive mentions while retaining legitimate qualifications.
The blanket feedback "ikke" exclusion is removed. HTML/Markdown use neutral
conversation-source wording and never add "Bestilles særskilt".

193 Python tests, 10 controller checks and the documented demo pass. Focused
original synthetic controls exercise both reported negative examples through the
actual adapter, positive general comments requests, live conversation offers,
unrelated negative wording and qualified offers. An application-service double
check saves an abstaining card without dispatching a summary. Forced negative
selection render checks confirm that booking availability is not invented.

Actual model: **zero new completions**. Existing fv. 33/library recorded responses
still validate and render under the new adapter in offline replay; this is not a
fresh model-selection success. Durable attempt count remains 28. Model/runtime,
two-stage design, fallback, dates, source links, policy and historical records are
unchanged. Launch remains `& "D:\Projects\horingsklar\start-horingsklar.cmd"`;
restart an older app and open `http://127.0.0.1:8501`. PR #3 stays open/unmerged.

## Previous checkpoint (preserved)

# Two-stage source-supported overview, 14 November 2026

Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`; open
`http://127.0.0.1:8501`, restarting an older instance. Branch
`feature/working-prototype`; PR #3 stays open/unmerged.

Contract v9 selects facts and proposal/purpose passages first; a short second
request sees ONLY those selected passages, with no hashed IDs or quote-copying
burden. Code attaches that supplied basis. Feedback/submission use selected exact
wording. A failed summary keeps facts with a labelled source-excerpt alternative.
Both stages have separate intents, outcomes, preflight, cancellation and timeouts.

Actual fv. 33 URL: fetch **0.422s**, analysis **44.266s** including startup;
facts generation **31.750s**, summary **2.250s**. Summary explains road width,
curvature, ditches and roadside improvements; all are supported by its supplied
passages. Correct deadline 4 December 2026/time unspecified, meeting 17 November
at 18:00, reference 2025/7314, respondents/public-meeting attendees unspecified.
Bookable landowner conversations are separate. The general comments-on-plan request
and submission instructions are present, not invented specific questions.
Original synthetic library example: **10.500s**, supported opening-hours/meeting-
places purpose, explicit respondents/attendees, requested topic and practical fields.

The final narrow editorial rule removes a supported date-only deadline repetition
from overview display, preserving generated text and the omission reason in JSON.
This was checked offline against the completed actual responses, with no further
generation. Compensation limitations are secondary source information. Repeated
fact evidence is expandable, all underlying IDs retained. Main dates are Norwegian;
JSON dates remain ISO. Actual HTML/Markdown/JSON and source support were inspected.

User authorization removed the product lifetime cap through
config/product-development-policy.json. Old allowance header + all 20 attempts
are byte-preserved. **8 new requests** (two intermediate analyses, two revised
analyses) append as 21–28 under policy-v2, each facts/summary separately recorded;
no automatic retry, relabelling or historical experiment limit change.

Final real run: `runs/product/20261114T001705226209Z-48abd139`; synthetic:
`runs/product/20261114T001749806387Z-c48f11e8`. The user's saved manual run
`runs/product/20261114T000019939091Z-ebaba154` (01:00:19.943760+01:00,
50.422s, deliberate_user_action) and all exports remain byte-identical.

Browser controls still fail initialization (kernel-assets path error, os error 3).
Checks: **189 Python tests**, **10 shipped-controller checks**, and the documented
demo pass, including summary failure/unknown-send fallback and cancellation before
the second dispatch. No additional model calls were needed for export checks.
Visual layout/clicks, preview editing, confirmation, refresh/progress/cancellation
and downloads need a human browser check. Source coverage remains Innlandet HTML;
attachments are never analysed. Pattern eligibility is conservative, not a semantic
accuracy guarantee. All cards are review drafts.

## Previous checkpoint (historical, limits/design superseded above)

# Final URL check, 14 November 2026

Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then open
`http://127.0.0.1:8501`. Restart an older instance. Branch
`feature/working-prototype`; PR #3 remains open/unmerged.

Prompt now exposes the same field-specific eligibility as schema/adapter and
recognises explicit requests for comments without question marks. Restart clears
the old preview/confirmation and defaults to URL; recoverable manual drafts stay.
Contract v7 binds each literal narrative basis quote to one matching passage ID;
summary support excludes unpunctuated/short headings. No source text is truncated.

Final-code request 20: actual fv. 33 URL fetch **0.406s**, matching inspected
3268-character preview; no attachments fetched. Qwen3/Vulkan saved a partial review
draft in **50.438s** including startup (**41.281s** generation; **50.781s** HTTP).
Actual preflight: **5890/6144 tokens**. HTML, Markdown and JSON downloads worked;
refresh/repeated action did not generate again. Agent confirmation actor is truthful.

Deadline 4 December 2026 (time unspecified), 17 November meeting at 18:00,
reference 2025/7314 and audience selections were correct. Submission citation was
supported. **Not a fully supported summary success:** first summary sentence adds
accessibility/traffic-safety purposes absent from its cited introduction (present
elsewhere in the source). The other two summary citations were supported, but one
repeats the deadline. Feedback extraction stayed empty with an honest source fallback.
No citation was replaced or rejected result relabelled as a full success.

The original allowance is now **20/20 consumed**, including failed request 18,
incorrect-summary request 19 and partial request 20. No autonomous requests remain;
no fourth generation or fresh final-prompt synthetic completion was sent. All prior
records remain intact. Final run: `runs/product/20261113T235111056516Z-8aa6cd6b`.
The precise remaining live problem is summary-to-passage semantic support.

Checks: **181 Python tests**, **10 controller checks** and documented demo pass.
One prior full run had a transient Windows file-lock error on owned.err during
process-test cleanup; isolated ownership check and subsequent full suite passed.
Actual app/model job cleanup passed. Browser/native controls could not initialise
(kernel-assets path error, os error 3); URL layout/clicks, preview edits, confirmation,
refresh/progress/cancellation and rendered downloads still need a visual check.

## Previous URL checkpoint (preserved)

# Official URL preview and overview, 13 November 2026

Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then open
`http://127.0.0.1:8501`. Restart an older app instance. Branch
`feature/working-prototype`; existing PR #3 remains open/unmerged.

URL is the main input. Supported Innlandet consultation HTML is fetched with
bounded HTTPS/bytes/redirects and public pinned destination addresses. Source
policy: config/official-sources.json. Article extraction omits navigation,
identifiable contact/image-credit blocks and email tokens; preview still needs
the exact privacy confirmation. No crawling, attachment download or fabricated
human review. URL packets have versioned machine provenance and actor-bound
preview hash/revision. Editing invalidates confirmation. Existing refresh,
runtime-status and standalone export behavior is retained.

The same local Qwen3 completion now supplies structured facts plus bounded
Norwegian summary/feedback/submission statements with passage IDs (product v5).
Audience eligibility is shared by schema and adapter, preserving explicit groups
and mixed/qualified wording while rejecting pure deadlines/references/headings.
The original erroneous user run notice_a3319fd62215ff01 remains unchanged; both
unsupported selections fail the new eligibility policy offline.

Actual URL demonstration: fv. 33 article fetched in **0.422s**, 3,268 cleaned
characters; eight attachments counted, none fetched. Agent inspected that exact
preview; recorded actor is agent_development, not user/R1/R2. The real model run
saved in **38.578s**, synthetic positive in **10.796s**, both Vulkan. Deadline
4 December (time unspecified), 17 November meeting at 18:00 and reference
2025/7314 were correct. Respondents remained unspecified; the full page's
qualified conversation audience and the synthetic explicit groups were retained.

Remaining concrete limitation: both completed outputs cited a non-submission
passage for their submission prose and abstained on feedback questions. The real
summary also repeated the deadline. Original runs 16/17 remain intact; temporary
inspection exports retain prose with explicit partial-review warnings. The final
schema/adapter now rejects those submission citations; offline negative and
positive controls pass. A fresh live generation after that final guard remains
unexecuted: the combined continuation's maximum TWO calls is spent. Do not claim
these retained outputs are fully accepted by the final adapter or send a third
call. Durable lifetime allowance is **17/20 consumed**, never reset.

Actual run directories: `runs/product/20261113T221213600826Z-93aec1aa` and
`runs/product/20261113T221252541815Z-243a24d0`. No real raw text was committed.
Model/runtime/catalogue pins and historical evidence stay unchanged. Final checks:
179 Python tests, 9 controller checks and the documented demo pass. The old
erroneous user run and both new run manifests still match their original hashes.
Browser inventory reports both native
pipe and browser host unavailable; new URL layout/clicks still need visual check.

## Previous product checkpoint (preserved)

# Verified generated-ID privacy fix, 13 November 2026

Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then open
`http://127.0.0.1:8501` manually. Restart an older app instance for this fix.
Branch `feature/working-prototype`, existing PR #3 stays open/unmerged.

The harmless issue #2 reproducer now passes normal admission with the unchanged
identifier `notice_ef90795482e8c93d`. The only new exception is the root packet ID
when it exactly equals the expected ID derived from the validated source hash.
Forged/generated-looking IDs, another source's ID and stale hashes still fail.
Source text, titles/locators, publisher, URLs and provenance/rights descriptions
keep their existing privacy checks; generic annotation checks are unchanged.

Six focused admission regressions and the normal HTTP route check cover both
acceptance and rejection, including no raw rejected input in saved artifacts.
The actual CMD-launched app saved the harmless baseline card and rejected a
flagged title. All 166 Python tests and the documented demo pass.

Zero new model completions; the durable allowance remains 15/20 consumed.
Historical records/outputs, compact-date/reference improvements, model, runtime
and catalogue are preserved. No remaining blocker is known for this fix; real
excerpts still require the existing genuine human review flow.

## Previous product checkpoint (preserved)

# Compact dates and response marking, 13 November 2026

Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then open
`http://127.0.0.1:8501` manually. Restart an older running app for the changes.
Continue `feature/working-prototype` and existing PR #3, open/unmerged.
The Qwen3-8B Q4_K_M model, llama.cpp b12110, Vulkan runtime and catalogue/hash
are unchanged.

Dates such as `17.november 2026 klokken 18.00` now produce exact date/time
candidates without rewriting the text. Invalid dates and missing years remain
unknown; spaced/numeric/ISO formats are preserved. Explicit response-marking
instructions such as “Innspill og merknader merkes med «…»” and “Merk
høringssvaret med …” now produce reference candidates. Bare numbers do not.
Current and cited references retain separate roles. Known cross-references stay
visible to the model but cannot be selected as the current response reference;
the adapter also rejects that selection. The model chooses an eligible ID or
none, with no baseline substitution or fabricated result.

Two new original synthetic examples passed actual HTTP → Qwen3 → validation →
card/download workflows on Vulkan: compact-road **22.094s** including startup,
compact-uncertain **10.953s** with year/time/audience kept unknown. The first has
deadline 9 December at 14:30, separate 23 November meeting at 18:15 and reference
2026/6421; the second has reference 2027/258 and a separate webinar. Runs:
`runs/product/20261113T203907428354Z-8f8d6fc0` and
`runs/product/20261113T203929764075Z-1f409904`.

Two earlier saved cards chose an older citation; retained requests 12/13 are not
useful successes. Prompt guidance alone was insufficient; reference eligibility
and the adapter guard address that observed failure. The ONE durable allowance
is now **15/20 consumed**, including all four new calls. Task001 stays consumed;
historical outputs/journals are preserved.

159 Python tests and the documented demo pass, including six wording regressions
and the new HTTP path check. No admitted real excerpt with recorded human review
was available; no confirmations were invented. Real excerpts still require the
existing user review flow. No browser interaction was repeated; earlier visual
checks remain a separate human task.

Remaining concrete limitation: the existing privacy backstop can falsely reject
nonpersonal text when its generated packet ID contains eight consecutive digits.
This unrelated guard is unchanged; both delivered examples passed normal
admission. Synthetic successes do not establish broad real-notice accuracy.

## Previous product checkpoint (preserved)

# Refresh recovery and standalone cards, 13 November 2026

Launch: `& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then manually open
`http://127.0.0.1:8501`. Restart an older running app to load the new code.
Branch: `feature/working-prototype`; existing PR #3 stays open and unmerged.
The pinned working Qwen3-8B Q4_K_M/Vulkan runtime is unchanged.

The same browser tab now recovers input/method and its running progress,
cancellation or completed card after refresh. Reconnection uses existing jobs,
never another inference. Edits invalidate the old card; revision checks prevent
a late draft or an unacknowledged edit from restoring a stale result. Browser
session storage contains only opaque IDs and a revision. Drafts live in app
memory, ending at server restart; unavailable recovery is explained explicitly.

The model indicator observes process liveness/readiness after job updates,
failure/cancellation, focus/reconnection and periodically. New Markdown cards
and downloads use readable Norwegian uncertainties, neutral emnekategori wording,
exact supporting quotes and separate shared context. Exports are self-contained;
original saved cards, decisions/results, manifests and historical renderers are
unchanged. Recorded Qwen3 results were reused for export checks.

Validation: 26 focused Python tests, 8 shipped-controller DOM/HTTP-double checks,
all 152 Python tests, the documented teammate demo and actual CMD startup/session/
download smoke passed. No new model call was needed: the original development
journal remains 11/20 consumed and Task001 remains consumed. No new evaluation
package was created.

Visual check still needed: the Windows Computer Use native pipe is unavailable.
No Edge launch was retried. A human should refresh during an analysis, check
progress/cancellation and a completed card, edit the input, inspect the model
indicator and open a new Markdown download. Endpoint/controller behavior passed;
visual browser interaction is not claimed. Prior real-model timings below remain
historical observations, not new runs or accuracy evidence.

## Previous product checkpoint (preserved)

# Working local Qwen3 product, 13 November 2026

Active checkout: `D:\Projects\horingsklar`, branch `feature/working-prototype`,
existing PR #3 (leave open/unmerged). Launch:
`& "D:\Projects\horingsklar\start-horingsklar.cmd"`, then manually open
`http://127.0.0.1:8501`. Model: official pinned Qwen3-8B Q4_K_M, thinking off,
llama.cpp b12110, Vulkan0 RX 6950 XT. Native logs confirm 37/37 GPU layers;
CPU fallback was unnecessary. Both model/runtime downloads were reused.

Relocation is complete: D: write/import/pip/timezone/startup checks pass; all
17,950 copied files match the receipt, accounting for the recreated environment.
Two full source rechecks found no post-copy C: changes. Only the verified exact
old checkout was deleted, recovering **5,729,497,088 bytes (5.34 GiB)**. C: free
immediately afterwards: 8,626,622,464 bytes. Source receipt/inventories remain on
D:. Checkpoint `99adae5e227955c9a078de074ad9fc0e963f1883` is an ancestor; the
fetched delivery branch `a7fde610312b7f6da6d3c8f8f9fe9a8c26dcd362` was merged
normally at `7275a95`, preserving all work and historical evidence.

The actual CMD-launched development app produced four useful real model cards
sequentially: library **22.469s** (includes startup), transport **11.406s**,
missing-year/time/audience **8.922s**, unsupported subject **6.125s**. The final
successful sample is the unsupported-subject notice; all saved clocks and output
hashes are in `evidence/product/samples.json`. Downloads and repeated action IDs
send no extra completion. A failed missing-confirmation action consumed zero.
App/model process-tree cleanup passed. No browser was automatically opened.

Observed model failures remain retained, never repaired/retried automatically.
Clarified audience selection, structurally constrained valid date reason/role
pairs, and added exact ?V?r referanse? extraction. A selected example runner now
returns success when that selected set passes; unknown names fail before startup.

Autonomous budget: **11/20 consumed**, durable original namespace unchanged.
Presentation launch has no lifetime request cap. Task001 stays consumed; all 67
historical preservation hashes match. No original Task001/002 evidence changed.
145 unit tests pass; combined checkpoint gate, acceptance procedures, original
semantic/contract diagnostics, v2 checks and teammate demo/evaluation/harness
pass. No new model call is part of those checks.

Remaining limits: no fresh visual browser interaction was automated after the
previous Edge failures. The user had confirmed manual opening; final CMD/HTTP
routes, sequential inputs and downloads were exercised here. A human visual
check remains useful. This is a bounded review prototype, not proof of model
accuracy on real notices; human review is always required. See PRODUCT.md.
Remote synchronization must be checked against PR #3's head, not inferred
from these local results.

## Historical status entries (preserved)

# Current status — relocation pending, issue #2, 13 November 2026

The user confirmed the manual interface works, completed the host fetch/downloads
and pushed `0df5a2a3cae6ec43f650a7e31d888d4d4103ddca`. PR#3 is open/unmerged;
its head was independently connector-verified at that SHA. The teammate ref
`github/feature/demo-evaluation-pack` now exists locally at `a7fde610...`.
Both Qwen3-8B Q4_K_M and b12110 Vulkan archive hashes were recomputed and match
the existing pins. Earlier missing-download/fetch/PR blockers below are historical.

The user requires moving the complete checkout/assets/state to
`D:\Projects\horingsklar` **before** real inference. Source checkout was clean at
the pushed checkpoint; no later work or unfinished Git operation was found.
C: free was3,325,612,032 bytes, D: free1,169,209,004,032 bytes; destination absent.
This Codex session's writable root is only `C:\Users\Brage`, excluding D:;
escalation is disabled. No copy, destination venv or cleanup has been claimed.

Høringsklar was gracefully stopped through its authenticated endpoint; it reported
model not loaded, and the health endpoint subsequently refused connection. No
unrelated processes were killed. The host-operated `scripts/relocate_project.py`
copies/verifies everything, recreates the destination environment from existing
Python/tzdata and checks destination health with no model/browser launch. It
never deletes C:. Reopen Codex at D: after successful host copy, verify actual
write access/source fingerprints and only then remove the verified C: duplicate.
Exact command, safety rules and continuation: `docs/RELOCATION.md`.

Three artificial copy/preservation tests and17 product/HTTP regressions pass.
The health-check controller actually started/checked/cleaned an owned app process
on C: as a focused helper check; this is not a D: relocation claim. Product temp,
package/model caches now derive from the checkout under ignored `tmp/`. No real
product request/reservation has occurred (0/20); Task001 remains consumed and
unaltered. Pending: D: move/cleanup, ordinary teammate merge, live GPU/CPU model
examples/timings, final product PR#3 update. No new PR or browser auto-opening.

## Historical product checkpoint (before host follow-up)

# Working prototype, issue #2, 13 November 2026

Branch `feature/working-prototype`, based on preserved published application
checkpoint `d0b748becb9fa1cbd3e51ef398d5156de54e6026`. No pre-existing Task003
implementation or uncommitted work was present. The published delivery-only
descendant `a7fde610312b7f6da6d3c8f8f9fe9a8c26dcd362` was inspected through the
connector, but is not in the local object database; its ordinary merge is pending
the requested host fetch. No API snapshot commits, reset or history replacement.

Working launch: `.\start-horingsklar.cmd` from the project directory. It starts
the actual loopback browser app at `http://127.0.0.1:8501` using `.venv`, in
presentation mode without a lifetime request cap. The managed command shell
blocks `.ps1` execution, so the documented CMD launcher avoids a policy change.
Actual HTTP baseline checks saved library, transport and missing-year notices,
with source links/downloads and zero model calls; library elapsed0.015s in the
CMD-launch check. These are deterministic checks, not model successes. The
differently worded transport deadline is missed by the baseline. Actual model
startup/inference, real model latency, GPU/free-VRAM evidence and three live
useful cards remain **unverified**, so product completion is not claimed.

The reusable model path is implemented: actual input/clock, exact candidate
quotes/context, structurally complete temporal keys, strict validation, bounded
single dispatch/cancellation, owned cleanup, retained failures, persistent loaded
model, explicit baseline and successful-save-before-display. Model pins:
official Qwen3-8B Q4_K_M, thinking off; llama.cpp b12110 Vulkan with bounded CPU
fallback. Existing pinned CPU executable reports build12110/cd959bae9 and all
required flags. The Qwen3 weights and Vulkan archive are absent. No product real
completion or reservation has occurred; the separate autonomous allowance is0/20.
Task001 remains consumed/rejected with its exact original bytes. All67 original
Task002 preservation size/hash checks still match, including the durable journal.

Seventeen focused artificial/offline product checks pass, including HTTP startup,
sequential input, action deduplication, context/accounting rejection, timeout/
cancellation, save failures and Windows exclusive port binding. The combined
gate passed140 tests, both acceptance procedures, original semantic/contract
diagnostics and v2 checks (all exit0). Commands/logs are recorded under
`runs/checkpoint-B-20261113T180111491450Z`, with
HTTP observations in `runs/product-http-smoke.json` and CMD/runtime checks in
`runs/product-startup/`. Browser automation failed to initialize (kernel assets
and native pipe unavailable); no human browser interaction is claimed. The
same running HTTP backend and launch path were exercised.

The user reported repeated Edge breakpoint errors during launcher checks. The
earlier CMD launcher passed `--open-browser` to Python's `webbrowser.open`, which
requests the default browser. Both launchers now default to **no browser launch**
and print the URL for manual opening. Browser automation is not being retried.
The app server's healthy HTTP response and saved baseline are separate evidence;
they do not prove visual browser interaction. `/api/model` reports not loaded:
no product model server has been launched. The Edge exception itself is not
diagnosed or claimed fixed; no browser profile/driver/security setting changed.
The corrected no-browser CMD launcher was actually started and its HTTP checks
repeated. Windows reported17.12GiB physical memory available (45% memory load),
and no Edge process remained. A bounded read of recent Application Error1000
entries returned no matching events; the cause of Edge's breakpoint is unproven.

Concrete blockers: the one authorized shell Git fetch failed before authentication
with `Failed to connect to github.com port 443 after 65 ms: Could not connect to
server`. No unchanged Git-network probe was repeated. Node's official download
fetch also failed; no permitted binary download route is available here.
Escalation is disallowed. Existing binaries/history remain intact. No product
push or PR has occurred. The user has been given the exact ordinary host fetch
and download commands. Do not replace history through connector snapshot commits.

Host actions needed (no model inference is sent by these):

```powershell
git -C "C:\Users\Brage\Documents\horingsklar" fetch --no-tags --no-prune github "refs/heads/feature/demo-evaluation-pack:refs/remotes/github/feature/demo-evaluation-pack"
& "C:\Users\Brage\Documents\horingsklar\.venv\Scripts\python.exe" "C:\Users\Brage\Documents\horingsklar\scripts\download_prototype.py"
```

After the fetch/downloads, resume on this branch, verify pins and merge the actual
published descendant with a normal merge; then execute the bounded live product
examples and address concrete failures within the existing20-request development
allowance. Push ordinary history and open the one product PR only after the
branch is actually available remotely. No new PR, public change, tag or paid
service has been created. Full setup/current limitations: `docs/PRODUCT.md`.

## Historical Task002 status (preserved)

# Task 002, 11 November 2026

Task002 is **complete, OFFLINE ONLY**. Starting clean HEAD and connector-verified pushed
PR #1 head: `4c578e228856780deb085927a8325b1ac36e9180`. No later work or
unfinished Git operation was found. PR #1 was refreshed only for that verified
pushed Task001 work. New Task002 changes are local and not yet pushed.

Pinned C++ source audit confirms the runtime response mapping defects. A separate
v3 native validator and v1 OFFLINE reassessment are implemented; Task001's legacy
predicate, rejected verdict and original files remain unchanged. The actual saved
shape passes corrected runtime accounting/context; its unchanged content then
raises **v2_temporal_coverage** in the existing strict adapter. No card, accepted
prediction, score or human label is produced.

Task001's original verdict is **unexpected_prompt_cache_reuse** and its one
request remains consumed. Task002 has zero new reservations, requests or model
calls. No runtime launch, model/tokenizer loading, tokenization, preflight or
generation is part of this task. Original run/evidence/journal preservation was
snapshotted (67 files) before implementation; all 67 size/hash checks still match,
including the durable journal. Original committed Task001 evidence, reviews,
fixtures and Task001 documentation/task have no changes.

Observed checks: 12 focused regressions passed; offline audit exit0; altered
context rejected with exit1 before reassessment. Checkpoint B passed **123 tests**,
both acceptance procedures, original semantic/contract diagnostics and v2 checks.
A clean export of tree `fc216da4a4c7201f99c9dfdeb8f1fea02226471c` passed the
same gate with no model assets or parent diagnostics. All commands/logs and the
separate reassessment are retained under `evidence/task002/`; original runs stay
under `runs/`. No runtime or model/tokenizer asset was loaded. Budget remains
consumed. Task002 changes remain local; no blocked shell Git retry was attempted.
Scope: tasks/002-offline-runtime-contract-audit.md;
source mapping, versions and commands: docs/TASK002.md.

## Historical Task001 status (preserved)

# Task 001, 11 November 2026

## Real-runtime continuation — one completed, rejected request

Live implementation checkpoint: `ab113fec974883569469d547c57db1c7e75bfa7e`.
The ONE permitted completion was reserved, sent and completed. The original
budget is consumed permanently; no retry, reset or second completion occurred.
The real command exited **2**, retaining `unexpected_prompt_cache_reuse` before
proposal acceptance. There is no accepted card, scored prediction or replay.

Actual prompt **3992 tokens**, generation **297 tokens / 297 returned IDs**;
EOS, truncated=false. Startup/setup **2.110s**, generation **14.766s**, total
**17.078s**. Owned process/job termination and transport closure passed.
Original run: `runs/task001-completion-20261111T161807120933Z/real`.
Versioned copy and offline audit: `evidence/task001/real-attempt/`.

The field tokens_cached=4288 triggered the guard, although timings.cache_n=0.
This discrepancy does not demonstrate prior-prompt reuse or semantic failure by
the model. The pinned runtime's field semantics require a later offline audit;
its response also omits n_ctx expected by a later, unreached guard. Validation
was not weakened after seeing the response. Raw response, full usage/settings,
frozen input/ledger/prompt and durable journal are preserved unchanged. All 28
manifest members/hashes/bounds, frozen hashes and consumed-budget blocking passed
an offline audit with zero new inference. No actual model result was scored.

The following recovery/pre-generation observations describe their earlier stage.

User-operated push and connector PR read verified
`f5e69b6160ad0e6e5dee0fa38f6f0d311bdbe684` on the existing branch/PR #1.
The PR description now reflects that pushed readiness/mock checkpoint only.
At recovery the working tree was clean; no unfinished operation or later commit
was present. Original checkpoints, review/evidence and mock records are preserved.

All six host downloads and receipt exist; primary hashes match immutable pins.
CRC/safe paths/executable hashes and licences were inspected. Runtime reports
0.9.0-dev, build12110/cd959bae9. No download or external network probe was repeated.
The new CPU runtime preflight loaded the pinned asset, used one 8192-token slot,
and measured the unchanged complete prompt at **3992 tokens**, including special
tokens and assistant prefix, with exact detokenization roundtrip. No completion
was reserved or sent. Live implementation and final checks remain in progress.

The same read-only Task001 reviewer reviewed the new live boundaries. One focused
correction pass addresses cancellation before socket creation and verified owned
cleanup before successful persistence. All new tests use explicit artificial
backends/HTTP servers or harmless processes, not model completions.

Final pre-generation gates passed: 111 tests in a clean export of tree
`40cb139b802e9135195dde5e9b3f7048f7a650ca`; both acceptance procedures,
original semantic/contract diagnostics and v2 acceptance all exit0. Final focused
run has 21 live-orchestration/HTTP tests plus the Windows job test passing, with
another zero-request preflight and verified owned cleanup. Evidence is versioned
under `evidence/task001/live-runtime/`. The original one request remains unused
at that pre-generation checkpoint. No new local implementation has been pushed.

## Historical preparation-stage status

Migration is complete. The user reports the ordinary PowerShell push, and a
GitHub connector read verified PR #1 open/unmerged, not draft, auto-merge off,
with head `79d5ea765fde5ef9c14afcbf7381566de0c5d3ad`:
https://github.com/anderssonxq/projectinwork/pull/1.

The separate user launch instruction authorizes Task 001's two checkpoints.
Readiness corrections V2-01/V2-02 are implemented; checkpoint B passed locally,
including unit tests, both acceptance procedures, review probes and v2 checks.
Clean-export verification also passed with no parent-directory diagnostics.
Selected execution evidence: `evidence/task001/readiness/`; design and commands:
`docs/TASK001.md`. New development work is local, not yet pushed.

No real request has been reserved, sent or completed in this development turn.
No prior attempt or pinned asset was found in the inspected local locations.
Missing evidence does not reset any externally consumed budget. The pinned
assets are absent; no network retry or escalation is authorized/attempted.
Checkpoint 1 commit: `200e48344ae8d5c2c94a5f483625702c7511dc9c`.
Checkpoint 2 stops at a concrete setup blocker: the two pinned assets are absent
and command networking remains restricted. Safe local adapter/schema/prompt,
exclusive journal, mock lifecycle tests and mock saved replay are implemented.
No live runtime transport is enabled; real help/flags/tokenizer/process-tree
cleanup and sampling verification remain prerequisites. The setup verdict is
`pinned_assets_missing_or_mismatched`; actual token counts, timings and runtime
stop reason are null. RAM inspection via Win32_ComputerSystem was access denied.
No command-network probe, escalation, download, asset load or inference occurred.

One read-only AI code reviewer checked the boundaries; one focused correction
pass fixed pre-dispatch STOP handling, prior-attempt reporting and an empty-schema
edge case, with regressions. This is not independent human annotation/evaluation.
Preparation evidence is under `evidence/task001/preparation/`, with original runs
retained under `runs/qwen-preparation-*`. See `docs/TASK001.md` for the exact
unexecuted host download commands, pins and remaining runtime work.

Final development checks: **89 unit tests passed** in the final clean export;
Phase 1, annotation, review probes, original semantic/contract checks and v2
acceptance all exited 0. All **16** focused mock checks passed. The setup CLI
exited 2 with its expected blocker; intact mock replay exited 0 with zero new
calls; tampered mock replay exited 1 (`development_artifact_digest`).
Clean-export staged tree: `1d84fb10b73885f4aebac73ccbe1fd6f1ed8d7a2`.
Command/exit logs and the artificial mock envelope/card are retained in the
preparation evidence. Download helper syntax check: 0 errors; not executed.

Both checkpoints' changes are local. Last verified pushed SHA remains `79d5ea7`
(full SHA above); PR #1 description is left unchanged for these unpushed commits.
The private PR stays open/unmerged with auto-merge off. Use an ordinary host push
of this same branch; no API snapshot commits or replacement history are used.

## Historical migration status (preserved below)

# Recovered migration, 11 November 2026

Stage: **local history integration complete; ready for user-operated push**.
Remote push and PR are **not yet verified**. Codex command networking remains
restricted; no networking, escalation or further network diagnosis was attempted
in this local integration turn.
Project root: `C:\Users\Brage\Documents\horingsklar`.
Existing branch `bootstrap/github-workflow` and remote `github` remain in place.
Starting HEAD: `4c1b52abb6f2cea9e03a626510d6eccdc23c6821`; application checkpoint
`d6f933e4d3a6efc10377896763b90f8c418bdaab` remains its ancestor. No later commits,
active merge/rebase/cherry-pick or staged changes were found. Prior untracked
network diagnostics were preserved. No reset, history reconstruction, ownership
change or lock deletion was performed.

The unnumbered workflow file was still Prepared 5 November, which was reported
before following it. The attached `(1).txt` is Updated 11 November. Only its
Prompt 1 is followed. GitHub Free ordinary open/unmerged PR scope supersedes the
earlier draft-PR requirement. Prompt 2 remains pending separate user instruction.

## Verified handoff — missing-input blocker resolved

Archive: `C:\Users\Brage\Downloads\horingsklar-v2-review-and-first-qwen-task.zip`.
Size: 959,582 bytes. SHA-256:
`3e41294b8307e3108ebe8d0c92d9b46cc65bc693ddfa8c307c91c249645bbfa1`.
ZIP CRC, safe paths, duplicate/case-collision checks and all 840 original manifest
hashes passed. All 841 files including HANDOFF_FILES.json were extracted/reused
under Documents/horingsklar-v2-review-d6f933e and imported into `reviews/d6f933e/`.
Differing existing bytes would stop before writes. No original Documents material
was moved/deleted/normalized or staged as a directory. Git attributes preserve
imported bytes. Review attribution and runtime receipts remain original.

Active task: `tasks/001-first-qwen-development.md`, **pending, not executed**.
The complete original task is retained with documented reversible changes to
repository-owned references and authorized private-push/ordinary-PR scope. Every
pin, hash, validation requirement, budget, deadline and stop condition remains.
Immutable original: `reviews/d6f933e/CODEX_FIRST_QWEN_TASK.txt`.
Import proof: `evidence/github-migration/handoff-import.json`.
Neither readiness checkpoint nor the model task was executed during migration.

## Remote and command-network observations

Authenticated connector account: `anderssonxq`. Fresh reads confirm
https://github.com/anderssonxq/projectinwork is private, with only main at
`3a4ca07f9e110fd9bd42cef3505565df4340c5ec`, only README.md (15 bytes), and zero PRs.
No workflow triggers exist in that tree or the local application tree; none are
introduced. No Actions, paid feature, automatic review or billing change occurred.

One bounded new command probe: `git ls-remote --heads github`, exit **128**.
Exact stderr:

```text
fatal: unable to access 'https://github.com/anderssonxq/projectinwork.git/': Failed to connect to github.com port 443 after 47 ms: Could not connect to server
```

Executable: `C:\Program Files\Git\cmd\git.exe`, Git 2.51.0.windows.2.
No matching explicit Git proxy/TLS settings or selected proxy environment variables
were found. Supplied session policy restricts command networking and automatically
rejects sandbox-approval escalation; no permitted network-enabled approval route
is available here. Narrow redacted observations and exact probe records are under
`evidence/github-migration/2026-11-11/`. No credentials/full environment were dumped.

Classification: connection failure before any reported TLS/authentication failure.
No ownership or account/billing error was reported; DNS failure is not established
by this error alone. The user separately reported ordinary-PowerShell connectivity
and the exact safe.directory exception. This agent did not execute that external
test. Connector reads do not establish command networking. No unchanged retry,
TLS bypass, wildcard safe.directory, proxy edit or API-created history was used.

## Attempt state and verification

No application attempt-named record was found outside ignored environment/run
data. The imported review receipt states zero model calls and no model download
or execution. No reservation/setup/completion request occurred in this migration.
The development task is **not started here**. Before future execution, inspect
any later local/external record: missing or uncertain send state never resets
the single-request budget. No genuine human labels/reviews were manufactured.

Prior 70-test and v1/v2 acceptance evidence remains historical under
`evidence/checkpoints-ab/`. No application tests were rerun for documentation/Git
integration. Migration checks cover import hashes, full-task completeness,
scoped content/history review, Git state/ancestry and committed/exported bytes.
Immutable evidence whitespace is preserved and reported rather than normalized.
The completed batched local audit covered 1,583 objects / 1,138 blobs (9,018,409
content bytes), with no tested credential signatures, forbidden asset paths or
blobs over 10 MB. These are bounded checks, not proof of secret absence. Ten
immutable evidence whitespace warnings were retained; new authored files passed
their scoped whitespace check. The earlier per-object scan was stopped before
reporting and replaced by the complete batched scan.

## Local history integration and user-operated push

The user fetched main through ordinary PowerShell with:

```powershell
git -C "C:\Users\Brage\Documents\horingsklar" fetch --no-tags --no-prune github "refs/heads/main:refs/remotes/github/main"
```

This agent then inspected the existing local ref without shell networking. It was
exactly `3a4ca07f9e110fd9bd42cef3505565df4340c5ec`, with only README.md, exactly
15 bytes equal to `# projectinwork`. Starting local HEAD was
`365e1a1465d40b403aefcd6d421cd690635e2db6`, with a clean working tree and no
unfinished Git operation. Both known preparation checkpoints and all prior work
were preserved. The completed review import and active task were reused unchanged.

The histories had no common ancestor. A normal local merge was performed:

```powershell
git merge --no-commit --no-ff --allow-unrelated-histories refs/remotes/github/main
```

Only the expected README add/add conflict occurred. It was resolved with exact
README bytes from starting HEAD, not a blanket merge strategy. Integration commit:
`5f0d0b4766e57ba8bbff5fcdc1aa0f43b7fcddd2`.
Its ordered parents are the starting local HEAD and the fetched placeholder.
The integration tree is identical to the starting local tree. The following status
commit records this local result; it does not claim a remote push.

Migration checks verify ancestry of the starting HEAD, preparation checkpoint
4c1b52a, application checkpoint d6f933e, earlier project checkpoints and the fetched
placeholder. Review/task/evidence bytes and application code remain unchanged.
No full application suite was rerun for this history/status-only integration.
The verification receipt is `evidence/github-migration/local-history-integration.json`.

The branch is ready for an ordinary non-force push by the user in PowerShell:

```powershell
git -C "C:\Users\Brage\Documents\horingsklar" push -u github bootstrap/github-workflow
```

That command has **not** been executed here. A normal push will reject conflicting
remote branch advancement instead of overwriting it. After the push, verify its
remote head and only then create/reuse an ordinary
`[WIP] Import Høringsklar and review handoff` PR to main. Keep GitHub Free, the
repository private, auto-merge off and the PR open/unmerged. Remote push, current
remote head and PR creation remain unverified; no pushed SHA or PR URL is claimed.

Stop after migration. V2-01/V2-02 fixes, model/runtime setup and inference require
a separate explicit next-task instruction.
