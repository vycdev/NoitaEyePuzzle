# Move-withheld space schedule refutation · Step 2025

**No. The root check rejected too few early guesses to justify a schedule search.** At 10% and 25% depth it rejected 9.5% and 16% of wrong eight-decision continuations across eight sheets. On the four paired archives it rejected 16% and 22%, versus 28% and 42% for the move-supplied bank. The bank caught every paired rejection the root found. All 32 true prefixes survived. G1 required at least 90% mean rejection at the two cuts on six sheets. The best sheet reached 34%, so **0/8 passed** and the DFS, G2 and reader handoff stayed gated. The supplied-key control reproduced the archived Finnish practice text. The pilot recovered no new text. [Curves](../results/schedrefute_2025_20261128/STAGE1.json) · [Gate](../results/schedrefute_2025_20261128/GATES.json)

| Depth | Withheld, all 8 (%) | Withheld, paired 4 (%) | Supplied, paired 4 (%) | Withheld firing rule, all 8 (slot / anchor / bank) | Median CPU ms, withheld / supplied |
| --- | --- | --- | --- | --- | --- |
| 5% | 10 / 7.5 / 7.5 | 6 / 3 / 6 | 9 / 7 / 9 | 31 / 18 / 1 | 0.37 / 26.51 |
| 10% | 9.5 / 7 / 8.5 | 16 / 12 / 7 | 28 / 22 / 9 | 29 / 15 / 6 | 0.58 / 17.78 |
| 25% | 16 / 10.5 / 13.5 | 22 / 14 / 11 | 42 / 27 / 40 | 46 / 32 / 2 | 1.03 / 1.74 |
| 50% | 0 / 0 / 8.5 | 0 / 0 / 12 | 96 / 88 / 88 | 11 / 6 / 0 | 1.73 / 0.08 |

Each triple is eight-bit continuation / one flip in the last eight / one flip anywhere. Each cell uses 25 alternatives per type per sheet. The last-eight samples change with the cut, so the 50% result describes newly altered decisions. Cross-sheet ciphertext controls rejected **0/8, 0/8, 4/8 and 6/8** at the four cuts and **6/8** with the full pre-window mask, below the required 8/8. The two new Finnish sheets led with a space in all nine bodies. The four new moves had supports 4, 8, 8 and 19. The frozen bank accepted only width 16, so English 11 used a one-line width-range adapter that matched all 304 English 2 verdicts. [Freeze](../results/schedrefute_2025_20261128/FREEZE.json) · [Wire audit](../results/schedrefute_2025_20261128/AUDIT.json)

## Why the two archived conflicts fire

The rebuilt mp2024-v1 matched its hash. Both failures are collisions in a permutation of the shared reset deck. The bodies had identical earlier space clocks and thus identical interval decks. At the flagged clock, two distinct glyphs both had to occupy the same slot.

- **English 2.** Bodies 5 and 6, zero-based clock 7. Prior spaces at clocks 1 and 3. Glyphs 72 and 22 both require slot 3 of that interval deck. The archived replay supplied 548 physical decisions. The conflict also fired at 74 shared clock-ordered decisions across bodies (174 physical cells). The altered body's 74 decisions alone survived.
- **Finnish 1.** Bodies 1 and 2, zero-based clock 26. Prior spaces at clocks 0, 3 and 18. Glyphs 27 and 14 both require slot 7. The archived replay supplied 472 physical decisions. The altered body's 52 decisions alone survived.

The earlier solver already omitted unknown suffix cells. The root-only sr2025-v1 uses the same rule. An independent oracle exhaustively read the full ciphertext under 7,021,440 legal toy keys across 24 sheets, including 14 with all bodies starting with space. All 838 partial-prefix rejections had no legal completion, and all 263 true prefixes survived. The archived supplied-key check re-encrypted 1,027 glyphs across all nine bodies. [Replay](../results/schedrefute_2025_20261128/STAGE0.json) · [Toy oracle](../results/schedrefute_2025_20261128/STAGE0_ORACLE.json)

**Tracked numbers.** 2026-11-28 · Step 2025 · sr2025-v1 · supplied glyph prefixes and guessed space flags · withheld later flags, move, support, deck and reader sites · 0 known letters · G1 0/8, no new read · 2 CPU s per check, 29.233 pilot child CPU s including bank and adapter parity, plus 5.996 controller CPU s.

Started at 17:58:26 UTC and checkpointed the pilot at 468.576 awake seconds. Initial discovery listed result filenames more broadly than the allowlist. Experiment data reads used the named synthetic files. The retained 4.86 MB includes the frozen builds, sheet packets and exact curve inputs for repeatability. A future sealed panel of four plants and four matched nulls would cost up to 26,400 CPU seconds with one fixed schedule handoff per case (1,200 DFS + 900 deck + 1,200 reader CPU seconds per case). That is at least 3 hours 40 minutes at the full budget with two workers. [Retention](../results/schedrefute_2025_20261128/RETAINED.json) · [Reproduction](../results/schedrefute_2025_20261128/REPRODUCE.md)

NEXT: Test whether certified copied-window reader equalities reject early wrong space prefixes on synthetic sheets with the move and deck withheld.
