# Matching and wholebody paths for common plaintext differences

The first-eight study returns `UNKNOWN_FIXED_MODEL`. It provides no inverse
key, plaintext candidate or complete exclusion. The independent post-check
confirms the incomplete result's shape and scope. All nine Eye Messages
remain unsolved, and the solve goal remains active.

## Conditional model and search

The model is one common function of neighboring plaintext-rank differences
modulo 83, with `Q={0,33,...,58}`. That rank book represents uppercase letters
and space under the proposed rendering `chr(q+32)`; its use is a hypothesis.
Fresh support for all 83 interior output labels makes the common function a
bijection under these premises. The search begins with every residue allowed
for every inverse label and every Q rank allowed at every body position.

The selected eight bodies contain 914 rank positions and 906 interior outputs.
Each body has a separate unrestricted first seed. The first output has no
interior difference equation. The search uses no cross-body or wraparound
edge and permits zero interior differences. The actual ninth message remains
outside numerical decoding.

The [search design](PLAINTEXT_DIFFERENCE_MATCHING_PATHS.md) combines exact local
ternary support, full AllDifferent matching support, and conditional wholebody
paths. A conditional path fixes every occurrence of one cipher label to one
candidate inverse value while relaxing the remaining labels. A candidate
without such a path is impossible in a complete inverse assignment. Search
branches on inverse values from copied parent domains.

A positive result would require a complete inverse permutation, all rank
words and separate first seeds, followed by independent literal reencoding.
A complete exclusion would require every child in the compact search tree
and independent reconstruction of every contradiction. Exhausting a work
limit discards the partial tree and witness and returns UNKNOWN.

## Validation and preserved evidence

The paired calibration passed 11 abstract controls and 16 independent verifier
calls. Independent literal oracles checked 2,808 candidates. Four mutations
exercise a missing deeper child, a stale parent domain, an altered positive
first seed and an UNKNOWN record with a false proof flag. These checks
establish behavior on the declared controls; they recover no Eye plaintext.

The producer ran once on freshly selected first-eight input. The independent
post-check also ran once and rebuilt that input independently. The producer
stopped without a complete proof or witness. Its UNKNOWN record therefore
received a shape check, with both complete-proof flags false; no numerical
exclusion replay was available.

The [actual certificate](../results/plaintext_difference_matching_path_actual_certificate.json)
preserves input scope, fixed limits, producer telemetry, independent audit,
source bindings and captured process exits. The checkpoint archive preserves
the calibration and actual receipts as immutable bytes. Its portable command
checks bytes, UTF-8 and Python syntax only, without running the search:

```powershell
python scripts/plaintext_difference_matching_path_checkpoint_archive.py
```

The [next SOURCE proposal](PLAINTEXT_DIFFERENCE_ZERO_CLASS.md) combines an exhaustive zero-label partition with
fresh rigid-neighbor constraints and exact difference-class branches. It
requires its own source review, abstract controls and admission before use.
This closed UNKNOWN attempt is not rerun or given a larger cap.
