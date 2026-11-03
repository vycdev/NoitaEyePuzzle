# Step 987: static Eye placement-counter retry

This code only reads the owner's pinned Noita programs. It never runs them and
never extracts or uses the Eye message arrays. All temporary and bulk files go
under `results/eye_counter_retry_987_20261103/generated/`.

Use `/Users/vycdev/eyeloop/venv/bin/python -B`. The shell's `python` name was not
available despite the environment description. The fixed research start and
3.5-hour monotonic guard in `common.py` intentionally prevent a future run from
silently extending this authorization. A future replay needs a newly authorized
window and a new output directory; preserve these receipts.

Run exactly one analysis job at a time:

1. `setup.py` verifies five game files and ten reused-tool hashes. The tools under
   step 983 remain read-only. No downloads or installation are needed.
2. `discover.py october` builds independent sweep and recursive instruction maps.
   Recursive roots include the entry, every direct target, relocation pointers,
   exports and available exception metadata. `CODE_COVERAGE.json` lists every
   linear-only region as delta/length pairs to stay within the artifact budget.
3. `census.py october`, then `controls.py`. Backwards def-use handles registers,
   pointer adjustments, EBP-local spills and push/pop copies. A CFG join companion
   prevents a bypassed textual assignment from proving the wrong type. An
   initial origin pass and at most two interprocedural rounds seed Game argument
   contexts and return values. Such a seed proves a possible Game context, not
   that every caller of a generic function supplies Game.
4. `ghidra.py import`, then separate `rtti`, `functions`, `references` and optional
   `parameters` invocations, finally `export`. Only the requested analyzer group
   runs, with one active CPU, serial GC and one Stack analyzer worker. Each phase
   saves and exports a checkpoint. The default analyzer set is never run.
5. `discover.py current`, `census.py current`, `controls.py`. The current census
   uses its own program bytes and discovery maps, not October writer matches.
6. `lifecycle.py BUILD` records direct callers, function-pointer slots, bounded
   reverse call paths and Lua name/function registration candidates. A string
   beside a call is a candidate label, never lifecycle proof on its own.

Bulk instruction maps, function C exports, Ghidra projects and logs are ignored.
Only compact candidate instructions, counts, pins and receipts are committed.
Known object layout is an observation from the singleton path, not an RTTI name.
UNKNOWN accesses, indirect dispatch and unsupported copies remain explicit.

After the native graph passes, run `event_tables.py`, `lua_sources.py`,
`semantics.py`, `evidence.py` and `watch.py`. The exact Lua macro parser follows
cached imported function pointers in callee-saved registers. The independent
Ghidra C pairs in `evidence.py` protect against neighbouring binding guesses.
`compact.py` then writes lossless candidate tables; `common.unpack_records` and
`load_census` restore ordinary dictionaries. A row contains a presence-bitmask
and values in column order, with optional per-column dictionaries. The round-trip
hashes in `PACKING.json` preserve missing keys as well as explicit nulls.

`manifest.py` pins the ignored bulk and final source after analysis stops.
`housekeeping.py` folds only pending IDEAS rows and updates the existing map node;
it does not inspect the protected other-lane research products. Run the standard
map builder/tests and staged artifact check before the requested commit/push.
