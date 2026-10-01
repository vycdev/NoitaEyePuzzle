# Lazy initial-order recovery for adjacent rotation

This is an exact search for the declared operation: emit the card at rank
`p`, rotate that card to the top, then swap the top card with its successor.
No attribution of this operation to the Eye cipher is established. The
83-card planted problem remains unresolved, and **no Eye search was run**.

The default stdlib probe uniquely recovers the complete initial relative
order in the blind 11-card calibration. It exhausts the search in 7,629
nodes, finds one key, and literally decodes all 31 symbols of the withheld
message correctly. This fixture deliberately has four different first
selectors across four training streams; it is richer than the common-first
Eye-shaped plant. The withheld stream shares one initial ciphertext symbol
with training, leaving 30 symbols beyond that prefix. Its ciphertext and
all equality comparisons involving it are absent from inference.

## Exact state and pruning

Each physical slot initially contains a token naming that initial slot.
Each ready ciphertext-trie edge holds a concrete permutation of these
tokens. A shared, injective card-to-token assignment is the unknown key.
For an assigned ciphertext card its current rank is fixed by the token
permutation; for an unassigned card, each allowable rank offers one
unassigned token. Tokens rotate and swap whether their cards are assigned
or latent. Therefore an unassigned successor needs no guessed label.

Inference consumes only ciphertext, the registered equal-rank windows, and
either a support bound or a previously frozen rank set. Ready occurrences
of the same card intersect their candidate token sets. Equal-rank classes
propagate numerical ranks across streams. Hall subsets reserve tokens
when a set of exposed cards has exactly that many possible tokens and
reject a set with fewer tokens. Unexposed cards have every remaining token
available. A constraint-degree tie-break uses training structure only.

The exact two-gap relation is also propagated: a ciphertext return after
two events requires the current rank to equal `F(previous_rank)`, where
`F(0)=0` and `F(q)=N+1-q` for `q>=2`; absence of that return forbids the
equality. Rank 1 is forbidden after the first event, but is allowed at the
first event if the declared prior permits it. Optional longer-return
domains follow the target card from rank 1 immediately after emission.
Intermediate selection at `q` maps its rank `z` to `(z-q) mod N`, with
rank 1 then swapped to rank 0; intermediate selection of the target is
forbidden, and the last rank must select it. Repeated global variables
are relaxed per occurrence in this domain filter, preserving necessity.
The concrete deck replay, rather than the relaxed domains, validates SAT.

Both search nodes and terminal permutations of unobserved cards have
explicit bounds; time can additionally be bounded. A bound yields unknown
unless a candidate has already been found. Terminal completions are marked
when more than one unobserved card remained, so fitted completions cannot
be mistaken for identified keys.

## Cyclic normalization and initial head

The 83-card seed 8305102 uses the previously frozen ASCII32 uppercase and
space rank set `{0,33,...,58}` and the actual ciphertext-prefix topology.
All first ciphertext cards coincide. Their common card can legitimately
anchor token 0 in the unknown initial cyclic order. After its first
rotate/swap the token order is `[1,0,2,...,82]`, independently of the
initial head. The first rank is left unknown. After cyclic recovery, each
allowed first rank `p` supplies the compatible head `(-p) mod 83`.

This normalization is used only when the first-rank class is independent
and has no return relation, with a fixed rank prior and no unknown support
bound. All 27 compatible head choices are retained. An actual success
would require recovering the planted cyclic order and the withheld tail;
it would not identify the initial head or first plaintext code merely by
choosing one of these heads. No such 83-card success was obtained.

The 83-card inference uses eight streams, 914 body events, 825 trie edges,
and 10 registered pairs totaling 122 suffix columns. The complete
generation graph has 14 pairs and 191 columns after omitting the first
action in every original comparison. The ninth stream has 113 events,
shares a 20-symbol ciphertext prefix with training, and has 93 symbols
beyond that prefix. These planted correspondences are a calibration
condition, not established Eye plaintext.

## Bounded results

The original 30-second 83-card run visited 577,561 nodes, reached at most
45 assigned cards, and returned unknown. Four later 100,000-node probes
separate Hall filtering and degree ordering:

| Configuration | Maximum assigned cards | Processed trie edges | Outcome |
| --- | ---: | ---: | --- |
| Both disabled | 45 | 116,217 | Unknown |
| Hall only | 45 | 116,217 | Unknown |
| Degree only | 51 | 122,331 | Unknown |
| Hall and degree | 51 | 122,331 | Unknown |

Hall removed 24 candidate tokens with the original order and five with
degree ordering, without changing the explored states at this cap.
Optional return-gap-4 propagation, which also changes the degree scores,
reached only 31 cards at the same cap. It remains disabled by default.
The corresponding 11-card return-gap-4 probe still exhausts and recovers
the unique key, but takes more time than the default. These comparisons
do not establish a general search speed or any negative Eye evidence.

## Reproduction and independent checks

Run the deterministic stdlib artifact with:

```text
python scripts/adjacent_lazy_decoder.py
```

It records 90 random materialized-token controls covering 7,200 events;
17 comparisons against all 120 relative keys at size 5; explicit Hall
reservation/rejection examples; 60 return-domain cases checked against
611 literal rank words; and the complete blind 11-card recovery. Neither
the true codebook values nor numerical plaintext are supplied to that
recovery; only the support bound 4 is supplied. The output has LF newlines
and no elapsed-time fields. Typical default runtime is about one second.

The independent holdswap reviewer additionally compared 188 complete
small key searches against literal enumeration, checked 300 return-domain
cases and 14,416 literal words, and materialized all 177 events of the
11-card training and withheld streams. No remaining correctness issue was
identified. Those checks are independent review evidence; the default
producer's controls and counts are stated separately above.

`results/adjacent_lazy_attempts.json` preserves nine optional original
records and their temporary-file SHA256 values. Original source hashes
remain inside each record; the first two measurements preceded Hall and
degree ordering. Timing is archived evidence and is never regenerated by
the default. Replay its three saved SAT records with:

```text
python scripts/adjacent_lazy_decoder.py --replay-result results/adjacent_lazy_attempts.json
```

This stdlib replay regenerates the declared plants and literally checks
the saved candidate keys, training equalities, priors, and held-out
predictions. It checks that the six unknown records contain no candidate
or negative claim; it does not reexecute their bounded searches. To run a
new bounded positive search, choose a separate output path:

```text
python scripts/adjacent_lazy_decoder.py --mode search --case small --node-limit 100000 --solution-limit 1000000 --output SMALL.json
python scripts/adjacent_lazy_decoder.py --mode search --case plant --node-limit 100000 --output PLANT.json
```

The actual nine-message solve objective remains open. Unique small-key
recovery validates the search method; it does not pass the 83-card gate.
