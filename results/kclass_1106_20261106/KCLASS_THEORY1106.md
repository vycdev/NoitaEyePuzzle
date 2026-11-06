# Exact hidden-map legality proposition

The public recipe fixes the ordered injective source bank B, actions U_0,...,U_(K-1), the 83-card size and body reset. The unknowns are D_0, an injective naming of all 83 physical coordinates by the 83 glyphs; h:{0,...,26}->{0,...,K-1}; and each body's source-rank sequence. A body emits D_t(B[a_t]) and then updates D_(t+1)=D_t composed U_(h[a_t]). Every body starts at the same D_0. No copied-plaintext relation is imposed.

## Sparse circuit equivalence

Let C(x)=x+1 mod83 and tau_c=U_c composed C^-1. Define E_t=D_t composed C^-t. Then

    E_(t+1) = E_t composed (C^t composed tau_(h[a_t]) composed C^-t).

The output is E_t(B[a_t]+t mod83). For these recipes tau_0 is identity and each other tau is one public transposition. Only the translated union of their endpoints needs a new card variable at an event. All other entries reference the previous array unchanged. Conditional equalities copy exactly the correct endpoint values for the selected public action.

The initial 83 card variables are all-different in domain 0..82, so form a permutation. A source variable a_t selects the observed glyph through an element constraint; a second element constraint selects h[a_t] from the same 27 shared map variables. Exactly one action indicator is active and enforces the corresponding physical update. Thus a physical key/text fills every circuit variable and satisfies every constraint. Conversely, induction from D_0 shows every circuit assignment emits the input literally under the decoded h and naming. Intermediate arrays remain permutations because every conditional update is a permutation. There are no unimplemented deck entries.

## Shared-prefix compression

Given a complete key and a state, the injective ordered bank admits at most one source rank for an observed glyph. Consequently two bodies with an identical ciphertext prefix necessarily have the same source prefix and state from their common reset. Merging precisely those prefix events is exact. This argument would not justify merging nodes after deleting individual observation constraints; no such partial-fact core search was run here. A last unused update is omitted only when no continuation queries it.

## Decisions and enumeration

SAT means one complete legal key/text has been found and independently re-encrypts. UNSAT requires an exact infeasibility verdict, except for the separately proved adjacent-range certificate below. UNKNOWN includes every solver cap and provides no exclusion. The control census blocks the entire source sequence on all trie nodes after each witness. Only subsequent exact infeasibility proves that the complete plaintext class set has been enumerated. This does not enumerate all h maps or unused naming completions. Reported backend domains are execution diagnostics, not exhaustive projections of the legal key set.

## Adjacent-range fault certificate

If consecutive outputs are equal, injectivity of D_t gives

    B[a_t] = U_(h[a_t])(B[a_(t+1)]).

Therefore B disjoint from U_c(B) for every public action c forbids every adjacent double, for all shared maps and namings. The four full-size one-cell faults are certified by independently enumerating every bank pair and action. The general solver does not assume this disjointness when it fails, as it can for a three-action recipe.

## Gauge and specializations

Public action slots and source ranks are ordered. No condition h[0]=0 is imposed. Simultaneously relabelling the action arrays and h is a representation change, not an extra physical model; the written arrays select one representation. Free output relabelling is absorbed in D_0. Arbitrary source-rank permutations are not quotiented. TOPDECK and the old H27 become the identical model when both maps are unknown and are counted once. Fixing h[a]=a mod2 gives the original parity specialization exactly. The three-action extension is the prospectively fixed coordinate rule in KCLASS1106; it is not selected from measured outcomes.

This is a proposition about the five frozen public-action/bank sets and stated framing, not the whole universe of letter-dependent deck ciphers. No Eye legality conclusion follows from a synthetic plant timeout or source-draw failure.
