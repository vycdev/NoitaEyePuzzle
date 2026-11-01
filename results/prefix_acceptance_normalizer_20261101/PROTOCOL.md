# PAN813-v1, prospective protocol

Start 2026-11-01 09:07:57 UTC; awake hard deadline 12:07:57, science cutoff
11:37:57, delivery reserve 30 minutes. One serial worker; one-thread libraries;
600 inclusive CPU seconds for preparation, failures, pilot, full and rebuild.
Only committed LPS812-v1 inputs; historical795 provenance UNVERIFIED. No Eye
input, historical answer, private fixture, running811 or planned814 dependency.

## Quantified prefix-normalizer theorem

For every WELL_FORMED LPS812-v1 (and copy-order variant) packet let F be its
forks, t_f their coordinates, b the common positive block length, C_f the
permitted edit children. A child c of f is unsafe iff some strictly descendant
fork g has group contained in that child and t_f < t_g <= t_f+b. Write
S_f=C_f minus these unsafe children. Then the ideal acceptance normalizer is

    Z = product_f |S_f| / |C_f|.

The empty product is one. This is exact, not only support or a lower bound.
In particular positivity iff every S_f is nonempty; universal positivity is
false (committed812 B-zero is a legal counterexample). This decision is for
ALL well-formed packets of the owned schema, not historical795 parameters.

Proof obligations and scope:
1. For pair i,j with prescribed LCP l, test equality at k<l, and inequality
   at k=l only if l<min(n_i,n_j). The latter exception includes coincident
   terminal leaves and unequal terminal lengths. Each tested cell on body i
   has coordinate <=O_i=max_j LCP(i,j). Noise and every possible motif interval
   start at >O_i. They never touch a tested cell, regardless of shorter bodies,
   terminal exceptions, start choices, overlaps or copy order.
2. The partition tree is laminar. Before the first separating fork, any
   earlier fork/edit containing one of a pair contains both in the same child.
   A group containing just one can only occur below their separation and has
   strictly larger coordinate. Base positions are shared by coordinate. Thus
   all tested pre-split equalities, including terminal equalities, hold for
   every legal tape. This must be proved rather than assumed of edit positions.
3. For a split at g's coordinate, a pre-edit injection gives distinct values.
   Any edit that can reach that coordinate and affect either side is from a
   strict ancestor selecting the child containing the WHOLE group of g. It
   writes one token of one jointly selected word to both sides. If at least one
   such edit exists the LAST such writer gives equal values. Descendant edits
   start too late to restore a split. Other ancestors may erase the writer,
   but still write equally. If none exists the injection survives. Hence the
   exact acceptance indicator is product_f 1[c_f in S_f].
4. Conditional on the WHOLE child vector, the indicator is constant for all
   base symbols, whole injection tuples, whole edit words, noise events and
   motif selections. Sum only complete normalized distributions: uniform
   base, uniform ordered injections (not independent children), entire supported
   words (not independent tokens); noise KEEP plus all DIFFERENT replacements
   is (1-p)+(A-1)*p/(A-1)=1 conditional on old value; motif size then its word
   and starts sum to one. Erased draws still exist. Integrate in conditional
   order. The remaining independent uniform child factors give the product.
   This establishes rational weight equality, beyond an existential relation.

Algorithm: check packet, then test descendant containment and coordinate
interval for each fork/child; O(F^2*N + sum_f |C_f|) elementary membership work
with precomputed ancestry on N=9 bodies (or O(F^2) bitsets). Certificate/output
size O(F^2+sum |C_f|). No exponential domain/width hidden in this decision;
arbitrary output probabilities and changed read-dependent/nonlaminar laws
remain outside scope. Arithmetic uses exact integers/rationals.

Positive certificate: select a safe permitted child at each fork; choose base
all zero, injection (0,...,k-1), first permitted motif size/word/starts, every
noise KEEP, first permitted complete edit word. This is a full legal accepted
tape. Its explicit rational probability is a lower bound on Z. A stronger
safe-child cylinder has mass product_f 1/|C_f|. Zero certificate: exhibit one
fork f with S_f empty, and for EVERY permitted child c a descendant g in the
interval and two members in different children of g. All tapes choosing c
force equality at that tested split. No cap or finite sample proves zero.

## Impossible requested shapes, resolved before outcomes

Restoring an erased deeper split and violating a pre-split equality are
impossible under this schema by obligations 2/3. Replace them with (a) two
successive ancestor edits erasing the earlier writer of a deeper split while
the split stays destroyed, and (b) gapped forks testing preserved pre-split
equality and terminal leaves of unequal lengths. An erased edit CAN change
last-writer identity/output elsewhere; no erased-acceptance-effect claim is
made. Restricted/correlated words and multiple child choices remain literal.
Whole-word/injection faults are local tape-law faults; their acceptance mass
can be unchanged, so do not credit them as normalizer sensitivity.

## Freeze and stop rules

prepare813 writes literal packets/fixtures/domain/micro-domains/control plan
without evaluating acceptance. seal813 pins all implementations and inputs.
Rehearse packet -> tested cells/last writers -> rational sum/certificate ->
JSON decision -> renderer/parser -> separate validator before the timing pilot.
Pilot enumerates the EXACT frozen domain, including a planted endpoint omission
(uses t_g<t_f+b instead of <=), and must expose it through the final report.
Time cold setup, complete domain, micro-domain sums and independent rebuild.
Require cumulative spent + factor2*(full+rebuild forecast) + delivery20 <=600.
Fail as INSTRUMENT_WEAK/PILOT_TOO_SLOW if sensitivity or forecast fails; no full
science. Repairs before pilot are logged and resealed. After a failed production
check preserve the failed attempt and stop the scientific claim. No outcome
selection or domain expansion. UNKNOWN is absence of a certificate, never zero.

Production compares structural projection, explicit prefix last-writer factors
and a separate literal forward observer on every frozen retained assignment.
All positive packet certificates pass the unchanged812 full-tape validator,
including all36 LCPs. Zero packets carry universal structural certificates.
The retained distribution is a weight-preserving marginal: only base coordinates
that can occur in a tested pre-edit cell, all WHOLE injections and all WHOLE edit
child/word choices are enumerated; all omitted base coordinates and all
noise/motif variables sum conditionally to one. Invisible retained entries
are not assigned singleton weights. Micro-domains also enumerate unprojected
local tapes and nonuniform noise weights, independently of nine-body packets.

Empty-storage rebuild imports neither projected evaluator, forward observer,
study nor its enumerator. It resolves full cells backward and uses a separately
written flattened product enumeration, rebuilds semantic objects and bytes,
then and only then opens main results. Shared literal validation/formats are
trusted infrastructure. Python and this written proof are not proof-assistant
certification. No normalized output probability or finite-seed theorem.

Labels: PREFIX_NORMALIZER_THEOREM, COUNTEREXAMPLE; POSITIVE/ZERO/UNKNOWN/INVALID
are distinct. Failure labels include PROOF_PARTIAL, INPUT_LIMITED,
FAILED_CONTROL, CONTROL_ORDER_MISSED, INSTRUMENT_WEAK/PILOT_TOO_SLOW.
No provenance authentication, source population census, recovery/gate,882/927,
mechanics/lowering or family evidence follows. The98%+equivalence gate persists.
