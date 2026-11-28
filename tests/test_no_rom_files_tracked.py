"""No ROM, boot ROM, battery save or symbol file may be tracked by git. Save states are allowed."""
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(r"\.(gb|gbc|gba|sgb|sav|srm|ram|rtc|sym)$|(boot|bios)[^/]*\.bin$", re.IGNORECASE)


def test_no_rom_boot_rom_battery_save_or_symbol_file_is_tracked():
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}   # a git hook exports GIT_DIR
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, env=env, capture_output=True, check=True).stdout
    tracked = [p for p in out.decode("utf-8", "replace").split("\0") if p]
    assert tracked, "git ls-files listed nothing"
    bad = [p for p in tracked if FORBIDDEN.search(p)]
    assert not bad, f"never commit these files: {bad}"
