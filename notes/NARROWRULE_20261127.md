# Four shared move rows · Step 1897

**Unpowered at Eye geometry.** The exact rejoin test flagged only **2/10 English and 2/10 Finnish** narrowed practice decks and needed **8/10 in each language**. Four shared W4 move rows fit below the 767-bit target. The public glyphs stayed unopened, so there is no Eye score, control p-value or readable Eye text. Lanes 1–2 have no Eye evidence for restricting their move menus to four rows. [Choice and bit counts](../results/narrowrule_1897_20261127/nr1897_CHOICE.json) · [Pilot](../results/narrowrule_1897_20261127/nr1897_PILOT.json)

## Rule and score

The encoder reads from an injective non-adjacent bank, advances one place and applies one of four shared rows that each move at most four cards. A letter has its own reader and selects a fixed row. Including reset naming, the 27-letter nominal key space is bounded by **559.29 bits with sites supplied and 699.34 with sites withheld**. These bounds save about **438–522 bits** against the rounded L1249 and W4 estimates from step 1893. The 30-slot alphabet used by the inherited practice generator gives **565.30 and 716.42 bits**. All four counts charge the hidden row assignments. The all-pair no-double guard can only reduce them. The 767-bit target remains a sensitivity estimate from step 1895. [Counting convention](../results/narrowrule_1897_20261127/nr1897_CHOICE.json) · [Step 1895](UNISCALE_20261127.md)

The ledger covers other class laws and literal synchronization with supplied source or class information (steps 109, 198, 817 and 1106). Steps 1272, 1274, 1306, 1308 and 1847–1850 cover agreement counts, literal run summaries or width tests. This comparison applied the four-row W4 law to the revised copy geometry. A same-class fork leaves the two decks equal. Their next glyphs agree literally for as long as the next letters agree. On each of the 36 fork pairs, the score examined the first 24 positions after the fork. It took the largest number of distinct glyphs in any uninterrupted literal run, omitting released endpoints, shifted trimmed chart cells and cells on nonidentity same-clock charts. Four distinct glyphs triggered a flag. The source need not supply a shared continuation at a same-class fork, and distinct rows can also agree if the reads miss the differing cards. [Score and independent oracle](../scripts/nr1897_score.py)

## Bilingual practice

| Family or control | English flags | Finnish flags |
| --- | ---: | ---: |
| Four shared W4 rows | 2/10 | 2/10 |
| Distinct L1249 rows | 0/10 | 1/10 |
| Distinct W4 rows | 0/10 | 1/10 |
| Distinct free rows | 0/10 | 0/10 |
| Matched row relabels | 0/10 | 0/10 |

The paired sources used the 1884 opening and copy generators and the 1886 edited split, projected to the exact 18 window coordinates with the step 1888 adapter. All 80 physical decks retained the opening tree, bijective trimmed maps after the representative release, and a detected split. Selection took 399 key draws and 173–194 source projection edits per deck. The 20 matched controls independently relabelled each narrowed deck's nine rows while fixing the opening glyphs through each row's last fork. That preserved the tree, within-row equality, and the trimmed maps up to endpoint renaming. In Stage 1, all 12 known-key messages decrypted and re-encrypted exactly, and the score agreed with brute force on **92,448** four- to eight-card fork pairs and 64 chart checks. The practice gate leaves shared rows open as a hypothesis and supplies no new Eye ties or solver constraints. [Correctness](../results/narrowrule_1897_20261127/nr1897_STAGE1.json) · [Practice adapter](../scripts/ce1888_practice.py) · [Per-deck receipts](../results/narrowrule_1897_20261127/nr1897_PILOT.json)

Started at **05:05:52 UTC**. Stages 1–2 used **34.93 measured CPU seconds**, including the two detector builds. The receipts and code are retained. The two local compiled helpers were deleted after the recount. To reproduce, create the task's ignored `generated/` directory, set it as `TMPDIR` and `XDG_CACHE_HOME`, set `PYTHONDONTWRITEBYTECODE=1`, and run `scripts/nr1897_run.py stage1` and `stage2` with `~/eyeloop/venv/bin/python` under a fresh start clock and the one-thread settings used in this run. [Clock](../results/narrowrule_1897_20261127/nr1897_CLOCK.jsonl) · [Closeout](../results/narrowrule_1897_20261127/nr1897_CLOSEOUT.json)

NEXT: Measure how often same-row opening forks are followed by four shared letters on fresh Eye-shaped practice decks.
