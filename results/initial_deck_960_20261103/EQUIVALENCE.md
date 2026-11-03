# Initial-deck equivariance, step 960

Verdict: **ALL_SAME_AS_NAMING**. Eight layouts × six rules = **48
DECK_SAME_AS_NAMING cells, zero DECK_NEW cells**, each checked at both A27 and
A30. This is a theorem about the model, not an empty Eye search.

Let P be the 83 positions and F the 83 distinct face labels. Fix the complete
rule key w, alphabet, readers, delayed history convention and all layout
parameters. Write D0:P→F for the old initial deck and D1:P→F for the proposed
initial deck. Both are bijections. The unique face renaming is

    h = D1 ∘ inverse(D0),       D1 = h ∘ D0.

The reader site at time t is floor(83*((a_t + sum(a_s+1 over the previous
three symbols)) mod A)/A). This depends on plaintext history and A, never on a
face value. Every post-emission update is a positional pull permutation U_t:
the first three advances are the fixed cyclic pull; subsequent pulls depend
on w and the delayed plaintext symbol. Therefore, if D1_t=h∘D0_t, then

    c1_t = D1_t(reader_t) = h(c0_t)
    D1_(t+1) = D1_t ∘ U_t = h ∘ D0_t ∘ U_t = h ∘ D0_(t+1).

Induction establishes the result for every plaintext, every length and every
reset body. Conversely, decrypting the h-renamed ciphertext gives the same
plaintext and exactly the same legality decisions at every prefix. One h
works simultaneously for all nine bodies, because they reset to the same
initial deck. No data-dependent or per-body renaming is allowed or needed.

The six rule specifications satisfy the premise separately:

|Rule|What chooses its positional pairs|Why initial faces are irrelevant|
|---|---|---|
|T1|gcd rank, cyclic rank and w residues on the fixed 14/13-site supports|Sort keys contain no deck entry or emitted face|
|H2|Repeated interleaving, with count 1+(a+w[a mod 6]) mod 12|The interleaving acts on site indices|
|H3|Three marker moves and cuts, using a and the six w symbols|Markers are indices in the 14/13-element ordering, not physical face values|
|B3|Rotated circle-method pairing, using a+w[a mod 6]|The circle contains support indices|
|L1|Four-bit reversed ranks of site indices XOR a/w residues|The ranks inspect indices, not faces|
|B2|Reflection pairing from w residues and a, avoiding reused support indices|Reflection acts on fixed support indices|

These facts are authenticated against both 942/946 engines and the separately
written 949 action specification. No rule requires a different proof.

For affine face map f(x)=mx+o mod83, old route R_w and new route L_(w,q),

    D0 = f ∘ R_w,  D1 = f ∘ L_(w,q),
    h_(w,q,m,o) = f ∘ L_(w,q) ∘ inverse(R_w) ∘ inverse(f).

This formula preserves the exact bounded key domain. It does not authorize an
83! search or add a free substitution key. Layout q remains paid; w, m and o
retain their existing domains. Crucially, h generally depends on the existing
rule word and affine coordinates. Calling it an independent naming parameter
and then enumerating all w/h pairs would silently change the model and price.

|Layout|Exact construction|Cell proof, for each of the six rules|
|---|---|---|
|ROW_MAJOR (923-U1)|Affine labels of 0..82 in order|Use L=identity in the displayed h formula|
|COL5_WORD|Five ragged columns, stable order by the first five w symbols|L is a permutation of the same 83 labels|
|COL7_ASC|Seven ragged columns in ascending column order|L is a permutation of the same 83 labels|
|KEYCOL6|Six columns stably sorted by a cyclic two-symbol column keyword|L is a permutation for every one of the 36 paid parameters|
|REVERSE6|Reverse the complete base route|L=R_w∘(p↦82−p); the same induction applies|
|BOUST6|Alternating row fill, then the base keyword column readout|The ragged final row is explicitly retained; L is bijective|
|PILE_DEAL|Cyclic deal to 3/4/5/7 piles, each pile reversed, stack left-first|Every source card occurs once; each paid pile count gives a bijection|
|KEYWORD_FIRST|Two six-column face progressions first, deduplicated; remaining faces ascending or descending|Deduplication plus the complete remainder makes every paid map bijective|

Under unrestricted correlated face renaming, **every pair of layouts is
equivalent**, with h_(i→j)=D_j∘inverse(D_i). These arrows compose exactly:
h_(j→k)∘h_(i→j)=h_(i→k). This is not equivalence under affine naming alone.
Literal same-deck aliases in the frozen reduced domain are listed separately
in NAMING_OVERLAP.json; they are not extrapolated to equality of full families.

There is also a stronger exact alias: **COL7_ASC and ROW_MAJOR are the same
complete affine key family**, without any change to w or the dynamics. Since
83=7·12−1, the seven-column readout is L(p)=7p mod83. Multiplying the affine
key by7 converts COL7_ASC to ROW_MAJOR; multiplication by12 reverses it.
Similarly, exactly six of the720 possible base six-column orders are affine:
the cyclic ascending column orders, whose routes are6p+c mod83. This describes
an already covered subset of the row-major family, not coverage of arbitrary
row-major rule words. KEYCOL6's36 nominal keyword parameters have three route
classes of sizes6,15,15 (equal, increasing or decreasing keyword symbols).
LAYOUT_ALIASES.json records these exact identities. All nominal prices and
aliases remain in the frozen menu.

Step 951 enumerated independent A27 naming families KM/CT/G5, containing
1458/702/718 distinct non-affine maps, with no additional affine multiplier or
offset. **It did not enumerate any of these eight complete correlated affine
layout families as specified here.** NAMING_OVERLAP.json checks exact membership
of each induced identity-affine h for all 64 binary rule words and every paid
layout parameter, at the same rule word. It records an explicit outside-menu
witness for every layout, as well as any overlaps. This is a raw-map witness,
not a proof that a different equivalent rule word could never realize an
individual packet in the older family. No older EYE_EMPTY label is transferred.

The finite checks exhaust all binary plaintext bodies of length7 and all64
binary rule words, for every layout parameter, both full-size read banks and
all six actual short-rule action laws. Length7 includes emissions affected by
the delayed actions. They also use fresh full-size nine-body synthetic packets
over every alphabet symbol, and unrestricted-word nonidentity-affine probes.
The native checker compares literal deck pulls against independently updated
inverse face locations; it does not call the production decoder. Finite checks
support the implementation. The induction, not the finite sample, supplies the
universal quantifier. Three deliberate inconsistencies are all detected.

The result settles the proposed initial-deck *newness* of new1301/new1255:
row-major and the other frozen layouts add bounded correlated naming families,
not new dynamics. It does **not** exclude their unsearched namings on the eyes.
Changing the read bank, action supports, history rule, or making an update
depend on actual emitted face values falls outside this theorem.

The task explicitly says to stop if none of the cells is DECK_NEW. Thus
Stages2–4 and second-tier search menus do not start on this branch. No recovery
gate credit, Eye access beyond the required Stage0 hash, candidate, finite
Eye exclusion or cipher SIGNAL follows.
