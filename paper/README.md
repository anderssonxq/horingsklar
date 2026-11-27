# Høringsklar white paper — working draft, 27 November 2026

This is a working report for student verification and editing, not a final submission. It revises the paper at `32a948219a11416d87a4ca9dc0cdbb8f3d7565d2` against product checkpoint `b2bf2611b91db9eef7907b86632409934114a66c`. Product implementation remains on `feature/working-prototype`; paper work stays on `docs/exam-paper-20261124`.

## Argument and current contents

Working question: **How can Høringsklar produce checkable consultation overviews and PDF answers for Innlandet, and what limits their reliability?**

The draft follows the user need and success criteria through the two implemented workflows, evidence and causal failures, stress-test protocols, operational controls, reflection and future work. It now includes the four retained 25 November rehearsal actions. The spelling failure has empty retrieval and zero model requests; the later correct spelling has a supported page-2 answer. The later successful notice uses different text and is not labelled a repair of the audience-role rejection.

No new application inference or fixed evaluation was run during this paper revision. No claims of general accuracy, user benefit, improved GPU performance or completed forecasting are made. Historical deterministic checks, offline replay, real model actions and proposed experiments remain explicitly separate.

## Build

Keep these four build inputs in one folder:

- `main.tex`
- `references.bib`
- `neurips_2025.sty`
- `legacy-evaluation.txt`

Use pdfLaTeX and BibTeX through:

```text
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

In Overleaf, upload those four files with `main.tex` at the project root and select pdfLaTeX. The supplied NeurIPS 2025 style is unchanged. The TikZ arrow style remains `flowarrow`.

The old tracked `horingsklar-overleaf.zip` is a historical export and does not contain this revision. Build from the source files above or use the separately delivered export dated 27 November 2026.

## What must be completed before submission

1. Insert the fixed current-product evaluation, with case denominators, expected/observed fields, answer completeness, source binding, execution method and raw output of one full run. The 18-case legacy fixture log does not establish current model accuracy.
2. Replace the two stress protocols with actual input-perturbation and dependency-failure observations, causal tracing, any repair/absorption and same-input regression controls. Add measured cancellation/request-count evidence.
3. Replace planned setup claims with verified clean-download commands and the actual outcome, including prerequisites, disk/download needs and selected backend. Pin the final product version.
4. Students supply author names, the original Compulsory 2 commitment and reasons for changes, actual presentation observations and feedback, personal design decisions and at least eight genuine meeting reports. Do not invent records or describe rehearsals as live presentation outcomes.
5. Students review and edit every section. The brief explicitly requires human editorial judgment; this agent-assisted draft cannot be submitted unchanged as a substitute.
6. Confirm repository access with the lecturer, then separately arrange the required final `exam` tag. Neither publication nor tagging was performed by this drafting task.

The main text currently has seven pages before references/appendices. The final version must remain within the required 7–8 pages as protocols are replaced with results. Prioritise actual stress evidence over adding feature descriptions.

## Evidence

`EVIDENCE.md` retains the earlier claim map and adds this revision's sources and limits. `rehearsal-observations-20261125.json` is a derived, compact record with original archive/member hashes and no private machine paths. It is not a complete evaluation log. Raw user-supplied rehearsal ZIPs were read without executing archive contents and are not copied into this paper folder.
