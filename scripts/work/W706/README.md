# W706 scripts

Exact consistency checker with independently verified certificates for W675 cut tables (see notes/work/WORK_W706.md).

Build (clang++ 17+ or g++):
    clang++ -O3 -march=native -std=c++17 -D_CRT_SECURE_NO_WARNINGS cert3.cpp -o cert3.exe
    clang++ -O3 -march=native -std=c++17 -D_CRT_SECURE_NO_WARNINGS vcert.cpp -o vcert.exe

- `cert3.cpp`  search (unit propagation + failed-value probing + min-domain branching); writes a branching-skeleton
  certificate (`B r c` / `K k` / `X`, preorder). stdin: `n nR m nP cap`, readers, per-reader domain, m actions,
  panels. argv: skeleton path, value ordering flag (1 = by probe advance).
- `vcert.cpp`  independent verifier: physical decks, recomputes legal actions from the menu and the safety flag,
  re-derives the closure of four rules at every node. `vcert.exe input skeleton safe cap`.
- `lib3.py`    driver (search, then verify if closed, or physical replay if open); `verify.py` replay/legality.
- `toys3.py`   1,000-toy exhaustive oracle (seed 70600); uses `toys706.py` (toy truth) and `w706lib.py`.
- `calib3.py`  `python calib3.py 64 95 fresh` QC EN27/FI30 calibration on fresh banks.
- `eyes3.py`   `python eyes3.py primary|secondary|followup 27` eye rows, contradiction checks only
  (`W706_CAP`, `W706_VCAP` env override the 10 s caps; follow-up used 30/120).
- `summ3.py`   summaries; `mkmanifest.py` certificate SHA-256 manifest.
- `cert.cpp`, `cert2.cpp` development only (explicit proofs; backjumping); not used for any reported verdict.

`src/` (not republished) is W685's working layout: scripts/work/W685/*.py, results/work/W685/* as src/res685/,
W675 results as src/res675/, W675's `trie0.in` as src/w675/trie0.in (SHA-256 3c545de2...b274b3d, as in W685),
plus the messages.json and Kalevala texts W685 used.
