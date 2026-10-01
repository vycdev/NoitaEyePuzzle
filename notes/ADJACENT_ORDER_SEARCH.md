# Blind cyclic-order stochastic search

This bounded attack did not recover either planted key. It supplied no Eye candidate and makes no cipher exclusion. The full-size positive calibration gate therefore remains closed.

The mechanism emits the card at plaintext rank `q`, rotates it to rank 0, then swaps ranks 0 and 1. Its unknown key is an initial cyclic order and a common initial head. In fixed cyclic slots, an observed card `c` at slot `r` emits rank `(r-pointer) modN`, swaps with the card at slot `r+1 modN`, and sets the pointer to `r`. The inverse slot array gives an O(events) decoder. Arbitrary key/head replay is a check of this implementation; it is not evidence that a candidate satisfies its rank alphabet or plaintext constraints.

## Blind inputs and objective

The search receives only training ciphertext, registered suffix-action equalities and a separately declared numerical rank set. It receives no true initial order, individual plaintext positions or withheld ciphertext. The two fixtures are:

| Fixture | Declared ranks | Training | Withheld |
|---|---|---|---|
|N11 diagnostic, seed 8305201|0,4,6,8, fixed before generation|4 messages, 146 outputs, 19 equalities|1 message, 31 outputs|
|N83 prefix-matched plant, seed 8305102|ASCII32 uppercase plus space: 0 and 33..58|first 8 messages, 914 outputs, 122 suffix equalities|ninth message, 113 outputs|

The full fixture is obtained from `adjacent_rotation_bv.load_case('plant','suffix','ascii32-upper-space',True)`. Its literal prefix trie matches the Eye body's prefix trie, so the positive does not have easier independent message prefixes. The declared rank alphabet is not selected from its ciphertext or from its true order.

For each candidate cyclic order, the objective sums squared circular distances of decoded ranks to the declared set and twice the squared circular distance between ranks at each registered equality. It minimizes first-event membership over all common heads using only training first-card constraints. The head affects only first ranks; all later ranks depend only on the cyclic order. This is checked against a literal decoder at multiple heads.

The seeded search uses nearby and arbitrary card swaps, card moves, simulated annealing and perturbed-best/random restarts. Every mutation preserves a permutation and reanchors card 0 to remove the redundant cyclic rotation. The true key and withheld sequence are checked only after selecting a candidate. In particular, a lower objective does not constitute recovered plaintext.

## Results and controls

An initial 8-second N11 trial and 52-second N83 trial produced these results:

| Fixture | Proposals | Initial score | Best score | Rank violations | Equality violations | True cycle/withheld tail |
|---|---:|---:|---:|---:|---:|---|
|N11|148849|564|150|71|17|both fail|
|N83|154653|204269|36121|516|113|both fail|

Both true keys have objective zero, checked after candidate selection. This distinguishes search failure from a contradictory fixture or scoring model. Neither selected candidate satisfies its training constraints. The attack's improvement is insufficient to justify a wider search or an Eye run.

Independent literal rotate/swap encodings and decodings verify 12120 fast-decoder/head comparisons across sizes 5,11,83. All selected candidates also reproduce training ciphertext when their decoded ranks are reencrypted; that arithmetic check deliberately does not promote their invalid rank assignments.

The achieved proposal counts were replayed with the same seeds and explicit iteration caps. Scores and violations reproduced. Candidate cycle hashes, from compact JSON arrays, are:

```text
N11:13ace76e013ca4486f7683e5c337bc399bd3a143919465efe7916aa5e112bd7a
N83:46aa5b7b172ed4e0a602831ee0b9ea24e5a0173ad7cc829815c9888f1828ee61
```

## Reproduction and status

```powershell
python scripts/adjacent_order_search.py --small-seconds 20 --full-seconds 100 --small-iterations 148849 --full-iterations 154653
```

The time caps can end a replay early on a slower machine; the saved actual proposal count discloses that. The JSON is optional timed stochastic evidence, not a deterministic pipeline exclusion. Its timing fields need not reproduce byte for byte. The saved UTF-8/LF artifact SHA-256 is:

```text
d056f0c97d61ce4afa4dbf7b4e1e6b89e230b43aa4619c1b3b3ee541735a6847
```

No Eye search ran. No cyclic order, complete initial key or plaintext was recovered. Failure of this optimizer leaves the adjacent-swap mechanism and other recovery methods unresolved.
