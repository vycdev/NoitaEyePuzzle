# Step 469: deterministic-map reachability representation

Chosen at 2026-10-30 04:13 UTC, before any task-owned plant generation.
The single variant replaces auxiliary exactly-one rows by positive reachability
closure: delete exactly-one constraints on every m[a,x,*] map row and every
noninitial per-face p[b,c,t,*] row; at each observation constrain the entire site
row to its known reader (positive at that site, negative everywhere else).
All complete action exactly-one constraints, reset-deck row and column
exactly-one constraints, action-to-map implications and all forward transition
implications are retained verbatim. No physical-key quotient or symmetry occurs.

Let F_a(x)=T_a^{-1}((x-1) mod N). Exactly one complete legal oriented action is
selected, so its implications force m[a,x,F_a(x)] for EVERY x, including unused
components. Other m entries may be true. A reset-deck permutation gives exactly
one true initial position for every face. Inductively, if the actual location x
is true in a represented row, its retained implication with the forced true map
entry forces the actual next location F_a(x) true. At an observation all wrong
locations are false; hence the physical location must equal the supplied reader.
This proves variant SAT projects only to complete physical keys fitting all
observations. Each face is represented until its last observation; subsequent
physical evolution is still defined by the complete legal permutation action.

Conversely, for ANY physical solution key (not only planted keys), set each map
row to exactly its F_a target and each represented trajectory row to exactly its
physical site. This is an explicit extension satisfying all variant constraints.
The same assignment extends the baseline, with sequential counter variables
chosen as prefix-ORs for each at-most-one chain. Conversely the baseline's map
and trajectory exactly-one rows and implications force these physical values,
so both projections are exactly the physical key fibre, in both directions.
Initial/card/action sequential-counter auxiliaries are retained in the variant
and extended in the same way. Unused actions and card components are not removed.

Observation units at tick zero are applied to the shared initial row; all other
observed rows get full units. Emission precedes pull update; every body resets;
readers are 2a, shuffle +1, actions identity or either oriented three-cycle with
universal (T_a(r_b)+1) mod N != r_a. Nothing about timing, source, legality,
action orientation or observations is relaxed. Removing exclusively propagation
bookkeeping is a representation reduction, not a physical symmetry.

No timed menu or alternative variant will be tried. Freeze only after complete
N4/A2 projected-fibre comparison against independent enumeration of 600 keys,
256 packets (148 empty), orientation/unused/supplied-key and serialized adversarial
routes, including empty reconstruction. Excluded pilot is four pairs: free N8,
supplied N20, two free N20. All controls valid and >=1 free N20 solve per arm,
changed CNFs and >=5% variables OR clauses saved deterministically, OR >=10%
lower total paired pilot end-to-end time, are required. Forecast must include
all 16 main whole-arm 300s caps, twice measured full-route overhead,
reconstruction and 1200s delivery reserve within 14400s from 04:11:30 UTC.
Main seeds 469100000..7, generator byte-unchanged, all packets before searches;
serial, alternating arm order, CaDiCaL195 seed469, first complete SAT witness.
All outputs sealed before independent audit and answer grading. No N83, Eye,
ciphertext-only search, language prior, recovery-gate or Eye-bit credit.
