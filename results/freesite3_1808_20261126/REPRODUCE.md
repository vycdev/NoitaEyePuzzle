# Replaying step 1808

The Stage 0 receipt pins the step 1805 code, rule files, certificate, masked inputs, bank lists and native dependencies. The frozen step 1805 files in commit `e0be0c21c` are the source of the correctness replay and the site-only oracle settings. The oracle inputs change one site singleton each and retain every other menu, the move hints and the reset hint. Stage 1 records the altered masks and their original bank support.

Use the Mac Python 3.12 environment with PySAT and NumPy. For a new execution, use an unused task directory and set the start UTC in the copied runner at launch. Preserve the archived receipts. The historical synthetic inputs referenced by those receipts must be present at their pinned paths. Frozen native assets come from the step 1805 workspace and retain their recorded bytes.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fs1808_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fs1808_run.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fs1808_run.py diagnosis
```

The separate short-path check uses all 83 locations for every letter except the zero rotation anchor. It forces the disputed site and preserves the exact L1249 move law and cyclic separation. It uses the 24-clock shared-history horizon and keeps every path with at most one nonzero-letter update, plus equal-glyph paths with two or three such updates. An unsatisfiable formula rules out a legal key under the forced site. A satisfiable relaxation leaves full-packet feasibility open. The full reader check retains the 1805 menus. The supplied-move diagnosis keeps the corrected site menus and fixes the planted synthetic move rows for a separate read.
