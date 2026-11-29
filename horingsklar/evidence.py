"""Exact Unicode code-point spans; candidates carry code-resolved values."""
from __future__ import annotations

import re
from datetime import date, time

from .catalogue import CATALOGUE, catalogue_hash
from .common import Failure, canonical, sha

MONTHS = {m: i for i, m in enumerate(
    "januar februar mars april mai juni juli august september oktober november desember".split(), 1)}
MONTH_PATTERN = "|".join(MONTHS)
DATE_RE = re.compile(
    rf"(?<![\w\d])(?:(?P<iso>\d{{4}}-\d{{2}}-\d{{2}})|"
    rf"(?P<day>\d{{1,2}})(?:\.\s*|\s+)(?P<month>{MONTH_PATTERN})(?:\s+(?P<year>\d{{4}}))?|"
    r"(?P<nday>\d{1,2})\.(?P<nmonth>\d{1,2})\.(?P<nyear>\d{4})?)"
    r"(?!\w)(?:,?\s+(?:kl\.?|klokken)\s*(?P<hour>\d{1,2})[.:](?P<minute>\d{2}))?", re.I)
CUES = {
    "deadline": r"\bhøringsfrist\b|\bsvarfrist\b|\bfrist\s+for\s+(?:høringsinnspill|høringssvar|innspill|uttalelser)\b|\b(?:høringssvar|høringsinnspill|uttalelser|innspill)\s+(?:må\s+)?(?:sendes|leveres|være\s+mottatt)\s+(?:innen|senest)\b",
    "publication": r"\bpublisert\b|\bkunngjort\b|\bpubliseringsdato\b",
    "meeting": r"\bfolkemøte\b|\binformasjonsmøte\b|\bhøringsmøte\b|\bmøtedato\b",
    "site_visit": r"\bbefaring\b",
    "webinar": r"\bwebinar\b",
}
REFERENCE_LABEL = r"(?:saksnummer|saksnr\.?|saksreferanse|vår\s+referanse|sak)"
RESPONSE_TERM = r"(?:hørings)?(?:innspill(?:et|ene)?|merknad(?:en|er|ene)?|uttalelse(?:r|n|ne)?|svar(?:et|ene)?)\b"
RESPONSE_LIST = rf"{RESPONSE_TERM}(?:(?:\s*,\s*|\s+(?:og|eller)\s+){RESPONSE_TERM})*"
RESPONSE_MARKING = (
    rf"(?:{RESPONSE_LIST}\s+(?:(?:skal|må|bør)\s+)?merkes|"
    rf"merk\s+(?:(?:ditt|deres)\s+)?{RESPONSE_LIST})\s+med\s+"
    rf"(?:(?:{REFERENCE_LABEL}|referanse|nummer)\s*:?\s*)?")
REFERENCE = re.compile(
    rf"\b(?:{REFERENCE_LABEL}|(?P<marking>{RESPONSE_MARKING}))\s*:?\s*"
    r"(?:[«“\"']\s*)?(?P<number>\d{2,4}/[A-Za-z0-9-]{1,20})(?![\w/-])(?:\s*[»”\"'])?", re.I)
CONSULT_AUDIENCE = re.compile(
    r"\b(?:høringsinstanser|målgruppe\s+for\s+høringen)\s*:|"
    r"\bhøringen\s+(?:er\s+)?(?:ikke\s+)?(?:rettet\s+mot|henvender\s+seg\s+til|åpen\s+for)|"
    r"\b(?:inviteres|oppfordres)\s+(?:ikke\s+)?til\s+å\s+(?:gi|sende|levere)\s+(?:høringsinnspill|høringssvar|uttalelse)", re.I)
