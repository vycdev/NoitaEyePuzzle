# Sampler-bin completion — step912

The original frozen independent-ranking checks all passed (minimum p=.028445).
For the diffuse copy laws those empirical bins need not be the true fifty
highest-probability topologies. To complete the task's stronger reading,
add exact top-fifty ranking before new validation draws. This changes no law,
order, parameter, price, arm, source, success threshold or prior frozen file.
The original counts remain intact and are never reseeded or replaced.

For recursive laws expand every finite split/orientation history as exact
Fractions, sum duplicate topology keys, and sort the resulting probabilities.
For copy laws enumerate every labelled unordered hierarchy on nine leaves.
In the uncapped geometric model, a topology's probability factors into parent
coefficients and a closed-form depth sum: at a node with k children multiply
p^(k-1); at each proper internal clade of size n multiply q^(n-1)/(1-q^(n-1));
at the root multiply1/(1-q^8). Parent coefficients multiply the normalized
weight into each arriving child from the earlier members of its parent clade.
Here p=1/13,q=12/13. This is a complete12,818,912-topology enumeration.

All endpoint caps are between96 and134. For each unlabelled shape compute a
rigorous positive-arithmetic upper envelope of the *capped* depth sum: a fork
with e=k-1 latent joining edges has weight p^e q^(ed) for d<96, and q^(ed)
for96<=d<=134. Each capped pmf is at most that edge envelope. The usual
strict-child-depth DP gives an upper probability for every topology, factored
by exactly the same parent coefficients. A1.00001 rounding cushion is applied
to the bound, and exact compiled capped probabilities are divided by1.00001
when used as pruning thresholds. Only probabilities below an already filled
fifty-entry heap are pruned. All remaining candidates get the full capped DP
in each actual order. Report enumeration counts, normalization checks,
evaluated/pruned counts, final cutoffs and maximum pruned bounds. Thus no
possible top-fifty topology is omitted by the uncapped shortcut.

Additional independent draws: seed(912,'exact_top50_check',setting_id), n=2^22
per each of24 settings, no ranking draws. Test those exact fifty probability
bins plus the residual by Pearson chi-square, p>=.01. Any failure overrides
the step as FAILED_CONTROL, including after the MAPW rows have been generated.
No replacement or tuned run follows a failed result. Fixed lexical key order
breaks equal-probability ties. The original independent-ranking tests are
supporting controls, with report-only multinomial calibration for sparse bins.
