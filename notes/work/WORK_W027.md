# W027 — Reciprocal donor fragments around one bridge (Codex worker, GPT-6.2 Sol, 2026-12-03 08:38:37–08:44:31 UTC)

## Result

We tested whether exchanging four-letter fragments around a shared bridge favors the published 49-cell equality mask.
Reciprocal and same-order reuse hit the mask in the same 244 of 2,048 synthetic cases. Independently reassigned donors hit it in 185 cases.
The advantage over reassignment cleared Holm correction. The tie with same-order reuse missed the prespecified lead rule.
Under this encoder, the mask did not distinguish the ordering of the reused fragments. No Eye glyphs were accessed.

## Test as fixed before running

Protocol recorded at 2026-12-03 08:40:44 UTC. W027 tests the source arrangement proposed in I2167-1. The sole target is the documented E1/W1 49-cell equality mask: 24 equal, 4 different, 4 equal, 4 different, 13 equal. The shape was already published and supplies the entire Eye-side input to this screen. The test uses neither Eye glyph files nor a key inferred from them. [Queue item](IDEA_QUEUE.md#w027--plant-reciprocal-donor-fragments-around-one-bridge) · [Idea and provenance](../gather/GATHER_2167.md#ideas)

The ledger and map overlap check found the closest tests in steps 606 and 718 (independent lexical/character replacements and two-fork geometry/address census), step 581 (independently sampled kin-pair replacements), and step 1119 (already mask-qualified joined inputs for solver checks). Lymm's practice examples used a different update law and did not report comparative rates. The new comparison forces the two forks to reuse exactly the same fragments in opposite orders and varies only second-fork donor assignment. [Overlap audit](../../results/gather_2167_20261130/LOCAL_READING.md#reciprocal-two-fork-contrast) · [Kin-pair test](../KIN_PAIR_SOURCE_LAW_20261030.md) · [Step 1119](../IDEAS.md#step-1119--incremental-shared-map-search-and-exact-windows)

- **Source and draws.** Use the checked-in Crawford English *Kalevala*, PG 5186, SHA-256 `e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017`. Keep lines from `RUNE I.` inclusive to `GLOSSARY` exclusive, uppercase and retain A–Z only. Divide the resulting stream into 2,048 equal contiguous strata of width `floor(length / 2048)`, discarding the remainder. Divide each stratum into four equal contiguous bands of width `floor(stratum_width / 4)`, discarding its remainder. With Python `random.Random(270271)`, draw uniformly positioned contiguous `P` (24), `M` (4) and `T` (13) from the first three bands in order. Tile the fourth band into aligned 4-letter blocks and draw uniformly from pairs of distinct block offsets that mismatch in all four positions, then assign `A` and `B` by a fair coin. The chosen source spans never overlap across plants. An empty eligible donor pool prevents grading. [Local source](../../data/reference_texts/kalevala_english_pg5186.txt)
- **Three paired arms.** Reciprocal is `P A M B T` versus `P B M A T`. Same-order control is `P A M A T` versus `P B M B T`. Reassigned control is `P A M B′ T` versus `P B M A′ T`. Independently of source/key draws, shuffle case indices with `random.Random(270272)` and group successive indices in twos. Swap complete ordered second-fork donor pairs within those 1,024 blocks. Every reassigned pair comes from a distinct stratum with the same four mismatches, and the control uses exactly the reciprocal arm's second-fork donor marginal. All arms retain the source mask itself.
- **Known encoder.** Use one fresh legal key per case from `random.Random(270273)`, with replacement in the key law, identical across its arms and sides. Use the existing `key`, `legal` and `physical` functions from `scripts/near_class_recovery_gate_20261025.py`, loaded as pure function definitions so the old controller does not run. Use 83 cards, 26 distinct read sites for A–Z, the common shuffle taking the read bank outside itself, and independent half-probability per-letter activity with one uniformly sampled legal transposition when active. Start every string at identity, emit `D[read[a]]`, then take `Dnext[p] = D[S(T_a(p))]`; no marker, preceding text, or trailer. [Encoder law](../NEAR_CLASS_CRIB_FEASIBILITY_20261025.md#exact-model-and-implementation)
- **Controls and readout.** Every pair supplies one Bernoulli hit for exact equality at all 49 cells. Keep full-deck coincidence as a separate diagnostic at every boundary, highlighting after the first fork, after the bridge, after the second fork, and at the end (28/32/36/49 updates). Require a hand-checked six-card trace, an exact mask scorer control plus all 49 single-cell flips, and agreement for every emission with an independent inverse card-position replay. Also check each source mask, key legality, no adjacent output repeats, and donor reassignment counts. Inspect every exact hit through these replays. The synthetic sources are supplied so their text carries no readability credit.
- **Decision rule and menu.** One corpus, one encoder law and one mask. Test only reciprocal superiority over each of the two controls. For same-order, use the one-sided exact paired McNemar tail on discordant cases. For reassignment, condition on the magnitudes of the 1,024 two-case net hit differences and calculate the one-sided exact tail of their sum under independent fair block signs. This keeps both cases of each donor swap together. The paired nulls are direction-symmetric discordance at their respective units. Apply Holm over both p-values. `SIGNAL` requires at least 10 reciprocal exact hits, strictly more hits than either control, and both Holm-adjusted p-values at most .05. A completed valid screen missing the rule is `NOTHING` for this contrast. If a failure prevents a valid comparison, grade `UNCLEAR`, or `BLOCKED` if the cohort cannot run. With zero reciprocal hits, report the one-sided 95% zero-hit upper bound on the mean hit probability across the independent designated strata.

## What was run

Ran `python3 -B scripts/work/W027/reciprocal_donors.py` with Python 3.9.6. The normalized book contained 584,983 letters, yielding 285-letter strata with 71-letter bands. The three seeds in the protocol generated 2,048 distinct source draws, 2,048 keys and 1,024 donor-swap blocks. The run covered 6,144 comparisons and 602,112 emissions in one process in 39.914 seconds, from 08:43:04 to 08:43:44 UTC. Each reassigned donor pair came from a different case and all 2,048 reassigned ordered pairs differed in content from the pairs they replaced. [Script](../../scripts/work/W027/reciprocal_donors.py) · [Run receipt](../../results/work/W027/summary.json)

The hand-checked trace, exact-mask control and all 49 one-cell flips passed. The two encoder representations agreed on every emission, including all exact hits. Every source mask, key legality check and no-adjacent-repeat check passed. A separate recount of the saved 49-bit equality and 50-bit deck-state masks reproduced every hit and coincidence total, the reassignment block counts and the exact sign-tail calculation. [Per-case receipt](../../results/work/W027/cases.csv)

## Results

| Arm | Exact ciphertext masks | Full deck equal after updates 28 / 32 / 36 / 49 | Full deck equal at update 36 among exact hits |
| --- | ---: | ---: | ---: |
| Reciprocal | 244/2,048 (11.91%) | 21 / 21 / 22 / 22 | 22/244 |
| Same-order | 244/2,048 (11.91%) | 21 / 21 / 22 / 22 | 22/244 |
| Reassigned | 185/2,048 (9.03%) | 21 / 21 / 1 / 1 | 1/185 |

| Paired comparison | Both hit | Reciprocal only | Control only | Neither | One-sided exact p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reciprocal vs. same-order | 244 | 0 | 0 | 1,804 | 1 | 1 |
| Reciprocal vs. reassigned | 107 | 137 | 78 | 1,726 | 0.00002652 | 0.00005305 |

Relative to reassignment, the reciprocal arm gained 59 hits, or 2.88 percentage points. The donor-swap blocks had net differences of −2, −1, 0, +1 and +2 in 1, 69, 827, 124 and 3 blocks respectively. Reciprocal and same-order hit the same case IDs. In each reuse arm, 222 of the 244 exact mask hits maintained distinct decks throughout all 13 tail emissions. The supplied synthetic sources and glyph masks were checked as such. There was no decoding step or recovered text. [Run receipt](../../results/work/W027/summary.json)

## Limits

The comparison is conditional on one English book, fixed source strata, one half-active single-swap key law and one exposed mask. Its exact tails assume direction symmetry within their designated test units. The identical hit sets are a finite observation. Whether reciprocal order helps under other update laws, books, or source constructions remains open. Eye ciphertext, plaintext and key recovery remain untested, and the owner recovery gate was not run.

## Next

Compare exact donor reuse with within-fragment letter rearrangements that preserve each donor's multiset and all four mismatches. That would test what aspect of reuse accounts for the advantage over reassignment, at about 30 minutes.

WORK_SUMMARY id=W027 verdict=NOTHING readable=no gate=none eye_data=no minutes=6
