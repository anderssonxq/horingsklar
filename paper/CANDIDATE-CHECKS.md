# Ten-case review candidate · 2 December 2026

Based on the submitted report at `bd1c997621f52ba93692cc04d28864294ae53653`. The authors approved the [case assessments](ten-case-review-20261202.md). Approval of this PDF is pending. The final live evaluation retains execution identity `d45df129f9503c2353238cbf8aa1e3ad64eac145`. This editorial pass made zero application model or tokenizer requests.

| Updated artifact | SHA-256 |
|---|---|
| Report PDF | `e4f3e7563349f0159e9422e96d8a9691db26f90e9d0d503738e867f9aaf51033` |
| Complete Overleaf ZIP | `fee0ff101caa6588c75c33d8714e613b7cf0d1173f8c2ad1665cd7da114c06cd` |

The seven-file ZIP passed its integrity check. The extracted manuscript matched the candidate and the other six members matched the submitted ZIP. Tectonic compiled a fresh extraction with `--only-cached --keep-logs --keep-intermediates main.tex`. All 13 pages were rendered and inspected, including the revised methods and findings. References begin on page 9. The 18 cited keys and nine referenced labels resolved. The repository links embedded in the PDF retain their exam-tag destinations. Neither the PDF text and metadata nor the seven source files contain the authors’ names. TeX reported underfull boxes and an encoding warning in the installed lineno.sty. The final build log contained no missing characters or overfull boxes.

The following records describe earlier revisions and approvals.

# Private integrated candidate | 1 December 2026

Product source `26d7337d1a7b7797eee0d373300227c1a821ece9`; paper source `b54d4280ca1fd429326f459d3df010d8a9407a34`. The candidate starts at the product revision and imports only the paper directory. Section 7 adds the authors’ prospective rule for deciding whether to include further repairs. Both authors still need to approve this PDF. The 30 November review of selected historical answers contributes zero decisions to the separate real-document pack.

## Paper prepared for the authors’ final PDF check

Both authors confirmed the six selected final-run answer readings listed in [STUDENT-INPUTS.md](STUDENT-INPUTS.md). The manuscript records their judgement and the role of the coding-agent analysis. The title page no longer carries a review banner. The following files are ready for both authors’ final PDF check.

| Artifact | SHA-256 |
|---|---|
| PDF | 20c30a659291adf1787f774c565ae84262e5649ecc525b476b1a3760e4c0ebcb |
| Overleaf ZIP | a64c382384bdb8fd78d4152556f5883014aba67edeb455560ebf2d300380f0cd |

A fresh extraction of all seven sources compiled with Tectonic 0.17.0. All 13 pages were rendered and inspected. Main text ends on page 8 and References begin on page 9. All 18 citation keys and nine internal reference targets resolved. The six source files other than the manuscript match the previous ZIP byte for byte, including all three console transcripts and the meeting appendix. All 328 unit tests passed, and the deterministic CLI demo verified. The retained evaluation ran at `d45df129f9503c2353238cbf8aa1e3ad64eac145`. Final paper approval, publication and examiner access follow the [release sequence](../docs/RELEASE-REVIEW.md).

## Earlier paper and final phase at 35de20e

The [final desktop record](../evaluation/results/20261201-final/README.md) preserves the exact execution commit, observed configuration, accounting and both native aggregate files. This paper checkpoint compares those outcomes with the original suite. It keeps the author-review banner.

Tectonic 0.17.0 compiled a fresh extraction of all seven ZIP members. Main text ends on page 8, References begin on page 9, and the complete PDF has 13 pages. All pages were rendered and inspected, including the comparison table and three console transcripts. The unchanged style, meeting appendix and earlier transcripts are included. The editorial verification used the repository unit suite (328 tests passed) and the deterministic normal CLI demo (verified, zero model calls). No evaluation or application model/tokenizer call was made during this update.

| Artifact at 35de20e | SHA-256 |
|---|---|
| Revised PDF | `66fd5c622664ddfabb84ebc46644f5422a6bcb4988b60dfde068f1da15052fc5` |
| Overleaf ZIP | `fa385bee180b4795905491124ff4b5908941bbca79d19a1fc0801a9f83c340cb` |

## Earlier author-review paper at c037ea8

