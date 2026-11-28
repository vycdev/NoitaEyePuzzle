# Window-tied schedule pruning · Step 2028

**The copied windows helped with the move supplied, but neither arm cleared the search gate.** At quarter depth the supplied-move rejection rate rose from **70.5% to 86%**, with **4/8** sheets reaching 90%. With the move withheld it stayed at **40%**, with **0/8** reaching 90%. Both arms kept every planted prefix. The result closes window-tied schedule search for this Separator family at the frozen gate. The five-space search, deck recovery, and reader stayed gated. No new readable text appeared. [Pilot](../results/windowtie_2028_20261128/STAGE1.json) · [Search disposition](../results/windowtie_2028_20261128/STAGE2.json)

## What the test checks

T1 equates the space flag at each of the 246 repaired aligned cell pairs, including chains through cells outside the cut. For T2, let the deck state map slots to glyphs before a read. The second deck composed with the inverse of the first maps glyph labels between copies. T1 makes the two bodies apply the same slot permutation at each aligned step. This keeps the relabelling constant across the window, so every aligned glyph pair identifies equal slots at every boundary.

The partial check joins only slot equalities implied by the charts, reset histories, and actions proved equal by the prefix. It retains both updates where a space flag is unknown and allows every still-possible reader site and move arrow. A conflict in injectivity, the shared reader bank, or the transition domains rules out every completion. Unresolved domains survive. The move-withheld check normalizes the separator reader to zero and shares the unknown move across transitions. The eight retained rank sheets use their own detected pre-window cuts and native opening depths. The 18 repaired spans refer to their planted copies. [Frozen rules and inputs](../results/windowtie_2028_20261128/FREEZE.json)

An independent literal deck oracle enumerated **428,280** key candidates across **24** five-card sheets and the two supplied-component settings. It confirmed every combined rejection (**6,364** supplied, **6,286** withheld) and all **1,130** planted prefix checks. Physical replay checked **8,216** practice glyphs and all full planted relabellings across their windows. The two historical bank builds agreed on 32 practice probes. [Oracle and intake](../results/windowtie_2028_20261128/STAGE0.json)

## Rejection curves

Each cell pools 200 wrong eight-decision continuations, 25 per sheet, following the step 2025 sampling rule. Each cut uses a new sample around its own true parent.

| Stretch depth | Move supplied, baseline → ties | Move withheld, baseline → ties |
| --- | ---: | ---: |
| 5% | 18% → 18% | 15.5% → 15.5% |
| 10% | 10.5% → 10.5% | 6.5% → 6.5% |
| 15% | 34.5% → 34.5% | 16.5% → 16.5% |
| 20% | 51.5% → 57.5% | 40.5% → 40.5% |
| 25% | 70.5% → 86% | 40% → 40% |
| 35% | 70.5% → 100% | 19% → 19% |
| 50% | 86% → 100% | 3.5% → 64.5% |
| 75% | 95.5% → 100% | 8% → 65% |
| 100% | 99% → 100% | 2% → 78% |

T2 with the move supplied first added rejections at the sampled 20% cut, at decisions **66–79** on five sheets. All **31** quarter-depth additions survived the same propagator with the windows removed. The first endpoint appeared at decision **118–136**. T1 could first contradict two assigned decisions at **149–172**, with the earliest sheet at **41.2%**. With the move withheld, the first sampled gain was at 50% on all eight sheets, at decisions **164–197**. T1 accounted for every withheld-move gain. [Per-sheet depths and ablation](../results/windowtie_2028_20261128/STAGE1.json)

The randomized realignment preserved all window lengths and 246 pairs. All eight realignments failed chart injectivity and rejected **100%** of the wrong continuations and **72/72** true prefixes per arm. The genuine windows kept **72/72** per arm. This control rules out an equally strong truth-preserving gain from the tested realignments. It provides no comparison among alternative alignments with valid charts.

The measured awake clock started at **18:39:28 UTC**. The pilot finished at **624.48 awake seconds** and took **49.10 CPU seconds** including the controller. Maximum combined probe costs were **0.178 CPU seconds** with the move and **0.0234** without. The oracle and intake took **20.59 CPU seconds**. The retained builds, packets, frozen queries and outputs support exact replay. No large search dumps were produced. No Eye glyphs were read or fitted. [Retention](../results/windowtie_2028_20261128/RETAINED.json) · [Reproduction](../results/windowtie_2028_20261128/REPRODUCE.md)

NEXT: Test whether disjoint separator and letter glyph sets can preserve the shared openings and zero adjacent repeats on synthetic 83-glyph sheets.
