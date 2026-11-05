"""Stage orchestration and immutable-per-run artifacts."""
from __future__ import annotations

import platform
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .admission import admit
from .catalogue import catalogue_hash
from .common import (Failure, StopControl, code_fingerprint, read_json,
                     reference_clock, sha, write_json)
from .evidence import build_ledger
from .interpret import interpret
from .render import render
from .resolve import resolve


def run(input_path: Path, output_root: Path, clock_text: str, stop=None):
    stop = stop if stop is not None else StopControl()
    started = time.monotonic()
    stamp = datetime.now(timezone.utc)
    run_id = stamp.strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex[:8]
    directory = output_root / run_id
    directory.mkdir(parents=True, exist_ok=False)
    metadata = {"schema_version": 1, "run_id": run_id, "version": __version__,
                "python": platform.python_version(), "engine_sha256": code_fingerprint(),
                "catalogue_sha256": catalogue_hash(), "started_at": stamp.isoformat(),
                "reference_clock": None, "stages_completed": [], "model_calls": 0,
                "status": "rejected", "failure_code": None}
    status = "rejected"
    try:
        stop.check()
        clock = reference_clock(clock_text)
        metadata["reference_clock"] = clock.isoformat()
        packet = admit(read_json(input_path), clock)
        write_json(directory / "packet.json", packet)
        metadata["stages_completed"].append("admission")
        stop.check()
        ledger = build_ledger(packet)
        write_json(directory / "ledger.json", ledger)
        metadata["stages_completed"].append("ledger")
        stop.check()
        decision = interpret(ledger)
        write_json(directory / "decision.json", decision)
        metadata["stages_completed"].append("interpretation")
        stop.check()
        result = resolve(packet, ledger, decision, clock)
        write_json(directory / "result.json", result)
        metadata["stages_completed"].append("resolution")
        stop.check()
        (directory / "card.md").write_bytes(render(packet, ledger, result).encode("utf-8"))
        metadata["stages_completed"].append("rendering")
        stop.check()
        status = result["status"]
    except Failure as exc:
        metadata["failure_code"] = str(exc)
        write_json(directory / "failure.json", {"status": "rejected", "code": str(exc)})
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError):
        # Do not log exception strings: they may contain raw input or file paths.
        metadata["failure_code"] = "processing_error"
        write_json(directory / "failure.json", {"status": "rejected", "code": "processing_error"})
    metadata.update(status=status, elapsed_seconds=round(time.monotonic() - started, 6),
                    finished_at=datetime.now(timezone.utc).isoformat(), stop_checks=stop.checks)
    write_json(directory / "metadata.json", metadata)
    write_json(directory / "manifest.json", {p.name: sha(p.read_bytes()) for p in sorted(directory.iterdir()) if p.is_file()})
    return directory, status, metadata["failure_code"]
