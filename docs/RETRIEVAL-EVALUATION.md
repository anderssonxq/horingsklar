# Offline retrieval evaluation

This is a retrieval diagnostic/regression tool, not an answer evaluation. It
calls the current `horingsklar.pdf_document.retrieve` and `verify_quote`, with
the saved index (or explicitly recorded in-memory production passage construction).
It adds no BM25 implementation, ranking changes, aliases, model dependency,
admission, service, tokenizer, completion or source fetch.

## Follow-up consistency rules (version 2)

`retrieval-evaluation-2` makes every `status=provisional` case unassessable,
including an otherwise answerable synthetic control. It remains visible with
exclusion `provisional_case`; no page/span/component score enters a denominator.
Existing version-1 manifests and outputs are preserved, not migrated.

An exact expected quotation is first bound to its actual extracted page/offsets.
That whole page, page label and document metadata are checked by the existing
PDF-specific guard. Only the bound quotation string is then omitted from the
generic *authored prose* check; questions, expected-answer prose, qualifications
and extra component/span notes remain checked. Thus a recognised PLAN-ID page
header can be quoted under the existing PDF policy, while an unlabelled number,
contact-shaped text elsewhere on the page, flagged metadata or authored prose
still fails. No global privacy rule or PDF exception was changed.

Both validation/run CSV exports include case `status`. Aggregates deliberately
**combine eligible statuses in the supplied file**, within their existing
assessment domains/families; they do not establish independent generalisation.
Use separate regression and new-question files and separate future runs. The
local student-review pack follows that separation and leaves all human-key
verification/date/code fields unverified/null. A prior document review is not
answer-key review. Every material qualification must have an actual required
source group, not merely a descriptive item in `qualifications`.

The prepared local pack `tmp/evaluation-followup-20261128/student-review-v1/`
contains separate provisional new-question/regression JSON, a readable Markdown
and self-contained HTML worksheet, source binding and exact later commands in
`SOURCE-AND-NEXT-STEPS.md`. Nine new bases plus three spelling variants and six
regressions give 15 base families. Source was the retained, already user-reviewed
74-page full Planbeskrivelse, not the 12-page excerpt. Source quotations were
prepared directly from saved page text without retrieval/ranking/model queries.
The external prior preparation mapping is explicit; absent internal provenance
remains absent. Real source excerpts/PDFs are not committed.

Validation-only at clean code `29ee541c8acf295c544967d3180cc32c0fb0b0fd` succeeds
for both files while retaining `run_allowed=false` and all human fields
unverified/null. Students correct/confirm meaning, ALL-required qualifications,
OR alternatives, time/scope and unknown answerability; they need not calculate
hashes or offsets. Preserve provisional inputs and use genuinely verified new
copies and separate fresh runs later. No real run was attempted. The old synthetic
demonstration remains historical; a mechanical reassessment of its retained
eligible selections found unchanged coverage, not new answer/retrieval accuracy.

## Commands and inputs

Use the existing project `.venv`, from the checkout root. Each directly launched
Python child needs the existing checkout-relative cache/temp settings **before
startup**; the CMD launcher already does this for app startup. No global settings
or new setup implementation are needed. For a CLI session:

```powershell
$projectPath = (Get-Location).ProviderPath
$env:TEMP = Join-Path $projectPath 'tmp\temp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $projectPath 'tmp\cache\pip'
$env:PYTHONPYCACHEPREFIX = Join-Path $projectPath 'tmp\cache\pycache'
& .\.venv\Scripts\python.exe -X utf8 -m horingsklar.retrieval_evaluation validate --document examples/retrieval-evaluation/synthetic-document.json --pdf examples/pdf/synthetic-library.pdf --questions examples/retrieval-evaluation/synthetic-questions.json --out tmp/retrieval-validation-example
& .\.venv\Scripts\python.exe -X utf8 -m horingsklar.retrieval_evaluation run --document examples/retrieval-evaluation/synthetic-document.json --pdf examples/pdf/synthetic-library.pdf --questions examples/retrieval-evaluation/synthetic-questions.json --out tmp/retrieval-run-example
```

Use a new `--out` directory each time; an existing directory is refused, including
validation mode. Existing inputs are read only. JSON errors use fixed codes and
do not echo rejected quotations or questions. Outputs are UTF-8 `freeze.json`,
`report.json` and `cases.csv`. CSV protects formula-like cells with an apostrophe;
the JSON retains exact question/source strings. A failed run can leave its freeze
manifest for diagnosis; use another directory rather than overwriting it.

The explicit `--pdf` must match the record's SHA-256; a similar filename is not a
substitute. The question set also pins the **record bytes**, selected-document
hash, original hash if recorded, physical pages and original-page mapping. Thus
an excerpt and full document cannot share expectations accidentally. Legacy
records without preparation provenance report original hash/version as unknown;
they are not given invented preparation history. Page labels are PDF metadata,
not verified printed numbers. Source text/offsets/index are not rewritten.

