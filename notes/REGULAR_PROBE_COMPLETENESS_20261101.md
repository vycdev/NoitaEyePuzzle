# Regular continuations and observable erasure — step819, lane2

**PROBE_CERTIFICATE_COMPLETE; STRUCTURAL_SUFFICIENT_CONDITION;
GRAMMAR_ONLY_OBSTRUCTION; SOURCE_RELATIVE_ONLY.** No readable Eye text appeared
or was sought. A proper restricted language can separate every universal
residual of every finite reversible machine: forbidding00 is one example.
Arbitrary regular restrictions do not preserve cancellation, even for two
legally reset-reachable states with an infinite remaining language.

The exact machine-relative certificate and the padding sufficient theorem are
complete. A finite necessary-and-sufficient grammar-only decision procedure is
**PROOF_PARTIAL**: the exact all-permutation-action characterization still
quantifies over actions of unbounded finite size. The finite enumeration checks
the implementation, not this unlimited theorem. The result supplies no passive
Eye observation, family points, recovered bits, recovery credit or test authority.

## Definitions and the finite certificate

For a finite complete deterministic Mealy machine, emit E(s,a) before entering
T_a(s). Universal residual equality s~t means equal output words on every word
in A*, including epsilon. Let G be an explicit deterministic partial grammar,
with all named live states accepting finite prefixes. At CURRENT grammar state
g, relative equality s~_g t means equality on all words in L_g, the legal finite
continuations from g. Forbidden edges are absent. After legal w the state is
d(g,w); experiments do not restart G. Epsilon emits nothing. If there are no
nonempty legal words, every pair is relatively equal, explicitly vacuously.

All comparisons here start with a common grammar state and thus a common
admissible continuation set. Comparing different grammar states would require
a separately specified common set, such as the intersection of their languages;
we make no equality/congruence inference by treating unavailable experiments
as output differences.

The joint reset product contains (T_u(s0),d(g0,u)) for every legal reset history
u. A pair at g is jointly reset reachable when TWO legal histories, possibly
different, reach its two machine states at that same g. A deterministic reset
does not reach two distinct states by the same history. Full-domain pairs,
unreachable fibres, epsilon-only languages and missing histories remain tagged.

Build the finite graph on (s,t,g). Every legal a leads to
(T_a(s),T_a(t),d(g,a)); mark the edge when E(s,a) differs from E(t,a).
Reachability of a marked edge gives a shortest lexicographic distinguishing
word. Otherwise the complete reachable vertex set is a negative certificate:
every legal edge stays within it and none is marked. The stored full adjacency
authenticates closure, including cycles; no arbitrary depth establishes equality.
Omitting g gives the universal test.

Probe completeness for a specified machine and relevant pair set is checked
by enumerating universally distinct but relatively equal pairs. This yields
an explicit finite list of failures, or a complete certificate of their absence.
Full fibres and jointly reachable fibres receive separate decisions. Cancellation
is another exact reachability problem: from an initially relatively distinct
pair, can a nonempty legal word reach relative equality at the ACTUAL final
grammar state? Universal erasure instead requires universal final equality.
We also retain equal-emission-only, or silent, relative mergers. Past emissions
need not match for an ordinary residual merger.

Graph construction costs O(n²mk), joint reset reachability O(nmk), for n machine
states, m grammar states and k inputs. Our simple full per-pair forward searches
cost O(n⁴m²k); working graph memory is O(n²mk). Expanded closure/path output can
cost O(n⁴m²) vertices or symbols, with physical auditing proportional to the
total emitted certificate length. The primary refinement bound and explicit
output-size forecast are in the [frozen protocol](../results/regular_probe_completeness_20261101/PROTOCOL.md).
Pair graphs themselves are antecedents: step356,737-Q5,811 and815, not a new
algorithmic discovery. The exact related IDEAS entries and map's815 summary
were checked read-only; no818/820 material was needed.

## What restrictions suffice, and what fails

