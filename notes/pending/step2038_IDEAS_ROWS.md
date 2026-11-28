# Step 2038 · BANKSCAN · lane 3

The short-gap test found 39 of 60 English and 53 of 60 Finnish practice banks at move size 16, falling short of the required 45 in each language. Both scores passed the false-alarm checks, so the stall was a lack of detection power and the Eye bodies stayed unopened.

| Step / tier | Hypothesis | Test | Result |
|---|---|---|---|
| 2038 / Tier 1 / correctness | Every proposed plant is a legal separated bank, and undisturbed rotations produce no returns at forbidden gaps. | Enumerate translations, replay the committed 2037 count vector, and replay two new pure rotations. | PASS. All 1,245 translated banks legal, 15/15 archived scores exact, 0/1,200 forbidden returns on pure rotations. [Receipt](../../results/bankscan_2038_20261128/STAGE0.json) |
| 2038 / Tier 1 / power | Legal-only maxT can identify a regular reader bank under Separator16 at Eye size. | Freeze both scores over 15 spacings, calibrate with 400 random-bank sheets and grade 120 move-size-16 plants, 80 independent random banks and 16 shuffles. | UNCLEAR / UNPOWERED. Survival EN 39/60, FI 53/60, 11/15 spacings at ≥6/8. Unit EN 33/60, FI 45/60, 5/15 spacings at ≥6/8. Fresh null flags 5/80 and 3/80, shuffles 0/16 each. Both P fail and F pass. [Pilot](../../results/bankscan_2038_20261128/STAGE1.json) |
| 2038 / Tier 1 / Eye placement | A powered legal-only score could flag or exclude a spacing on the Eyes under the declared move law. | Run one frozen return profile only if a statistic clears both gates. | GATED OFF. Zero Eye body reads, all 15 legal spacings untested, no exclusions or flags. [Stop](../../results/bankscan_2038_20261128/STAGE2.json) |

**Proposed EYE_FACTS entry, next free.** **BANKSCAN step 2038 · Legal-only Separator16 return scan gives no information at Eye size.** The primary short-gap maxT identified 92/120 planted spacings, reaching 11/15 spacings at ≥6/8. English was 39/60 against a required 45/60, and Finnish was 53/60. The secondary unit score identified 78/120, with 33/60 English, 45/60 Finnish and 5/15 spacings at ≥6/8. Both scores passed false-alarm controls, 5/80 and 3/80 fresh null flags and 0/16 shuffles each. Descriptive move-size-6 detections were 60/60 for both, and move-size-32 detections were 12/60 and 7/60. The power stop kept the Eyes unopened and produced no spacing exclusion or flag. [Report](../BANKSCAN_20261128.md) · [Grades](../../results/bankscan_2038_20261128/STAGE1.json)

NEXT: Test branching on short space-schedule blocks in the joint Separator solver on fresh practice sheets with unrestricted separated readers.
