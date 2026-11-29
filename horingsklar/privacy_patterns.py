"""Shared fixed patterns. Match values stay internal, never diagnostic payloads."""
import re

PATTERNS = (
    ('email_pattern', re.compile(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', re.I)),
    ('telephone_or_identifier', re.compile(r'(?<!\d)(?:\+47[ -]?)?(?:\d{8}|\d{11}|\d{3}[ -]\d{2}[ -]\d{3}|\d{2}[ -]\d{2}[ -]\d{2}[ -]\d{2})(?!\d)', re.I)),
    ('contact_credit_keyword', re.compile(r'\b(?:telefon|mobil|kontaktperson|signatur|fotograf|photo\s*credit)\b|\bfoto\s*:', re.I)),
)
_COMBUSTION = re.compile(r'\s+forbrenning\b', re.I)


def strings(value, *, root=False, generated_packet_id=None):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if root and key == 'packet_id' and item == generated_packet_id:
                continue
            if key != 'text_sha256':
                yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def matches(text, *, pdf_prose=False):
    for category, pattern in PATTERNS:
        for match in pattern.finditer(text):
            # Ignore this keyword occurrence only, never other hits in the string.
            # Python whitespace includes extracted LF/tab/NBSP. No hyphen or
            # broader vocabulary exception; retained source text is untouched.
            if (pdf_prose and category == 'contact_credit_keyword'
                    and match.group().casefold() == 'mobil'
                    and _COMBUSTION.match(text, match.end())):
                continue
            yield category
