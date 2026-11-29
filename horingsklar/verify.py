"""Reopen, re-admit and recompute. This is not a cryptographic authenticity service."""
from pathlib import Path

from .admission import admit, require
from .catalogue import catalogue_hash
from .common import (MAX_ARTIFACT_BYTES, StopControl, canonical, code_fingerprint, read_json,
                     reference_clock, sha)
from .evidence import build_ledger
from .interpret import interpret
from .render import render
from .resolve import resolve

ARTIFACTS = {"packet.json", "ledger.json", "decision.json", "result.json", "card.md", "metadata.json"}


def check_integrity(directory: Path):
    """Check persisted bytes only; does not rerun extraction or trust semantics."""
    manifest = read_json(directory / "manifest.json", MAX_ARTIFACT_BYTES)
    require(isinstance(manifest, dict) and set(manifest) == ARTIFACTS, "incomplete_or_unsuccessful_run")
    require({p.name for p in directory.iterdir()} == ARTIFACTS | {"manifest.json"}, "unexpected_artifact_set")
    for name in sorted(ARTIFACTS):
        path = directory / name
        require(not path.is_symlink() and path.is_file(), "invalid_artifact_file")
        with path.open("rb") as stream:
            raw = stream.read(MAX_ARTIFACT_BYTES + 1)
        require(len(raw) <= MAX_ARTIFACT_BYTES, "artifact_too_large")
        require(sha(raw) == manifest[name], "artifact_digest_mismatch")


def verify(directory: Path, stop=None):
    stop = stop if stop is not None else StopControl()
    stop.check()
    check_integrity(directory)
    meta = read_json(directory / "metadata.json", MAX_ARTIFACT_BYTES)
    if type(meta.get('schema_version')) is int and meta['schema_version']==2:
        from .v2_io import verify as verify_v2
        return verify_v2(directory,meta,stop)
    require(meta["engine_sha256"] == code_fingerprint(), "engine_version_changed")
    require(meta["catalogue_sha256"] == catalogue_hash(), "catalogue_changed")
    require(meta["model_calls"] == 0 and meta["failure_code"] is None, "invalid_processing_metadata")
    clock = reference_clock(meta["reference_clock"])
    packet = admit(read_json(directory / "packet.json"), clock)
    stop.check()
    ledger = build_ledger(packet)
    require(ledger == read_json(directory / "ledger.json", MAX_ARTIFACT_BYTES), "ledger_recomputation_mismatch")
    require(canonical(ledger) == (directory / "ledger.json").read_bytes(), "ledger_bytes_mismatch")
    stop.check()
    decision = read_json(directory / "decision.json", MAX_ARTIFACT_BYTES)
    result = resolve(packet, ledger, decision, clock)
    require(decision == interpret(ledger), "decision_recomputation_mismatch")
    require(canonical(interpret(ledger)) == (directory / "decision.json").read_bytes(), "decision_bytes_mismatch")
    stop.check()
    require(result == read_json(directory / "result.json", MAX_ARTIFACT_BYTES), "result_recomputation_mismatch")
    require(canonical(result) == (directory / "result.json").read_bytes(), "result_bytes_mismatch")
    require(meta["status"] == result["status"], "status_mismatch")
    require(meta["stages_completed"] == ["admission", "ledger", "interpretation", "resolution", "rendering"], "invalid_processing_stages")
    require(meta["stop_checks"] == 6, "invalid_stop_check_count")
    stop.check()
    require((directory / "card.md").read_bytes() == render(packet, ledger, result).encode("utf-8"), "rendering_recomputation_mismatch")
    stop.check()
    return {"verified": True, "status": result["status"], "model_calls": 0,
            "semantic_correctness_proven": False}
