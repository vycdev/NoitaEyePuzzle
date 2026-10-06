# Independent peer control for clocked-rotor translated-union bounds

This directory independently audits the finite bound developed in
`clocked_rotor_gate_v1`; its source and outputs do not alter that directory.

For a label `a`, let `S_a={-i mod n : a occurs at within-body index i}`.
From `x(a)-i in Q`, the codebook contains `S_a+x(a)`. For `k` distinct
labels, their coordinates are distinct. Translate all coordinates by
`-x(a_0)` and minimize the union over ordered distinct nonzero shifts for
the remaining labels. The resulting minimum union size is a necessary lower
bound on `|Q|`.

For `n=83`, the exact search counts are 82*81=6,642 shift pairs for triples
and 82*81*80=531,360 shift triples for quadruples. Coordinates need not be
enumerated for unobserved labels because the constraint only uses the
selected observed labels. The imported function `min_union_masks` in
`peer_controls.py` implements this bound with integer bitsets and is
importable for a later independent actual-derived-set audit.

The small controls exhaust every ordered triple of residual subsets of Z5
(32^3=32,768) and every ordered quadruple with each set of size at most two
(16^4=65,536). For each tuple, the bitset result is compared against a
separate oracle that enumerates all 5! full coordinate bijections and
computes the literal translated union. A deterministic positive n=83 plant
checks top-three and top-four bounds against its planted 27-element Q.
Label selection is fixed as descending `|S_a|`, with ties ascending label.

Clock step: a fixed nonzero multiplier `d` in the phase, `d*i`, is absorbed
by scaling all wheel coordinates and codebook residues by `d^{-1} mod 83`;
scaling is a bijection and maps one 83-cycle to another 83-cycle. Thus the
unknown-coordinate model covers every fixed nonzero clock step, including
reverse direction. This does not cover body-specific phase offsets: they
would translate the shared `Q` separately per body and invalidate the common
residual-set union constraint. Each body must reset to phase zero.

No actual source, ciphertext, corpus, private fixture, ninth body, or closed
YouTube material is part of this control.
