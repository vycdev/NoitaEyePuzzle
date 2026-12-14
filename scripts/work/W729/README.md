# W729 scripts

Faster exact consistency checker for W675 cut tables with 30 readers, its calibration and the eye-row run
(see notes/work/WORK_W729.md). The verifier is W706's `scripts/work/W706/vcert.cpp`, used unchanged.

Build (clang++ 17+):

    clang++ -O3 -march=native -std=c++17 -D_CRT_SECURE_NO_WARNINGS cert5.cpp -o cert5.exe
    clang++ -O3 -march=native -std=c++17 -D_CRT_SECURE_NO_WARNINGS ../W706/vcert.cpp -o vcert.exe

- `cert5.cpp`   search: same closure and skeleton certificate as W706 cert3 (`B r c` / `K k` / `X`), with lazy
  per-panel transport (committed slots + pending actions), reversible incremental probes and duplicate-panel removal.
  argv: skeleton path, value order (1 = probe advance), branching (2 = live actions / blocked panels, used here;
  0 = cert3's rule, which reproduces cert3's certificates byte for byte).
- `cert4h.cpp`  development only: cert3 with a branching-heuristic switch.
- `lib5.py`     driver (cert5, then vcert if closed or a physical Python replay if open); needs W706's `verify.py`.
- `toys5.py`    1,000-toy exhaustive oracle, seed 72900 (needs W706 `toys706.py`, `verify.py`).
- `tamper5.py`  tamper tests of vcert on cert5 certificates.
- `mkdev.py`, `mkdevm.py`, `runpk.py`, `runpar.py`  development packets (published banks <= 95 only) and timing.
- `calib5.py`   frozen calibration: cell A (W685 cell 3 = QC FI30, banks 96..127) and matched cells M(m, flag).
  Run in a folder with W685's `partA.py`, `w685lib.py`, `kal_en.txt`, `kal_fi.txt` (data/reference_texts Kalevala).
- `eyes5.py`    the 34 thirty-reader rows, gated by `out/calib5_verdicts.json`; contradiction checks only.
  `trie0.in` is regenerated job-locally with `python -B scripts/work/W675/legal.py`, `windows.py`, `trie.py` in a copy
  of the repository layout with `generated/work_W675/product0.json` = `results/work/W675/product.json`
  (SHA-256 3c545de2...b274b3d after CRLF -> LF).
- `followup5.py` declared follow-up: 600 s re-verification of saved certificates that timed out at 45 s.
- `summ5.py`, `mkmanifest5.py`  summaries and the certificate SHA-256 manifest.
