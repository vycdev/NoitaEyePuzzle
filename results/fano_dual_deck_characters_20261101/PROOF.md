# Paper, before physical outcomes

Start 2026-11-01T22:27:15Z (first UTC tool reading; earlier tool entry is
conservatively included in the fixed preparation allowance). Step861, lane2,
new1073/858-PC1. Paper deadline23:12:15Z; science cutoff00:57:15Z November2;
hard end01:27:15Z. UTC elapsed is charged awake on the supplied never-sleeping Mac.

## Conventions and source law

All vectors are **columns**, encoded x0+2*x1+4*x2. Site q<7 means vector q+1.
Matrix codes are the three encoded columns, packed in successive three-bit
fields. Arithmetic is over F2. AB means A after B. S has columns (2,4,3),
T has columns (1,3,4), hence ST has columns (2,6,3). U_a is the point
permutation for M_a or its contragredient, disjoint union C76, where
C76(7+j)=7+(j+1 mod76). M_1=ST; every other source has M_a=S.
Normal y identifies the plane {x:y^T x=0}; its action is M^-T y.
The contragredient is a homomorphism: (AB)^-T=A^-T B^-T.

R=(r0,...,r[A-1]), r0=site0, r_a=7+2(a-1). A is27 or30.
Readers are distinct. D is a supplied permutation from sites to physical labels.
Emit D(r_a), then D <- D composed U_a, one label per source character.
Bodies are externally framed and reset to the same supplied D. A supplied
inverse looks up the emitted label in **current D(R)**, uniquely decodes a,
then performs the same update. It is exact for every source word by induction.

No doubles: an adjacent pair a,b repeats iff U_a(r_b)=r_a.
For b>=1 its clock image is odd relative to7, whereas all clock readers are
even. For b=0 its image remains in the seven-site block. If a>=1 it cannot
equal r_a. If a=0, S(e0)=e1 and S^-T(e0)=(1,1,0), neither e0.
This proves U_a(R) excludes r_a, for **all** a, all words and all supplied D.
It also covers a=1,b=0 because a>=1 has a clock reader.

Equal source prefixes, common key/reset and framing give equal ciphertext
headers by determinism. For arbitrary decks E,D and a common word, put
sigma=E D^-1 on labels. Then E U=sigma(D U), so all common-word outputs
and complete decks are related by the same sigma. This pays for supplied
decks, common actions, reader alignment, resets and external body boundaries;
it supplies no claim about naturally occurring common words or isomorph rates.

## Entire character, without a site intertwiner

For any invertible M,
M^-T-I = -M^-T(M^T-I). Thus rank(M^-T-I)=rank(M-I).
There are 2^(3-rank(M-I))-1 fixed nonzero vectors in either action.
For every source word w of length n (including epsilon), its full character
is this number for M_w=M[a0]...M[a[n-1]], plus76 iff76 divides n.
The order of products is essential for the right deck action; the formula
does not average over words. Equality holds for every source word, every A,
and every simultaneous change of names.

S has characteristic polynomial z^3+z+1, an irreducible cubic over F2;
its nonidentity roots have order7. In both representations every nonzero
vector therefore lies in one seven-cycle. A finite BFS certificate, at most
168 nodes and336 directed generator edges, must establish that S and ST
generate all168 invertible binary3x3 matrices. This is a finite obligation,
not an assumed certificate. All512 matrices are classified by exact rank.

Once that certificate passes, the stabilizer of e0 in GL(3,2) fixes no
nonzero covector. Indeed the shears x0+=x1 and x0+=x2 force an invariant
covector's first entry to0; the full invertible action on (x1,x2) forces
the remaining entries to0. An intertwiner would send e0 to a nonzero
covector fixed by this stabilizer, a contradiction. Independently exhaust
all7!=5040 bijections, two generators, seven sites (at most70560 checks).
The full83-site generator orbits are exactly the seven-site orbit and the
76-site orbit: already S acts transitively on each. A global intertwiner
must preserve orbit cardinalities and restrict to a forbidden seven-site
intertwiner. No83! search or heuristic is involved.

Coverage is a source certificate, not an ergodic/random-source assertion.
The seven emissions of0^7 visit the seven-site S orbit of e0. The76
emissions of1^76 visit every clock site from r1=7, once each. Separate
resets do not affect their joint union. Both representations and both A
therefore have full83 coverage **jointly**, not in either word separately.

## Frozen physical mutant equations (both names)

Let d(q)=q or rho(q)=(q^3+7) mod83. rho is bijective because gcd(3,82)=1.
For any actual actions V, event t has coordinate
z_t=V[a0]...V[a[t-1]](r[a[t]]) and physical label d(z_t).
The supplied original replay instead uses U in this same ordered equation.
Do not add to physical labels to implement coordinate updates.

M1: V_point=U_point; V_plane has point matrices M throughout, clock+1.
It preserves characters and clock coverage but destroys the intended plane
law. On0^7, event1 (zero-based) plane actual z=site1, expected z=site2;
labels are1 versus2 under identity,8 versus15 under rho. The original
inverse bank has no match for that actual label at event1. Point paths,
plane epsilon, and plane one-letter fixtures stay unchanged. Full reports
must derive actual intertwiners (identity exists), not merely flip a verdict.

M2: V uses the original seven-site action and clock+2 in BOTH representations.
For1^76 at event t, actual z=7+(2t mod76), expected z=7+(t mod76).
At t=1 these are9 versus8, labels9 versus8 or72 versus21 under rho.
Original current clock banks have opposite parity, so the original inverse
fails at event1. Epsilon,0,1 and0^7 paths remain unchanged; the clock orbit
has size38 and joint fixed-fixture coverage is45, not83. The actual clock
character contributes76 iff38 divides n. At n=38 it violates the specified
law, even though the two mutant representations retain equal characters.

## Limits and overlap

IM25-FL used Fano incidence packets as local disturbance geometry; it did not
construct inequivalent entire group characters. Step371's ordered relative
functional already proves that one cycle type misses actual read orientation;
this study asks equality of the **entire word** character in two menus.
DECK_DISCREPANCY and198 supply the right-action covariance antecedents;
496's single observable-register prime obstruction does not apply to an83!
deck state with a reducible7+76 action.858 is catalogue-only partial2/12;
this is one new controlled screen, never a completed marathon or cadence renewal.

Equal characters do not imply equal ciphertext laws, ordered/multitime
observations or language likelihoods. An ordered observation must retain
the identification of the SAME sites/readers across generators, e.g. the
joint generator tables up to one common conjugacy (or equivalent anchored
transition queries). Such a follow-up is not run. Flatness, natural-source
isomorph frequency, mod101 and unknown-key recovery remain unpaid.
