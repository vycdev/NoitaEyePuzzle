# LPS812-v1: explicit finite ideal tapes

This is an owned parametric law, not an authentication of historical795 params.
Historical matching/provenance is UNVERIFIED. Only the authenticated selections
source/tree/lcp inform operation order. Their free names are standard Python
builtins; no external semantic dependency remains. No PRNG is used here.

## WELL_FORMED packets

A packet is JSON with version, nine positive integer lengths, alphabet size A>=2
(symbols 0..A-1), 36 literal pairwise LCP coordinates in lexicographic pair order,
and an ordered prefix tree. A fork gives coordinate t, its group of body indices,
and at least two nonempty, disjoint children partitioning that group. Root group
is 0..8. Subsequent groups must be earlier children, used once, in parent-before-
child order with increasing coordinate on each path. Every member has length>t;
child count<=A. Each pair's prescribed LCP is its first separating fork coordinate,
or the shorter terminal length if never separated. Coordinates strictly increase
on a path; skipped common positions remain base positions. This also validates
all 36 prefix entries, including coincident terminal leaves.

The packet supplies rational p with 0<p<1; a nonempty list of distinct motif
sizes and, per size, all permitted literal words and two copy groups, on bodies
1 and 2, each with literal nonempty distinct start-site choices and a positive
offset. The four copy indices have one literal permutation, defining their order.
Each copy interval fits and begins strictly after that body's largest prescribed
LCP. An ordered edit per fork specifies permitted distinct child indices and
distinct literal words of the packet's positive block length. Every selected
child's edit interval [t+1,t+1+b) fits every member. All domains are finite,
nonempty, duplicate-free, alphabet-valid, and validated before generation.

## Exact law and versioned differences

Draw max(lengths) independent uniform base symbols and truncate for each body.
At each fork in packet order, draw a uniform ordered injection of its children
into the full alphabet and write each value at t to every body of that child.
Then visit bodies 0..8 and sites max-LCP+1 through length-1: independently KEEP
with probability 1-p, or REPLACE with probability p by a uniform DIFFERENT
alphabet symbol. All such choices exist, including overwritten ones.

Uniformly choose a permitted motif size, then a permitted word of that size,
then one permitted start per copy group, independently. Write that same immutable
word at each of the four copies in the declared order. Overlap uses last-writer
semantics, never an equation between the old and newly copied substrings.
Then, in fork order, independently choose one permitted edit child and one
permitted edit word, uniformly, and write it at t+1 to all bodies of that child.
Every interval is bounded: no Python slice extension is admitted. Accept exactly
when all lengths/alphabet conditions and all 36 exact LCPs hold.

The baseline copy order and all stages match the selected source's defined
order. LPS812-v1 explicitly generalizes p=0.12, consecutive motif sizes, full
motif/edit word supports, all feasible starts and all children to literal finite
supports, and forbids length-changing slices. Packet A-reverse/B-reverse version
LPS812-v1-ORDER changes only copy order. These are declared laws, never claims
of historical equality. with_blocks=False is not studied.

## Independent member relation

For each structural selection (motif size, start sites, edit children), introduce
base variables, one distinct fork value per child, each noise switch and active
replacement symbol, motif-word variables in its literal support and edit-word
variables in their supports. Symbolic arrays start at the base variables; each
write replaces the affected cell expression. A noise expression is KEEP ? old :
replacement, with replacement!=old on REPLACE. Conjoin all variable domains,
fork Distinct constraints, final-cell equalities to x, and all 36 exact LCPs.
The member relation is the disjunction over structural selections. This larger
existential relation retains every latent draw; no minimum-motif or general
edited-coordinate exemption is asserted. The executable member uses this formula
with Z3, independently of the literal tape observer and witness validator.

## Two-direction theorem (all WELL_FORMED finite packets)

For an accepted legal tape, assign its draws to the relation's variables and
choose its structural branch. Induct over base/fork/noise/copy/edit operations:
each symbolic cell equals the literal observer's cell. All domains, distinctness,
final equalities and 36 acceptance conditions hold. Thus accepted tape => member.

