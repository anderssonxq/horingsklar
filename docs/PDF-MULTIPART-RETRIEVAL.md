# KIUA-2003 development evidence: explicit-clause PDF coverage

14 November 2026, second Windows PC. Agent-prepared development controls,
not independent human gold or model-answer accuracy. Zero new completions.

## Baseline and scope

Baseline checkout: `f674bf77c8dc62431fc34b046ce27f9cd1b28e5f`, using the existing
width alias and existing-heading weighting. Original BM25 scoring is unchanged.
The baseline comparison independently reproduces that implementation from the
frozen scoring formula in `scripts/check_pdf_retrieval.py`. Its old comparison
continues to use `retrieve_single` explicitly as the historical width-repair
candidate, rather than silently redefining old comparisons as clause retrieval.
Its saved-run checks now distinguish original BM25 from width-repaired records
by their stored method, so later retests are not mistaken for old baseline runs.

The exact saved user-run failure is
`runs/pdf-questions/20261114T183518099793Z-09493fe6`.
Source diagnosis remains under ignored `tmp/pdf-speed-diagnosis-20261114/`.
The twelve-page document SHA-256 is
`0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706`.
Full source context and original model input remain local, not copied into Git.
Three saved width-repaired retrievals reproduce exactly, including crossing and
speed cases. No original run, source PDF, provisional key or journal is rewritten.

## Candidates and selection

Detect only a question beginning with an interrogative/polar question word,
ending in `?`, and containing comma + `og` + an explicit new interrogative
(`hva`, `hvilken`, `hvilket`, `hvilke`, `hvordan`, `hvorfor`, `hvor`, `når`).
Accept two or three clauses with at least two remaining retrieval terms each.
Leave quotations, parentheses, explicit negations, conditions and alternatives
whole. Ordinary conjunctions in descriptions are never delimiters. Original
clause text is retained; no rewriting, answer expansion or source keywords.
This deliberately misses many real multi-part questions rather than attempting
general Norwegian parsing.

Candidate A reserves one top result per clause, preserving the global best and
filling from baseline. It FAILS the speed case: the second clause still ranks a
generic project summary first and the actual speed passage second.

Selected candidate B reserves up to TWO top results per clause for two clauses,
or one per clause for three clauses, after preserving the global best. It then
fills from the unchanged whole-question ranking. Deduplicate by passage ID and
share the original maximum six passages / 7000 source characters across all
clauses. Selection is deterministic. If all selected IDs/order are unchanged,
return the original rows/metadata exactly. Otherwise record the clause rank,
clause score and baseline rank for promoted rows and version the row method as
`BM25/explicit-clause-coverage-v1`. Original BM25 and adjusted whole-query scores
remain distinguishable from clause scores; no scores are falsely relabelled as
improved global ranks. The model prompt still receives the original question
and selected literal quotations, with its existing schema/settings unchanged.

## Confirmed case: both needs, not just one relevant hit

Question: "Hvorfor ble kort omlegging valgt, og hvilket forbehold gir planen om
trafikantenes fartsnivå etter utbedringen?"

| Evidence | Baseline global rank / score | Clause rank / score | Final selection position |
|---|---|---|---:|
| Choice rationale, excerpt 5 / original 17 | 1 / 11.205308 | First clause 1 / 9.465752 | 1 |
| Speed qualification, excerpt 11 / original 23 | 8 / 2.744441 (excluded) | Second clause 2 / 2.744441 | 4 |

The global ranking itself is not changed. Final model-context order is:

| Position | Excerpt / original | Passage ID | Coverage |
|---:|---|---|---|
| 1 | 5 / 17 | `p5_c6e31008c1b5d983013d` | Direct choice reasons, seven homes' noise benefit, farmland/farmyard harm, rejected alternatives |
| 2 | 1 / 4 | `p1_bc29d977dd540512263b` | Overall project summary |
| 3 | 7 / 19 | `p7_a92034135ef797003759` | Specific climate trade-off of including short realignment |
| 4 | 11 / 23 | `p11_f7b3c460c339b606df77` | Speed-limit-compliance assumption, risk of higher speeds, cameras/section-control scope |
| 5 | 10 / 22 | `p10_71af9fd02546cde6cc34` | General traffic-safety assessment |
| 6 | 3 / 8 | `p3_c3575cc2d84a4724ae52` | Earlier planning concept comparison |

