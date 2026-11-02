# Step890 size forecasts, before construction

Start 2026-11-02 09:36:37 UTC; hard end 13:36:37 UTC. Build/control cap 75 minutes, pilot 45, main 100. Two single-thread solver workers maximum; task-local generated caches and inputs.

## LU3

Reuse LU2 domain/path/Hall propagation. Add positive initial-label decision nogoods, root replay conflict reduction, asserting nonchronological backjumps, geometric restarts and phase saving. At N83 each domain is 128 bits; a copied state has about 55 KiB including 1027 letter and observation domains. Fewer than 84 live decision states should use under 10 MiB, plus bounded path caches and learned clauses. Every clause is certified by a fresh root propagation replay under exactly its assumptions, with earlier certified clauses allowed; deletion reduction removes unrelated decisions. Clauses are globally implied relative to the supplied problem, never branch-only facts. Report replay cost separately. Enumeration blocks complete label permutations with explicit model-blocking clauses, which are excluded from the implication claim.

## CDCL

A fully unrolled one-hot position model would require roughly 7 million position Booleans before transitions and risk the 6 GB cap. Choose CaDiCaL195 with a lazy initial-label permutation encoding: L squared primary variables (2304 at L48, 4096 at L64, 6889 at L83), sequential exactly-one rows and columns (roughly 2L(L-1) auxiliary variables and 6L squared clauses). A full proposal is decoded physically in every body. At the first outside-bank event, the observed faces in that body's prefix are a sufficient dependency core. Add the negated assignments of only those initially unknown faces after verifying that partial-label prefix independently reproduces the failure. This is an exact finite lazy encoding, although its propagation may be weak. Add one full-label blocking clause per enumerated witness. Per-case variable/base/added-clause counts will be saved; native solver statistics report internal learning, conflicts and restarts. No language/source equality enters either arm.

## Fixed evaluation

Exact tiny witness sets/counts 1,0,1,0,372,322,42,6; six real-grader faults per arm; 32 historical L4-L32 controls per arm. Surviving arms each receive the eight designated LU2 failures at 240s. Pilot passes for one arm with >=3/4 GIBBS48 or >=2/4 PLAIN64; choose most total solves then less summed seconds. Freeze before fresh plants. Nested fresh L48/64/83, four/source, two EN/two FI, 480s; each source stops below3/4. LC_OPEN both83>=3; LC_MOVED both64>=3 but not open; otherwise LC_SAME. No recovery gate or Eye access. Ladder, caps and arm designs are post hoc to step888 diagnosis.

## CDCL build refinement (before controls or pilot)

Add LU2 as a native external propagator to the same CaDiCaL label CNF, using python-sat IPASIR-UP. Each query starts from the root plus currently true label assignments; output domain exclusions and conflicts therefore have globally valid assumption clauses. It ignores negative SAT assignments as a safe relaxation. Worst-case explanation length is L+1, and no extra CNF state variables are needed. LU2 also suggests the next frontier label decision. This should preserve the physical lazy final checker while avoiding full-permutation-only search on the L32 controls. Native root/domain cache state remains under about 10 MiB. Both callbacks and solver calls check the common per-case cap. This refinement is an arm design choice after seeing888, before any current outcomes.
