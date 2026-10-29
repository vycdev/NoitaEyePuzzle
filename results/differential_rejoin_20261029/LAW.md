# Exact relative-deck law

Permutations are functions on physical sites, `(f ∘ g)(x)=f(g(x))`. A deck `D` maps a site to its label. The real step82 `deckCodec` emits `D[r(a)]` and constructs the next array with `next[x]=deck[actions[a][x]]`. Thus `D_next=D ∘ U_a`, not left composition. The unchanged step90/92 factory constructs `U_a[x]=S[T_a[x]]`: `U_a=S ∘ T_a`, where `S` is an 83-cycle and `T_a` is an ordered product of m random, not necessarily disjoint, transpositions. Array swaps act on positions in T. The read map r is a fixed injective letter-to-site map; its image X satisfies `X ∩ S(X)=∅` in the full-size key prior.

The factory rejects an entire proposed T for letter a until `r(a) ∉ U_a(X)`. Consequently `D[U_a(r(b))] != D[r(a)]` for every next letter b, every deck D, and every plaintext. This is key rejection, not a run-time repair, skip, state-dependent read or cipher-dependent swap. There is no doubles repair in m8/m12. Independent step98 `encode` uses precisely the same pullback convention, with fields D/R/U instead of deck/read/actions; its independent key prior differs in random draws, not in this evolution law.

N1 is the unchanged step94 `perLetterKey` wrapper: eight most frequent symbols use their m8 actions, others their m24 actions. It calls intact factories at the same trial, verifies the same base D/S/r/family, and selects each letter's entire action and rejection count. Therefore the same law and universal doubles exclusion apply with a letter-specific m. The selected frozen frequency rankings are hashed in the source protocol. N1 is not a state-adaptive change in m.

For two messages starting at the same deck, define `Δ_t=D_t^{-1} ∘ D'_t`. Inverting the two right updates gives

`Δ_(t+1) = U_a^{-1} ∘ Δ_t ∘ U_b = T_a^{-1} ∘ S^{-1} ∘ Δ_t ∘ S ∘ T_b`.

A common opening keeps Δ equal to identity. At the first edit, after emitting its differing symbols, `Δ_next=T_a^{-1} ∘ T_b`. At any later shared letter q this is conjugation by `U_q`, so its cycle type and support cardinality are invariant. At later edits the general two-sided update applies; support can grow or shrink. With one edit the initial support is at most `2m_a+2m_b`, or 4m in the uniform design. The code computes the whole relative permutation, without either labelled deck.

Injectivity of D proves the return predicate at every aligned position, including positions with different plaintext letters:

`D_t(r(a)) = D'_t(r(b))  iff  Δ_t(r(b)) = r(a)`.

For equal q this reduces to “Δ fixes r(q).” **Initial card labelling D cancels exactly.** S, r, the unknown actions and (outside K) the unknown letters do not cancel. Repeated equal ciphertext labels certify only an output equality, not equal decks or equal plaintext letters. In particular, many individual returns can coexist with a permanently nonidentity Δ.

A flat return rate is not a pointwise theorem. If the tested site were independent uniform on all83 sites, the conditional return probability would be exactly `1-|supp Δ|/83`. Actual readers occupy a nonuniform letter-weighted subset and are coupled to the conjugating actions. A fixed pair can have structured, nonflat return indicators even though support is constant. Stage1 measures ensemble lag curves and support-estimation error rather than asserting independence. Its uniform random plaintext experiment is not a prediction for arm-A natural sources or the Eyes.

There is also a common coordinate gauge: conjugating S, every T and Δ, and transporting r by one site permutation leaves every return unchanged. Fixing an 83-cycle to `x->x+1` loses no action model; its remaining centralizer consists of 83 rotations. Reflection changes that fixed S to its inverse and is not an additional legal rotation equivalence in the solver's coordinates. Initial label freedom and physical-coordinate gauge are separate reasons not to interpret search overlap as uniquely identified original key bits.

# Implementations and scope

- Real historical factory: `scripts/mixing_dial_flatness_20261029.cjs`, `makeKey`.
- Real codec, read-only lane1: `scripts/card_redteam_20261029.cjs`, `deckCodec`.
- Read-only lane2 fresh independent implementation: `scripts/finite_m_redteam_20261029.py`, `encode` and `decode`.
- N1 wrapper: `results/finite_m_refine_20261029/worker.cjs`, `perLetterKey`.
- This task's `verify.cjs` computes Δ independently and compares its entire return pattern to the real codec; input pins are in VERIFY_IO/PROVENANCE.

The initial xorshift verification attempt used a generator different from the protocol and is uncredited. Its original bytes remain under ignored generated/initial_*. All credited Stage1 pairs were replayed with MT19937_64, as frozen. No Eye labels, actual key fit, off-diagonal profiles, or new cipher mechanism are involved.

For uniform-m8 unknown-text E/U, simultaneous permutation of all letter indices in actions, readers and plaintext is another symmetry of the ciphertext predicates. The language prior is not invariant under it. EQUIVALENCE_AUDIT therefore additionally matches one global alphabet bijection per ring rotation as an optimistic unnamed-action score; it gives no named-plaintext recovery credit. K fixes the supplied letter names.
