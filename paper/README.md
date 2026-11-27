# Høringsklar white paper — results update, 28 November 2026

This is a working paper for student verification and editing, not a final submission. The current edit updates paper commit `6725a788f5629cb15eb23ff4ce7bbec19479f398` with the subsequent full-plan multipart answer export. It preserves the width success and records the missing speed qualification as a distinct partial failure. The paper session inspected internal bindings and current upload/retrieval code but did not inspect PDF bytes, reproduce full rankings or run the application. Product delivery remains `921909b0576c169a2b183748aba14cc31cc6d33c`; previous evaluation and acceptance revisions remain separately identified. Product implementation stays on `feature/working-prototype`; paper changes stay on `docs/exam-paper-20261124`.

## Argument and current contents

Working question: **How can Høringsklar produce checkable consultation overviews and PDF answers for Innlandet, and what limits their reliability?**

The student's 27 November account now explains the move from Air Brief: stronger interest in consultation information, hoped-for public impact and wider reach, an appealing use case, and possible future commercial development. These are reported motivations, not a measured comparison of impact, audience size or market viability. `pivot-observations-20261127.json` preserves the account and its limits. The detailed technical comparison still needs the original Compulsory 2 submission; no meeting or precise decision date is inferred.

Larger single-PDF handling is now implemented: configured ceilings of 20,000,000 bytes, 200 physical pages, 1,000,000 total text characters and 60-second extraction, with retained per-page and stream guards. Session responses expose page summaries; raw page text loads on demand. Multiple selected documents and fetching selected notice attachments remain proposals. The new ceilings are enforced limits, not a guarantee for every document below them.

The separate live capacity check used a 9,103,341-byte, 100-page synthetic file with 35,968 extracted text characters and a fact on physical page 91. The correct four-metre bridge-width answer took 9.359 seconds including startup; the unchanged library control took 3.062 seconds. Each used one passage and one completion, with no retry. A hash-bound isolated harness supplied synthetic provenance with human review null; the ordinary production review gate remains. Most file bytes are disclosed PDF comments, so this verifies transport and later-page handling, not image-heavy/dense-plan comprehension or a full 20 MB browser upload. A separate non-generating control accepted 200 pages and rejected 201. These observations do not rescore the frozen evaluation or establish general retrieval accuracy.

The subsequent full 74-page plan attempt was blocked before inference. According to the supplied coding-agent diagnosis, `/Order` metadata contained the triggering eight-digit sequence, probably a false positive. The same patterns did not flag name-like author metadata, while XMP and visible image content had not been cleared. `admission-observations-20261127.json` preserves that initial account unchanged. A later supplied preparation account reports a separate corrected `planbeskrivelse-neutral-metadata-v2.pdf`: all pages preserved, pixel equality at 144 dpi, 48 bookmarks and 48 internal links retained, neutral Info/XMP state, unchanged guard passing and normal-account readability. The preliminary copy remains after corrections to the format header and file permissions. `pdf-preparation-observations-20261127.json` records this follow-up separately. Masked layout inspection is not visible-content privacy review; that preparation made no admission or model request. The paper session inspected neither full PDF and has not reproduced the preparation; its exact output hash and execution revision were not supplied. This episode is separate from capacity tests and model-answer results.

A later original answer export records the planned-width question as saved with one sent/completed request: 25.672 seconds service time, 9.547 seconds generation time and 2,792 prompt tokens on Vulkan0/RX 6950 XT. Its central answer gives 7.5 m plus standard widening in bends, directly supported by the quotation on physical PDF page 11. The additional 60 km/h design sentence is supported but unnecessary to answer width. All answer citation IDs resolve, the document hashes agree, the quote length matches its offsets and its passage ID recomputes; these checks do not verify the original PDF bytes. The export’s printed_label value is 11 while the quoted visible heading is 10. The 74-page/v2 identity follows the user’s test context rather than filename or page-count fields in the export. This one familiar question is a separate development observation, not a new held-out benchmark or a revision of the frozen suite. `full-plan-width-observation-20261127.json` preserves the selected export fields, original attachment hash and limitations.

The next full-plan export records a saved multipart action in 10.297 seconds, with one sent/completed request, 9.969 seconds generation time and 2,427 prompt tokens. Its document hash matches the width export. The answer supports the realignment rationale and adds the farmland trade-off, but omits the speed qualification. None of the six supplied passage IDs is on physical page 23, the known warning location. Uncited passage text and full rankings are not supplied, so the exact ranking cause remains unverified. `full-plan-multipart-observation-20261128.json` preserves this separate partial failure. Source inspection also confirms that the app checks metadata and retains accepted input bytes; it does not automatically create a neutral-metadata copy. The prior cleanup was an external preparation step. Automating bounded preparation is proposed work, not a feature claimed here.

The paper follows the user need through the implemented architecture, observed outcomes, stress behaviour, reproducibility and reflection. The preceding revision replaced proposed current-product evaluation and stress protocols with preserved 27 November results. It retains the earlier real-document development cases and the four 25 November rehearsal actions as separate kinds of evidence.

The live presentation account is included. The first library-notice analysis could not proceed, but worked after a browser refresh, with a slight unmeasured delay. The participant reports that the rest went well. The cause, error and run identity are unknown; the account is not attributed to the earlier rehearsal failure. The reported feedback asked what continuing development would mean and suggested prediction. Forecasting is described as a proposed feasibility study, not a delivered feature or a newly confirmed exam requirement.

