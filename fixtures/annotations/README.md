# Artificial annotation fixtures only

Every completed annotation/adjudication in these directories is
`ARTIFICIAL_DEVELOPMENT`, authored by the coding assistant for software checks.
These are not genuine student records, independent human labels, agreed research
gold, a frozen spike or a final evaluation. R1/R2 are simulated reviewer slots here.

- `normal`: deliberate artificial disagreement: R2 assigns the meeting date to the
  response-deadline field. The artificial adjudication selects the explicit deadline.
- `missing_year`: agreed artificial ambiguity in the date, with time not stated.
- `missed_audience`: an original synthetic variation with an explicit audience
  sentence outside the current regex cues. Human-style evidence uses source offsets,
  not machine IDs. This shows annotation need not be limited by candidate recall.

`scripts/make_annotation_fixtures.py` reproduces these fixtures from explicit test
values and exact source text without invoking the parser, ledger or any model.
Do not copy their completion/attestation values into genuine human records.
