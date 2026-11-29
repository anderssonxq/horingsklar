# Larger local text PDFs — bounded support

One genuinely reviewed local PDF remains the production workflow. File/page
ceilings are now **20,000,000 bytes / 200 physical pages**, with **1,000,000 text
characters total**, **60,000 per page**, **2,000,000 decompressed bytes per stream**,
**60 seconds** for the extraction subprocess and **8,000,000 bytes** for its JSON.
These are rejection ceilings, not a promise to handle every complex file below
the file-size limit. Scans/OCR, unusually complex pages, map/table reasoning,
multiple documents and remote attachment ingestion remain unsupported.

The policy owns these bounds. Base64 capacity is **26,666,668 characters**;
upload body maximum is **26,683,052 bytes**, including a **16,384-byte metadata
allowance**. Other routes keep their 65,536-byte bound. Original-page lists support
200 comma-separated positive numbers, each at most 1,000,000, in a derived
2,000-character field. Physical selected-file page, printed label and supplied
original-page mapping remain distinct. Original bytes/text, offsets and citations
are preserved. Review and privacy checks remain required.

The browser reads `/api/pdf/limits`; it labels file preparation/upload, extraction
and readiness without invented percentages. Cancellation/timeout stops only the
owned extraction child and cleans its own temporary input/result files. Errors
distinguish size, page count, per-page/total text, stream complexity, result JSON,
unreadable scans and timeout, with Norwegian next actions. Whole extraction fails
on a bound; it never silently accepts the first 200 pages. Mixed unreadable pages
remain disclosed. Page text loads only when opened; session recovery does not send
or construct the entire text preview.

**Inference is unchanged:** BM25/clause-aware selection, at most six passages /
7,000 characters, real formatted-input maximum 6,144 tokens, output maximum 2,048,
one completion per deliberate question and no automatic retry. Larger storage is
not a larger prompt. Existing notice fields, prompts and previous scores/runs are
unchanged. The real fv. 33 original (about 4.3 MB/74 pages) already fitted the old
bounds; the 12-page excerpt was a review/scope choice. No complete real plan is
newly reviewed, admitted or validated by this change.

## Repeatable original-synthetic check

Developer-only generator (ReportLab 5.1.0 + existing pypdf 7.1.0; ReportLab is not
an application dependency):

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.make_large_synthetic_pdf --out tmp\larger-pdf-example\large-synthetic-walkway.pdf
.\.venv\Scripts\python.exe -X utf8 scripts\serve_large_pdf_validation.py --fixture tmp\larger-pdf-example\large-synthetic-walkway.pdf --port 59113
```

This **isolated validation server**, never ordinary startup, exposes only one
named SHA-bound original synthetic fixture to its file-input handler. Human
review stays null and the human-review checkbox is never checked. It rejects
all mismatched local uploads, even if they carry a review flag. Body/decode,
extraction, indexing, question, quote and download paths are shared with the app.
The validation-only server substitutes synthetic provenance for this exact file's
normal review gate; the UI explicitly labels that harness. Production has no
synthetic-fixture configuration or arbitrary-upload review bypass. The unchanged
bundled library control remains available. The harness permits at most two
question actions and uses the existing append-only development journal.
Open 59113, select the generated file and use **Les inn syntetisk validerings-PDF**
without checking human review. Ask the page-91 question below once, then use
**Prøv syntetisk PDF** and ask the unchanged library question once. Source opening,
refresh and downloads require no further question action. Stop only this owned,
idle validation instance when finished.

The default fixture is **9,103,341 bytes / 100 pages**, SHA-256
`052bb35656b92bbe8e6309e2df1ffa24a638f6cdd563f26339b478a3e93ba78a`.
It has **35,968 extracted characters**, all 100 pages readable, and the answer
passage on physical **91**, printed label **90**. Valid uncompressed PDF comments
account for most bytes, explicitly exercising file transport rather than image
complexity. Offline extraction took **0.766s**, producing **45,908 JSON bytes**;
BM25 selected page 91, with exact quote binding. Representative rendered pages
1/81/91/100 were generated with installed PDFium (Poppler was not on PATH), and
the answer page was visually inspected. No human gold/review claim.

Non-generating controls: actual 200-page extraction/201-page rejection, small
artificial text/output/encoded boundaries, retained stream guard, mapping length,
session-bound lazy page text, asynchronous friendly errors, and actual owned child
cancellation/timeout cleanup. Actual Edge uploaded the 9 MB file, cancelled one
extraction, explicitly uploaded again, opened only page 91 text, and refreshed,
with **zero completions** and no human-review check. This upload control was the
hash-bound harness, not ordinary real-document admission.

## Actual live observations

Source **`dadb35b520ae70301e4b3f9d82de501669b2000b`** was committed before the
two explicitly authorised question actions. Actual **Qwen3-8B Q4_K_M / llama.cpp
b12110, Vulkan0 / AMD Radeon RX 6950 XT**, thinking off. Both questions ran once,
each with exactly one sent/completed `pdf_answer` request. Desktop development
total **50 → 52**, append-only; no old quota/header or experiment was reset.

- Larger fixture: actual browser file-input POST **12,138,028 bytes**, including
  **12,137,788 base64 characters**, exceeds the old transport bound. Raw PDF
  **9,103,341 bytes**, **100/100 readable pages**, **35,968 text characters**.
  Extraction **0.890s**, **45,908 JSON bytes**; complete browser preparation/upload/
  extraction **2.422s**. Question “Hvor bred skal den nye gangbrua over Elvebekken
  være?” answered **four metres**, with exact source on **physical page 91 /
  printed label 90**. One selected passage, not the whole document, was supplied.
  **9.359s service / 9.521s browser question wall**, including model startup.
  Run `20261127T170529293329Z-7340cd55`.
- Unchanged bundled control: “Hva skal bygges ved biblioteket?” answered new
  **120 m² reading room**, purpose and reading-room-only scope, citing **physical
  page 2 / printed label 1**. Extraction **0.438s**; answer **3.062s service /
  3.149s browser wall**. Run `20261127T170540186009Z-c9536de4`. The source heading
  remains in the first answer point, an existing editorial limitation.

Exact quotations/document hashes, source-page link opening, returned PDF hash,
downloaded JSON/display equality, keyboard source focus, lazy single-page loading
and refresh passed for both. Human review remained null. The actual answer/source
screenshots were inspected. No retry, broad live suite, new under-16/typo question,
retrieval/prompt tuning or old-result rescoring. **288 Python tests, 20 controller
checks and the documented historical demo passed.** Two synthetic observations
are not an accuracy benchmark or proof of general semantic completeness.

[Concise machine-readable evidence](../evidence/product/larger-pdf-20261127.json)
contains source/policy/model identity, request context/accounting, exact outputs,
quote checks, generator parameters and screenshot hashes. Large PDF and complete
private runtime/download artifacts remain ignored under `tmp/` and `runs/`.

The owned idle validation server was gracefully closed after both jobs saved.
The existing user's loaded desktop session on 8501 was preserved. The updated
**normal presentation app is healthy at http://127.0.0.1:8502**, launched with
`start-horingsklar.cmd --port 8502`. It has no fixture configuration: the ordinary
review gate, bundled PDF extraction/lazy source pages and notice example/return
navigation were checked with zero further completions. Its model remains unloaded
until deliberate analysis. Future startup can use 8501 after the older instance
is closed by its operator, or explicitly use another free port.
