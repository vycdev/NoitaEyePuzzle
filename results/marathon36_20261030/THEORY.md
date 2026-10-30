# Marathon36: gap spectra before eligibility

This is a post hoc catalogue of twelve precisely specified laws. The published
T, opening tree, lengths, S2, E8, five occupancy bins, exact mask, eleven gap
counts and historical trade were exposed before the catalogue freeze. No
unexposed target prediction, natural frequency, or key recovery is claimed.
Composition is functional: (PQ)(x)=P(Q(x)); a deck maps sites to labels.

## Gap definition and the support quantifier

For bodies S_i, C_g=sum_i sum_{t<L_i-g} [S_i[t]=S_i[t+g]], g=2..12.
O=C_3+C_5+C_7+C_9+C_11, V=C_2+C_4+...+C_12 and Omega=O/(O+V).
An empty denominator is UNDEFINED, never silently zero. These are raw equal
pair counts, not odd/even opportunity-normalized rates. For the published
lengths there are 4,820 odd and 5,784 even opportunities.

For any one finite key, let x be the complete state, F_a(x) the output and
G_a(x) the transition. Under explicitly declared iid uniform input, the exact
gap probability at time t is

    p[t,g] = sum_x mu_t(x) A^(-g-1)
             sum_(a0,...,ag) [F_a0(x)=F_ag(G_(a0...a(g-1))(x))].

mu_t is obtained by the same finite transition kernel from the reset state.
Expected full-body counts are sum_i sum_{t<L_i-g} p[t,g]. A nonuniform or
Markov source replaces these weights, not the equality condition. This formula
applies to every proposal, including two-sided laws. It is not an assumption
that prose is iid. The exact toy census instead enumerates every binary
length13 word at reset and counts every within-word pair. Two named legal
fixture keys per law are separate censuses, never pooled as a key prior.

The task explicitly kills a law when **any positive-mass legal key** has the
proved odd/even deficit. All uniform finite group laws here include identity
tables with strictly positive probability. A witness key therefore suffices,
even if unimaginably rare. This quantifier does not imply that a typical key
has that spectrum, that the full law is incompatible with the Eye, or that a
conditioning of the key law has been tested. No new key law is substituted
after the kill. An exactly zero odd numerator satisfies both the rate and raw
Omega versions whenever the even expected numerator is positive.

## Safe cage: no doubles, decoding, and a finite-horizon parity trap

N83, A27/30, R={0,...,A-1}, c=41 and C(x)=x+c mod83. Every V in
K=S(R) x S(R-complement) satisfies CV(R)=C(R), disjoint from R.
After D[a], the next label D[CV(b)] is different for all a,b in R.
This is an update certificate, with no output guard or moved emitted card.
For each state the A output labels are distinct. Decode by locating the
observed label in the instantaneous reader bank, then update the decoded
letter/registers. Induction proves physical decode and re-encryption on every
word. FRAME_SUM, FRAME_PRODUCT, SUFFIX_SHUTTER, DESCENT_SHUTTER and
CAGE_COMMUTATOR all satisfy this proof, for every supported key.

At the positive-probability event that every free table is identity, all five
become D_next=DC regardless of input and auxiliary registers. Their exact gap
probability is |R intersect C^g(R)|/A^2 for iid letters. For g=2j, 1<=j<=6,
2j*41=-j mod83, so the intersection has A-j sites. For odd g=3..11,
g*41=(83-g)/2 mod83 lies in36..40, disjoint from R and also from its negative
overlap interval. Thus p_odd=0, p_(2j)=(A-j)/A^2>0, Omega=0.
This is THEORY_GAP_KILL on all five frozen laws. It holds for arbitrary words
as the stronger assertion C_odd=0 at this key; the iid law only certifies a
positive even denominator. Any full-support finite word law gives the same
strict expected sign. It is not a result about missing corpus files.

This trap is **not** a permanent parity bank. Constant0, after any initial
flush, advances by the prime83-cycle C and visits all83 labels. Any fixed
clock residue modulo p=1..12 also visits all83 labels since gcd(83,p)=1.
A global block system invariant under a transitive prime cycle is trivial.
At the identity key the first possible odd-gap overlap is31 for A27 and25
for A30. Long-run primitivity and finite-horizon odd-gap balance are different.

