# Completed source preflight — October 10, 2026

For the current fixed-alphabet ciphertext-autokey implementations, carrying
header state can alter only the first body character. This limits the useful
scope of another header-framing inspection; it does not exclude autokey.

Let R be the fixed ciphertext-label rank permutation, s be either sign, and
a be the reset primer. Decoding uses

`p[t] = s * (R[c[t]] - previous_rank) mod83`,

then sets `previous_rank = R[c[t]]`, even for an UNKNOWN plaintext position.
After consuming a nonempty header of h symbols, the first body rank is

`p_carry[0] = s * (R[c[h]] - R[c[h-1]]) mod83`.

Resetting at that boundary instead gives

`p_reset[0] = s * (R[c[h]] - a) mod83`.

After this event both paths have exactly the same previous rank R[c[h]], so
all later body ranks and their fixed display characters are identical. Their
first ranks differ by `s * (a - R[c[h-1]]) mod83`. This holds for every fixed
permutation, primer, sign and nonempty header, including reserved/UNKNOWN
outputs. Empty bodies have no difference.

Source: the recurrence and unconditional last-rank assignment in
`scripts/tier1_game_seeded_keyword_autokey.py` (decrypt, lines120–128), and the
same recurrence recorded by `scripts/tier1_printable_keyword_autokey.py`.
No Eye input, candidate output or private fixture was accessed for this note.
No experiment, p-value, review, map node or fresh family/key trial is claimed.

This does not apply to position-dependent XGAK, insertion decks, clocked rank
masks or Chaocipher disks: those states retain more than the previous label.
Their carried-header body inspection is therefore the current priority.
