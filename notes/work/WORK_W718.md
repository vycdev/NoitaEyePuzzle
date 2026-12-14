# W718 — Could one sampler build the whole table before the deal? (Codex worker 4, GPT-6, 2026-12-14 11:08:52–12:05:29 UTC)

## Result
**Yes.** One sampler can build 27, 30, 74 or 82 consecutive rows immediately before the known deal.
Of the six fixed policies, only 83 bins with one skipped label per row and the last eligible label filled without a draw can do it.
Even the same skipped label throughout works. A second example skips each nonzero label exactly once in 82 rows.
With free holds, four small regions of the sampler triangle work. Five feasible rows already guarantee that some 82-row chain exists.
This shows possibility at the published state. It identifies neither the actual setup nor a decoder.

## Test as fixed before running

Fixed before the new calculation. The published deal and W681's two-row counts are known controls. Inputs and writes are restricted to the job instructions, the project rules, brief, data conventions, Batch 39 and W718, the targeted prior checks below, data/derived/{messages.json,trigrams.csv}, results/work/W671/deck.json and results/work/W681/equal_width.json. I own only this note, scripts/work/W718/, results/work/W718/ and temporary generated/work_W718/. No seed sources, message bodies, fitted key, language test, gate or provenance search.

Targeted searches of notes/IDEAS.md and data/research-map.json for 234899046, 16807, Park–Miller, rejection sampling, coupon collection, held labels, equal widths and pre-deal work found removal sampling (October 10–11 XGAK) and occupancy work, no equivalent shared-parameter test. [W688](WORK_W688.md) distinguishes integer and floating draws. [W695](WORK_W695.md) rejects whole shuffles. [W681](WORK_W681.md) follow-ups 8 and 10–11b test fixed familiar rules, rules constrained by the deal, or independently variable rows. Reuse W681/{equal_width,intervals,held,rounding}.py and W671/rounding.py for geometry, lookback, first completion and controls, with W671/count.py and noita_native_rng.py for the reference deck convention. The new constraint is **one arbitrary pair throughout setup**, free of the deal inequalities.

* Check c0 only, E1 W1 E2 W2 E3 W3 E4 W4 E5, JSON engine order versus CSV base-five reconstruction. Rebuild the entire W671 receipt including truncation. From S = 234899046, p = 2147483647, advance x ← 16807x mod p before every draw. On fresh identity exchange i from 82 through 1 with floor((ix + floor(p/2))/p). Check D9 and D, endpoints 1465118639 and 278659395 and slots 74..82. The known match earns no credit.
* Reconstruct W681's relaxation first. Allow independent sampler points, 82 or 83 bins per row, any valid last and hold conventions. Require the exact 225..252 final lengths, seven surviving second endpoint/range cells out of 56 and 196 total lengths, comparing all archived path counts and lengths. Recompute the other 46 as well. Then fix n = 82 ordinary, 83 ordinary or 83 skipping one arbitrary bin per row, crossed with drawing or forcing the final eligible bin, throughout. Six policies × four sizes 27,30,74,82. Also report the union with optional hold per row at fixed 83 and fixed last rule. No gaps or reseeds. Collect first arrivals. Stop on the first attainment of n − held − forced distinct eligible bins. In the forced case append the sole remaining eligible bin without advancing.
* Work backwards including S. Subdivide the triangle a,b ≥ 0, a+b ≤ 1 on every exact threshold of floor((n−1+a)x/p+b), equality high. Carry each surviving polygon to all its legal predecessor boundaries. Stop at a repeat of the terminal bin. Test exact first completion including every possible leading rejected draw. Keep distinct parameter histories or combine only logically equivalent continuations. Prove a finite lookback or mark beyond 4,096 draws per row unknown. Stop at 82 rows, two million polygon nodes (roots and new pieces at genuine splits) or 30 CPU minutes per implementation. Independently check emptiness by rational line sweep over the relevant arrangements. Verify feasible chains by actual forward first completion from their predecessor through the nine swaps, with rational parameters.
* Exhaust tiny full periods including ties, hold choices and first-completion boundaries. Check full-size forward plants including forced last and leading holds and a fixture feasible only when switching samplers. Use Python Random(718) for randomized controls. A mismatch or cap leaves affected claims UNKNOWN. A verified empty layer rules out all longer contiguous setups for that policy at S. A complete chain gives possibility only. This is a deterministic feasibility question with no statistical or readability claim. NOTHING if excluded, UNCLEAR for unresolved or merely possible setups, no SIGNAL from feasibility.

