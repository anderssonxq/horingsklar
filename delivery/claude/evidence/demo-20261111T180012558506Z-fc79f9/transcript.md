# Høringsklar demonstration (synthetic development material)

HEAD `d0b748becb9fa1cbd3e51ef398d5156de54e6026` · engine `a54d528d2561732c…` · Python 3.13.9 · reference clock `2026-11-05T12:00:00+01:00` · model calls: 0

## 1. Consultation notice -> Norwegian review draft

Input `fixtures/normal.json` (one synthetic source, hash-declared):
```text
SYNTHETIC – originalt utviklingseksempel, ikke en virkelig høring.
Høring om bibliotekplan i Innlandet
Publisert: 2. november 2026.
Saksnummer: 2026/123.
Høringsfrist: 20. november 2026 kl. 14.00.
Folkemøte: 10. november 2026 kl. 18.00.
Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.
Folkemøtet er åpent for alle interesserte.
```
$ python -m horingsklar run fixtures/normal.json --clock 2026-11-05T12:00:00+01:00 --out delivery/claude/runs/demo-20261111T180012558506Z-fc79f9/out
exit 0: {"directory": "C:\\Users\\aleks\\horingsklar-assignment-audit\\horingsklar-demo-pack\\source\\delivery\\claude\\runs\\demo-20261111T180012558506Z-fc79f9\\out\\20261111T180012771855Z-68b5b268", "status": "ready_for_review", "failure_code": null}

Draft card (excerpt; full card with exact source passages in card.md):
```markdown
# Høringsklar – utkast til kontroll

**SYNTHETIC – originalt syntetisk utviklingsmateriale, ikke en virkelig høring.**

**Status:** `ready_for_review`. Må kontrolleres av et menneske før bruk.
Ingen automatisk publisering eller innsending. Ingen vurdering av juridisk rett til å svare.

## Svarfrist

2026-11-20 kl. 14:00
[ev-eb786d80a21d13e83a6ab236](#ev-eb786d80a21d13e83a6ab236)

Kalenderstatus: Fristtidspunktet ligger frem i tid
Kalenderdager fra referansedato til fristdato: 15.

## Møter og andre hendelser

- Møte: 2026-11-10 kl. 18:00. Oppgitt [ev-717de81d036e40e971e10f29](#ev-717de81d036e40e971e10f29)

## Eksplisitt målgruppe for høringen

Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag\.
[ev-c197578d93e2fd5676d58bd3](#ev-c197578d93e2fd5676d58bd3)

Deltakere på arrangementet (ikke brukt som målgruppe for høringen):
- Folkemøtet er åpent for alle interesserte\. [ev-c0e3466a33422681df47f02f](#ev-c0e3466a33422681df47f02f)

## Saksreferanse og emne

Saksreferanse: 2026/123 [ev-cb1a44a014ed34ecb19b73d0](#ev-cb1a44a014ed34ecb19b73d0)
Emne: Kultur og bibliotek [ev-1f7727a92403d5ba0d6bdfee](#ev-1f7727a92403d5ba0d6bdfee)
Prosjektdefinert utviklingskatalog; menneskelig kataloggjennomgang gjenstår.

## Andre datoer og kilderelasjon

- Publisering: 2026-11-02 (klokkeslett ikke oppgitt). [ev-6ee4ea7c611c7e2a785fc35b](#ev-6ee4ea7c611c7e2a785fc35b)
Kilderelasjon: én kilde (`single_source`).

## Mangler og usikkerhet

Ingen manglende kjernefelt identifisert av denne parseren.

Automatisk kontroll bekrefter mekanisk samsvar, ikke at enhver språklig tolkning er riktig.
Nytte, tidsbesparelse og modellfordel er ikke dokumentert.
```

Evidence link check: deadline 2026-11-20 14:00 -> ev-eb786d80a21d13e83a6ab236 = source[168:195] = "20. november 2026 kl. 14.00" (context "Høringsfrist: 20. november 2026 kl. 14.00.").
Code owned: spans, date/time parsing, Europe/Oslo calendar, roles, rendering. Human review owned: whether the draft is right and may be used; the subject catalogue; any real excerpt's rights/privacy. No model was involved in this card.