The discussion now explains the synthetic notice/PDF choice: small inspectable inputs, known facts for comparison, portable bundled materials and no need to project real identifying details. Synthetic input and live execution are distinct. These practical advantages are a retrospective explanation, not invented evidence of a prior formal decision. The presentation does not validate official URL fetching, real-source review, complex PDF extraction or generalisation. The earlier real fv.33 excerpt cases are connected as complementary, limited development evidence.

The 17-case suite contains ten model-behaviour cases, one admission rejection, four simulated dependency faults and two bounds/cancellation controls. It is not a single model-accuracy denominator. The two original `wrong_answer` labels are explained separately: a genuine conditions-coverage failure and a correct central scope answer rejected by a literal-number check, with irrelevant extra content. All semantic judgments remain agent-prepared and await student review.

The same-input audience repair and normal control passed their factual checks. The original repaired notice uses a labelled source-excerpt fallback. That two-case repair phase did not rerun the other initial model-behaviour cases. The later separate setup acceptance repeated the normal notice and PDF proposal question, without rescoring the original suite. Initial/repair source identities are preserved rather than attributing every request retrospectively to the final delivery commit.

Setup now has a checkout-relative launcher and device enumeration. A fresh committed export with no Git, old environment, runs or assets created its environment with independent CPython and installed the declared dependencies. Verified cached model/runtime assets were copied. Agent-operated installed Edge then ran the actual notice and PDF UI paths using fresh inference on Vulkan0 / RX 6950 XT: 20.343 seconds and two completions for the notice, including startup; 2.703 seconds and one completion for the PDF question with the model already loaded. Source links, downloads and refresh recovery were checked. These three normal-use requests are separate from the unchanged development journal of 50. Cold downloading, other hardware and official-source fetching were not exercised by this acceptance.

The cache-copy interruption issue is fixed through verified staging and exclusive final promotion, with small interruption/recovery/mismatch controls. Failed required source/result bindings now force an evaluation failure classification. Neither repair rescored the original observations or resolved the under-16, typo or lexical-check limitations. That closeout recorded 280 Python tests; the later larger-PDF delivery records 288, with 20 controller checks and the historical demo still passing. These are recorded product-session results, not tests rerun during paper preparation.

The complete 17-case evaluator console is now in the appendix. `current-evaluation-console.txt` is the unchanged committed UTF-8 reading copy of the original UTF-16LE capture; exact hashes and the encoding distinction are documented. It is not a reconstructed run. No separate repair console was found, and none was invented.

No new application inference was performed by this paper-writing session. There is no claim of general accuracy, superiority to a general assistant, measured user benefit or implemented forecasting.

## Build

Keep these five build inputs at the same level:

- `main.tex`
- `references.bib`
- `neurips_2025.sty`
- `legacy-evaluation.txt`
- `current-evaluation-console.txt`

Run:

```text
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

For Overleaf, upload the new source ZIP with `main.tex` at the project root and select pdfLaTeX. The NeurIPS 2025 preprint style and corrected TikZ `flowarrow` style are retained. Older Overleaf ZIPs are historical exports, not this source revision.

The revised main text is eight pages before references and appendices. Keep the final main text within 7–8 pages when adding student material; replace or tighten draft passages rather than simply appending more sections.

## Still needed before submission

1. Students review the actual questions, source passages and provisional judgments, especially answer completeness and the lexical scoring mismatch. Preserve the frozen machine labels; record any human interpretation separately.
2. Students supply author names, the original Compulsory 2 commitment, any further personal decisions and at least eight genuine meeting reports. The initial pivot motivations are now included; verify that wording and complete the actual original-to-delivered comparison. Verify the presentation account and add further precise observations only if known. Rehearsals must not be described as on-stage outcomes.
3. Students edit and verify every section, including future-work choices. This agent-assisted working draft is not ready to submit unchanged. Keep any new product change and its evidence separate from the frozen results; do not restart broad experiments merely to improve the apparent score.
4. Confirm repository access with the lecturer and separately arrange the required final `exam` tag. Neither publication nor tagging is authorised by this paper revision.

## Evidence files

`EVIDENCE.md` gives the current claim map above the historical maps. `current-evaluation-observations-20261127.json` is a derived index of the pinned full results; it is not raw console output or a new experiment. `acceptance-observations-20261127.json` records the separate setup acceptance. `larger-pdf-observations-20261127.json` indexes the subsequent policy change, two synthetic capacity observations, offline controls and limits. `admission-observations-20261127.json` preserves the supplied diagnosis; `pdf-preparation-observations-20261127.json` separately records the subsequent reported preparation. Both explicitly distinguish supplied findings from this session's own checks. `rehearsal-observations-20261125.json` contains original archive/member hashes for the four preparation actions. `presentation-observations-20261127.json` records the student's presentation account and unknowns; `pivot-observations-20261127.json` records the separately supplied motivations. Full experimental traces remain in the product branch at their respective commits; the admission/preparation steps have supplied accounts, and the later width result has its original uploaded answer export. `full-plan-width-observation-20261127.json` is the derived record with private runtime paths omitted.
