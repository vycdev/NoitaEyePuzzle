# Reproduce the step 2099 power check

Use Python 3.12 and the Apple Clang version in `STAGE0.json`. The runtime needs the step 2096 frozen sources and the exact archive packets named in `STAGE1_INPUTS.json`. It also needs the inherited step 2087 build dependencies, the two language models pinned in `STAGE0.json`, and the pinned G-EN1 public book for the new known-key check. All native output and caches go under this result directory's ignored `generated/` tree.

For a reproduction in a separate checkout, initialize a fresh `START.json` with UTC, `awake_start` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, and `hard_awake_s` set to 14,400. Use the original `POWER_PROTOCOL.json` and its pinned scripts.

```sh
python -B scripts/sr2099_runtime.py
python -B scripts/sr2099_power.py
```

The runtime rebuilds the two solvers, verifies their hashes, replays the archived P-FI1 read, and checks a new known-key round trip. The power command builds the distance panel from its fixed seed namespace and checks it with one worker. Each native input contains the archived scramble, glyphs, search seed, first move and two sites, plus that arm's fixed second move and timing caps. Per-arm output hashes are sealed before the score and replay audit. The measured-time cutoff can change the number of repair kicks across machines.

After a passing power result, rebuild and smoke-test the pilot using the same checkout and clock.

```sh
python -B scripts/sr2099_pilot.py freeze
```

The generated adapter returns the terminal deck and score from the pinned K24 routine. It keeps the original scramble and search seed for every candidate. The pilot freezes the rebuilt executable, generated source, public corpus pins, settings, per-case CPU caps and evaluation rules in `PILOT_PROTOCOL.json`. Push that protocol and its source before any pilot draw. The runner verifies that the pinned protocol is on origin main.

```sh
python -B scripts/sr2099_pilot.py pilot
python -B scripts/sr2099_pilot.py comparison
python -B scripts/sr2099_pilot.py gate
```

The comparison observes the remaining-time cutoff. The gate draws inputs only after a passing pilot, checks the 90-minute threshold after sealing, and refuses to run again after its execution receipt exists. Solver wires contain neither planted answers nor evaluator paths. The fixed-width control gets the width solely to draw its fixed move.

The optional post-seal diagnostic uses P-FI1 from `STAGE2_INPUTS.json`. Load its
packet and the true second pull from its evaluator sheet, then call
`sr2099_runtime.native_trial(packet, "K", 7.25, end, WORK / "postseal",
"p-fi1-true-seven", pull=truth)` after `setup()` with a fresh awake deadline
`end`. The wrapper's quarter-second reserve gives a seven-second native cap.
