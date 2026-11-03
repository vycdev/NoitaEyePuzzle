# Step960 reproduction

Dependencies: the installed Python 3.12 standard library and Apple clang++.
No new package, corpus download, model table or language scorer is required.
Use `/Users/vycdev/eyeloop/venv/bin/python -B`. All numerical libraries are
single-threaded; the controller uses at most two numerical worker processes.

Preserve the original receipts. For a fresh synthetic reproduction, select a
new identifier so every output goes inside this task's ignored generated tree:

```sh
export DECK960_REPRO_ID=replay_01
export DECK960_REPRO_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
/Users/vycdev/eyeloop/venv/bin/python -B scripts/deck960_stage0.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/deck960_layouts.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/deck960_theory.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/deck960_aliases.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/deck960_recount.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/deck960_recount.py --alias-only
```

Do not invoke close.py in a reproduction: the Markdown report and pending rows
are the original run's authored delivery. No Eye search command exists in this
task. Never invoke an older Eye runner to regenerate this proof.

Stage0 explicitly reads only the authorized 954 H3_P0 synthetic case, its
manifest/output seal/output/answer, the named historical runtime libraries, and
the exact source/protocol pins in PINS.json. It streams the authenticated 933
framed packet into SHA once and does not parse its contents. No other Eye file
is needed. These read-only historical inputs are in the lane1/lane3 paths
recorded in PINS.json; the local949 enumerator is in this clone. Its two
production searches replay the complete existing plant catalogue, then seal
before comparing with the original output and answer. These inherited frozen
plant seeds are intentionally unchanged. New checks use only 960-prefixed seeds.

The copied binary hashes are authenticated against the published 946 build,
949 build and954 manifest. If these ignored historical binaries are absent,
their pinned sources can be rebuilt with `clang++ -O3 -std=c++17 -dynamiclib`;
the exact original binary hashes require the original compiler/build closure.
The historical synthetic packet itself remains a pinned replay input rather
than a new plant. PINS.json gives every original source/input byte hash.
A newly rebuilt toolchain must be recorded as a new reproduction control,
never silently substituted for the original authenticated binary replay.

Stage1 freezes DECK_MENU.json and its SHA before generating any new packet.
It copies engrt949_enum.cpp byte-for-byte into deck960_reference949.cpp and
compiles deck960_checks.cpp; BUILD.json records the command and hashes.
The tests exhaust 64 binary words,128 binary plaintext bodies of length 7,
117 nominal layout parameter settings, six rules and two alphabets. Uniform
full-size packets use seeds 960100000+10000*alphabet_index+100*rule_index+word_index,
shared deterministically across layouts. Unrestricted-word affine probes use
960110000+10000*alphabet_index+1000*rule_index+100*layout_index+parameter_index.
The three injected faults use 960199999. Raw binary outputs, packets and
libraries stay ignored; GENERATED_MANIFEST.json authenticates the original
run's bulk files.

Recount reads saved outputs only, uses an independent dynamic program for
stable-rank counts, and copies the pure Python949 physical model into its own
task path. The alias-only follow-up verifies the subsequent structural proof.
Neither command calls a production search or reads an Eye packet.

Expected scientific results:296 keys/one exact text in the historical replay;
48 DECK_SAME_AS_NAMING cells, zero DECK_NEW;177,118,812 equivariance character
comparisons with zero errors; all three injected faults detected. Timing,
timestamps and compiler-dependent library hashes are reproduction metadata,
not deterministic scientific outcomes.
