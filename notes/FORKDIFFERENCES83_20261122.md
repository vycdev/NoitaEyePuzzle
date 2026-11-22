# FORKDIFFERENCES83 · Step 1633 · November 22, 2026

The width-four rule raised the conditional minimum number of hidden differences from two to three in four of the five public 16-emission windows. It left the E1/W1 minimum at two. The summed increment of four fell within the English unrestricted reference range, which closed the frozen solver handoff. No numbered Eye fact was added. No readable puzzle text appeared. [Frozen protocol](../results/forkdifferences83_1633_20261122/PROTOCOL.md) · [Public receipt](../results/forkdifferences83_1633_20261122/PUBLIC.json)

## Necessary bound from a shared reset

Write `D_L` and `D_R` for the left and right decks as functions from sites to glyphs. Then `R = D_R ∘ D_L⁻¹` sends a left glyph to the right glyph at the same site. The decks start the same. While they are identical, equal emitted glyphs imply equal readers and equal letters, since the cards and readers are distinct. Those letters apply the same update. Induction therefore makes the decks identical through the common opening, and the first unequal glyphs force unequal letters at that fork.

For a letter `a`, write the site push as `P_a = T_a ∘ C`, where `C` sends each site to its predecessor on the ring. After applying pushes `P_L` and `P_R`, the relative glyph map is `R' = D_R ∘ P_R⁻¹ ∘ P_L ∘ D_L⁻¹`. In particular, equal letters leave `R' = R` and force an arrow from the left emitted glyph to the right emitted glyph. With unequal letters, `R'` can differ from `R` on a domain glyph only when the two pushes send its left-deck site to different destinations. Because they share `C`, these sites lie in the inverse image under `C` of the union of the two perturbation supports. Each support has at most four sites, giving at most eight changed images per unequal update. From the identity at the fork, `R` then moves at most `8q` glyphs after `q` earlier unequal updates.

The arrows from any continuous run of equal letters must form a partial bijection. A source with two targets or a target with two sources makes the run impossible. Every endpoint of a nonidentity arrow must move, including an endpoint seen only as a target, since a fixed target would have two preimages. Conversely, a consistent partial bijection decomposes into fixed arrows, directed cycles and open directed paths. Close each open path within its own endpoints and fix the leftover glyphs. The resulting permutation moves exactly the counted endpoints, establishing the support floor for a single run.

The dynamic program stores the last nominated unequal position and the number of unequal updates through that position. It starts at fork offset zero with count one. An edge to the next nominated unequal position checks the intervening equal run for a partial bijection and the current `8q` ceiling, then increments the count. An edge to the end only checks the final run. Keeping every reachable count matters because later support ceilings grow with the count. The uncapped comparator removes the ceiling. This relaxation drops the arrow constraint at each unequal emission and permits an arbitrary new map after that update. A minimum or a surviving schedule describes the relaxation. A physical history also needs one set of letter rows that realizes all map transitions and reads from the shared reset. There are no inferred letter names or authenticated copies. [Implementation](../scripts/forkdifferences83_1633.py)

## Controls and matched panels

The two enumerators agreed on 1,920 arbitrary-window checks and 35,904 comparisons on 11,968 physically replayed toy path pairs. The tiny decks have four, five or six cards, with both width-two and full-width keys. The finite completion check independently verified 4,224 partial-bijection support floors. In a constructed legal 83-card unrestricted witness, the reset is the identity, all perturbations except letter 1 are the identity, and letter 1 shifts sites by two. The two branches share two opening letters and differ only at the fork. The 15 following equal-letter arrows force 17 moved glyphs against a cap of eight. The uncapped minimum is one and the width-four minimum is two. [Precheck and witness](../results/forkdifferences83_1633_20261122/PRECHECK.json)

