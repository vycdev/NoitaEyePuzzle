# Step 1950 · 2026-11-27

Both practice decks read correctly when the reader positions and the space move were supplied, and all six matched controls were ruled out at that rung. With just the space move supplied, the solver ran out of time on both decks without finding a key, so the more difficult trials and the independent panel stayed closed.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1950 site-hit replay | 1 | All occurrences of a glyph can jointly constrain its reset position. | Replay the four pinned plants and shuffles, count the exact reset matches given their motion, validate the new solver against independent physical enumeration. | **PASS.** 918 distinct cells and 1,487.299 nominal bits per plant, with 413.899 exact bits conditional on sites and motion. All 1,024 wrong keys failed after at most five hits. 30 exact-count and two existence toys agreed. All 36 supplied-key messages replayed. [Intake](../../results/sitehit_1950_20261127/STAGE0.json) · [Validation](../../results/sitehit_1950_20261127/STAGE1.json) |
| 1950 site-hit ladder | 1 | Exact site hits can recover the reset deck with supplied sites and move, then recover the reader bank with the move alone. | Run the two development plants and their W4, L1249 and shuffle controls at each rung. | **PASS at A, UNCLEAR at B.** Both plants read 1,027/1,027 at A with one exact key each; all six controls exhausted keyless. Rung B capped both plants at 600 CPU s with zero keys found. All six B controls also capped with zero keys, and the ladder stopped before C and D. [Report](../SITEHIT_20261127.md) · [Ladder](../../results/sitehit_1950_20261127/STAGE2.json) |

| Date / step | Solver and law | Letters | Result | Budget |
| --- | --- | --- | --- | --- |
| 2026-11-27 / 1950 | sh1950-v1, Separator16 | A 0, B 0, C 120, D 0 | A labelled sites and move supplied, 2/2 exact. B move supplied, 0/2 and zero keys found. C and D with all key components withheld stayed closed. Held-out recovery 0 attempts. | 600 solver CPU s per case, two workers. |
