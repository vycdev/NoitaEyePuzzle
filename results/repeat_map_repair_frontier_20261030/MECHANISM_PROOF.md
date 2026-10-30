# d=1 legality and covariance

The inherited RAIL bank reads A distinct positions among F={0,2,...,80}, by
`2*((a+sum(queue+1)) mod 41)`, where A is 27 or30. The initial deck and every
update are permutations. Every retained swap is disjoint and stays inside F or
its complement. The update is U=T followed in pullback notation by S(p)=p+1
mod83: `actions[a]=T.map(p=>S[p])`. Thus U(F) is disjoint from F. The warm-up
update S has the same property. An emitted face from D(F) cannot occur next in
D(U(F)); this proves no adjacent doubles for every input and legal deck, including
the warm-up at d=1. A distinct bank is invertible, so decoding recovers its unique
letter; the deterministic queue/update then preserves induction.

After d common letters the two queues agree. Define sigma on face labels by
sigma(D_left[p])=D_right[p] for all83 sites. Both banks now use identical sites,
so emitted faces are related by sigma. The common plaintext selects the same
queued update U; composing both decks with U preserves the same sigma forever.
For d=1 exactly one common letter suffices. Before that flush, unequal queued
letters may select different actions; no covariance assertion is made there.
The controls exercise both alphabets and doses, decoding/no-doubles for600
letters per cell and200 covariant ticks after one common letter. Mutants include
an identity update, overlapping swaps, a wrong actual decoder-bank rule and an
unflushed queue/deck witness. Results are in MECHANICAL_CONTROLS.json.
