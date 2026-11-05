"""Norwegian draft rendering; source content is escaped, never evaluated."""
import html
import re
from urllib.parse import quote

STATE = {"known": "Oppgitt", "unspecified": "Ikke oppgitt", "unclear": "Uklart"}
ROLE = {"meeting": "Møte", "site_visit": "Befaring", "webinar": "Webinar", "publication": "Publisering"}
CALENDAR = {"unknown": "Ukjent", "past_date": "Fristdatoen er passert; klokkeslett er ikke oppgitt",
            "future_date": "Fristdatoen ligger frem i tid; klokkeslett er ikke oppgitt",
            "same_date_time_unspecified": "Samme dato som referanseklokken; fristtidspunktet er ukjent",
            "past": "Fristtidspunktet er passert", "future": "Fristtidspunktet ligger frem i tid",
            "at_reference_time": "Lik referanseklokken",
            "ambiguous_or_nonexistent_local_time": "Lokalt klokkeslett er tvetydig eller finnes ikke ved sommertidsskifte"}


def safe(text):
    return re.sub(r"([\\`*_{}\[\]()#+.!|>~-])", r"\\\1", html.escape(str(text), quote=False))


def links(ids):
    return " ".join(f"[{i}](#{i})" for i in ids)


def date_text(value):
    if value["date"] is None:
        return "Ukjent dato (år mangler eller datoen er ugyldig)"
    return value["date"] + (" kl. " + value["time"] if value["time"] else " (klokkeslett ikke oppgitt)")


def render(packet, ledger, result):
    source = packet["sources"][0]
    lines = ["# Høringsklar – utkast til kontroll", "",
             "**SYNTHETIC – originalt syntetisk utviklingsmateriale, ikke en virkelig høring.**" if packet["input_kind"] == "SYNTHETIC" else "**REAL_EXCERPT – manuelt forberedt utdrag; registrerte menneskelige attestasjoner er ikke uavhengig bekreftet.**",
             "", f"**Status:** `{result['status']}`. Må kontrolleres av et menneske før bruk.",
             "Ingen automatisk publisering eller innsending. Ingen vurdering av juridisk rett til å svare.", "",
             "## Svarfrist", ""]
    deadline = result["deadline"]
    lines.append(date_text(deadline["value"]) if deadline["value"] else STATE[deadline["state"]])
    lines += [links(deadline["evidence"]), "", "Kalenderstatus: " + CALENDAR[deadline["calendar"]["status"]]]
    if deadline["calendar"]["days"] is not None:
        lines.append(f"Kalenderdager fra referansedato til fristdato: {deadline['calendar']['days']}.")
    lines += ["", "## Møter og andre hendelser", ""]
    for event in result["events"]:
        lines.append(f"- {ROLE[event['role']]}: {date_text(event['value'])}. {STATE[event['state']]} {links([event['evidence']])}")
    if not result["events"]:
        lines.append("Ingen møte- eller hendelsesdato identifisert med støttede tekstsignaler.")
    lines += ["", "## Eksplisitt målgruppe for høringen", ""]
    audience = result["audience"]
    lines += [safe(audience["value"]) if audience["value"] else STATE[audience["state"]], links(audience["evidence"])]
    if result["event_audience"]:
        lines += ["", "Deltakere på arrangementet (ikke brukt som målgruppe for høringen):"]
        for item in result["event_audience"]:
            lines.append(f"- {safe(item['wording'])} {links([item['evidence']])}")
    ref = result["case_reference"]
    topic = result["subject"]
    lines += ["", "## Saksreferanse og emne", "", f"Saksreferanse: {safe(ref['value']) if ref['value'] else STATE[ref['state']]} {links(ref['evidence'])}",
              f"Emne: {safe(topic['label']) if topic['label'] else STATE[topic['state']]} {links(topic['evidence'])}",
              "Prosjektdefinert utviklingskatalog; menneskelig kataloggjennomgang gjenstår.", "",
              "## Andre datoer og kilderelasjon", ""]
    for item in result["publication_dates"]:
        lines.append(f"- Publisering: {date_text(item['value'])}. {links([item['evidence']])}")
    lines += ["Kilderelasjon: én kilde (`single_source`).", "", "## Mangler og usikkerhet", ""]
    lines += [f"- `{issue}`" for issue in result["issues"]] or ["Ingen manglende kjernefelt identifisert av denne parseren."]
    for name in ("deadline", "audience", "case_reference"):
        lines += [f"- `{name}: {reason}`" for reason in result[name]["reasons"]]
    lines += ["", "Automatisk kontroll bekrefter mekanisk samsvar, ikke at enhver språklig tolkning er riktig.",
              "Nytte, tidsbesparelse og modellfordel er ikke dokumentert.", "", "## Proveniens og beregning", "",
              f"- Kilde-ID: `{source['source_id']}`", f"- Utgiver: {safe(source['publisher'])}",
              f"- Lokator: {safe(source['locator'])}", f"- Opprettet/hentet: {source['captured_on']}",
              f"- Kildetekstens SHA-256: `{source['text_sha256']}`",
              f"- Referanseklokke: `{result['reference_clock']}`",
              "- Tidssonepolicy: Europe/Oslo for datoer og lokale klokkeslett. Kildens tidssone er ikke bekreftet.",
              "- Ingen modell brukt. Ingen nettside åpnet. Dato uten klokkeslett får ikke et beregnet fristtidspunkt."]
    if source["url"]:
        lines.append(f"- [Manuelt registrert kilde]({quote(source['url'], safe=':/%.-_')})")
    else:
        lines.append("- Ingen ekstern kilde-URL: materialet er syntetisk.")
    lines += ["", "[Admittert pakke](packet.json) · [Evidensregister](ledger.json) · [Beslutning](decision.json) · [Resultat](result.json) · [Prosessmetadata](metadata.json)",
              "", "## Eksakte kildepassasjer", "", "Offsetter er Unicode-kodepunkter i originalteksten, start inkludert og slutt ekskludert.", ""]
    for candidate in ledger["candidates"]:
        lines += [f'<a id="{candidate["id"]}"></a>', "",
                  f"**{candidate['id']}** – `{candidate['kind']}`, [{candidate['start']}, {candidate['end']})", ""]
        lines += ["> " + safe(line) for line in candidate["quote"].split("\n")]
        if candidate["context"] != candidate["quote"]:
            lines += ["", "Sammenheng:"] + ["> " + safe(line) for line in candidate["context"].split("\n")]
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
