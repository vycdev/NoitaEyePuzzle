# Hold-fixed common-base inference

No Eye decoder or plaintext was recovered. This experiment implements an exact
restricted deck mechanism, recovers an arbitrary planted 83-position key, and
produces independently checkable **conditional** Eye contradictions. Its sparse
Eye-matched key-recovery calibration remains incomplete. A search timeout does
not exclude the mechanism.

## Exact transition and coordinate gauge

`D[q]` is the card at position `q`. One step selects plaintext position `p`,
emits `D[p]`, swaps `D[p]` with `D[h]`, and moves every old position `q` to
`B[q]`. The unknown permutation fixes the unknown distinguished hold:
`B[h]=h`, and plaintext cannot select `h`. The nine fitted streams reset to
one common initial deck and use one common set of plaintext code positions.
Code positions may be any nonconsecutive subset of the other 82 coordinates.

An unknown common initial deck can be gauged to identity. Let
`phi(q)=D_initial[q]`. Then

```text
B' = phi o B o phi^-1
h' = phi(h)
p'_letter = phi(p_letter)
```

The emitted card labels stay the observed card labels. This changes every
position-dependent part of the key together. Fixing the initial deck while
also fixing the hold or assuming positions `1..26` would be an unjustified
restriction. The implementation permits all 83 holds and arbitrary codes.
Independently gauging different message-specific reset decks would not
preserve one common `B`; that broader model is outside this experiment.

The pinned [prior exact common-base solver](https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/scripts/solve_common_base_swap.py)
applies its base before the top swap and allows the base to move the top.
The archived researcher notes describe a calibrated but non-exhaustive
optimizer, rather than an exact exclusion of the unrestricted base. Those
results do not supply an exact exclusion of the present fixed-hold transition.

## Rotation removes the unknown base from state updates

Let `q_t(c)` be the position of card `c` before zero-based step `t` and
`r_t(c)=B^-t(q_t(c))`. Because `B` fixes `h`, applying `B` cancels in this
rotating frame and each step becomes only a swap with position `h`.

The frame coordinate `x_t=r_t(c_t)` is therefore computable directly from the
ciphertext and a candidate hold, without knowing `B`. The decoded instruction
is exactly `p_t=B^t(x_t)`. The ordinary materialized-deck decoder independently
checks this identity when replaying every planted or fitted key.

If two events at steps `t>=u` are assumed to encode the same plaintext, the
permutation's injectivity allows cancellation:

```text
B^t(x_t) = B^u(x_u)  <=>  B^(t-u)(x_t) = x_u
```

This turns the key problem into labeled permutation-orbit distances. It does
not turn equality patterns into plaintext cribs: every nonliteral window
correspondence remains an additional conditional assumption.

## Exact orbit certificates

An equation `B^d(a)=b` places `a` and `b` on one orbit with integer distance
`d`. A spanning tree assigns integer potentials to connected labels. Every
non-tree edge gives a cycle residual. The actual orbit length must divide
the gcd of those residuals. Distinct labels with the same potential modulo
this gcd are therefore forced to coincide, which is impossible. Gcd zero
means no period was forced; equal integer potentials still imply a collision.

The script also recovers `B[a]=b` whenever known potentials differ by one.
If every coordinate is covered by forced successor edges, it recovers the
entire key. This inference is exact and uses only Python's standard library.

Each saved Eye collision contains its actual registered equations, the
integer potentials, cycle gcd, and two distinct labels forced equal. The
certificate is compacted to paths establishing the potentials and a cycle
set generating the gcd. Its verifier rebuilds the rotating-frame equations
from ciphertext and verifies that the zero-residual edges connect every
cited vertex. Arbitrarily assigned potentials cannot pass this check.

## Frozen controls and outcomes

The main recovery control uses seed **8301001**, a random permutation of
82 positions fixing an unknown hold, a randomly shuffled common initial
deck, and 26 arbitrary selected positions. There are nine random plaintext
sequences of 115 symbols. The first eight supply their equal-plaintext
classes, while the ninth is withheld entirely. Neither the base, hold,
initial deck nor code positions are given to inference.

