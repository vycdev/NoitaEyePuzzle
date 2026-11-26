# Step 1804 reproduction

Use the repository root on macOS with the Python 3.12 puzzle environment,
NumPy and clang++. The runner sets the task-local temporary directory and
limits numeric libraries to one thread. The checked-in frame supplies only
published message lengths, opening depths and practice copy geometry.
`SOURCES.json` records the public editions, exact download URLs and digests.
The runner restores missing source copies under `generated/forbid_1804/sources`.

Replay one rule's exact table and selected census length with the following
commands. Change `name`, `extra` and `limit` to match the intended receipt.
The raw native output uses hexadecimal restricted-growth strings and omits a
leading zero. The Python parser restores the length from each record. An
impossible length-L pattern contains at least one listed minimal contiguous
core, canonically relabelled within that core.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
import fb1804_run as task

name, extra = "front", False
limit, tables = task.tables_from(task.OUT / ("EXTRA_PATTERNS.json"
                                           if extra else "BASE_PATTERNS.json"))
compiled = task.build_native()
replay, capped = task.native_census(compiled, name, task.menu(extra)[name],
                                    limit, 2700)
assert not capped
assert {str(l): r["minimal"] for l, r in replay.items() if r["minimal"]} == tables[name]
PY
```

The Stage 0 archive replay and counter audit are exposed as
`check_archive()` and `counter_audit()`. The soundness and power cases use
separately tagged seeds. Published pilot decisions can be replayed with
`pair(language, index, extra)` and `census_windows()`, comparing packet
hashes and per-case window totals. These helpers use the run's local uptime
anchor for the safety bound. On a different boot or an expired run, patch
`start()` to return a fresh `start_awake` from `awake()` for synthetic-only
replay. The original receipts stay in place.

The Eye receipt already contains the frozen result and first witness per
excluded rule. Use its saved glyph windows to verify the examples. The live
measurement command is single-use and is unnecessary for synthetic replay.
