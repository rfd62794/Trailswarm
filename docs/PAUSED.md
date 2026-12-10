# Trailswarm: paused

Trailswarm has been paused indefinitely since December 2026. There is no date for picking it up again. The code,
docs and history stay as they are; nothing was removed. See [How to resume](#how-to-resume).

## What it was

Rule-based agents that play Pokemon Red on the PyBoy emulator. They read the game's own data (RAM, the tile map,
ROM tables), learn the world into a shared map memory, and run as a swarm of headless agents with a Dear PyGui
viewer. There is an optional LLM backend and an MCP server, but the results below are about the rule-based agent.
The package and CLI are named `pokeagent`; the project was renamed to Trailswarm on 2026-11-06.

Work ran from 2026-11-02 to December 2026. When it was paused, `main` had about 2,100 commits and 334 merged pull
requests, and pytest collected 3,603 tests.

## How far it got

Progress was measured against a goal ladder in `src/pokeagent/data/campaign.json` (132 entries, New Game to Hall of
Fame; the README and `campaign_goals.md` quote older, smaller counts). The furthest recorded result is the **third
badge (Lt. Surge), started from a saved checkpoint**. Nothing past it is recorded.

| Date | Result | Starting point | Evidence |
|---|---|---|---|
| 2026-11-06 | 8-agent swarm, 500 runs: reached Cerulean City, beat Misty, crossed Nugget Bridge | segment curriculum | [RESULTS.md](RESULTS.md) |
| 2026-11-07 | Bill's house in 2,177 steps (best), about 10% success over recent attempts | checkpoint | [RESULTS.md](RESULTS.md) |
| 2026-11-15 | One long run beat Brock at step 12,251, about 10,400 of those steps on Route 1 | long run | PR #293 |
| 2026-11-16 | S.S. Anne captain's room at step 1,250, Cut taught around step 2,780 | S.S. Anne checkpoint | PR #315 |
| 2026-11-18 | Beat Lt. Surge: step 315 with the answer read from RAM; steps 5,338 and 4,624 searching the trash cans (2 of 3 search seeds, the third failed) | Vermilion gym checkpoint | PR #329 |

Not achieved, or not recorded as achieved:

- The finish line in [DIRECTION.md](../DIRECTION.md) (one unbroken run from the bedroom to the first badge with no
  consults, and at least 50% success over 24 consecutive `beat_brock` segment runs): the repository has no record
  that it was measured and met.
- An unbroken run from a new game to the third badge.
- Results from segments that start at a checkpoint show that segment only, not the chain before it.

The checkpoints and run logs behind these numbers are local, git-ignored files. They are not in the repository.

## What worked

- **Reading the game instead of guessing.** Collision data, maps and battle tables from the ROM, plus verified RAM
  facts ([KNOWLEDGE.md](KNOWLEDGE.md)). Mt Moon was traversed on 3 of 3 seeds on an earlier harness.
- **Waiting for the battle prompt arrow.** Steps to Pewter went from 2630-2953 (one seed did not arrive) to
  1847-2006 over 3 seeds ([RESULTS.md](RESULTS.md)).
- **Fewer wasted presses.** No-op A presses per run fell from about 198 to 16-31. Text pacing took a measured run
  from 2.21 to 1.87 presses and from 119.5 to 65.7 frames per text page ([KNOWLEDGE.md](KNOWLEDGE.md)).
- **Checkpointed segments.** Hard stretches could be retried without replaying the opening.
- **Cheap emulation.** About 1,000 steps/s in a lean headless environment ([EXPLORATION.md](../EXPLORATION.md)).
- **Hands-off proof.** Milestones were judged from the logged input source and a step budget, after a fix had been
  credited while a person was pressing buttons (`tools/hands_off_check.py`).

## What did not work

