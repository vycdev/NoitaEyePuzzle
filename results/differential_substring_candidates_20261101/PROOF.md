# Exact supplied-interface DIFF substring decoder — paper before outcomes

Interface: integers N>A>=2; a supplied bijection rho from Z_N to wire labels;
external block boundaries and the ENTIRE n-label block y; observed predecessor
coordinate p0; a complete finite DFA (Q,delta), supplied entering relation
I subset Z_A x Q and terminal set F subset Q. Missing DFA edges are represented
by an explicit absorbing nonaccepting dead state. Physical source state is s;
on source a, b=(a-s) mod A, p'=(p+1+b) mod N, output rho(p'), then s'=a.
All key/names, predecessor access, framing, register A, DFA, I and F are costs.
Unknown p0 or unknown I is a strictly stronger problem, not solved here.

Invert rho on every observed label, obtaining p1,...,pn. A label outside rho's
range is impossible. Compute d_t=(p_t-p_(t-1)-1) mod N. Reject the entire block
if any d_t>=A: reducing an invalid carrier digit modulo A is unsound. Otherwise
write b_t=d_t, c_t=sum_(j<=t)b_j mod A. For each (s,q) in I, construct
w_s[t]=(s+c_t) mod A, and follow q_t=delta(q_(t-1),w_s[t]) from q0=q.
Retain this path exactly when q_n is in F. Output a dictionary whose keys are
DISTINCT retained words and whose values are ALL compatible entering pairs,
with their full grammar paths and terminal physical states available as witnesses.
This finite algorithm uses O(n|I|) transitions, O(n|I|) explicit-output space,
O(|I|) working register space besides the supplied DFA/key and stored input.
|I|<=A|Q|; reset-grammar blocks may use I=Z_A x {START}, but the physical
register is still unknown. A DFA reset is an explicitly supplied interface fact.

Correctness by induction: every lawful physical event forces b_t uniquely
because N>A and the allowed increments are exactly 1,...,A. From entering s,
the inverse recurrence s_t=s_(t-1)+b_t mod A gives s_t=s+c_t and a_t=s_t.
Thus no other source is possible. Conversely every constructed word physically
replays the entire wire from (s,p0); the DFA induction is exact, so acceptance
is equivalent to (s,q) in I and q_n in F. Hence the dictionary is sound,
complete and has exactly the stated compatibility multiplicities. Invalid
increments give no candidates, independently of grammar. A nonempty block has
an injective s->word map, since its first letter differs for different s.

For epsilon, no digit is tested, no register changes and q_n=q. All pairs
(s,q) in I with q in F are compatible with the SAME empty source word. Thus
there is exactly one distinct source iff at least one such pair exists, zero
otherwise, regardless of initial-state multiplicity. This includes empty I/F.
For n>0 define S={s: exists q with (s,q) in I and delta*(q,w_s) in F}.
The exact singleton criterion is: all carrier digits valid and |S|=1.
For n=0 replace |S|=1 by existence of a qualifying pair. Zero and multiple
distinct-source cases are therefore decided exactly, without a likelihood.

An ambiguity certificate is two retained paths (s,q),(r,u), full words w_s,w_r,
full DFA state paths, and physical replays equal to the ENTIRE supplied wire,
with w_s != w_r. A checker verifies entry membership, all transitions, endpoint
membership, all physical equations and distinctness. This is impossible for
epsilon even if entering states remain ambiguous. For n>0 it exists iff at least
two s values survive. Source-state identifiability and source uniqueness differ.

Translation symmetry: replacing s and every source letter a by s+k,a+k mod A
preserves every b, p and output. If the supplied entry/grammar/end constraint
admits both a path and its k-translated word for nonzero k, those sources remain
indistinguishable. A language invariant under k cannot, by itself, eliminate
that corresponding surviving ambiguity; an asymmetric I can eliminate an
offset, so the entry qualifier is essential. FREE and NOEQUAL are invariant
under every alphabet translation, but NOEQUAL can reject the entire block.
STARTZERO accepts epsilon and nonempty words whose first symbol is zero. At
unknown s and grammar reset, every legal nonempty wire has exactly one accepted
offset s=-b1 mod A. NOZERO (no symbol zero) can also reduce offsets, including
to zero; neither every regular grammar nor every non-invariant grammar removes
ambiguity for every wire. No synchronization theorem is claimed.

Interior windows: a supplied reset prefix can yield a lawful entering relation
by carrying BOTH physical s and grammar q through its own exact candidates;
the suffix must use the resulting relation and observed boundary p. Resetting
either component in that suffix would solve a different problem. A reset
grammar at an externally framed block and a supplied nonreset relation are both
supported by the same proof; a few fixtures do not establish an Eye interface.

Nearest work checked: Marathon48/852 S2 and PROOFS establish reset-prefix
invertibility versus the all-window obstruction; M43 S2 distinguishes universal
and grammar-relative residual observability. Focused IDEAS/map searches covered
852/DIFF and M43 residual/source-language exceptions. This consumer supplies an
exact finite candidate set under an explicit source constraint, not another
all-window proof, error correction, EOF, segmentation, synchronization, source
census, program equivalence or unknown-key recovery. No source constraint is
proposed for the Eye. Unique candidates per supplied window do not provide an
unknown-key decoder. Owner 98% plus proven-equivalence gate remains unused.
