# Forbidden glyph pairings after shared openings

## The constraint

Let `D_L` and `D_R` send a site to its glyph. The pre-emission permutation `R = D_R ∘ D_L⁻¹` pairs glyphs at the same site. Equal emissions from identical decks force equal letters because the cards and readers are distinct. Their updates agree, so induction gives the identity map at the first unequal glyphs. At every later emission, `R(x) = y` holds exactly when the left glyph `x` and right glyph `y` were read from the same site, and hence when the letters agree.

If `P_L` and `P_R` are the two site pushes, the next map is `D_R ∘ P_R⁻¹ ∘ P_L ∘ D_L⁻¹`. Equal letters leave the map unchanged. With a common advance, the pushes for unequal letters can differ only on the preimage of the union of the two perturbation supports. This permits at most eight image changes under width four. The two searches use the same map at every pre-emission clock and the same update ceilings. The second requires `R(x) ≠ y` at each nominated unequal read. The step 1634 reference instead collapses the timeline to identity and nonempty equal runs, allowing eight changed images per intervening unequal update. The step 1633 support bound is a lower filter. All four bounds are conditional on the stated deck model. [Frozen protocol](../results/unequalfork83_1637_20261122/PROTOCOL.md)

The search retains all observed glyphs. For each signed prohibition, one spare glyph suffices to retain its source's immediate image if that image is unobserved. Deleting the remaining glyphs from every permutation cycle preserves the observed required arrows and the selected immediate images. A deletion reroutes only the predecessor of the deleted glyph. If the two predecessors differ, their surviving rows already disagreed. If they agree, a newly different image can only replace a disagreement in the deleted row. Thus deletion cannot increase a jump's Hamming distance. Rename the retained unobserved glyphs into the reserved spare names, and lift a reduced witness by fixing every omitted glyph. A three-glyph case independently verified that dropping all unobserved glyphs can falsely exclude a signed schedule.

## Exact checks

Original-deck enumeration agreed on 3,840 signed and unsigned schedule verdicts and 120 minima, with 74,412 deletion-distance checks. The solver made 327 forced SAT calls and independently replayed 248 tiny refutations. It rejected a false proof and checked a nonunit proof through the empty clause. Legal-key replay covered 240 paired paths and 4,320 emitted glyphs. It included 189 pairs with consecutive unequal emissions, 121 with a final unequal emission, and unequal reads with both equal and different glyphs (157 and 809).

The constructed 83-card window nominates offsets 0 and 3 as unequal. Offset 1 requires the arrow `0 → 1`, and offset 3 forbids it on the same map. The unsigned completion uses swaps ((0,1)) and ((2,3)) after offset 0 and keeps that map thereafter. A full-deck check accepts it. Independent proof replay excludes that schedule in the signed version. Both minima are one because a different schedule survives. [Precheck and witness](../results/unequalfork83_1637_20261122/PRECHECK.json)

## Matched pilot and stop

The five fixed windows were E1/W2 at framed offsets 2–17, W2/E3 at 5–20, E3/E4 at 9–24, E4/W4 at 20–35 and E1/W1 at 24–39. Each pair had matching prose, sparse edits, readers, reset and message lengths. The frozen seed blocks use fresh root intervals, disjoint across both planned panels and from the earlier 1633, 1634 and reserved 1630 intervals. The 16 pilot packets yielded 16,432 independently replayed emissions. All 40 W4 truths survived with the eight-image cap, and all 40 unrestricted truths survived with the cap removed. Both arms were scored with the cap in place.

| Language | W4 packet scores | Unrestricted packet scores | Strict unrestricted wins |
|---|---|---|---:|
| English | 0, 0, 0, 0 | 0, unresolved, 0, 0 | 0/3 scored, at most 1/4 |
| Finnish | 0, 0, 0, 0 | 0, 0, 0, 0 | 0/4 |

All 80 step 1634 minima were certified. Twelve exceeded the step 1633 support-only minima. Keeping intermediate maps raised none of the 79 certified same-timeline minima above the step 1634 reference. The forbidden pairings raised none of the 79 certified same-timeline minima. The remaining English unrestricted window was E4/W4 in seed 1637000101. Both full-timeline searches stopped unresolved on a three-difference schedule. The separate step 1634 reference certified a lower bound of four for that window, up from three under the support-only check. The pilot required complete scores and at least three strict wins in each language. Confirmation and the public read stayed closed. The shared-opening line ends here without a guarded solver handoff, a new Eye fact or readable Eye text. [Pilot](../results/unequalfork83_1637_20261122/PILOT.json) · [Audit](../results/unequalfork83_1637_20261122/AUDIT.json)

## Time and retained files

The run began at 21:03:41 UTC. The first pilot attempt hit a native proof-file error before saving a panel or a worker CPU reading. It was charged a conservative 523.774 awake seconds. On replay, a fresh process generated each proof with the parent waiting. Sixteen nonunit controls passed before replay, and the frozen inputs, search and limits stayed fixed. The replayed pilot took 698.772 awake seconds and 680.299 worker CPU seconds. Across all solve and proof-replay stages the awake charge was 1,229.466 seconds of 1,500. Recorded stages used 687.258 worker CPU seconds. The closing audit ended 1,832.452 awake seconds after the run start. [Interrupted attempt](../results/unequalfork83_1637_20261122/PILOT_INITIAL.json) · [Proof transport check](../results/unequalfork83_1637_20261122/TRACE_TRANSPORT.json)

Retained the solver, proof adapter, frozen seeds and source pins, compact verdicts and clocks for deterministic replay. The four existing pinned prose copies are the only corpus inputs needed. No new corpus or bulk proof copy was retained. The owned temporary directory held zero allocated KiB at closeout and was removed. [Reproduction](../results/unequalfork83_1637_20261122/REPRODUCE.md)

NEXT: Test whether a second known-letter practice message resolves width-four row assignments that are equivalent on the first.
