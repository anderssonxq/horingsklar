# Høringsklar white paper — results update, 27 November 2026

This is a working paper for student verification and editing, not a final submission. The current edit updates paper commit `8b7eae5de75dcf5d6680843e6c9352686210ded1` with the student's reasons for the pivot and a clearly proposed document-extension direction. Verified technical evidence remains at product delivery `dcf45c7d138ff7fb462c6abff4e5f7f6bf2cddc4`; acceptance executed committed source `ddbb40a5ba9e624cb61751b68b7503a9a6367979`. The earlier evaluation at `0eb8a4831f3918fc52fc7c74d616d63955d229e6` is preserved separately. Product implementation remains on `feature/working-prototype`; paper changes stay on `docs/exam-paper-20261124`.

## Argument and current contents

Working question: **How can Høringsklar produce checkable consultation overviews and PDF answers for Innlandet, and what limits their reliability?**

The student's 27 November account now explains the move from Air Brief: stronger interest in consultation information, hoped-for public impact and wider reach, an appealing use case, and possible future commercial development. These are reported motivations, not a measured comparison of impact, audience size or market viability. `pivot-observations-20261127.json` preserves the account and its limits. The detailed technical comparison still needs the original Compulsory 2 submission; no meeting or precise decision date is inferred.

Larger PDFs, multiple selected documents and loading selected notice attachments are discussed as proposed extensions. The verified implementation still supports one reviewed local PDF within its existing limits. No future feature is described as implemented merely because it is technically feasible or included in a Codex prompt.

The paper follows the user need through the implemented architecture, observed outcomes, stress behaviour, reproducibility and reflection. The preceding revision replaced proposed current-product evaluation and stress protocols with preserved 27 November results. It retains the earlier real-document development cases and the four 25 November rehearsal actions as separate kinds of evidence.

The live presentation account is included. The first library-notice analysis could not proceed, but worked after a browser refresh, with a slight unmeasured delay. The participant reports that the rest went well. The cause, error and run identity are unknown; the account is not attributed to the earlier rehearsal failure. The reported feedback asked what continuing development would mean and suggested prediction. Forecasting is described as a proposed feasibility study, not a delivered feature or a newly confirmed exam requirement.

The discussion now explains the synthetic notice/PDF choice: small inspectable inputs, known facts for comparison, portable bundled materials and no need to project real identifying details. Synthetic input and live execution are distinct. These practical advantages are a retrospective explanation, not invented evidence of a prior formal decision. The presentation does not validate official URL fetching, real-source review, complex PDF extraction or generalisation. The earlier real fv.33 excerpt cases are connected as complementary, limited development evidence.

The 17-case suite contains ten model-behaviour cases, one admission rejection, four simulated dependency faults and two bounds/cancellation controls. It is not a single model-accuracy denominator. The two original `wrong_answer` labels are explained separately: a genuine conditions-coverage failure and a correct central scope answer rejected by a literal-number check, with irrelevant extra content. All semantic judgments remain agent-prepared and await student review.

The same-input audience repair and normal control passed their factual checks. The original repaired notice uses a labelled source-excerpt fallback. That two-case repair phase did not rerun the other initial model-behaviour cases. The later separate setup acceptance repeated the normal notice and PDF proposal question, without rescoring the original suite. Initial/repair source identities are preserved rather than attributing every request retrospectively to the final delivery commit.

Setup now has a checkout-relative launcher and device enumeration. A fresh committed export with no Git, old environment, runs or assets created its environment with independent CPython and installed the declared dependencies. Verified cached model/runtime assets were copied. Agent-operated installed Edge then ran the actual notice and PDF UI paths using fresh inference on Vulkan0 / RX 6950 XT: 20.343 seconds and two completions for the notice, including startup; 2.703 seconds and one completion for the PDF question with the model already loaded. Source links, downloads and refresh recovery were checked. These three normal-use requests are separate from the unchanged development journal of 50. Cold downloading, other hardware and official-source fetching were not exercised by this acceptance.

The cache-copy interruption issue is fixed through verified staging and exclusive final promotion, with small interruption/recovery/mismatch controls. Failed required source/result bindings now force an evaluation failure classification. Neither repair rescored the original observations or resolved the under-16, typo or lexical-check limitations. The recorded current gates are 280 Python tests, 20 controller checks and the historical demo.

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

`EVIDENCE.md` gives the current claim map above the historical maps. `current-evaluation-observations-20261127.json` is a derived index of the pinned full results; it is not raw console output or a new experiment. `acceptance-observations-20261127.json` separately records the later setup acceptance, source identity and limits. `rehearsal-observations-20261125.json` contains original archive/member hashes for the four preparation actions. `presentation-observations-20261127.json` records the student's presentation account and its unknowns; `pivot-observations-20261127.json` records the separately supplied pivot motivations. The full evaluation and acceptance traces remain in the product branch at their respective commits.
