# A stronger identity-path bound (post-main explanation)

This strengthens the frozen valid B bound without changing its exact full-path
predictor, selected assignments, pilot gate, budgets, inputs or verdict. It was
derived after main outcomes, and has no prospective test or selection credit.

An identity relative state stays identity when h_Xt=h_Yt; X_t and Y_t need
not be the same letter. Therefore

    E S2 >= B_collision
      = sum_(pairs,l=1..32) E[1[X_l=Y_l]
                             product_(t=0..l-1) 1[h_Xt=h_Yt]]
      >= B_frozen >= 0.

This is an exact lower bound under any correlated source. No independence of
successive fork letters, no homogeneous multiplier assumption, and no absorbed
later suffix are used. If the paired letters are a Markov source with initial
law nu and transition Q, define D_zz=1[h_x=h_y] and r_z=1[x=y]. Its lag-l
contribution is nu D Q D Q ... D Q r (l copies of D Q). For a general prose
source retain its actual history or full cylinder weights. The one-tick weighted
collision mass nu D 1 does not determine this product.

The exact S2 reward splits disjointly into: common-letter reward with every
previous update pair equal; common-letter identity reward after a genuine
nonidentity excursion; common-letter reward at the unique fixed reader of a
reflection; and unequal-reader reward. COLLISION_DECOMPOSITION checks that
these four integer counts sum to the already frozen predictor in all576
arm/calibration-group comparisons. The first term is B_collision.

The update floor cannot force B_collision positive. At odd prime degree,
N_update counts a subset of the unequal-update letter pairs, so N_update>=119
only bounds the UNIFORM collision mass from ABOVE:

    C_uniform <= 1 - 238/[A(A-1)].

It gives no positive lower bound; distinct legal reflections attain zero.
Natural pair weights can be unequal or zero and require their own source
statistics. The documented119 passage-map floor has an additional sampling
and support dependence; substituting N_update for it is invalid.
