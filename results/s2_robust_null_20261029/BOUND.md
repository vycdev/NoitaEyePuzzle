# Conditional return expectation, written before the arm-E pilot

Let H be the complete nine-body plaintext pattern (including which letters
agree), and I the frozen set of pair/time opportunities in S2. Its size is M.
For each opportunity u, let F_u mean that the two effective pre-output states
have synchronized, and r_u=P(F_u|H). Define q_u=P(output equality|H,F_u),
and p_u=P(output equality|H,not F_u). Linearity gives the exact identity

    E[S2 | H] = sum_u [r_u q_u + (1-r_u) p_u].

No independence between the 36 pair scores is required. At an identical state,
injective letter banks give q_u=1 for identical plaintext letters and q_u=0
for different letters. Equality of one output is not equality of states.
If off-synchronization relations are label-exchangeable, p_u is approximately
1/83. With the explicit assumption p_u <= 1/83+epsilon_u, the bound is

    E[S2 | H] <= M/83 + (82/83) sum_u r_u + sum_u epsilon_u.

The epsilon terms include conditioning on the first mismatch, no-double
constraints, reused key tables and the actual source pattern. This is a
conditional mixing approximation, not a uniform bound over all legal keys.
The empirical references below preserve all pair dependence and those effects.

For full_xgak, write D'=D o U_a for the copied physical deck, where U_a is
the fixed plaintext-letter permutation and emission is D[U_a(0)]. A common
suffix applies the same invertible action to both decks; unequal full decks
cannot merge during such a suffix. The distinct read images make the fork
outputs unequal. Subsequent different letters can in principle make the two
permutation products identical, so arbitrary histories do not have a proved
zero resynchronization probability. If the resulting relative permutation
is approximately uniform off synchronization, the per-position equality
probability is approximately 1/83 regardless of whether the next letters
agree. A uniform permutation conditioned nonidentity has a fixed-point
probability (82!-1)/(83!-1), essentially 1/83; the actual reused, constrained
action prior is not exactly this uniform law. Random initial labels alone
do not supply this argument: equality depends on sites, not their names.

For T_v2, the relevant state consists of two pitches/amplitudes, the voice-age
ordering used for release selection, cumulative phase modulo83, previous
output and the common tick parity. After different fork letters a,b the phase
difference changes by steps[a]-steps[b]. Distinct letters' steps are independent
uniform draws from1..82 under the frozen key factory, so a single isolated
fork has equal steps with probability1/82. Under an otherwise common suffix,
phase difference is constant. If it is nonzero, complete synchronization
cannot occur. If it is zero, overwriting both discrepant voices can make their
pitch/amplitude states agree; release rules can delay this. Previous-output
exclusion can still differ, but a later common output can erase that difference.
Absolute ages may differ while their ordering is behaviorally identical.
Further mandatory forks can also cancel phase differences. Thus r_u is not
identically zero, and a universal chance-only expectation would be incorrect.
For a genuinely isolated single fork, synchronization requires the equal-step
event, giving r_u <=1/82 and, under the same off-sync bound,

    E[S2 | H] <= M*(1/83 + 82/(83*82)) + sum_u epsilon_u
                = 2M/83 + sum_u epsilon_u.

This last bound does not apply without adjustment to multiple unequal letters
or to a conditioning event that selects key steps. For the full opening tree
we use the general identity and fresh packet-level simulation. A large tail
from these rare synchronization routes can matter even when the median stays
near chance. Arm E maximizes shared natural continuation under the mandated
forks; it is an adversarial source control, not a theorem that it maximizes
every possible legal source's tail. The stated binding pilot tests this route
before references or any new Eye measurement.
