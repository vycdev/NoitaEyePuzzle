# Step 2036 · BANKGAP

Short gaps between matching glyphs distinguished some planted reader layouts from random layouts, but the matched shuffles failed the required range checks and the missing-gap test found only five of eight. The Eyes stayed unopened and no readable text appeared.

| Date / tier / step | Hypothesis and expected observation | Test | Result and receipt |
|---|---|---|---|
| 2026-11-28 / Tier 1 / 2036 correctness | Shared-opening short returns without space displacement must match the signed reader difference. | Hand toy, independent brute force and physical tracks on two retained Separator16 sheets. | PASS. 254/364 short returns undisplaced, 256/364 exact reader offsets, and all 108 offset mismatches have a space displacement. Across all gaps all 18 absent-bank returns have a space displacement. [Receipt](../../results/bankgap_2036_20261128/STAGE0.json) |
| 2026-11-28 / Tier 1 / 2036 gates | Structured banks separate from random banks with central matched controls, and a missing bank gap is recognizable. | Seven arms × eight bilingual sheets, 112 controls, frozen gaps 2–20 and four scores. | NOTHING under the frozen decision. P 0/6 despite best AUCs AP2/AP3/ORDER 1.000, BLOCK 0.750, SYM 0.781, MISS 0.719. D 5/8, needs 6/8. Stage 2 gated off. [Grades](../../results/bankgap_2036_20261128/STAGE1.json) · [Report](../BANKGAP_20261128.md) |

**Proposed EYE_FACTS entry, next free.** **BANKGAP step 2036 — short-gap Separator16 reader-bank fingerprint failed the Eye-size controls.** Tie-deduplicated within-body returns at gaps 2–20 gave AUC 1.000 for AP2 parity, AP3 mod-3 and alphabet-ordered AP2 parity. None of six structured arms passed the paired shuffle and clock range gate. The normalized minimum identified the planted missing distance on 5/8, below 6/8. Known-key tracking found space displacement at all 108 short exact-offset mismatches. The Eyes stayed unopened. [Report](../BANKGAP_20261128.md) · [Pilot](../../results/bankgap_2036_20261128/STAGE1.json)

NEXT: Measure whether known space-free intervals improve reader-bank discrimination on fresh Separator16 practice sheets.
