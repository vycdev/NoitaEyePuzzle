# Prospective conditional neighborhood matching and exact quota support

This document is SOURCE-only mathematical preparation. It grants no source
freeze, calibration, solver call, experiment, input read, result read, retry, or
ninth-message work. No current or consumed scientific source is changed. The
fixtures below are hand-declared abstract graph/domain fixtures; no scientific
function, control, permutation oracle, or corpus computation was executed to
derive them.

The proposed change combines a genuinely stronger necessary propagation rule
with an exact replacement for the existing relaxed component-count rule. It
does not assert a production speed improvement or completion within a cap. It
does not assert equivalence to whole-body conditional path propagation.

## SOURCE ancestry and model

The inspected immutable SOURCE ancestry is:

- `scratch/plaintext_difference_zero_class_core.py`, SHA256
  `b1b207f6176998b5b1fb9088aeb78a0bf051f5cc09886e303dfbaddcae872504`,
  36,043 bytes;
- `scratch/plaintext_difference_zero_class_verify.py`, SHA256
  `4565c913634a3aada2d7b24f8aff2554e6662b836422302840c81a7204a5561f`,
  47,097 bytes;
- `scratch/plaintext_difference_zero_class_source_contract.md`, SHA256
  `b1fa86323a2f8329d284eab487c0479a1250dead1c7cfe83801d4bbb4892ee05`,
  24,117 bytes;
- `scratch/plaintext_difference_zero_rigid_membership_source.md`, SHA256
  `766b4ee74874e175545c61da34d61fca7785747c757ec9ba5252b0b34732ecb4`,
  16,616 bytes.

SOURCE inspection confirms that the current owner already constructs its
fresh interior graph and fixed-Q relation once per solve and already uses
rotated-bitset ternary support. Repeating those descriptions would not specify
a distinct stronger algorithm. The new strength is conditioning relation
supports and injectivity together before a branch is entered.

For the production hypothesis, the modulus is 83 and
`Q={0,33,34,...,58}`. Each label has one inverse difference `D[c]`, and D is a
bijection between the 83 labels and the 83 residues. For each body separately,
interior positions obey

`q[i] = q[i-1] + D[c[i]] (mod M)`, for `i>=1`, with every `q[i]` in Q.

The first output is covered by an unrestricted per-body seed
`seed=q[0]-D[c[0]] (mod M)`. Seeds are separate; no gauge or common seed is
introduced. A future actual stage must freshly derive the fixed first-eight
geometry of 914 positions, 906 interior equations, 898 neighboring interior
pairs and all 83 interior labels. None of the old numerical graphs, domains,
retained masks, witnesses, or outcomes may supply a constraint.

The toy profile used only for the hand fixtures has `M=7`, `Q={0,2,3}` and an
explicit bijection premise. It does not infer that premise from production
support. Its rigid residues are `H={2,3,4,5}` with opposite pairs `{2,5}` and
`{3,4}`. The production rigid set remains
`H={26,...,32,51,...,57}`; its size is 14.

## The immutable two-increment relation

Define

`R(d,e) iff there exists x in Q with x+d in Q and x+d+e in Q`, modulo M.

An interior graph arc `u -> v` is reconstructed from positions
`c[i]=u, c[i+1]=v`, for `1<=i<=L-2` within one body. Every valid inverse obeys
`R(D[u],D[v])` on that arc. The occurrence supplying the existential x may
differ from that supplying another arc or another occurrence of the same
arc. The new rule must never require a common plaintext anchor for a star.

Let `Rout[a]={b:R(a,b)}` and `Rin[a]={b:R(b,a)}`. The incoming set is the
transpose, not a second application of the outgoing row. If both directions
connect u and v, both relation conditions apply and the masks intersect.

For a self-loop, the same label must use the same difference twice. Therefore
the necessary condition is the unary diagonal `R(a,a)`. Choosing a different
value from the same domain for the second increment is unsound.

The fixed relation may be reconstructed independently by literal Q-cubed
triples. An optional owner representation uses only immutable profile data:
the possible endpoints of a d-step are `Q intersect (Q+d)`, and
`Rout[d]` is the union, over such endpoints y, of `{q-y:q in Q}`. This is the
same relation by substitution `y=x+d`; it supplies no additional model
assumption. Its exact finite construction and charge schedule must be frozen
before any implementation is admitted.

## Variant A: conditional neighborhood matching

