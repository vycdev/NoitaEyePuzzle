# Spaces-only refutation with the move withheld · Step 1980

**The 12-cell withheld-move join disproved 3 of 40 wrong schedules in 120 CPU seconds per guess.** The supplied-move solver disproved 20 of 40. Both withheld-move decks fell below the pilot target, and the pooled 7.5% triggered the early stop. The nine-cell benchmark, fresh-plant stage and Eye portfolio arithmetic stayed closed. [Frozen protocol](../results/spacerefute_1980_20261128/FREEZE.json) · [Plant receipts](../results/spacerefute_1980_20261128/STAGE2_K12_PLANTS.json)

| Opening depth and solver | English | Finnish | Near misses | Random survivors | Median / 90th percentile CPU seconds per proof | CPU seconds per proof including caps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 cells, move withheld | 2/20 | 1/20 | 0/20 | 3/20 | 2.521 / 2.533 | 1,485.63 |
| 12 cells, move supplied | 10/20 | 10/20 | 1/20 | 19/20 | 0.0173 / 0.0952 | 120.83 |
| 9 cells, both arms | — | — | — | — | — | — |

The withheld and supplied arms capped on 37 and 20 wrong guesses, respectively. Both arms also capped on both true schedules at 12 cells. Independent forward and inverse replay verified legal keys for both true schedules at both depths. The Stage 0 binary runs reached their caps at both depths. The 36-cell full-pattern replays recovered all 1,027 characters on each deck after one shared renaming in 175.55 and 34.08 process CPU seconds and re-encrypted every message. Complete key sets agreed on all 24 toys, eight each with zero, one or multiple keys. No spaces-only run in the plant panel produced a key. [Intake](../results/spacerefute_1980_20261128/STAGE0.json) · [Toys](../results/spacerefute_1980_20261128/TOYS.json)

Every near miss moved one or two spaces on distinct shared-prefix cells. All wrong guesses survived the step 1967 filter on their practice sheet. The random draws were uniform among survivors outside the near-miss pool. The legacy English plant starts with a space, so the word-length rule excludes its true schedule at both depths. The panel included it as a separate positive control. The supplied arm also enforced nonadjacent reader sites, while the withheld join kept step 1966's distinct-site rule. The two rates measure the full solver configurations. [Frozen guesses](../results/spacerefute_1980_20261128/GUESS_SETS.json)

The matched controls completed 108/168 trials. The withheld arm disproved 2 W4 and 2 shuffled cases. The supplied arm disproved 8 W4 and 5 shuffled cases. 91 completed runs hit the CPU cap. The three-hour awake limit left 60 control trials unfinished. [Control receipts](../results/spacerefute_1980_20261128/STAGE2_K12_CONTROLS.json)

All three withheld proofs came from crib-board closure, which emptied a move destination's source domain in about 0.003 CPU seconds per case after startup. On the 40 wrong guesses, CaDiCaL accounted for 4,138.92 of 4,456.89 process CPU seconds (92.9%). Building and extending the formula took 125.54 seconds (2.8%). The remaining 192.43 seconds include startup and the tail after the last samples. The last snapshots place all 37 caps at the 44-cell horizon with no relaxed key recorded. The supplied solver spent 2,336.36 of 2,416.57 seconds (96.7%) tracing glyph paths. [CPU breakdown](../results/spacerefute_1980_20261128/STAGE2_K12_PLANTS_SUMMARY.json)

The run started at 02:16:03 UTC and reached closeout after 177.57 awake minutes. All solver input was synthetic. Local storage retains the CPU launcher, the supplied-move executable and two nine-cell synthetic openings for a resident move-domain closure follow-up. The tracked receipts hold the remaining results. [Closeout](../results/spacerefute_1980_20261128/CLOSEOUT.json) · [Reproduction](../results/spacerefute_1980_20261128/REPRODUCE.md)

NEXT: Measure branch pruning from a single resident move-domain closure pass over ranked nine-cell parents on fresh synthetic decks.
