# Step 1915 · Frozen feasibility and power rules

## Physical model

The header-stripped frame contains nine bodies, with lengths 98, 102, 117,
101, 136, 123, 118, 119 and 113. Use the 36 opening forks from step 1883
and the window coordinates published by steps 1246/1267 and reused in 1883.
A asserts all 18 raw windows literally. B asserts the 1251 S3 backbone
0, 1, 2, 3, 4, 5, 6, 7, 8, 13, 16 and 17 literally. B retains the same
opening tree and full wire. The single 1886 release is part of the
practice geometry admission. It does not silently puncture a raw literal
window in either premise. The corrected bundle and glyph table remain
closed until a powered release.

`A(i)=i+1 mod 83` is the rotation pull on deck positions. For letter `x`
read site `r_x`, then rotate the actual cards left `s_x` positions and
swap two common fixed *post-rotation* sites by `T`. In pull notation
`U_x=A^s_x T` with right-to-left function composition. The 27 reader
sites are distinct and unrestricted. All 27 strides are distinct and
nonzero. The shortlist's 736.73 bits use a non-adjacent bank. The literal
free-bank model here costs at most 755.56 bits before quotienting by
coordinate symmetries. Practice draws retain the historical non-adjacent
bank. Affine position relabelling `p ↦ (p-a)/(b-a)` maps the swap sites
`a,b` to `0,1` and rescales every stride by the same invertible number.
This is an exact gauge over the prime 83 with free sites. Conjugating
every site by `T` sends every `A^s_x T` to `T A^s_x` and carries both reset
and readers along. The swap-before law therefore needs no separate test.

## Chart equation and exact decision

Write `D_A=R Q P_A`, `D_B=R Q P_B` for the entrance decks (site-to-glyph
maps), where `Q` is the move product from reset to the last common
opening state and `P_A,P_B` are the products after it. An equal source
letter chooses the same read site and applies the same right action.
Thus the entire literal run constrains one chart `D_B D_A^-1` on glyphs.
Let `d` be the sum of B's post-fork strides less the sum of A's. Pulling
powers of `A` through swaps rewrites `P_B P_A^-1` as `A^d` times at most
one conjugated transposition per move. Both nonempty paths have a common
terminal `T` that cancels, saving two. The nearest stated power bound is
therefore in the **fork** cycle `(R Q) A (R Q)^-1`. For the single reset
cycle `C=R A R^-1` the same `d` applies but the bound gains at most two
swaps per prefix move. Under odd deck size the parity is the parity of the
sum of the two entrance clocks. A fork's next glyphs need different
reader sites at the common state. Immediately after unequal fork letters
the relative chart is exactly a nonzero power of that fork cycle.

A cheap sound filter closes letter equalities, detects collapsed forks,
and checks all contiguous runs implied by the closure for chart
collisions. For `m` distinct arrows with `c` closed components, the minimum
swap distance to identity is `m-c`: close each open path individually.
For a full cycle the minimum is the number of closed components minus
one if every vertex already lies in a closed component. Complete the
open paths and unused vertices into one cycle and join every closed
component to it, or join the existing cycles when there are no other
vertices. Raise a floor by one on a parity mismatch. A failure under both
power classes refutes. These floors may leave candidates. The exact
stage enforces one common reset cycle, both shared-prefix transports,
one common swap, and consistent letter strides in the entire history.

The solver treats each source letter as the site at which it is read.
Each site has a bank index, with a left inverse and at most 27 indices.
A stride function and left inverse force distinct nonzero strides on all
used sites. Remaining sites and strides can extend the key arbitrarily.
The reset variables biject glyphs with positions. The observed prefix
trie shares common states. Starting at reset or the last emission of a
glyph, its position is advanced by subtracting the current stride mod 83
and swapping positions 0 and 1. Check ordinary reads at their clocks.
For the higher-index body of each literal window, constrain the distinct
arrows at the window entrance and reuse the chart for its copied reads.
Order the proof by body, then clock. Each substituted read is certified
by a checked lower-index body's read and the already certified earlier
events in its own body. All cards referenced by a transport are tracked
to the entrance. This determines all required trajectories by induction.
A legal source and key satisfy the encoding. Conversely a satisfying
reset and site/stride assignment reproduce all observations, with every
literal equality and fork; an independent push decode and physical
pull replay check the witness. No prose scoring enters either direction.

**Accepted** means a replay-verified witness from the blind decision.
**Refuted** means a sound filter contradiction or exact UNSAT.
**Capped** means unresolved. Tiny validation exhausts original ungauged
keys on 3 and 5 cards including keyless wires and checks the chart floors
by enumerating 5-card completions. `ss1915_FREEZE.json` binds this code,
Z3 version, geometry, source controls and the unpublished-in-this-run
Eye input pins already attested by steps 1886 and 1911.

## Matched pilot and release

Use PG4917 and PG42697 with the 1908/1911 reservation replay and book
pins, 1888 projection and 1911's guarded split edit. Alternate FORM and
QUOTE on 10 new matched sources per language with seeds
`ss1915/v1/pilot/{language}/{index}/source/{attempt}`. Reserve every drawn
interval. Use up to 10 source attempts per matched case and up to 1,024
key attempts per physical arm and source. All four arms preserve the full
83-glyph range, exact opening tree, zero adjacent doubles, raw and trimmed
window charts and the practice one-release rule. Plant key sampling
removes strides that create an adjacent double in an actually used
bigram, then draws independently from those domains until all 27 strides
are distinct (up to 1,024 draws per key). The per-letter-swap control
keeps that plant's reset, sites and strides fixed and draws distinct
legal swaps, each different from the plant swap. W4 and L1249 use step
1911's proposals and retain only distinct action rows. No synthetic key
or source letters enter the blind solver.

Use one solver worker, measuring CPU time for each decision including
construction and replay at 10, 60 and 300 seconds. First run both
premises on the full 80-packet panel. Carry terminal decisions forward
and retry capped cases from scratch in the same predeclared balanced
order, checking the step-wide CPU allowance before each dispatch. Keep
600 seconds available at the 60-second rung for deep retries. At the
300-second rung give first priority to English A and Finnish B plant 0,
then resume the order. If further dispatches exceed the 3,000 CPU-second
budget, preserve their existing caps and distinguish them from deep
retries. Stop as soon as at least 90% of the 160 decisions are terminal at
a completed rung. Require 10/10 blind plant accepts per language and
premise and at least 8/10 refutations in each matched control cell and
premise. A true-plant refutation is a correctness error and stops the run.

Only a passed pilot authorizes one read of the pinned real glyph table,
using both premises separately with the deciding rung's budget. Report
witnessed cycle and window powers when feasible. Report only separately
proved forced differences as forced. Do no language fitting or decoding
campaign. If the pilot remains undecided and both higher rungs resolve
previous caps, the longjob eligibility check requires that empirical
progress before building a checkpoint/resume job for A. If the pilot is
unpowered, leave both Eye premises unrun. There is no recovery-gate
credit in this structural test.
