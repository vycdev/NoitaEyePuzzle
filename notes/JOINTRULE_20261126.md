# Joint compact deck rules · Step 1807

**Pure advance is incompatible with the nine Eye messages under a shared bank of
27 non-adjacent reader sites.** Both reset tiers proved infeasible. The other 82
rules missed the practice power gate and remain open. No readable text appeared.
[One-read receipt](../results/jointrule_1807_20261126/STAGE3.json)

| Tier | Reset model | Pure-advance Eye verdict |
| --- | --- | --- |
| A | A starting deck per message | **INFEASIBLE.** E3 positions 20 and 102 emit the same glyph. |
| B | One starting deck and naming for all nine | **INFEASIBLE.** E1 position 66 and W1 position 67 emit the same glyph. |

Pure advance reads a card at site `(x - t) mod 83` at clock `t`, where `x` is
its starting site. In Tier A, E3's 82-clock separation forces cyclically
adjacent readers. In Tier B, the common start lets the same argument cross
messages at a one-clock separation. Positions are one-based after removing the
framing glyph. Both cores were replayed against the single in-memory input.
Witness export stayed disabled. [Frozen protocol](../results/jointrule_1807_20261126/FREEZE.json)

## Practice validation and power

The ledger had no prior exact nine-message check under these rules and banks.
Step 1804's 13 exclusions stayed closed. Its tables replayed on 20 practice
decks per rule, and all 96 rules passed a known-key round trip. The 83 open rules
were swap two forward, insert two forward, reverse five, insert three back,
reflect, pure advance and 77 additional swaps and three-cycles.
[Open rule list and source audit](../results/jointrule_1807_20261126/STAGE0.json)

The general checker shares the bank across all positions. Each observed glyph
fixes an initial card identity within its reset scope. Tier B merges identical
ciphertext prefixes because a shared deck makes their reads and updates
identical. The pure-advance SAT model constrains the starting coordinates and
the entire bank directly. Both implementations return a capped verdict if the
CPU limit expires.

All 678 small-deck tier decisions agreed with exhaustive fixed-bank search.
The 4,980 full-size practice decks used the published lengths and opening tree,
with disjoint held-out ranges from four previously audited books. Each tier
made zero false rejections. Pure advance returned 60/60 legal witnesses per
tier. The reader pattern matched up to one global relabelling in 30/30 English
and 21/30 Finnish decks. The other 4,920 decisions per tier capped, and physical
replay independently verified their generating witnesses.
[Small-deck oracle](../results/jointrule_1807_20261126/TINY.json) · [Full-size controls](../results/jointrule_1807_20261126/STAGE1.json)

The three-rule budget pilot found identical verdicts at 0.035, 0.10 and 0.24 CPU
seconds. The pushed main test used 0.10 CPU seconds per general check and 0.54
for pure advance. Both tiers rejected 10/10 W4 controls in each language for
pure advance. Swap two forward came closest among the other rules in both
tiers, with W4 at 10/10 English and 9/10 Finnish, then pure-advance controls at
9/10 and 7/10. It needed eight in every cell. Across all rules and tiers the
main test proved 130 infeasible and capped on 6,470. Eight proofs for additional
shapes used Tier B's shared-reset path check. The receipt gives every rule's
rates and cap counts. [Budget pilot](../results/jointrule_1807_20261126/QUICK.json) · [Power results](../results/jointrule_1807_20261126/STAGE2.json)

The run started at 03:10:17 UTC and used 1,249.2 recorded stage CPU seconds. The
two Eye checker calls used 0.000690 CPU seconds combined. The ignored workspace
retains the one-read guard and its ignore rule. Both powered checks closed
infeasible, so the recovery protocol stayed closed.
[Closeout](../results/jointrule_1807_20261126/CLOSE.json) · [Reproduction](../results/jointrule_1807_20261126/REPRODUCE.md)
