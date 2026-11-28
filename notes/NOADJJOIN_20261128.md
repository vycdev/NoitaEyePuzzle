# Separator16 zero-double join

**Both arms read 3 of 4 synthetic sheets at 30 pattern cells per message.
The added clauses missed the speed gate, so the 24-cell and fresh panels
did not run.** Every read matched 1,027/1,027 characters after one shared
renaming and independently re-encrypted all nine messages. No Eye text
was decoded. [Pilot](../results/noadjjoin_2009_20261128/STAGE2.json)

## What zero doubles tell us

The published 0/1,018 count replayed from fact 79's receipt. The join was
rebuilt to the archived hashes. The 36-cell Finnish replay reproduced
the saved key byte for byte in 26.25 CPU seconds and re-encrypted all nine
messages. Both step 1966 dev plants and all eight step 1999 fresh plants
already had zero doubles. Their generators used separated reader banks
and left the space move unrestricted. Step 1966's later fresh English
panel included a sheet with nine doubles. [Intake](../results/noadjjoin_2009_20261128/STAGE0.json) · [Historical fresh draws](JOINLOW_20261128.md)

| Practice prior | English | Finnish | Pooled |
| --- | ---: | ---: | ---: |
| Unrestricted readers and moves | 45/800 | 60/800 | 105/1,600 |
| Separated readers, unrestricted move | 765/800 | 766/800 | 1,531/1,600 |
| Separated readers, space card sent outside the bank | 800/800 | 800/800 | 1,600/1,600 |

Zero doubles were **15.24×** as likely under the last prior as under
unrestricted readers (English **17.78×**, Finnish **13.33×**). Against the
separated-only prior the ratio was **1.045×**. This is a likelihood for
the declared prose and key draws. Draw future Eye-like Separator16
panels with zero doubles. Separated banks with a space-card guard are
one way to get them. [Likelihood](../results/noadjjoin_2009_20261128/LIKELIHOOD.json)

A letter read sends its card one site down the ring, including just
before a space. A space sends its card to one destination determined by
the move. Bank separation and sending that space card outside the bank
guarantee zero doubles through the endpoints that the join encrypts.
The join already prevents repeat-producing transitions at the chosen
text pairs with different glyphs. The new clauses also cover reader
pairs and space destinations the text never uses. A separate frame
would need its own check. The exhaustive oracle agreed on every key
and replay class across 16 toys, keeping 4 of 137 keys and 4 of 17
replay classes. Two zero-double toys lost some keys under the added
bank and move assumptions. [Derivation](../results/noadjjoin_2009_20261128/MODEL.md) · [Toy oracle](../results/noadjjoin_2009_20261128/ORACLE.json)

## 30-cell pilot

The freeze reached origin before the dev draw. All four dev sheets
accepted the first space move and had zero doubles. Arm A ran the
unchanged jc1966-v2. Arm B added the bank and space-card clauses, while
both arms received the same anonymous patterns and withheld every key
component. [Freeze](../results/noadjjoin_2009_20261128/FREEZE.json) · [Draws](../results/noadjjoin_2009_20261128/DEV_DRAWS.json)

| Sheet | A, CPU s | B, CPU s |
| --- | ---: | ---: |
| EN0 | 259.83 | 293.07 |
| EN1 | Cap, 300.74 | Cap, 300.74 |
| FI0 | 124.32 | 77.33 |
| FI1 | 75.46 | 51.21 |

The median of the three paired speedups was **1.473×**, below **1.50×**.
The kernel budget was 300 CPU seconds per trial, with final accounting
shown above. Arm A also read **3/4** archived sheets at the same depth
and budget, with reads in 19.85, 107.93 and 55.13 CPU seconds. Arm B
proved all four zero-double controls keyless. The English and Finnish
W4 controls took 22.51 and 2.91 CPU seconds. The two count- and
opening-matched glyph shuffles took 1.11 and 1.06 CPU seconds. The pilot
used 1,994.09 CPU seconds including these comparisons and controls.
[Seal](../results/noadjjoin_2009_20261128/STAGE2_SEALED.json) · [Tracked rows](../results/noadjjoin_2009_20261128/TRACKED_ROWS.json)

Lanes 1–2 can apply the [clause module](../scripts/nj2009_clauses.py) to
existing bank and destination-to-source move literals under unit
advance. It introduces no new variables. The run began at 11:24:54 UTC
and reached the pilot decision after 1,712.87 awake seconds. Kept the
frozen launcher and library, solver packets, witnesses and local
evaluator copies. [Reproduction](../results/noadjjoin_2009_20261128/REPRODUCE.md) · [Retention](../results/noadjjoin_2009_20261128/STAGE5.json)

NEXT: Compare support-first branching against the default join on fresh zero-double Separator16 sheets at 24 pattern cells.
