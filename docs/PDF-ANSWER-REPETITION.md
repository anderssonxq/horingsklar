# KIUA-2003 evidence: retrieval recovery and repeated PDF answer points

14 November 2026. Agent-prepared audit of preserved local observations; not
independent human evaluation or a general model-accuracy result. No new completion
was sent during this diagnosis, repair or replay.

## Original observations and provenance

Document: the same twelve-page selected excerpt, SHA-256
`0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706`.
Original PDFs, review records, source text, raw responses, payloads and journals
remain local and are not replaced by this report. Machine-readable artifact hashes,
retrieved and cited IDs, original/excerpt page references and replay counts are
in `evidence/pdf-answer-repetition/audit.json`. Full offline before/after JSON and
HTML are under ignored `tmp/pdf-dedup-replay/`, separate from original runs.

| Observation | Original local run | What was observed |
|---|---|---|
| Width failure | `20261114T174551378212Z-f33cc145` | Existing width 5.5–7 m used; correct planned-width chunk excluded at rank 7 |
| Walking/cycling control | `20261114T174849070404Z-a0aff691` | Three distinct supported route points, unchanged by deduplication |
| User-operated width retest | `20261114T182045040319Z-31fe414e` | Planned 7.5 m correctly present and cited, but repeated answer points |

The failure and retest use the same exact question. The retest's saved retrieval
has `BM25/width-alias/existing-heading-0.8-v1` metadata and reproduces exactly
with the updated checkout. The recorded app startup ownership receipt names
commit `128ee23a377d155d76efe8cc356a4702153c4a44`. This corroborates the updated
retrieval path; there is no signed per-request source-code attestation.
The planned-width passage moves from rank 7/excluded to rank 1, ID
`p1_bc29d977dd540512263b`, excerpt page 1 / original physical page 4.
Saved messages confirm it was actually supplied, and the result cites it.

Both width runs record one completion, using the unchanged local model/runtime.
Original failure: 2773 prompt tokens, 140.026s total. Retest: 2695 prompt tokens,
117.928s total. These are individual observed runs, not a controlled latency
benchmark. The failure's topic mismatch and the retest's correct width are
source-based agent observations, not automatic semantic-validation outcomes.

## Where repetition originates

The retest raw response's `content` decodes to the same three points as the saved
payload and result, in order:

1. “økt bredde til 7,5 m”
2. “utbedring av vegens kurvatur og økt bredde til 7,5 m”
3. “økt bredde til 7,5 m”

All three cite the same passage. The model generated the exact duplicate and the
overlapping longer fragment. The structured-output contract permits three points
and does not require unique text. Original `resolve()` validated shape, privacy
patterns and citation identity/spans without altering or duplicating the points.
It correctly bound one distinct source citation. `web/pdf.js` renders one answer
paragraph per point and one source section per distinct citation. Thus the UI
faithfully displayed repetition already present in generation; citation handling
did not create it. Structural acceptance was not proof of concise, relevant or
semantically correct prose.

## Minimal repair and offline after-state

`resolve()` now validates ALL original points and citations first, then merges
only points whose text is equal after NFC Unicode composition and whitespace
normalization. It retains the first wording and the ordered union of evidence
IDs, with no loss of source citations. It does not lowercase, strip punctuation,
change numbers, remove substrings or judge paraphrase equivalence. A merged
derived point can retain more than three citations if separate original points
contributed them; the model-input/output schema itself is unchanged.

New results retain `original_points` and versioned `point_normalization`, including
zero-based removed/retained original indices. Raw responses and parsed payloads
remain unchanged. No old saved result is migrated or silently re-rendered through
the new resolver; old three-point results continue to display their original data.

On a NEW offline replay, the retest becomes TWO points: the short width fragment
and the longer curvature-plus-width fragment. Original index 2 merges into index
0. The longer point contains additional information and is deliberately retained.
The original failure's two points and route answer's three points remain intact.
All original citation bindings are identical before/after.

The current `renderAnswer()` function was executed on before/after results in a
small offline DOM double: retest paragraphs 3 → 2, source sections 1 → 1; original
failure 2 → 2, route answer 3 → 3. The harness serializes the resulting HTML and
checks exact paragraph text. This is renderer execution, not a live-browser
screenshot, visual accessibility test or new inference. UI code is unchanged.

## Verification and limitations

Six new synthetic Python tests cover duplicate texts with different citations,
Unicode/whitespace variants, retained original data, input immutability, empty
answers, malformed duplicate citations, distinct facts, substring overlaps,
conditions, negations, numbers, punctuation and case-sensitive labels. Focused
PDF tests: 29 passed. Full Python regression: 247 passed. Documented demo passed.
All 97 pre-task run/PDF/journal files matched their original SHA-256 fingerprints.

Reproduce the saved replay without admission, application startup or model calls:

```powershell
& .\.venv\Scripts\python.exe -B -X utf8 scripts/check_pdf_answer_replay.py --out tmp/new-pdf-answer-replay
& .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p 'test_pdf*.py' -v
& .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -v
```

The renderer harness uses the already available Node runtime, without packages.
The real runs are ignored local prerequisites; synthetic tests do not depend on
them. Exact duplicates are reduced; semantic overlap, fragments, verbosity,
omitted qualifications and wrong answers remain possible. Removing contained
phrases or rewriting the answer would risk losing facts or changing scope, so
neither is done. No prompt, retrieval, Qwen, llama.cpp or model-setting change.

Suggested next trial, only on separate user authorization: restart the app and
ask a question requiring two genuinely distinct supported facts or a condition.
Inspect both facts and their quotations, rather than repeating this width question
to seek a nicer answer. A fresh model request is not needed to verify deterministic
exact-duplicate removal.
