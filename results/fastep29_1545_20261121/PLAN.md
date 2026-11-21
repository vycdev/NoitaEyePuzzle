# FASTEP29 benchmark freeze

Use the same L1249 puzzle, 29 cards, supplied floor readers, roots, ordered clauses,
phase hints, seed 1409, 240-conflict calls, certificate blockers and C1 as in the
step 1543 pins. Each run starts a single solver from scratch and keeps it alive
between calls. The 400 EN1 profile spent 95.76% of wall time
inside CaDiCaL. The only candidate change is the build of that library.

The accepted build is `pgo-lto` from the pinned PySAT 1.9.dev17 archive
with its bundled CaDiCaL 3.0 patch. Core flags are `-O3 -mcpu=native -DNDEBUG -DQUIET -DNCLOSEFROM -DNBUILD -fPIC -flto -fprofile-instr-use=generated/fp1545/native/p3.profdata`.
The local module `generated/fp1545/native/pgo-lto/pysolvers.cpython-312-darwin.so` has SHA-256 `5a15fb41b0b386b0e531503d0c45c820f2fc0754ae6ee3de09adaad3eaf996f9`.
Stage 2 gives the source pin, compiler, native and candidate call comparisons and
all ten exact seven-card enumerations. If used, profile-guided training ran only
on opened 360 P3 and is pinned in TRAINING.json.

| Run order | Root | Arm | Awake cap |
| --- | --- | --- | --- |
| 1 | 360 P1 | Installed native load control | 600 s |
| 2 | 360 P1 | Accepted build | 600 s |
| 3 | 400 EN1 | Accepted build | 2,900 s |
| 4 | 1528 EN1 | Accepted build, if the full cap fits | 3,700 s |

All caps start at child launch. Every run allows up to 400 distinct certificates
and uses the same frozen C1 selection rule at close. For both English walls
retain the controller's 1,200-second post-certificate collection limit. Seal the pool and choice
before grading. A valid read needs a legal key replaying all nine messages and
at least 1,007 of 1,027 correct characters. P1 needs all 1,027. Any C1 pick below
1,007 is wrong. Compare the first certificate's full key and nine plaintexts
to the archived witness and require the same certificate order where the
archived pool overlaps. Compare all overlapping native and candidate P1
trace calls through the earlier stop. Require the native P1 load control to
reproduce the archived first witness and pass C1 before launching the candidate.
Require candidate P1 parity before launching the English benchmark. Stage 4 uses
the same first-witness and C1 checks as 400 EN1.

Use the launch-to-first-certificate times. Subtract process startup and formula
setup from both current and archived native P1 times and divide current by archived
to estimate the load factor. Multiply the archived native 400 EN1 post-setup
time by that factor and add the measured Stage 1 native 400 EN1 setup. Divide
that estimated native time by the current candidate 400 EN1 time. Success requires
at least 2.00 on this ratio, first-witness identity and a valid C1 read with zero
wrong picks. Also report unadjusted ratios and the P1 load factor. P1 is a load
proxy for a historical English run.

Use the 4 GiB watchdog, at least 6 GiB free disk, and one thread in each sequential
benchmark child. All cases were opened synthetic practice puzzles. No new gate
credit accrues. [Input pins](../randdec29_1543_20261121/INPUTS.json)
· [Archived benchmark references](BASELINE.json) · [Stage 2](STAGE2.json)
