# Fixed-label covariance and exact moment certificate

Each retained mechanism has disjoint output blocks indexed by j. Block j is a
finite group G_j used in its regular action. Its complete mechanical state is a
tuple g=(g_j), not a mutable 83-card list. Letter a has a fixed route j(a), a
reader r_a in that block and public right increments h_(j,a). Emit
`D[offset_j + g_j*r_a]`, then replace every g_j by g_j*h_(j,a).

For arbitrary paired states g and f, define the output permutation on block j by
left multiplication by f_j*g_j^-1, conjugated through D. It carries the entire
output bank of g to the bank of f. Under ANY common input a, the relative element
`(f_j*h)*(g_j*h)^-1=f_j*g_j^-1` is unchanged. This proves one fixed relabelling
for every common continuation, including shifted passages. Readers are distinct
inside each routed block; blocks are disjoint, so the bank is injective.
Universal no doubles is exactly `h_(j(a),a)*R_j(a)` omitting r_a. The prototype
builder checks all A² next-letter cases. Odd S4 actions carry even readers out
of their subgroup; the analogous H27 coset/D16 reflection rules also prove the
omission. The remaining steps are selected from the exact legal finite set.

The output action is intransitive (block sizes 24/24/24/11, 27/24/32,
18/18/18/18/11, or 41/42). It is outside the transitive degree83 classification
of step511. The underlying right-action idea is established, and these machines
can all be represented as block permutation decks. Their novelty is the smaller
mechanical state and concrete independent/letter-routed drive topology, not a
theorem that covariance can evade all permutation representations. In
particular DUET83 is an explicit extension and receives no novelty credit.

Exact source moments are computed BEFORE synthetic packet generation. Let w_a
be a book's integer letter counts, T=sum(w), and Z=T²-sum(w_a²). For each voice,
the relative element d=g_left^-1*g_right evolves under unequal inputs as
`d' = h_a^-1*d*h_b`. Integer transition B[d,e] sums w_a*w_b over a!=b giving e.
Every row sums to Z. Integer reward R[d] sums those same weights when both
letters route to this voice and r_a=d*r_b. Before lag ell, the unequal state
distribution is v_ell=e_identity*(B/Z)^ell. The regular action has a fixed reader
only at identity. Under common inputs d is conjugated, so its identity mass is
unchanged. With empirical duration probabilities p_k and routed letter mass
W_j/T, exact lag occupancy is the sum over voices of

`P(K>ell) * (v_ell dot R)/Z + (W_j/T) * sum_(k<=ell) p_k*v_k[identity]`.

Integer vector recurrences and reduced Fractions evaluate this formula through
lag64. Equal-book/equal-language mixtures are exact. S2 expectation is 36 times
the first32 occupancy sum; all first32 lags have36 opportunities. The 1–4 and
5–8 occupancies are four-lag means. E8 is the ratio of expected counts, not the
mean packet ratio. NATURAL_K retains empirical duration but discards other
natural pair correlations; the TB3/A+BE3 whole-card cohort has its own source
law. This surrogate cannot predict six-floor joint frequencies or first-event
hazards. No exact prose/group prediction is claimed.

The second encoder materializes 83 labels and pulls positions by public
left-multiplication actions. It does not evolve group coordinates. Agreement
with the register encoder is an inductive check of associativity and action
orientation; group laws and every no-double reader pair are independently
exhausted. N7..9 scaled controls use two cyclic voices whose sizes sum to N,
both input routes, all initial group tuples and all binary words through length8.
This tests the generic implementation, not the existence of S4/H27 at tiny N.
Native full-size group tables and all three-letter words provide the additional
nonabelian checks. Rejected catalogue rows receive explicit finite product-tree
counterexamples, with their exact N7..9 rule scaling retained.
