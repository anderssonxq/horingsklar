# Høringsklar exam paper

Brage Andersson and Aleksandr Alohins. Submission candidate incorporating the 30 November review and both authors’ confirmation of six selected final-run answers. The authors’ check of the complete PDF remains pending. The paper starts from a resident's question about a consultation and follows the evidence from the source to the answer. The road-plan and workshop cases explain how similar omissions can require different repairs. Appendix A covers operator interventions, B and C reproduce the complete deterministic, initial product and final product console outputs, D compares document, rehearsal and presentation records, and E contains the confirmed retrospective meeting reports and the separate planned review.

- Read **horingsklar-exam-draft.pdf**. The main text occupies pages 1–8. Table 2 on page 5 compares the initial and final 17-case runs, and Table 3 on page 7 summarises safe operation. Section 7, “Lessons and future work”, starts on page 7. Page 8 covers area search, multiple documents and early signals. References start on page 9. The complete PDF is thirteen pages.
- Upload **horingsklar-overleaf.zip** for the self-contained source. Its root contains main.tex, references.bib, the supplied neurips_2025.sty, legacy-evaluation.txt, current-evaluation-console.txt, final-evaluation-console.txt and meeting-reports.tex.
- Use [STUDENT-INPUTS.md](STUDENT-INPUTS.md) for the remaining author approval, separate provisional question pack, integrated verification and submission steps. [EVIDENCE.md](EVIDENCE.md) includes the permission table and a passage-by-passage map of the added claims to product code, executed controls and retained records. The dated observation JSON files preserve what was known at each earlier handoff.

## Rebuild

Extract the ZIP into an empty directory. With Tectonic 0.17.0 and the required TeX resources cached, run `tectonic --only-cached --keep-logs --keep-intermediates main.tex`. An initial build can populate the cache by omitting `--only-cached`. On Overleaf, select main.tex and pdfLaTeX. The checked PDF was compiled locally from the extracted ZIP. All citations and cross-references resolved. Visual inspection covered all thirteen pages, including the figure, four tables, complete console transcripts and meeting appendix.

## Evidence and handoff

[Final 17-case phase and native records](../evaluation/results/20261201-final/README.md) · [Final passages and answers for both authors](../evaluation/results/20261201-final/answers.md) · [Candidate verification and release artifact hashes](CANDIDATE-CHECKS.md) · [Examiner evidence index](../docs/EXAM-EVIDENCE.md). Appendix C points to the reserved exam tag. Check the public URLs after release.

The 29 November desktop comparison bound the two external-derivative runs and later prepared-width run to their retained PDF hashes and citation slices. It also established the six physical pages actually supplied for the full-plan multipart question. Older caveats about missing bytes describe the earlier export-only inspection. No archived execution SHA was inferred from later code. The recovered Compulsory 2 submission now supports the original-to-delivered comparison.

This checkpoint is private. The intended final handoff is a public repository with a fixed exam tag. After author approval, check that the designated submission revision contains the approved paper, product and reproduction inputs. Verify examiner access at that revision when publication and tagging are separately authorised.
