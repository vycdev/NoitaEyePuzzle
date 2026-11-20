# SATPORT29 · Step 1534 freeze

Test L1249 with 29 cards, 27 symbols and supplied floor readers on already graded synthetic practice messages only. This is a development comparison. The owner recovery gate and the Eye Messages stay outside this run.

| Root | Source | Role | Stage 1 wall cap | Stage 2 wall cap |
| --- | --- | --- | ---: | ---: |
| 391 EN0 | Step 1528 fresh EN0, 391/1,027 known | Miss | 600 s | 1,200 s |
| 400 EN1 | Step 1520 fresh EN1, 400/1,027 known | Miss | — | 1,200 s |
| 360 P3 | Step 1530 P3, 360/1,027 known | Miss | — | 1,200 s |
| 360 P1 | Step 1530 P1, 360/1,027 known | Hit | 600 s | 600 s |
| 400 EN0 | Step 1520 fresh EN0, 400/1,027 known | Hit | — | 600 s |
| 360 shuffle | Step 1530 P3 matched suffix shuffle | Control | — | 1,200 s |

Use the frozen 1493 E+P builder and unchanged archived root and packet bytes. Export its ordered clause list as little-endian signed 32-bit literals with a zero ending each clause. The accompanying map gives key, emitted-letter and phase literals. Stage 0 must match the exhaustively enumerated physical key/text sets on ten seven-card toys for each tested backend, accept a pinned 29-card plant on CaDiCaL 1.9.5 and Kissat 4.0.4, reject a legal prefix-preserving wrong row under the other true key settings, and independently replay the archived P1 certificate on all nine messages. Exact file hashes, counts, export hashes and checks are in [STAGE0.json](STAGE0.json).

Stage 1 starts with CaDiCaL 1.9.5 on P1. A missing replay-verified certificate stops the pilot pending a demonstrated harness fix. Once this reproduces, run Kissat 4.0.4, CaDiCaL 3.0, MapleChrono and Glucose 4.2 on 391 EN0. An unexpected backend crash permits one Lingeling pilot if it fits alongside the main panel. Run Stage 2 with up to three pilot certifiers in the listed order, or Kissat and CaDiCaL 3.0 when none certifies. Lingeling is first to drop for time, then the third backend, then the 400-letter hit. A dropped hit cannot count as kept.

Use PySAT 1.9.dev17 from the existing virtual environment. Apply E+P's phase literals where supported and its seed 1409 on the two CaDiCaL versions. Use each backend's native search and defaults otherwise. Kissat has no phase API here and starts a fresh solver with the identical export plus accumulated text blockers after each certificate. Other backends incrementally append the same blockers. Search time includes loading the export, decoding and replay. Bound each solve by wall time and a sampled 4 GiB RSS watchdog, with at most two single-threaded workers, at least 6 GiB free at launch, a 2,400-awake-second Stage 0 cap and a 12,600-awake-second whole-run cap. Reap each child.

Keep up to 400 distinct legal texts per backend and root in encounter order. All counted models must independently re-encrypt all nine messages. Select with the frozen C1 rules and archived tables before grading against the archived synthetic answers. Report certificate count, first-certificate seconds, best correct out of 1,027, and C1 pick or abstention per run. The shuffle is silent if it completes or caps with no readable text by the historical four-gram floor of −2.46 and C1 abstains. A C1 pick below 1,007 correct on a plant or any C1 pick on the shuffle is a wrong pick. A backend passes if it has at least 1,007 correct in its pool on at least two misses, makes zero wrong picks, C1 keeps both hits at 1,007 or better and the shuffle is silent. The 3× lead requires both hits kept and both first certificates at least 3× faster than archived E+P. Record per-hit ratios and exactness separately.

Comparison clocks use the historical E+P worker starts from the published grades. The 400-letter hit and miss both come from the fresh step 1520 panel. The opened step 1520 EN1 was also a hit, so its identifier alone is ambiguous across panels.

Run from the repository root with `~/eyeloop/venv/bin/python -B scripts/sp1534_controls.py export`, then publish this plan and use `~/eyeloop/venv/bin/python -B scripts/sp1534_run.py run`. Use fresh owned working storage for a separately authorized rerun.
