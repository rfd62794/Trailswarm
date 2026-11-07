"""Extract which species can learn each HM from the cartridge -> src/pokeagent/data/hm_compat.json.

    uv run python tools/hm_compat.py "C:/Github/PokeAgent/roms/Pokemon Red.gb"

BaseStats (pokered.sym 0e:43de, file offset 0x383DE) is 28 bytes per species in POKEDEX order; bytes 20..26 are the TM/HM
learnability bitfield (bit n = byte n//8, bit n%8, LSB first). TM01..TM50 are bits 0..49 and HM01..HM05 are bits 50..54:
HM01 Cut, HM02 Fly, HM03 Surf, HM04 Strength, HM05 Flash. Names come from kb/rom_tables.json (species_by_dex).
Checks (must hold or nothing is written): Bulbasaur can Cut, Squirtle cannot, Pikachu can Flash.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_STATS, REC, TMHM_AT = 0x0E * 0x4000 + (0x43DE - 0x4000), 28, 20
HM_BITS = {"cut": 50, "fly": 51, "surf": 52, "strength": 53, "flash": 54}


def main(rom: str, kb: str = str(ROOT / "kb" / "rom_tables.json"), out: str = str(ROOT / "src/pokeagent/data/hm_compat.json")) -> int:
    data = Path(rom).read_bytes()
    names = {int(k): v["name"] for k, v in json.load(open(kb, encoding="utf-8"))["species_by_dex"].items()}
    hms: dict[str, list[str]] = {h: [] for h in HM_BITS}
    for dex in range(1, 151):  # Mew (151) is stored elsewhere and is not catchable
        rec = data[BASE_STATS + (dex - 1) * REC: BASE_STATS + dex * REC]
        assert rec[0] == dex, f"BaseStats misaligned at dex {dex}"
        flags = rec[TMHM_AT:TMHM_AT + 7]
        for hm, bit in HM_BITS.items():
            if flags[bit // 8] >> (bit % 8) & 1:
                hms[hm].append(names[dex])
    assert "BULBASAUR" in hms["cut"] and "SQUIRTLE" not in hms["cut"] and "PIKACHU" in hms["flash"], "sanity checks failed"
    Path(out).write_text(json.dumps({"source": "ROM BaseStats TM/HM bitfield (0e:43de +20, bits 50-54), extracted by tools/hm_compat.py", "hms": hms},
                                    indent=1) + "\n", encoding="utf-8")
    print({h: len(v) for h, v in hms.items()}, "cut:", hms["cut"][:12])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
