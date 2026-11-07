"""catch_list: which wild species are worth a ball. Pure functions; behaviours/catch.py consults ``catch_wanted``.

Wanted species: (a) one that can learn an HM the campaign still needs (cut, flash, surf, strength) when nobody in the
party can; (b) any unowned species while fewer than 10 are owned and a goal needing ``dex10`` is still ahead.
The HM-learnability table is src/pokeagent/data/hm_compat.json, extracted from the ROM's BaseStats TM/HM bitfield by
tools/hm_compat.py (ROM-derived, not a hand list).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from pokeagent.campaign import load_campaign

HM_PATH = Path(__file__).resolve().parents[1] / "data" / "hm_compat.json"
DEX_OWNED, DEX_BYTES, DEX_TARGET = 0xD2F7, 19, 10  # wPokedexOwned (verified in ram_map.json): one bit per species
HM_MOVE = {"cut": "CUT", "flash": "FLASH", "surf": "SURF", "strength": "STRENGTH"}


@lru_cache(maxsize=1)
def hm_table() -> dict[str, frozenset]:
    """{hm: species names that can learn it}; empty when the data file is missing."""
    try:
        raw = json.loads(HM_PATH.read_text(encoding="utf-8"))["hms"]
    except (OSError, ValueError, KeyError):
        return {}
    return {hm: frozenset(names) for hm, names in raw.items()}


def upcoming_needs(goals: dict) -> list[str]:
    """Capability tags (cut, flash, dex10 ...) of the campaign goals not yet met, in ladder order, without repeats."""
    out: list[str] = []
    for g in load_campaign():
        if not goals.get(g["id"]):
            out += [n for n in g.get("needs", ()) if n not in out]
    return out


def dex_owned_count(emu) -> int:
    return sum(bin(b).count("1") for b in emu.read_range(DEX_OWNED, DEX_BYTES))


def _members(party) -> list[tuple[str, tuple]]:
    """Accepts names or Combatant-like objects (``name``, ``moves``)."""
    return [(p, ()) if isinstance(p, str) else (p.name, tuple(getattr(p, "moves", ()))) for p in party]


def _party_covers(hm: str, party) -> bool:
    can = hm_table().get(hm, frozenset())
    return any(name in can or HM_MOVE[hm] in moves for name, moves in _members(party))


def catch_wanted(species: str, party, dex_owned: int, upcoming: list[str], owned: bool = False) -> str | None:
    """Why a ball should go on ``species`` (a reason string), or None. ``owned``: the species is already in the dex."""
    for hm in HM_MOVE:
        if hm in upcoming and species in hm_table().get(hm, ()) and not _party_covers(hm, party):
            return f"can learn {hm.upper()} (needed ahead, nobody in the party can)"
    if not owned and dex_owned < DEX_TARGET and "dex10" in upcoming:
        return f"new species for the Pokedex ({dex_owned}/{DEX_TARGET} owned, dex10 ahead)"
    return None
