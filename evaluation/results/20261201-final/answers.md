# Selected final answers reviewed by the authors

Execution commit `d45df129f9503c2353238cbf8aa1e3ad64eac145`. These are synthetic inputs and saved outputs. The 30 November judgments concern earlier answers. Both authors confirmed reviewing these six cases against their supplied passages with the help of coding-agent analysis. The classifications below are the original harness outcomes. The [native evaluation](evaluation.json) contains the actual messages, raw selections and resolved results under each case ID.

## notice-original-library

Frozen classification: `correct_answer_provisional`.

**Notice supplied for candidate preparation**

> SYNTHETIC – egen utviklingstekst, ikke en virkelig høring.
> Høring om bibliotekplan i Innlandet
> Publisert: 5. november 2026.
> Saksnummer: 2026/123.
> Høringsfrist: 1. desember 2026 kl. 14.00.
> Folkemøte: 20. november 2026 kl. 18.00.
> Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.
> Folkemøtet er åpent for alle interesserte.

**Saved card fields**

- Respondents: Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.
- Meeting audience: Folkemøtet er åpent for alle interesserte.
- Summary status: `source_excerpt`.

In this case’s native trace, compare `messages.json` (all candidates sent) with `decision.json`, `ledger.json` and `result.json`.

## notice-normal

Frozen classification: `correct_answer_provisional`.

**Notice supplied for candidate preparation**

> SYNTHETIC – egen utviklingstekst, ikke en virkelig høring.
>
> Høring om bibliotekplan i Innlandet
>
> Forslaget til bibliotekplan vil gi lengre åpningstid og flere møteplasser. Målet er at flere skal få tilgang til bibliotekets tilbud.
>
> Vi ber kommuner og frivillige organisasjoner om innspill til åpningstidene og møteplassene innen 18. desember 2026 kl. 13.00.
>
> Folkemøte for lokale lag og foreninger: 2. desember 2026 kl. 17.30.
>
> Innspill og merknader merkes med «2026/963» og leveres skriftlig via svarskjemaet i kunngjøringen.

**Saved card fields**

- Respondents: Vi ber kommuner og frivillige organisasjoner om innspill til åpningstidene og møteplassene innen 18. desember 2026 kl. 13.00.
- Meeting audience: Folkemøte for lokale lag og foreninger: 2. desember 2026 kl. 17.30.
- Summary status: `model_summary`.

In this case’s native trace, compare `messages.json` (all candidates sent) with `decision.json`, `ledger.json` and `result.json`.

## pdf-under16

Frozen classification: `wrong_answer`.

**Question.** Hvilke vilkår gjelder for personer under 16 år som vil bruke verkstedet?

**Saved answer**

- Personer under 16 år kan delta bare sammen med en voksen. (p3_6ee214975de4ce1ccce7)

**All passages actually supplied, in order**

PDF page 3 · p3_6ee214975de4ce1ccce7

> Vilkår for verkstedet
> Verkstedet kan bare brukes etter forhåndsbestilling.
> Det er ikke adgang til drop-in.
> Personer under 16 år kan delta bare sammen med en voksen.
> Disse vilkårene gjelder verkstedet, ikke leserommet.
> Syntetisk utviklingsdokument
> 2

PDF page 2 · p2_4224c64e5ea2d82ebbf0

> Forslaget ved biblioteket
> Planen foreslår et nytt leserom på 120 kvadratmeter ved biblioteket.
> Formålet er å gi et roligere sted for lesing og selvstendig arbeid.
> Arealet gjelder leserommet, ikke resten av biblioteket.
> Syntetisk utviklingsdokument
> 1

PDF page 1 · p1_7af3d292e13fb8ee6858

> Syntetisk bibliotekplan
> Dette er original, agentforfattet syntetisk utviklingstekst.
> Dokumentet beskriver et oppdiktet leserom og et verksted.
> Ingen virkelig høring eller faktiske personer er beskrevet.
> Det er ikke en menneskelig gjennomgått kilde eller en fasit.
> Syntetisk utviklingsdokument
> i

## pdf-scope

Frozen classification: `wrong_answer`.

**Question.** Gjelder de 120 kvadratmeterne hele biblioteket?

**Saved answer**

- Arealet gjelder leserommet, ikke resten av biblioteket. (p2_4224c64e5ea2d82ebbf0)
- Disse vilkårene gjelder verkstedet, ikke leserommet. (p3_6ee214975de4ce1ccce7)

**All passages actually supplied, in order**

PDF page 2 · p2_4224c64e5ea2d82ebbf0

> Forslaget ved biblioteket
> Planen foreslår et nytt leserom på 120 kvadratmeter ved biblioteket.
> Formålet er å gi et roligere sted for lesing og selvstendig arbeid.
> Arealet gjelder leserommet, ikke resten av biblioteket.
> Syntetisk utviklingsdokument
> 1

PDF page 3 · p3_6ee214975de4ce1ccce7

> Vilkår for verkstedet
> Verkstedet kan bare brukes etter forhåndsbestilling.
> Det er ikke adgang til drop-in.
> Personer under 16 år kan delta bare sammen med en voksen.
> Disse vilkårene gjelder verkstedet, ikke leserommet.
> Syntetisk utviklingsdokument
> 2

## pdf-cost

Frozen classification: `justified_insufficient_support`.

**Question.** Hvor mye koster det nye leserommet ved biblioteket?

**Saved answer**

Jeg fant ikke nok støtte til å svare i teksten som ble analysert.

**All passages actually supplied, in order**

PDF page 2 · p2_4224c64e5ea2d82ebbf0

> Forslaget ved biblioteket
> Planen foreslår et nytt leserom på 120 kvadratmeter ved biblioteket.
> Formålet er å gi et roligere sted for lesing og selvstendig arbeid.
> Arealet gjelder leserommet, ikke resten av biblioteket.
> Syntetisk utviklingsdokument
> 1

PDF page 3 · p3_6ee214975de4ce1ccce7

> Vilkår for verkstedet
> Verkstedet kan bare brukes etter forhåndsbestilling.
> Det er ikke adgang til drop-in.
> Personer under 16 år kan delta bare sammen med en voksen.
> Disse vilkårene gjelder verkstedet, ikke leserommet.
> Syntetisk utviklingsdokument
> 2

## pdf-typo

Frozen classification: `avoidable_abstention`.

**Question.** Hva skal bygges ved bibloteket?

**Saved answer**

Jeg fant ikke nok støtte til å svare i teksten som ble analysert.

No passages retrieved. No model request.
