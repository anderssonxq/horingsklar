# Høringsklar — fra høringslenke til oversikt

Lim inn lenken til en offisiell høring. Få en kort norsk omtale, svarfrist,
opplysninger om innspill og møter, og kildepassasjer du kan kontrollere.
Alle resultater er utkast som må gjennomgås før bruk.

## Exam submission

For the submitted version, open the [fixed exam tag](https://github.com/anderssonxq/projectinwork/tree/exam) or extract its complete source ZIP. During private author review the relative links below work in this integrated checkout. The tag is reserved for the approved revision.

- [Read the paper (PDF)](paper/horingsklar-exam-draft.pdf) or [download its complete Overleaf source](paper/horingsklar-overleaf.zip).
- [Install and start the Windows application](docs/SETUP.md). Choose **Prøv et eksempel** to use a supplied notice.
- [Run the fixed product evaluation](docs/CURRENT-PRODUCT-EVALUATION.md). The default run uses synthetic inputs and sends zero model requests.
- [Inspect the executed checks](paper/CANDIDATE-CHECKS.md) and [download their verification supplement](evidence/exam-verification/candidate-checks.zip).
- [Find public inputs and request the course-only evidence](docs/EXAM-EVIDENCE.md).

## Normal oppstart

Pakk ut hele eksamensversjonen i en skrivbar mappe. Du trenger Windows x64,
PowerShell 5.1+ og en tilgjengelig CPython 3.11–3.14 x64 med pip/venv.
Codex, Git, en kopiert `.venv` og gamle kjøringer er ikke nødvendige.

Fra vanlig ledetekst (CMD), eller ved dobbeltklikk:

```bat
start-horingsklar.cmd
```

Fra PowerShell i prosjektmappen:

```powershell
.\start-horingsklar.cmd
```

Åpne den utskrevne adressen, normalt `http://127.0.0.1:8501`, manuelt. Oppsettet
lager miljøet, installerer avhengigheter og laster ned/verifiserer de pinnede
Qwen3-/llama.cpp-filene ved behov. Modellen alene er 5.03 GB; beregn minst 6.1 GB
ledig før første oppsett. Senere start gjenbruker friske filer. Ingen analyse
eller nettleser starter automatisk. Bruk `--backend cpu` for eksplisitt CPU eller
`--backend vulkan --device Vulkan0` for en enumerert GPU. Se
[oppsett, feilretting og verifisert cache](docs/SETUP.md).
**Aktuell produktprøve:** [fast syntetisk testsett og kommandoer](docs/CURRENT-PRODUCT-EVALUATION.md),
[faktiske resultater og begrensninger](evaluation/results/20261127-results.md).
Standardkommandoen sender ingen fullføringer; `--live` må velges eksplisitt.

For demonstrasjon: [operatørguide og lagrede reserveeksempler](docs/DEMO-GUIDE.md).
`python -m horingsklar.saved_demo --port 59003` åpner en separat, skrivebeskyttet
lokal visning av utvalgte tidligere svar. Alle er merket som lagret resultat;
visning sender ingen modellforespørsel eller kildehenting. Universitetets krav
om en live arbeidsflyt må demonstreres separat.

**Spør ett PDF-dokument** ligger under høringsoversikten. Velg **Prøv syntetisk
PDF**, skriv under **Hva vil du finne ut?**, og velg **Spør valgt PDF** én gang.
Svaret har eksakte støttesitater og lenker merket **PDF-side N** (fysiske sider;
trykte sidemerker vises separat). Høringsoversiktens felter endres ikke av svaret.

For egen fil: åpne **Velg en lokal PDF og gjennomgå den**, velg originalfilen og
trykk **Klargjør PDF for gjennomgang**. Appen lager lokalt en kopi med nøytrale
dokumentmetadata når det trengs. Åpne **nøyaktig PDF som skal brukes**, gjennomgå
hele filen, inkludert bilder, for persondata, bruksrett og avgrensning, og velg
**Bekreft og bruk denne PDF-en**. Ingen ekstern metadataredigering er nødvendig
for støttede filer. Dette er ikke full anonymisering eller personvernklarering.
Utdrag kan beskrives og kobles til opprinnelige PDF-sider. Ingen
bekreftelse settes automatisk. Maks. 20 000 000 byte / 200 sider og 1 000 000
teksttegn totalt; klargjøring og uthenting har samlet grense på 60 sekunder. En side kan ha høyst
60 000 teksttegn, med beholdt kompleksitetsgrense for PDF-strømmer. Ingen OCR, kart- eller
tabellresonnering. PDF-er hentes ikke fra nettet. Innlasting, gjenoppfrisking,
sideåpning og JSON-nedlasting bruker ingen fullføring; ett spørsmål bruker høyst én.
Startkommandoen installerer `requirements.txt` i prosjektets virtuelle miljø.
Sidens tekst åpnes ved behov, og feilmeldinger forklarer hvilken grense som er
nådd. [Større PDF-er og kontrollert syntetisk verifikasjon](docs/LARGER-PDF.md).

1. Lim inn en høringslenke fra **innlandetfylke.no** og velg **Hent høring**.
2. Se over den store, redigerbare forhåndsvisningen, eventuelt i full bredde. Tittel, utgiver, faktisk
   kildeadresse og hentetid fylles inn automatisk. Fjern eventuelle
   identifiserende personopplysninger.
3. Velg **Bekreft og lag oversikt** én gang. Handlingen bekrefter
   gjennomgangen av akkurat denne tekstversjonen. Les omtalen, fristen og de
   nummererte kildebeleggene. Last ned Markdown, JSON eller en kalenderfil (.ics).

**Prøv et eksempel** åpner de eksisterende syntetiske eksemplene uten å starte
analyse. Etter en ferdig analyse blir inputfeltet kompakt: **Endre** åpner det
igjen, mens **Ny høring** starter med blankt URL-felt. Manglende opplysninger og
sitater som ikke kan brukes som aktuelle forespørsler/tilbud forklares separat.

Støttet eksempel: [fv. 33 Skreia–Bilitt](https://innlandetfylke.no/politikk/horinger/horing-fv-33-skreia-bilitt-i-ostre-toten-kommune.82893.aspx).

**Oversikten gjelder kunngjøringssiden. Vedlegg er ikke analysert.** Appen følger
ikke artikkellenker eller laster ned vedlegg. Støtten gjelder offentlige HTML-
kunngjøringer under `/politikk/horinger/`; kildepolitikken står i
[config/official-sources.json](config/official-sources.json). Andre verter,
PDF, private mål og uegnede eller for store sider avvises uten automatisk kutting.
URL-parametere beholdes; TLS-verifisering er på.

**Lim inn tekst i stedet / prøv et eksempel** er sekundære valg. Den gamle
manuelle realutdragsruten beholder sine faktiske dokumentasjonskrav; normale
URL-brukere skal ikke fylle ut fem attestasjoner eller R1/R2-koder. Maskinell
henting og den konkrete personvernbekreftelsen lagres med egne, sannferdige
proveniensfelt. En slik bekreftelse er ingen rettighets- eller fasitgjennomgang.

Oppdatering av samme nettleserfane gjenoppretter forhåndsvisning, løpende analyse
eller lagret kort uten ny modellforespørsel. Endringer fjerner gammel oversikt
og ugyldiggjør personvernbekreftelsen. Nettleseren lagrer bare en tilfeldig nøkkel
og revisjon; teksten ligger i appminnet. En omstart av appen avslutter denne
øktgjenopprettingen. Lagrede analyser forblir lokale og ignoreres av Git.

Analysen bruker nå to korte, sekvensielle lokale forespørsler: først fakta og
relevante kildepassasjer, deretter en norsk omtale fra bare de valgte passasjene.
Kode legger ved det faktiske kildegrunnlaget. Hvis omtalen svikter, beholdes
gyldige fakta med et tydelig merket kildeutdrag. Ingen automatisk ny forespørsel.

Fv. 33 ble hentet på **0.422s** og analysert på **44.266s**, inkludert oppstart.
Omtalen beskriver vegbredde, kurvatur, grøfter og sideterreng med kildegrunnlag.
Et annet, tydelig syntetisk bibliotekeksempel tok **10.500s**. Frist, møter,
saksreferanse, innspill og svarinstruksjoner ble kontrollert mot tekstene.
Generelle innspill til planforslaget krever ingen egen spørsmålsliste. Individuelle
samtaler vises adskilt fra offentlige møter; andre begrensninger ligger i detaljer.
Gjentakelser av samme faktum har ett hovedbelegg og flere forekomster som kan åpnes.
En ren gjentakelse av den validerte fristen i omtalen utelates som redigering,
med original modelltekst og redigeringsgrunn bevart i JSON. Det er ingen kildefeil.

Brukerens instruksjon 14. november fjernet levetidskvoten for produktutvikling.
[Gjeldende policy](config/product-development-policy.json) og append-only sporing
bevarer den gamle kvoteheaderen og alle 20 forsøk. Historiske eksperimentgrenser
er uendret. Se [aktuell status](docs/STATUS.md). Ingen gamle resultater er omskrevet.

Omtale med kilde-ID er ikke bevist sann. Modellen kan avstå fra å hente ut
spørsmål; da vises en ærlig henvisning til kunngjøringen. Fraværende år, tid og
målgruppe skal forbli ukjent. Ingen automatisk baseline erstatter modellfeil.
Kortet prioriterer svarfrist og neste kommende hendelse. Norske datoer suppleres
med relative dager beregnet fra en aktuell Europe/Oslo-klokke, synlig under
**Analysemetode**. Kalenderfilene er nedlastinger: manglende klokkeslett gir en
merket heldagsmarkør, aldri en oppdiktet frist kl. 23:59. Manglende/uklare datoer
gir ingen kalenderoppføring. Ingen ekstern kalenderkonto endres.

Installert Edge er visuelt og funksjonelt kontrollert i hodeløs modus på desktop,
smal skjerm og projektorformat med lagrede resultater og syntetisk URL-henting.
Tastaturstyrte kildehenvisninger, nedlastinger, redigering/bekreftelse,
gjenoppkobling og avbrutt henting er kontrollert uten nye modellkall. Fysisk
projektor, skjermleser og import i eksterne kalenderprogrammer er ikke kontrollert.

Oppsett, kontrakter, kontroller og begrensninger: [PRODUCT.md](docs/PRODUCT.md).
Modell-/runtimepinner og katalog er bevart; ingen trening eller betalt inferens.

## Historical foundation documentation

The following Phase1/v2/Task001 instructions describe the preserved earlier paths;
their no-frontend/no-model statements do not describe the new opt-in product UI.

### Phase 1

Opt-in v2 is now available via `run-v2`. See [v2 contract](docs/v2-contract.md)
and [checkpoint A/B commands and limitations](docs/checkpoints-ab.md). The new
baseline is `deterministic-v2-1`; supplied synthetic proposals use the same ledger
and factual resolver. Neither path invokes a model. Run
`python scripts/check_checkpoints.py B` for the combined development gates.

The focused repairs from the independent review of `23c7cdb` are documented in
[review-repairs.md](docs/review-repairs.md). Run
`python scripts/check_review_repairs.py` for the unit suite, both acceptance
procedures and the supplied synthetic probes. Historical scoring now rejects
malformed/unsupported v1 result contracts and records invalid attempts separately.
Independent date/time representation (R4) remains next-phase work.

An offline, deterministic consultation-intake assistant for Innlandet. A manually
prepared UTF-8 JSON packet produces a Norwegian **review draft**, exact evidence
spans and machine-readable processing artifacts. This is a fresh implementation,
independent of Air Brief. No model, network request, website frontend or database
is used. Exactly **one source** is supported; two sources are explicitly rejected.

The synthetic normal example yields a useful card with response deadline,
separate meeting and publication dates, consultation audience, case reference and
provisional subject. Missing years and times are never filled in. User benefit
and model advantage remain unvalidated hypotheses.

## Run on Windows (PowerShell)

Use Python 3.11 or newer. With a normal Python installation:

```powershell
# Run from the extracted project root.
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
$python = '.\.venv\Scripts\python.exe'
& $python -m unittest discover -s tests -v
& $python scripts/check_phase1.py
```

`tzdata` is the only runtime dependency on Windows: it supplies IANA timezone
data to the standard-library `zoneinfo`. The application itself works offline
after setup. On systems with an installed IANA database no package is needed.
No models or PDFs are downloaded. The supplied assignment PDF was read during
development using an existing `pypdf`; PDF tools are not application dependencies.

The historical Phase 1 checks used a managed Python 3.12.14 interpreter.

The managed runtime already includes timezone data. A subsequent checkpoint task
created a fresh project `.venv` with this interpreter. Online pip installation was
blocked by socket permissions; an explicitly documented offline copy of tzdata
2026.5 into the venv passed dependency checks and all acceptance tests. The managed
environment was not changed. Independent online installation remains unverified;
see [checkpoint evidence](evidence/phase1-checkpoint/README.md).

## Run and verify one packet

```powershell
$run = & $python -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00' --out runs | ConvertFrom-Json
$run.directory
Get-Content -Encoding UTF8 (Join-Path $run.directory 'card.md')
& $python -m horingsklar verify $run.directory

# Uncertainty, not an invented year:
& $python -m horingsklar run fixtures/missing_year.json --clock '2026-11-05T12:00:00+01:00' --out runs
# Expected rejection (exit 2):
& $python -m horingsklar run fixtures/real_review_pending.json --clock '2026-11-05T12:00:00+01:00' --out runs
```

`run` exits 0 for produced drafts (`ready_for_review`, `needs_review`, `abstain`),
2 for rejected/stopped runs, and 1 for command/storage failures. `verify` exits 0
only on mechanical success and 1 on failure. Always inspect the JSON status:
exit 0 is not a claim of completeness or publication approval.

Every invocation creates a new timestamp-plus-random-ID directory. Completed runs
contain `packet.json`, `ledger.json`, `decision.json`, `result.json`, `card.md`,
`metadata.json`, and `manifest.json`. Rejected input is not copied into run logs;
before-admission failures save only fixed failure codes and processing metadata.
Failures after admission preserve already-admitted artifacts and stage progress.
Input files supplied by the caller are never deleted or rewritten.

`scripts/check_phase1.py` executes the development suite, normal CLI run, saved
verification, an intentionally altered **copy** that must fail verification,
missing-year run and verification, pending-review rejection, two-source rejection,
and an environment stop request. It saves exact argv, exit codes, stdout, stderr,
and summary in a new `runs/phase1-*` directory. It is a development acceptance
procedure, **not** the final frozen experiment or independent human-labelled test.

## Stop controls

Create a file named `STOP` in this project root, or pass `--stop-file PATH`, or:

```powershell
$env:HORINGSKLAR_STOP = '1'
& $python -m horingsklar run fixtures/normal.json --clock '2026-11-05T12:00:00+01:00'
Remove-Item Env:HORINGSKLAR_STOP
```

The condition is checked before input is read and between all stages (six checks
on a successful run), and during saved verification. A running stage finishes
before the next check; this is cooperative stopping, not a measured hard realtime
guarantee. The application bounds bytes, source length, line length and candidate
count. These controls are **not an OS sandbox**. The process retains the executing
account's filesystem permissions. There are no model calls or token costs.

## Human annotations (added after the Phase 1 checkpoint)

Use `annotation-template`, `annotation-check`, `annotation-agree` and
`annotation-compare` through the same `python -m horingsklar` CLI. See
[independent R1/R2 instructions](docs/annotations.md). Templates have no parser
answers. Reviewers may cite any exact source span; agreement requires supplied
human adjudication even when the two records match. Completed development fixtures
are explicitly artificial. Genuine annotations and their evaluation remain pending.

`scripts/check_annotations.py` exercises that workflow without model calls;
`scripts/inspect_ledger.py` records the bounded candidate-retention inspection.
The Phase 1 acceptance script is still the normal regression entry point and now
also discovers the annotation tests. [Ledger readiness](docs/ledger-readiness.md)
explains the existing model-interpretation boundary without changing the baseline.

## Layout and further documentation

Task 001's separately authorized development preparation is documented in
[the development record](docs/TASK001.md). Its non-generating `qwen-prepare`
command retains a setup blocker while pinned assets/runtime checks are missing.
Mock adapter/replay checks perform zero real inference. Existing v1/v2 commands
and annotation contracts retain their behavior.

The later live CPU continuation performed exactly one synthetic Qwen completion
and retained a validator rejection. Its original budget is exhausted. The live
backend, evidence, actual counts/timings and response-field limitations are in
[the development record](docs/TASK001.md). No accepted real-model card or accuracy
result is claimed; ordinary v1/v2 behavior remains covered by the regression gates.

Task002 adds an [offline saved-response audit](docs/TASK002.md). Its versioned
native accounting/context correction accepts the recorded runtime shape, then
the unchanged strict adapter rejects the unchanged proposal for temporal coverage.
The original Task001 verdict and consumed budget are preserved; no new inference
or accepted card is authorized or produced.

- `horingsklar/`: small modules for admission, ledger, interpretation, resolution,
  rendering, run orchestration, verification and CLI.
- `fixtures/`: 12 original agent-authored development packets. The
  `real_review_pending` packet contains synthetic text and deliberately exercises
  the real-input gate; it is not an actual reviewed real excerpt.
- `tests/`: standard-library `unittest` development regressions.
- `scripts/`: fixture regeneration and executable acceptance demonstration.
- `docs/packet-format.md`: exact input contract, human prerequisites and hashes.
- `docs/architecture.md`: stage responsibilities, limitations and catalogue.
- `docs/implementation-status.md`: phase boundaries, observed execution and
  course-deliverable gaps.
- `docs/annotation-status.md`: checkpoint, reproduction and annotation implementation evidence.
- `evidence/`: selected versioned synthetic run evidence, retaining original `runs/` copies.
- `runs/`: local generated evidence, excluded from Git; retain explicitly selected
  synthetic evidence when preparing the eventual submission.

No remote repository is configured by this phase. Development should remain
private as requested. The supplied assignment separately requires a publicly
accessible repository and an immutable `exam` tag for the final submission;
neither publication nor tagging is performed here.
