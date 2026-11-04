# Regenerate step995 without overwriting its receipts

Use Python3.12, numpy, OR-Tools and clang++ with C++17. Exact versions are in
DEPENDENCIES995.json. No additional package was installed. Historical inputs
remain at the exact read-only lane2 paths in PINS995.json; verify those hashes
before replay. Menus and framing are pinned there too. No Eye command exists
in this pipeline.

Use a NEW output name. Set the source reference to the original committed
reservation snapshot, not a later origin/main. Public book URLs, raw hashes,
normalized/collapsed hashes and selected IDs are in FRESHNESS995.json. Verify
new downloads against those hashes before claiming a historical replay.

```sh
export N1X995_RUN_NAME=naming_1x_995_replay_YYYYMMDD
export N1X995_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
export N1X995_SOURCE_REF=822ffa0007dcaf22e855a4077d6873535b9935c4
P995=/Users/vycdev/eyeloop/venv/bin/python
"$P995" scripts/n1x995_stage01.py --pins
"$P995" scripts/n1x995_build.py
"$P995" scripts/n1x995_stage01.py
"$P995" scripts/n1x995_stage2.py
"$P995" scripts/n1x995_revision.py
"$P995" scripts/n1x995_menu.py
"$P995" scripts/n1x995_stage3.py
"$P995" scripts/n1x995_finish.py --decision
"$P995" scripts/n1x995_recount.py
"$P995" scripts/n1x995_report.py
"$P995" scripts/n1x995_bulk.py
```

Do not invoke the shared-ledger fold for a replay. No replay earns fresh gate
credit or Eye access. The decision helper stops if a fresh gate implementation
would be needed; it never opens Eye values. Captured capped node counts and
wall times vary with scheduling; exhausted reduced key sets and physical
witnesses must agree. Preserve every original call and seal.

Seeds: historical reduced controls992100000+i; anatomy/order995100000+100i+k;
initial variant controls995200000+v; initial pilots995210000+v; repaired
V1orderings995100000+100i+k; repairedV2seed995210012; wrong keyword samples
995221000+i; A4costplants995220000+i; adapter995290000; fresh sources
995300000+100j+i, keys995301000+100j+i, wrong openings995302000+100j+i,
nulls995310000+100j+2i+k. V1uses the32M-node Luby unit after repair.
Future/unused Eye-parent seeds are995900000+4j+i. They were never generated.

Every uniform call input and output is individually hashed in generated/CALLS995.jsonl.
BULK995.json lists SHA256 and size for all ignored owned inputs, outputs, books,
controllers, binaries and caches. It is made only after all log writers exit;
never redirect the final bulk command into generated storage.
