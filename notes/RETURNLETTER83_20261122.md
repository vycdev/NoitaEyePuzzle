# RETURNLETTER83 · Step 1639

The return rule is exact under its stated copy guards. The repaired-copy baseline already implies every clause under the same guard, including when the two terminal cells are outside all asserted copy windows. The exact novelty check closed the task before the paired panels. No readable text appeared.

## Why the baseline already implies the result

Let `D` and `E` map sites to glyphs at the two entrances, let `r(a)` be the common injective reader, and let `P = U(a₀) ⋯ U(a₍d−1₎)` be the shared product of fixed pull permutations. The initial glyph in the first occurrence is `D(r(a₀))`. At clock `d` a terminal `b` emits `D(P(r(b)))`. A return therefore occurs exactly when `r(b) = P⁻¹(r(a₀))`. The target site is identical at both occurrences, independent of their entrance decks or move widths. Two returns force the same terminal letter, one return forces distinct letters, and two nonreturns permit both possibilities.

The repaired-copy closure first builds every maximal aligned run of equal source classes. Each equal word, including one assembled through multiple original windows or opening classes, lies inside one such run. Its first glyph pair `x₀ → y₀` is an observed arrow. The baseline carries it through the terminal before-emission state, even at the end of the run. At every aligned state through that boundary the relative glyph map is `M = E D⁻¹`.

| Observed returns | Terminal test in the baseline |
| --- | --- |
| Both | The terminal glyph pair is `x₀ → y₀`. The transported pair means the two readers occupy the same site. Reader injectivity gives equal letters. |
| Left only | Terminal equality would require `x₀ → y_d` with `y_d ≠ y₀`. The same source glyph cannot have two images. |
| Right only | Terminal equality would require `x_d → y₀` with `x_d ≠ x₀`. The same destination glyph cannot have two preimages. |
| Neither | This rule leaves the terminal relation untested. |

The proof needs only the guards supporting the equal word. Rebuilding the baseline with those very guards suffices, so redundancy does not depend on borrowing guards from the full repair or a competing branch. In a solver that stores charts, the signed terminal relation is a projection of the existing chart facts. [Fixed-action transport](RELABELJOIN_20261109.md#exact-law-and-its-limits), [return law](EYE_FACTS.md#return-facts-and-controlled-limits--step1248), [repaired baseline](../results/editcells_1267_20261110/LAW.md), [frozen protocol](../results/returnletter83_1639_20261122/PROTOCOL.md).

## Exact controls and stop

The independent card-destination replay covered **13,167,360** ordered terminal comparisons on three cards, including **13,115,520** with a repeated letter in the word. It checked every injective reader pair, every fixed move table, every ordered pair of distinct entrance decks, and all words of lengths 2–8. The **2,361,960** equal and **4,723,920** unequal conclusions had **zero** errors. The **6,081,480** two-nonreturn cases supplied no clause and included **4,221,720** equal and **1,859,760** unequal terminal pairs.

The physical 83-card fixture used 27 readers, 26 width-four rows and the pinned identity row. All 729 adjacent reader checks passed. Its target endpoint pair `(0,2)` and `(2,4)` sits outside every primitive source tie. Neither equal-word clock has a direct edge between the two target occurrences. The two recorded paths use `opening:O0`, `copy:C10` and `copy:C11`. Across genuine both-return and the two one-return orientations, all **7** generated clauses replayed and agreed with the source. The independent chart checker found the target relation in **3/3** cases. The pinned mode-zero oracle reproduced the transitive run and rejected equality probes in both one-return cases. The exact control yielded **0** qualifying novelty witnesses.

Changing one physical source letter in the fixture while keeping its key created a false `copy:C10` and an incorrect terminal conclusion under that guard. Retracting `copy:C10` removed the targeted clause and the baseline conflict with terminal equality. The same retraction removed the target in all three genuine fixture variants. Guard paths and both oracle checks are recorded with the synthetic coordinates and glyphs. [Exact replay receipt](../results/returnletter83_1639_20261122/PRECHECK.json).

The paired pilot, edited arms, independent fixed-table reference, and confirmation were gated off. No public glyph or sealed packet was opened. The selected S3 geometry and alternate repairs stayed untouched. The exact incremental yield is zero under the specified baseline. There is no measured public increment, placement, solver handoff, or recovery-gate credit. The running search and staged successor were left untouched. [Stage checkpoint](../results/returnletter83_1639_20261122/CHECKPOINT.json).

## Timing and replay

Charged start was **2026-11-22 22:11:23 UTC**. The monotonic awake clock is macOS `CLOCK_UPTIME_RAW`. The serial numerical worker used **34.11 awake seconds** and **33.50 CPU seconds**, including the in-process native oracle calls. Compiling that oracle used another **4.36 CPU seconds**. [Start clock](../results/returnletter83_1639_20261122/START.json), [reproduction](../results/returnletter83_1639_20261122/REPRODUCE.md), [closeout](../results/returnletter83_1639_20261122/CLOSEOUT.json).

NEXT: Benchmark whether materializing the existing end-state chart relations as guarded reader clauses speeds propagation on fresh width-four practice packets.