The editorial revision starts from the private integrated checkpoint `efbd3fcf5d6484682fe237597bcd4bf6a1ff9323`. Section 7 starts on page 7. All three proposed directions are on page 8. The original meeting appendix, evaluation transcripts and NeurIPS style are retained. Application results below retain their original execution identity.

Tectonic 0.17.0 compiled a fresh extraction of the six-file Overleaf ZIP using cached resources. All six extracted files matched the paper sources. All 17 cited keys and nine distinct internal reference targets resolved. The PDF contains the three verified official-source links and the three reserved Appendix C exam links. Public access to the latter still depends on release. All twelve pages were rendered and inspected. The first eight are main text. No overfull boxes, missing characters or unresolved references appeared in the build log. Both authors' approval is pending.

| Current artifact | SHA-256 |
|---|---|
| Author-review PDF | `dcd8efa88586d6e06a43aa720489c54435bd086797fd6eb968b8d1e4bd49f977` |
| Complete Overleaf ZIP | `4f604ff2d814ad9b7601edb44657378519c5bf37065504aed0e7005bbb5713eb` |

## Runtime context inspected before the final phase

Source inspection at integrated revision `c037ea872cd35ef058111bd5a890bc2625eaa9a2`. These are the active runtime paths. Repository instructions for coding agents and the provisional evaluation keys do not enter these messages.

| User action | What happens automatically and what Qwen receives |
|---|---|
| Confirm and analyse the exact notice preview | [Product web](../horingsklar/product_web.py) checks the confirmed revision. [ProductService.analyse](../horingsklar/product.py) admits the packet, builds the ledger and calls [product_selection.messages and output_schema](../horingsklar/product_selection.py). The facts-stage system message specifies roles and allowed decisions. The user message contains candidate IDs, kinds, quotations, hints, problems, applicable values, deduplicated context strings, eligible evidence IDs and category labels. Code validates the selected IDs and resolves the facts. |
| Continue the same notice action | Only if proposal/purpose sources are selected, `summary_messages` supplies their quoted text under `utdrag` with an instruction to write one or two Norwegian sentences. Code validates the response, attaches the source group and saves the draft. Summary failure can retain the checked facts and labelled source excerpt. Facts failure produces no accepted card. At most two sequential completions, with no approval between stages or automatic retry. |
| Confirm a prepared local PDF, then separately ask a question | [PDF web](../horingsklar/pdf_web.py) stages preparation and extraction before confirmation, binds the reviewed copy and stores it with its passages. Confirmation uses zero completions. On Ask, [pdf_answer.answer, messages and schema_for](../horingsklar/pdf_answer.py) retrieve passages, verify quotations and fit the context. The user message contains the question and only the fitted passage IDs, physical page numbers and text. The system message asks for supported points or an empty list. Empty retrieval abstains. Fitting can drop trailing passages before a single dispatch. Code binds the returned citations, normalises exact duplicates and saves the result. |

[LocalModel.prepare and complete](../horingsklar/product_runtime.py) apply the chat template with thinking disabled, tokenize and check the formatted prompt, then send the token IDs and stage JSON schema to the local completion endpoint. The per-request limits are 6,144 formatted input tokens and 2,048 generated tokens within 8,192 context tokens. To inspect an actual request, use the native run's `messages.json`, `schema.json`, `formatted-prompt.json` and `request.json`. Notice facts use the run root under `runs/product/`, summaries its `summary/` subdirectory, and PDF questions the `pdf_answer/` stage under `runs/pdf-questions/`. For PDFs, compare `retrieval.json` and `context-fit.json` with the final messages before attributing an omission to the model.

## Has an examiner's clean checkout followed the current README?

The final desktop phase completed the fixed live suite from a fresh checkout with a fresh environment and verified cached assets. The ordinary app startup check reached the home page and health endpoint, then stopped the idle app. A cold asset download, an ordinary browser submission at that commit and examiner access remain unverified.

