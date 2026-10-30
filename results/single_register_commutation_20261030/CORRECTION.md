# Decisive Stage-2 correction — THEOREM_FALSE

The sealed Stage-1 same-input theorem is correct. Its final inference that
there is no eligible synchronising escape is false for the task's unqualified
plaintext fork. The preliminary agreement status is preserved in
STAGE2_INITIAL_STATUS.json; STAGE2_STATUS.json records the mandatory stop.

For a common suffix, injectivity gives T_w(s)!=T_w(t) when s!=t. At a
plaintext fork from one state, however, the comparison is T_a(s) versus
T_b(s). Injectivity of T_a and T_b separately says NOTHING about equality
of those two values. Their output labels may differ while their next states
coincide. The two paths then have literal identical futures. They are not
nontrivially relabelled copies during the unequal-input fork, so the
R_sigma theorem cannot be applied to that step.

The complete state means all memory USED by the rules. An unused previous-
output coordinate need not be appended when the universal bank constraints
already prove no doubles. Appending it would create behavioral aliases at
the forgotten fork, not invalidate this finite transducer or its outputs.

## A minimum faithful global-group escape

Use S3 acting on five labels as its natural 3-point action plus its sign
2-point action. Let

    h = (0 2)(3 4) = [2,1,0,4,3]
    k = (0 2 1)    = [2,0,1,3,4]
    readers = [0,3,1]
    h_0=h_1=h, h_2=k
    lambda(g,x)=g(readers[x]), T_x(g)=g h_x.

There are six states. Left multiplication by each element of S3 is a
GLOBAL state symmetry with the corresponding output relabelling. The right
actions h,k generate S3, so every state is reachable from one reset. The
reader set intersects both label orbits, so every state has all five labels
in its future. Every bank is injective. For inputs0,1, h(readers)={2,4,1}
omits both respective current readers0,3. For input2, k(readers)={2,3,0}
omits current reader1. Thus no adjacent output doubles occur for ANY word.

Inputs0 and1 emit different labels from every state, but BOTH lead to gh.
The very next shared plaintext suffix has identical output and state paths.
This is an actual observable plaintext fork, not an unused-label symmetry,
not a behavioral alias, not a disconnected initial-state artifact, and not
a failure of the fixed-relabelling guarantee on copied plaintext words.

Minimum under the faithful GLOBAL-action/future-coverage formulation:
a group element fixing a state fixes every future output, so it must be
identity. The state action is free, and the number of states is a positive
multiple of the group's order. The smallest nonabelian group is S3, order6;
the six-state construction attains the lower bound. A homogeneous reachable
global-group machine with only TWO input actions cannot have this immediate
forgetful fork: if the two right actions agree they generate a cyclic group.
With three injective readers and two distinct outputs sharing a successor,
that successor's three-label bank must omit both fork outputs, requiring at
least five labels. This construction also attains that output bound.

The smaller FOUR-state examples in THEORY/SUPPLEMENT have nonabelian
generated maps and forgotten-letter forks too, but their maps do not all
lift globally and their two recurrent components cannot both be reached
from a single reset. Keep those separate from the meaningful six-state bound.

For fixed public banks and transitions the six initial states give six
distinct encoders: exactly log2(6)=2.584962500721156 initial-state key bits.
There is no freely keyed lookup, action table or RNG seed in this count.
No ciphertext observations deduced any key bits.

## Independent finite evidence and stop

CROSS_INPUT_FORK.json stores all six banks, all transitions, all output-group
permutations and reset reachability paths. Direct checks give108 global
covariance equations,36 guaranteed ordered state pairs,6 distinct full maps,
9 noncommuting unordered full-map pairs,3,188,628 ordered pair/word checks
through length10, and531,438 distinct-output fork/common-suffix checks.
Every one passes; same-input distinct-state merges remain ZERO. From the
identity state, fork prefixes0 and1 followed by suffix(2,0,1)^3 emit

    0 1 0 3 2 1 3 0 2 3
    3 1 0 3 2 1 3 0 2 3

The branch outputs differ only at the fork; all later outputs coincide.
This is immediate forgetting, not a model for delayed returns or evidence
for the required S2/E8/run profile. That distinction would need a new pilot.

The owner says: "Any disagreement means THEOREM_FALSE: report it and stop
after Stage 2." Accordingly no Stage3 source/power pilot, forecast or Stage4
main/null experiment is run. The496000000+ namespace is unused. This is a
logical stage stop, not missing data, missing implementation, or a time cap.