<details>
<summary>Follow-up rules, each fixed before that calculation</summary>

### Follow-up 1 — Constrain the held labels

Fixed after finding and replaying the long held/forced chain. Its holds were free in each row. Keep 83 bins, force the final eligible label and keep one sampler over the entire triangle. Require the hold in row j (zero at the **last** row, counting backwards) to be (u+jv) mod 83. Test all 6,889 schedules, including 83 constant, 166 unit steps in either direction, and every other arithmetic permutation. Find at least one full witness per attainable size, separately for constants and for nonconstants, checking actual row order and swaps. Test whether the original witness itself permits all different holds by exact matching. If it does not, also try all-different matching on the witnesses from Follow-up 2. A matching miss concerns only that chain. Positive claims require forward replay, exclusions require independent checks.

Use most recent reverse occurrences to propagate exact reachable schedule sets across shared prefix polygons. At a proposed predecessor f only the 81st or 82nd most recent distinct bin can be the terminal one. The choice depends on whether the hold is outside the first 81. Cross-check on tiny full periods, on the two-row sweep, on plants, and independently check longer contradictions by rational sweep of regions still alive or a covering relaxation. Use the same caps and label any incompleteness. No inference to other schedules.

### Follow-up 2 — Are complicated sampler fractions necessary?

Fixed before testing simple points. Check reduced common-denominator pairs (a,b)=(i/d,j/d) by increasing d through 64, lexicographic i,j, on the full triangle with 83 bins, a freely selected hold each row and forced last. Report the first attainable denominator by size and the first example. Include the vertices and handle exact ties by integer arithmetic. Stop when every size is witnessed and all smaller denominators exhausted. Verify failures and witnesses independently by explicit reverse row intervals versus recency, then forward replay. The order measures arithmetic simplicity only. It is not a prior or evidence of actual code. No word search. Same caps.

### Follow-up 3 — Simple samplers and prescribed holds together

Fixed after the 1/4 result and witness with a constant hold. Use the same reduced denominator order through 64 and require a fixed hold or an arithmetic schedule, separately reporting v=0, ±1 and the other steps. For row-number holds report backwards v=−1 with u=k or k−1 at size k (one- or zero-based ascending forward) and v=1 with u=1 or 0 (descending forward). On the same grid identify endpoint bias b=0, a=0, a+b=1, b=1/2 or 2b=1−a where applicable. Use the two-row obstruction as a prefilter, and first-completion forward replay for every selected positive. Stop at first witnesses for the named categories or exhaust the grid. A failure only concerns the finite grid unless an independent continuous check also closes it. No credit from feasibility.

### Follow-up 4 — What shape of sampler is necessary?

Fixed after the grid. Determine the full two-row region for the only surviving policy (83 bins, hold, force). Since two holds give one (u,v), the 325 schedules are exhaustive at this depth. Compute its area relative to the triangle and projections onto a, b, a+b and c=a+2b. Use **closure** for bounds and say which endpoint rules are excluded. At c=1 the sampler is reflection-symmetric away from ties, with equal first and last widths. At c<1 the low extreme is wider. These are geometric measurements, no probability model. Independently compare all surviving 696-lag sign cells, the summed area and projections by direct clipping versus threshold sweeps and envelopes. A necessary bound is for two or more rows.

Check sharpness for full tables at the closest-to-centred extreme(s) of that region (probe all vertices attaining the best bound and one relative-interior point per tied edge). Also try the one-sided limit from each incident feasible cell, and verify any attainment by both reverse methods and forward replay. For a vertex V of common denominator D, t=1/(2pD) toward an interior point changes only exact threshold ties, simultaneously over the whole PM stream, since any other signed comparison in bin units has magnitude ≥1/(pD). A limiting witness proves an infimum only. If the bound is insufficient, continue intersecting with successive row feasibility on the near side, to at most 82 rows or the stated caps. Do not equate a bound with feasibility.

### Follow-up 5 — Numerical sensitivity of the witnesses

