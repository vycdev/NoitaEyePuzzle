# Offset-shift relabelling links · Step 1955

**The practice test failed to distinguish move laws at the Eye link count.** The published coordinates yield **three** candidate links for W4 and E5 (zero-based messages 7 and 8), each shifting from offset **−1 to −2**. Their left and right trimmed gaps are **(9, 8), (15, 14), and (16, 15)**. They share the first window and have overlapping second windows. At that geometry, **178 of 180** fresh practice decks had zero surviving images. The best fully scored cross-exclusion was **1/20**, below **10/20**. The Eye glyphs stayed unopened, so Eye survivors, likelihood ratios and shuffle controls stayed unmeasured. No law was excluded, no solver constraint was released, and no readable Eye text appeared. [Coordinate supply](../results/relabelshift_1955_20261127/STAGE0.json) · [Power gate](../results/relabelshift_1955_20261127/STAGE2.json)

## Frozen power pilot

Each entry counts decks from the row law outside the column law’s interval. The denominator is 20 throughout except for the W8 row, where one deck’s 31 shared glyphs fell in a missing band for every law. W8 excluded itself on **1/19** scorable decks. The other eight self-tests were **0/20**. The gate required all 20 self-tests scorable in every row, at most two self-exclusions, and a qualifying cross-exclusion on at least ten decks. The W8 and Free positive decks each observed one surviving image in each of the three overlapping links. [Per-deck scores](../results/relabelshift_1955_20261127/PILOT_DECKS.json)

| True law | L1249 | W4 | Separator16 | Separator32 | Shared2-75 | Shared2-875 | W8 | W16 | Free |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1249 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Separator16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Separator32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Shared2-75 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Shared2-875 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W8 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| W16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Free | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 |

## Detector and practice controls

The step 1952 detector digest matched. All 20 archived L1249 decks from step 1953 replayed exactly under their saved practice framing, including 975 links from 480 practice panels, 160 replacement panels and all nine cells of the L1249 exclusion row. The link definition was pushed before counting the published coordinates. It keeps the 24-glyph minimum, four-glyph end trim and ±6 offsets. It pairs disjoint raw windows whose offsets differ and whose longer trimmed gap is at most 16 clocks. [Intake](../results/relabelshift_1955_20261127/STAGE0.json) · [Link freeze](../results/relabelshift_1955_20261127/LINK_FREEZE.json)

The encoder emits from the current deck, then pulls old slot ((T_ell[v]+1)mod83) into new slot (v). The forward push is (U_ell(p)=T_ell^{-1}((p-1)mod83)). If a glyph starts on slot (p) at the old boundary, (P_L) and (P_R) send that slot through the left and right gap words. Its relative image survives exactly when (P_L(p)=P_R(p)), equivalently when (P_R^{-1}P_L) fixes (p). The difference between the right and left clock counts is the change in offset. With the common advance alone a nonzero shift in this range gives zero surviving images. In the matched practice shape, the common words around the single insertion cancel from the comparison up to conjugation. The three views therefore sample the same underlying slot change.

Across fresh validation decks, **1,884/1,885** detected survivor sets matched the independent card paths. The observed flank maps and the literal copied letters each matched on **1,748/1,885**, including **321/321** on the exact-profile controls. The encoder round-tripped **4,851** messages across all nine laws. Same-opening unrelated replacements gave **0/1,720** links. The exact-profile constructor used the known deck to choose legal boundary conflicts that make all three overlapping windows detectable. This conditions the prediction on a synthetic copy pattern and boundary construction. The constructor selected by geometry without using the survivor score. [Validation](../results/relabelshift_1955_20261127/VALIDATION.json) · [Protocol](../results/relabelshift_1955_20261127/PROTOCOL.json)

The generic tables index 1–12 links, the longest trimmed gap from 0–16, and the shared-glyph band. The primary tables retain all three gaps and their shared-flank geometry. A populated cell needs 2,000 accepted resamples, with equal conditional weight per contributing key. There are **1,088** populated generic cells and **27** populated primary cells. The intervals are central 95% empirical intervals with inclusive endpoints. A calibration import error was corrected before the first calibration ciphertext, preserving the completed validation and original seeds. [Calibration repair](../results/relabelshift_1955_20261127/CALIBRATION_REPAIR.json) · [Frozen tables](../results/relabelshift_1955_20261127/STAGE1.json)

The run started at **20:54:58 UTC**. The pilot stopped after **2,121.338 awake seconds**. Recorded stages used **1,516.538 CPU seconds** and the receipt audit used **3.976** more. The frozen tables, seeds and test are retained, and the task’s ignored scratch is empty. The relabelling line rests. [Audit](../results/relabelshift_1955_20261127/CLOSEOUT.json)
