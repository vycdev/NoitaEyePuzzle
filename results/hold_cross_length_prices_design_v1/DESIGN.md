# Cross-length filler prices: a dominance result

This is a synthetic-only design audit. It does not access first-eight inputs or
any prior actual numeric result.

Let a complete relaxed cycle partition have groups `g`, each with an integer
group floor `b_g` and a requirement to choose `m_g` distinct filler labels.
Across all groups, `sum_g m_g = |U|`, the size of the filler pool. The current
once-per-length bound makes `b_g` independent of which filler identities are
chosen: it has already minimized incidence sizes and maximized pair-overlap
scores over the whole pool.

For any fixed prices `lambda_y`, the proposed transition `b_g - max_{|F|=m_g}
sum_{y in F} lambda_y`, followed by adding `sum_y lambda_y`, is sound: for any
valid disjoint filler assignment, the relaxed independent choices can only
reduce the priced objective. But it cannot improve the existing bound. The
valid assignment itself is among those independent choices, and every valid
assignment uses each filler exactly once, so its total price is exactly
`sum_y lambda_y`. Therefore the independent priced minimum is at most the
unpriced path cost. This holds path-by-path and after minimizing over paths.
The same argument applies if filler identities may repeat within a group only
when they are actually required distinct in the valid assignment; the relaxed
independent selection must include every valid choice.

The proposed convex tangent can escape this no-go result only if it makes the
group lower bound depend on the actual selected filler incidences. For fixed
`H,m,L`, let `M_U` be a valid upper bound on total pair overlap for any selected
fillers, and `f(I)=I^2/(I+2 M_U)`. For `M_U >= 0`, `f` is convex on `I>=0`;
its tangent at `I0` is a lower bound. Thus for chosen filler set `F`,
`support_g >= alpha*(I_H + sum_{y in F}s_y)+beta`, where `alpha=f'(I0)` and
`beta=f(I0)-alpha*I0`. A Lagrangian relaxation can then minimize
`sum_{y in F}(alpha*s_y-lambda_y)` for each group and add `sum lambda_y` once.
However, this audit does not certify a useful bound from that construction:
the tangent may be weaker than the integer group floor, and an aggregate
group tangent must remain valid when designated labels are split among cycles.
No tangent implementation or full-assignment oracle was run here.

Conclusion: the simple “existing group floor minus filler prices” variant is
provably dominated and should not be implemented as a strengthening. A
filler-dependent tangent implementation remains a separate, unverified idea.

## Tangent experiment (`tangent_v1`)

The frozen implementation uses the exact rational tangent coefficients
`alpha=x0*(x0+4M)/(x0+2M)^2` and `beta=-2M*x0^2/(x0+2M)^2`, with the linear
case `M=x0=0` handled as `f(I)=I`. For each group it combines the priced old
integer floor with the selected-filler tangent term, maximizes over the two
frozen tangent points `Imin` and `Imax`, and runs the once-per-length DP over
exact `Fraction` values, adding each filler price once at the end. The tiny
menu used six seeded schedules at n=4,5,6 and all 162 price vectors on the
specified {-1/2,0,1/2} grid. Every result stayed below or equal to the exact
full-assignment oracle, but none exceeded its unpriced grouped bound. This is
an inconclusive finite menu, not a theorem that all tangent prices fail. The
first two driver attempts are retained with their documented harness errors;
only attempt_03 completed.

The initial six-case tangent menu had only one case with a relaxation gap; the
other five baselines already equaled the exact oracle. A second frozen menu
sampled 16 sparse schedules before finding six gap cases. The unchanged tangent
implementation closed the one-unit gap on two n=4 schedules: their old bound
was 2, exact assignment optimum 3, and tangent-priced bound 3. The other four
gap cases did not improve. This demonstrates the tangent construction can
strengthen the relaxation on tiny instances, but gives no evidence of actual
full-size runtime or improvement. Full fixtures and all sampled cases are in
`tangent_v1/attempt_04/result.json`.
