# Step821 fixed-menu first-return alphabet certificate — prospective v1

Start 2026-11-01T11:22:42Z; hard awake deadline14:22:42Z; science cutoff13:52:42Z.
UTC elapsed is charged awake on this never-sleeping Mac. Stages: paper<=40min,
controls/pilot<=25min, native<=45min; final30min reserved. One serial scientific
worker, all libraries one thread, at most supervisor plus one child. Inclusive
CPU<=600s: reserve60 preparation+60 delivery+2 per supervised launch, meter
supervisor and child including failures. One native optimization invocation,
90 process CPU seconds maximum, no restart; 20,001 proof nodes maximum. No
compiler, package installation, external source or historical bulk is needed.

Owned paths: this directory, notes/FIRST_RETURN_ALPHABET_CAPACITY_20261101.md,
normal lane1 IDEAS/README/research-map duties. Exact read inputs: AGENTS.md,
notes/IDEAS.md, README.md, data/research-map.json, notes/pending/*_IDEAS_ROWS.md,
notes/MARATHON44_20261101.md, results/marathon44_20261101/{PROOFS,PROTOCOL}.md,
unchanged results/prefix_acceptance_normalizer_20261101/boot754.py, normal map
builder/tests/artifact checker. Known820 results are disclosed; this is a new
capacity question, not an independent red-team of820. No Eye/private fixture,
answers, raw input, game, login, process inventory, global setting or follow-up.

## Paper specification and proof

Only cells(p,N)=(7,5),(11,7),(101,83), S=[0,N), steps1..p-1. Reset0; emit the
next visible coordinate and retain it. F_b(x) is x+j*b mod p at least positive
j returning to S. Because p is prime and b nonzero, raw addition is a p-cycle.
Deleting all hidden residues from that cyclic order leaves a single N-cycle
whose successor is F_b. Thus every selected F_b is a permutation with no fixed
point. Repeating any one selected letter reaches every visible state from
reset0 (indeed from every reset), in at most N-1 letters. This uses arbitrary
finite words with positive permission for repetition, not a restricted source.

Let the simple undirected conflict graph have vertices1..p-1, with edge{b,d}
iff b!=d and some visible x satisfies F_b(x)=F_d(x). A fixed menu admits an
immediate single-output decoder given previous visible state iff it is an
independent set: independence makes b->F_b(x) injective for every x; conversely
an edge supplies two indistinguishable next letters at a reachable state. The
reaching word can repeat either selected step, so the conflicting two words
have the same prefix. This proves all-state necessity even from a single reset.
It does not exclude delayed/nonlocal decoders, restricted sources, variable
rate, state-dependent menus or other mod101 mechanisms. Distinct full
permutations do not imply distinct next destinations. No raw-input comparison,
hidden-set/modulus/menu-law tuning, geometry or stopped-law inference occurs.

## Frozen finite algorithms and independently checkable certificates

A steps repeatedly modulo p directly at each x. B constructs the ordered raw
orbit (j*b mod p for j=0..p-1), deletes hidden entries, and joins cyclic visible
successors, without A tables. Each independently checks all N-cycle orbits.
Both compare every unordered pair at every visible state without early exit;
every pair row contains its lexicographically first physical collision(x,y),
or(-1,-1). Every absent edge is therefore authenticated across all N states.
All n*N maps and n(n-1)N/2 comparisons are required, never a sampled graph.

Lower witness: distinct legal vertices with no internal conflict. Upper
certificate: a nested branch tree. A leaf partitions its remaining vertices
into disjoint cliques of the CONFLICT graph, giving alpha<=number of cliques.
A branch on v has exclude child P\{v} and include child P\({v} union N(v));
upper=max(U_exclude,1+U_include). The root covers every vertex. Two separately
written checkers derive each child set and verify every clique and coverage;
no claimed bound or solver status is trusted. Capped search emits valid cover
leaves for every unexpanded branch, never truncates its proof. A capped attempt
is BOUNDS_ONLY even if its bounds happen to meet. Proof-tree node cap20,001,
depth<=100; each leaf holds<=100 vertices: conservative serialized proof bound
12,000,000 bytes, enforced before acceptance. An over-cap proof cannot certify.

One deterministic depth-first optimization attempt uses greedy independent
lower witnesses, degree-ordered first-fit clique covers, and maximum-degree
include/exclude branching (smallest vertex ties), pruning when selected count
plus cover bound cannot improve incumbent. Time cap90CPU includes this call's
setup/serialization allowance (search stops at85CPU). No favorable restart.
Tiny optima are separately obtained by all2^6=64 and2^10=1024 subsets. Native
search runs once only after all controls and pilot. Exact maximum requires
uncapped proof and matching checked bounds; otherwise certified threshold or
BOUNDS_ONLY, UNKNOWN for any straddled threshold. A search cap is not exclusion.

## Production chain and fault controls, before pilot

raw arithmetic -> complete maps/pair graph -> lower+upper witness -> verifier
-> same production summarizer/decision/renderer/parser -> independent consumer.
The consumer reconstructs B maps/graph and checks proof with its own checker,
then checks exact parsed report against independently derived summary. It may
read the candidate certificate as explicit input; it does not read search
internals or trust optimizer claims. B main rebuild independently constructs
the graph and report in empty storage with that explicit certificate, seals its
files before primary output is opened/compared; shared formats/decision/rules
are disclosed, not claimed independently invented. Full pair records retained.

Isolated pre-pilot faults: wrong modulus; skipped first return; omitted visible
state; inverted edge meaning; one collision hidden within an otherwise legal
subset; illegal lower vertex; bad upper clique/branch; unjustified reachability;
omitted pair; capped search labelled exact; altered bound,decision,report;
suppressed verifier error. Both tiny cells traverse production path and separate
exhaustive optima. False tiny claimed optimum and false27-letter assertion must
reach actual consumer. Legal reversed naming and legal smaller independent
subsets must pass with zero sensitivity credit. Any failed fault route is
FAILED_CONTROL; pre-pilot repair is retained, Git resealed, affected controls
repeated. Any production scientific fault stops completion claims.

Cold pilot only after controls: both complete tiny cells, plus native full map
and graph enumeration/verification with binary lower witness and trivial upper
cover (NO native optimization). It must reject two planted false certificates
and forecast one90CPU native attempt, full rebuild/checking and delivery with
factor2 margin under600 inclusive CPU and before science cutoff. No outcome
tuning. INSTRUMENT_WEAK/PILOT_TOO_SLOW stops native attempt.

## Analytic work and byte bounds

n*N:30,70,8300=8400 map states per complete three-cell build. Pair-state
comparisons:75,315,410850=411240. Native raw primary advances<=8300*19=157700;
independent raw cycle entries100*101=10100. Every graph pass checks4950 pairs.
Native pair JSON and map JSON bounded500000bytes together; proof<=12MB; report
and decision<=20000bytes. Per native checker <=100*(20001)+4950*83 edge/state
work plus at most20001*4950 clique-pair validations (very loose finite bound).
Total planned controls<=40 production routes, tiny enumeration<=1088 subsets
per independent run; pilot one native map/graph, main A and B complete graph,
one search, two checkers each main output. Worst-roundtrip allocation: identity
and reversed names for lexicographic27 and30 submenus if lower witness permits;
all words length0..3 at reset0, 2*sum(1+A+A^2+A^3)=96742 words and
2*sum(A+2*A^2+3*A^3)=286728 symbols; twice physical replay<=573456symbols.
No natural text. If certified upper<27/30, record obstruction; if straddled,
record UNKNOWN. Full production artifacts<=25MB per build and50MB two builds,
ignored with committed size/hash manifest and exact regeneration commands.

## Scope and delivery

CERTIFIED_MAXIMUM, THRESHOLD_CERTIFIED/BOUNDS_ONLY, PROOF_PARTIAL,
FAILED_CONTROL, CONTROL_ORDER_MISSED or explicit input/instrument/budget stop.
This is a fixed-menu theorem/construction only; no full Eye structure, reset
flatness, arbitrary copies, numeric mod101 summaries, family points, recovered
bits or unknown-key recovery follows.98%+proven-equivalence gate unchanged/unused.
Preserve819 SOURCE_RELATIVE_ONLY/rested,820 scoped novelty/100000 preference
miss,818 corrected proof and816 historical protocol failure when folding ledger.
Rank>=5 unbuilt follow-ups; start none. Map normal tests and staged artifact
budget, low-thread Git maintenance/gc off, commit/push with rebase if necessary.
