# Frozen definitions and proof, step794

The frame is a finite set V={0,...,N−1}, a permutation S of V, an ordered
distinct read bank r=(r₀,...,rₐ₋₁), and a disjoint partition F,Nregion of V.
TC109 places R=set(r) inside F; on the retained full-size frames |F|=41,
|Nregion|=42, and A=27 or30. S need not preserve regions and need not have a
single cycle. Allowed supports WF⊆F, WN⊆Nregion are shared across letters;
W=WF∪WN. Each letter gets its OWN tape, not one common tape for all letters.

Actual source: machine740 delegates K0 to its vendored encoders.cjs; the K0
adapter copies RA12's actions and eight-pair tapes without modifying them.
The vendored core.cjs RA12 starts T=id, makes exactly eight sequential exchanges
of T[x],T[y], and sets U[p]=S[T[p]]. It rejects iff some p∈R has U[p]=rₐ.
The original RA12 draws x numerically from83 sites; 788's restricted adapter
draws x from the orbit-ordered W list and restricts the y pools to WF/WN.
These indexing conventions matter to the seeded generator, even at full W.

An x draw selects its own side with probability branch 1−c and the opposite
side with c=.015673386; y is drawn from that selected pool after removing x.
Both branches have positive support. Thus EVERY ordered pair of DISTINCT
sites in W is a valid positive-support local move, and no self-swap is admitted.
An empty y pool is not a legal permutation outcome: JavaScript can produce
undefined entries, which is not a new padding move. For the restricted
generator to be defined as a permutation on EVERY draw, both |WF| and |WN|
must be at least2. All prescribed historical supports satisfy this condition.
Degenerate supports are still examined as a language of valid tapes, with
total_generator_defined=false. The N=0/empty-read case is explicitly vacuous.

Each letter has at most100000 actual proposals. The increment to100001 throws
before another proposal, so a cap records100000 rejections, not a proof.

## Reachability and the fixed-preimage obstruction

For a fixed letter a, write t=S⁻¹(rₐ). Since U=S∘T, the accepted-action
predicate is exactly T⁻¹(t)∉R. It uses an inverse; S(rₐ) is not interchangeable
with t. If t∈R\W, every allowed T fixes t. Then U[t]=S[t]=rₐ, so rejection
is forced for every legal tape. This independently rederives788's obstruction.

For |W|≥2, a permutation supported on W can be made in exactly eight legal
steps iff its transposition distance d=|W|−number_of_cycles(T restricted to W)
is even and at most8. Necessity follows because each non-self transposition
changes parity and changes cycle count by one. For sufficiency, split every
cycle into its d transpositions and append (8−d)/2 copies of any legal pair
twice; these are genuine two-step identities. A no-op self-swap is not padding.
For |W|<2 there is no length-eight legal tape at all.

Consequently the following is NECESSARY AND SUFFICIENT for one letter in the
positive-support proposal LANGUAGE:

* |W|≥2; and
* either t∉R; or t∈W, W\R is nonempty, and |W|≥3.

If t∉R, eight repetitions of any one distinct-site pair give T=id, accepted.
Otherwise choose q∈W\R and z∈W\{t,q}. Use (t,q),(t,z), followed by three
copies of the two-step identity (t,q),(t,q). The resulting even permutation
has T[q]=t, hence T⁻¹(t)=q∉R. This explicitly supplies exactly eight legal
steps. The third site may be another read site. Cycles of S do not restrict
which supported sites may be paired; the branch graph is complete on W.

Absolute smallest failure of “all mandatory preimages are supported” is N=1,
S=id, R=W={0}: the pair language is empty. The smallest nondegenerate escape
counterexample is N=2, S=id, R={0}, W={0,1}; its only transposition repeated
eight times is identity. A supported escape exists, but even parity forbids
moving t. If a supported read preimage has no supported escape, bijectivity
also makes acceptance impossible. These are additional reachability conditions,
not failures of the fixed-preimage proof.