Five of six baseline passages are retained. The dropped baseline sixth passage
is `p7_aec30a7c7baab5151c03`, the general climate introduction. Specific climate
trade-off evidence remains. Total context changes from 5819 to 5875 characters.
Source-span checks verify the complete rationale/land trade-off at excerpt 5
[431,679), and the complete speed assumption/risk/enforcement-scope text at
excerpt 11 [202,776), rather than treating any page-11 hit as sufficient.
All selected quote/page/offset bindings pass.

These are passages selected for a FUTURE model input. No new input was sent.
Existing token fitting may still trim tail passages if the full prompt exceeds
its token budget; that was not measured by loading the runtime in this task.

## Fixed controls and residual issues

- Planned width: unchanged context, correct planned width first (excerpt 1).
- Existing width: unchanged context, existing width first (excerpt 10).
- Walking/cycling: unchanged context; continuity, raised path, separation and
  closer-road text remain in excerpt 12. Later view/snow-comfort text still is
  not selected. No new claim of full route-answer completeness.
- Bus stops: unchanged context; existing/replacement counts remain together in
  excerpt 1. The clauses share the best source, without duplicate passage IDs.
- Crossing approval: unchanged context; exemption requirement and pending status
  at hearing time remain in excerpt 6. Original successful answer is preserved.
- Unsupported travel-time savings and project cost: unchanged generic context;
  no new supporting number or answer is fabricated. Retrieval is not an
  answerability detector. A synthetic unsupported clause contributes no invented
  passage and a wholly disjoint query returns no rows.
- Additional synthetic library and museum cases put the two facts on pages 1
  and 9. Both retain both facts/conditions with the candidate. Baseline ALREADY
  covers both, so these demonstrate non-regression, not additional repairs.
- Single requests, ordinary `og`, quotes, parentheses, negation, conditions and
  alternatives have explicit no-split controls. Three-clause order, shared
  character budget, ID deduplication, immutable inputs and tie determinism pass.

The two-result quota is a small development heuristic, not an independently
optimized parameter. Unsupported or ambiguous clauses can retrieve generic
context. Evidence in third-or-lower clause ranks may still be missed. Subject
references are not resolved; mixed conditions and quoted questions deliberately
fall back to baseline. With three clauses, only one candidate per clause is
reserved. No universal coverage guarantee, semantic validation, improved model
accuracy or benchmark significance is claimed.

## Verification and reproduction

Eight new tests; 37 focused PDF tests; all 255 Python tests; documented demo pass.
Full comparison, ranks and selection changes:
`evidence/pdf-multipart/comparison.json`. Validation/preservation summary:
`evidence/pdf-multipart/validation.json`. Original local execution logs are under
ignored `tmp/multipart-*`. All 136 pre-task run/PDF/key/journal files were checked
unchanged. Original model attempts/results remain evidence, not retries.

```powershell
& .\.venv\Scripts\python.exe -B -X utf8 scripts/check_pdf_multipart.py --document runs/pdf-documents/pdf_0f25a691577e2a8b421ad72f03ae169e/5d653795866f4303bb24fa6d8f93035c/document.json --out tmp/new-multipart-comparison.json
& .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p 'test_pdf*.py' -v
& .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -B -X utf8 delivery/claude/run_demo.py
```

At the original offline-repair checkpoint no app restart or retest had been
performed. That historical stopping condition was subsequently completed.

## Completed user-operated retest

After repair/checkpoint `f750954141505a34402296b9e7c2f4faf9c5d29d`, the user ran
`20261114T192918446489Z-37fb4925` once: 153.686 seconds total, 137.090 seconds
generation, **laptop CPU**, one completion. The received handoff was verified
at that exact Git checkpoint; the PDF request record itself has no Git-SHA field.
The saved request contains the rationale at context position 1 and the speed
passage at position 4. Raw response content equals the retained payload; its
points equal the saved original/final answer. The answer contains both requested
parts, citing excerpt 5 / original 17 (also summary 1 / 4) and excerpt 11 /
original 23. Quotes match the original retained document hash and page spans.

The earlier `20261114T183518099793Z-09493fe6` request lacks the speed passage and
its answer omits that qualification. Both originals remain unchanged. No new
generation or rerun of the experiments was performed during demonstration
readiness. This observed success establishes coverage/use for this development
case, not general accuracy. The brief rationale still does not state the
farmland disadvantage present in its quote. See [DEMO-GUIDE.md](DEMO-GUIDE.md)
for clearly labelled saved comparisons and the outstanding live GPU rehearsal.
