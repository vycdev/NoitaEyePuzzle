# Step937 reproduction

Use Python 3.12 at `/Users/vycdev/eyeloop/venv/bin/python -B`, NumPy and
clang++ (`-O3 -std=c++17 -dynamiclib`), Apple Silicon/macOS. No packages were
installed. All numerical libraries are pinned to one thread. The source files
and model arrays listed in GATE_FREEZE.json must be provisioned byte-identically;
the read-only small_key_gate job snapshot retains them. Do not write that clone.

The shortest reproduction of the failure, requiring no ignored 904 calibration
packets or Eye data, is:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_reproduce_witness.py
```

It uses the frozen public normalized book345, unchanged natural generator seed
906800362, independent B2 encoding and Random(937040001) key law. It asserts
the committed plaintext hash, full final-v3 acceptance, one production legal
key with prunes disabled and zero accepted keys with prunes enabled. It writes
REPLAY_WITNESS.json. Do not infer that this retrospective calibration witness
is an additional fresh recovery-gate case.

Original execution order was:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_pins.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_generate.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_compare.py legality
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_boundary.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_boundary_replay.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_reproduce_witness.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_compare.py prune
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_partition.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/b2_redteam937_close.py
```

Only the short boundary processes overlapped the serial legality worker; never
more than two numerical workers ran. The ordinary main comparison and partition
stages remained serial. Generation refuses to replace an existing RED_TEAM.md.
Never execute generation over these preserved artifacts. For a fresh duplicate
set, set B2_REDTEAM937_OUTPUT to a new owned directory under this repository and
B2_REDTEAM937_START to the current UTC ISO timestamp. Preserve the original
SOURCES.json's exact source-audit allowlist. Historical pilot and graded-case
regressions require the explicitly named retained input/output/seal/grade/truth
files; do not open unfinished truth. The full historical boundary selector
additionally reads only904 generated/calibration_packets.jsonl; the standalone
public-seed reproduction above removes that dependency.

The initial23 packets use seeds937000000..005 (prose),937010000..005 (nulls),
937020000..005 (adversarial); partition sampling uses937030000. Books, exact
normalization, download URLs and hashes are in SOURCES.json. PACKETS.json
commits all input bytes; GENERATED_MANIFEST.json pins ignored packets, legal
sets, complete-text oracle decisions, libraries, sources, models and witness.
Independent implementations are b2_redteam937_model.py and
b2_redteam937_independent.cpp. They import no production codec/checker.

The production wrapper compiles the byte-identical search918.cpp. Its OFF call
sets wordmodel904 to an empty zero-cost dictionary and passes NULL lp with
bound=-1e300 to search898. Its ON call installs the unchanged frozen word model,
lp and final floor, then invokes unchanged frozen v3 only on complete candidates.
The direct fixed-key boundary replay traverses the same search/callback path.

The late reporting change only incorporates the separately frozen boundary
counterexample into the final main label. Output/start overrides and compacting
the pilot receipt change reproduction/reporting, not model, packet settings,
enumeration, production code or any acceptance decision.

Stage G reads only the owner state and live PROGRESS until RESULT exists and
the state is not running. Only then may the unchanged928collector be invoked
with `--output results/b2_engine_redteam_20261102/gate_collection/GATE_CERTIFICATE.json`.
PRUNE_UNSOUND forbids request submission even after a formal A27_GATE_PASS.
No production fix or new gate is part of this step.
