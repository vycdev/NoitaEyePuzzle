# WIDTHSPEC — step1262, lane3

**The eyes' allowed widths remain unresolved.** The frozen pilot fails: W(4) versus C0nd separates only **3/10 EN, 2/10 FI**, below the required 8/10 in each language. Per the requested stopping rule, no main Eye placement or random-step sensitivity runs. **L1249's compatibility is untested**, not rejected or accepted. Neither a compatible W(s) set nor its smallest member can be supplied to the solver lanes.

| Law | Pilot separation EN/FI, out of10 | No-double row acceptance EN/FI |
|---|---:|---:|
| L1249 | 4/3 | 98.11% / 96.65% |
| W3 | 3/2 | 99.24% / 98.86% |
| W4 | 3/2 | 98.86% / 98.48% |
| W5 | 1/1 | 98.48% / 99.24% |
| W6 | 0/2 | 97.01% / 97.74% |
| W8 | 1/1 | 97.74% / 97.74% |
| W10 | 0/1 | 96.65% / 96.30% |
| W12 | 1/0 | 94.20% / 94.20% |
| W16 | 0/1 | 95.24% / 92.53% |
| W24 | 0/0 | 86.67% / 91.87% |
| W32 | 0/0 | 85.25% / 86.96% |
| C0nd | 0/0 | 63.38% / 67.84% |

These are 240 fresh nine-body packets, ten per law/language, paired on source and independent on keys. “Separation” means a whole packet rejects the archived independent C0nd reference by 1248's max absolute standardized deviation over its 52 nonconstant pilot-kept metrics. The reference has 512 training/4096 calibration packets per language, exact historical hashes verified. Ties count as extreme; Bonferroni 30 covers 24 proposed main and 6 sensitivity placements. The entire rule was written before pilot generation. Excluding unused sensitivity placements would still fail (W4:3/10 EN,3/10 FI); no decision was changed.

**Width resolution:** no neighbouring rung meets 1248's original per-metric pilot criterion in both languages. EN W16/W24 alone flags G4; all other language/rung pairs have no flags. A separate frozen ten-sample plug-in maxT diagnostic flags many neighbours, but its in-sample envelope is not independently calibrated and supplies no supported resolution claim. Thus no calibrated width resolution is established. Pilot groups must not be recycled into an Eye compatibility test.

**Exact laws and acceptance.** The live `encode` uses `banks()=3a`; the `readers()` floor helper does not define its N83 geometry. L1249 uses the exact uniform even-defect≤2 endpoint generator: T0 identity, others identity/3-cycle/two-disjoint-swaps. Its 520 variable moves contain 14 three-cycles and 506 two-swaps; the 20 forced T0 identities are separate. W(s) uses a uniform s-subset and uniform derangement, with T0 identity. Both emit, advance+1, then apply T. C0nd uses independent full random pulls. All draws reject each row unless every reader pair forbids doubles, exactly as 1248; this conditions on all 729 pairs, more than the actual used bigrams.

The table counts accepted/attempted candidate rows before that no-double condition: 6,260/6834 across the pilot. Internal derangement sampling is part of the W prior, not a no-double rejection. These are small-sample rates, not whole-key survival probabilities. The latter multiply across independent rows: free C0nd's exact prior survival is `(56/83)^27`≈2.43203e-05. No tested law suffers near-zero **row** acceptance. Language differences reflect independently sampled keys, not a language-dependent legality rule.

**Controls:** 40/40 full-size supplied-key round trips (41,080 letters; ten each L1249/W4/W16/C0nd) pass pull decoding and independent physical replay. Independent counters agree on 20 plants; four hand-built small keys agree with the exact reader-product identity on 1,104 pairs. Public Eye recount exactly reproduces bands 14/70/119/191, first returns 14/82/182/320, and deduplicated G2/G3/G4=5/9/24. Twenty-four pilot seed/physical/counter replays and all pilot p-values reproduce exactly. No readability search was performed.

Start 2026-11-10T16:18:55Z;2.5-hour cap; stage clocks record conservative nonsleeping-Mac UTC elapsed and disk (initial16.67GiB free). One numerical worker, no helper left running. Source PG1400/PG11940, A27 accent folding, exact body lengths and opening-only projection are inherited unchanged. Any future rejection is conditional on this prose/key prior and fixed readers; compatibility would not be evidence for the law. No hard cipher exclusion, recovery-gate credit, shared-ledger edit, or private/historical-answer input.

Receipts: [protocol](../results/widthspec_1262_20261110/PROTOCOL.json), [correctness](../results/widthspec_1262_20261110/CORRECTNESS.json), [pilot and acceptance](../results/widthspec_1262_20261110/PILOT.json), [replay](../results/widthspec_1262_20261110/REPLAY.json). Reproduction commands, seeds and bulk hashes are in MANIFEST.json. Main/sensitivity are **not run because the mandatory pilot power condition failed**, not because of missing implementation or time.

NEXT: Develop and independently calibrate a return-spectrum instrument that separates exact W(4) from C0nd at 8/10 per language before another Eye width comparison.
