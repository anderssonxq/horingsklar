# Høringsklar white paper — results update, 27 November 2026

This is a working paper for student verification and editing, not a final submission. The current edit updates paper commit `241fef74b4dca6d3a78be1c7732b52449869f471` with an explanation of the synthetic demonstration materials, following the presenting student's account supplied on 27 November. The technical results still refer to product/evaluation delivery `0eb8a4831f3918fc52fc7c74d616d63955d229e6`. Product implementation remains on `feature/working-prototype`; paper changes stay on `docs/exam-paper-20261124`.

## Argument and current contents

Working question: **How can Høringsklar produce checkable consultation overviews and PDF answers for Innlandet, and what limits their reliability?**

The paper follows the user need through the implemented architecture, observed outcomes, stress behaviour, reproducibility and reflection. The preceding revision replaced proposed current-product evaluation and stress protocols with preserved 27 November results. It retains the earlier real-document development cases and the four 25 November rehearsal actions as separate kinds of evidence.

The live presentation account is included. The first library-notice analysis could not proceed, but worked after a browser refresh, with a slight unmeasured delay. The participant reports that the rest went well. The cause, error and run identity are unknown; the account is not attributed to the earlier rehearsal failure. The reported feedback asked what continuing development would mean and suggested prediction. Forecasting is described as a proposed feasibility study, not a delivered feature or a newly confirmed exam requirement.

The discussion now explains the synthetic notice/PDF choice: small inspectable inputs, known facts for comparison, portable bundled materials and no need to project real identifying details. Synthetic input and live execution are distinct. These practical advantages are a retrospective explanation, not invented evidence of a prior formal decision. The presentation does not validate official URL fetching, real-source review, complex PDF extraction or generalisation. The earlier real fv.33 excerpt cases are connected as complementary, limited development evidence.

The 17-case suite contains ten model-behaviour cases, one admission rejection, four simulated dependency faults and two bounds/cancellation controls. It is not a single model-accuracy denominator. The two original `wrong_answer` labels are explained separately: a genuine conditions-coverage failure and a correct central scope answer rejected by a literal-number check, with irrelevant extra content. All semantic judgments remain agent-prepared and await student review.

The same-input audience repair and normal control passed their factual checks. The original repaired notice uses a labelled source-excerpt fallback. The other initial model-behaviour cases were not rerun with live inference after the repair. Initial/repair source identities are preserved rather than attributing every request retrospectively to the final delivery commit.

Setup now has a checkout-relative launcher and device enumeration. A clean no-Git export with an independent Python override and verified cached assets was exercised through website startup, extraction and GPU model load. No completion was generated in that isolated export; cold multi-GB download and end-to-end generation there remain unverified. The small interrupted-cache-copy recovery issue is explicitly recorded.

No new application inference was performed by this paper-writing session. There is no claim of general accuracy, superiority to a general assistant, measured user benefit or implemented forecasting.

## Build

Keep these four build inputs at the same level:

- `main.tex`
- `references.bib`
- `neurips_2025.sty`
- `legacy-evaluation.txt`

Run:

```text
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

For Overleaf, upload the new source ZIP with `main.tex` at the project root and select pdfLaTeX. The NeurIPS 2025 preprint style and corrected TikZ `flowarrow` style are retained. Older Overleaf ZIPs are historical exports, not this source revision.

The revised main text is eight pages before references and appendices. Keep the final main text within 7–8 pages when adding student material; replace or tighten draft passages rather than simply appending more sections.

## Still needed before submission

1. Students review the actual questions, source passages and provisional judgments, especially answer completeness and the lexical scoring mismatch. Preserve the frozen machine labels; record any human interpretation separately.
2. Add the existing original console capture of the complete current evaluation to the appendix. The operator transcript identifies `tmp/product-live-initial-log.txt`. Do not recreate an old run or manufacture a transcript. The committed full JSON is already available, but the legacy console is not a substitute for current-run evidence.
3. Finish a bounded end-to-end notice/PDF generation check from the clean export and record the exact source/backend used. Keep cached-asset and cold-download evidence distinct. Any subsequent repair belongs in a new observation, not a rewritten historical result.
4. Students supply author names, the original Compulsory 2 commitment and reasons for changes, personal decisions and at least eight genuine meeting reports. Verify the now-included presentation account and add any further precise observations only if known. Rehearsals must not be described as on-stage outcomes.
5. Students edit and verify every section, including future-work choices. This agent-assisted working draft is not ready to submit unchanged.
6. Confirm repository access with the lecturer and separately arrange the required final `exam` tag. Neither publication nor tagging is authorised by this paper revision.

## Evidence files

`EVIDENCE.md` gives the current claim map above the historical maps. `current-evaluation-observations-20261127.json` is a derived index of the pinned full results; it is not raw console output or a new experiment. `rehearsal-observations-20261125.json` contains original archive/member hashes for the four preparation actions. `presentation-observations-20261127.json` separately records the student's retrospective account and its unknowns. The complete current evaluation remains in the product branch at the referenced commit.
