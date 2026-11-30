# Replay step 2123

Use the Apple Silicon Python 3.12 environment with python-sat and the repository's frozen puzzle models. The two source lanes are read-only. The build check copies the pinned br2061 executable and em2064 library, rebuilds the stock co2012 executable to its pinned SHA-256, and checks the English and Finnish models against both archives. The generated naming bridge exposes the stock co2012 scorer and anneals behind a packet carrying the repaired structure and a site-ordered, unnamed bank.

The stage receipts retain the build and input hashes. `STAGE0.json` includes the five repaired keys and exact naming keys. The 24-card scrambles use the sheet label and a deterministic derangement in `cc2123_common.py`. Each successful key can be checked directly with `dr2012_model.replay` against the retained synthetic sheet.

A single archived opening call can be replayed with a fresh deadline and a separate ignored output directory. This example uses FI3 at size 8.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
cc2123_dir="$PWD/results/cribchain_2123_20261130/generated"
mkdir -p "$cc2123_dir/replay"
cc2123_deadline=$(python -B -c 'import time; print(time.clock_gettime(time.CLOCK_UPTIME_RAW) + 150)')
python -B scripts/cc2123_census.py "$cc2123_dir/openings/FI3.json" 8 "$cc2123_deadline" "$cc2123_dir/replay"
```

All opening inputs contain exactly 30 cells of each synthetic body and the equality crib. A reported exact count blocks only the move row, so different reset decks and reader banks do not inflate it. A counted move carries a legal opening witness. A forced card or wire follows from a clause consequence or a search that proved changing it impossible. A capped count gives a lower bound, and a capped backbone query leaves the affected slots unresolved. Slot numbers in the receipts start at zero and are relative to the space reader.

`CC2123_FREEZE.json` pins the pilot sources, public book inputs and solver build before the fresh sheets were drawn. `STAGE2_PACKETS.json` identifies the solver-only packets, and `STAGE2_SEAL.json` pins worker outputs before grading. To replay one packet, use a new ignored output directory and call `python -B scripts/cc2123_chain.py <packet-path> <new-output-dir> <awake-deadline>`. The sheet budget is 2,400 process CPU seconds and includes opening enumeration, native judging, repair and naming. The exact score is recomputed independently for every repaired deck before ranking. For a full legal witness, the scored key can be replayed with `dr2012_model.replay` on its retained solver packet.