Fixed before any floating tests. For each of the 166 replayed grid certificates and the free 1/4 case check the actual consumed draws for parameter and arithmetic sensitivity. Keep the same predecessor, holds and row rule, and require the identical full ordered table and boundary, or separately record a changed order with an unchanged boundary. Check using left-to-right IEEE binary64, all binary32, and binary32 fractions promoted for the multiply and add. Use x/p first and round constants at the indicated precision. Also bound the largest symmetric absolute tolerance below the nearest integer on any consumed draw in exact bin units, and check errors against an independent rational rounding implementation on representative paths and all changed bins. This is a fixed-witness sensitivity test only. No claims about particular software or a compiler. No new floating-point parameter search.

### Follow-up 6 — Complete one-parameter intervals

Fixed after the grid and bias bound. For 83 bins with one held label per row and forced last, quantify the range of viable offsets with a=0, and scales with b=0. Both are monotone in the free parameter and ties belong to the right. Compute the **exact union** for each requested depth allowing arbitrary holds, and separately with one constant hold throughout. The latter can use the independently certified two-row filter. At parameter 1 the earlier bias bound rules out both. Follow each sign history in parameter order until no live row remains or depth 82 is attained, then jump to its next exact breakpoint. Verify the intervals by a different algorithm using ordinary backward windows on a subdivision sufficient for each surviving history, including endpoints. Record isolated components, total lengths and full-depth examples. The two axes are subsets of the original triangle, no new model or seed source. Same limits per implementation. Do not extrapolate their lengths to a probability.

### Follow-up 7 — Does the whole viable set persist across table sizes?

Fixed after the two axes agreed at all four sizes. For the only surviving free-hold policy, compute the geometric area of all admissible points for each requested size, using exact threshold comparisons. The sets are nested. Equality needs a proof of extension of every viable sign history or a complete area calculation with the tie argument. Distinct areas refute persistence. Start from the certified two-row region. For a fixed sign word, invert an entire interval of endpoints via first arrival of the 81st or 82nd distinct raw label. Split a polygon only on ambiguous comparisons that could affect the required arrival times. Check the interval lemma against exhaustive small words and verify the resulting coverage with separate bounds on distinct counts or an independent subdivision. If the cap intervenes, retain only proved bounds from classified pieces, with the unresolved area UNKNOWN. Charge a single root per supplied two-row cell and both pieces of every new split. Same caps. Area is geometric, not evidence for a sampling prior.

### Follow-up 8 — Exact starts and a compact region certificate

Fixed after the first area calculation indicated five rows suffice. Retain the same 83-bin free-hold model. For 27, 30, 74 and 82 rows compute both the union of possible total draw counts over legal setup points and the intersection over points admitting that size. The latter asks if one predecessor works for every feasible sampler with the holds still free. Require agreement of the two cutoff implementations. At every distinct admitted total, construct an actual chain at a rational point. Check forward through the nine swaps, memoizing only physically identical edges or already checked suffixes. No origin search. Compress the five-row cells by exact cancellation of directed edges and check the boundary against the area, one-parameter intervals, extreme and small-grid controls. Relate the finite lookback explicitly to the 4,096 limit. No provenance or cipher inference. Same caps.

### Follow-up 9 — Short decision rule

Fixed after cancellation left 15 directed segments. Recover the backward draw index behind each non-axis line and test whether each loop is convex. If so, translate the loops into an OR of conjunctions of ordinary sampled-label tests. Validate this representation by exact clipping, face orientation, vertices, ties and independent chronology. Check minimality only among tests on specific individual setup draws with the triangle and fixed S given. To claim any line is essential, produce opposite decisions on points that agree on all other draws (use the full family of possible state thresholds analytically). Otherwise give only sufficiency. No new sampler settings, word or body search.

</details>

## What was run

From the repository root, `python3 -B scripts/work/W718/witness.py` reproduces both simple examples below in under a second, without the search or any saved result. The full calculation used the Python 3.9.6 standard library, assertions enabled, at most two CPU processes. Run the following sequentially to regenerate the [compact results](../../results/work/W718/).

```sh
set -e
for name in relax chain verify tiny audit affine affine_controls limits simple grid grid_check \
            region extreme outer precision axes axis_check coverage coverage_check support
do
    python3 -B "scripts/work/W718/$name.py"
done
python3 -B scripts/work/W718/coverage_check.py --support
for name in certify decision figure witness
do
    python3 -B "scripts/work/W718/$name.py"
done
```