The prime toy is N17, A2, c8, not N7/11 extrapolated to83. Odd gaps3..11
have shifts7,6,5,4,3 and no reader overlap; only gap2 has an even overlap,
with probability1/4. Over all 2^13 words of length13 its exact count vector
for gaps2..12 is (22528,0,0,0,0,0,0,0,0,0,0), Omega0. A3 supplements test
genuine noncommuting commutators; with A2 and P0=I they degenerate to identity.

## Covariance and settling of each frame rule

If E=sigma D, then EV=sigma DV for any common right action V. The complete
input context must agree before applying this equation, as in IP198.

FRAME_IDLE, FRAME_SUM and FRAME_PRODUCT clear their pending scalar/group
debt at the first shared0. After processing that symbol the pending registers
are identical, so a newly chosen sigma is fixed on the remaining continuation.
If that0 is the kth common symbol, s=k (one-based). If registers already
agree, s0 is sufficient. If a continuation never closes, the same transport
acts on both decks and their pre-close relation is fixed. No uniform finite
delimiter-wait bound follows from finite register size.

For SUM/PRODUCT a stronger lasso refutes every proposed uniform finite burn.
Take prefixes empty and 1^N at prime N=17 or83. At the selected legal support
key the decks are equal because C^N=I; pending debts differ (N mod3=2 for
SUM; P1^N=P1 for a transposition in PRODUCT). Append 1^W with W at least
burn+N, and W divisible by3 for SUM. After the claimed burn, the common
constant run observes all N labels and forces sigma=identity. A following0
commits two different debts, and a further 1^N must encounter a differing
label. This is a conflict after an arbitrarily delayed close, not a finite
search failure. FRAME_IDLE is already killed by a nonclosing11 double.

SUFFIX_SHUTTER: the previous-three register agrees after3 shared inputs, so
s<=3 across arbitrary prefix lengths, with no absolute clock premise.
DESCENT_SHUTTER: previous input agrees after1, s<=1. It is a sublaw of710
PAIR_CAGE, so its additional ALIAS_DROP earns no new empirical coverage.
CAGE_COMMUTATOR: the same previous-input argument gives s<=1. Its V is a
commutator in K, hence preserves R and is always an even permutation. C is
even at odd prime83, so every right update is even. This is a permutation-sign
restriction on complete maps, not numerical output-label parity. It cannot
be checked from the one permitted aggregate gap receipt.

FRAME_IDLE has no transport between closes. For nonzero input1, two successive
emissions are the same D[1] for every key, so it fails NO_DOUBLE_KILL. It still
has an injective statewise decoder; validity as a no-double channel is separate.

## Two-sided updates: what a small left group actually requires

For D_next=L_a D U_a and E_next=L_a E U_a, the exact full-deck relative label
permutation evolves as sigma_next=L_a sigma L_a^-1. A fixed full-deck relation
at every shared step holds iff sigma commutes with each encountered L_a.
For all continuations this is the centralizer of the generated left subgroup.
This iff is about full-deck relations; IP198's greatest output-compatible
bisimulation is the exact weaker condition when only reachable readers matter.
We do not replace that weaker condition by an unjustified necessity claim.

LEFT_CYCLIC has L_a(y)=y+a+1, so the left subgroup contains the whole83-cycle.
Its centralizer in S83 consists exactly of the83 translations: commuting with
y->y+1 forces sigma(y)=sigma(0)+y. Arbitrary deck-prefix relations do not
automatically lie there. LEFT_DIHEDRAL contains reflections0 and1, hence all
translations and a reflection. A commuting translation delta must satisfy
delta=-delta; odd prime83 makes delta0. Its full-group centralizer is trivial.
CONJUGATE_ONLY has the same cyclic conjugation of relative maps. No universal
finite-s output theorem is asserted from these equations; enumerated prime
output conflicts are reported separately. The following doubles decide all
three proposals independently of that open/conditional output question.

LEFT_CYCLIC: choose T=I and a legal D with D(0)=0, D(c)=N-1. On00 the second
emission is L_0(D(c))=0, equal to the first. LEFT_DIHEDRAL: choose D(0)=1,
D(c)=N-1. The second emission is -D(c)=1. Uniform S_N gives both partial
assignments positive mass1/(N(N-1)). CONJUGATE_ONLY: D=I is a positive-mass
key, stays I under every conjugation and repeats on00. These are legal-key
NO_DOUBLE_KILL witnesses at prime17 and native83, not invalid-key controls.