Conversely, a satisfying assignment chooses a structural branch and every
required draw. Read base and injection tuples directly, take each noise switch,
and, only on REPLACE, its different in-alphabet replacement. Read supported motif,
starts, edit children and words. These draws form a complete legal finite tape.
The same induction gives final output x; acceptance conjuncts accept it. Each
uniform finite choice has positive rational mass, and every Bernoulli factor is
p or 1-p, both positive. Their finite product is positive. Thus member => explicit
legal positive-mass accepted tape. This is a mathematical proof about the stated
relation; Python, Z3, and this written proof remain trusted, not proof-assistant
certification. A cap/unknown is not nonmembership.

Raw accepted-tape support is therefore exactly this relation. Conditional support
is the same only after Z=P(accept)>0 is established. This theorem does not assert
Z>0 for every packet. A positive witness proves a rational lower bound on Z;
the B-zero specialization instead has Z=0. Without witness/proof, report UNKNOWN.
Neither normalized weight equality nor finite-seed reachability is in scope.

## Frozen local reduction and domain (not a universal reduction)

A has lengths [1,4,4,1,1,1,1,1,1], one ternary root; B has
[3,5,4,3,3,3,3,3,3], a binary root and a binary child at coordinate 1.
In both, every noise site is covered by an unconditional later motif copy.
Copies use an immutable word; no later operation reads the old cell. Thus all
noise draws can be replaced by KEEP without changing output/acceptance. In A
all base sites are later overwritten. In B only base[2] can survive, on the seven
terminal bodies when the root edits its other child. Set every other base draw
to zero. This is constructive completion, not summation of latent weights.
All removed draws can be restored legally; every full tape has a canonical tape
with the same output. We retain even B's conditionally invisible base[2].

Full remaining draws are enumerated, including all injections and permitted words:
A: 6 * 9 * 2 * 3 = 324 canonical histories.
B: 6 * 6 * 3 * 9 * 2 * 3 * 3 = 17,496 histories.
Total 17,820, fixed before membership outcomes. All 36 LCP tests still apply.
The complete domain is the two baseline packets; the reverse-order and root-
child-restricted packet variants are additional deterministic fixtures, not a
replacement/shrinkage of that domain. Each of twelve fixture recipes is fixed.

For A, edits/copies occur strictly after each split, so every tape accepts: Z=1.
For B, a root edit of child 0 makes bodies 0 and 1 equal at coordinate 1, despite
their required LCP 1. All later edits start at 2; copies precede edits. Thus that
choice rejects. Root child 1 preserves all splits and shared terminal bodies,
so all such tapes accept. Baseline Z=1/2; the root-child-0-only packet has Z=0.
Reverse order does not change these statements. General packets remain subject
to individual witness/zero/unknown classification.

## Prospective reporting/control obligations

Before pilot, seal this contract, recipes, forward observer, constraint member,
independent reverse validator, exhaustive rebuilder, controls, controller and
renderer/parser. Controls use actual constructed histories/outputs and pass
through JSON, decision, rendered lines, parsing and separate validation.
Controls isolate: illegal repeated injection (local obligation; global omission
may be redundant with acceptance), missing invisible base completion, unsupported
noise replacement on an overwritten site, copy/edit order, invisible edits,
overwritten motif coordinates, exact LCP/acceptance, omitted background (fixing
the retained B base to zero), normalizer ZERO/UNKNOWN and cap/missing-as-exact.
No-change omissions are reported as such, never as detected support faults.
The planted support fault fixes B base[2]=0; a legal base[2]=1 output in the
exact planned domain must expose it, with its label preserved through reporting.

Pilot: validate and generate all 12 fixtures and controls; time the complete
17,820 forward histories and 128 distinct accepted output member queries (64
per geometry), including cold imports/controller. Forecast with factor 2 using
17,820 member queries per full pass (a conservative upper bound), two complete
passes plus fixed 20 CPU seconds for delivery. Require total<=600 inclusive CPU
seconds, including preparation. Failure is INSTRUMENT_WEAK/PILOT_TOO_SLOW before
full study. No outcome-dependent shrinking, replacement or model adjustment.
Full pass queries every distinct produced output, checks membership, witnesses,
zero reasons and rational mass; rebuild uses empty output storage and a separately
expressed reverse-lineage exhaustive observer, checking all report bytes.