| [Scripts](../../scripts/work/W718/) in run order | Scope | CPU seconds |
|---|---|---:|
| relax, chain, verify | Two independent rows, inherited polygons, separate sweep | 95.35 |
| tiny, audit | Finite oracles, full plants and physical replay | 4.81 |
| affine, affine_controls, limits | 6,889 schedules and independent upper certificate | 36.86 |
| simple, grid, grid_check | Fractions, matching, 38,983 grid points | 172.36 |
| region, extreme, outer | Two-row projection, sharp bound and its verification | 39.24 |
| precision | 167 full tables × 3 arithmetic variants | 7.22 |
| axes, axis_check | Both full one-parameter families | 82.89 |
| coverage, coverage_check | Exact area by two cutoff methods | 254.06 |
| support, coverage_check --support, certify, decision | Predecessors, boundary, all totals and short rule | 293.48 |

The completed receipts total 986.26 CPU seconds, excluding development, the plot and standalone example. The 24 result files total 235,619 bytes. The largest is 55,111 bytes. The largest completed node count was 396,647 in relax, including its sweep cells. The slowest individual receipt was 177.23 CPU seconds. Every reported decision finished within the caps.

An initial relaxation assertion caught an erroneous allowance of 80 raw labels for 82 bins. I corrected the implementation to require at least 81 and restarted before running the shared test. I interrupted redundant enumeration of long positive chains, repeated witnesses of already proved schedules, and an overly wide auxiliary sweep. The latter used 1,917,458 sign probes through three rows. Its partial fourth layer earns no credit. The completed checks below stop after proving existence where sufficient and sweep later lines only inside surviving regions. The environment blocked a process listing intended to check my two jobs. I interrupted only my own command sessions.

## Results

### What actually works

For k rows, count j down from k−1 to 0 on a single stream. Each row skips one designated bin, called the hold. Discard its draws and all repeats. Record the first 81 distinct eligible bins in arrival order, then append the sole remaining eligible bin without advancing. Start the deal on a separate identity deck at S.

* **Constant hold.** Use `floor(576x/(7p))`, so a=2/7 and b=0. Always skip 82.
* **Distinct holds.** Use `floor(82x/p + 3/11)`, so a=0 and b=3/11. Skip `11(j+1) mod 83`. This visits exactly the 82 nonzero holds in the long table.

| Rows | Constant start | Draws | Distinct start | Draws |
|---:|---:|---:|---:|---:|
| 27 | 1080008960 | 8611 | 419559373 | 9617 |
| 30 | 87665980 | 9777 | 76253641 | 10829 |
| 74 | 2009127233 | 23601 | 1265185227 | 25328 |
| 82 | 2044484946 | 26038 | 1862966817 | 28028 |

All eight [standalone replays](../../scripts/work/W718/witness.py) finish at **234899046**. Both JSON and independently evaluated CSV digits give c0 = `50 80 36 76 63 34 27 77 33` in the required order. The rounded deal yields these nine in slots 74..82, ending the ninth draw at 1465118639. The full shuffle ends at 278659395. I reproduced every W671 deck field and checked both [D9 and D](../../results/work/W718/relax.json) using swap-pop with direct powers. Truncation puts 51 in slot 74. No later deck position or stop is established by this check.

### Policy decision

The [independent-row relaxation](../../results/work/W718/relax.json) reproduced W681. Across the two final and 56 preceding endpoint/range cells, 76,464 return paths agree with 243,777 full-arrangement cells after truncation at first return. Either final range allowed 225..252 draws. Of the 56 preceding cells, seven worked. For n=82 those follow final lengths 225 and 249. For n=83 they follow 225, 230, 234, 249 and 250. The union of totals is 501..696 (196). The 46 cases previously pruned by a wider test were all recomputed.

Now fix the sampler and policy. Peaks count **raw** distinct bins, including the terminal, through the last possible start. The preceding peak is conditional on a legal final row.

| Bins | Skip | Last | Final lengths | Preceding peak / minimum needed | Outcome |
|---|---|---|---|---:|---|
| 82 | none | draw | 251..252 | 69 / 82 | At most one row |
| 82 | none | force | 225..252 | 79 / 81 | At most one row |
| 83 | none | draw | none | final peak 82 / 83 | No row |
| 83 | none | force | 233..252 | 81 / 82 | At most one row |
| 83 | one | draw | 233..252 | 81 / 82 | At most one row |
| 83 | one | force | 225..252 | 82 / 81 | All four sizes |

