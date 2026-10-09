# Exact aligned plaintext relations in a fixed-hold deck

October 9, 2026. This extracts conditional selector equalities and inequalities,
not letters, a key, a complete plaintext or a cipher identification. It uses
the existing [rotating-frame identity](HOLDSWAP_VERIFY.md), with no novelty
claim. In contrast to the earlier isomorph tests, it does not presume any later
passage encodes the same plaintext. The broader fixed-readout XGAK class in
[Lymm's formal source](SOURCES.md#october-9-lymms-formal-source-already-covers-two-local-theory-points)
does not by itself have this particular swap-and-common-base update.

## Family, proof and falsifier

A deck D maps positions to distinct labels. Fix one hold h and one arbitrary
pull permutation B with B(h)=h. Selector p is a position other than h. Emit
c=D(p), swap positions h,p, then pull by B. All messages share D0, B and h,
and reset before their first included output. No alphabet-size or cycle-shape
restriction is made; all keys, legal words and lengths are quantified.

The held card after a step is its output. At an event t>=1, swapping physical
positions h,p therefore equals swapping the two labels c_(t-1),c_t throughout
the old deck. Let tau_t be that label transposition. Then

```text
D_(t+1) = tau_t D_t B.
R_1 = identity; R_(t+1) = tau_t R_t.
D_t = R_t D_1 B^(t-1).
z_t = inverse(R_t)(c_t) = D_1(B^(t-1)(p_t)).
```

If the first outputs are shared, their first selectors are equal under common
D0, so their full post-first decks D1 are equal. This avoids knowing the old
held label. At any fixed aligned t, the final map from p_t to z_t is a common
bijection. Therefore **z_a,t=z_b,t if and only if p_a,t=p_b,t**, including
after divergence. At t=0, the shared initial output already gives equality.
There is no claim that equal z values at different times mean equal selectors.

The extractor begins with an identity inverse-label map after event zero.
For t>=1 it records inverse_map[c_t], then exchanges that map's entries at
c_(t-1) and c_t. The resulting labels are coordinate names, not plaintext.
Only the equality partition within each column is exported as the principal
constraint. Empty messages, differing first outputs and adjacent repeats
are rejected by this implementation; they are not silently re-anchored.

With one stationary injective plaintext-unit-to-selector map, these relations
are exactly plaintext-unit equalities and inequalities. Homophones, units
sharing selectors, separate resets, changing bases, moving holds, offsets
between compared events and other deck updates do not inherit that claim.

A proposed source/alignment for this family is falsified by any column whose
equality partition differs. Passing is necessary only: cross-time selector
consistency, a common base/key, codebook size and numeric observations still
require explanation. Ciphertext alone satisfying the extractor is not evidence
for the family, which remains an assumption.

## Frozen execution

The input is the existing first-eight marker-omitted packet, hash pinned in
the protocol. All eight share their first output. Use every aligned column
of every available pair; do not select favorable windows or change markers,
resets, order or framing afterward. The output stores canonical equality
partitions, run-length compressed, plus all 28 pairwise equality counts and
positions where selector equality differs from direct ciphertext equality.
Those differences explain exactly what is learned beyond inspecting repeated
ciphertext. Body index zero corresponds to full-message position two.

Before input access, freeze this note, source, settings and a 45-second control
budget. A failure or cap prohibits extraction. Controls exhaust sizes 3 and 4,
all initial decks, all base permutations fixing the last hold, and every ordered
pair of length-four legal selector words sharing their first selector. Compare
each inferred equality with the known selectors. Four visible 83-card controls
also compare complete eight-message profiles under arbitrary shuffled keys,
bases and 27-selector books. These are correctness controls, not unknown-key
recovery or blind plants. No recovery gate is being claimed or bypassed.

The first-eight data and all-nine public observations were already used in
research; this is retrospective extraction of a new recorded constraint, not
a fresh holdout. No source text, language score, ninth raw message or private
fixture is accessed. Any later source test needs its own specified source law
and protocol; this extraction does not reopen the stopped solvers.

```text
python scripts/aligned_hold_plaintext.py controls
python scripts/aligned_hold_plaintext.py extract
```

Python standard library only. Commands create receipts and refuse overwrite.
Root owns the script, this note and `results/aligned_hold_plaintext_v1/`;
reviewers have read-only exact allowlists. The protocol and independent review
record the pins, controls and actual result separately.
