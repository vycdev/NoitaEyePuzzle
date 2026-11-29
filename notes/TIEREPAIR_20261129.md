# Copy-window ties for deck repair · Step 2094

**Ciphertext-detected copy ties missed the repair power bar on all six sheets.** At 48–64 wrong cards, their Spearman correlations were .084–.430 against a .50 cutoff. Two shuffled controls exceeded their .20 cutoff in absolute value. The known-key control read all 1,027 characters and re-encrypted all nine bodies. No new readable text appeared. [Intake](../results/tierepair_2094_20261129/STAGE0.json) · [Power](../results/tierepair_2094_20261129/STAGE1.json)

| Date | Step | Solver and family | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2094 | tq2094-v1 and exact S, Separator16 with move and space site supplied | 0 | Power 0/6, shuffled controls 4/6 within bounds. All repair arms and P29 closed. | 2.947 CPU seconds for 960 sampled decks across six power and two weight sheets. One worker, 12,600 awake seconds allowed. |

## Tie extraction and verification

The historical detector scanned each synthetic ciphertext, then step 2013's endpoint and chart trims selected distinct aligned cell pairs. Plaintext was used for grading only. The ten archived sheets yielded 892 true links out of 937 detected pairs. With the true deck, every true pair agreed in its replayed site. Each false pair disagreed. The 246 preset generator pairs per sheet gave a separate, stronger control in which all pairs were planted copies. The optional fact 168 clauses were left out to isolate the effect of window ties. [Protocol](../results/tierepair_2094_20261129/PROTOCOL.json)

| Sheet | Distinct cells | True / detected pairs | Precision |
| --- | ---: | ---: | ---: |
| Weight EN | 130 | 68/72 | 94.44% |
| Weight FI | 139 | 89/94 | 94.68% |
| EN1 | 104 | 89/91 | 97.80% |
| EN2 | 132 | 103/105 | 98.10% |
| EN3 | 162 | 93/101 | 92.08% |
| FI1 | 144 | 107/111 | 96.40% |
| FI2 | 152 | 82/87 | 94.25% |
| FI3 | 170 | 78/85 | 91.76% |
| EN4, intake only | 176 | 114/121 | 94.21% |
| FI4, intake only | 140 | 69/70 | 98.57% |

## Power at 48 and 64 wrong cards

Each row pools 20 draws at each level. The gap-matched controls use distinct random cell pairs. The disjoint weight sheets selected 8. S still ranked decks with .552–.793 correlation, and the weighted detected score beat the weighted shuffle on four of six sheets. After controlling for S, detected tie correlations ranged from −.081 to .263. Even with all 246 preset copies, just one of six sheets reached .50. [Weight selection](../results/tierepair_2094_20261129/WEIGHT.json) · [Power and 83-card results](../results/tierepair_2094_20261129/STAGE1.json)

| Sheet | S | Detected ties | Shuffled ties | S + 8 × ties | S + 8 × shuffled | 246 preset ties |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EN1 | .552 | .250 | .298 | .580 | .604 | .312 |
| EN2 | .793 | .280 | −.204 | .797 | .793 | .619 |
| EN3 | .685 | .109 | −.009 | .706 | .671 | .469 |
| FI1 | .687 | .430 | .005 | .715 | .648 | .411 |
| FI2 | .715 | .206 | .125 | .710 | .736 | .477 |
| FI3 | .784 | .084 | .176 | .775 | .773 | .240 |

Stage 2 started zero A, B or C runs. P29 drew zero sheets. The run began at 16:03:53 UTC. The startup status check reported the older failed `jointpair_1746` job. Two intake driver retries corrected a requirement that all preset charts merge and initialized the incremental replay cache before its first use. The final intake passed 720 full-score and 7,200 incremental toy checks. Closeout replayed 960 decks and 84 correlations and rebuilt both historical binaries and the tie scorer to their recorded hashes. Completed checkpoints took 46.008 measured CPU seconds, including 26.679 for the repeat build. Initial setup and retries were only partly timed. The retained builds, pair lists, score draws and replays total 5.69 MB. [Closeout](../results/tierepair_2094_20261129/CLOSEOUT.json) · [Reproduction](../results/tierepair_2094_20261129/REPRODUCE.md)

NEXT: Test whether the opening-fork prior improves swap ordering on the six archived step 2079 stalled synthetic decks.
