# ONESTEPCYCLE83 · step 1623 · lane 3

**The pinned two-link chart failed the synthetic power test.** All eight W4
plants remained feasible, and none of the eight matched free-row charts was
excluded. Five of the free rows had more than four cycles when fully observed.
Their exposed arrows, like those in the other eleven charts, admitted a
single 83-cycle. The frozen requirement was at least three exclusions in
each language and six overall. Confirmation and public evaluation stayed
closed. No readable Eye text appeared. [Freeze](../results/onestepcycle83_1623_20261122/FREEZE.json),
[pilot](../results/onestepcycle83_1623_20261122/PILOT.json),
[gate](../results/onestepcycle83_1623_20261122/GATE.json).

| Pilot outcome | English | Finnish | Total |
|---|---:|---:|---:|
| Accepted pairs | 4/4 | 4/4 | 8/8 |
| W4 charts with verified completions | 4/4 | 4/4 | 8/8 |
| Free rows with full types outside W4 | 2/4 | 3/4 | 5/8 |
| Free charts with verified completions | 4/4 | 4/4 | 8/8 |
| Free charts excluded | 0/4 | 0/4 | 0/8 |

## Exact one-update rule

A deck maps sites to glyphs. Composition `FG` applies `G` first. At
before-emission state `p`, letter `a` reads a fixed site and the update gives
`D[p+1] = D[p] U[a]`. The forward transport of glyphs at equal sites is
`D[p+1] D[p]⁻¹ = D[p] U[a] D[p]⁻¹`. With `U = A T` and `A` the cyclic
advance by one, a physical card at old site `i` moves to
`T⁻¹((i−1) mod 83)`. Pushing cards this way and comparing the two decks at
the same sites verified the forward formula, including 654 asymmetric tiny
rows where reversing the arrow changes the permutation.

When `T` moves `k` sites, cut the `k` outgoing advance arcs in cyclic
order. Path `i` starts just after cut `i` and ends at cut `i+1`.
The updated permutation sends that path's end to the start of path
`T(i+1)`, writing `T` on cut indices. The table gives the exact
possible groupings of the paths into cycles. Each group of size `j` can
carry any cycle length at least `j`. Assign those lengths as
sums of positive path lengths and place the cuts at their cumulative
distances around the advance cycle.

| Perturbation | Sizes of groups of paths |
|---|---|
| Identity | The uncut 83-cycle |
| Swap | 1+1 |
| Three-cycle | 3 or 1+1+1 |
| Two disjoint swaps | 4 or 1+1+2 |
| Four-cycle | 1+3, 2+2 or 1+1+1+1 |

The exact menu is every partition of 83 into one to four cycles, with
respectively 1, 41, 574 and 4,109 types. Exact-four perturbations alone
already realize them all on 83 cards. For each reader `r`, the cuts
can be rotated away from `(r−1) mod 83`, which is outside the reader bank.
Then `U⁻¹(r) = (r−1) mod 83`, so the row cannot repeat the just-emitted
glyph at any next reader. The finite checks constructed all 4,725 types
for all 27 reader choices. They also exhausted 706 tiny physical rows and
15,123 distinct tiny partial charts against 50,360 full-permutation
restrictions, with three malformed charts correctly rejected.
[Tiny checks](../results/onestepcycle83_1623_20261122/TINY.json).

Every closed cycle of a partial one-to-one chart survives in any completion.
The other vertices are open paths and isolated singletons. Joining all of
these blocks end to start into one residual cycle attains the minimum.
The exact test is therefore the number of closed cycles plus one if any
vertices remain, with a limit of four. The witnesses retain each prescribed
arrow and account for every vertex.

## Guarded observations and controls

The requested alignment is W4/body 7, state 66 to 67, using zero-based
header-stripped clocks and before-emission states. The inherited footprint
has no direct link. It contains the two original two-link routes for this
single state pair, with run numbers in the CLOSECOPY83 implied-run order.

| Intermediate state | First copied offsets and carry | Second copied offsets and carry |
|---|---|---|
| E4 `(6,64)` | Run 59 offsets 0–7, carry to 8 | Run 61 offsets 0–5, carry to 0 |
| E5 `(8,65)` | Run 66 offsets 0–32, carry to 33 | Run 67 offsets 0–15, carry to 0 |

A terminal state can carry earlier observations. It supplies no
terminal-offset emission. Every included arrow joins two carried links
on the same intermediate glyph. The coordinate receipt traces each
offset to its original candidate incidences. The repair drops precisely
the nine raw window incidences touching `(6,70)` or `(7,83)`, keeps the
126 fixed background equalities and retains 360 distinct window pairs.
There is no reset at the punctures. Replaying the guard words gives the
single updated-letter conjugate in both routes. A deterministic paired
synthetic witness with the same guard geometry exhibited five forced
loops and needed six total cycles in the free arm. Its W4 arm was
feasible. [Footprint](../results/onestepcycle83_1623_20261122/FOOTPRINT.json),
[physical witness](../results/onestepcycle83_1623_20261122/POSSIBLE.json).

The random pilot used synthetic bodies projected from local English and
Finnish *Kalevala* slices onto the S3 geometry, then applied the two fixed
edits. Each pair shared its source, common reset, readers, masks and all
rows except the row governing the selected update. The free arm replaced
that symbol's row everywhere with a uniform permutation subject to the
same all-reader no-double rule. Admission used no cycle type or chart
selection. There were zero bad copies, malformed charts or caps.
The 16 charts had 3–7 arrows apiece and no closed cycles. Sealed replay
verified 16,432 physical emissions, 1,008 carried links, 119 two-link
proofs and all 83 distinct within-chart arrows, with 16 completion
witnesses. [Replay receipt](../results/onestepcycle83_1623_20261122/AUDIT.json).

The run started at **2026-11-22 17:59:07 UTC**. The gate closed at
**609.902 awake seconds** and **24.216 stage CPU seconds**, including two
corrected verifier errors. The first preflight passed its chart mapping to
the completion verifier in the wrong form before any pilot draw. The
post-seal audit needed to restore a JSON list to a tuple before the
certificate check. The audit adapter preserved the frozen experiment and
matched the complete pilot receipt byte for byte. A clean run of the
documented replay matched all eight scientific receipts in 13.332 awake
seconds and 12.906 CPU seconds. Measured peak RSS was 60,162,048 bytes and
free space stayed above 127 GiB. An initial filename inventory crossed
the results allowlist, and a ledger lookup displayed unrelated historical
arrow examples. The archived repaired glyph charts and public glyph
packet stayed unopened. There is no new Eye fact, solver clause, fitted
key, recovery credit or long-job change. The scripts and compact receipts
suffice to regenerate the synthetic run. [Clock](../results/onestepcycle83_1623_20261122/CLOCK.jsonl),
[audit correction](../results/onestepcycle83_1623_20261122/AUDIT_ADAPTER.json),
[reproduction](../results/onestepcycle83_1623_20261122/REPLAY.md).

NEXT: On synthetic packets, test whether partial state-66 card positions make the pinned arrows reject a W4 row by forcing more than four departures from the common advance.
