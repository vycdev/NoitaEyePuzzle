# Reproduce step 2071

Run from the repository with the Apple clang toolchain and the Python 3.12 puzzle environment. Configure a fresh `START.json` with `utc`, `uptime_s` from `time.CLOCK_UPTIME_RAW`, and `hard_awake_s` of 12600 in a reproduction checkout. The scripts use the workspace-local ignored `generated` directory for binaries, model tables and per-case traces. They check the measured deadline and six-GiB launch floor before starting a native child.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results/spaceclock_2071_20261129/generated/tmp
export TMPDIR="$PWD/results/spaceclock_2071_20261129/generated/tmp"
python -B scripts/sc2071_build.py
python -B scripts/sc2071_tolerance.py plan
python -B scripts/sc2071_tolerance.py run
python -B scripts/sc2071_clocks.py design
python -B scripts/sc2071_clocks.py plan
python -B scripts/sc2071_clocks.py run
```

The build uses the historical 2012 freeze, the 2068 rebuild recipe for 2061 and 2064, and the original 2068 Python edge propagator. The 2068 recipe reads its named frozen artifacts from the other clones. No lane 2 step 2069 or lane 3 step 2070 artifacts enter the experiment. The eight development inputs and evaluator packets are the rung-B records pinned in step 2068. [Rebuild and replay](BUILD.json) · [Exact input index](../windowmove_2068_20261129/STAGE0.json)

The tolerance plan fixes seeds, rounding, the candidate rank and the CPU limit. The first-all arm duplicates the uncorrupted input and uses the uncorrupted result. Claims are zero-based and transport is applied after each claimed emission. The Stage 1 design check makes two separate synthetic sheets from its recorded seed root, then freezes the estimator before running the eight archived sheets and matched controls. The solver uses glyphs, a supplied deck and the space site. The existing co2012 language tables provide a prior marginalized over letter names. Form-matched shuffles preserve the symbol counts and shared openings. Random decks have all 83 slots wrong. The output seal precedes opening of the grading pass. [Tolerance plan](TOLERANCE_PLAN.json) · [Estimator plan](ESTIMATOR_PLAN.json)

To call either program independently, use the retained `B-*-near.in.json` packet as the estimator input, or add a `claims` list of zero-based clock lists for the forcer. The latter emits up to three ranked moves and their exact agreement scores.

```sh
python -B scripts/sc2071_est.py PACKET OUTPUT
python -B scripts/sc2071_force.py PACKET_WITH_CLAIMS OUTPUT
```
