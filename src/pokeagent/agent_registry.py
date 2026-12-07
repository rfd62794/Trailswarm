"""Agent discovery files: ``<root>/runs/agents/<id>.json`` written by agents, read by viewers."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from pokeagent.fsutil import replace_retry, unique_tmp
from pokeagent.registry import process_state


def _dir(root: Path) -> Path:
    """Return the agent discovery directory, ``<root>/runs/agents``."""
    return Path(root) / "runs" / "agents"


def register(root: Path, agent_id: str, kind: str, port: int, frame_slot: str, pid: int | None = None,
             token: str = "") -> Path:
    """Write ``<id>.json`` describing this agent and return its path.

    Creates the directory if needed and deletes other entries on the same
    port whose process is gone. The entry records ``os.getpid()`` when
    ``pid`` is None. The file is written to a temp file, then moved onto
    the target with ``replace_retry``. On non-Windows systems the temp file
    is set to mode 0600.
    """
    d = _dir(root)
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{agent_id}.json"
    for other in d.glob("*.json"):  # a dead agent's file on the same control port is stale: drop it
        e = _entry(other)
        if other != path and e.get("port") == port and process_state(e.get("pid")) == "gone":
            other.unlink(missing_ok=True)
    entry = {"id": agent_id, "kind": kind, "pid": os.getpid() if pid is None else pid, "port": port,
             "frame_slot": frame_slot, "token": token, "started": time.time()}
    tmp = unique_tmp(path)
    tmp.write_text(json.dumps(entry), encoding="utf-8")
    if os.name != "nt":
        os.chmod(tmp, 0o600)
    replace_retry(tmp, path)
    return path


def _entry(p: Path) -> dict:
    """Return the JSON object stored in ``p``, or ``{}`` if unreadable or not a dict."""
    try:
        e = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return e if isinstance(e, dict) else {}


def unregister(root: Path, agent_id: str) -> None:
    """Delete the entry file for ``agent_id``; does nothing if it is missing."""
    try:
        (_dir(root) / f"{agent_id}.json").unlink()
    except FileNotFoundError:
        pass


def list_agents(root: Path) -> list[dict]:
    """Return entries for live agents, sorted by ``id``.

    Entries whose process is reported gone are deleted from disk. Unreadable
    or non-dict files are skipped and left in place.
    """
    out: list[dict] = []
    for p in _dir(root).glob("*.json"):
        try:
            entry = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(entry, dict):
            continue
        if process_state(entry.get("pid")) != "gone":  # "unknown" (access denied) is kept and counted, never deleted
            out.append(entry)
        else:  # prune: a dead agent's file would otherwise accumulate forever
            p.unlink(missing_ok=True)
    return sorted(out, key=lambda e: str(e.get("id", "")))
