# Sites-withheld reader continuation, step 1838

**Readable synthetic English appeared on the 840-letter control. The 48-hour job did not qualify.** The reader restored state from disk. Both measures failed to forecast the control finish within the required factor of three. Both English decks at 855 letters and both at 720 stayed outside the pilot. Their closed fractions and projected finishes remain unmeasured. [Stage 2](../results/statecont_1838_20261126/STAGE2.json) · [Decision](../results/statecont_1838_20261126/STAGE3.json)

| Date | Step | Solver and version | Known letters and result | Budget |
| --- | --- | --- | --- | --- |
| 2026-11-26 | 1838 | L1249 letter-unit, 83 cards, 27 sites withheld, `c97c7f58c` / CaDiCaL 3.0.0 | 840 control read. Forecast failed. 855 and 720 pilot gated. | 450 CPU s uninterrupted ceiling. Four 45-CPU-second targets in the repaired control. |

## Checkpoint and replay

Pinned the 1822, 1830 and 1832 English inputs and verified one known key through all nine messages and 1,027 symbols in both directions. Steps 1822, 1830 and 1832 restarted exact solves. Step 1829 kept portable proofs and proposals for the sites-supplied W4 reader and showed no final-third gain. The ledger and map contained no earlier kept-state or calibrated forecast test for this reader. [Pins](../results/statecont_1838_20261126/STAGE0.json)

The old continuation kept the first pending release and its hint, rebuilt the full transport encoding, and lost native clauses, branching heuristics, and caches. A fresh worker also lost the live prefix solver, query cursor and tried-scope records. The wrapper saves the native solver arena at a limited-solve boundary with the outer release cursor, queries, and live formula builder. The format uses the pinned PySAT binary and the Darwin memory layout. The separate finite check matched six resumed search steps, with identical conflicts, decisions, propagations, restarts and clause counts. [Native check](../results/statecont_1838_20261126/NATIVE_CONTROL.json)

The untouched reader read in 153.56 search CPU seconds. The repaired continuous and four-chunk runs returned different legal keys. They took 176.01 and 181.95 search CPU seconds and both read all 1,027 letters. Four move rows differed. The reset deck, reader sites and all decoded letters matched. The pre-repair watchdog stopped the first chunk before its snapshot. The repair reserved separate overhead and used 512-conflict safe points with the 12-second awake ceiling in both arms. The matched shuffle was proved keyless at reset. [First attempt](../results/statecont_1838_20261126/STAGE1_CONTROL.json) · [Repair](../results/statecont_1838_20261126/STAGE1_REPAIR.json)

## Progress calibration

| Chunk | Search CPU s, cumulative | Closed scope mass | Root log-volume reduction | Projected finish, CPU h | Peak footprint, GiB | Snapshot disk, GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 55.93 | 0 | 0 | — | 2.26 | 1.95 |
| 2 | 102.36 | 0 | 0.00016759 | 169.664 | 3.50 | 2.59 |
| 3 | 148.02 | 0 | 0.000341011 | 120.570 | 2.61 | 3.03 |
| 4 | 181.95 | 0 | 0.140805 | 0.359 | 2.73 | 0.00 |

The nominal first two marks were 25% and 50%. Native safe points moved the samples to 31.8% and 58.2% of the continuous finish. Each of the three restarts restored the native counters before another solve. Closed scope mass is the union of release patterns ruled out by exact cores under a uniform hold/open measure. It stayed zero because this control closed no release scopes. The repair proxy tracks permanent exclusions from physical one-hot domains as a fraction of their initial log volume. Its first finish estimate was undefined and its second was 169.66 CPU hours. The fourth-row projection is the formula value at the observed finish.

The UTC start was 12:27:40 and the closeout used 24.77 awake minutes. Reader children used 884.13 CPU seconds including startup and checkpoint overhead, with the 5 GiB pre-exec footprint limit. All disk checkpoints were removed. Kept 1.56 MiB of inputs, assets and traces for reproduction. All access was synthetic and the recovery gate earned zero credit. [Closeout](../results/statecont_1838_20261126/CLOSEOUT.json)

NEXT: Test disjoint physical-key branches on synthetic decks to see whether certified branch closures predict finish time.
