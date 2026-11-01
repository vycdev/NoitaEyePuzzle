# Pre-outcome proofs and paid interfaces

## S1 unbounded pushdown encoder

For integers A>=3,N>=2A+1, legal source letters are0..A-1. State is coordinate
p in Z_N and finite binary stack S, reset(0,epsilon). Top t is0 for empty.
The output coordinate p'=p+1+a+A*t has nonzero increment in1..2A<N.
Thus every output differs from the immediately previous coordinate, including
the reset, for EVERY source, stack and finite stopping point. Within a known
state the A increments are distinct. Inverse computes the unique modular
delta in0..N-1, subtracts1+A*t, checks0<=a<A, performs the source-dependent
push/pop/no-op and continues. Induction proves inverse and exact replay for
every finite body, including epsilon and arbitrary empty pops. Any global
bijection on output labels transports outputs AND reset; no modular arithmetic
on renamed numerical labels is implied. B1 drops all but the top after pushes
and has the same local inverse and no-double proof.

Copy contract: identical full state and identical source block give identical
wire block and final state, by induction. Shared resets and common source
prefixes therefore copy exactly. A shared block after unequal stacks has NO
unconditional equality or global relabelling guarantee. Neither unchanged
previous coordinates nor matching last few letters identifies the stack.

The FULL input/output function cannot be implemented by ANY finite-state
deterministic transducer from this reset. Fix depth m. Each of the2^m binary
push words reaches its distinct length-m stack; the previous output has only
N possibilities. Partition by p. Within any one p class, different stacks
are distinguishable by common pop continuation2^m: at the first different
exposed top, preceding outputs have remained equal and increments differ by A,
which is nonzero modN. Hence the m-prefixes have at least2^m/N distinct future
wire residuals. This diverges with m. A finite-state transducer has at most its
fixed finite number of residuals, contradiction. No statistical or tiny-domain
success is used in this all-source proof. B1 has at most3N states (empty,0,1).

The implementation needs O(m) bits at maximum depth m, with push/pop O(1)
amortized operations using a resizable array; in bit-cost models copying a
large integer is not O(1). B is deliberately a different integer representation,
not a claim of constant bit complexity. The key description is the fixed law,
N,A and naming. The literal two-name menu needs1bit; arbitrary naming would
cost log2(N!) bits, supplied once, and arbitrary source naming log2(A!) more.
State needs ceil(log2N)+stack depth/data; external body length/reset paid.
No output after the last source, no zero-cost delimiter, no bound on stack
memory, and no compression or finite-key security claim. The native83 cells
are legal because2*30<83. N<2A+1 is outside this construction, not excluded
for other encoders. A0/A1/A2 are outside the push/pop alphabet, not universal
impossibility claims. No natural-source or full83-occupancy guarantee follows.

## S2 local involutions need an invariant state path

Let finite source alphabet X, state set Q, known reset q0, local permutation
pi_q:X->X an involution, and update d(q,a). Define T by emitting pi_q(a), then
q<-d(q,a). If d(q,a)=d(q,pi_q(a)) for every reachable q,a, two applications
of T stay in the same state after every position: with states equal, the second
input is pi_q(a), its output is pi_q^2(a)=a, and the next states agree by the
invariance hypothesis. Induction proves T^2=id on ALL finite strings, including
epsilon and every finite stopping point. This is sufficient, not necessary
when different internal states have identical future behavior.

Here Q={0,1}; pi_0=id and pi_1 swaps0,1, fixing every a>=2. GOOD updates
d(q,a)=q xor[a>=2]. Since the swapped letters have the same fixed predicate,
invariance holds for every q,a. BAD updates d(q,a)=[a=1]. Its local maps are
still involutions, but T(100)=110 and T(110)=101, so T^2(100)!=100. This exact
counterexample refutes the proposed universal implication 'local involutions
alone imply stream reciprocity'. It does NOT refute source-dependent updates
generally, inverse-paired deck actions, reciprocal stochastic laws or ciphers.

Both GOOD/BAD still have a supplied streaming inverse: at each step apply the
same involution to the incoming transformed letter and update using the recovered
source. Local inversion plus state reconstruction proves it. A single routine
used in both directions is justified for GOOD; BAD requires its distinct inverse.

The physical carrier for b in0..A-1 emits p'=p+1+b modN, with p0 at reset.
For N>A this has no doubles and a unique supplied-state delta inverse. It has
one output per source, immediate causal operation, finite-state memory and no
trailer. All finite arbitrary sources are legal. Composing this carrier with
either source transducer gives an invertible no-double encoder. Reciprocity
is a statement about T, not the complete wire map: source and wire alphabets
differ. Returning the normalized source image to the carrier is an explicit
second physical construction and is charged. No changing-mask experiment or
new no-repeat primitive is claimed. Copying from identical full state/shared
reset prefix follows determinism; arbitrary copied passages need matching q,p.

The law description has one bit selecting GOOD/BAD, one state bit and the
previous output coordinate. Supplied native naming/menu/source alphabet/reset/
length and framing have the same charges as S1. No key fitting, source prior,
language, chosen-ciphertext security, traffic population or passive-family
discrimination follows. The theorem's positive scope is invariant-update local
involutions; its negative scope is the exact stronger implication above.