EVENT_AUDIENCE = re.compile(r"\b(?:folkemøtet|befaringen|webinaret|informasjonsmøtet)\s+(?:er\s+)?(?:åpent|åpen|rettet|for)|inviteres\s+til\s+(?:folkemøte|befaring|webinar)", re.I)
CLAUSE_BREAK = re.compile(r";|[.!?]\s+(?=[A-ZÆØÅ])|,\s*(?:men|mens)\s+|\bmen\s+")
EVENT_SCOPE = re.compile(r"\b(?:under|på(?:\s+selve)?)\s+(?:møtet|folkemøtet|befaringen|webinaret|informasjonsmøtet)\b", re.I)
EVENT_PARTICIPANTS = re.compile(r"\b(?:deltakere|deltakerne)\s+(?:på|i)\s+(?:møtet|folkemøtet|befaringen|webinaret|informasjonsmøtet)\b", re.I)


def clause_bounds(line, start, end):
    """Local sentence/semicolon scope, without splitting date or kl. punctuation."""
    breaks = list(CLAUSE_BREAK.finditer(line))
    lo = max((m.end() for m in breaks if m.end() <= start), default=0)
    hi = min((m.start() for m in breaks if m.start() >= end), default=len(line))
    return lo, hi


def qualified_date(line, match, cue_start):
    lo, hi = clause_bounds(line, cue_start, match.end())
    prefix, suffix = line[lo:match.start()], line[match.end():hi]
    return bool(re.search(r"\b(?:ikke|tidligere|opprinnelig|utsatt|endret|eller|foreløpig|utgått|opphevet|ugyldig)\b", prefix, re.I) or
                re.match(r"\s*(?:[,–(\-]\s*)?(?:(?:er|var|gjelder)\s+)?(?:ikke\b|ugyldig\b|utgått\b|opphevet\b|avlyst\b|utsatt\b)", suffix, re.I))


def reference_role(line, match):
    lo, _ = clause_bounds(line, match.start(), match.end())
    prefix = line[lo:match.start()]
    if match['marking'] and re.search(r"\b(?:i|fra|for)\s+(?:den\s+)?(?:tidligere|forrige)\s+(?:høring(?:en)?|sak(?:en)?)\b", prefix, re.I):
        return "cross_reference"
    return "cross_reference" if re.search(r"\b(?:se\s+(?:også\s+)?(?:vedtaket\s+i\s+)?|jf\.?\s*|jamfør\s+|henvisning\s+til\s+|tidligere\s+)$", prefix, re.I) else "current"


def date_value(match):
    stated_time = match["hour"] is not None
    result = {"date": None, "time": None, "year_stated": False,
              "time_stated": stated_time, "problem": None}
    try:
        if match["iso"]:
            result["year_stated"] = True
            result["date"] = date.fromisoformat(match["iso"]).isoformat()
        else:
            year = match["year"] or match["nyear"]
            result["year_stated"] = year is not None
            if year is None:
                result["problem"] = "missing_year"
            else:
                month = MONTHS[match["month"].lower()] if match["month"] else int(match["nmonth"])
                result["date"] = date(int(year), month, int(match["day"] or match["nday"])).isoformat()
        if stated_time:
            result["time"] = time(int(match["hour"]), int(match["minute"])).isoformat(timespec="minutes")
    except ValueError:
        result["problem"] = "invalid_date_or_time"
    return result


