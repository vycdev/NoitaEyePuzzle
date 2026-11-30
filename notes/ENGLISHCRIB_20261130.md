# English Separator crib caps · Step 2122

**The fresh pilot failed.** cs2122-v1 read two of four English sheets and the
Finnish sheet exactly. All four controls were certified keyless at every size.
P38 and the Eye-screen price remained gated.

With the true sizes supplied, the frozen reader recovered all 1,027 cells of P37
EN1 at size 12 in 434.73 CPU seconds and EN2 at size 8 in 266.63. Both keys
re-encrypted nine bodies. P37 had spent its reader budget on restarts, with visits
of 30, 60, 120 and 240 seconds at each true size. [Supply ladder](../results/englishcrib_2122_20261130/STAGE1_SUPPLY.json)

## Formula builds and the watchdog

| Size | EN2 build CPU s | EN2 variables / clauses | FI2 build CPU s | FI2 variables / clauses |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 7.66 | 330,816 / 2,460,538 | 6.92 | 314,906 / 2,259,658 |
| 12 | 7.18 | 331,320 / 2,461,546 | 6.88 | 315,410 / 2,260,666 |
| 16 | 7.14 | 331,760 / 2,462,426 | 6.96 | 315,850 / 2,261,546 |

Crib anchors dominated build time, followed by suffix-window relations. EN2 completed
its initial formula at every size it started. Seven sizes stopped during a later
rebuild after satisfiable relaxations added anchors. Size 14 stopped before LRAT
and size 16 was never started. At size 15, eight completed builds used 75.10 CPU
seconds and native search used 2,345.05. P37 charged 2,423.44 against 887.30
allocated. EN1 certified seven wrong sizes in one build each. Its size 9 stopped
before LRAT and its true size 12 capped in search. Controls took one to three builds
per size. [Build phases and archived receipts](../results/englishcrib_2122_20261130/STAGE1.json)

The watchdog treated Apple Silicon's live task ticks as nanoseconds. An owned
test child registered 0.0200 CPU seconds in the original sampler, 0.8335 after
timebase conversion and 0.8537 when reaped. P37 therefore caught some overruns at
the following build or check guard, after the child CPU charge became available.
The pilot applies the 125/3 conversion before testing the live cutoff.
[Apple XNU task counters](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/bsd_kern.c)

## Opened crib features

| Sheet | Size | Spaces across nine cribs | Distinct letters / classes including space | Read | CPU s |
| --- | ---: | ---: | ---: | --- | ---: |
| P37 EN1 | 12 | 52 | 22 / 23 | no | 5,051.5 |
| P37 EN2 | 8 | 48 | 23 / 24 | no | 7,571.1 |
| P37 FI1 | 13 | 32 | 17 / 18 | yes | 1,751.0 |
| P37 FI2 | 15 | 36 | 16 / 17 | yes | 791.4 |
| P31 EN1 | 11 | 51 | 21 / 22 | no | 2,399.3 |
| P31 EN2 | 10 | 45 | 21 / 22 | yes | 295.1 |
| P31 FI1 | 9 | 38 | 18 / 19 | yes | 317.7 |
| P31 FI2 | 8 | 46 | 17 / 18 | yes | 878.5 |
| 2097 baseline EN1 | 15 | 54 | 22 / 23 | yes | 299.5 |
| 2097 baseline EN2 | 10 | 49 | 22 / 23 | yes | 111.1 |
| 2097 D1 | 10 | 55 | 21 / 22 | yes | 1,704.5 |
| 2097 D2 | 10 | 37 | 18 / 19 | yes | 313.6 |
| 2097 D3 | 9 | 62 | 22 / 23 | no | 2,398.4 |
| 2097 D4 | 16 | 35 | 18 / 19 | yes | 1,109.4 |

The English failures have more spaces and distinct letters than the P37 Finnish
reads. Successful English sheets overlap them on both counts, and the two P31
English sheets have identical class counts. The receipt gives every visible word
length, including cutoff fragments, and distinct trie-node counts. P35 stayed closed. [Crib table](../results/englishcrib_2122_20261130/STAGE1.json)

## Repair and pilot

cs2122-v1 gives the unchanged proof engine up to 95 CPU seconds per size, with an
independent LRAT check required for elimination. It then gives open sizes one
reader visit of up to 480 CPU seconds. Sizes that produced a satisfiable proof
relaxation go first, in increasing size, then the other open sizes in increasing
order. The entire sheet is capped at 2,400 CPU seconds with the size withheld
across 8–16 and 30 known cells per body. [Protocol](../results/englishcrib_2122_20261130/PILOT_PROTOCOL.json)

| Fresh pilot sheet | True size | Exact cells | CPU s |
| --- | ---: | ---: | ---: |
| EN1 | 12 | No key | 2,397.17 |
| EN2 | 14 | No key | 2,396.27 |
| EN3 | 8 | 1,027 | 822.78 |
| EN4 | 11 | 1,027 | 1,110.40 |
| FI1 | 12 | 1,027 | 616.80 |
| Tree-preserving shuffle | — | 9/9 sizes keyless | 264.16 |

Both missed English sheets reached their true sizes and capped there in a
480-second visit. Each had five sizes open after the proof pass. The opened
FI2 check read 1,027/1,027 in 427.70 CPU seconds. Opened W4, tree shuffle and
glyph shuffle were keyless at 9/9 sizes in 101.68, 174.81 and 103.28 seconds.
All exact reads re-encrypted nine bodies. The largest proof-slice overrun was
0.43 CPU seconds across 90 calls, and every sheet stayed below 2,400 seconds.
[Opened checks](../results/englishcrib_2122_20261130/STAGE2_CORRECTNESS.json) ·
[Sealed pilot grades](../results/englishcrib_2122_20261130/STAGE2.json)

Started at 06:57:55 UTC. Stage 2 took 87 awake minutes and the fresh pilot used
7,607.59 CPU seconds. After correcting a superseded calibration pin and restoring
the archived linker output name, all required P37 pins, the 37-cell toy and FI2's
archived key replay passed. The rebuilt CaDiCaL carries local Git and time metadata.
Timed proofs used the byte-pinned original. Retained the builds, protocol, six
pilot packets, evaluator, logs and witnesses. Removed CNFs and traces. Eye calls
and glyph loads were zero.
[Build replay](../results/englishcrib_2122_20261130/BUILD_REPLAY.json) ·
[Retained files](../results/englishcrib_2122_20261130/RETAINED.json)

NEXT: Test a reader that retains learned clauses across move sizes on the opened size-12 and size-14 pilot misses.
