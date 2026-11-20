# Reproduce W4 E+P

Run from the repository root with Python 3.12 and the pinned PySAT CaDiCaL 3.0.0
extension. A clean replay needs the opened local W4 and scoring inputs pinned in
[FREEZE.json](FREEZE.json). The archived shuffle is rebuilt byte for byte from
local, graded synthetic inputs before its crib is shortened from 511 to 449
characters. All generated work goes under this result directory. Use a clean
reproduction checkout with the task's generated outputs and stage receipts
absent when measuring new timings.

1. Obtain the four original scripts with
   `git -C ~/code/NoitaEyePuzzle-lane3 show b06879a83:<path>`, using the paths
   in the freeze. Save each as `generated/original/w4ep1491_<suffix>.py` within
   this result directory. The four port patches transform those copies into
   the tracked scripts. Obtain the five original count and development
   receipts the same way, retaining only the exact filenames in the freeze.
2. Run `/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4ep1491_run.py stage0`.
   This counts the formula without storing clauses, then checks 12 finite
   toys, a suffix-only rejection, six full-size planted keys and archived
   certificates under the same encoding.
3. Run the same controller with `freeze`. Commit and push that receipt and
   the source before running `stage1`. Run `stage2` only if the pilot passes.
   Each solver gets only its synthetic packet, opening root domains and run
   settings. C1 is applied after the candidate streams are sealed. Cap-sensitive
   search results and memory samples can vary with host load.

The initial run counted the six plants together before rebuilding and counting
the shuffle. Pilot and panel budgets include formula construction. Each solver
child is single-threaded, reaped after its cap and watched at 4 GiB RSS.
