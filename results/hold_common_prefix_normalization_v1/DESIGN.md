# Normalizing a common first ciphertext card

For a common initial deck D0 and physical hold h, if every body emits the same card c first, it must be selected from the same unique position a=D0^{-1}(c). After swap(a,h), card c occupies h; applying B with B[h]=h leaves it there. Since the pre-event state and selected position are identical, the whole post-event deck E is identical in every body. Drop the first output and use E as the suffix reset.

Gauge coordinates by the bijection E: old position p receives new label E[p], making the suffix reset identity. The transformed base is B'(E[p])=E(B[p]); hence B'(c)=E(B[h])=E[h]=c. The transformed support is P'=E(P), so it has the same cardinality and excludes c whenever original support P excludes h. This removes the unknown held-card label: suffix feasibility is indexed by the observed common prefix c.

Conversely, from a normalized suffix key (B' fixing c, support P' not containing c), choose any a in P'. Let E[p]=B'[p], and let D0 be E with positions a and c swapped. The first selection at a emits D0[a]=E[c]=B'[c]=c. The swap restores E, and applying B' yields identity because E[p]=B'[p]. The remaining suffix is exactly the normalized cipher. This uses only nonemptiness of support; it assumes neither a known first plaintext code nor marker policy.

The reduction applies only when all bodies share the same first emitted card under the shared-reset model. If first outputs differ, their post-event decks need not agree, and this common-reset suffix reduction is unavailable.
