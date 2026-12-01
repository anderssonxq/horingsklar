# Final desktop evaluation · 1 December 2026

One invocation on synthetic inputs at clean execution commit `d45df129f9503c2353238cbf8aa1e3ad64eac145`. The prospective note required reporting failures and uncertain sends. No repair replay followed. Later evidence and manuscript commits do not identify the executable used for this run.

| Record | What it contains |
|---|---|
| [Evaluation](evaluation.json) | Byte-identical native report. All 17 cases, expected values, checks, supplied messages, raw model content and results where produced. SHA-256 `cd63d1ca8018c9b7d9f0b7a177fb886ed9b2a0ea23722b1fa65493c6b4ddbd48`. |
| [Summary](summary.json) | Byte-identical native summary, including input hashes, classifications and controls. SHA-256 `8e3feaa30bdb68e8aac1459cba4feb547e18891ca4e172e5980019ba5592e2cd`. |
| [Answers and passages](answers.md) | Reading copy of selected synthetic inputs, exact answer text and PDF passages. Field selection and Markdown formatting are editorial. |
| [Accounting](accounting.json) | All 35 new journal records, decoded and grouped with the native filenames and byte digests. Numbers 53–64 contain 12 intents, 11 completions, 11 acceptances and one unknown send. |
| [Console](../../../paper/final-evaluation-console.txt) | Full text, transcoded from UTF-16 to UTF-8 with LF line endings. Original SHA-256 `ca2d385d383721248b58dc6bf1c5e0abab6d2c80dfd5e5559793425ae1969a03`. |

**Reproduction.** A fresh Windows checkout and local CPython 3.12.10 x64 environment installed pypdf 7.1.0 and tzdata 2026.6. The documented launcher verified the pinned desktop asset cache. The ordinary app served its home page and health endpoint on port 8501, then shut down idle without a notice or PDF submission. The separate fixed evaluator completed on Vulkan0 (Radeon RX 6950 XT). Verified Qwen3-8B Q4_K_M with llama.cpp b12110, thinking disabled, seed 42 and temperature 0.2. The native report records the complete configuration and source-tree digest `b4589e5b9a5b182bd88a9ccd910d1a321d7f347facbf9bd0ca8067f62b2b8297`. It records the frozen manifest digest `756da84dea0c61ef31630036e0cc5bec8671391a236800d24fbb5148019b9ab2`.

From that checkout the recorded command was:

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m horingsklar.evaluate_product --live --backend vulkan --device Vulkan0 --out runs\current-product-evaluation\exam-candidate-final-live-01
~~~

Exit 0. The [original suite and two-notice repair](../20261127-results.md) retain their original denominators. The only changed verdict in the final suite was the original library notice, in agreement with the earlier repair. Four dependency faults and the output overrun were simulated. The cancellation dispatched once, preserved the unknown send state, returned the same job on duplicate action and verified cleanup. The final 0.625 s and initial 0.578 s are separate observations.

**Provenance and access.** The JSON reports above contain no editorial redactions. The reading copy selects fields; the journal index and console are derived in the ways stated above. The full byte originals remain under `runs/current-product-evaluation/exam-candidate-final-live-01`, the associated native runs, `task-state/prototype-development/policy-v2/` and `tmp/final-live-handoff/` on the desktop. The private handoff ZIP is separate from the repository copy. It retains the prospective note, setup records and machine-local paths. Its SHA-256 is `09880ae471636ca94ad7b266d87cae755e3db71712999724a947dcba8cad026e`. No real-plan records are needed for this synthetic comparison.
