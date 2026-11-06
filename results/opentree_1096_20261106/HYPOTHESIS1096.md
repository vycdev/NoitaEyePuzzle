# Opening hypothesis space

The nine coordinates are source offsets0 through8 on the nested shared
opening: offsets0–1 occur in all9bodies,2–4 in bodies3–8, and5–8 in
bodies4,6,7,8 (zero-based). They are distinct positions, not necessarily
distinct letter values. H is therefore {0,...,26}^9, with repeated letters
allowed: |H|=7,625,597,484,987. Body copies contribute no extra independent
choices. The assignment is converted to the52character shape
[2,2,2,5,9,5,9,9,9].

No equality-pattern or parity quotient is used. Direct exhaustive physical
enumeration of7! and8! initial decks gives concrete legal/EMPTY opening
pairs with identical equality patterns and parity vectors. Both full-size
supplied-key confirmations also distinguish such a pair by bank site.
These finite tests reject the proposed coarse quotient, without claiming
that finite tests alone establish the absence of every conceivable symmetry.

For the fixed full-size recipe, a simultaneous coordinate conjugacy that
preserves action0 C must commute with the83cycle C, hence is a translation
x -> x+d. Action1 additionally preserves the transposition{1,10}; therefore
{1+d,10+d}={1,10}. The alternatives are d=0, or d=9 with18=0 mod83.
The latter is false. The two actions cannot be exchanged: C has one83cycle
whereas tau C has two cycles of lengths9 and74. Thus the usual simultaneous
bank/action coordinate symmetry is identity; since bank[a]=3a mod83 is
injective on0..26, its induced alphabet symmetry is also identity. Arbitrary
output-glyph relabelling is absorbed by the unknown initial naming and does
not identify different source-letter assignments. The retained quotient
size is |H|; using the identity quotient is valid independently of whether
other input-specific equivalent openings happen to exist.

Every tree node uses the full reset ciphertext and the unchanged circuit
with only the assigned source prefixes constrained. An exact infeasibility
proof for this relaxation rules out every descendant, by monotonicity of
adding constraints. SAT or a capped result never prunes. Induction on tree
depth proves that every legal opening leaf remains unless the tree is
unfinished. Reduced controls compare the complete union of leaf plaintext
classes to brute-force physical enumeration over all initial decks, rather
than just comparing a selected witness.
