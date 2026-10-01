# State recovery after a shared ciphertext prefix

The adjacent-swap model permits an exact change of starting state. A search
can start immediately before the final symbol of a copied prefix, then
branch into the differing suffixes. This avoids assigning every earlier
prefix card before the streams diverge. The present default proves this
framing; it does not recover an 83-card state, key or Eye plaintext.

## Ciphertext-only inverse

The forward operation selects rank q, rotates that card to slot0, and swaps
slots0/1. Every emitted card therefore sits at slot1 after its event.
Suppose the post-event deck is D, the current output is c, and the previous
output is d. Swap D's first two slots to obtain R. There is exactly one
inverse rank:

```text
q = (1 - index_R(d)) mod N
prior_deck = rotate_right(R, q)
```

This places d at its required prior post-event slot1 and c at rank q;
the forward operation reproduces D. The formula also handles c=d, giving
q=1. It needs neither plaintext nor a guessed zero-hit history.

Repeated inversion reconstructs every interior prefix rank and the deck
after its first output. Undoing that first swap gives the original relative
initial order, anchored on the first ciphertext card. The first rank remains
free because no previous output fixes the original head. Every head admitted
by the declared rank prior must be considered.

## Weaker suffix inference

For a shared prefix of length L, retain each stream from index L-1. The last
shared output becomes the common-first cyclic token0 anchor. Its virtual
rank-zero swap sets the coordinate frame while leaving the numerical first
rank free, as in the existing normalized lazy search.

Only equality columns whose two events remain strictly after that virtual
anchor are retained. Columns touching the anchor and streams outside the
chosen group are omitted. The result is a weaker state problem; it has not
proved the original shared reset or prefix valid. Any recovered complete
post-prefix deck must be reversed through the original prefix and checked
against all original training constraints before it becomes a full candidate.

The frozen seed8305102 first trio has a24-event copied prefix. Retaining its
last event yields248 suffix events,79 observed labels and40 conditional
equality columns. Four card identities remain unobserved, so a suffix state
alone cannot identify their placement. The original all-nine191-column
registry loses151 columns in this representation. The Eye trio gives74
observed labels; this default records only metadata and runs no Eye inference.

The earlier full eight-stream calibration remains unchanged. Its native
port and timing do not establish that this different suffix problem will
be easier or recover a key.

## Bounded inference and public candidate filtering

The optional prefix-state archive records two searches on the unchanged
seed8305102 fixture and Q: 100,000 and 10,000,000 visited native nodes. Both
return unknown, have no candidate, and reach at most 30 assigned cards.
The larger run takes 37.742815 seconds on this host and processes 12,102,276
trie edges. It does not recover an 83-card state and is not a negative result.
The 100k Python/native comparison has identical counters; its 3.714099 and
0.344728-second values are an isolated comparison for this suffix problem.
No long Python rerun or Eye search follows.

A hypothetical first complete suffix state still leaves four unseen identities
and an unknown original head. The public validator enumerates all 24 placements
of those identities, unswaps the normalized cycle into the actual post-prefix
deck, reverses the original prefix, and tests every allowed first rank. It
then checks the original first eight ciphertext streams and all 122 training
equality columns. Only after these public conditions may it inspect the planted
key or wholly withheld ninth stream. A supplied true-poststate capacity control
checks 648 completions/heads and retains one cyclic key with 27 physical heads;
it does not infer that state or recover a head. One suffix candidate and its 24
completions could not establish uniqueness across other suffix states.

The original 100k scratch recipe would have used all nine observations in its
candidate evaluator. That run produced no candidate, so this evaluator never
ran. The archive preserves its original bytes, recipe and hashes, records this
unused limitation, and uses the corrected first-eight public filter for the
subsequent 10m run. Both unknown results have empty post-inference comparisons.

Independent literal enumeration checks the actual public-filter code against
400 tiny templates/3,750 keys and 12 multiple-unobserved templates/5,880 keys,
including 672 identity completions and original equality windows. The compiler-free
default of `scripts/adjacent_prefix_search.py` replays the saved archive and
validator controls; it does not reexecute either bounded search.

## Controls and reproduction

```text
python scripts/adjacent_prefix_state.py
```

The default checks81,630 exhaustive initial-key/four-rank-word cases over
N3/N4/N5,244,890 inverse events and401,034 initial-head alternatives. It
includes rank1 and consecutive equal ciphertext. A separate3,200 random
N11/N83 events checks the exact inverse at larger sizes.

Two literal known-state positives check the projection, retained equality
columns, every allowed initial head, and reconstruction of the original
relative key. The new N11 fixture freezes Q={0,2,4,7}, seed8306602 and an
eight-event shared prefix before encoding. The N83 control is the unchanged
seed8305102 parent plant with Q={0,33,...,58}. Their supplied true post-prefix
states are proof inputs only; no inference recovered those states.

The output is deterministic LF JSON. Projected public instances contain
only size, rank prior, ciphertext, equality windows, normalization and limits.
They supply no key, post-prefix state or numerical plaintext to a solver.
The default does not invoke a compiler, native process or search.
