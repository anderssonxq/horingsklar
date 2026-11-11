# Independent annotation and discrepancy workflow

This tooling does not create human judgements. Genuine R1/R2 annotation and human
adjudication are **pending**. Completed records under `fixtures/annotations/` are
explicitly `ARTIFICIAL_DEVELOPMENT` software-test data authored by the agent, not
student annotations, independent gold, a frozen spike or final evaluation.

## 1. Create blank records, before opening predictions

From the repository root, use the project venv:

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -m horingsklar annotation-template fixtures/normal.json --clock '2026-11-05T12:00:00+01:00' --out annotations/normal
```

The destination must not exist. The command admits the packet but does **not**
build a ledger, run a parser/model, or load a prediction. It writes `R1.json` and
`R2.json` with exact source text/provenance, packet ID and canonical packet SHA-256,
source hashes, normalized reference clock, catalogue version/hash and static
category names. Every answer is `unannotated`, every value/note is null and every
evidence list is empty. Catalogue names are not source-specific suggestions.

Give R1 only `R1.json` and R2 only `R2.json`, with this format guide. Keep prediction
files and the other reviewer's work out of their independent annotation session.
Use a JSON editor; an optional UTF-8 BOM must not be added. Do not change the packet,
binding or catalogue in the records. Annotators should work on fresh admitted
material they have not already seen parser answers for. The familiar normal
development fixture is useful for learning the tooling, not a blinded human test.

`annotations/` is Git-ignored to avoid accidentally committing unfinished or real
records. Do not insert names, contact details or identifying free-text notes.
Use anonymous reviewer codes R1/R2. No actual prepared real excerpts are supplied.

## 2. Fill each field independently

The fields are `deadline` (date), `deadline_time`, `events`, `audience`,
`case_reference`, and `subject`. Each has `state`, `value`, `evidence`, `note`:

- `unannotated`: not yet answered; value/note null and evidence empty. Not complete.
- `not_stated`: genuinely absent from the source; value null and evidence empty.
- `ambiguous`: source is incomplete or ambiguous; value null, exact evidence and
  a nonempty explanation in `note`. A missing year must not be guessed.
- `supported`: a source-backed value, with exact source evidence. These are human
  judgements; format validation cannot prove their semantic truth.

Use `YYYY-MM-DD` for a supported deadline and `HH:MM` for an explicitly stated
supported time. If no time is stated, use `not_stated` and null, even when the date
is known. It is possible to label an ambiguous date and a supported time separately.

Each evidence object has exactly `source_id`, `start`, `end`, `quote`. Offsets are
zero-based Unicode code points with end excluded, matching the packet convention:
`quote == text[start:end]`. Inspect the source in the record, not the machine
ledger. Any exact source span may be supplied, including text for which no machine
candidate exists. No machine candidate ID is accepted or required.

For `audience`, a supported value is an object with `wording` (the exact full
consultation-audience passage) and `qualifications` (a list of exact strings within
that wording, or an empty list if none). Preserve exclusions, geographical bounds
and other qualifications. Do not substitute the event audience. The wording must
occur within the supplied source evidence.

For `case_reference`, use the stated reference string, present in the evidence.
For `subject`, use one project catalogue ID. The catalogue remains human-review
pending; use ambiguity rather than inventing an official classification.

For supported `events`, `value` is a nonempty list. Each event has exactly:

```json
{
  "role": "meeting",
  "date": null,
  "date_state": "ambiguous",
  "time": null,
  "time_state": "not_stated",
  "evidence": []
}
```

This is a shape illustration, not a valid completed answer: the human must supply
actual evidence. Roles are `meeting`, `site_visit`, `webinar`, `other` (explain other
in the field note). Date/time states may be `supported`, `not_stated`, `ambiguous`;
only supported subfields receive a value. Every event requires its own evidence.
The overall field's `evidence` may be empty because event evidence is nested.
Use overall `not_stated` with null value if there are no events. Do not use an empty
supported list to hide an unfinished answer. Explain uncertainty in the field note.

After independently completing every field, the human sets:

- `completion` to `complete`;
- `completed_on` to the actual annotation date;
- `independence_attestation` to `independent_without_predictions_or_other_record`,
  **only if true**. The program cannot establish independence or authorship.

Keep `record_kind: HUMAN` for genuine human records. Artificial tests use
`ARTIFICIAL_DEVELOPMENT` and `artificial_test_data`; those are never reported as
genuine human evaluation by the software.

## 3. Validate and inspect disagreements

```powershell
& $python -m horingsklar annotation-check annotations/normal/R1.json annotations/normal/R2.json --out annotations/normal-check
```

Incomplete records fail with exit 1 and a fixed code. Completed records must match
packet, reference clock, catalogue and record kind, with distinct R1/R2 identities.
The command preserves **byte-identical originals** in the new output directory and
writes `disagreements.json`. State, value, evidence and explanatory-note differences
are reported separately. Different valid spans or event ordering may be reported
even if values are equivalent: this is a review aid, not automatic consensus.

It also writes `adjudication-template.json`, with all substantive answers still
unset. The report remains `awaiting_human_adjudication` even if no differences exist.

## 4. Supply human adjudication

After both independent records are complete, review the source and both records
together. Copy the blank adjudication template to `adjudication.json`. A human must
enter every agreed field (including agreed absence/ambiguity), `rationale`, actual
`completed_on`, anonymous `adjudicator_code` R1 or R2, `completion: complete` and
`decision_attestation: human_adjudicated_after_source_review`. Preserve its binding
and original-file hashes. The adjudicator may choose a value present in neither
original if source review justifies it; the rationale should explain the correction.

```powershell
& $python -m horingsklar annotation-agree annotations/normal-check/R1.json annotations/normal-check/R2.json annotations/normal-check/adjudication.json --out annotations/normal-agreed
```

The command validates the supplied adjudication, never chooses its answers. It
preserves both originals and adjudication bytes and creates `agreement.json` bound
to all three hashes. Editing either original invalidates an earlier adjudication.
No agreement is produced from the blank template. Record completion attests what
the preparer supplied; software does not authenticate that a human actually did it.

## 5. Compare an existing saved prediction

```powershell
& $python -m horingsklar annotation-compare runs/PREDICTION_DIRECTORY annotations/normal-agreed --out annotations/normal-comparison
```

Use the actual saved run directory in place of `PREDICTION_DIRECTORY`.
Comparison revalidates the agreement's originals/adjudication, checks the saved
prediction artifact hashes, and requires matching packet identity/content, input
kind, clock and catalogue. **It never runs extraction or a model.** It reads existing
`result.json` assertions, including assertions in `needs_review` or `unclear` results.
A wrong asserted date/time/role/audience/reference/subject remains wrong regardless
of the overall warning. Field-level outputs distinguish correct values, wrong
assertions, missing information, abstention on supported values, appropriate
uncertainty, missed ambiguity, correct absence and unnecessary uncertainty.

Dates/times are compared exactly; audience wording/reference/category are exact
matches, not semantic similarity scores. Missing audience qualifications are also
listed. Events are compared as order-independent lists with role/date/time states.
Each row retains the compared values and a separate state-match flag. Semantic
equivalence, label truth, real user benefit and genuine annotation authorship are
not established. Reports have no automatic pass/fail research claim or consensus.

Unlike `verify`, comparison accepts historical engine fingerprints and reports the
original fingerprint without reinterpreting historical predictions. Byte integrity
is not a signature or a claim that the original extraction was mechanically valid.
Use the matching historical source version for full `verify`; never silently replace
old predictions with newly extracted ones. Comparison doesn't score publication dates,
calendar calculations, provenance or source relationships; Phase 1 verification
covers the mechanical fields. Annotation scope is the six fields above.

All commands use bounded reads, check the existing stop controls and refuse to
overwrite output directories. Their validation rejects malformed records and obvious
privacy patterns before writing. Manual nonpersonal-input preparation remains required.

## Development checks

```powershell
& $python -m unittest discover -s tests -v
& $python scripts/check_phase1.py
& $python scripts/check_annotations.py
& $python scripts/inspect_ledger.py
```

The annotation acceptance script tests blank HUMAN templates (left pending), rejected
unfinished records, artificial disagreement/adjudication/comparison, ambiguous dates,
evidence missed by the machine ledger, and a real saved checkpoint prediction.
It saves original command arguments, exit codes and logs in a new `runs/annotations-*`
directory. It uses only explicitly artificial completed annotation records.