The antecedent815 theorem says that every finite complete machine whose letter
transitions are permutations induces permutations on its UNIVERSAL residual
quotient. Congruence gives a well-defined map; surjectivity on the same finite
quotient gives injectivity. Therefore T_w(s)~T_w(t) implies s~t. A partial or
nonbijective grammar component does not turn the joint product into a
permutation machine. Onto maps between different grammar-state fibres can have
different cardinalities and need not be injective.

**Padding sufficient theorem, quantified over every finite reversible machine.**
From a grammar origin g, suppose a symbol b has a defined transition from every
legally reachable grammar state, and every state on each eventual b-cycle permits
every alphabet input. Then s~_g t iff s~t for every finite reversible M and every
pair s,t. Choose q large enough to reach a b-cycle from every grammar state and
divisible by the order of T_b. Padding b^q is legal, reaches a fully enabled
grammar state and acts as the identity on M. Thus any desired probe a1...al can
be observed within the legal padded word b^q a1 b^q a2 ... b^q al. Each desired
emission occurs at its unpadded machine state. Equality of all legal output words
therefore implies universal equality. Padding emissions are observed too; they
are not silently discarded. The grammar condition is decidable by unary-cycle
inspection, without knowing the order or size of M.

The two-state grammar forbidding00 has rows (1,0) and (forbidden,0). Padding by
1 works: its only cycle is fully enabled state0. Neither grammar state permits
all of A*, yet this grammar separates universal residuals of EVERY finite
reversible machine. This need not hold for nonreversible machines, where padding
can itself erase a difference. A legally reachable fully unrestricted grammar
tail is another sufficient condition, using universal cancellation backwards.

For an admissible common word w ending at h, a probe-completeness certificate
at TARGET h suffices for reversible M: final relative equality gives final
universal equality, which cancels backwards to initial universal equality.
Full pair coverage is needed for arbitrary starting states; reachable-pair
coverage supports only those reset pairs.

This also explains the hidden-realization boundary. A machine-relative
certificate for one supplied table does not automatically transfer to an
unknown hidden realization agreeing only on G. A grammar-only condition valid
for EVERY finite reversible machine does transfer: lift two legal reset
histories ending at the same grammar state into a proposed hidden machine.
A relative merger whose TARGET grammar satisfies the padding theorem would
force hidden universal equality after the word and hence before it, contradicting
the source relative distinction. This is a logical consequence of the frozen
padding proof and815's history lifting, not an inference from the finite census.
It still needs an explicit legal input/output behavior and both histories.

**Constructive grammar-only obstruction.** Exact full-pair completeness for all
finite reversible machines is equivalent to this property: in every finite
permutation action H of A, every unrestricted-reachable event (state y,input a)
can also be reached by some legal prefix va, with H_v(x)=y. If an event is
missing, take two copies of H, preserve the copy bit under all transitions,
and emit that bit only at the missing event, otherwise0. The two origin copies
are relatively equal and universally distinct. Conversely, apply event coverage
to the pair action of any reversible Mealy machine and a differing emission.
This is an exact quantified characterization with an explicit2|H|-state binary-
output witness; it is not an unbounded grammar-only decision algorithm, nor a
reset-reachability characterization for that two-copy construction.

A reset-reachable obstruction is already in the frozen two-state domain:
S097 has T=((0,1),(1,0)), E=((0,0),(0,1)); G69 has rows (1,0),(1,forbidden).
Reset histories epsilon and1 reach states0 and1 at grammar0. Probe1 distinguishes
them, emitting0 versus1. Common0 emits0 for both and moves grammar to1 without
changing the machine states. The remaining language is the INFINITE language0*,
on which they agree forever. The persistent difference remains visible on the
universally legal but now grammar-forbidden1. This is relative cancellation
without universal erasure, with source-fibre size2 and target-fibre size1.
It refutes arbitrary regular-language cancellation, not every restricted language.
The simpler identity-transition S049/G69 witness has the same fibre error but
its second state is inaccessible from reset; that qualification is preserved.

## Frozen validation and exact results

