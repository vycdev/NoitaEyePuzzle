# Step819: regular probe completeness — prospective specification

Start 2026-11-01 10:36:22 UTC. Never-sleeping Mac: charge all UTC elapsed as
awake. Absolute deadline13:36:22; delivery reserve starts13:06:22. Stage caps:
paper55min, freeze25min, controls/pilot25min, validation40min. Finish early.
One serial scientific child and its supervisor, single-thread libraries; total
inclusive CPU cap600s, including failures, preparation and delivery. Charge60s
for preparation/editing/Git/tails in addition to measured supervisor+child CPU.
Before main require factor2 forecast<600, including full independent rebuild,
physical certificate audit, cold launches and delivery. No agents or searches
beyond the frozen domain. Owned paths are this directory, the requested note,
and notes/pending/step819_IDEAS_ROWS.md. All other paths are read-only.

## Definitions, quantifiers, timing and reset

M=(S,A,O,T,E,s0) is finite, deterministic and complete. On a emit E(s,a),
then enter T_a(s). F_s(epsilon)=epsilon and F_s(av)=E(s,a)F_Ta(s)(v).
G=(Q,A,d,g0) is deterministic partial; every named live state accepts every
finite legal prefix including epsilon. A missing edge is forbidden, never a
silent edge or a transition back to reset. L_g={w:d(g,w) defined}. After a
legal w, continuation tests start at d(g,w), NOT g0 or g. A common grammar
state ensures a common admissible set; distinct starting grammar states are
not compared by treating absence of an experiment as unequal output.

s~t iff for all v in A*, F_s(v)=F_t(v). s~_g t iff for all v in L_g,
F_s(v)=F_t(v). Universal equality implies relative equality. If L_g={epsilon},
relative equality is vacuous for every pair (epsilon itself has equal outputs).
Neither an empty nonempty-probe set nor an unreachable fibre is dropped.
For different grammar states, a comparison would need an explicit common set
(e.g. L_g intersect L_h) and different post-word states; that is outside these
same-fibre rows and cannot reuse the same-fibre congruence without proof.

J={(T_u(s0),d(g0,u)):u in L_g0}. A row(g,s,t) is jointly reset reachable iff
(s,g) and(t,g) lie in J, via TWO potentially different legal histories. It
does not mean the same history reaches two deterministic states. A claimed
reset witness carries both histories; inaccessible full-domain witnesses
cannot obstruct a reset realization. Grammar reachability and nonempty legal
continuation existence are separate row qualifications.

## Exact finite certificate, beyond the defining quantifier

Build vertices(s,t,g), at most N=n^2 m. Each legal a gives an edge to
(T_a(s),T_a(t),d(g,a)); mark the source edge if E(s,a)!=E(t,a).
Reverse reachability from marked edges computes all distinguishable vertices.
A shortest lexicographic path to a marked edge is a positive distinguishing
certificate. Otherwise emit the COMPLETE reachable vertex set; its legal
edges are closed and all unmarked. The adjacency table authenticates closure,
including all cycles, so a negative certificate is not a depth cap.
The universal graph omits g. Primary equality uses partition refinement;
independent equality uses forward pair-language exhaustion. Both serialize
canonical shortest words or complete closed reachable sets.

For a specified relevant set K_g (full fibre or pairs in J), the machine-
relative probe-completeness certificate is: no vertex in K_g is universally
distinct but grammar-equal. Its finite algorithm enumerates the two relations
and explicitly lists every offending pair. This checks the premise rather
than assuming a grammar is natural language. The reusable graph method is an
antecedent (step356,737-Q5,811,815), not a new algorithmic discovery.

Relative cancellation is checked by paths from initially relatively distinct
vertices to relatively equal vertices, carrying the ACTUAL grammar state.
Universal erasure is a path from universally distinct to universally equal
vertices. We report both, separately, and optional equal-emission-only paths
(silent mergers). A residual merger need not have equal past emissions; the
silent version does. Nonempty paths only; initially equal rows are NA, not
mergers. Negative path claims carry exhaustive reachable closures, including
cycles. A reset obstruction additionally requires two legal histories, and
universal post-equality requires full A* behavior, not merely relative aliasing.

