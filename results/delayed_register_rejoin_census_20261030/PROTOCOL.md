# Step 589 frozen definitions and expected controls

Recorded before running the new enumerator or path harness. Start UTC:
2026-10-30T08:05:41Z; deadline 11:05:41Z; delivery reserve 20 minutes.
One serial worker, numerical pools one, synthetic data only.

## Quantifiers

State g_t precedes emission at tick t. Emit E(g_t,x_t), then update
g_(t+1)=g_t h_(x_t). Both paths start at identity g_0=q_0=e;
x_0 != z_0. Ordered pairs and named inputs retain multiplicity. The first
positive state coalescence is K=min{k>=1:g_k=q_k}; the initial equality
does not count. First output return is R=min{t>=1:E(g_t,x_t)=E(q_t,z_t)}.
Initial outputs differ by injectivity. An empty minimum is infinity.
Universal future equality means equal outputs for every common input word,
not equality on one selected word. All output equality is literal label equality.

Regime C: every pair after tick 0 is common. K is 1 or infinity because
right multiplication is a bijection. We enumerate first-output-event prefixes
through R=6: a prefix at lag r contains the unequal tick-0 pair and r
common inputs. A separate count records prefixes still having no output
return through lag 6. Event-prefix counts at different r have different
lengths and are not added as if a fixed-length sample space. The receipt
also gives fixed-length counts after extending each first-return event to
lag 6 in m^(6-r) ways, and no-return prefixes have their original weight.

Regime D: arbitrary input pairs (including common pairs) are allowed while
states are unequal. On first positive state coalescence, all remaining inputs
are common. Count *terminal coalescence prefixes* of length K=1..6, with
no earlier positive state equality. For such a prefix, record the first output
return before coalescence, R in 1..K-1, or R=K when there was no earlier
output equality: at tick K every common input forces equality. That forced
probe has weight one, not m. Thus R=K is the stricter no-earlier-output-match
condition. A separate censored row counts all length-6 prefixes with no
state coalescence, classified by R in 1..5 or infinity. No output at tick 6
is counted for these noncoalesced paths. Optional common-suffix extensions
are certificates only, not extra event-prefix multiplicity.

Every finite prefix has integer weight one; there is no fitted or stochastic
source weight. Counts aggregate all legal tuples in one output-conjugacy
representative per faithful S3 action, with one fixed S3 state labelling,
reset identity, ordered injective readers and ordered updates on 1..3 named
inputs. No quotient by input renaming or group automorphism is taken.
Conjugate output actions and other initial states are reported as multiplicities,
not silently added. Full domain: all faithful S3 actions on 1..5 labels,
reachable six-state right register, full future-label coverage, covariance,
injective banks, universal no doubles and observable states.

## Preregistered controls

- The presentation r^3=s^2=e, srs=r^-1 yields six distinct elements.
  Distinct involutions a,b satisfy aa=bb=e and a!=b after one update;
  this abstract path alone is not a legal machine certificate.
- Faithful action representatives by label count 1..5: 0,0,1,1,2.
  The natural-plus-sign three-input cell visits 12,960 tuples, with
  10,080 reachable, 9,072 covered, 432 legal and 144 update collisions.
  These expectations come from the published 553 certificate, not new runs.
- The archived 553 physical banks/transitions pass all machine checks and
  replay its two published paths exactly. Its equal-update fork has K=1,
  R=1 under any common next input. It must not be reported as delayed K>=2.
- Fresh legal machines are reconstructed without importing 553 code.
  Unreachable, unused-label, abelian, covariance and no-double mutations
  must fail their corresponding checks. Distinct states never merge under
  one common input. Output-only coincidences must remain distinguishable
  by a common continuation, by observability.
- Literal path enumeration and independent paired-state DP must agree exactly
  for every prefix depth 1..4 in both regimes on archived and fresh controls.
  Direct permutation composition must agree with every update-word product
  through length 4. Altered emission timing and a deliberately wrong
  first-return flag must each be detected (different from the literal result).
- JSON export, re-read and an empty-directory rebuild must match exactly.
  Pilot time for depth 6 is doubled and multiplied by full legal-domain size,
  plus measured domain reconstruction time twice. Full census/rebuild proceeds
  only if this conservative forecast fits the remaining cap minus 20 minutes.
  Otherwise stop INFEASIBLE_FORECAST. A scientific control failure stops
  FAILED_CONTROL; at most one documented fix-and-rerun per harness bug.

## Theorem and scope

If g h=q h then g=q. Thus under C, g_1!=q_1 implies g_k!=q_k
for every k>=1. An immediate collision at K=1 persists under every common
word. Output equality tests a reader only and need not imply state equality.
Global covariance plus faithful output action and full future coverage makes
the state action free: a group element fixing a state fixes all its future
labels, hence is identity. Six states is therefore the global nonabelian
lower bound under these assumptions. This census cannot rule out delayed
rejoins in larger machines. No N83 construction, Eye fit, recovery or gate run.
