# PokeAgent - notes for agents

Verify command: uv run pytest -q -p no:cacheprovider -rfEs

- Python 3.12 via `uv run` only. The full suite is about 3000 tests, about 4 minutes serial (no pytest-xdist in this env).
- ROM-dependent tests skip when `roms/` is absent; ROM checks run on the laptop only. Never commit or publish ROMs,
  battery saves, symbol files, recorded datasets or weights (local copies stay under gitignored `roms/` and `runs/`).
  Save states are allowed only as documented fixtures, per `tests/fixtures/rom_states/README.md`; never commit or
  publish any other save state. Never state where a game copy came from.
- Personal project: laptop (and cloud) only. The Office Tower never touches this repo.
- Work on a branch; merges go through `uv run agentflow merge PokeAgent <PR> --apply` (merge commit, pinned head).
- Tests never open a window or send GUI input.
