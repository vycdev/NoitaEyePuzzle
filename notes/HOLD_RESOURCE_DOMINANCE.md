# Why the all-label resource bound does not merit an Eye run

A new necessary bound counts every nonheld frame label once. For a cycle of
length `L` containing labels `C`, its support is at least
`sum_{x in C} |T_x mod L| / L`, because the maximum individual residue count
is at least their average. Summing over cycles and allowing each label to
choose its own best length gives

`support >= ceil(sum_x min_{1 <= L <= 82} |T_x mod L| / L)`.

The [design and controls](../results/hold_transport_design_v1/DESIGN.md) prove
that this can strengthen the eight-designated-label relaxation. A synthetic
case improves its bound from 18 to 75, with a concrete assignment attaining
75. Twenty small exact controls pass. On the previously defined physical
27-position plant, however, it gives 10 versus the pair bound's 15.

Before running it on Eye data, the published input size gives a decisive
limit. Every label can choose `L=82`, so

`resource bound <= ceil(sum_x |T_x| / 82) <= ceil(914 / 82) = 12`.

There are only 914 events in the isolated first eight bodies. Each event
contributes at most one label/time pair, and deduplication within `T_x` can
only reduce that sum. The [existing independent bound](HOLD_ASSIGNMENT_PAIR_BOUND.md)
already certifies at least 20 for every valid hold. Taking the maximum with
this new resource bound therefore cannot improve it.

The [independently checked disposition](../results/hold_transport_design_v1/disposition.json)
records this argument. No actual input or result time sets were read, and no
new Eye screen was run. The resource inequality is sound and useful on some
inputs; the small value of the event-count ceiling makes it unhelpful here.
Further work needs a stronger constraint linking assignments or residue
unions, rather than a rerun of this formula.
