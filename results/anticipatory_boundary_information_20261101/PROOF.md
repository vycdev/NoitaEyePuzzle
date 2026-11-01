# Step840: fixed interface and pre-outcome proofs

Written before any step840 synthetic transduction. Step835 and837's written
conclusions are known. Same author, shared definitions and schema; no human
independence or blinding. This is the third direct EOF step, not a new family.

## Interface and quantifiers

For each fixed publicly known length L the source domain is supplied in advance.
A deterministic machine receives a source-dependent advice index j selecting ONE
initial permutation G:slots->labels, then source letters left to right. It must
emit one label immediately at each input, after G<-G U_a^-1 and reading G(a).
D0, source naming, actions, reader, length, EOF/reset and orientation are fixed
once, not advice. No other advice-dependent state, transition table, future input,
buffering or delayed emission is available. The changing deck and input position
are the complete operative state. ANY compatible deck is permitted. An advice
index has K states; a fixed-width binary description costs ceil(log2 K) bits.
Different known lengths have different codebooks: they are not pooled, and the
advice-state counter is not free. This is a per-body boundary cost, not a key.

Composition is (D U)(s)=D(U(s)). R=0..A-1, h=floor(N/2), C(s)=s+h mod N,
T0=I, Ta=(a,(a+1)mod A) for a>0, Ua=C Ta. B emits D(a), then D<-D Ua.
E(u)=reverse(B(reverse(u))) starts at the SAME fixed D0 at EOF.
Let Q_L=D0, Q_i=Q_(i+1) U_(u_i). Then E_i=Q_(i+1)(u_i).
Gcanonical(u)=Q_0. Its support over sources is a constructive state set only.

## Exact compatibility and cover theorem

Put P_i=U_(u_0)^-1 ... U_(u_i)^-1 and q_i=P_i(u_i).
An arbitrary initial G implements E(u) iff G(q_i)=E_i for EVERY i. Necessity
and sufficiency follow by induction on the fixed PRE updates, independently of
any canonical construction. Thus f_u:q_i->E_i is an exact partial bijection:
canonical Q0 supplies a witness. If r_u distinct slots are queried, the compatible
set K(u) has exactly (N-r_u)! decks. Repeated constraints are retained in traces;
a conflicting partial map would have ZERO completions, not a factorial value.

For a source domain S, advice optimum tau(S)=min{|H|:H subset Sym(N),
H intersects K(u) for all u in S}. This is a set-cover optimum, distinct from
canonical support and from any individual |K(u)|. For a set of sources J,
intersection K(u) is nonempty iff the UNION of their f_u is a partial bijection.
Necessity is immediate. Sufficiency extends that union by any bijection between
unused slots and unused labels, giving (N-|union f|)! completions. Failure of
partial-bijection status is witnessed by TWO source constraints (same slot,
different labels, or distinct slots, same label). Therefore pairwise compatibility
is sufficient for joint compatibility. The incompatibility graph has an edge
exactly when two f's conflict; tau equals its chromatic number. Each deck's
sources are independent; each independent color class extends to one deck.
This is a general finite-interface characterization, not a claim that counting
canonical states yields a lower bound. Any incompatibility clique yields a valid
lower bound; fractional cover dual weights satisfying sum_{u:G in K(u)}w_u<=1
for every G yield tau>=sum w_u. We do not claim an uncomputed native chromatic
number or solve a native permutation/group enumeration.

The finite DP covers source masks using all120 physical decks. A separate lower
certificate lists EVERY restricted-growth partition into at most tau-1 classes,
with an explicit incompatible pair in one class. The consumer exhaustively
regenerates that partition domain and checks each witness from symbolic slot
constraints, without a second optimizing algorithm. A supplied cover plus this
certificate proves the exact optimum. The zero-advice-states case cannot cover
a nonempty source domain, including the domain containing only epsilon.

## Common-prefix fooling theorem, and arbitrary causal machines

