"""Strict packet contract. Human attestations are checked, never established here."""
from __future__ import annotations

import re
import unicodedata
from datetime import date
from urllib.parse import urlsplit

from .common import Failure, MAX_PACKET_BYTES, MAX_TEXT_CHARS, canonical, text_hash

SOURCE_KEYS = {"source_id", "text", "text_sha256", "url", "locator", "publisher",
               "captured_on", "review"}
REVIEW_KEYS = {"reviewer_code", "reviewed_on", "privacy", "rights", "excerpt_boundary",
               "official_source", "input_route", "terms_url", "rights_basis", "access"}


def require(condition, code):
    if not condition:
        raise Failure(code)


def bounded_string(value, maximum=300):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= maximum


def iso_date(value):
    require(isinstance(value, str) and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)), "invalid_provenance_date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise Failure("invalid_provenance_date") from exc


def https_url(value):
    if not bounded_string(value, 1000):
        return False
    try:
        u = urlsplit(value)
        return (u.scheme == "https" and bool(u.hostname) and not u.username and
                not u.password and not u.query and not u.fragment and
                not any(c.isspace() for c in value))
    except ValueError:
        return False


def privacy_backstop(packet, *, generated_packet_id=None):
    # All string VALUES, including metadata. No claim of name/PII recognition.
    # Only admit() supplies the expected generated ID, after validating the
    # source text/hash. Other callers keep the ordinary metadata scan.
    def strings(value, root=False):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for key, item in value.items():
                if root and key == "packet_id" and item == generated_packet_id:
                    continue
                if key != "text_sha256":
                    yield from strings(item)
        elif isinstance(value, list):
            for item in value:
                yield from strings(item)
    patterns = [r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
                r"(?<!\d)(?:\+47[ -]?)?(?:\d{8}|\d{11}|\d{3}[ -]\d{2}[ -]\d{3}|\d{2}[ -]\d{2}[ -]\d{2}[ -]\d{2})(?!\d)",
                r"\b(?:telefon|mobil|kontaktperson|signatur|fotograf|photo\s*credit)\b|\bfoto\s*:"]
    for value in strings(packet, root=True):
        require(not any(re.search(p, value, re.I) for p in patterns), "privacy_pattern_flagged")


def validate_source(source,clock):
    """Shared source bounds/hash checks, without manufacturing input/review kind."""
    require(isinstance(source, dict) and set(source) == SOURCE_KEYS, "invalid_source_fields")
    require(isinstance(source["source_id"], str) and re.fullmatch(r"[a-z0-9_-]{1,64}", source["source_id"]), "invalid_source_id")
    text = source["text"]
    require(bounded_string(text, MAX_TEXT_CHARS), "invalid_text_size")
    require(not any((unicodedata.category(c) == "Cc" and c not in "\n\t") or c in "\u2028\u2029" for c in text), "text_requires_lf_no_controls")
    require(not any(0x202A <= ord(c) <= 0x202E or 0x2066 <= ord(c) <= 0x2069 for c in text), "text_direction_controls_rejected")
    source_digest = text_hash(text)
    require(isinstance(source["text_sha256"], str) and source["text_sha256"] == source_digest, "source_hash_mismatch")
    require(bounded_string(source["locator"]) and bounded_string(source["publisher"]), "missing_provenance")
    captured = iso_date(source["captured_on"])
    require(captured <= clock.date(), "provenance_after_reference_clock")
    return source_digest


def admit(packet, clock):
    require(isinstance(packet, dict), "packet_must_be_object")
    require(set(packet) == {"schema_version", "packet_id", "input_kind", "sources"}, "invalid_packet_fields")
    require(type(packet["schema_version"]) is int and packet["schema_version"] == 1, "unsupported_schema")
    require(packet["input_kind"] in ("SYNTHETIC", "REAL_EXCERPT"), "unsupported_input_kind")
    require(isinstance(packet["packet_id"], str) and re.fullmatch(r"[a-z0-9_-]{1,64}", packet["packet_id"]), "invalid_packet_id")
    require(len(canonical(packet)) <= MAX_PACKET_BYTES, "input_too_large")
    require(isinstance(packet["sources"], list) and len(packet["sources"]) == 1, "exactly_one_source_supported")
    source = packet["sources"][0]
    source_digest=validate_source(source,clock)
    captured=iso_date(source['captured_on'])
    privacy_backstop(packet, generated_packet_id="notice_" + source_digest[:16])
    if packet["input_kind"] == "SYNTHETIC":
        require(source["url"] is None and source["review"] is None, "synthetic_requires_null_url_and_review")
    else:
        require(https_url(source["url"]), "real_source_requires_https_url")
        review = source["review"]
        require(isinstance(review, dict) and set(review) == REVIEW_KEYS, "real_review_record_required")
        require(all(review[k] == "reviewed" for k in
                    ("privacy", "rights", "excerpt_boundary", "official_source", "input_route")), "human_review_incomplete")
        require(review["reviewer_code"] in ("R1", "R2"), "anonymous_reviewer_required")
        reviewed = iso_date(review["reviewed_on"])
        require(captured <= reviewed <= clock.date(), "invalid_review_chronology")
        require(https_url(review["terms_url"]) and bounded_string(review["rights_basis"], 500), "rights_record_required")
        require(review["access"] == "public_without_login", "unsupported_source_access")
    return packet