- **New stretches needed new hand-written logic.** Long runs repeatedly stalled in one place and were fixed one
  route, door, menu or puzzle at a time. Examples: about 7,900 steps patrolling one house (PR #318), about 17,000
  steps in a corner of Cerulean (PR #323). The agent did not generalise to areas nobody had coded for.
- **Speed in practice.** The explorer ran at about 11 steps/s against about 1,000 for the bare environment; planning
  was the cost, not emulation.
- **Competing training logic.** In one 12,000-step run, 46% of steps went to training trips pinned to maps the agent
  had never reached ([training-controller plan](plans/training-controller-2026-11-13.md)).
- **Reliability.** A segment counted as reached could still succeed only about one time in ten (Bill's house).
- **Goal detectors.** Several fired falsely (walking through a door counted as the goal) until they were tied to
  items and event flags ([KNOWLEDGE.md](KNOWLEDGE.md), "False-positive goals").
- **Vision model.** On held-out maps the small network scored 2.2% on specific tile classes against 9.6% for a
  nearest-template baseline, and about 99.9% on the 6 coarse classes; 573 of 1,287 test rows were classes unseen in
  training ([note](research/vision-model-visualization-standards-2026-11-14.md)). Semantic labels were added later;
  no newer score is recorded here.
- **Learning experiments.** Tabular RL, a behaviour bandit and a Go-Explore archive were built. The repository does
  not record a result showing that any of them beat the rules.

## Reusable parts

All paths are in this repository. "Could go to" is a suggestion; nothing has been moved. Most of these import
`pokeagent` modules and need some untangling first.

| Part | Where | Notes | Could go to |
|---|---|---|---|
| ROM byte leak check | `src/pokeagent/bytecheck/`, [BYTECHECK.md](BYTECHECK.md) | self-contained; exact byte runs only, thresholds untuned | any project that publishes game-adjacent files |
| Map replay with ghost trails | `src/pokeagent/mapview/`, `tools/map_view.py` | reads a simple JSON + PNG contract; nearly game-agnostic | a shared game tooling library |
| Swarm supervisor | `tools/swarm_*.py` | refilling worker pool, live adoption on upgrade, memory merge | any long-running agent fleet |
| Stall detection | `tools/swarm_watch.py`, `src/pokeagent/marathon/` | "alive but not progressing" rules and diagnostic bundles | agent harness monitoring |
| Leased intervention | `src/pokeagent/intervene/`, `tools/agentctl.py` | time-limited hold, nudge, macros, journal | any agent a person may need to steer |
| Segment curriculum and checkpoint archive | `src/pokeagent/curriculum.py`, `tools/seg_*.py`, `src/pokeagent/goexplore/` | confirm a new best by re-running it | other emulator or simulation agents |
| RAM discovery | `src/pokeagent/ramlab/`, `tools/ram_*.py` | find and verify memory addresses | other emulator projects |
| Desktop viewer | `src/pokeagent/viewer/` | grid, focus and world panels in Dear PyGui | reference for similar viewers |
| Research notes and design specs | `docs/research/`, `docs/superpowers/specs/`, `docs/plans/` | prior art and design reasoning | reading |

Read [LEGAL.md](LEGAL.md) before reusing anything that touches game data.

## How to run it again

You need Python 3.12, [uv](https://docs.astral.sh/uv/) and your own legally obtained ROM. No ROM is included. The
verified ROM is Pokemon Red (UE), SHA-1 `EA9BCAE617FDF159B045185467AE58B2E4A48B9A`; put it at `roms/Pokemon Red.gb`
or point `$POKEAGENT_ROM` at it.

```
uv sync
uv run pytest -q                                  # no ROM needed; ROM tests skip (see below)
uv run pokeagent check-rom
uv run python tools/make_baseline.py              # writes baselines/bedroom.state
uv run python tools/explore_demo.py --headless --steps 400
uv run python tools/swarm.py --continuous --plan curriculum --agents 4
uv run pokeagent view --fake 3                    # try the viewer without a ROM
```

Things to expect:

- A fresh clone has no learned map memory, no checkpoints and no ROM-derived tables (`runs/`, `baselines/` and
  generated files in `kb/` are ignored). The table above cannot be replayed from the same states; the swarm has to
  earn its checkpoints again.
- Measured at the pause in a fresh worktree with no ROM: 3529 passed, 73 skipped, 1 failed. The failure is
  `test_geodude_fight_pick_uses_the_real_kb_tables`, which needs the git-ignored, ROM-derived `kb/rom_tables.json`.
- The optional vision tools need `uv sync --group vision` (installs torch).
- `.mcp.json` starts the MCP server with a visible emulator window. Add `--headless` to its arguments to avoid that.

## Open items

Open pull requests at the pause, none merged and left open:

| PR | Content |
|---|---|
| #342 (draft) | docstrings only |
| #338 | trainee independence and area ladder (conflicts with `main`) |
| #337 | RAM trust tiers and discovery tool |
| #335 | docs refresh |
| #333 (draft) | glitch lab: trainer-engaged signal |
| #266 (draft) | two directive documents (Go-Explore, training controller) |
| #214 | memory audit and fact labels (conflicts with `main`) |

Also left:

- Unmerged branches without a pull request, including `docs/public-boundaries` (legal wording and a test that no
  ROM file is tracked), `fix/mcp-config-headless`, `fix/bill-house-post-ticket-stall` and
  `directive/pokeagent-teleport-field-menu-research`.
- Build specs in `docs/directives/` that still read as queued, in review or draft. Some of the oldest appear to
  describe work that was already built; their status rows were not kept current. Queued work is left as it is.
- Known gaps: one search seed in the Surge gym could not reach a trash can (PR #329); several story goals have no verified detector.
- The roadmap's "Rewinder" viewer mode: the playback core (`pokeagent rewind`) was merged; the viewer scrubber is
  not recorded as built.

## How to resume

Open pull requests and queued work were left as they were, so check them before starting anything:

1. Update `main` and run the setup and tests under [How to run it again](#how-to-run-it-again). Compare with the
   test counts there.
2. Check the open pull requests listed above against the current `main`. Two already conflicted at the pause.
3. Check each queued, in-review or draft spec in `docs/directives/` against the code before running it; some may
   already be built, and none should be assumed current.
4. Look at the unmerged branches, starting with `docs/public-boundaries` and `fix/mcp-config-headless`.
5. Expect to rebuild checkpoints if the local `runs/` and `baselines/` data is not available.
6. Re-read [DIRECTION.md](../DIRECTION.md) and decide what the next finish line is.