The optional-hold 83-bin cases have the same possible boundaries as the corresponding one-hold cases. For example, forcing without a hold uses 82 raw labels, also possible by holding one seen nonterminal. These variants share draw counts but can build different tables. The successful case has **137 ordered length pairs, 103 totals (523..625)** and 397 histories when the allowable hold masks are retained. The [clipping search](../../results/work/W718/chain.json) checked 191,896 one- or two-row representatives forward. The [independent sweep](../../results/work/W718/sweep.json) matched all history digests and peaks across 40,008 and 38,304 full cells through lag 696, then replayed one point per length sequence and policy. The first 82-row polygon witness consumed 24,745 draws from 1937346039. A [separate replay](../../results/work/W718/audit.json) checked all requested suffixes.

### How to decide a sampler with eleven draws

For a fixed pair in the triangle let `x_d = S × 16807^(−d) mod p` and `J_d = floor((82+a)x_d/p + b)`. Offset d=0 denotes S itself. With 83 bins, free holds and forced completion, **a setup exists if and only if all equalities on at least one line below hold**. This criterion applies separately to every requested size.

| Region | Required sampled labels | Share of whole triangle |
|---|---|---:|
| A | J₅₂=18, J₂₇₉=73 | 0.31064% |
| B | J₂₉₈=28, J₃₅₉=82, J₃₆₀=21, J₄₀₉=72 | 0.07984% |
| C | J₁₅₆=40, J₂₁₈=24, J₄₃₅=75 | 0.23170% |
| D | J₀=9, J₅₆=18, J₂₇₉=73, J₄₃₅=75 | 0.29298% |

![Four admissible sampler regions, enlarged inside the full triangular domain](../../results/work/W718/region.svg)

The union has area **0.9151704857% of the triangle**. Exact [component tests](../../results/work/W718/decision.json) use floor with ties high. Plot strokes only show the geometry. The rule decides existence with freely chosen holds. It cannot certify a specified hold sequence.

### Why the exclusions and the full region follow

1. **Split only at genuine thresholds.** For state x write `(n−1)x = qp+r`. The output is q or q+1, the latter exactly when `ax+pb ≥ p−r`. No remainder is zero. Moving a little toward (0,1) makes all ties strict high without disturbing finitely many strict comparisons. A further small move into the interior preserves the history. Thus no comparison history exists only on an edge. Clipping used integer homogeneous vertices. The independent enumeration followed both sides of each line between rational crossings, flipping concurrent lines together.
2. **Invert first completion.** A terminal label must be eligible and new. Scanning backwards, its next occurrence kills that branch. Before that repeat, with a hold and forced last, 81 raw labels require skipping an absent label. With 82, skip a seen label other than the terminal. These cases are sufficient because the terminal supplies eligible first arrival 81. Including leading rejects is essential. Independently I removed each possible hold and located the exact window of first-arrival ranks. For the relaxation the nearest prior samples bracketing the terminal at separation ≤p/n force a repeat. An interior bin is at least that wide and an outer bin cannot exclude both neighbours. The largest such lag needed there was 447.
3. **Propagate whole intervals.** On the reverse stream, let Fᵣ(e) be the exclusive cutoff at which r different raw labels have appeared starting at offset e. For a fixed r, a boundary f is admissible for end e exactly when `Fᵣ(e) ≤ f < Fᵣ(e+1)`. The right inequality says deleting the terminal loses a required distinct label. The cutoffs are monotone, so over ends L..R these intervals concatenate to `[Fᵣ(L), Fᵣ(R+1))`. Take the union for r=81 and 82. If both intervals are nonempty they touch or overlap. Indeed, if the later window has reached 81 before the earlier reaches 82, both then contain the same 81 labels, so their 82nd cutoffs are equal. Equal 81st cutoffs likewise imply equal 82nd cutoffs. The result is one integer interval or empty. Start with L=R=0. This merging uses the freedom to choose each row's hold independently.
4. **Verify all points.** In each surviving two-row cell, bound each label's first possible and first certain appearance. When their order statistics disagree, split on a disputed threshold. The [second calculation](../../results/work/W718/coverage_check.json) instead scanned successive draws, enclosing the count by guaranteed labels and the union of possible labels. It split in a different order. The two partitions have 13,133 and 13,138 leaves and agree on every exact [area by maximum depth](../../results/work/W718/coverage.json). Of the whole triangle, 4.26716008% stops at two, 0.26321707% stops at four and 0.91517049% reaches 82. No other depth from 2 through 81 occurs. The same sampler points work at every requested size. A particular short chain need not extend. The tie argument applies simultaneously through all these finite windows.
5. **Check the short rule.** Cancelling oppositely oriented internal edges of 671 five-row pieces leaves 15 segments. Both subdivisions give the same boundary. Re-clipping on the sampled-label requirements alone gives the four convex components exactly. The 13 non-axis segments use 11 distinct states. On each segment choose an interior rational a=A/D in lowest terms with `pD/gcd(82D+A,pD) ≥ p`. A simultaneous tie at another state would require a nonzero state difference divisible by that number, impossible in 1..p−1. For common denominator M of the point, changing b by ±1/(2pM) therefore changes only this state. All 13 pairs give opposite decisions and pass direct replay. Thus all eleven state tests are essential for a fixed subset of individual draw labels. Arbitrary arithmetic predicates are outside this minimality claim.