Original proof/code/domain/report-chain seal:
**79773908f96bc2204f039422eaf82945c6309537**,10:44:20UTC, before numerical
outcomes. Ten literal tables were extracted without residual computation from
815's TABLES.json; the input hash and complete literals are committed. The
scientific primary uses product partition refinement, the independent route
uses pair-language exhaustion and separately constructs the stress tables and
grammars. The frozen reference literals, canonical formatting, aggregate renderer
and parser are shared. No independence or outcome-blindness is claimed for
those shared parts or the already-published reference outcomes.

All256 two-state binary-input/output Mealy tables, ALL81 partial grammars on
two named live states, BOTH grammar origins, and ALL4 ordered machine-state
pairs give **165,888 explicitly tagged stress rows**, including64 reversible
machines. Ten literal RL/PC/P/ER references each receive unrestricted and
exact alternating grammars, retaining both alternating origins: **1,161 extra
rows**. Total **167,049 rows /20,756 machine-grammar combinations**.

|Quantity, counted as ordered source-pair rows|Stress|References|
|---|---:|---:|
|Jointly reachable by two legal reset histories|72,288|549|
|Not jointly reachable|93,600|612|
|No nonempty legal continuation|18,432|0|
|Universal equality|103,680|267|
|Grammar-relative equality|118,272|363|
|Universal distinction hidden by grammar|14,592|96|
|Those aliases jointly reset reachable|2,624|8|
|Some nonempty relative merger|33,856|230|
|Some silent relative merger|10,240|88|
|Some legal universal merger|36,864|318|
|Universal merger with two legal reset histories|12,672|106|

These are row counts with intentional repeated models across grammars/origins;
they are not independent sample sizes or probabilities. Among reversible stress
machines, **1,344 rows have relative mergers;160 are jointly reset reachable**.
There are **zero universal mergers** in any reversible row, **zero padding-
theorem failures**, and **zero relative mergers ending at a fully probe-complete
target fibre**. For the fixed no00 grammar, all512 reversible rows have zero
aliases; both fibres satisfy the padding condition for all64 reversible tables.
These finite checks validate implementation only.

Independent B reconstructed in newly empty storage, sealed complete outputs
before primary comparison, and matched **40,991,533 bytes**: semantic39,886,630,
decision1,711, report1,103,192. Physical auditing verified **569,970 traces /
527,286 input symbols** during the final comparison; B also performed its own
audit before sealing. The reported count is one final audit, not a sum inflated
by that repeated check. Shortest certificates, exact negative closures, every
joint-history tag, and all report bytes were compared.

Named packets in [WITNESSES.json](../results/regular_probe_completeness_20261101/WITNESSES.json)
include actual emission traces, target grammar states and both reset histories
when available. P at ALT-origin0 has a legal full-domain alias0/2: universal00
emits[0,6]/[0,7], while the true alternating continuation graph is equal. The
same physical pair at origin1 is distinguished by10. Neither full alias pair
is jointly reachable under legal ALT reset histories; historical00/02 are not
legal ALT histories. ER's full0/4 merger on0 is inaccessible; its two reachable
unrestricted residuals have an exact no-merger closure. RL22 histories00/0
(also historical00/10) reach2/1, distinguish on0, and silently merge on1.

## Controls, pilot, preserved failure and runtime

Before pilot, baseline tables flowed through reachability, universal/relative
relations, certificates, decisions, serialization, rendering, parsing and the
independent consumer. **13 isolated artifact faults** were rejected: grammar
restart, forbidden edge, missing phase, inaccessible merger, empty-language
vacuity, depth-cap equivalence, cross-fibre surjectivity, emission timing,
omitted pair, omitted grammar, suppressed counterexample, altered final count
and altered final label. Two NO_CHANGE companions passed with zero sensitivity
credit. Mandatory legal-P-alias and reset-reachable-ER-no-merger controls passed.
These are individual semantic/report artifact faults propagated through the
real final chain, not13 separately implemented faulty graph algorithms.

