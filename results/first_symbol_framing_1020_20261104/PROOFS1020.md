# Exact scope and first-symbol proofs

These statements concern the A4 physical law, arbitrary legal 83-card naming, and a shared reset before each body. They use only the supplied c0 values and published opening/fork geometry. They do not read or fit the Eye packet.

## OFF: a numeric physical rotation is impossible

Write `h(y)` for the initial physical site of ciphertext label y. The readers are the even sites `R={0,2,...,2(A-1)}`, whose greatest member is at most58 for A27/A30. With positive offsets, a common first retained output would require one p with `(p+s) mod83 in R` for every supplied offset s.

Already offsets50,80,63 contradict this. The +80 result must wrap, since an unwrapped value is at least80 and outside R. Its wrapped value is p-3, so p is odd. The +50 result must also wrap, since otherwise p+50 is odd, so p>=33. The +63 result then wraps to p-20, which is odd and outside R. No p exists.

The opposite rotation sign also fails using these three offsets. If p>=80, the -80 result makes p even, while p-63 is odd. If p<80, the -80 result is p+3, making p odd; the -50 result then forces p<50, and the -63 result is p+20, again odd. The four complete83-site scans in ROLES1020 agree.

A single common rotation, independent of body, is mechanically the base model: compose it into h. The contradiction concerns the relative, body-specific numeric rotations. An arbitrary unknown nonlinear map from c0 to an offset is outside this declared role.

## KEY: exact synchronized-output enumeration

The initial deck for body b is `T_b=M_(c0[b] mod A)`, where M is the physical push action. At any shared output choose its initial card site p. Legality requires `T_b(p) in R` in every participating body. This uniquely determines the next plaintext letter `a_b=r^-1(T_b(p))`, after which `T_b` becomes `M_a_b composed with T_b`. Card sites are in bijection with output labels, so the same p is exactly the same label. Distinct p at a fork gives the required distinct ciphertext fork, and p unequal to the preceding p enforces no adjacent repeated output. No plaintext equality is presumed.

The full tree requires two common outputs in all nine bodies, 24 in bodies0/1/2, five in bodies3..8, nine in bodies4/6/7/8, and20 in bodies6/7/8, with all specified pairwise fork inequalities. This is a finite exact search over card choices and the729/900 words, not over a bounded naming menu. Any true named key induces one of these paths; any completed path can be named by an83-card bijection.

For A27 even the weaker premise of two outputs shared by all nine, followed by a third output shared by bodies3..8, is impossible. Exactly five word/first-card/second-card triples survive the first two steps, and every one has an empty third-reader intersection. The complete tree search likewise returns UNSAT after2247 nodes across all729 words. This closes the declared KEY role at A27 regardless of the plaintext.

A30 has a complete legal witness at word(29,3,0,0). Its named, independently replayed packet is authenticated by CONTROLS and ROLES1020. This role remains open at A30.

## CT: extra leading ciphertext is open in both alphabets

Choose nine different first plaintext letters in the shared initial deck. Their nine distinct initial reader cards receive exactly the supplied c0 labels. Apply each leading action before emitting the retained body. The witness construction then synchronizes outputs along the entire published fork tree; it independently decodes and re-encrypts each result. The initial card for the common retained first output is named82. These are synthetic structure witnesses, not Eye keys or readable Eye text.

## Why the open cases are not absorbed by free naming

In every named open-role witness, the same retained first ciphertext label decodes to different first body plaintext letters. In the base model all bodies start at one common deck, so that label must decode to the same first letter in every body under any one naming. Thus the retained plaintext/ciphertext pair is outside the base common-reset relation, not merely a different key for it.

The1008 construction replaces one common first letter and one common initial deck while preserving their common post-first-letter deck. It does not turn these body-specific post-c0 decks into one common deck. Conversely, any one common pre-action can be absorbed into the arbitrary initial naming. This distinguishes an actual new first-symbol role from a common-state gauge.

This is not an exhaustive classification of arbitrary c0 encodings, keyword-phase rules, multiple hidden actions, or other cipher families. Capped recovery of an open role remains UNKNOWN, not an impossibility proof.
