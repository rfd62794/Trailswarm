# Save-state fixtures

Six PyBoy save states used by the ROM-backed tests. No ROM is in this repository: tests that need one skip when it is
absent. A save state still carries the game's video memory, a screen image and game memory; see
[`docs/LEGAL.md`](../../../docs/LEGAL.md).

## What is recorded about all six

- Game: Pokemon Red. The tests load them with the ROM expected at `roms/Pokemon Red.gb` (gitignored). The ROM revision
  that wrote each file: unrecorded.
- Added to git on 2026-11-12 in commit `3e5bf45d`, copied from untracked local states. The source paths below are
  recorded in
  [`Party_RAM_State_Tests_Directive.md`](../../../docs/directives/Party_RAM_State_Tests_Directive.md)
  ("Required from User"). The source folders are gitignored, so the originals are not in the repository.
- Each file is 178,108 bytes and starts with PyBoy state version 30. `uv.lock` pinned PyBoy 2.9.0 at that commit. The
  PyBoy version that actually wrote each file: unrecorded.
- Kept because: [`tests/rom/test_party_states.py`](../../rom/test_party_states.py) pins party, battle and box memory
  against them, and [`tests/rom/test_bytecheck_states.py`](../../rom/test_bytecheck_states.py) checks them for long
  runs of ROM bytes.

## Per file

"Contents" is what the directive recorded on 2026-11-12. A source path shows where a file was copied from, not how it
was made.

| File | Copied from | Contents | How and when the source was made |
|---|---|---|---|
| `bedroom.state` | `baselines/bedroom.state` | Map 38, no Pokemon yet | Unrecorded. `tools/make_baseline.py` writes to this path by default |
| `wild_stale_battle.state` | `baselines/battle.state` | A wild fight at its first frame | Unrecorded. `tools/make_battle_state.py` writes to this path by default |
| `fainted_lead_overworld.state` | `runs/checkpoints/beat_brock.state` | Out of battle, map 54, lead Pokemon at 0 HP | Unrecorded |
| `trainer_single_mon.state` | `runs/discoveries/explore-20261107-161014-12400-134-level_without_xp.discovery.state` | Trainer battle, one party Pokemon | Unrecorded. The name points to a discovery saved by an explorer run dated 2026-11-07 |
| `trainer_second_slot_active.state` | `runs/discoveries/explore-20261107-155157-17832-208-level_without_xp.discovery.state` | Trainer battle, second party Pokemon fighting | Unrecorded. The name points to a discovery saved by an explorer run dated 2026-11-07 |
| `six_mons_with_box.state` | `runs/legs/states/65_4_13.state` | Overworld, map 65, six party Pokemon, two in the PC box | Unrecorded |

Whether any source state was edited after capture: unrecorded.

## Changing them

The tests assert exact values. If an assertion fails, fix the test, not the state. A new or replaced state needs its
row here: source, how it was made, date, PyBoy version and why it is kept. Never add a ROM, battery save or symbol file.