Take one untouched snapshot of all inverse domains. For a candidate
`a in D[u]`, let N(u) be the set of DISTINCT other labels adjacent to u in
either direction. Repeated occurrences, repeated arcs and a bidirected pair
do not create additional left vertices. Exclude u from N(u), and handle any
self-loop by `R(a,a)` before matching.

For each v in N(u), construct

`S[v] = D[v] minus {a}`

and intersect it with `Rout[a]` if `u -> v`, and with `Rin[a]` if `v -> u`.
Use the intersection of both when both arcs exist. An empty S[v] rejects the
candidate. Otherwise ask whether the bipartite graph of neighbor labels v
and allowed residues S[v] has a matching covering every neighbor label.
If it does not, delete a from D[u]. If it does, retain a at this phase; the
matching is only a necessary neighborhood witness.

Soundness follows directly from a valid complete inverse. Conditional on
`D[u]=a`, its value at each distinct neighbor lies in S[v], by the relation
conditions and bijectivity. Those neighbor values are all different, so they
form a matching covering N(u). A failure of that necessary matching cannot
delete a valid model. This argument uses no conjecture about plaintext and
no independence assumption about actual neighbor values.

The cheap union-size check `|union S[v]|<|N(u)|` is sufficient to reject a
candidate but is not a complete substitute for matching. A proper subset of
neighbors can violate Hall's condition even when the full union is large
enough. Matching tests every such obstruction without enumerating subsets.

The empty neighborhood passes unless the self-loop condition fails. The zero
label is treated by the same literal relation and injection rule. It must not
be dropped as a neighbor merely because it is zero; its singleton residue 0
may supply real support. Only the conditioned label u is omitted from N(u).

All candidate tests read the same snapshot, and all deletions commit in a
batch. Conditional support can only disappear as domains shrink. Thus the
phase is monotone and contracting. Repeating it with the other sound phases
to a deterministic fixed point preserves every complete model. It may be
scheduled after ordinary matching and directed relation GAC and before the
more expensive conditional body paths, subject to a newly reviewed schedule.

## Variant B: all-label conditional matching

For the same u and a, construct a complete conditional domain graph:

- replace D[u] by `{a}`;
- remove a from every other label domain;
- apply Variant A's outgoing and incoming intersections to every neighbor;
- retain the other snapshot domains for labels outside the neighborhood.

Reject a if this 83-by-83 graph has no perfect matching, or if its self-loop
diagonal is false. This is also necessary: any valid complete inverse with
`D[u]=a` is a perfect matching in that graph. The toy analogue uses all seven
labels. It combines conditional arc restrictions with remote injectivity
requirements that Variant A ignores. A perfect matching remains only a
necessary witness; it does not assert consistency among the other relation
arcs or existence of complete body rank words.

Variant B is at least as strong as Variant A because its perfect matching
restricts to a covering injection on the neighborhood. It can cost more.
Either variant is a distinct prospective choice and must have its own fixed
phase contract. There is no permission to adaptively switch the scientific
meaning of a recorded proof after a run.

A newly built matching may be repaired from a matching of the same current
conditional state, rather than recomputed from scratch, provided every repair
is exact and every attempted edge is bounded and charged. A cached successful
matching may lose support after a domain shrinks and must be checked or
invalidated. A cached failure remains valid under domain shrinkage only when
the later conditional graph is a subset of the failed graph. A different zero
root or restored branch is not automatically such a subset. No cache may
carry constraints from a previous study, actual receipt or domain snapshot.

## Strict hand separation from the current graph/domain phases

The following examples test graph/domain necessity alone. They are not body
tuples and do not claim stability under ternary or whole-body path GAC. They
make no claim about the production corpus.

For toy7, hand substitution into Q gives

`Rout[1]={0,4,6}`, `Rout[4]={0,2,3}`,

and

`Rin[1]={0,2,6}`, `Rin[4]={0,1,3}`.

Fixture A uses the outgoing-row masks

`rows=(0,28,0,0,0,0,0)`

and inverse-domain masks

`domains=(1,18,92,92,92,32,66)`.

Thus label 1 points to labels 2, 3 and 4. The domains are
`D0={0}`, `D1={1,4}`, `D2=D3=D4={2,3,4,6}`, `D5={5}`,
`D6={1,6}`. Ordinary global AllDifferent GAC retains every edge: `D1=1`
allows `D6=6` and any permutation of `{2,3,4}` on the three neighbors;
`D1=4` allows `D6=1` and any permutation of `{2,3,6}`. Every individual R arc
also has support. There is no bidirected partner component. For the relaxed
quota there is one forced rigid singleton and four optional singletons;
target four supports both modes at every optional component.

