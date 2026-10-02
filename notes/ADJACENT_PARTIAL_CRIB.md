# Same-fixture partial-crib calibration archive

Five fixed attempts to recover an83-card cyclic key from eight local ranks
remain UNKNOWN. They supply no Eye decoder, plaintext or cipher exclusion.
The recovery gate is not passed. Offline preservation check:

```text
python scripts/adjacent_partial_crib_archive.py
```

The optional archive preserves exact LF source, recipe, input, synthetic
fixture and result bytes for26 members. Default replay parses archived
Python without executing it, verifies source and input bindings, and checks
the recorded counters/status. It imports no solver and does not regenerate
timed searches. The archive SHA256 is
2981f16a3079493fb505236ca683bc791ae9b1069f2390a3d38972f0be4c6407.

## Shared input and stopping conditions

The fixed seed8307102 plant contains all nine original lengths and literal
prefix branches, and191 conditional equality columns. Inference receives
only the first eight ciphertexts (914 events),122 training columns,
Q={0,33..58}, and eight E1 body ranks at offset40. Their certificate is
[0,33,33,50,0,49,0,34], constructed without game text. The six-card local
equality pattern is matched. Seed, key, other ranks and ninth are absent
from the six-field public input, SHA256
d8cb3305da09efd08e9d057384e7177127c008446f06615c12e68eaa461de60b.
The random planted streams permit repeated spaces; the normalized-text
bound is not imposed on this different synthetic fixture.

| Attempt | Fixed limit | Result | Maximum assigned cards |
|---|---|---|---:|
| Interior bidirectional root |100,000 nodes|UNKNOWN|32|
| Interior root, return gaps<=12 |100,000 nodes|UNKNOWN|33|
| Common-first root, return gaps<=12 |100,000 nodes|UNKNOWN|32|
| Common-first QF_BV, Z35.1.0 |120,000 ms|UNKNOWN / timeout|—|
| Same exported QF_BV, eager cvc51.4.1 |120,000 ms|UNKNOWN / timeout|—|

Every attempt returns zero candidates. All public and private evaluation
arrays stay empty; none reads the private fixture for evaluation. A candidate
would first need full first-eight replay, the crib and all27 physical head
checks, before private cyclic-key and wholly withheld ninth-tail comparison.
A first passing model would not establish uniqueness.

The return12 option reduces necessary rank domains but also changes degree
ties. The common-root and interior-root versions start with identical727
rank-domain masks. Their search orders differ; counts and nonisolated times
are not speed ratios. The common-root trial records no wall time.

## Global constraint formulation

The new BV formulation gives each linked plaintext-rank class one7-bit
variable and aliases the eight fixed ranks to constants. Exact unions of
closed runs enforce Q membership. Initial coordinates are distinct values
below83, with the common first card at coordinate0 and no pointer variable.
Fresh future-live coordinate updates implement the same adjacent swap;
733 redundant two-gap relations expose rank constraints globally. This
retains all825 prefix-tree edges and uses29,384 fresh position variables.

Complete literal enumeration of32 fixtures at N3..6 examines1,216 cyclic
keys and gives17 exact survivors. Z3 exhausts the same key sets and passes
207 physical-head message replays, including first-rank1, N-1, repeated
rank classes and alphabets without0. The unchanged SMT-LIB formula also
passes cvc5's16 SAT and16 UNSAT fixtures; every extracted key belongs to
the literal oracle set and192 physical-head message replays pass. This
is not a claim of complete cvc5 key enumeration.

The full-size exported formula SHA256 is
896ec9579639e6415e7819ff80f8b82bebf677fcb25e9ecf37f0decf28538ba8.
No syntax conversion is needed. The formula bytes are not included; they
can be rebuilt with the exact archived engine/public input and existing
isolated Z35.1.0. The source remains readable in the archive; timed reruns
require the separately cached solvers and may differ. No package was
installed for these trials.

The full-size eight-rank calibration remains unresolved. No actual Eye
key search follows these UNKNOWN outcomes. The all-nine solve is active.
