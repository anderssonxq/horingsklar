"""Small shared helpers for run_evaluation.py and run_demo.py.

Everything goes through the project's documented CLI (`python -m horingsklar`)
in a subprocess using the current interpreter. Nothing here extracts, parses
Norwegian text, calls a model or edits files outside delivery/claude/.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CLOCK = "2026-11-05T12:00:00+01:00"
CLI_TIMEOUT_SECONDS = 60


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical(value) -> bytes:
    """Same serialization as horingsklar.common.canonical."""
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value) -> None:
    path.write_bytes(canonical(value))


def read_json(path: Path):
    return json.loads(path.read_bytes().decode("utf-8"))


def rel(path) -> str:
    """Repository-relative POSIX path where possible (portable records)."""
    path = Path(path).resolve()
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def new_run_directory(kind: str, base: Path | None = None) -> Path:
    base = base if base is not None else HERE / "runs"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = base / f"{kind}-{stamp}-{uuid.uuid4().hex[:6]}"
    directory.mkdir(parents=True, exist_ok=False)  # never overwrite an earlier run
    return directory


def git(*args) -> str | None:
    try:
        done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                              encoding="utf-8", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def identity() -> dict:
    """Base SHA, working-tree state, engine/catalogue identity, interpreter."""
    sys.path.insert(0, str(ROOT))
    from horingsklar.catalogue import catalogue_hash
    from horingsklar.common import code_fingerprint
    status = git("status", "--porcelain", "--untracked-files=all")
    changed = [line[3:] for line in (status or "").splitlines() if line.strip()]
    outside = [p for p in changed if not p.strip('"').startswith("delivery/claude/")]
    return {
        "head_sha": git("rev-parse", "HEAD"),
        "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
        "recorded_base_sha": "d0b748becb9fa1cbd3e51ef398d5156de54e6026",
        "base_is_ancestor_of_head": git("merge-base", "--is-ancestor",
                                        "d0b748becb9fa1cbd3e51ef398d5156de54e6026", "HEAD") is not None,
        "uncommitted_paths_total": len(changed),
        "uncommitted_paths_outside_delivery_claude": outside,
        "engine_sha256": code_fingerprint(),
        "catalogue_sha256": catalogue_hash(),
        "python_executable": sys.executable,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "reference_clock": CLOCK,
        "model_calls_made_by_this_harness": 0,
    }


def stop_preflight() -> list[str]:
    """Report active stop controls; they would turn every case into stop_requested."""
    problems = []
    if (ROOT / "STOP").exists():
        problems.append("STOP file present in project root")
    if os.environ.get("HORINGSKLAR_STOP") == "1":
        problems.append("HORINGSKLAR_STOP=1 set in the environment")
    return problems


def run_cli(args: list[str], log_dir: Path, label: str, env_overrides: dict | None = None) -> dict:
    """Run `python -m horingsklar ARGS`, keep exact stdout/stderr bytes, return a record."""
    argv = [sys.executable, "-X", "utf8", "-m", "horingsklar", *map(str, args)]
    env = {k: v for k, v in os.environ.items() if k != "HORINGSKLAR_STOP"}
    env["PYTHONUTF8"] = "1"
    env.update(env_overrides or {})
    started = time.monotonic()
    error = None
    try:
        done = subprocess.run(argv, cwd=ROOT, env=env, capture_output=True,
                              timeout=CLI_TIMEOUT_SECONDS)
        stdout, stderr, code = done.stdout, done.stderr, done.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, code, error = exc.stdout or b"", exc.stderr or b"", None, "timeout"
    elapsed = round(time.monotonic() - started, 3)
    (log_dir / f"{label}.stdout.txt").write_bytes(stdout)
    (log_dir / f"{label}.stderr.txt").write_bytes(stderr)
    parsed = None
    text = stdout.decode("utf-8", errors="replace").strip()
    if text:
        try:
            parsed = json.loads(text.splitlines()[-1])
        except ValueError:
            error = error or "stdout_not_json"
    return {"label": label, "argv": argv, "cwd": str(ROOT),
            "environment_overrides": {"PYTHONUTF8": "1", **(env_overrides or {})},
            "exit": code, "elapsed_seconds": elapsed, "stdout_json": parsed,
            "stdout_file": rel(log_dir / f"{label}.stdout.txt"),
            "stderr_file": rel(log_dir / f"{label}.stderr.txt"),
            "stderr_bytes": len(stderr), "error": error}
