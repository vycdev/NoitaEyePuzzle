# Cipher-window anchors and suffix-action fixed-hold constraints

No plaintext or Eye decoder was recovered. Removing the first plaintext equality from each registered cipher isomorph still produces an exact contradiction for the **common-reset, fixed-hold** deck model. It does not preserve the previously stated independent-reset two-event proof.

## The first cipher is an anchor

Consider a generic deck cipher whose plaintext selects a fixed position permutation, after which it emits the card at one fixed slot `h`. At the start of a window, the previous emitted card occupies `h`. For a shared action sequence of length `L`, each emitted card is the initial deck's card at a position determined solely by the action prefixes. This includes the external predecessor at position `h`. Since every entry deck is a bijection, the equality pattern of

```text
[external previous ciphertext, c_0, c_1, ..., c_(L-1)]
```

is independent of that entry deck. All `L` equal plaintext actions therefore require this augmented pattern to agree, including when reset decks differ.

An isomorph of the `L` ciphertext symbols alone does not establish that stronger premise. After the first action, `c_0` occupies the fixed emission slot. If only actions at relative columns `1..L-1` are shared, then `[c_0,c_1,...,c_(L-1)]` is the augmented trace for those `L-1` actions. The first action can differ. The original full `L`-symbol card map remains valid: the two decks immediately after the unconstrained first action supply a relative card bijection, and all subsequent shared actions query the same position paths. No cipher-map edge needs removal for this timing correction; the **first plaintext-action equality** is what must be removed.

The fixed-hold transition in the earlier experiment is exactly such a cipher:

```text
emit D[p]; swap positions p,h; move old position q to B[q]; B[h]=h.
```

It can equivalently apply `A_p = B composed with swap(p,h)` first, then emit fixed slot `h`. The newly selected card lands at `h` and the base leaves it there.

## All 14 predecessor checks

The script independently reads the original sequences and 14 registered contexts. All 14 ordinary windows have the same equality patterns. Augmenting them by their external predecessor produces conflicts only in maps 12 and 13:

| Map | Reference and other windows | External predecessor cards | Conflicting window-relative columns |
|---|---|---|---|
|12|east4[68..97], west4[71..100]|26,26|22,26|
|13|east4[68..97], east5[69..98]|26,54|22,26|

Indices include the original leading marker. `east4[67]=26` returns as `east4[90]` and `east4[94]`. `west4[70]=26` is absent from its matching window; `east5[68]=54` is also absent from its matching window. The only augmented equality disagreements are `(0,23)` and `(0,27)` when the external predecessor is augmented index 0. Maps0..11 have no disagreements. These are necessary contradictions of the conditional **full-action** premise, not a proof of the plaintext or the operation used by the Eye author.

## Exact fixed-hold suffix reanalysis

The new test omits the visible marker and conditions only on plaintext actions at relative columns `1..L-1`. Maps0..12 supply **162** equalities; map13's **29** suffix equalities are withheld. Training already implies its columns 17..29, leaving 16 genuinely withheld equalities at columns 1..16. The separate literal resynchronization context used by the older holdswap experiment is not required here.

The rotating-frame equation remains `p_t=B^t(x_t)`, where literal swaps with the candidate hold compute `x_t` directly from the ciphertext. A conditional equality at times `t>=u` requires `B^(t-u)(x_t)=x_u`. Integer graph potentials and the gcd of cycle residuals then force distinct labels to coincide when their potentials agree modulo that gcd. Each saved contradiction is independently verified by reconstructing its original ciphertext edges, checking a connected zero-residual tree and recomputing the cycle gcd.

All 83 common-reset candidate holds are rejected: hold 66 is the forbidden first body card, and the other 82 have exact orbit collision certificates. No small-alphabet assumption is needed. This is an exclusion of the stated common reset, one fixed hold/base, common code positions and **conditional shared suffix actions**. It is not a generic GAK exclusion or an independent-reset exclusion under that weaker premise.

The previous independent-reset two-event certificate specifically assumed `p_east4[68]=p_west4[71]` and `p_east4[90]=p_west4[93]`. The first equality is the omitted relative column 0. That certificate cannot be reused as a suffix-action proof. The earlier stronger full-plaintext premise remains a distinct conditional hypothesis and is already contradicted by the generic predecessor check.

## Actual-model controls

The literal matched positive uses seed 8305001, all nine body lengths (1027 outputs), an arbitrary fixed-hold base, a shuffled common initial deck and 26 arbitrary plaintext code positions. It enforces all 191 suffix equalities across the 14 contexts while deliberately giving the late30 first actions three different positions: 73,65,62. Every full cipher-window equality pattern still matches. The true gauged hold 23 uniquely survives the graph and 62 forced base entries match the true key. Complete source-key replay checks all 1027 outputs; full unknown key/plaintext recovery is not claimed.

An independent action-first implementation agrees with the emit/swap/move simulator. Twelve size 5 action words are checked under all 120 entry decks, totaling 1440 comparisons. A saved literal size 7 example has different first plaintext actions, matching full ciphertext-window patterns, and conflicting external-predecessor patterns. It demonstrates the exact distinction used by the reanalysis.

## Reproduction

```powershell
python scripts/shifted_holdswap_probe.py
```

The standard-library run writes `results/shifted_holdswap_probe.json` deterministically as UTF-8/LF. SHA-256:

```text
e26a09975689dc0c333e353a3899ab7cbcd070ff8ee0e49e8df09481ef17bbbd
```

No timed solver, optimizer, plaintext crib, fitted Eye key or solution claim is involved.

A separate reviewer reconstructed all162 original suffix equalities, all83
Eye certificates and the actual1027-symbol positive using a different
card-to-position frame. It independently verified the true surviving hold23,
every62 forced base entry and the three distinct late entry actions.