Conditional on `D1=1`, all three distinct neighbors are restricted to
`{4,6}`. Conditional on `D1=4`, all three are restricted to `{2,3}`. Both
neighbor graphs fail to cover three labels with two residues. Variant A
therefore deletes both D1 values and proves a necessary graph/domain
contradiction while the listed current graph/domain phases retain them.
This hand derivation received independent SOURCE-only mathematical review.

Fixture B makes a proper Hall subset visible. It uses

`rows=(0,12,0,0,2,0,0)`

and

`domains=(1,18,28,28,78,32,66)`.

The arcs are `1 -> 2`, `1 -> 3` and `4 -> 1`. Here
`D2=D3={2,3,4}` and `D4={1,2,3,6}`; the other domains are as in Fixture A.
Global AllDifferent supports every edge:

- with `D1=1`, choose `D6=6`, choose D4 as 2 or 3, and assign labels 2 and 3
  the other value and 4;
- with `D1=4`, assign labels 2 and 3 the values 2 and 3, and choose
  `(D4,D6)=(6,1)` or `(1,6)`.

Individual R GAC supports every listed domain value. The quota has forced
rigid total three and two optional singletons, so target four supports either
mode of each optional component. For `D1=1`, the two outgoing neighbor sets
are both `{4}` and the incoming neighbor set is `{2,6}`. Their full union has
size three, but the two outgoing neighbors together have only one residue.
The proper Hall subset rejects the candidate. For `D1=4`, the outgoing sets
are `{2,3}` and the incoming set is `{1,3}`; an injection exists using 2, 3
and 1. This is a hand-specified future control, not an executed control.

## Exact closed-form replacement for component quota tables

After the existing fresh zero eligibility and simultaneous partner closure,
consider the bidirected partner graph induced on C′, excluding zero z. Its
components are singletons or two-label pairs; this does not describe connected
components of the full directed graph. For the current relaxed quota, a
singleton's possible rigid counts are a subset of
`{0,1}` and a pair's possible counts are a subset of `{0,2}`. A rigid pair
mode requires at least one concrete opposite-value support. A normal pair
mode currently requires a nonrigid value in each endpoint domain; this quota
relaxation does not itself demand different normal values. Keep that menu
definition when claiming equivalence to the current quota.

For each component of size w, its nonempty menu is exactly one of
`{0}`, `{w}` or `{0,w}`, with w in `{1,2}`. Let F be the sum of forced weights
from `{w}` components, S the number of optional singleton components and P
the number of optional pair components. The possible totals are exactly

`F+s+2p`, for integers `0<=s<=S`, `0<=p<=P`.

If S is zero, these form the interval from F through `F+2P` restricted to
parity F. If S is positive, they form every integer from F through
`F+S+2P`: for successive p, the integer intervals `[2p,2p+S]` overlap or touch
when S is at least one. Adding F translates the set.

To test a particular permitted option a of one component, first remove that
component from F, S or P as appropriate. Write the remaining quantities as
`Frest,Srest,Prest`. With target T, put `r=T-a-Frest`. The option is supported
exactly when

`0<=r<=Srest+2Prest and (Srest>0 or r is even)`.

An empty menu is a contradiction. A target outside the complete range or
parity set is a contradiction. Unsupported zero modes remove nonrigid
values; unsupported w modes remove rigid values exactly as in the present
quota phase. Opposite-value feasibility and other domains remain the
responsibility of the partner, matching and relation phases.

This is exactly the same relaxed support predicate as the current
prefix/suffix weight tables, not a stronger claim about full permutation or
body satisfiability. Forced-weight subtraction is essential when assessing
a component's option. Computing menus and F/S/P once, then testing at most
two options per component, avoids enumerating the target cells in those
tables. Independent SOURCE-only mathematical review confirmed the theorem;
no equivalence oracle was executed.

## Complete search and independently checked evidence

Neither neighborhood variant alone solves the common-difference model.
The proposed full solver retains ordinary full AllDifferent, exact ternary
equations and the existing conditional body-path checks.
Separate free first seeds, literal forward re-encoding, the fixed Q alphabet
and the first-output boundary remain unchanged.