def build_ledger(packet):
    source = packet["sources"][0]
    text = source["text"]
    candidates = []

    def add(kind, start, end, context_start, context_end, value, role=None, problem=None):
        if len(candidates) >= 128:
            raise Failure("evidence_candidate_limit")
        identity = {"source_id": source["source_id"], "source_sha256": source["text_sha256"],
                    "kind": kind, "start": start, "end": end}
        item = {**identity, "id": "ev-" + sha(canonical(identity))[:24],
                "quote": text[start:end], "context_start": context_start,
                "context_end": context_end, "context": text[context_start:context_end],
                "value": value, "role": role, "problem": problem}
        candidates.append(item)

    heading = None
    heading_start = 0
    offset = 0
    all_lines = text.splitlines(keepends=True)
    audience_consumed_until = -1
    for index, raw_line in enumerate(all_lines):
        line = raw_line.rstrip("\n")
        if len(line) > 2000:
            raise Failure("source_line_too_long")
        lo, hi = offset, offset + len(line)
        offset += len(raw_line)
        if not line.strip():
            heading = None
            continue
        cues = sorted((m.start(), m.end(), role) for role, pattern in CUES.items()
                      for m in re.finditer(pattern, line, re.I))
        matches = list(DATE_RE.finditer(line))
        for match in matches:
            # The closest explicit cue before this date wins; a heading applies
            # only to the immediately following nonblank line.
            previous = [c for c in cues if c[1] <= match.start()]
            role = previous[-1][2] if previous else heading or "unassigned"
            context_start = heading_start if not previous and heading else lo
            value = date_value(match)
            problem = value["problem"]
            suffix = line[match.end():]
            if value["time_stated"] and re.match(r"(?:\d|[.:]\d)", suffix):
                problem = "unsupported_time_precision"
            if re.match(r",?\s*(?:(?:kl\.?|klokken)\b|\d{1,2}[.:]\d{2})", suffix, re.I):
                problem = "unsupported_time_syntax"
            if re.match(r"\s*(?:UTC|GMT|CET|CEST|[+-]\d{2}:\d{2})\b", suffix, re.I):
                problem = "explicit_timezone_unsupported"
            if qualified_date(line, match, previous[-1][0] if previous else 0):
                problem = "qualified_date"
            add("date", lo + match.start(), lo + match.end(), context_start, hi, value, role, problem)
        for match in REFERENCE.finditer(line):
            # A negated imperative is not an instruction to use that reference.
            if match['marking'] and re.search(r"\bikke\s+$", line[:match.start()], re.I):continue
            add("reference", lo + match.start(), lo + match.end(), lo, hi, match['number'], reference_role(line, match))
        consult = CONSULT_AUDIENCE.search(line)
        event = EVENT_AUDIENCE.search(line)
        if (consult or event) and lo >= audience_consumed_until:
            # Keep wrapped audience paragraphs and qualifications until a blank
            # line or another explicit field begins. Never truncate exclusions.
            audience_end = hi
            for following in all_lines[index + 1:]:
                following_text = following.rstrip("\n")
                if (not following_text.strip() or REFERENCE.search(following_text) or
                    any(re.search(p, following_text, re.I) for p in CUES.values()) or
                    CONSULT_AUDIENCE.search(following_text) or EVENT_AUDIENCE.search(following_text)):
                    break
                audience_end += 1 + len(following_text)
            wording = text[lo:audience_end]
            audience_consumed_until = audience_end
            explicit_consultation = bool(re.search(r"\b(?:høringsinnspill|høringssvar|høringen|høringsinstanser)\b", wording, re.I))
            if EVENT_SCOPE.search(wording) or (EVENT_PARTICIPANTS.search(wording) and not explicit_consultation):
                event = True
                if not explicit_consultation:
                    consult = None
            negative = bool(re.search(r"\b(?:ikke|ingen)\b", wording, re.I))
            role = "consultation" if consult and not event else "event" if event and not consult else "mixed"
            bare_heading = bool(re.fullmatch(r"\s*(?:høringsinstanser|målgruppe\s+for\s+høringen)\s*:\s*", wording, re.I))
            add("audience", lo, audience_end, lo, audience_end, wording, role,
                "empty_audience_heading" if bare_heading else "negative_or_mixed_audience" if negative or role == "mixed" else None)
        topics = []
        for category, spec in CATALOGUE["categories"].items():
            if any(re.search(r"\b" + re.escape(term) + r"\b", line, re.I) for term in spec["terms"]):
                topics.append(category)
        if topics:
            add("subject", lo, hi, lo, hi, topics)
        # Only a standalone heading supplies inherited context.
        heading = cues[0][2] if len(cues) == 1 and not matches and line.strip().rstrip(":").lower() == line[cues[0][0]:cues[0][1]].lower() else None
        heading_start = lo
    return {"schema_version": 1, "source_id": source["source_id"],
            "source_sha256": source["text_sha256"], "offset_unit": "unicode_code_point",
            "interval": "half_open", "catalogue_sha256": catalogue_hash(),
            "candidates": candidates}
