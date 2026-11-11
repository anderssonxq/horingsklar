"""Bounded serialization, hashing, reference clock and stop controls."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

MAX_PACKET_BYTES = 65_536
MAX_TEXT_CHARS = 20_000
MAX_ARTIFACT_BYTES = 2_000_000
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Failure(Exception):
    """Only fixed, non-input-derived error codes may be persisted."""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def text_hash(text: str) -> str:
    return sha(text.encode("utf-8"))


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       indent=2, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: object) -> None:
    path.write_bytes(canonical(value))


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Failure("duplicate_json_key")
        result[key] = value
    return result


def read_json(path: Path, limit: int = MAX_PACKET_BYTES):
    try:
        if not path.is_file() or path.is_symlink():
            raise Failure("input_requires_regular_file")
        with path.open("rb") as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise Failure("input_too_large")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates,
                          parse_constant=lambda _: (_ for _ in ()).throw(Failure("invalid_json_number")))
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise Failure("unreadable_or_invalid_json") from exc


def oslo():
    try:
        return ZoneInfo("Europe/Oslo")
    except ZoneInfoNotFoundError as exc:
        raise Failure("timezone_database_missing_install_tzdata") from exc


def reference_clock(value: str) -> datetime:
    try:
        clock = datetime.fromisoformat(value)
        if clock.tzinfo is None or clock.utcoffset() is None:
            raise ValueError()
        return clock.astimezone(oslo())
    except (ValueError, TypeError, OverflowError) as exc:
        raise Failure("reference_clock_requires_iso_datetime_with_offset") from exc


class StopControl:
    def __init__(self, path: Path | None = None):
        self.path = path if path is not None else PROJECT_ROOT / "STOP"
        self.checks = 0

    def check(self):
        self.checks += 1
        if os.environ.get("HORINGSKLAR_STOP") == "1" or self.path.exists():
            raise Failure("stop_requested")


def code_fingerprint() -> str:
    files = sorted(Path(__file__).parent.glob("*.py"))
    return sha(canonical({p.name: sha(p.read_bytes()) for p in files}))