### Predecessors and lookback

A total of d draws fixes the predecessor to x_d. Both [first-occurrence](../../results/work/W718/support.json) and [distinct-count](../../results/work/W718/support_check.json) calculations give these **inclusive** intervals. The intersection allows different holds at different sampler points.

| Rows | At least one feasible point | Count | Every feasible point |
|---:|---|---:|---|
| 27 | 7627..9624 | 1,998 | 8171..8259 |
| 30 | 8341..11099 | 2,759 | 8937..9624 |
| 74 | 21113..26008 | 4,896 | 22446..24767 |
| 82 | 23419..28602 | 5,184 | 24745..27063 |

Seven rational representatives cover all 14,837 size/distance pairs. [Physical verification](../../results/work/W718/certify.json) replayed 15,587 distinct row edges within these checks, sharing identical edges and verified suffixes. It repeated the nine swaps for every pair. In particular any single distance from 24,745 through 27,063 suffices for 82 rows at every viable point, with holds chosen for that point. The longest selected row took 727 draws. All 30 boundary vertices or midpoints and reduced denominators through 16 gave 763 distinct probes, 24 accepted, with complete agreement.

The interval method directly needed at most 712 draws to determine either endpoint cutoff. Its crude whole-interval bound 5,379 includes the spread of *different* possible row ends. I checked the interior offsets too. Through the largest required endpoint, 28,603, every window of length 4,096 contains a complete aligned 2,048-draw block. For every fifth-row cell, each of the 14 such blocks starting at 2048,4096,…,28672 has **all 83 labels guaranteed** across that cell. Therefore even the interior 82nd-arrival cutoffs occur within the limit. The earlier finite layers used explicit terminal returns or exact cutoffs. No gaps, waits or arbitrary padding enter the totals.

### Follow-up results