One first control attempt FAILED_CONTROL when the final-count fault injector
read a CSV-quoted TSV JSON field by raw tab splitting. The worker stopped and
was collected. No scientific definition, domain or outcome was changed. The
failed directory/logs and original Git version remain preserved. The csv-reader/
writer repair was resealed at **d3bb2798d89cf3bdcbe5b640d02615b4663d72e3**,
10:44:56UTC, BEFORE the complete repeated controls and pilot. There were no
production scientific failures, required late controls or silent regrading.

Pilot retained fixed machines0,17,...255, all81 grammars and all references:
**11,529 rows**,5.326400 inclusiveCPU seconds including cold independent rebuild,
comparison and planted faults. Two false universal/relative claims and the
invalid cancellation proof claim were rejected through final reports and
consumer. Factor-two full-chain forecast **285.931147CPU seconds<600**.
No favorable subset or larger search followed.

Start10:36:22UTC; derivation/freeze preparation clock10:38:56; full original
seal10:44:20; controls10:44:27–10:45:00 including repair; pilot10:45:23–10:45:30;
main10:45:38–10:46:00. Delivery began10:46:46, well before the reserved
13:06:22 boundary and13:36:22 deadline. Actual clocks and stage checkpoints
are in the compact receipts; no unsampled sleep or power cause is inferred.

The unchanged absolute754 Python-I-S-B bootstrap used non-login pipes, entry
markers, faulthandler, disabled inherited alarms, one-thread libraries and
task-local temp/cache paths. **All10 supervised children were collected**,
including the failed control and own-handle SIGTERM forwarding rehearsal.
Workers spawned no descendants; one supervisor plus one serial child stayed
within the two-process limit. Zero startup stalls or startup relaunches.
Two directly awaited delivery-extraction invocations also exited successfully.
Measured supervisor/worker CPU32.279640 plus delivery3.691720 gives
**35.971360 measured CPU seconds**. An additional60-second conservative charge
covers unmetered preparation/editing/Git/launcher tails/delivery administration:
**95.971360 charged seconds<600**. This charge is explicit, not a claim that
every editing/tool process was directly sampled.

Bulk113,255,327 bytes in140 ignored files, including the failed attempt, have
committed size/SHA256/regeneration metadata. No installation or external data
download was needed. Only owned paths changed. No Eye read/hash/reconstruction/
fit, private fixture/historical-answer access, game/Steam/login/contact/post,
process inventory or unrelated-process intervention, settings/power changes or
event-log access occurred. Shared ledgers/maps/README/AGENTS were not edited;
lane1 receives only the requested pending819 handoff.

## Interpretation and ranked unbuilt ideas

**SOURCE_RELATIVE_ONLY.** These certificates require an explicit supplied
machine/grammar or legal chosen-input behaviors. Hidden plaintext and chosen
interventions are unavailable on the eyes. There is no bridge from these toy
languages to passive ciphertext, and no claim that any arbitrary grammar models
natural language. No Eye test,882,null chain, new family comparison, solver or
gate is authorized. The98%-plus-proven-equivalence recovery gate is unchanged
and unused. Rest the erasure/source-language subline unless a concrete empirical
prediction changes.

Ranked proposals, all UNBUILT and unstarted:

1. Prove positive-normalizer conditions for overlapping literal-packet prefixes
   under the frozen step812 specification; independent of this rested subline.
2. Derive exact weighted accepted mass for a small frozen literal-packet model,
   separating support from source probability; no source census.
3. Formalize the padding proof and reset-history lifting in a proof assistant;
   parked until a concrete consumer requires the certificate.
4. Characterize regular grammars satisfying the all-finite-permutation event
   condition without unbounded action enumeration; parked, no new search.
5. Identify necessary information for a passive observational bridge, proving
   nonidentifiability where appropriate; parked, no Eye input or intervention.
6. Prove deletion resynchronization statements for an already frozen code,
   keeping arbitrary-delay cycles; parked, no new encoder or source population.

NEXT: Prove positive-normalizer conditions for overlapping literal-packet prefixes under the frozen step812 specification.