Complexity: graph construction/reverse marking O(n^2 m k), memory O(n^2 m k),
joint reset BFS O(n m k). Straight repeated refinement is O(n^3 m^2 k) with
at most nm rounds; pair enumeration BFS costs O(n^4 m^2 k) and O(n^2 m k)
working space. Expanded per-row negative closures/shortest paths can require
O(n^4 m^2) vertices/symbols overall; physical audit costs their total path
length, and emitting/checking stored adjacency costs its expanded edge size.
Efficient global reachability need not be confused with expanded output cost.

## Universal cancellation and a grammar-only sufficient theorem

For EVERY finite complete M with every T_a a permutation, ~ is a congruence.
The induced map on the SAME finite universal quotient is onto and hence
one-to-one. Thus for every s,t,w, T_w(s)~T_w(t) implies s~t. This is step815's
antecedent theorem. On the grammar-indexed product, d_a may be noninjective
or partial: the product is NOT automatically a permutation machine. In
particular maps between DIFFERENT grammar-state quotient fibres cannot use
finite onto=>one-to-one unless domain/codomain cardinalities are justified.

New structural sufficient condition (padding): for a chosen grammar origin g,
let R_g be its legally reachable grammar states. Suppose some b in A has a
defined edge from EVERY r in R_g, and every state on every b-cycle in R_g
has ALL A edges defined. Then for EVERY finite reversible M and EVERY s,t,
s~_g t iff s~t. Proof: after a common K iterations, every b-run from R_g
lies on a b-cycle and is fully enabled. Choose q>=K, q>=1 divisible by the
order of the finite permutation T_b. Then b^q is legal from all R_g, ends
fully enabled, and acts as the identity on M. For any desired word a1...al,
the legal word b^q a1 b^q a2 ... b^q al probes each desired emission at
exactly the unpadded machine states. Equality on all legal prefixes implies
all those emissions equal, hence universal equality. This proof does not
require padding emissions to be empty; they too are observed and equal under
the premise. Condition can be checked by functional-graph cycle inspection
for each letter, O(mk^2) including enabled-state tests.

Application: the two-state binary grammar forbidding00 has d0=(1,0),
d1=(forbidden,0). Symbol1 is total and its sole cycle state0 enables both
inputs. Neither state permits A*, yet the grammar separates universal
residuals of EVERY finite reversible machine. It need not separate arbitrary
nonreversible M: padding may itself erase a difference. A reachable grammar
state permitting A* is another sufficient condition for reversible M: route
there, use all probes, then apply universal cancellation backwards.

For any admissible common w from g to h, probe completeness at the TARGET
h suffices: T_w(s)~_h T_w(t) implies universal successor equality, universal
cancellation, and s~t (hence s~_g t). No equality of fibre sizes is assumed.
A full target certificate is needed for arbitrary s,t; a reachable-pair
certificate suffices only for the reset-reachable pairs being discussed.

## Grammar-only exact quantifier and constructive obstruction

An exact characterization, NOT a claimed finite grammar-only decision
algorithm: for EVERY finite permutation action H of A, every origin x,
and every event(y,a) reachable in the unrestricted orbit from x, there must
be v with va in L_g and H_v(x)=y. This event-coverage property is equivalent
to probe completeness for ALL finite reversible Mealy machines. Sufficiency:
apply it to the pair action on SxS and any universally differing emission
event. Necessity: if an event is missed, take two copies Hx{0,1}, let inputs
permute H and preserve the copy bit, emit the copy bit only at(y,a), and
emit0 elsewhere. The two origin copies are legal-relative equal but
universally distinct. This gives an explicit finite reversible witness with
2|H| states and binary outputs. The unlimited quantification is not solved
by enumerating the bounded two-state catalogue.

Concrete cancellation obstruction already inside the frozen domain: M has
identity transitions on states0,1; E0=(0,0), E1=(0,1). Grammar d0=(1,0),
d1=(1,forbidden). Initially1 distinguishes; after admissible0 the actual
grammar state1 permits only0*, hiding the still-persistent difference.
The common0 emits0 for both; the source fibre has2 residuals and target
fibre1, making the invalid cross-fibre surjectivity proof explicit. This
refutes arbitrary-regular-language cancellation, not every restriction.
Complete finite grammar-only classification remains PROOF_PARTIAL; the
padding sufficient theorem and the event-cover equivalence are complete.

## Frozen exhaustive domain and reference scope (before outcomes)