Let P=R∩S⁻¹(R)={p∈R:S[p]∈R}. With separate tapes on a shared W, every letter
is feasible iff |W|≥2 and either P is empty, or P⊆W, W\R≠∅ and |W|≥3.
This follows by applying the one-letter result separately to each target rₐ.
It does NOT assert one T works for all letters. In the actual well-defined
two-side domain, WN contains at least2 non-read sites and |W|≥4, so the entire
proposal-language condition simplifies to P⊆WF. Here788's obstruction IS
sufficient for the absence of a structural tape-language obstruction.

## Minimum supports and orbit order

For the total well-defined generator, |F|,|Nregion|≥2, R⊆F, arbitrary support
sets have exact componentwise proposal-language minima

    |WF|min=max(2,|P|),  |WN|min=2.

The lower bound follows from P⊆WF and the nonempty-pool requirement. The
upper bound is constructive: take P plus enough F sites to reach2 and any two
Nregion sites, then use the preceding tapes for every letter. These minima
say nothing about an unchanged seeded run finishing before its cap.

If WF/WN must be prefixes of788's fixed orbit-filtered order, define ρF(p)
as p's one-based rank in the F-filtered order. Then the exact minima in this
same proposal-language/well-defined domain are

    |WF|min=max({2}∪{ρF(p):p∈P}),  |WN|min=2.

The order walks S's cycle containing read[0] first, then the as-yet-unseen
cycles by increasing numeric root, filtering into each side afterwards. Any
mandatory p on a later cycle forces the prefix to include all preceding
F sites. This is an ORDER/SPAN cost, not a requirement to span an entire
83-cycle or an extra constraint on the legal swap graph. The construction
uses any third supported site, even in another S cycle. Without the requirement
that every random branch be defined, the valid-tape language has other smaller
side allocations; those are not lawful replacement generators and are not
used for the reported minima.

## Existence, probability and the finite seeded code

Three different objects are recorded: (i) a positive-support accepted word in
the eight-local-move grammar, (ii) one-proposal acceptance probability under a
specified random-stream law, and (iii) success before100000 proposals under
that law. They cannot be substituted for one another.

With independent uniform32-bit draws, let q(x,y) be the exact local pair mass,
including floor-below bucket sizes and branch mass, and M the stochastic
matrix that moves a distinguished card according to the random transposition.
For initial location t, pₐ=Σ_{q∉R}(M⁸)[t,q]. Then one letter succeeds within
C proposals with probability1−(1−pₐ)^C. This formula is explicitly conditional
on INDEPENDENT draws and proposals; no such probability is measured here.
Positive p does not supply a useful lower bound on that cap success without
quantifying p. Structural impossibility gives exactly zero under every valid
random stream, including the actual seeded one.

The actual core RNG has32-bit state, adds0x6D2B79F5 per below(), and transforms
the new state with the pinned imul/xor code. A trial's SHA256-derived seed
makes its stream deterministic. There are24 consecutive draws per proposal;
not every syntactically legal eight-pair tape is necessarily jointly reachable
from an actual RNG state. Under a hypothetical uniform prior on starting32-bit
state s, let Aₐ be the states whose next actual24 draws produce an accepted
legal tape, and g(s)=s+24*0x6D2B79F5 mod2³². Then exact one-proposal mass is
|Aₐ|/2³², and cap mass is |union(j=0..99999)g⁻ʲ(Aₐ)|/2³². Actual trial hash
weights, if any, must also be specified. Sequential letters carry forward the
post-acceptance RNG state; they are not independent Bernoulli trials.

A sound exact finite decision procedure is therefore: enumerate the allowed
starting states (one for a fixed trial, all2³² for the stated uniform-state
prior); replay the actual24 draws and eight swaps; apply the exact predicate;
carry state through each rejected proposal and accepted letter; stop at the
actual cap. A positive receipt includes its state and tape; an impossibility
receipt must cover EVERY enumerated state/stream or use a structural certificate.
This procedure terminates but is NOT executed as a new constructor rejection
campaign here. The general literal-seeded characterization and its minimum
supports therefore remain PARTIAL, even if the finite language oracle agrees
everywhere. No finite absence is promoted to a universal theorem.

All theorems concern this unchanged law, its declared support language and
stated random-stream assumptions. No cipher family points, recovered key bits,
recovery-gate credit, plaintext claim or Eye-run permission follows.
