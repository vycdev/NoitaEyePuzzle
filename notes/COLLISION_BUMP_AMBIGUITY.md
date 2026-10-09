# Collision repair loses a decoding bit

This audits the exact `enc_pt_p4_fix` function in the
[pinned public H6 implementation](https://github.com/GarethLowe/Noita-Eyes/blob/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/tools/h6_hybrid.py).
Its sum uses the current and previous plaintext symbols and a period-four key,
modulo 83. When the raw output equals the preceding ciphertext, the function
increments it by one. This guarantees no adjacent ciphertext repeats, but
the full 83-symbol version has no unique ciphertext-only inverse. This does
not identify an Eye mechanism or exclude a separately restricted source language.

## Exact inverse count, all keys and lengths

Allow any modulus N>=2, any known key schedule k_i, and any fixed known
initial previous plaintext a. The first output has no preceding ciphertext
and is never repaired, exactly as in the source's `prev=None` initialization.
The source uses a=0. For later outputs:

`raw_i = p_i + p_(i-1) + k_i (mod N)`

`c_i = raw_i + [raw_i == c_(i-1)] (mod N)`.

For any repeat-free ciphertext, let J count positions i>=1 with
`c_i = c_(i-1)+1 (mod N)`. At each such position the raw value may be either
c_i or c_i-1. At every other position it must be c_i. Choose a bit epsilon_i
at each of the J positions and put all remaining bits, including epsilon_0,
to zero. The unique inverse for those choices is

`p_i = c_i - epsilon_i - p_(i-1) - k_i (mod N)`.

If every residue is an allowed plaintext symbol, every choice is valid and
re-encrypts exactly. The first differing correction bit gives a different
plaintext symbol, so distinct choices cannot duplicate a full plaintext.
There are therefore **exactly 2^J plaintexts for each fixed key and reset**.
Later output cannot resolve this ambiguity; it is an ambiguity of whole strings.

For an explicit all-key collision, start two plaintexts with the same zero.
Put u=k_0-k_1 and v=u+1 modulo N. Follow that first symbol with opposite
alternations u,v,u,v,... and v,u,v,u,... . At the second symbol one stream
is repaired and the other is not; their outputs coincide. Every later
adjacent plaintext sum is u+v in both streams, proving identical ciphertexts
for every length at least two. This construction uses the source's a=0 reset.

## Restricted alphabets and observation boundaries

For a fixed allowed rank set P, the next-symbol map is injective at every
possible state exactly when P contains no two neighbors on the N-cycle.
The bump merges just one pair of adjacent raw values; translating P by the
previous plaintext and key preserves adjacency. The largest universally safe
set has floor(N/2) ranks: at N=83, at most 41. With such a set, a known reset
and known key give stepwise unique decoding.
Each chosen rank forces its successor to be unchosen, giving the upper bound;
alternating ranks attain it, with one extra gap when N is odd.

An adjacent pair in a restricted P does not by itself prove that its collision
state is reachable under a particular key/reset. Once reachable, alternating
the two neighboring ranks extends the collision indefinitely. Language rules
can forbid such strings; those restrictions must be supplied separately.
An observed final plaintext-dependent state could also distinguish candidates.
Neither is supplied by the repeat-avoidance rule itself. A known key alone
does not fix full-alphabet ambiguity. No claim is made about unknown relabelings,
different repairs, extra output or all possible arithmetic ciphers.

## What the existing Eye counts imply

The [earlier local audit](COLLISION_PERIOD.md) already records opportunity counts
`1,1,0,0,1,2,2,1,2` for the nine marker-removed bodies, totaling ten. Under
that framing, known per-body resets, and unbumped first outputs, the full-alphabet
model has **1,024 distinct numeric plaintext collections per fixed shared key**.
This is an algebraic consequence of old counts, not a new packet test or a
claim that any collection is natural language. No actual Eye body is read or
decoded by this checker. The previous small-codebook exclusions remain separate.

## Verification and reproduction

Before running controls, freeze source hashes, a 45-second control budget,
all finite cases, the literal 83-symbol witness and historical count provenance.
Enumerate every plaintext, reset and length-L key schedule for (N,L)=(2,4),
(3,4),(4,3). Compare complete encoder preimage sets with the inverse formula.
Test every restricted support for N=2..8 against the adjacency criterion.
Finally compare the witness with the isolated, inspected public encoder
function; do not run its imports, real-text battery or data loader.

Root is the sole writer. Reviewers own no paths and use only named source,
note and receipt files. All tests are visible synthetic algebra checks, not
blinded key recovery. Python >=3.10, standard library only:

```text
python scripts/collision_bump_ambiguity.py --fetch-source
python scripts/collision_bump_ambiguity.py
```

The optional first command restores the one hash-pinned public source into
ignored `generated/`; no fetch is needed when it is already present. The
source manifest, frozen protocol, compact result and independent review live
in `results/collision_bump_ambiguity_v1/`. The general proof is essential;
finite checks alone do not establish the all-key, all-length statement.
