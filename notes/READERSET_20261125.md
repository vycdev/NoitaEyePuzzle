# READERSET1771 · Fixed readers near reset

**No layout verdict.** At 36 positions, a 27-site layout fit with zero violations on **19/40 calibration** and **20/40 holdout** free-move decks. At 48 and 72 positions, every solve ended with an open bound. No depth qualified for the Eye measurement. Zero Eye reads, no Eye score or floor reference, no layout proposal, and no readable Eye text. [Pilot](../results/readerset_1771_20261125/STAGE2.json) · [Eye stop](../results/readerset_1771_20261125/STAGE3.json)

## Model and checks

Each distinct opening-trie node at clock `t` contributed one violation if `(c_g - t) mod 83` lay outside the candidate bank. The program used 83 reader flags, exactly 27 readers, site zero in the bank, and a distinct reset site `c_g` for each seen glyph. Census and overlap compare layouts up to rotation. The earlier full-message codebook bound used the same membership equation without violations. The ledger review found no earlier near-reset minimum-violation fit over arbitrary 27-site banks. [Setup](../results/readerset_1771_20261125/STAGE0.json)

Brute force agreed on all **six** small minima and complete optimal layout sets. All **28** known-key decks round-tripped. Eight pure-rotation decks retained their planted banks at zero cost. All practice decks reproduced the five opening splits at **2, 5, 9, 20 and 24**. The actual published trie shape gives **69, 107, 215, 323 and 539** emissions at depths 18, 24, 36, 48 and 72. An occupancy estimate that charges one free placement per expected distinct glyph gave **35.6, 75.6, 223.8, 391.5 and 739.0** constraint bits. Depths 18 and 24 fell short of the **70.5** anchored layout bits plus the 20-bit margin. Per-deck receipts include sighting and restricted-glyph counts alongside the published Eye reference of **69 emissions and 15 restricted glyphs** at 18. [Protocol](../results/readerset_1771_20261125/PROTOCOL.json)

## Frozen pilot

Freeze `33d32ecc9` reached `origin/main` before calibration. Each fold used ten draws per law and language. Calibration and holdout each used two English and two Finnish books, with disjoint titles across folds. GENERIC used a random fixed bank with L1249 moves. GENERIC-free paired that bank with free moves. All **200** packets passed known-key replay. [Calibration](../results/readerset_1771_20261125/CALIBRATION.json) · [Holdouts](../results/readerset_1771_20261125/HOLDOUT.json)

| Depth | Maximum safe calibration cutoff interval | Exact minima, calibration / holdout |
| ---: | ---: | ---: |
| 36 | [−1, −1] | 73/100 · 71/100 |
| 48 | [−1, 31] | 0/100 · 0/100 |
| 72 | [−1, 109] | 0/100 · 0/100 |

At every depth, the certified cutoff was **−1**. Each of the ten holdout cells had **0/10** definite and possible acceptances. All three positive laws failed the 8/10 minimum in both languages. Both nulls met the 1/10 maximum. At 36, even a cutoff of zero accepts multiple free-move controls. At 48 and 72, all certified lower bounds were zero, so the longer windows leave separation unresolved.

| Law | Exact zero fits at 36, EN / FI | Step 1770 rule at 18, EN / FI |
| --- | ---: | ---: |
| L1249 floor | 9 / 9 | 8 / 9 |
| W4 floor | 9 / 9 | 8 / 6 |
| GENERIC | 7 / 8 | 2 / 1 |
| C0nd floor | 5 / 4 | 1 / 1 |
| GENERIC-free | 4 / 7 | 0 / 0 |

The step 1770 floor cutoff of at most five empty domains failed its fresh-book recheck. Finnish W4 passed **6/10**, and English GENERIC passed **2/10**. GENERIC's selected bank matched the planted one up to rotation in **0/20** at each depth, with overlaps of **12–16/27** across depths. At 36 the true bank scored strictly worse than a feasible fit in **19/20**. Per-law, per-language overlap distributions are in the pilot receipt.

CP-SAT's cooperative 14-second timer returned late on **428/600** calls, with a maximum of **17.51 awake seconds** and **16.32 CPU seconds**. All exact optima returned within 14 seconds. Replacing every late result with the trivial score interval still gives no passing depth. Measured stages started at **09:01:06 UTC**, used **6,905.101 CPU seconds** and reached closeout at **7,862.403 awake seconds**. Compact score and verification receipts and regeneration pins are retained. Scratch is empty. [Audit](../results/readerset_1771_20261125/AUDIT.json) · [Closeout](../results/readerset_1771_20261125/CLOSEOUT.json)

NEXT: Fit reader banks on some opening-trie branches and test their predictions on held-out branches against matched free-move controls.
