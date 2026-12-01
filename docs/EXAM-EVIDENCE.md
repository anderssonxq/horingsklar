# Examiner evidence access

Start with the [submission README](../README.md). The synthetic inputs and procedures below are included at this revision. The final public tag and the private course attachment still require access checks from outside the authors' accounts.

| What to inspect | Where to find it | What it establishes |
|---|---|---|
| Normal Windows run | [Setup and launcher instructions](SETUP.md), [notice examples](../examples/notices.json), [synthetic library PDF](../examples/pdf/synthetic-library.pdf) | The examples ship with the application. First setup needs compatible Python and declared packages, plus the pinned Qwen and llama.cpp downloads or a verified cache for local inference. |
| Fixed current-product evaluation | [Commands](CURRENT-PRODUCT-EVALUATION.md), [frozen cases](../evaluation/current-product-cases.json), [historical outcomes](../evaluation/results/20261127-results.md) | The default offline procedure uses a fresh output directory and makes zero model requests. Ten model cases retain the classification `not_model_evaluated`. Historical live phases have their own identities. |
| Candidate verification | [Summary and commands](../paper/CANDIDATE-CHECKS.md), [verification ZIP](../evidence/exam-verification/candidate-checks.zip) | Command/exit records, console logs, offline product results, retrieval and legacy summaries, both provisional-key rejections, and a hash manifest. The original dirty working-tree identity is retained. |
| Deterministic earlier workflow | [Normal input](../fixtures/normal.json), [legacy cases](../delivery/claude/cases.json), [legacy harness](../delivery/claude/run_evaluation.py) | These reproduce historical software checks. Appendix B reproduces their earlier console output. |
| Paper claims and sources | [Evidence map and run IDs](../paper/EVIDENCE.md), [dated rehearsal record](../paper/rehearsal-observations-20261125.json), [paper](../paper/horingsklar-exam-draft.pdf), [complete source](../paper/horingsklar-overleaf.zip) | Source revisions, recorded inputs, limitations and author accounts are dated. The paper builds using the six files in the source ZIP. |

## Course-only primary records

For the exact historical bytes, request the course attachment **horingsklar-examiner-evidence-20261201.zip** from the authors through the authorised submission channel. The authors are clarifying the private course delivery route with the lecturer. Delivery and examiner access are pending. Its SHA-256 is `6f7ee8ae4bac43d87d736e9c38eced6038267d7caf544490eaba9ae81f76ccce`. Read its README and verify individual members against its manifest. Inspect the archive in a separate folder.

- **Road-plan observations, §§4 and 7 and Appendix D.** The archive contains the original plan, the 12-page excerpt and the two distinct 74-page copies, plus their saved extraction records. Four excerpt runs and three full-plan runs include the question, retrieved and fitted context, messages, raw response and final result. Source binding and the duplicate replay are included. The paper's evidence map gives the run order and hashes. These inputs support inspecting what was selected and answered in those runs.
- **Rehearsal and original proposal.** The archive includes selected timing, input and outcome records for the four 25 November actions, and the exact original eight-page Compulsory 2 PDF for the Air Brief comparison. Examiners can use the matching original course submission if they already have access. For an audit of the 30 November human assessments, request restricted access to the original joint-review reading copy identified by hash in the paper’s evidence map. The authors retain that document, full rehearsal archives and working materials privately.
- **Which observations require the attachment?** The four excerpt runs support checking the original existing-width answer, the planned-width retest and its duplication, and the omission and subsequent recovery of the speed qualification. The full-plan records distinguish the width answers on two different prepared copies from the multipart answer whose six supplied passages lacked the speed warning. Appendix D's four rehearsal actions and timings come from the separate 25 November records. The on-stage incident and lecturer discussion are confirmed author recollections, without a linked execution record. The synthetic workshop and reading-room claims can be inspected in Git through the [frozen product results](../evaluation/results/20261127-full.json).
- **Deferred work.** The source binding survives. The archive includes the exact two provisional keys so the failed validation inputs can be identified. The HTML reading worksheet remains in author custody. All 18 entries remain unscored. Both recorded validation-only commands exited 2 before scoring. No human decisions have been added.

## Limits of the surviving record

| Unavailable item | Consequence |
|---|---|
| External preparer's `preparation-record-v2.json` | Its digest and derivative binding survive. The exact standalone preparation report cannot be inspected. The bound PDF, extraction and saved model input still support checking the cited passages. |
| Markdown copy of the student worksheet and historical `CONTINUE.md` | The HTML reading copy and keys survive. No submitted result, build or reproduction command depends on those two files. |
| An identified run from the on-stage interruption | The authors' account supports the sequence they recall. It does not identify the exact input, error or cause. |
