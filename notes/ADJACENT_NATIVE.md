# Optional native fixed-prior baseline

The C++17 port reproduces the committed fixed-Q lazy search, including its
traversal order and every search counter. The frozen 83-card calibration remains
**unknown** after 100,000 visited nodes; there is no Eye attempt or larger search.
Its isolated sequential wall measurements were 7.200862 seconds for Python and
0.448964 seconds for the native process, approximately 16.0 times faster in this
one measurement. Native timing includes process startup; compilation is separate.
This is a host measurement, not a general throughput guarantee.

`scripts/adjacent_lazy_native.cpp` accepts a whitespace ASCII instance consisting
only of N, the frozen allowed-rank set Q, the common-first head policy, node and
solution limits, training ciphertext streams, and indexed equal-rank windows.
It has no JSON parser, fixture generator, planted key, plaintext, seed, withheld
stream, or truth metadata. The Python wrapper explicitly selects these public
fields before serializing them. Plant truth is inspected only after inference.

The port uses two portable `uint64_t` words for masks, heap-backed domain vectors,
and concrete initial-slot token decks. Trie insertion order, equality union
direction, sorted two-gap constraints, propagation queue order, smallest-ready
node processing, candidate token order, ready equality filtering, Hall subset
order, and MRV/occurrence/degree/card tie breaks match Python. Domain reductions
have the same accounting, including not counting a direct rank singleton as a
propagation reduction. It retains the literal terminal-completion and node-limit
checks. There are no learned clauses, latent child relations, return-word
automata, hidden-support constraints, or new branch ordering in this port.

For common-first normalization, the observed first card has initial token zero
and its virtual rank-zero emission is skipped after the corresponding swap.
The unknown physical head remains free: each recovered cycle expands through
all first ranks permitted by Q. The normalized first rank must be independent
of the other rank classes and two-gap relations. Ordinary instances have fully
unknown physical initial orders and allow rank one at the first event. Rank one
is excluded after the first event by the same no-repeat condition as Python.
There is no inferred physical head or plaintext supplied to native inference.

The optional archive records 37 tiny and boundary controls. They cover N3 through
N6, priors excluding zero, allowed first rank one, ordinary free heads,
common-first head alternatives, empty priors, exhausted terminal permutations,
and node/terminal limits. Every status, stop reason, metadata field, solution,
and all thirteen counters match Python. The 35 exhausted controls also match
complete literal initial-key permutation sets. The other two controls stop at
their declared limits. Archived key replay materializes 10,807 training events
over all permitted heads.

The N11 fixed-prior plant uses the predeclared Q={0,2,4,7} fixture, not a true
codebook revealed to inference. All 53 search nodes match Python; the unique
physical key predicts all 31 events of the wholly withheld stream.
That message shares one ciphertext prefix event with training, leaving 30 new
events. Native startup dominates this tiny case: 0.009672 seconds native versus
0.004418 seconds Python. The unknown-K4 fixture is outside this fixed-Q port.

The N83 fixture remains the frozen seed 8305102 prefix-matched plant with
Q={0,33,...,58}. The eight training streams have 914 events and 825 trie edges,
with ten equality windows covering 122 suffix columns. The ninth stream has
113 wholly withheld events, including 20 shared prefix events and 93 new events.
Its truth is used only for post-inference validation; there is no candidate to
validate in this bounded run. Native and Python both record:

| Counter | Both implementations |
|---|---:|
| Search nodes | 100,000 |
| Assigned-card branches | 10,546 |
| Singleton-card assignments | 2 |
| Processed trie edges | 122,331 |
| Domain reductions | 96,472 |
| Pruned states | 89,452 |
| Maximum assigned cards | 51 |
| Maximum frontier | 5 |
| Hall reductions | 5 |
| Hall rejections | 0 |
| Ready-class reductions | 0 |
| Return-domain reductions | 0 |
| Terminal permutations | 0 |

The port compiled and linked with the already installed clang 21.1.8 targeting
x86_64-pc-windows-msvc. No compiler or dependency was installed. Build artifacts
are ignored under `scratch/adjacent_cpp_probe`; the native source uses portable
C++17 standard-library facilities and has no Windows API dependency. The input
format permits 2..83 cards and at most 16 streams; Hall enumeration remains
exponential in the number of exposed stream frontiers.

Commands:

```text
python scripts/adjacent_lazy_native.py --mode compile
python scripts/adjacent_lazy_native.py --mode controls --output scratch/adjacent_cpp_probe/native_controls.json
python scripts/adjacent_lazy_native.py --mode benchmark
python scripts/adjacent_lazy_native.py
```

The default command only replays the saved optional archive using Python's
standard library. It checks exact public ASCII input hashes, native stdout
hashes and parsed results, saved Python comparison records, complete tiny key
sets, literal key replay, and N11 withheld prediction. It does not compile or
reexecute the archived searches, and it does not independently reproduce their
timing or all counters. Timing and original compiler telemetry are preserved in
`results/adjacent_lazy_native_attempts.json`; this is an optional archive rather
than a deterministic generated result. A fresh benchmark intentionally replaces
that archive with new measurements.

Frozen source SHA256:
`3ff0b6093112a5d443e944178af8a71e26545cf1383ec01aa70686bdb7ea43ce`.
Frozen wrapper SHA256:
`439ca57a7d51a37539b9259b57aa16f162d483fc08f0cbb17cdcad0200558ee3`.
Optional archive SHA256:
`4338411fffcdd645793297e367417cfa9541e42b08b50eceb5721da1f7767782`.
