# Independent derivation, step837

Written before any step837 transduction. Known step835 conclusions and literal
recipes were disclosed; no blinding is claimed. No historical executable science
or bulk is used. Composition acts on the right: (D U)(s)=D(U(s)).

Let R={0,...,A-1}, h=floor(N/2), C(s)=s+h mod N. T_0 is identity;
T_a exchanges a and (a+1) mod A for a>0. U_a=C T_a. D is a bijection
from N slots to N labels. B emits D(a), then replaces D by D U_a.
The allowed cells are (7,2),(11,3),(83,27),(83,30), with any initial D0.
E(w)=reverse(B(reverse(w))) uses the SAME fixed D0 at each body's EOF.

## No doubles and exact inverse

T_a preserves R. In every permitted cell C(R) is disjoint from R
(h>=A, h+A<=N). Consecutive B labels are D(a),D(U_a(b)); the slots
are disjoint and D injective, so they differ for every a,b and every history.
Reversing the wire preserves adjacency, proving E's claim. Empty and singleton
inputs are included. Given a B output y, locate a=D^-1(y), require a in R,
then apply the known update. Induction recovers the unique source or rejects
an illegal wire. E's inverse reverses the wire, applies this B inverse and
reverses the result. Re-encryption is exact by the same induction.

## Copied intervals, at EMITTED indices

For B define Q_0=D0, Q_(i+1)=Q_i U_(w_i); output y_i=Q_i(w_i).
For E define Q_L=D0, Q_i=Q_(i+1) U_(w_i); output y_i=Q_(i+1)(w_i).
For equal blocks x[i:i+k]=z[j:j+k], B's map is
lambda=Qz_j (Qx_i)^-1. Its common within-block action products imply
lambda(yx_(i+r))=yz_(j+r) for EACH 0<=r<k. For E use
lambda=Qz_(j+k) (Qx_(i+k))^-1: products from the block's right end
are common, again at forward emitted positions i+r,j+r. Thus one complete
N-label permutation carries the entire block, and preserves its full equality
partition, under arbitrary surroundings/offsets. For k=0 the statement is
vacuous but both boundary decks and the empty record remain. This is a map
per occurrence pair, not a globally fitted naming nor universal literal copy.

## Literal boundary and causal contracts

Common B openings and common E endings start from identical reset decks and
are literally equal. For any common block, literal equality holds iff lambda
fixes every emitted label in that block; this gives the conditional E-opening
and B-ending contract. For any k, equal trailing E labels iff equal trailing
source symbols (same reset/key), by the inverse induction; the B prefix mirror
also holds. A copied equality partition does not imply literal equality.

With identity naming and same length/EOF, E(00)=[h,0], while
E(0,A-1)=[h+A-1,A-1] (the shift has no wrap here). Hence the first
output depends on a later source symbol in every allowed cell. In particular
N7/A2 gives [3,0] versus [4,1]; B gives [0,3] versus [0,4]. A deterministic
fixed-key/reset strictly forward-causal machine, even supplied length2, must
give the same first output on those two bodies. It cannot implement this E.

## Exact forward representation and explicit costs

Initialize G0=D0 U_(w_(L-1)) ... U_(w_0)=Q_0. Moving left to right,
PRE-update G<-G U_(w_i)^-1 and emit G(w_i). Cancellation leaves
G=Q_(i+1), so the emitted output is exactly E_i, including L=0.
U_a^-1=T_a C^-1. This initial deck depends on the ENTIRE source and must
be supplied with a consistency obligation or computed anticipatorily. Replacing
it by fixed D0 is a physical fault, not a free equivalent fixed reset.

The boundary has at most N! values: ceil(log2(N!)) bits is an upper bound,
not a lower bound or actual key-bit inference. Global naming/initial D0 has
the same N! freedom, counted ONCE as a key, independently of a conditional
per-body boundary description. R, C, T and source naming are specified formulas;
an arbitrary action table would cost A permutation descriptions and is NOT
silently supplied. Identity/reversal label names are two whole-rule menu choices
(at most one bit); all decks, wires and inverses must transform together.
Orientation, exact EOF/length and reset convention are external framing costs;
no virtual boundary is emitted as a wire symbol. A straightforward sequential
implementation buffers L ceil(log2 A) source bits and L ceil(log2 N) output bits,
plus a deck/counters, and delays forward output until EOF. These are constructive
upper bounds, not optimal memory/latency theorems. Whole-body reversal conjugates
E to B; no new cipher-family coverage follows. No natural-text, likelihood,
flatness, mod101, actual recovered bits or recovery-gate claim follows.
