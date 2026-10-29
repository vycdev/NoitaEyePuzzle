# Definitions and proof fixed before scientific main draws

Write permutations as functions, composition right to left. D: sites -> faces,
p: previous face (or absent), h: last at most three input letters. Full state is
x=(D,h,p). Let J_h permute reader sites by J_h(R_a)=R_((sum h-a) mod A)
and fix nonreaders; K0 uses identity J. Let s be the first nonreader. T(D,p)
is identity when p is absent or D^-1(p) is not a reader; otherwise it swaps
D^-1(p) and s. The temporary full chart is C_x=D T(D,p) J_h. Emit
B_x(a)=C_x(R_a). Then discard T, advance D'=D U_a, append a to h, and set
p'=B_x(a). This is the actual ephemeral exclusion law. Guard bank activation
means T!=identity; selected emission change additionally requires that the
requested reader was D^-1(p). All operations act on positions, not numeric
face arithmetic. Applying exclusion after the Latin permutation gives the
same bank: its previous-face location is the J_h^-1 image of D^-1(p), and
J_h fixes s.

(a) Global complete-state equivariance. For any face permutation sigma,
H_sigma(D,h,p)=(sigma D,h,sigma(p)), preserving the absent sentinel. The
physical location of the previous face is identical, so T is identical.
C_(H_sigma x)=sigma C_x, emissions transform by sigma and the next complete
state is H_sigma of the original next state. Induction proves fixed-sigma
output covariance for every word from related complete starts. No condition
that letter actions commute is needed. Relabelling a deck without its previous
face is not this group action. Equal histories are a sufficient condition for
J alignment; equal sums modulo A suffice at one tick but do not alone imply
future alignment.

(b) Raw persistent-deck label map. For any two persistent starts D,E on a
common input word, sigma0=E D^-1 remains constant because
(E U_a)(D U_a)^-1=E D^-1. This uses the common right actions and does not
assert output covariance. In particular, after three common inputs histories
synchronize but previous faces q,p need not satisfy q=sigma0(p).

(c) All-letter effective-bank covariance under a specified map lambda means
B_y(a)=lambda(B_x(a)) for every a. It is stronger than one selected next
arrow. After history synchronization, covariance under raw sigma0 is equivalent
to T(E,q) and T(D,p) agreeing on readers. For the single-spare swaps here,
that means both inactive, or active at the same reader site. The compatible
previous-face condition q=sigma0(p) is sufficient but not necessary (both
previous faces can lie outside the readers). Once equal histories and compatible
previous faces hold, (a) applies and proves unlimited common-word preservation.
If both guards are inactive at a synchronized tick, the emitted arrow makes
previous faces compatible, so subsequent preservation also follows.

The new full map after an ephemeral guard would be lambda=C_y C_x^-1.
When histories agree this is E T_y T_x D^-1. Common persistent updates retain
sigma0, not lambda: E U_a=lambda D U_a on the whole deck iff E=lambda D,
i.e. lambda=sigma0. Thus a map selected from the transient decks cannot in
general be carried through restoration and persistent update. Future restricted
reader banks might accidentally remain lambda-related, but one successful bank
or selected arrow proves no such induction premise. In contrast, if the swap
were retained in the persistent deck, the post-guard decks themselves would
advance by a common right action; this algebra explains the distinction but is
not an encoder substituted into any experiment here.

(d) Realized visited map. A single partial injection along a finite realized
continuation exists iff c_i=c_j exactly when d_i=d_j for all i,j. Necessity is
injectivity; sufficiency defines c_i -> d_i and extends unused faces arbitrarily.
The two counters independently extend forward/reverse dictionaries or compare
all pairwise equalities. First conflict ends survival; no conflict is right
censored and is not an infinite guarantee. We separately record first raw-map
bank failure, first failure under the frozen initial full effective map, and
first inconsistency when extending a partial injection over ALL letters of
EVERY encountered bank. The latter does not depend on arbitrary completion
of an initial partial bank map. None implies a visited conflict on an unvisited
letter. A fixed map over the entire continuation tree additionally requires
output-compatible transition closure, not a successful next tick.

# Reachable falsification witness, found in fixture namespace 343000000

N6/A2 reference toy; reset identity, reader sites0/1, spare2, empty history,
absent previous face. S=(0 2)(1 3), U0=(0 2), U1=(1 3). Reach left by00,
right by01. Common word000101 emits left020130 and right323212.
After consuming000 the histories both equal000. The remaining outputs130
and212 force arrows1->2,3->1,0->2. The final arrow conflicts by injectivity
with1->2. Both machines inverse-decode every prefix and emission. Thus the
unconditional three-input settling claim is false even with reachable starts.
The common suffix0001 also witnesses a conflict at tick3 from the original
start; 100 witnesses one at tick2. This finite witness refutes the stated
universal guarantee, not empirical structure floors or every deck family.
No uniform finite settling bound is claimed or inferred from the census.

# Face symmetry and weighting

Independent global face relabelling of either complete arm, including its
previous face, leaves that arm's equality kernel, guard sites and activations,
selected-change indicators, and raw/effective bank-failure indicators unchanged
(the compared maps transform with the labels). Therefore visited-conflict and
these bank-event counts for all N! relative face permutations equal N! times
the fixed-identity representative. Nonidentity cyclic relabellings of complete
right starts are physically replayed to check this invariance. Weighted template
counts are labelled as orbit expansions; the finite exhaustive common-word
census is unweighted and reports actual unique simulated prefix-pair/word paths.
The relabelled states are reachable from the correspondingly relabelled reset,
not asserted to be reachable from the fixed identity reset.

# Frozen design and decision

Reference census: N/A6/2,7/3,8/4,9/4, every pair of length-two prefixes,
all common words through total length10/7/6/6 including every shorter prefix.
Initial histories empty (equivalently zero-filled for the sum reader), previous
face absent; same every-active action arrays in LF4/K0 and guard on/off.
From0 and after3 consumed inputs, count visited and bank failures separately.
The32-template uses a_t=(t*t+floor(t/3)+t) mod A, t=0..31.

N83: DESIGN.json fixes two books, normalization, balanced ascending selector,
32keys16EN16FI from343100000, four prefix-length pairs, independent natural
prefixes and common96-token suffix; no conditioning. Shared actual arrays/text
across LF4/K0, guards on/off; complete-left global relabelling controls. All
counts are descriptive; shared paths are dependent, and no reader/family test,
Eye likelihood, readability inference or recovery credit is asserted.

Verdicts are IMPLEMENTATION_DISCREPANCY on any physical/counter/replay fault;
INCOMPLETE on an external/time blocker; GUARANTEE_COUNTEREXAMPLE when a fully
reachable physical counterexample defeats the unconditional history-only
settling statement; otherwise CONDITIONAL_GUARANTEE_CONFIRMED for the explicitly
proved complete-state premise. The conditional theorem and a counterexample
to an omitted premise can both hold. A failed runtime forecast stops before
main. Every repair reruns the complete disk barrier before new pilot IDs.
