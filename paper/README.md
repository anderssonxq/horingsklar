# Høringsklar white-paper draft

The paper describes product commit `b2bf2611b91db9eef7907b86632409934114a66c`. The original product worktree was clean at capture. Paper development uses the separate branch `docs/exam-paper-20261124`. The semester brief and the students’ 24 November update govern this draft. The planned 26 November presentation lasts approximately ten minutes and focuses on one synthetic notice. The white paper is due in Wiseflow on 3 December 2026 at 11:59 Europe/Oslo.

## Build

From this directory with TeX Live or MiKTeX and BibTeX installed:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Alternatively run `pdflatex main.tex`, `bibtex main`, then `pdflatex main.tex` twice. The architecture diagram is native TikZ. The appendix reads the byte-preserved historical console transcript. Overleaf users can import `horingsklar-overleaf.zip` as a new project, select `main.tex`, and compile with pdfLaTeX. The ZIP contains only the four build inputs at its root. No private PDF, journal, model response or identifying source packet is needed for compilation.

No compatible compiler was found on the laptop PATH, in the checked Windows TeX locations, or via an installed WSL distribution. Compilation and visual inspection remain pending. Main-text page count and compiler warnings are unmeasured. After compiling, check the final main-text page immediately before the references (the TeX label is `main-end`), figure legibility, transcript line lengths, citations and cross-references. The final main text must occupy 7–8 pages excluding references and appendices. This draft reserves substantive results and reflection for later inclusion.

The supplied `neurips_2025.sty` matches the style member in the official 2025 ZIP byte for byte by SHA-256. Digest: `67a960f35da6fecb5a0ce0202fa400459f4c8bb6c294f1a3fdd82fbbd39244c2`. The course specifies the preprint option and removal of the conference checklist. [Official template distribution](https://media.neurips.cc/Conferences/NeurIPS2025/Styles.zip)

## Completing the submission

- The students must check and edit the prose, supply their names, explain the earlier architecture and reason for the approved pivot, and add a concrete instance of their own design judgment.
- Add dated fixed current-product results, full evaluation output and the outcomes of both stress experiments when verified. Report the actual presentation outcome, failures and feedback after the live session. Review the parallel budget evidence before citing it.
- Supply at least eight genuine meeting records and verify the prompt-log excerpts against the original conversation. Distinguish a later write-up date from the meeting date.
- Final submission requires the public repository URL in the paper, reproducible normal-run and evaluation instructions validated at the submitted revision, and the stable `exam` tag on that commit. Public release, clean-checkout reproduction and tagging are pending separate actions.

See [the claim map](EVIDENCE.md) for evidence scope, relative paths and digests.
