# Deck-free necessary condition: kills and scope first

1. For every one of the 40 cells, alphabet 42 is illegal: reader 82 and
   anchor 0 give U_0(82)=0, another reader. Larger alphabets exceed the site
   bank. The nonempty legal range is 1..41.
2. Equal adjacent labels are impossible, independently of the initial deck.
3. An equal pair at gap 3 forces its **earlier plaintext index to be 0**.
   This is a universal necessary condition, not a statement about language.
4. Any UNSAT of the relaxation below excludes that cell for **every** initial
   permutation deck and every legal alphabet under common resets and the
   one admitted reading. SAT is not a key or a decode. A cap excludes nothing.

## Derivation from the actual code

The pinned constructor uses U_a=S o T_a, S(x)=x+1 modulo 83, reader r_a=2a,
emission before update, and D'=D o U_a. Consequently, with
P_t=U_a0 o ... o U_a(t-1), a body emits c_t=D_0(P_t(2a_t)). An arbitrary
initial deck D_0 is a bijection, so c_i=c_j **if and only if**
P_i(2a_i)=P_j(2a_j). Cancelling P_i gives the entirely public local equation

    2a_i = U_ai o U_a(i+1) o ... o U_a(j-1) (2a_j).

The unequal-label condition is exactly the inequality of those two sites.
Equivalently start q=2a_i and apply U_ai^-1,...,U_a(j-1)^-1 in chronological
order, requiring q=2a_j for equality and q!=2a_j for inequality. These two
independent evaluation orders are used by the CP and CNF consumers.

No deck coordinates, deck entries, language, source prior or crib are needed.
Conversely, the selected local constraints do not ensure a global deck:
distant and cross-body face/site coincidences have deliberately been dropped.

## Conditional rail theorem, and its exact exception

Every admitted T preserves E={0,2,...,80} and O={1,3,...,81} and fixes 82.
Thus U maps E to O, O to E union {82}, and 82 to 0. Parity toggles except
on the edge 82->0. In a composed path starting and ending at readers, an
odd-length equality requires an odd number of traversals of **82->0**.
Entry to 82 occurs exactly from T_a^-1(81) in O; exit is always 82->0.
This is an exact crossing condition. Avoiding 82 gives the two-rail parity
invariant; allowing it destroys a global parity invariant. Anchor 0 is S,
an 83-cycle, so there is no nontrivial common invariant subset under all U.

At length 3, the right-to-left path starts in E, reaches O, then must reach
82 (otherwise the third step ends in O), and finally reaches 0. Therefore
2a_i=0. We may safely fix every gap-3 earlier node to index 0.

The following list exhausts the cells. Each has exactly the conditional
E/O/82 invariant above and the crossing condition T_a^-1(81)->82->0:

|Cells|T invariant|Unconditional parity kill|
|---|---|---|
|BG00 BG01 BG10 BG11|E, O, {82}|none|
|DG00 DG01 DG10 DG11|E, O, {82}|none|
|SF00 SF01 SF10 SF11|E, O, {82}|none|
|SL00 SL01 SL10 SL11|E, O, {82}|none|
|WF00 WF01 WF10 WF11|E, O, {82}|none|
|CG00 CG01 CG10 CG11|E, O, {82}|none|
|RF00 RF01 RF10 RF11|E, O, {82}|none|
|AP00 AP01 AP10 AP11|E, O, {82}|none|
|NT00 NT01 NT10 NT11|E, O, {82}|none|
|SP00 SP01 SP10 SP11|E, O, {82}|none|

No cell lacks the conditional rail property. All 40 lack an unconditional
parity invariant and are left out of any parity-only exclusion.

## Frozen relaxation and alphabet monotonicity

Create one letter variable per edge of the ciphertext opening/prefix tree.
Identical ciphertext prefixes in different bodies share that edge variable.
Distinct children of a parent have distinct letters (injective readers in
the same state). One global selector bit is shared by every occurrence of
each letter; anchors 0,1,2 are fixed to their public actions. For every
within-body pair at distance 1..L, impose the public equality/inequality
equation above. L=12 initially. These are all constraints, apart from redundant
sound domain reductions. There is no assumption about the TB3 source on Eyes.

Given any legal key, label the tree by its deterministic reader indices and
use its selectors. The local equation follows by cancelling a bijection;
the same prefixes share states; distinct children use distinct readers.
Therefore this assignment satisfies every constraint, proving the UNSAT
exclusion implication for arbitrary decks.

For a fixed cell, actions/readers for a given index do not depend on alphabet
size. Every A<41 key embeds into A=41 by freely choosing unused later bits;
the constructor's 40 cells have distinct legal later choices throughout.
Hence a solve at A=41 alone covers **all A=1..41**. No smaller-A runs are
necessary for exclusion. For toy N, replace 41 by (N-1)/2 as appropriate.

## Implementations and sound reductions

Both encoders use finite-domain action tokens 2a+b, with global selector
consistency. The CP-SAT encoder uses integer/table/element constraints;
the CNF encoder uses one-hot tokens, sequential cardinality clauses and
selector implications. Each starts with no local nogoods, checks a candidate
against **all** required pairs, and forbids every violated window's token
tuple. A tuple fixes the entire public site equation, so each nogood is a
valid clause of the exact relaxation. Iteration terminates either at a
fully checked SAT assignment, an UNSAT proof by the underlying solver, or
a time cap. This is a lazy exact encoding, not a claim of practical power.
Assignments remain internal and are never returned or decoded in Stage B.

The optional shared reducer performs arc consistency on individual equal-pair
chains, temporarily forgetting selector sharing. Its forward reachable-site
sets and backward co-reachable-site sets remove a token only if it has no
support even in that superset. An empty domain is a valid relaxation UNSAT;
every true witness must survive every removal. The reducer also applies the
gap-3 theorem and sibling singleton exclusions. All reducer calls and their
results are logged. Controls test it against independent forward physical
decks and exhaustive toy witnesses before any Stage B Eye application.

## Wider-grid limitation

The conditional rail theorem and gap-3 index-0 theorem hold for all 1,722
wider WF dial cells, including their restricted alphabet cases. They do
**not** extend geometry-specific UNSAT results to that grid: those use the
cell's exact actions. No wider-grid exclusion is claimed unless a separate
action-independent contradiction is proved for every cell. No such
contradiction is presumed here. Every verdict has scoreboard weight zero
and removes zero bits from the eyes.
