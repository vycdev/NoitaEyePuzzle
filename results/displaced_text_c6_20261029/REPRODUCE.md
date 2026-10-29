# Reproduce step99

Use the delivered commit, Python3.12 with NumPy/SciPy and Node. Original protocol SHA `3c4fe3a9a6cf9de5935d0b630d960ca053181524eacaa895cb7bacb925fbf54c` must remain unchanged, as must every inherited pin. No package installation or download was needed. Source arrays are synthetic only; Eye arrays/maps and private/historical Eye answers are forbidden. Other clones are read-only.

Original stage commands from repository root, using `/Users/vycdev/eyeloop/venv/bin/python -B`:

```sh
python -B results/displaced_text_c6_20261029/run.py freeze
python -B results/displaced_text_c6_20261029/run.py references
python -B results/displaced_text_c6_20261029/run.py pilot
python -B results/displaced_text_c6_20261029/run.py main
python -B results/displaced_text_c6_20261029/run.py validate
python -B results/displaced_text_c6_20261029/deliver.py audit
python -B results/displaced_text_c6_20261029/deliver.py report
python -B results/displaced_text_c6_20261029/run.py manifest
```

Do not rerun freeze or overwrite delivered receipts. For full replay, use a separate checkout/task destination with empty generated storage, retain the sealed protocol/hash, explicitly record relocation of exact inherited input paths, and initialize a fresh clock anchor. A clock-only launcher may import run, set R.START to the new UTC start, save CLOCK_BASE.json with initial_seconds=0 and monotonic_ns=time.monotonic_ns(), and call the above stages beginning with references; all frozen research code and original protocol pins remain unchanged. The frozen run.py path pin requires the unedited file. The original historical timing origin must not be charged elapsed calendar days as new research.

Exact historical inputs: local step96 generated/main_m8_packets.jsonl and pilot_m8_packets.jsonl; lane2 step97 generated/main_m{8,12,16,20}_{B,C,D,E}_packets.jsonl and matching scores; lane2 step94 generated/main_packets.jsonl and main_scores.jsonl, selecting m12. Their committed manifests are pinned and all actual hashes are recorded. Never regenerate into another lane. This execution had no missing or bad-hash inputs. The 19 reference-cell results recompute4736 C6 values; score audit verifies4352 stored b values and4096 stored S2/drop values.

Original pilot namespaces: P2=99000000,P3=99010000,P4=99020000, increasing balanced trial IDs, interleaved32EN32FI per arm over9books. All three comparisons use fixed step96 A2main192. The saved A0/A2pilot64 positive control must pass. Main requires some Holm3 p<.01 and remains unrun in this delivery; never replace it with pilot/reference counts. Validation seed2026102999 selects20 independent checks then16 byte replays. Exclusive-create packet files prevent replacement. Each fresh packet records plaintext,key,events,donor/window provenance and scores.

Worker commands are logged as exact jobs in generated/. One Python controller awaits one `node --single-threaded --v8-pool-size=1` child; numerical and UV pools1; TMPDIR and cache live under task generated/. Read guard blocks Eye/private/step98/95 research paths. IO receipts hash actual imported code/source files. PROVENANCE consolidates all audited research reads, including initial exact-path inspections; GENERATED_MANIFEST records bulk bytes and SHA. Runtime logs/timing/audit append order can differ; packet lines must match bytes exactly. Historical source/solver/score files remain untouched.

`deliver.py ledger` is a delivery-only operation, not a plant replay: it folds present pending fragments once, updates the existing map node and five-sentence summary, then removes fragments. Delivery checks after staging compact owned files only:

```sh
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
python -B scripts/check_artifact_budget.py
```

Fetch origin/main before delivery; if another lane advances main, pull with rebase and push again. No research publication/posting is authorized by Git delivery.
