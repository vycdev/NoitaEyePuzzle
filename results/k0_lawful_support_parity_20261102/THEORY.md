# Lawful K0 support

Write R for the read bank and P={p in R:S[p] in R}. The unchanged K0
action is U[p]=S[T[p]], where T is the composition of exactly eight genuine
supported transpositions. For letter a, acceptance is exactly
T^-1(S^-1(read[a])) outside R. If t=S^-1(read[a]) belongs to R but is outside
the support, every supported T fixes t, so that letter is impossible.

Conversely, the step794 theorem proves that when both F and N support pools
have at least two sites, existence of an eight-transposition accepted tape
for every letter is equivalent to P being a subset of WF. One may keep a
target already outside R fixed using four inverse pairs. For t in R,
choose an escape q in WN and a third supported site z. The swaps (t,q),(t,z)
followed by three inverse pairs put the preimage of t outside R, in eight
non-self swaps with even parity. The generator assigns positive branch
support to these same/cross pairs. The theorem concerns possible tapes;
it does not establish their probability in a deterministic seeded stream.

K0P's WF includes P before any padding, is contained in F, and has at least
14 sites. WN has exactly 13 sites from N, which is disjoint from R. Thus
both pools are valid and the criterion proves legal-word existence. P,
the canonical cycle order, and both supports depend only on the frame,
never on a source, ciphertext, detector, row, corner or final label.
No cap, rejection predicate, branch probability, number of swaps or guard
is changed. Literal seeded cap success is measured, not inferred from
legal-word existence or step797's expressly iid reference.

For any accepted letter, U^-1(read[a]) is outside R. The emitted face therefore
moves outside the read bank before the next emission. This proves zero
adjacent equal ciphertext faces and that the retained K0 guard is inactive.
The separately written decoder moves face locations by inverse actions,
while production uses the existing native deck-pull encoder. They are
compared on 128 full-size keys / 131456 characters and again on rehearsals.

The frame permutation need not be an83-cycle. The specified cycle order
walks S from site0, then each least unseen site. We report actual shortest
spans separately on every S-cycle and a circular span in this canonical
83-site order. K0PC is report-only: its shortest arc is taken on the
F-filtered canonical order. This explicit convention handles multicycle
frames; it is not a new claim that P shares a single physical S-cycle.