A prospective complete search can still exhaust all 83 possible zero labels
and then use the fixed exhaustive class/value partitions. All classes and
concrete alternatives must be taken from the new deterministic fixed point.
The full zero root, contradiction leaves and every child partition must be
recomputed by an independent checker using fresh input, fresh domains and
its own relation and matching construction. An old tree is not a new proof:
the stronger fixed point can change its branch domains and partitions.

A positive outcome requires a complete inverse bijection and literal valid
rank words and seeds for every admitted body. It does not need exhaustion of
other branches. Complete exclusion requires every zero root and complete
class/value subtree. A cap, allocation failure, interrupted phase, failed
seal or incomplete evidence yields UNKNOWN with no partial proof or witness
promotion. Producer counters and cached matchings are not proof authority.

The new scientific schema, phase order, profiles, source pins, evidence wire,
counter units and independent reconstruction must be fixed and reviewed
before any calibration or actual admission. Reusing four compact tree tags
is possible, but reusing the old schema or its proof interpretation is not.

## Finite work obligations and risks

This proposal does not authorize increasing an old cap or rerunning a closed
study. A new algorithm must bound and charge all work, including:

- finite profile relation construction and every conditional neighbor mask;
- self-loop checks and every examined edge in augmenting-path matching;
- conditional full matching, repair, or support filtering if Variant B is
  included;
- quota component/menu/opposite checks and option-support checks;
- domain commits, rounds, branches, recursion, evidence construction and
  canonical serialization;
- cache creation, invalidation, ownership and bounded memory.

The existing owner matching budget of 20 million edge visits and independent
matching budget of 80 million visits are prospective unchanged ceilings,
not evidence that the new phases will fit. Graph, rigid, relation and other
existing bounds also remain ceilings. Exact charge schedules must be declared
before a run; relabeling previously expensive work as uncharged work is not
a justification. Matching visits caused by conditional tests consume the
matching budget as well as the ordinary global matching work. Any lower
structural short circuit must itself be charged under its frozen rule.

Variant A may reject many values cheaply when a small neighborhood fails,
but it may also add many successful matching calls. Variant B can impose
remote Hall restrictions at higher cost. Repairs and caching can save work
on some states but create correctness risks under restoration and zero-root
changes. Whole-body paths can subsume some local rejections without making
the phases equally costly; no cost claim follows from logical subsumption.
The quota formula reduces the number of abstract support checks but does
not promise that any particular cap becomes nonbinding.

The fixed production dimensions make a finite kernel possible. They do not
make its completion guaranteed. Future limits must stop before an overrun
and return unpromoted UNKNOWN, rather than truncate an exclusion or silently
change the algorithm.

## Meaningful future finite controls

A separately reviewed finite abstract calibration would be meaningful. Its
exact catalog, oracle census and limits are not admitted by this document.
Useful controls include:

- both strict-separation fixtures, with the second distinguishing a proper
  Hall subset from a union-size check;
- a supported neighborhood, an empty neighborhood, incoming-only arcs,
  intersected bidirected arcs and a self-loop diagonal;
- a zero-label neighbor and repeated occurrences that remain one distinct
  neighbor, preventing a false multiplicity or zero exemption;
- all-label conditional matching that fails because of remote domains while
  the neighborhood injection passes;
- exhaustive tiny partial-injection oracles built from literal Q triples,
  independent of an augmenting-path implementation;
- exhaustive small component menus and literal option-choice enumeration
  comparing every quota support to the parity/range theorem;
- complete compatible literal model witnesses, a genuine complete negative
  tree, typed one-node UNKNOWN, and mutations of zero/class/value partitions,
  witnesses and false UNKNOWN proof payloads.

The graph fixtures must stay graph fixtures. A future full-model fixture must
provide literal bodies and an independent whole-model oracle; graph necessity
alone cannot certify a positive model or promise a particular deeper branch
shape. Small oracle checks test new mathematics and boundary mistakes, rather
than repeat the owner matching routine.

Any future actual stage remains limited to its freshly admitted first-eight
scope. COMPATIBLE is fixed-model compatibility, EXCLUDED is exclusion only
of that declared fixed model, and UNKNOWN supplies neither. No result alone
establishes a meaningful plaintext, a selected Eye mechanism, a recovered
key, or an all-nine solution. Ninth decoding, private input, reuse of old
numerical constraints and independent ninth validation require their own
explicit scope and admission; none follows from this SOURCE contract.