## 2. Saved run is re-checked (re-admit, rebuild ledger, recompute result and card)

$ python -m horingsklar verify delivery/claude/runs/demo-20261111T180012558506Z-fc79f9/out/20261111T180012771855Z-68b5b268
exit 0: {"verified": true, "status": "ready_for_review", "model_calls": 0, "semantic_correctness_proven": false}
verified=true means mechanical reproduction, not semantic proof (semantic_correctness_proven=False).

## 3. Uncertainty: deadline '20. november' with no year

$ python -m horingsklar run fixtures/missing_year.json --clock 2026-11-05T12:00:00+01:00 --out delivery/claude/runs/demo-20261111T180012558506Z-fc79f9/out
exit 0: {"directory": "C:\\Users\\aleks\\horingsklar-assignment-audit\\horingsklar-demo-pack\\source\\delivery\\claude\\runs\\demo-20261111T180012558506Z-fc79f9\\out\\20261111T180013004652Z-81e6e329", "status": "needs_review", "failure_code": null}
Svarfrist section of the draft:
```markdown
Uklart
[ev-933a3a4547031f22970ad569](#ev-933a3a4547031f22970ad569)

Kalenderstatus: Ukjent
```
Mangler og usikkerhet:
```markdown
- `deadline:unclear`
- `deadline: missing_year`

Automatisk kontroll bekrefter mekanisk samsvar, ikke at enhver språklig tolkning er riktig.
Nytte, tidsbesparelse og modellfordel er ikke dokumentert.
```
The year is not guessed (no 2026-11-20 in the deadline); a human must resolve it.

## 4. Rejection: 'real excerpt' whose human privacy/rights review is pending

$ python -m horingsklar run fixtures/real_review_pending.json --clock 2026-11-05T12:00:00+01:00 --out delivery/claude/runs/demo-20261111T180012558506Z-fc79f9/out
exit 2: {"directory": "C:\\Users\\aleks\\horingsklar-assignment-audit\\horingsklar-demo-pack\\source\\delivery\\claude\\runs\\demo-20261111T180012558506Z-fc79f9\\out\\20261111T180013115168Z-42e0efd0", "status": "rejected", "failure_code": "human_review_incomplete"}
Saved for the rejected run: failure.json, manifest.json, metadata.json (fixed failure code + metadata only; the rejected text is not copied).

## 5. Checking boundary: edit the draft's deadline in a COPY and recompute its hash

card.md: 2026-11-20 -> 2026-11-19; manifest.json digest updated so a hash-only check would pass.
$ python -m horingsklar verify delivery/claude/runs/demo-20261111T180012558506Z-fc79f9/tampered-copy
exit 1: {"verified": false, "code": "rendering_recomputation_mismatch"}
Caught by recomputation: the card is re-rendered from the re-admitted packet and compared byte for byte.

## 6. Model work so far: preserved historical evidence (read only)

Task001 (one real local Qwen request, synthetic input): status `unsuccessful_attempt`, verdict `unexpected_prompt_cache_reuse`, prompt 3992 tokens, generation 297 tokens, 17.1s. Budget consumed.
Task002 OFFLINE reassessment: corrected runtime contract `accepted`; unchanged proposal `rejected` with `v2_temporal_coverage` (duplicated IDs: ['ev-130cdba39938a5439d6e948b'], missing IDs: ['ev-e838aa81160ef1ba7d2f85b6']).
Reassessment manifest hashes intact: True. accepted_prediction_created=False, new_model_calls=0.
So the model path has produced no accepted card yet. The evaluation case C14 feeds a SYNTHETIC proposal with the same temporal shape to show the validator refuses it; that is not a model generation.

All demo artifacts: `delivery/claude/runs/demo-20261111T180012558506Z-fc79f9`
