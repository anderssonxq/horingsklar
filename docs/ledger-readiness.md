# Evidence retention inspection for a future model

This is a bounded code/fixture inspection, not a model run or a recall estimate on
real sources. The ledger and parser permission rules were **not redesigned**.
Reproduce with `.venv/Scripts/python.exe scripts/inspect_ledger.py`.

Observed in the current implementation and original synthetic examples:

- The normal ledger preserves three distinct dates: publication, response deadline
  and meeting, with exact spans and context. It also retains consultation and event
  audiences separately. It does not discard publication/event dates after finding
  the response deadline.
- The conflicting-deadlines example retains both deadline candidates (four date
  candidates total). The instruction-like example retains its extra date as
  `unassigned` (also four total), rather than dropping every uncued date.
- Date extraction is limited to the implemented date regex. Audience/reference/
  subject extraction is more strongly cue-gated. In the new **artificial** probe,
  “Vi ber kommuner i Innlandet om skriftlige merknader.” is not a consultation-audience
  candidate, although humans can cite that exact span through annotation. The event
  audience remains in the ledger. This demonstrates one coverage limitation, not a
  measured population-wide failure rate or a reason to broaden every candidate type.
- `resolve()` currently reconstructs `interpret()` and requires exact selection-set
  equality. The inspection's attempted date-role reassignment is rejected as
  `inconsistent_or_omitted_selection`. This is intentional Phase 1 conservatism.

Conclusion: useful competing **date candidates** survive for later interpretation,
but the current **decision permission contract** cannot accept model-chosen roles
that differ from the parser. A model restricted to the existing audience candidates
also could not recover the probe's omitted clause. Merely attaching a model would
not test the intended interpretation research question. This is a phase boundary,
not evidence that the Phase 1 baseline should now be weakened.

Before integration, the smallest useful implementation step is a separately
versioned model-decision contract with synthetic contract tests: distinguish parser
role suggestions from permitted evidence choices, keep date/reference value resolution
in code, and require explicit ambiguity handling. Use genuine annotations to decide
whether more neutral audience-span candidates are needed. Do not quietly change
the baseline or report model improvement from this inspection.

After that contract is accepted, a bounded local runtime smoke test still needs
verified model/runtime identity and licence, actual local files and hashes, measured
tokenizer/context budgets, timeout/stop handling and one retained real inference.
No weights, runtime integration, frozen test set or inference was added here.