Each matched pair uses the same nine-body geometry, natural-language root, exact sparse edits and reset in both arms. Each representative window has the forced fork difference and two further changes. There are 24 matched pairs, 48 packets and 49,296 physically replayed emissions. The width-four rule preserves all 120 width-four truth schedules. The uncapped rule preserves all 120 unrestricted truth schedules. The width-four rule rejects 55 of those unrestricted schedules, at least one in every matched pair. Pilot and confirmation use disjoint source spans and seeds. [Pilot](../results/forkdifferences83_1633_20261122/PILOT.json) · [Confirmation](../results/forkdifferences83_1633_20261122/CONFIRMATION.json)

| Panel | Language | Pairs with added rejection | Unrestricted windows rejected | W4 score range | Unrestricted score range | Paired unrestricted minus W4 |
|---|---|---:|---:|---:|---:|---:|
| Pilot | English | 4/4 | 8/20 | 0–2 | 4–9 | 4–8 |
| Pilot | Finnish | 4/4 | 10/20 | 0–1 | 5–7 | 4–6 |
| Confirmation | English | 8/8 | 19/40 | 0–2 | 3–7 | 2–6 |
| Confirmation | Finnish | 8/8 | 18/40 | 0–3 | 5–8 | 2–8 |

The score in each arm sums the five increments in the minimum when the width ceiling is enabled. Rejecting a planted schedule asks whether those exact positions can survive the ceiling. Other schedules with the same count may survive. The controls are conditional on the specified sparse-edit and key draws.

## One public evaluation

The runner opened the public glyph file once, matched all 36 opening depths, and reproduced 12/80 aligned glyph agreements. The independent checker enumerated 580 candidate schedules through the winning cardinalities across both rules. The table gives zero-based fork positions within the framed body and schedule positions relative to each fork. [Public proof and glyph windows](../results/forkdifferences83_1633_20261122/PUBLIC.json) · [Receipt replay](../results/forkdifferences83_1633_20261122/VERIFY_PUBLIC.json)

| Pair | Fork | Uncapped minimum | Width-four minimum | One surviving relaxed width-four schedule |
|---|---:|---:|---:|---|
| E1/W2 | 2 | 2 | 3 | 0, 1, 5 |
| W2/E3 | 5 | 2 | 3 | 0, 1, 6 |
| E3/E4 | 9 | 2 | 3 | 0, 1, 5 |
| E4/W4 | 20 | 2 | 3 | 0, 1, 3 |
| E1/W1 | 24 | 2 | 2 | 0, 2 |

The score of four exceeded both width-four confirmation maxima, lay inside the English unrestricted range of 3–7, and fell below the Finnish unrestricted range of 5–8. The frozen rule required a positive score above all four confirmation maxima. These are descriptive range comparisons on eight reference draws per cell. The pairwise bounds depend on the shared-reset deck premises. Summing the pairwise increments counts pair-position incidences, which can share physical cells. The run earned no recovery-gate credit.

## Timing and retention

The conservative start was 20:13:41 UTC. Darwin's awake clock recorded research and replay complete at 323.366 seconds. The six sequential stages used 7.603 measured worker CPU seconds. Stage start and completion receipts record the clock and CPU readings. An initial path listing was broader than the results allowlist, and a Git index listing included raw paths. Both returned filenames only. Later content reads used named paths and the public read followed both gates. [Start](../results/forkdifferences83_1633_20261122/START.json) · [Closeout](../results/forkdifferences83_1633_20261122/CLOSEOUT.json)

Retained inputs for replay are the four existing local prose copies identified by their hashes and the five public glyph windows in the compact receipt. Retained outputs are the exact protocol, code, seeds, source and packet hashes, witness and checked enumeration counts. They let the next synthetic test compare a stronger transition constraint to this baseline. No generated packets or task scratch files were written. [Freeze](../results/forkdifferences83_1633_20261122/FREEZE.json) · [Reproduction](../results/forkdifferences83_1633_20261122/REPRODUCE.md)

NEXT: Test on matched practice pairs whether linking successive relative maps by an eight-glyph change cap strengthens the bounds.