The tool trusts the retained extraction record after checking its pinned bytes,
source-PDF hash, page order, mapping and exact span bindings. It does not re-extract
the PDF or independently prove that a supplied extraction matches visual content.
Do not use it to manufacture source review. A real run also requires an existing
source record with a hash-bound user-review record; validation does not create one.

## Question contract and review

`examples/retrieval-evaluation/question-set-template.json` is an **incomplete**
provisional template. Replace placeholder hashes/pages/text before validation.
`synthetic-questions.json` is a complete agent-authored mechanical example, not
human gold. The sharing document record contains original synthetic text only;
its source is the unchanged bundled three-page PDF, hash
`a8faba22569513d32dd5654d35a73d95015e4869628bb5ba583b5e385597a0d3`.
Its human review remains null.

Each question supplies:

- A stable `id`, exact Norwegian `question`, `category`, `family_id` and
  `variant` (`base` or `typo`). Each family has exactly one base. A typo has
  category `typo_variant` and the same scope/answerability/expected components.
- `status`: `provisional`, `development_regression` or `newly_frozen`.
  Familiar width/speed questions influenced repairs and remain development
  regressions. New wording on a familiar document is not an independent benchmark.
- The exact `document_sha256`, explicit physical `scope_pages`, `answerability`
  (`answerable`, `unsupported`, `unknown`) and `expected_evidence_origin`
  (`provisional`, `human_key`, `synthetic_control`). Retrieval still searches the
  **whole selected document**, not just this expected-evidence scope; both scopes
  are reported. This distinction matters for limited absence claims.
- `human_verification`: unverified with null `date`/`reviewer_code`, or genuinely
  supplied verified status, ISO date and a non-identifying code such as R1.
  Validation checks format and bindings; it cannot authenticate a human review.
- For answerable cases, required `components`: stable ID, expected answer
  elements, material `qualifications`, and `evidence_requirements`. Every
  component and every requirement is necessary. A requirement's `alternatives`
  are acceptable OR spans; they are not extra required facts.
- Every span has a physical `page`, exact `quote`, and half-open Python Unicode
  character offsets `[start,end)` in that page's original extracted text. If
  both offsets are null, the quote must occur exactly once; validation resolves
  it. Ambiguous repeated text requires explicit offsets, never guessed matching.
- Unsupported cases have no answer components and need an explicitly scoped
  `unsupported_scope_explanation`. An empty page/span list alone proves nothing.

Keep candidate and verified/frozen sets in **separate files**. Validation accepts
a fully bound provisional key and reports `run_allowed=false`. A human-evaluation
run requires set status `frozen`, non-provisional cases, genuinely supplied
verified human-key metadata for every case, and existing source review. Do not
set these fields on someone else's behalf. Unknown answerability still produces
no coverage score. Synthetic mechanical controls can run without human review,
but their diagnostic scores are isolated from human-key metrics. A provisional
case inside those controls remains unassessable.

Before a real run, students verify the exact PDF/record, source spans, expected
components, every material qualification and any scoped absence claim; then
freeze the input and code. `freeze.json` records Git SHA/dirty state, relevant
source-code and policy hashes, PDF/record/text/index identities, question-set hash,
resolved expected evidence and scoring rules **before** retrieval. Use a clean
committed checkout for the real run. Preserve every result if it later motivates
a fix; make a new version/output rather than tuning this set after seeing results.
The answer key is used by the scorer only; `retrieve` receives only the source
record and exact question, never expected answers or spans.

## Executed synthetic demonstration — 28 November 2026

Code was frozen at clean commit `9fe7083519854da0af1c2f661498b8a4b75bd7d0`.
Source SHA-256 is the bundled three-page PDF hash above; sharing-record hash is
`c06b14cf7215afe62a315f98a2e03b980b976e467282c00b04ccfded56cea9e2` and
question-set hash is
`c0ffb04a1741dcd58b777e1db4df6655966d7038c883c6b1749c94c0c032f9f5`.
Original/prepared provenance is not invented for this legacy synthetic record:
there is no preparation record, original hash is reported as unknown, selected
bytes are exact, and physical scope is 1–3 with no original-page mapping.

Actual validation and retrieval outputs are under ignored
`tmp/retrieval-evaluation-20261128/committed-validation/` and `committed-run/`.
The latter used both optional historical-run arguments above. It contains six
cases, five base families and one paired typo. Three assessable synthetic bases
have coarse page hits 3/3, required-source evidence requirements 12/12 and all
components 3/3; the multipart denominator is 1/1. The typo covers 2/2 requirements
and matches its complete base. One unsupported and one unknown case remain outside
coverage denominators; human-gold denominator is zero. This toy result is not an
accuracy or general robustness estimate. Selected counts are 1–2 passages/pages
and 249–497 supplied characters. Observed retrieval-only times were approximately
0.082–0.426 ms on this small retained record, excluding process/file-loading and
every PDF/model/user stage. These numbers do not describe a 74-page live workflow.

