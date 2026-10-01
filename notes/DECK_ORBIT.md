# Moving-hold deck bound, 2026-10-01

This is a necessary constraint on one precise deck mechanism, not an Eye
decoder. It makes no identical-plaintext assumption about mined motifs.
Run `python scripts/deck_orbit_bound.py`; the result preserves a corpus
witness for every used repeat distance and every rejected hold cycle.

The transition is: emit the card at plaintext coordinate p, swap that
coordinate with a distinguished hold h, then move every old coordinate x
to B(x), where B is any permutation of 83 coordinates. Selection of h is
forbidden. B, h and the set of plaintext coordinates are common across
messages; the initial decks need not be common. Read the orthodox sequence
or its complete reversal. Marker-separated and marker-in-cipher policies
are both recorded.

Let h's cycle under B have length L. After card c is emitted at event s,
it is placed at B(h). If its next appearance is at s+d with d<L, c cannot
have been selected in between (by definition), and cannot yet have passed
through h. Its plaintext coordinate is therefore B^d(h). Different such
distances require different plaintext coordinates. A consecutive return at
distance L would select c at h, contradicting the forbidden-hold rule.

The Eye corpus contains every consecutive repeat distance from 2 through
83 except 37, 69 and 74. Hence the only admissible hold-cycle lengths are
1, 37, 69 and 74. The three moving-hold cases require at least 35, 66 and
70 distinct common plaintext coordinates respectively. This excludes any
moving-hold instance with at most 34 common plaintext coordinates,
including ordinary 26/27/30-code text versions. A fixed hold remains open
under this test. A common codebook with at least 35 coordinates also
remains open; the bound supplies no key or content.

The positive controls exercise every cycle length at deck sizes 7, 17, 31
and 83 (138 cases), with independent random reset decks and a fixed random
plaintext codebook per case. They check actual generating coordinates at
each short return, not only final lower bounds. All true cycles survive.
Complete reversal preserves consecutive-return distances; both recorded
marker policies give the same Eye bound. Test-suite checks reconstruct
every archived witness from the corpus and ensure no intervening occurrence
of its card was omitted.

Message-specific codebooks/B/h, extra swaps, symbol-driven permutations,
other readouts, internal resets and other traversals require different
tests. This bound cannot exclude those models or identify a correct one.
