# Grouped equal-length cycle cut: proof and global use

## Scope

The frozen control implementation tests groups of `r` cycles of one length `L`
that contain only nondesignated labels. It does not read actual inputs. This
note describes a safe extension that also groups cycles containing designated
labels. The extension is a lower-bound construction, not a feasibility test.

## Group moment bound

For a group of `r` disjoint cycles of length `L`, let `H` be the designated
labels assigned somewhere in the group and let `m = rL - |H|` be the number of
filler labels. The group uses distinct fillers internally. For every label
`x`, put `s_x = |T_x mod L|`; for a distinct pair define `M_xy` as the maximum
intersection over nonzero relative translations.

The total incidence in the group is at least

`I_min = sum(x in H) s_x + sum of the m smallest s_y among fillers`.

The total within-cycle pair intersection is at most `M_upper`, formed as:

* the sum of `M_xy` over all distinct pairs in `H` (including pairs that may
  actually lie in different cycles, which only enlarges the upper bound);
* the sum of the `m` largest filler scores `sum(x in H) M_xy`;
* the sum of the `K` largest distinct filler-pair values `M_yz`, where
  `K = floor(m/L) * choose(L,2) + choose(m mod L,2)`.

For any distribution of `m` fillers over `r` cycles, each cycle gets at most
`L` fillers. Convexity of `choose(q,2)` shows that `K` is an upper bound on
the number of filler pairs sharing a cycle: packing as many as possible into
full cycles maximizes that count. Every actual pair of labels can occur in at
most one cycle because all labels in this group are distinct. Therefore the
sum of actual intersections cannot exceed the top-`K` sum of distinct pair
maxima. The same distinctness justifies choosing the `m` smallest incidences
and bounding cross pairs by the `m` largest scores.

Across the `r` cycles, count multiplicity separately at every residue slot.
Different cycles have disjoint base-position sets. If `I` is total incidence
and `S` is total pair intersection, then the sum of squared slot counts is
`I + 2S`. Cauchy gives total used support slots at least
`ceil(I^2/(I+2S))`. This ratio increases with `I` and decreases with `S`, so
`ceil(I_min^2/(I_min+2*M_upper))` is valid. It can be maxed with any other
valid group floor.

## Safe combination with existing cycle floors

For fixed `L,r,H`, let `F(L,A)` be the already validated per-cycle floor for
designated subset `A`. Compute `B(L,r,H)` as the minimum of
`sum_j F(L,A_j)` over all `r`-partitions of `H` with `|A_j| <= L`, including
empty subsets. Every actual allocation of `H` has one such partition, and
each cycle's actual cost is at least its floor; hence the minimum over
partitions is still a lower bound. The grouped transition cost is the maximum
of `B` and the group moment floor.

An outer DP can process each length `L=1..n` once. At length `L`, it chooses
one multiplicity `r` and one subset `H` of the remaining designated labels,
then adds `rL` covered positions and marks `H` assigned. Keep states by total
covered positions and designated mask. Require `m <= |U|` and only admit
groups whose filler count is possible. The group moment uses distinct fillers
within that length group; permitting filler reuse between different lengths
is a relaxation and remains safe. Processing each length once ensures all
cycles of a given length are represented in one group rather than incorrectly
counted as independent opportunities.

For a fixed `L,r`, `B` is computable by a small subset DP over the at most
`k` designated labels:
`dp[j,S] = min_{A subset S, |A|<=L}(dp[j-1,S\\A] + F(L,A))`.
The coarse complexity is `O(3^k * sum_{L=1}^n sum_{r<=n/L} r)` for these
group baselines, plus the outer DP. With `n=82,k=8`, that is a finite
implementation target but has not been benchmarked here. Pair maxima and
sorted top-score prefix sums should be cached per `L`; recomputing them in
subset loops would be wasteful.

## Synthetic evidence and limits

The frozen source `group_bound_controls.py` has SHA-256
`c63cc8cf1d724e2d0903070a092c07d31620fbbaa594516f8ade4090fb097773`.
Its 24 fixed-seed small cases compare the `r<=1`, `r<=2`, and unrestricted
empty-designated group DPs against a literal cycle-address and partition
oracle. All pass. A fixed six-label local example has `L=3,r=2`: two
independent one-cycle floors sum to 2, the grouped floor is 4, and exhaustive
cycle/address assignment gives exact group minimum 6.

These controls validate only the stated small synthetic menu. The general
design above has not been implemented or tested at 82 labels, and no conclusion
about any actual ciphertext follows. A local group improvement alone is not a
global support improvement; only the complete outer partition DP can produce
a global necessary bound.