256 two-state binary Mealy tables: independently enumerate all4 transition
bits and all4 emission bits, reset0.81 grammars: four edges in order
(0,0),(0,1),(1,0),(1,1), each in {-1 forbidden,0,1}, reset0. Both live states
accept all legal finite prefixes. Preserve2 grammar states x4 ordered machine
pairs for EVERY combination:256*81*8=165888 tagged rows. No favorable subset.
64 machines have permutation transitions. Grammar/machine IDs are enumeration
indices, T outer then E inner, lexicographic bits; grammar lexicographic edges.

REFERENCES.json is the exact ten literal RL/PC/P/ER tables from815. For EACH,
use unrestricted one-state grammar and exact two-live-state ALT:0--0-->1,
1--1-->0, every other alphabet edge forbidden. Retain BOTH ALT origins and
all pairs. Sum squared state counts387, times3 origins=1161 extra rows;
grand total167049 rows in20756 combinations (20736 stress+20 reference).

Expected reference tags, not newly discovered outcomes: P ALT atg0 states0/2
has universal separator00 but relative equality; it is a legal full-domain
alias, NOT jointly reachable under legal ALT reset histories. Histories00/02
from815 are universal histories, not legal ALT histories. Atg1 the same pair
is distinguished by10. ER unrestricted reaches only states0,1; no reachable
universal merger. Full ER0/4 has separator0 and merger0 but state4 is
inaccessible. RL22 unrestricted2/1 has histories00/0, separator0 and merger1;
The historical histories00/10 also reach2/1. Reference observations
are known; no outcome blindness. Use mandatory scope controls for P and ER.

Storage bound before pilot: per stress row three closures/paths bounded8
vertices plus universal<=4 and histories<=4 symbols; five certificate fields
and qualifications conservatively<=4096 bytes/row. Stress output<=680MB
per route; reference<=1161*32768=39MB. Reports<=32MB/route; totals<1.6GB for
two routes, plus pilot and controls<2GB. Analytic work uses at most five BFS
per row on<=8 vertices (stress), <=162 (references); no horizon truncation.
Forecast from exact-domain pilot, conservatively including factor2, BEFORE
main. If slow/instrument-weak, stop rather than reduce the domain.

## Order, controls, report/consumer and failure rule

Git-commit this protocol, tables, both scientific implementations, report/
parser/consumer, domain, controls and runtime BEFORE any numerical outcomes.
Record hash+UTC. Before pilot rehearse actual table->joint reachability->
universal/relative equality->distinguishing/merger certificates->decision->
JSONL/report->parser->independent consumer. All rows and aggregate labels are
consumer-checked, never merely a script exit status. Shared canonical
serialization is disclosed; scientific graph routes and table construction
are independent. B writes into newly empty storage and seals BEFORE reading A.

Isolated fault controls: grammar restart, forbidden edge, missing phase,
inaccessible merger, empty-language vacuity, depth-cap-as-equivalence,
cross-fibre surjectivity, emission timing, omitted pair, omitted grammar,
suppressed counterexample, final count, final label. Each is injected singly
through semantic/report artifacts and must be rejected downstream; NO_CHANGE
companions have no sensitivity credit. Pilot exact-domain fixed16 stress
machines (IDs0,17,...255), ALL81 grammars and ALL refs; all pairs retained.
Two planted false universal-versus-relative claims plus the invalid
cancellation proof must be detected through final report and consumer.
Pre-pilot repairs must be preserved/resealed. A scientific production fault
stops completion claims; no silent definition changes or selective retries.

The independent consumer physically authenticates all named words with emit-
before-update, forbidden-edge checks and both reset histories when present;
closure sets are checked against full adjacency. Independent construction
exhausts paths, seals complete canonical semantic/report files, then compares
every byte. Reports include full domain counts, qualifications, aliases,
relative mergers, universal erasures, reversible subsets and target-complete
inference checks. Controls include legal P alias and ER reset-no-merger.

SOURCE_RELATIVE_ONLY: known machine/grammar certificates require hidden
plaintext inputs and chosen probes unavailable on the eyes. No passive
ciphertext observational criterion is supplied. No Eye test,882,null chain,
new family comparison, source census, gate, solver or family points. The
98%+proven-equivalence recovery gate remains unused and unchanged. Rest this
subline unless a result changes a concrete prediction. Rank>=5 unbuilt ideas.