| Execution | Revision, setup and evidence |
|---|---|
| Normal notice and PDF via the browser | A fresh Git archive of `ddbb40a5ba9e624cb61751b68b7503a9a6367979`, initially without Git metadata, an environment, assets or runs. The documented launcher installed dependencies with independent CPython 3.12.10 and reused an explicitly verified desktop asset cache. Edge exercised both workflows on Vulkan0. [Acceptance record](../evaluation/results/20261127-acceptance.md). |
| Historical fixed evaluation | The full live phase used dirty product bytes on base `b2bf2611b91db9eef7907b86632409934114a66c`. A separate no-Git export ran the default offline suite with cached model/runtime assets and its own installed dependencies. Its recorded source-tree SHA-256 is `bb70ac2d5bd5eb3509f91207baea8e75044529623c2866b3bb62ce45b687b524`. See `phases.initial`, `phases.offline_no_git` and `setup` in the [full historical output](../evaluation/results/20261127-full.json). A cold multi-GB network download was not tested. |
| Integrated candidate assembly | The [verification supplement](../evidence/exam-verification/candidate-checks.zip) records a dirty paper-assembly tree on product base `26d7337d1a7b7797eee0d373300227c1a821ece9` with an existing Python 3.13.7 environment. The default fixed evaluation completed offline; ten cases were `not_model_evaluated`. The separate normal/verify commands exercised the historical deterministic CLI fixture. |

