# All-label resource bound for arbitrary cycle partitions

For a label `x` and cycle length `L`, define `m_x(L)=|T_x mod L|`. In any actual cycle `C` of length `L`, the common support cost `c_C` is at least `max_{x in C} m_x(L)`, and hence at least the average `sum_{x in C}m_x(L)/L`. Summing over the disjoint cycles counts each label exactly once. Therefore every valid key has support

`S >= sum_x m_x(L_x)/L_x >= sum_x min_{1<=L<=N} m_x(L)/L`.

Because `S` is integral, `ceil` of the final rational sum is also a necessary bound. This is a deliberately relaxed all-label resource inequality: each label chooses its best length independently, so cycle-length compatibility, residue unions, and cycle grouping are dropped. It is polynomial to compute with exact rational arithmetic. A safe caller can combine it with the previous four-heavy and pairwise-eight bounds by taking their maximum on the same input.

The frozen strict synthetic case has 74 labels with `T_x={0,...,81}` and eight labels with singleton `T_x={x}`. Its prior eight-designated bound is 18. The resource sum is `74 + 8/82`, giving bound 75. A valid explicit cycle/address witness attains support 75: 74 singleton fixed cycles for the first group, and one 8-cycle for labels 74..81 with addresses `x mod 8`; each cycle has a singleton residue union. Thus the strict difference does not come from an impossible support threshold.

Seeded small event sets are checked against exact finite partition/address optima. A separate literal synthetic physical generator reproduces the previously frozen support-27 control, and both the resource and pairwise-eight bounds must stay at most 27. These are synthetic tests only; no actual data are read.

## Frozen results

The strict case computes prior pair8 bound 18 and all-label resource bound `ceil(3038/41)=75`. The explicit partition has 74 singleton cycles and one 8-cycle; its cycle support unions are all singleton, so it attains support 75. Thus the resource bound strictly improves this prior relaxation without exceeding a known assignment.

All 20 seeded N=2..6 controls put both the resource inequality and pair8 bound at or below the exact finite partition/address optimum. On the regenerated literal physical support-27 control, the resource bound is 10 and pair8 is 15; both remain below the planted support. The combined necessary bound would be their maximum (15) for that profile. Total synthetic run time was 9.954 seconds under the frozen 60-second cap.

The inequality is intentionally weak when each label has a favorable long period: independently minimizing each label's `m_x(L)/L` ignores shared cycle-length capacity. It is nevertheless scalable, exact-rational, and can be combined safely by maximum with other same-input necessary bounds.
