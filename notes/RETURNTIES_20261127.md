# Return ties · Step 1948

**The five-glyph return rule failed the cross-law practice gate.** It accepted 15 of 859 equal cells (1.75%) under Shared2-875 after replacing W1 with unrelated text that kept its opening. The cap was 1%. It also produced five false letter ties across L1249, W4 and Shared2-875. No Eye ties were released and no readable text appeared. [Holdout](../results/returnties_1948_20261127/rt1948_STAGE1.json)

| Practice law | True / accepted related cells | Precision | 95% Wilson lower bound | Related coverage | Unrelated accepted / equal | Replacement accepted / equal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L1249 | 646 / 647 | 99.85% | 99.13% | 19.02% | 0 / 5,322 | 0 / 296 |
| W4 | 544 / 546 | 99.63% | 98.67% | 16.28% | 0 / 5,131 | 0 / 311 |
| Separator16 | 962 / 962 | 100% | 99.60% | 23.16% | 0 / 6,099 | 0 / 422 |
| Separator32 | 800 / 800 | 100% | 99.52% | 24.05% | 0 / 4,557 | 0 / 279 |
| Shared2-75 | 1,133 / 1,133 | 100% | 99.66% | 17.95% | 27 / 11,540 | 5 / 707 |
| Shared2-875 | 1,297 / 1,299 | 99.85% | 99.44% | 18.17% | 27 / 14,250 | **15 / 859** |

The gate required 99% precision, a 97% Wilson lower bound and 5% coverage in every configuration, with at most 1% acceptance in each control. Every accepted control pair held the same planted letter in the holdout, including the 15 that exceeded the cap. Five accepted pairs in the related group held different letters across four decks. The Wilson calculations use cells, which share decks and runs.

Each half used 96 decks per configuration, balanced across English and Finnish books and split between the 1944 independent-suffix recipe and the 1946 edited-template recipe. Nine related pairs shared a deep fork or a planted copy window. The other 27 pairs supplied one control. A same-opening replacement preserved the tree and key and supplied the second control on the two related pairs touching W1. We scored each aligned equal cell after a difference block by run lengths, fork distance and four-cell-trimmed window membership. Of 284 rules, 41 passed development. The simplest selected rule took every cell in a maximal post-fork run of at least five equal glyphs. The edited-template recipe supplied 5,373 of the 5,387 accepted related cells in the holdout. The rule and digest reached origin in `c3a934809` before the holdout ran. [Protocol](../results/returnties_1948_20261127/rt1948_PROTOCOL.json) · [Development](../results/returnties_1948_20261127/rt1948_DEVELOPMENT.json) · [Rule digest](../results/returnties_1948_20261127/rt1948_RULE_SHA256.json)

Facts 44, 109–111, 123–124, 129–132, 144 and 146 and the ledger returned no exact repeat. Earlier work includes the optional early ties in step 1874 and the return calibration under different laws in step 758. Both detector snapshots passed their unit tests. The six archived ciphertext hashes matched, and two fresh known-key decks per configuration and all 162 native message checks passed. The measured awake clock began at **19:28:42 UTC**. The holdout checkpoint landed at **551.193 seconds**. [Intake](../results/returnties_1948_20261127/rt1948_STAGE0.json)

The failed gate closed the Eye scan and both downstream tests. Step 1891's reference for random 480 and 600 supply is **327 and 397** English guesses and **324 and 370** Finnish guesses. This run tested zero scripture candidates. The receipts keep the rule, seeds, band counts and an empty release list. [Stop receipt](../results/returnties_1948_20261127/rt1948_STOP.json) · [Step 1891](CRIBWORTH_20261127.md)
