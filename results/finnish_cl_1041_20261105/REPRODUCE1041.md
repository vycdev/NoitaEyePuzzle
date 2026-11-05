# Reproduce step1041

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, scipy and clang++ with C++17. Set numerical libraries to one thread; `fcl1041_common.py` does this and confines temporary/cache files to this task's ignored generated tree. Run only one numerical worker. Do not execute a replay over the preserved outputs: the entrypoints deliberately reject an existing scientific output name. Use a separate checkout for a new numerical run.

The committed PINS1041, RESERVATIONS1041, BUILD1041, pricing/census/pilot/gate protocols and GENERATED_MANIFEST1041 authenticate the exact assets, source laws, selections, seeds and outputs. The manifest inventory is ignored and hashed; it excludes itself to avoid a circular commitment. Source-audit inventories depend on their recorded Git heads and are not a promise about future origin/main. Timed annealing trajectories and native seconds can differ on another machine. Deterministic input replay is separate from solver replication.

For an independent rerun, retain the six book IDs and roles in the committed RESERVATIONS1041. Do not rerun a later freshness audit and silently choose different books. Download each exact public Gutenberg URL in that receipt if its ignored raw book is missing. Decode UTF-8 with BOM handling, remove the Gutenberg START/END envelope, NFC-normalize and lowercase, retain only `abcdefghijklmnopqrstuvwxyzäöå `, and verify raw/normalized/collapsed SHA-256 values against the receipt. The two pilot sources and four gate sources remain separate. PG64477/60577/53293/70141 are excluded.

Resolve the1013A30menu and order-five model through the exact original paths or the same relative paths in the other read-only lane clones, verifying PINS1041 hashes before copying to task-local storage. The model training sources/interpolation are frozen in MODELS1013; no pilot/gate book trains the language model. The inherited menu is the eligible1,280real entries followed by the existing200decoys. The skipped512shorter entries are never filled or fitted. Historical20A27inputs are the exact1030first10null0andfirst10parent packets, authenticated through their own committed receipts.

Commands, in a clean replay checkout, with stage0 source identities held to the committed reservation:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_build.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_controls.py controls
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_controls.py price
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_comparison.py build
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_census.py freeze
# Commit and push the census protocol before any Eye payload access.
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_census.py a27
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_census.py run
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_census.py checks
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_comparison.py run
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_decoder.py pilot
```

Only if both pilot plants recover exactly:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_decoder.py freeze
# Commit and push GATE_PROTOCOL1041 before generating gate plants.
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_decoder.py prepare
# Commit and push the input/answer commitments before solving.
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_decoder.py gate
```

If the pilot fails, the gate remains unrun and its reserved books are not planted. Apply `eye_freeze` after the pilot/gate: zero qualified Eye survivors or a missing passing gate writes EYE_RUN_EMPTY with zero fitted calls. Only a passing gate and the frozen paired signal can admit a separately pushed survivor-only Eye protocol. Do not use a replay to expand that authority.

After all executed outputs are sealed and graded:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_regenerate.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_recount.py recount
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fcl1041_recount.py manifest
```

The first command regenerates only already-called synthetic plants from the frozen book/seed law, asserting exact packet and answer hashes, and makes zero solver calls. It never generates unrun gate plants after pilot failure. The recount uses a separate serializer/parser, independent forward physical re-encryption, the1023owner grader with an explicit CL physical adapter, and null certificate checks reconstructed from actual parent/child values. Every native call is journaled in ignored CALLS1041.jsonl. Complete census inputs/outputs, death histograms, keyword IDs and null certificates are retained under generated; compact counts/IDs and aggregate histograms are committed. No historical artifact is overwritten or regraded by these commands.
