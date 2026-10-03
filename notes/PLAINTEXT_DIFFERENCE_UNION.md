# Plaintext-difference graph compatibility

The first eight Eye bodies pass two necessary graph tests for one common
function of neighboring plaintext-rank differences. Both fixed queries return
`FOUND_WITNESS`, and independent literal-set verification accepts their
witnesses. ROOT's accepted aggregate is `NECESSARY_NONEMPTY`. This supplies
neither a common inverse table nor plaintext; all nine messages remain unsolved.

The [public certificate](../results/plaintext_difference_actual_certificate.json)
preserves the complete input receipts, graphs, captured searches and independent
audits. Its SHA256 is
`ec7b5d48399724e78f93f71cde0039834fc2b466281d13c6420870ccf934f74f`
and its size is 507,661 bytes. ROOT's accepted independent terminal has SHA256
`8dbc6a6e2419ef3fec38c02a99ac1c3ab68d991deeacb525e86e88a990904b5b`
and size 6,013 bytes.

## Fixed hypothesis

For interior events i>=1, with arithmetic modulo 83:

```text
c_i = f(q_i-q_(i-1))
Q = {0,33,34,...,58}
```

Q is the space/uppercase ASCII rank book after subtracting 32. One common
deterministic function f applies to every body. A common nonzero affine
recoding of Q can be absorbed into f. Each body's first output is exempt
because its previous-memory seed may be unrestricted; its first plaintext
rank q_0 still belongs to Q.

Unlike the sum channel, Q-Q covers all 83 residues. Cardinality alone cannot
exclude this difference channel. A fresh census finds all 83 ciphertext
labels among the first-eight interior outputs, so any compatible f must be
onto and hence bijective. Visible label numbers remain identifiers, not
assigned plaintext-rank coordinates.

## Two necessary graph predicates

Differences 26..32 can only end at rank 0. Their seven output labels therefore
have all successors contained in f(Q), at most 27 labels. None of the seven
labels belongs to f(Q), so there is no edge between selected labels.

Differences 51..57 can only start at rank 0. Their seven labels similarly have
all predecessors contained in f(-Q), at most 27 labels, and no internal edge.
For successor rows and then predecessor rows, the necessary predicate is:

```text
There exist seven distinct labels C such that
C intersects union(rows[c] for c in C) in no labels,
and that union has size at most 27.
```

The tests treat the two sets separately. They do not impose their mutual
disjointness, a shared inverse f, or whole-rank-word feasibility. Two passing
witnesses establish only this relaxation. A complete rejection in either
orientation would exclude the declared model under the fresh input premise;
a capped search would supply UNKNOWN. Neither possibility is a decoding.

## Retained data and accepted outcome

| Fixed scope | Count or outcome |
|---|---:|
| Bodies / separate resets | 8 |
| Body emissions | 914 |
| Interior outputs, each `body[1:]` | 906 |
| Distinct pooled interior labels | 83 |
| Adjacent interior-pair occurrences | 898 |
| Successor predicate | `FOUND_WITNESS` |
| Predecessor predicate | `FOUND_WITNESS` |
| Accepted aggregate | `NECESSARY_NONEMPTY` |

The bodies are East1, West1, East2, West2, East3, West3, East4 and West4.
The reader provides 906 adjacent body edges, but each body's first edge
contains an exempt first output. Graph construction retains current indices
2 through L-1, giving 898 occurrences. It includes every label row, even a
zero-degree row, and excludes cross-reset and wraparound edges.

Both queries use canonical label order and a fixed 500,000-node cap. Both
run during normal completion, without a crop, frequency selector, adaptive
cap or equal-plaintext template. The producer preserves a full witness or
complete cut record; a capped outcome preserves only a compact UNKNOWN
summary and never licenses exclusion.

The independent post builds both complete graphs directly from freshly parsed
body rows using ordinary sets, rather than the producer's edge-filter/mask
construction. It compares every row and metadata field. The independent
predicate checker reconstructs each saved witness's selected labels and
union from these rows. It does not rerun the owner's DFS or interpret captured
visit counters as an execution trace. ROOT accepts the saved proof and process
chains without reopening raw input or rerunning scientific functions.

## Fixed calibration and boundaries

Before actual admission, an independent calibration accepts nine predetermined
cases: four five-label graphs, three abstract 83-label graphs, one fixed cap
graph, and one fresh known difference-channel plant. The four tiny graphs are
also checked against all 40 two-label subsets. Eight cases retain full generic
records; the cap case retains a compact UNKNOWN summary and supplies no
nonexistence claim. The cap traversal is not independently replayed.

The known plant uses `f(d)=17*d+9 mod83`, first memory seed 7, and the rank
prefix `[33,34,0]` followed by all 729 ordered Q pairs. Its 1,461 emissions
give 1,460 interior outputs and 1,459 graph-pair occurrences. Its first
36-to-26 output edge must be omitted: including it would apply the theorem
to an exempt first output. Independent generation and full graph comparison
check this boundary before either actual query is admitted.

Trial and independent post each consume a fresh exclusive marker before
custom scientific code or input access. The complete 3,714-byte raw envelope
is integrity-hashed, including opaque ninth-record bytes; only the header and
first eight physical records enter UTF-8, CSV and integer decoding. No ninth
numeric payload, key or plaintext is recovered. Final bounded source/input
seals and handle closure precede successful publication. Records are bounded
by 8 MiB and whole-stage traced Python memory by 512 MiB; resource or provenance
failures yield consumed UNKNOWN without retry.

## Portable preservation

The [checkpoint archive](../data/generated/plaintext_difference_checkpoint_archive.json)
preserves 54 members: the union of 19 scientific sources, two driver reviews,
eight ROOT source helpers, both stages' 24 authority/result records, and the
public certificate. It contains 1,550,190 decoded bytes, 19 Python sources and
five opaque numerical bodies. No raw CSV, private fixture, native dependency
or cache is packed.

The archive is 2,076,837 bytes with SHA256
`e86648f66d3f35d72b6320e28e1fd8da9d81cf7415a68eeb37d28037dee15a3d`.

```text
python scripts/plaintext_difference_checkpoint_archive.py
```

This default command passes `PASS_BYTE_UTF8_AST_INTEGRITY`. It checks byte
extents, SHA256, canonical archive encoding, UTF-8, Python AST syntax and both
small-authority descriptor chains. The calibration/actual trial and post
records, plus the public certificate, remain opaque UTF-8 bytes. No scientific
module, graph search or arithmetic proof is executed. The checker accepts no
extraction option. Its source is 35,155 bytes with SHA256
`ea63e13f0e38e73cb18f696ee4a333d3b170b35ce27fa6bd4b184e10e9a7547b`.

The remaining task is to recover a concrete mechanism and encoded content,
then independently decode all nine messages. These two graph witnesses do
not establish that mechanism.
