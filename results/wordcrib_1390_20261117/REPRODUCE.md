# WORDCRIB 1390 reproduction

Use macOS on Apple Silicon, Python 3.12 with NumPy, and clang++ with the system CommonCrypto headers. Use one numerical worker. Keep original receipts and work in a separate clone with the same authorized development inputs. The exact table and binary hashes and the resolved copies are in STAGE0.json.

Create `generated/wc1390/tmp` and `generated/wc1390/cache` and ignore the whole task bulk directory with a local `*` rule. Write a replay START.json with the current UTC and macOS `time.clock_gettime(time.CLOCK_UPTIME_RAW)` under `conservative_start_macos_uptime_seconds`, and set `awake_budget_seconds` to 10800. Use `/Users/vycdev/eyeloop/venv/bin/python -B` for each command, in order.

1. `scripts/wc1390_replay.py` reuses the GATE_FREEZE decoder with fairness off and stops at the recorded 284,812-node en0 boundary.
2. `scripts/wc1390_stage0.py` checks pins, independently selects and grades the replay, builds the root-only entry point and runs known-key and exhaustive toy controls.
3. `scripts/wc1390_pilot.py` seals the beam before oracle or certifier use, then measures the 10-second root-propagation outcomes.
4. `scripts/wc1390_audit.py` checks the sealed candidate order and records the threshold stop when required.
5. `scripts/wc1390_decode.py` is conditional on STAGE1.json authorizing it.
6. `scripts/wc1390_manifest.py` inventories the ignored bulk and records the closeout clock.

The frozen decoder gets the original 7/16 inputs with only the replay time, node stop and byte-identical scoring-table location adjusted. The word probes add trajectory links and observed cards only where a proposed continuation creates another prefix position. The C++ probe calls the unchanged parser and root propagator from the frozen source. A root-consistent or capped proposal earns no proof of existence. All inputs are synthetic. Runtime-dependent cap outcomes can change with machine load.
