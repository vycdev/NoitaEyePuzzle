# Reproduce step 2025

Use Apple Silicon macOS, Apple Clang with C++20, and Python 3.12. In an isolated replay checkout, carry over the local synthetic archives named in [intake](STAGE0.json) and the pinned public books. Keep the committed receipts in the original checkout and set aside their copies in the replay checkout. The run reads the pinned step 2021 bank binary, its two generated includes and its prior from the sibling lane 1 result folder. It uses that binary directly for the three size-16 archives. The local adapter widens the input check for the size-11 archive and leaves the bank code intact.

From the repository root, with a fresh start receipt:

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=scripts python -B -c 'import sr2025_run as s; s.environment(s.WORK / "tmp"); s.start_clock(); s.intake()'
python -B scripts/sr2025_pilot.py freeze
python -B scripts/sr2025_pilot.py pilot
python -B scripts/sr2025_audit.py
```

The [freeze](FREEZE.json) gives each file pin, seed rule, schedule sampling scheme and gate. [Packet pins](STAGE1_PACKETS.json) identify the generated development sheets. The root input contains a mode and CPU/awake limits, then a per-body count and that many glyph/flag pairs. Tails are omitted. The paired bank input keeps all glyphs, the supplied move, shared decision order and exact same query bits. The separate evaluator packets for new sheets only support the controller's truth and replay comparisons. Read them from the retained ignored directory when replaying locally.

Native timings vary. Running an archived wire directly requires replacing its absolute awake deadlines with a future `CLOCK_UPTIME_RAW` timestamp. Preserve all other fields. The [retention manifest](RETAINED.json) pins the curve wires, native outputs, rebuilt solvers, evaluator files and all toy inputs.
