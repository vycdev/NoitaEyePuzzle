# Reproduce LAYOUTV4W 1779

The run used macOS arm64, Python 3.12, NumPy 2.5.4, SciPy 1.18.1, python-sat with CaDiCaL, and clang/clang++. The controller allows one solver child at a time. It uses the awake clock and the inherited CPU and memory guards. [Start](START.json) · [Source and binary pins](PINS.json)

Start from the pinned upstream in `START.json` plus this step's scripts. In a replay checkout, create `generated/layoutv4w_1779/{assets,inputs,plants,sources,tmp,workers}`. Copy this step's `START.json` into the replay workspace's results directory and set its `start_awake` to `time.clock_gettime(time.CLOCK_UPTIME_RAW)` to give the replay its own measured allowance. Start with an empty worker directory. The floor audit reads the named EN0 packet, root, prefix packet, proposals, weights and traces in lane 1, as referenced by the 1739 receipts. The binary recipes in `PINS.json` rebuild the pinned originals and then make the local explicit-site root and repair libraries.

```sh
~/eyeloop/venv/bin/python -B scripts/lv1779_floor.py
~/eyeloop/venv/bin/python -B scripts/lv1779_plants.py
```

The control script checks the two public Gutenberg texts against the listed prior source commitments and restores the downloads from the recorded URLs. It draws the English and Finnish controls from public seeds 177901840 and 177902840, using the committed 1775 generator and framed nine-message lengths. It saves the first natural zero-double draw from each seed. The true-rows control passes the original move rows, an independently chosen identity reset hint and zero fixed reset names. [Books and seeds](CONTROL_INPUTS.json) · [Control results](STAGE0.json)

The original opened protocol was public before the draws. Reproducing its exact cases requires the retained private `generated/layoutv4w_1779/plants/opened.seeds.json` and pinned public source files, or the retained packets. Verify the seed hashes in the pushed freeze. The opened runner commits and pushes decisions. For a read-only replay, import its `intake` function with the verified freeze and use `lv1779_runtime.propose` and the frozen reader in a fresh local work directory, or verify the retained files against the decision receipts. [Opened freeze](FREEZE.json) · [Packet commitments](STAGE2_INPUTS.json)
