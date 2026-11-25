# JOINTSITES 1789 · Joint reader banks at 840 letters

**Readable practice text appeared. Joint fitting covered 6/6 fresh banks, up from 2/6 in step 1788. V4w read 1/6 holdouts exactly.**

The 840-letter list covered **6/6** supplied-prefix banks and **6/6** full-message used-site banks on the fresh panel. The gate uses full-message coverage, as in 1788. The ranked list contained at most **12,960** banks. The fitter places readers jointly under cyclic non-adjacency, refits neighbours when a move conflicts, and tries swaps and common-offset shifts. It ranks candidates by the frozen pair score plus the frozen path correction at weight 1.

All 15 earlier decks and both letter shuffles matched their recorded packet hashes. A fresh known key replayed all nine messages. The fitter matched brute force on **10** small decks. The independent scorer also agreed on 30 full-size banks within 4.8e-11. The native port had initially resolved one floating-point tie differently. Matching Python’s compensated addition corrected it before the full calibration. [Replay](../results/jointsites_1789_20261125/STAGE0.json) · [Audit](../results/jointsites_1789_20261125/CORRECTNESS.json)

Development covered **14/15** prefix banks and **12/15** full banks. The planted bank led on **5**, a competitor tied or won on **10**, and **0** were search misses where the planted score was higher. 2 full-bank misses involved a suffix-only reader. 6/6 deliberate shifted starts improved their objective and 6/6 returned the planted bank at rank one. The earlier Finnish deck with twelve sites shifted by +11 reached rank one in the whole search. That earlier layout alone moved from 667.76 to 977.95 and still missed the planted bank.

| Development deck | Prefix/full rank | Best − planted | Changed readers (840 counts) |
| --- | ---: | ---: | --- |
| dev-en-1 | 63/— | +9.157 | z (0), k (9) |
| dev-en-2 | 35/35 | +0.151 | j (1), q (1) |
| dev-en-3 | 2/2 | +4.237 | v (10) |
| dev-fi-1 | 1/1 | +0.000 | — |
| dev-fi-2 | 23/23 | +5.580 | d (3) |
| dev-fi-3 | 93/— | +4.230 | g (0), b (1), d (1) |
| en-archive | 13/13 | +6.827 | b (4) |
| hold-en-1 | —/— | +34.346 | q (1), x (4), j (5), v (5), b (7), y (12) |
| hold-en-2 | 1/1 | +0.000 | — |
| hold-en-3 | 191/191 | +2.231 | x (2) |
| hold-fi-1 | 1/1 | +0.000 | — |
| hold-fi-2 | 1/1 | +0.000 | — |
| hold-fi-3 | 1/1 | +0.000 | — |
| pilot-en | 55/55 | +15.937 | v (8), d (32) |
| pilot-fi | 15/15 | +6.946 | d (2) |

The score comparison shows where the likelihood prefers a different bank. Across development and holdout, 0 changed leaders had certified full replay with the planted move rows and a legal reset. The independent single-move path check found 0 exact contradictions. Exact feasibility under other legal move rows remains open. [Development](../results/jointsites_1789_20261125/DEVELOPMENT.json) · [Exact path checks](../results/jointsites_1789_20261125/DIAGNOSIS.json)

| Fresh deck | Prefix/full rank | Best − planted |
| --- | ---: | ---: |
| fresh-en-1 | 1/1 | +0.000 |
| fresh-en-2 | 294/294 | +3.784 |
| fresh-en-3 | 10/10 | +6.675 |
| fresh-fi-1 | 571/571 | +12.418 |
| fresh-fi-2 | 68/68 | +3.695 |
| fresh-fi-3 | 428/428 | +9.170 |

The fresh letter shuffles contradicted the common reset. Their fallback ranks omitted the planted banks and showed no enrichment (EN 0.709 and FI 0.580, one-sided). The shuffle timer was extended on development with the search and score fixed. The holdout list hashes reached origin before grading. [Freeze](../results/jointsites_1789_20261125/POWER_FREEZE.json) · [Grades](../results/jointsites_1789_20261125/STAGE1.json)

| V4w case | Decision | Banks | CPU s |
| --- | --- | ---: | ---: |
| dev-en-3 | root survived, rank one only | 1 | 9.09 |
| dev-fi-3 | root survived, rank one only | 1 | 9.10 |
| fresh-en-1 | certified exact | 1 | 1305.23 |
| fresh-en-2 | awake limit | 1 | 2711.42 |
| fresh-en-3 | awake limit | 1 | 2053.51 |
| fresh-fi-1 | root survived, rank one only | 1 | 9.34 |
| fresh-fi-2 | root survived, rank one only | 1 | 9.07 |
| fresh-fi-3 | root survived, rank one only | 1 | 9.02 |
| fresh-shuffle-en | proved keyless | 1 | 8.77 |
| wrong-bank-list | proved keyless | 6 | 52.23 |

The v4w gate required four exact fresh reads and keyless controls. The controls had zero keys. Each certified key passed an independent nine-message re-encryption. [Reader receipts](../results/jointsites_1789_20261125/STAGE2.json)

The remaining awake time allowed rank-one root checks on 5 cases the main round-robin had yet to reach. [Closeout roots](../results/jointsites_1789_20261125/STAGE2_CLOSEOUT_PROBES.json)

UTC start was **17:19:51**. Stage 0 finished after 174.1 awake seconds. Bank grading finished after 6418.5. Copied 5 compact long-job receipts, with 0 certified 57-card replays and jointpair_1746 accepted. All fitting used synthetic inputs. [Long-job status](../results/jointsites_1789_20261125/STAGE3.json)

The single worker used guarded memory limits of at most 5 GiB. The reader kept its nineteen proposal starts and separate 1,500-CPU-second reading allowance. Compact coordinates and timing receipts are retained for replay. [Reproduction](../results/jointsites_1789_20261125/REPRODUCE.md)

NEXT: Build a sound prefix test spanning multiple moves to reject wrong banks before the full v4w reader.