* **1–3, prescribed holds.** With reverse row index j, test h=(u+jv) mod 83. For each predecessor the 81st most recent raw bin supplies the terminal if h lies outside the 81 most recent bins. Otherwise use the 82nd. Propagate bit sets of schedules only at the same depth, offset and sampler history. Once a schedule reaches 82 it supplies every shorter suffix. The [counts](../../results/work/W718/affine.json) at depths 1,2,3,4,82 are **6,806, 325, 170, 166, 166**. A [separate vertical sweep](../../results/work/W718/limits.json) refined 2,458 two-row cells into 26,718 cells through lag 2400 and confirmed all masks through depth four. All 166 survivors have [forward witnesses at every size](../../results/work/W718/grid_check.json), 664 replays. The only constants are 22 and 82. The unit steps (u,v) are (21,1), (81,1), (0,−1), (23,−1). None of the four ordinary row-number conventions works at any requested size. Another 160 schedules have nonunit step. These 164 nonconstant schedules use distinct holds. Matching on the *original* chain allowed distinct holds at 27 and 30 but failed at 74 and 82, with six rows restricted to five labels. The distinct-hold replay uses different boundaries.
* **Simple numbers.** With free holds the first small point is (0,1/4) at trial 14. The other 13 reached at most two rows. Its [82-row example](../../results/work/W718/simple.json) starts at 1804474758 and consumes 24,116 draws. On that particular chain only the 27-row suffix admits all-distinct holds among the requested sizes. The [arithmetic schedule grid](../../results/work/W718/grid.json) has 267 of 38,983 points reaching each requested size, including 43 of 1,261 on a=0 and 8 of 1,261 on b=0. The smallest common denominator is 7 for constants and other nonunit steps, 11 for unit steps. The first nonconstant, nonunit example is (0,2/7) with (u,v)=(10,12). A separate recency scan matched the depth histogram and first examples.
* **4, bias.** The lowest and highest bin widths are (1−b)/(82+a) and (a+b)/(82+a). Their equality requires a+2b=1. The [two-row region](../../results/work/W718/region.json) covers 5.44554764% of the triangle and has supremum 585233781/757954993 for a+2b. That vertex itself allows one row and the inward limit two. Best-first clipping lowered the supremum to 1400877114/p for three and four rows. For five through 82 the sharp condition is **a+2b < 177065781/287702249 ≈ 0.6154480252**, necessary but insufficient by itself. A [witness approaching that vertex](../../results/work/W718/extreme.json) works for all four sizes. The [independent upper check](../../results/work/W718/outer.json) found no fifth row above it and checked every inequality along the inward segment. Exact equality cannot work since moving slightly toward (0,1) would preserve the word and increase the objective. This also excludes b=1/2, a+b=1 and every symmetric sampler.
* **5, arithmetic.** Across nine parameter pairs, [166 selected schedule witnesses plus the free 1/4 example](../../results/work/W718/precision.json) retain every bin, row order and endpoint under all three arithmetic variants. The minimum distance to an integer over the consumed draws is 52195/36507221999 ≈ 1.430×10⁻⁶ bin units. Uniform absolute errors strictly smaller than that preserve every bin. The test included 106,155 independent exact-rational rounding checks. This covers the 82-row certificates, with no inference about any implementation in the game.
* **6, axes.** The [streaming sweep](../../results/work/W718/axes.json) and [window inversion](../../results/work/W718/axis_check.json) agree. At a=0 the full free-hold interval is b ∈ [523545264/p, 622416514/p), with only hold 22 possible as a constant on [599431917/p, 605642636/p). At b=0 the free interval is a ∈ [7292339/26099894, 311208257/965191301), with only hold 82 possible as a constant on [7292339/26099894, 97419077/339266687). Each interval is the same at all four sizes. Follow-ups 7–9 supply the full-region, predecessor and short-rule proofs above.

### Controls

* [Tiny periods](../../results/work/W718/tiny.json) cover primes 5,7,11,13,17,19, 16 period/range combinations and all 190 nonzero endpoints across those combinations. Vertical slabs including exact faces gave 2,296 probes, 1,032 with ties. Literal forward simulation checked 51,064 rows and agreed on 86,224 histories through depth three including hold masks. For p=11, multiplier 2, four bins, no hold and last drawn, two five-draw rows go 3→8 at (3/10,3/5), then 8→3 at (3/10,0). **No fixed pair** admits even two such rows ending at 3. This tests that resetting the polygon between rows would give a false positive.
* Eight full-size 82-row plants (54,038 entries) exercise every policy including optional holds and 85 leading held rejections. Their actual branches survive clipping, direct exclusions and independent physical replay. Four additional supplied-schedule plants and [3,584 tiny schedule cases](../../results/work/W718/affine_controls.json) pass. The interval identity agrees with 194,127 exhaustive short-word/endpoint-interval cases on alphabets 3..5. These controls supply no recovery-gate credit.

## Limits

**UNCLEAR for the author's setup.** The mathematical existence question is settled for this menu. It uses the published S and a fresh identity deck for the deal. A free hold can change every row. The 166 arithmetic schedules may require different samplers. The region and draw counts do not measure prior probabilities, identify a seed source, tell which rows were built or predict the body. Alternative bin widths, reseeding, gaps or setting up by removal or whole shuffles lie outside the test. No plaintext was generated, selected or read. The only Eye labels examined were the nine c0 controls. This work involved no fitted key, word search or gate and produces no new cipher signal.

## Next

The fixed-sampler question is exhausted here. The exact viable region, the predecessor intervals and two forward constructions settle the requested feasibility tests. If an independent setup routine becomes available, compare its actual rounding and hold sequence against the four-region rule and replay the prescribed counts (about 10–20 minutes). No further sampler tuning is needed for this item.

WORK_SUMMARY id=W718 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=57
