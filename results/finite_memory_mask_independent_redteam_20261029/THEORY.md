# Independent derivation from paired physical registers

Let L_j,R_j be aligned inputs, with equal k-symbol prehistories at j<=0.
At each tick append input and drop the oldest stored symbol. Induction on t
gives the updated physical register (a_(t-k+1),...,a_t). A fixed injective
label of the entire tuple makes two emissions equal if and only if every
corresponding stored symbol agrees. Put x_j=[L_j!=R_j] and x_j=0 at j<=0.
UPDATED inequality at t is OR(x_j: t-k+1<=j<=t); OLD inequality at t is
OR(x_j: t-k<=j<=t-1), clipped to positive input indices. This is an iff,
uniform over every fixed left string, every common prehistory, and every
legal choice of distinct right symbols at edited sites, for every A>=2.

Equivalently input edit j contributes [j,j+k-1] for UPDATED, [j+1,j+k] for OLD,
clipped to the observed horizon. The UNION, not parity or a sum, is exactly
the unequal-output set. At an equal output every contributing edit is zero;
at an unequal output at least one contributing edit is one. Remove variables
forbidden by equal outputs and by the fixed copied input prefix. If any
positive clause is empty, the output target is impossible. Conversely, when
every positive clause is nonempty, setting every allowed variable to one
satisfies every positive clause and creates no forbidden output. Thus a
checked empty clause is a complete impossibility certificate; no solver cap
or unexamined search tree is used as a proof.

Route B's DP processes each free variable in increasing input order. A state
records which positive clauses have already been satisfied but whose last
variable has not passed. Choosing one marks its incident clauses satisfied.
At a clause's last variable, reject if still unsatisfied and then forget it.
This state is sufficient because expired clauses can never change and future
clauses depend only on their as-yet-unseen variables and this satisfaction
bit. Induction on processed variables proves that all and only legal partial
assignments enter each state, with polynomial weight z^(edits so far).
Summing final path weights proves P(z). Forward and backward polynomial
products across each one-edge give that variable's incidence polynomial.
The independent checker instead carries every incidence moment forward.

For route A, dilating the input bitset by shifts0..k-1, offset by zero/one
tick for UPDATED/OLD, computes exactly that union. Enumerating integer masks
0 through2^25-1 is a bijection with all25-bit assignments. Every candidate
is either explicitly tested or belongs to an analytic empty-clause case;
the two accounting numbers sum to2^25 in every cell. Ordered accepted-mask
files plus full proof graphs permit a complete set comparison, not merely
agreement on selected witnesses or totals.

Decode each injective label to its tuple and check the common initial state
and every overlap. UPDATED input t is the final coordinate of output t.
OLD input t<N is the final coordinate of output t+1. OLD input N is invisible
in the N emissions: its final tuple or one extra OLD emission (flush) is
required. A flush emits the state before appending any declared flush input.
If both final tuple and flush are supplied they must agree. N0 decodes empty
without a flush. Decodability of the emitted sequence does not imply that
append/drop is a reversible state transition. A false but overlap-consistent
OLD final symbol may specify another valid input; it cannot be rejected just
because it differs from a hidden original.

For any fixed left input and any edit mask of weight e, each edited right
symbol has exactly A-1 alternatives independently, and agreeing symbols are
fixed. Hence right-string multiplicity is (A-1)^e and the total is P(A-1).
This combinatorial assertion assumes no probability model. Uniform conditional
right letters after the copied prefix give denominator A^25. Uniform binary
edit masks instead give denominator2^25. Bernoulli(q) independent edit bits
give sum c_e q^e(1-q)^(25-e); alternative-symbol selection must be declared
if a full distribution over strings is wanted. None is a language model.

The fixed24 INPUT agreements force OLD output25 to agree: it sees inputs
through24 only. This does not make OLD-state machines intrinsically unable
to produce this OUTPUT mask: moving the first input edit to24, or shifting
the output window, changes the premise. For UPDATED k>=5, output25 forces
x25=1, but the equal output29 still contains x25. These direct contradictions
apply also to the k7/8 extension. Empty languages have no defined extrema or
forced/optional edit sets; vacuous universal statements are not tabulated.

This theorem specifically uses injectivity of the whole INPUT tuple emission.
A noninjective emission can hide unequal registers; an output-storing FIFO
is a different state model. No theorem for either is established here.
For persistent decks and common right actions, Delta_next=U_a^-1 Delta U_a:
conjugation cannot merge a nonidentity full-deck discrepancy. It can still
admit equal outputs along a finite transported reader path (R3). Step213's
Q4 FIFO stores four emitted faces, so four unequal outputs prevent full Q4
state equality at the specified re-entry boundaries (R2). That specific
boundary argument is compatible with both finite R3 returns and this
input-register construction; it is no universal output-mask obstruction.
