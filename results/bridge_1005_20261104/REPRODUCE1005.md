# Reproducing step 1005

Use Python 3.12, clang++ with SQLite3, and the explicitly pinned historical
synthetic files listed in PINS1005.json. No private fixture, Eye ciphertext,
game installation, login, or other lane write is required. All new seeds are
1005xxxxxx. Source copies and all outputs belong only to this task.

From this checkout with an empty owned generated folder:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_setup.py
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_build.py
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_sparse_build.py
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_sparse_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_pilot.py
```

If and only if PILOT1005.json says BRIDGE_SAME_WALL, run:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/bx1005_bridge_lengths.py
```

After the diagnostic children finish, run bx1005_cross_controls.py (post-pilot filter verification), then bx1005_recount.py and bx1005_finish.py. Finally run bx1005_compact.py to format numeric vectors on single lines without changing any JSON values. Setup uses byte-identical owned
copies for historical replays. Reproduction must update the accounting START
constant to the new UTC run start; scientific inputs and settings remain fixed.
Numerical caps give different node totals on different loads/machines. Exhausted
answer sets and physical witnesses, rather than wall-capped nodes, are the
portable checks. Scripts reject duplicate call names, preserving earlier outputs.

The table spills to SQLite under generated/spill. A capped insertion transaction
rolls back on close, so its final file size can be much smaller than its charged
peak row budget; the frozen charge is key bytes + path bytes + 48 per row.
This estimated disk charge and the actual retained file size are distinct.
The manifest seals every retained generated file; bulk inputs, outputs, binaries,
spill stores and caches stay ignored. No bulk plaintext or executable is staged.
