# Exact conditional route laws

These statements concern arbitrary legal codec parameters. The supplied-key measurements test their conditions; they do not infer an Eye key.

Write the common output permutation as Λ, the per-letter phase steps as s[a], and all coordinate arithmetic modulo83. Define σδ(Λ[x])=Λ[x+δ]. Thus σc∘σa=σ(a+c), and every pair of these full permutations commutes.

## S01

The core state is the last three grant events q, left-padded with denied events −1 at reset. A granted route r locks r and its two neighbours. Before emission, sort the83coordinates by (locked(x mod8), priority(x)). Apply Λ[x+h], omit the preceding output, and use the plaintext letter as the remaining bank rank. The update grants a%8 only if it was unlocked before the emission, shifts that event into q, and increases h by s[a]. This is the production code's exact grant-before-expiry order.

**Invariant.** Suppose two copies have equal q, phase difference δ, and preceding outputs related by σδ. Their unphased coordinate orders agree. Their full labelled orders are related by σδ, and deleting related preceding outputs preserves that relation at every rank. Reading the same a therefore emits related outputs, gives equal next queues, and preserves δ. Induction proves the relation for every common continuation, including spaces.

**Entrance condition used for the frozen measurements.** Equal q and equality of the first A bank coordinates *after exclusion*, expressed in their respective h frames, suffice. The same first letter then emits equal normalized coordinates, establishing the preceding-output invariant for the next step. This condition is stronger than necessary; its measured onset is a sufficient-law onset, not a proof of the earliest possible finite isomorphism.

There is no universal finite shared-word length that forces the lock queues to converge. Repeating route0 cycles through (−1,−1,−1), (−1,−1,0), (−1,0,−1), (0,−1,−1). Two copies one step apart never coalesce. MECHANISM_SUPPLEMENT supplies the complete paired period4 witness. This refutes unconditional lock-state convergence; it does not assert that a constant-letter output stream cannot have some other fixed relabelling.

## S02

The sorted order is exactly token,token+1,…,token+82; priority is unused. Combine token and phase into z=h+token. Its increment is d[a]=s[a]+u[a], where u[a]=a+1 for an ordinary letter and u[space]=−(a+1). Before emission let p=Λ⁻¹(previous)−z, with p=−1 at reset. The emitted normalized coordinate is

`e = a + 1{0 <= p <= a}`,

and the next normalized previous coordinate is `e−d[a]`. The output is Λ[z+e]. Thus the apparent token instrument is a single additive phase with previous-output exclusion, not an independent token/phase cryptographic state.

Two copies reading the same plaintext preserve δ=z₂−z₁. Equal p, or merely equal alphabet banks before the first shared emission, gives the same e and hence the σδ invariant forever. More narrowly, equal exclusion decisions for the actual first a suffice too; the frozen metric retains the stronger all-letter bank condition.

No universal convergence bound follows for arbitrary keys and shared words. For ordinary a=0, legal s[0]=82 gives d[0]=0. Starting from p=0 and p=1 swaps these two states at each repeated0 and never aligns them under σδ. The paired period2 witness is retained. A different transposition still relates that constant-letter stream; this witness only refutes unconditional convergence to the specified phase relation.

## Detector boundaries, triangles and partial maps

Every canonical detected window is, by definition and replay, an injective partial map. Its maximal ends may contain unequal plaintext or pre-synchronization outputs. A law-certified suffix does not certify that whole maximal window. Frozen strict whole-window success requires entire plaintext equality and the entrance condition at its first emission. We also report, separately, whole maps that happen to be restrictions of σδ and certified tails with8/24positions remaining. The strict metric fails its80% target; there is no promotion of a tail into a whole-window explanation.

For three aligned timed windows with offsets a,b,a+b, their maps take the same positions through i→j→k and i→k. On the common timed support, C∘A=E follows from those position identities alone. This holds for any three detected bijections, independently of the route law or key. A support threshold is a separate empirical frequency condition.

Restrictions of two σ maps cannot disagree where both compositions are defined, because the full maps commute. Every measured noncommuting comparison has at least one map outside this cyclic group. Consequently the proved synchronization law does not explain the complete noncommuting fingerprint. The finite-window detector and the noncyclic maps remain material, rather than being hidden inside a claim of universal resynchronization.

## Key account

S01's used parameters admit the encoding upper bound 2log₂(83!)+Alog₂82+log₂83; S02 uses log₂(83!)+Alog₂82+log₂83. Generated RNG seed, warp, punch and init fields are unused; S02's priority is unused too. The initial phase is exactly absorbed by replacing Λ[x] with Λ[x+h₀], removing log₂83 from each bound. Additional equivalences and unused order entries can reduce these bounds. They are not entropy estimates or cryptanalytic work factors, and the deterministic seed-replay generator supplies no secret-entropy claim. This supplied-key experiment recovers zero key bits from ciphertext and establishes no lower bound on what an attacker must deduce; an attacker only needs an observationally equivalent effective key.