If m same-length sources share input prefix p through position i, and their
required output at i takes m different labels, one advice state cannot serve
two: fixed initialization and identical input histories give identical states
and next output. At least m advice states, hence ceil(log2 m) worst-case bits,
are required. The statement remains true for ANY deterministic causal advice
machine with arbitrary internal memory and arbitrary fixed transitions, PROVIDED
output at i is due when input i arrives and initialization depends on the source
only through the charged advice state. Earlier output disagreement also suffices.
More generally make the temporal conflict graph: two sources are adjacent iff
required output prefixes disagree by their longest common input prefix. For
unrestricted deterministic causal machines, minimum advice states equals that
graph's chromatic number: necessity is the identical-history argument; sufficiency
uses one deterministic prefix trie for each independent class. This theorem does
not grant free source-dependent transition tables. The deck-compatibility graph
can be stronger and does not automatically apply to that unrestricted model.
If arbitrary output buffering is allowed, zero source-dependent advice suffices:
store input and compute E at EOF. No positive general advice/latency/memory lower
bound is asserted for that different interface.

## Literal prospectively bounded witnesses and bounds

For binary N5 and N7, family {00,01} has E first labels h,h+1; both share first
input0. At least2 advice states (1bit) are required at L2. For native83 and
A27 or30, family {20,21,22} has E first labels h+2,h+1,h+3, respectively;
at least3 states (2bits). Appending the SAME 0^(L-2) to these families, for ANY
fixed L>=2, left-composes all three labels by the same permutation, preserving
distinctness. This is a proof for every such L, while the literal supplemental
catalogue evaluates ONLY length2. Supplemental N7 has2sources; each native cell
has3; maximum family size3 and total8sources/16letters. No native search, group
closure, all-deck enumeration or length expansion is permitted.

At every length, at most N! canonical decks suffice, hence upper bits7(N5),
13(N7),414(N83). A smaller finite domain also has upper tau<=|S|. Native lower
2bits and upper414bits are interface bounds, not actual cipher-key information.
Length0 and1 need only ONE deck: epsilon imposes no constraints; for L1 choose
G=D0 C. Since C^-1(R) is outside R, Ta fixes C^-1(a), so PRE emits D0(a).
This gives exact zero-bit exceptions, despite potentially distinct canonicals.
No native expected cost is claimed. For tiny expected cost ONLY, declare each
fixed-length binary source uniformly distributed. The frozen optimal cover's
first listed compatible deck assigns each source an index. Report Shannon H of
that index and its exact binary Huffman expected length, along with fixed-width
worst-case ceil(log2 tau). H is a code lower bound for THAT chosen assignment,
not a proof of minimum expected cost over all covers. One-state code is empty.

## New N5 no-doubles and inverse

For N5,A2,h2, C(R)={2,3} disjoint R={0,1}; every Ta preserves R. Successive B
outputs query a in R and Ua(b) in C(R), so injectivity makes them unequal.
Reversal preserves adjacency, proving E no-doubles for every source and D0.
For B, locate a=D^-1(y), require a in R, then update D Ua; induction gives
unique inverse and exact reencryption. Reverse wire, apply that inverse, reverse
source for E. Empty wire maps to empty source. The same proof applies N7/83.
An arbitrary compatible forward deck is not a new fixed EOF key: its queried
values must satisfy the complete source-dependent constraints above.

## Legal noncanonical companion, on paper before freeze

N5 source0 has q=C^-1(0)=3, E0=0, canonical G=C=[2,3,4,0,1]. Swap its values
at unused slots0,1 to obtain [3,2,4,0,1]. It still emits0 at PRE and is a legal
noncanonical companion. The route generalizes only by swapping two actually
unused queried slots; length<=3 leaves at least2 in N5. Empty sources permit
all120 decks. Legal slot/label conjugacy transforms readers, actions, D0 and
all decks consistently; it is not an unchanged-rule naming fault.

Reset/framing/naming are fixed globally. Whole-body reversal remains the837
alias; no natural-source, Eye likelihood, label recovery, key bits, passive
identifiability, new family, recovery gate or optimal latency/memory claim follows.
