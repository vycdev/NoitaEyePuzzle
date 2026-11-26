# Gap support · Step 1861

**The three nonzero-offset chains have six overlaps of 20–27 glyphs. None gives an intervening word or a move-width exclusion.** The two actual four-letter E1/W1 opening gaps each give a support floor of zero. No readable Eye text appeared.

## Which letters enter the bound

With pull permutations, a deck `A) emits `A(r_a)` and updates to `A τ m_a`. A common copy word applies the same product to both decks and preserves their chart. At the first copy's end the decks are `A′, B′` and `σ₁ = B′ A′⁻¹`. For gap products `U, V`, the change is `σ₂ σ₁⁻¹ = B′ V U⁻¹ B′⁻¹`, conjugate to the **inverse** of `V⁻¹ U` and equal in support. At equal length k, `U = τᵏ M_U` and `V = τᵏ M_V`, where each M contains conjugated small moves. The common advance remains only as an outer conjugation. Each conflicting shared source glyph witnesses a moved point, so `D ≤ supp(V U⁻¹) ≤ Σ supp(m_a) ≤ 2kw`. The gap runs from the first copy's end to the second copy's start.

Two overlapping literal copies at one alignment force a constant chart across their union. Step 770 found the overlap components, step 1251 found the copy-flag conflicts, and Marathon 5 R3 pooled same-offset disagreements. Step 1286 derived the support bound for different, repaired spans. The ledger review also checked the requested reachability, return, group, commutation, repair and template results. [Geometry, pins and ledger](../results/gapsupport_1861_20261126/gs1861_stage0.json) · [Earlier gap algebra](EDITDRIFT_20261111.md)

## One Eye count

Half-open spans use header-stripped, zero-based positions. Each spacing is negative, so k and its support floor are undefined. The three-glyph allowance removes up to three forward disagreements. It does not test repair of the inverse arrows.

| Pair and offset | Windows | Left spans | Right spans | Overlap | Shared glyphs | D raw → allowed |
| --- | --- | --- | --- | ---: | ---: | ---: |
| E4→W4 +3 | 8→9 | [67,101) → [81,107) | [70,104) → [84,110) | 20 | 19 | 2 → 0 |
| E4→E5 +1 | 10→11 | [56,89) → [67,97) | [57,90) → [68,98) | 22 | 22 | 2 → 0 |
| E4→E5 +1 | 11→12 | [67,97) → [70,98) | [68,98) → [71,99) | 27 | 25 | 1 → 0 |
| E4→E5 +1 | 12→13 | [70,98) → [71,99) | [71,99) → [72,100) | 27 | 24 | 0 → 0 |
| W4→E5 −2 | 14→15 | [67,100) → [73,101) | [65,98) → [71,99) | 27 | 25 | 1 → 0 |
| W4→E5 −2 | 15→16 | [73,101) → [74,102) | [71,99) → [72,100) | 27 | 24 | 0 → 0 |

The two raw zeros have inverse-arrow conflicts. All six adjacent conflicts and the three leave-one-out bridges already appear in 1251. Every omission leaves zero gaps and zero forward disagreements after allowance. The two-window chain loses its comparison. The longer chains retain two and one raw conflicts.

E1/W1 has the pattern **24 equal, 4 different, 4 equal, 4 different, 13 equal**. Both k=4 gaps have D=0 and a zero support floor, with 1 and 2 shared glyphs. Conditional on a literal following run, the first gap's relative chart fixes four observed glyphs because the common opening fixes its incoming chart. Two literal flanks give the second gap two shared fixed points. The only other post-fork re-agreements of length ≥3 across 36 pairs are E4/E5 at [24,27), [28,31) and [37,40). These give partial identity arrows under the copy premise. [Counts](../results/gapsupport_1861_20261126/gs1861_eye.json) · [Loadable guards](../results/gapsupport_1861_20261126/gs1861_constraints.json)

## Checks and practice

Zero violations in 760,665 exhaustive seven-card checks and 16,000 random 83-card checks, 2,000 per law including widths 1–3. Median full-chart support used 87%, 86%, 80%, 75% and 13% of positive budgets for L1249, W4, W6, W8 and free. The freeze reached main before practice.

All 100 practice decks round-tripped 351,500 glyphs, ten per law and language. Fresh fragments came from four pinned step 1854 books. All 600 literal overlap controls gave D=0. All 800 four-letter gap controls obeyed the bound, including 200 at offset zero and 600 with shifted second windows that preserve lengths and offsets.

| Law | Shifted k=4 D min / median / max | Median D/(2k) | Median shuffled D | Median unrelated-window D |
| --- | ---: | ---: | ---: | ---: |
| L1249 | 0 / 2 / 6 | .25 | 7 | 4 |
| W4 | 0 / 2 / 5 | .25 | 8 | 5 |
| W6 | 0 / 3 / 9 | .375 | 8 | 5 |
| W8 | 0 / 3.5 / 7 | .4375 | 7 | 5 |
| Free | 3 / 8 / 13 | 1 | 8 | 5 |

The unrelated control keeps unambiguous arrows and has a smaller shared domain. Offset-zero practice medians were 0 for the four bounded laws and 1 for free. Start 17:35:48 UTC. Stages 0–3 used 87.75 process CPU seconds. Temporary files were removed. [Freeze](../results/gapsupport_1861_20261126/gs1861_freeze.json) · [Practice](../results/gapsupport_1861_20261126/gs1861_practice.json) · [Clock](../results/gapsupport_1861_20261126/gs1861_clock.jsonl)