The exact orbit method uniquely recovers gauge hold **63**, all **83** base
entries, and the entire withheld 115-symbol sequence. The recovered key
matches the true conjugated key, rather than merely fitting the observed
training windows. This checks unknown-key recovery at the real deck size.
It uses substantially richer equality supervision than the Eye experiment.

The sparse matched control uses seed **8301002**, the actual nine body
lengths, 26 arbitrary code positions, an arbitrary unknown 83-position base,
and the registered Eye correspondence graph. Only the E4/W4 late30 relation
is supplied to training; E4/E5 late30 is withheld. The long-gap training
relations already imply 14 of that context's columns;
**16 equalities are newly withheld**. The exact graph identifies
the true hold **60** and **64** correct base entries, leaving part of the
key unspecified. The true key independently passes all training, withheld
and support checks. The optional Z3 search with support at most 26 returns
`unknown` after **45,000 ms**, reason `canceled`, under Z3 **5.1.0**.
That is a timeout, not an inconsistency or exclusion. Sparse full key and
held-out recovery have **not** passed the promotion gate.

For the Eye experiment, the initial marker is omitted from each message:
1,027 body symbols total. There are **188** registered conditional training
equalities. The E4/E5 30-symbol late context is withheld. All 83 candidate
holds fail the exact graph: hold **66** is forbidden because the common
first body card is 66; every other hold has a collision certificate.
No small plaintext alphabet is needed for this conditional contradiction.

This proves incompatibility of the stated **common reset, hold-fixed base,
common code positions and registered equal-plaintext correspondences**.
It does not prove that the observed isomorphs are equal plaintext, or exclude
different resets, moving holds, extra swaps, other action permutations,
larger units, or the model when those motif assumptions are dropped. The
sparse calibration failure prevents promoting the search as a generally
calibrated mechanism detector. The certificates themselves are exact algebra.

## Reproduction and optional inference

The deterministic certificate artifact uses no external solver, timing,
runtime identity, previous output or environment-dependent package version:

```text
python scripts/holdswap_search.py --mode certificates --skip-marker --max-symbols 26
```

`results/holdswap_search.json` was regenerated twice and matched byte for byte.
It includes complete planted-key replay, sparse-control inference status and
all conditional Eye certificates. Optional timed solver evidence is kept
separately in `results/holdswap_solver_attempt.json` and is not regenerated by
certificate mode.

The optional exact SMT implementation requires `z3-solver`. It represents
the unknown hold and base as bounded 7-bit values, constrains the base as a
permutation fixing hold, and permits sorted arbitrary plaintext coordinates.
Repeated-squaring tables make powers up to 136 require at most seven array
lookups. The exact graph supplies forced hold and base entries before SMT.

```text
python scripts/holdswap_search.py --mode all --skip-marker --max-symbols 26 --timeout-ms 45000 --solver-path PATH_TO_Z3
```

This writes the separate optional solver artifact by default. The installed
research Z3 package resides in the system temporary folder, not in the
repository or its reproducible dependencies.

An additional actual-model test uses all nine body streams, **zero motif
equalities**, and support at most **27**. It first checks a planted arbitrary
83-position key with a shuffled common reset and the same lengths. The
known positive key passes complete replay and support checks. Its optional
unknown-key search and the Eye search both return `unknown`, reason
`timeout`, at **30,000 ms** under Z3 **5.1.0**. These outcomes are saved under
`unconditional_alphabet_probe` in the optional solver artifact:

```text
python -c "import sys; sys.path.insert(0,'scripts'); import holdswap_search; holdswap_search.unconditional_alphabet_probe(timeout_ms=30000)"
```

This test does not borrow any of the conditional isomorph assumptions.
Unknown results cannot be interpreted as alphabet bounds or exclusions.
