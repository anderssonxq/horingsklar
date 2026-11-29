# Offline PDF retrieval repair, 14 November 2026

Agent-prepared development checks, not human gold or model-answer accuracy.
Zero completion requests. Work on the second PC at C:\Users\brage\horingsklar.

The original saved width failure and route answer remain unchanged under local
`runs/pdf-questions/20261114T174551378212Z-f33cc145` and
`20261114T174849070404Z-a0aff691`. The exact 12-page excerpt and admitted copy
share SHA-256 `0f25a691577e2a8b421ad72f03ae169ec56fdd7d0d6b2e3bd2b0b4591a549706`.
No document, private review record or answer key is added to Git or model input.

## Comparison and decision

Fixed questions: original planned width, existing width, original walking/cycling,
detour/speed qualification, bus stops, crossing approval, travel-time minutes,
and project cost. Complete ranked IDs, scores, page mappings and selection flags
are in `evidence/pdf-retrieval-width/comparison.json` (no source quotations).

The frozen baseline in `scripts/check_pdf_retrieval.py` reproduces the original
saved retrieval exactly for BOTH saved questions. Its real-document assertions
are development regressions, never production document-specific lookup rules.

| Candidate | Planned-width passage rank | Existing-width control rank | Decision |
|---|---:|---:|---|
| Original BM25 | 7 (excluded) | 1 | Preserved baseline |
| vegbredde → bredde | 2 | 1 | Helps recall, existing conditions still first |
| Same matching + existing-heading weight | 1 | 1 | Selected |

A preliminary broad planning-word alias was rejected: it promoted the right
chunk partly through unrelated planned bus stops in the same chunk. It was not
implemented. No synonym for a numeric answer, place, page or question is used.

The selected change maps only the explicit compound `vegbredde` to `bredde` in
query and passage terms. It softly multiplies scores by 0.8 when the question
explicitly says planlagt/planlagte/foreslått/foreslåtte and the passage has a
standalone `Eksisterende situasjon` heading. Questions also naming existing
conditions and passages also containing a `Virkninger av ...` heading are exempt.
The factor is a deliberately small development heuristic, not independently
calibrated. It neither excludes passages nor establishes their temporal meaning.

Terms are computed from the original quote at retrieval time; previously loaded
documents receive identical matching without rewriting saved indexes. Raw source,
offsets, IDs, chunk boundaries, original retrieval_text and page mappings stay
unchanged. New returned rows record raw bm25_score, adjusted retrieval_score,
condition_weight and retrieval_method. The six-passage / 7000-character policy,
Qwen/runtime, prompts and model settings are unchanged.

## Controls and limitations

- Planned width: original/excerpt 4/1, rank 7 → 1; score 2.995175 → 4.728633.
- Existing width: original/excerpt 22/10 stays rank 1, score 6.448556 → 5.910415.
- Walking/cycling: original/excerpt 34/12 stays rank 1 (13.406262); all rankings
  unchanged. Later view/snow-comfort context still falls outside the selected six.
- Bus stops: excerpt 1 stays first (9.059566), entire ranking unchanged.
- Crossing approval: excerpt 6 stays first (15.841674), entire ranking unchanged.
- Detour/speed: excerpt 5 stays first (11.205308), entire ranking unchanged;
  the speed caveat on excerpt 11 still is not selected. This is unresolved.
- Unsupported travel-time minutes and project cost: entire rankings unchanged.
  They still retrieve generic overlapping context, not supporting numerical
  answers. Retrieval is not an answerability check; no invented supporting text
  or generated answer is produced. Synthetic disjoint cost terms return no rows.

Eight synthetic tests cover different width values without place names, explicit
and ambiguous condition questions, mixed headings, unchanged stored data, old
indexes, exact quote binding, limits, unsupported terms and deterministic ties.
The explicit existing-width control remains first; colloquial `dagens` is only
checked for retaining existing evidence, not universal first-place ranking.
The narrow alias does not cover arbitrary compounds, inflections or veibredde.
Headingless, split or mixed passages remain difficult. No general semantic
existing/proposed classifier or better model-answer accuracy is claimed.

Reproduce locally (requires the original ignored saved document):

```powershell
& .\.venv\Scripts\python.exe -B -X utf8 scripts/check_pdf_retrieval.py --document runs/pdf-documents/pdf_0f25a691577e2a8b421ad72f03ae169e/5d653795866f4303bb24fa6d8f93035c/document.json --out tmp/new-retrieval-comparison.json
& .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_pdf_retrieval.py -v
& .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -v
& .\.venv\Scripts\python.exe -B -X utf8 delivery/claude/run_demo.py
```

Validation: eight new retrieval tests, 15 existing PDF tests, all 241 Python tests
and the documented demo pass. Original pre-task run/PDF/journal fingerprints
were compared after execution. A separately authorized, one-shot model retest is
justified to check whether the now-available passage produces a correct answer;
no such retest was performed here. Restart an already running app to load code.