The [main-PC handoff](../docs/CURRENT-PRODUCT-EVALUATION.md#main-pc-handoff-for-the-final-evaluation) preceded the single authorised run. The [desktop setup and results](../evaluation/results/20261201-final/README.md) document what was exercised at `d45df12`.

## Private release-preparation checkpoint at efbd3fc

The [verification supplement](../evidence/exam-verification/candidate-checks.zip) contains 26 selected execution files with original and included hashes. Eleven copies have workstation paths redacted. The originals remain private. The [examiner index](../docs/EXAM-EVIDENCE.md) identifies the separate, restricted primary records. See the [disclosure findings and final release sequence](../docs/RELEASE-REVIEW.md).

All 85 file hashes in the saved offline evaluation identity still match this checkout. The executed commands and outcomes below carry forward from the dirty product-base run during paper assembly. This packaging pass made zero model/tokenizer requests and ran no application tests or scoring. Both validation failures are included.

The three Appendix C links now target the intended `exam` tree, root README and fixed evaluation guide. Their candidate counterparts were checked locally. Public URL resolution must be checked after tagging and publication. The check of the older product-revision links below belongs to the earlier PDF.

The revised six-file source ZIP passed CRC and exact member-byte comparisons. Tectonic 0.17.0 compiled its fresh extraction using `--only-cached --keep-logs --keep-intermediates main.tex`. References begin on page 9 after eight main-text pages. All twelve pages were rendered and inspected. Only page 10 differed visually from the prior candidate. There were no overfull boxes, unresolved references or missing-character warnings. The existing underfull boxes, lineno encoding warning and Fontconfig diagnostic remain. Both authors' final approval is pending.

| Artifact at efbd3fc | SHA-256 |
|---|---|
| Author-review PDF | `9951450863058bf03ce5f3a390d5783a60fab972199f7f1c376cb6c477cdeee3` |
| Complete Overleaf ZIP | `b53eb7a95f4c09c2375dd111232f34952298df12a61ec9f264317b84a240d323` |
| Verification supplement ZIP | `3c04d117f42e4a6d05dc6b66bf67d09865861ecb7b77cceba4d8d2c6368bd455` |

## Reproduction on the laptop

The working directory was the candidate root. The existing project interpreter was Python 3.13.7, with pypdf 7.1.0, tzdata 2026.6 and pypdfium2 5.15.2. Below, `python` denotes that interpreter and `OUT` denotes the fresh directory `tmp/candidate-verification`. TEMP/TMP and Python and pip caches were scoped to the candidate’s ignored tmp directory. Each command’s literal arguments, exit status and console output are saved there. Use another fresh directory for a subsequent phase.

| Executed command | Exit | Observed outcome |
|---|---:|---|
| `python -X utf8 -m unittest discover -s tests -v` | 0 | 328 tests passed. |
| `node --test tests/product_ui.test.cjs tests/pdf_ui.test.cjs` | 0 | 26 controller tests passed. |
| `python -X utf8 -m horingsklar.evaluate_product --out OUT/current` | 0 | 17 cases. Ten were `not_model_evaluated`. The others recorded one admission rejection, four simulated dependency failures with the expected propagation, the bounds control and simulated cancellation. Zero real completion intents. |
| `python -X utf8 -m horingsklar run fixtures/normal.json --clock 2026-11-05T12:00:00+01:00 --out OUT/normal`, followed by `python -X utf8 -m horingsklar verify <returned-directory>` | 0, 0 | Deterministic normal draft ready for review, then verified. |
| `python -X utf8 delivery/claude/run_evaluation.py --out OUT/legacy` and `python -X utf8 delivery/claude/check_harness.py` | 0, 0 | Historical v1/v2 pipeline matched 18/18 cases, 187/187 checks and 8/8 expected rejections. The harness checker passed 10/10 negative controls. |
| `python -X utf8 -m horingsklar.retrieval_evaluation run --document examples/retrieval-evaluation/synthetic-document.json --pdf examples/pdf/synthetic-library.pdf --questions examples/retrieval-evaluation/synthetic-questions.json --out OUT/retrieval` | 0 | Six synthetic entries. Three assessable bases had expected-page hits, all twelve required evidence groups were covered and the one multipart base had full component coverage. This measures selection before token fitting. |

The new offline phase is separate from the frozen live results. Its evaluation.json records the 85 source/configuration hashes, model/runtime pins and individual input hashes. It records the product base HEAD and a dirty working tree during paper assembly. Source tree SHA-256: `b4589e5b9a5b182bd88a9ccd910d1a321d7f347facbf9bd0ca8067f62b2b8297`. Fixed manifest: `756da84dea0c61ef31630036e0cc5bec8671391a236800d24fbb5148019b9ab2`. Zero real tokenizer or model requests were made.

## Evidence checks and limits

All 488 manifest-listed files matched both length and SHA-256 in the extracted private transfer. All archive member digests and CRCs passed. Five aliases matched their retained members, and the 17 listed run/document bindings matched the manifest. The calculated outer ZIP SHA-256 was `fc97a06a825719f7dec32c4749f80afb9d0739b74d70ed9ebb0d61d508339136`; no independently supplied outer digest was available for comparison. Both original laptop rehearsal ZIPs matched the paper’s recorded digests. The joint review, Compulsory 2 submission and course handout also matched their recorded digests. Accounting and raw source materials stayed in private storage.

The bound 74-page document and extraction were present. Both real question sets retained unverified/null reviewer fields. Validation-only using the documented bound files and separate fresh output paths returned exit 2, `privacy_pattern_flagged`, for both sets. The production document-binding step passed. The check of top-level question-set data rejected the `external_preparation_provenance` field before scoring. Earlier validation at a different revision remains historical. No real retrieval run or privacy exception was used. The standalone external preparation report named in SOURCE-AND-NEXT-STEPS.md (SHA-256 `017de70b4cafb1d02037f95b0ec029828b510c6f8ad7ddff32e22eb0811a12ed`) is absent from the transferred members. The HTML worksheet and both keys are present; its Markdown counterpart and the parent CONTINUE.md are absent. These omissions do not prevent building the paper.

Both Appendix C links point to the recorded product commit and their file bytes match the candidate. The launcher, declared requirements, evaluator, fixed manifest, synthetic inputs, seven bibliography file paths and local paper Markdown links are present. All sixteen SHA/path rows in the paper’s historical source list matched available files or manifest members. The lecturer subsequently permitted the additional attachment and said he would check the final version. Delivery and an examiner-side access check remain pending.

## Earlier report package at bc74cb1

The Overleaf ZIP has six root-level inputs. A fresh extraction compiled with portable Tectonic 0.17.0 using `tectonic --keep-logs --keep-intermediates main.tex`. Public TeX resources were fetched for the local compiler. The PDF has twelve pages, with eight main-text pages and references beginning on page nine. All fourteen citation keys and eight internal reference targets resolved. All twelve pages were rendered and inspected, including the flow diagram, tables and appendices. The final log contains underfull boxes and an encoding warning in lineno.sty. There were no overfull boxes, missing-character messages or unresolved references. Fontconfig also emitted a configuration diagnostic during the first build. No clipping was seen on the rendered pages.

PDF SHA-256: `9abd93144e7fced1b968815f39578c2631517ef1d791587e54dc304f1b85e950`. Source ZIP: `6daca94c66bc137aa517b8c3fda9548bc9ef0c27c9daa0b08bfa7b01bdc7279d`. Final author review, disclosure rights, examiner access including Compulsory 2, publication, the fixed exam tag and WISEflow submission remain open.