All three emit A distinct labels at a fixed state; they are physically
decodable despite failing the no-double requirement. With arbitrary D there
is no forced numerical parity or fixed gap residue. Their exact toy gap
vectors, rather than an invented flat natural spectrum, are reported. For
LEFT_DIHEDRAL the sign of a left reflection is (-1)^((N-1)/2), odd at83 and
even at17; this prime-size difference is stated and never extrapolated.

CENTRAL_TRANSLATIONS enforces the cyclic centralizer by restricting D to a
translation. Its two sides add to c regardless of input: q_next=q+c. This is
exactly an old cyclic wheel, with s0, an injective decoder and no doubles
because c+b-a is between12 and70 at FI30. It has the same native finite-gap
Omega0 formula above. ALIAS_DROP and THEORY_GAP_KILL both apply; no new bits.

## Two- and three-bank alternatives

TWO_BANK_INVOLUTION always transports X into Y and Y into X, so no adjacent
doubles and no equal labels at any odd gap for every key. It uses82 labels,
fixes a spare, and has a permanent two-phase bank signature. Its current-letter
right updates have s0. At the identity-tape support key, equality at even gaps
is exactly equality of input letters, probability1/A under iid input. This is
THEORY_GAP_KILL for the entire law, stronger than the cage witness-key kill.
The N17/A2 length13 census has O0,V147456,Omega0.

THREE_BANK_TURNSTILE emits from three disjoint A-site banks in cyclic order.
No doubles and s0 hold whenever 3A<=N: for differing phases use the fixed
three-bank rotation in the output map. Gaps not divisible by3 cannot return;
at divisible gaps the iid equality rate is1/A. The N17/A2 full census has
O57344,V32768,Omega7/11; at the nine native lengths its expected raw Omega is
1946/3838, not an odd-gap kill. But FI30 requires90 disjoint sites in83.
The required bilingual law therefore has no native constructor, and fails
INVALID_CHANNEL. EN27 fits81 sites; it is not silently substituted as a new
English-only arm after the bilingual rule was frozen. This packing proof is
not a refutation of overlapping banks or state-dependent readers.

## Other signatures and exact mask, report only

Every valid statewise reader has fork arity exactly A; deterministic execution
preserves any common source opening of the published lengths. Initial arbitrary
S_N naming destroys any assertion about arithmetic label parity or decimal/base5
digits, except the explicitly restricted scalar translation law. No supplied
aggregate receipt determines complete-map permutation signs. The three-bank
packing and two-bank residue constraints are genuine independent signatures.

The exact49-position mask is constructible at identity content tables: same
position and same input produce identical labels; unequal inputs produce unequal
labels. Use24 common tokens, pointwise-unequal balanced four-token forks,
4 common tokens, another such fork and13 common tokens. For cyclic left action,
equal four-token sums restore the left product. For reflections, equal alternating
sums do so; 0011 versus1100 has both properties. Arbitrary legal D can avoid
the eight unintended within-fork equalities, and explicit finite witnesses are
searched/verified as report-only construction fixtures. Conjugation identity D
and the phase banks give direct witnesses. Every witness is decoded and physically
re-encrypted independently. Double-killed programs may realize the mask, but do
not thereby become valid no-double channels. FI30 three-bank construction is
unavailable, not a reported zero. No mask probability under natural books is
estimated; no ciphertext-equivalent plaintext fitting or recovery gate occurs.

## Frozen eligibility consequence

The rules, spectra, witnesses and proof scopes above precede the menu decision.
Admit at most three ranked distinct laws only after all required mechanical
certificates and kills. The owner explicitly directs that an empty admissible
menu ends research as NO_ELIGIBLE_ARM and proceeds to Outputs. In that branch
there are no Stage3 constructors for selected arms, source groups, nulls, pilot,
power or main; their measured S2/E8/J/corner/E fields and intervals are
NOT_APPLICABLE, not zero. The recovery gate and all scoreboard weights remain
unchanged. No Eye key bits or whole-family exclusion are inferred.