Historical supported context had 1 initial / 1 retained / 1 cited passage; cost
context had 2 initial / 2 retained / 0 cited. Saved request messages confirm
retained IDs/text. Their historical code SHA was not recorded, so remains unknown;
these are not new answers from this commit. Earlier `validation/` and
`synthetic-run/` outputs are retained: their dirty flag reflected stale CRLF file
stat entries. After re-indexing byte-identical LF fixtures, the clean committed
run reproduced every selected passage and coverage result without tuning.

Twelve evaluator controls, all 315 Python tests, 24 controller checks and the
documented normal synthetic CLI run/verify passed. Fourteen selected original
source/run/code files were hash-checked unchanged. The main app independently
recorded two `deliberate_user_action` PDF runs while this offline task proceeded
(96→98 intents); those were preserved and were not initiated by the evaluator.
No evaluator model, token-preparation, runtime or source-network requests occurred.

## Scores and denominators

Current selection is at most six **passages**, not necessarily six pages, and
7,000 selected characters. Selection can include lexical aliases, soft heading
preference and explicit-clause coverage; this is not simply “top-six BM25”.

1. Expected-page hit is any selected passage on an acceptable expected physical
   page. It is only a coarse location measure. A page hit can fail all span tests.
2. A source span is covered only when the union of selected intervals on that
   exact page covers every character `[start,end)`. Overlapping or adjacent
   passages can combine; any gap fails. The source strings/IDs are verified first.
3. Required-span coverage counts satisfied evidence requirements, not every
   alternative separately. A requirement passes if any acceptable span is fully
   covered. Component coverage requires all its requirements. Complete question
   coverage requires **all** required components. Multipart reports each component
   and its qualifications; one part is not a complete result.
4. Per question: selected count, distinct physical pages, selected character sum
   (including overlapping text as supplied), exact selected passages/order and
   retrieval-only elapsed seconds. File loading, PDF preparation/review, token
   fitting, model time and user task time are excluded. Environment records only
   observed Python/platform/machine values, not an assumed GPU timing claim.
5. Family comparisons preserve base and typo outcomes, distinguishing both
   complete, degraded, improved, both incomplete and not assessable. Variants
   have their own denominators, not extra independent base questions.
6. Aggregate fractions always include numerator and denominator, split into
   human-verified versus agent-authored synthetic controls, base versus variants,
   and categories. Unknown/provisional/unverified human keys are unassessable;
   unsupported cases have no page/span-coverage denominator. Returned related
   text is not correct abstention, absence, answer correctness or completeness.

This fresh run measures **pre-token-fitting** production selection only. The live
pipeline may drop passages later to fit its complete request. No runtime or token
preparation occurs here, so this is not a claim about fresh model context.

Optional historical audit, without replaying a model:

```powershell
# Add to a fresh run command, with an exact matching question/document:
--historical-run 'reading-room=runs/pdf-questions/20261114T133555678802Z-748a4934'
--historical-run 'cost=runs/pdf-questions/20261114T133613765773Z-06502562'
```

The audit binds `question.json`, `retrieval.json`, `result.json` and metadata by
hash/question/source, resolves the recorded final retained IDs against initial
retrieval bodies, and reports final-context coverage **separately**. When saved
request messages exist their actual supplied IDs/text must agree. Cited IDs are
another distinct set. Missing retained IDs mean unavailable final-context evidence,
not “all initial passages were sent”. Missing historical code SHA is explicitly
unknown, never replaced with the current SHA. No old answer/result is rewritten
or presented as current model output. Earlier fixed-case comparison/replay scripts
remain historical repair evidence; they are not run as a new real benchmark here.

## Student handoff and separate user-value question

Aim for roughly **13 base questions plus 2–3 paired spelling variants**: for
example three single facts, three conditions/negations, two existing/proposed
distinctions, three multipart requests and two carefully scoped unsupported/unknown
questions. Do not force unsupported categories where the source cannot sustain
the expected comparison. Keep familiar repair cases separate. An already-reviewed
second document can add a small transfer check; another long-document review is
not a prerequisite for finishing the report.

No verified/frozen real question set was supplied. The available
`tmp/planbeskrivelse-provisorisk-fasit.json` explicitly says it awaits human
verification and has `human_review=null`; its desktop excerpt hash also differs
from the transferred laptop excerpt. Neither was silently substituted or evaluated
as gold. The smallest inputs still needed are: (1) one explicit existing reviewed
document-record path plus its exact PDF, hashes and physical/original mapping;
(2) a separate bound question file with checked components/spans/qualifications;
(3) real reviewer codes/dates and verified answerability, then frozen status.
No real-document pass count is claimed.

User value needs a separate small human task comparison, not these scores. Begin
with Høringsklar versus the official notice/PDF on matched tasks; a general
assistant is optional. Use intended users if possible and label student proxies.
Vary method/task order; do not count a person's second attempt at the same answer
as independent speed evidence. Record correctness, completeness/qualifications,
source-check success, elapsed time, failures and hesitation. Measure first PDF
preparation/review separately from later loaded-document questions and include
both in total effort. Someone who knows the key cannot supply an unbiased manual
search time for that case. With 3–5 participants, report exploratory counts/ranges,
not broad validation. No participants were contacted or live questions run here;
user value, answer accuracy and advantage over another tool remain unvalidated.
