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

The live verification is limited to one beyond-page-80 question and the unchanged
bundled library question, each once. Its retained results and request counts are
recorded separately after execution; no old score or answer is replaced.
