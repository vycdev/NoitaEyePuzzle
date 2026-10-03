# Four offset-affine shuffle exclusions

All four remaining affine actions in the original 337-shuffle menu are
excluded by independently checked necessary constraints. Combined with the
[82 zero-offset test](MODULAR_SHUFFLE_EDGES.md) and its
[m=50 coordinate contradiction](MODULAR_SHUFFLE_M50_FULL_KEY.md), this excludes
all **86 affine actions in that menu** under the fixed rank book, body clock
and common-key/reset premises. It does not exclude every possible affine
offset, the other 251 nonaffine menu actions, or other cipher mechanisms.
The nine Eye Messages remain unsolved; no key or plaintext was recovered.

The [public certificate](../results/affine_shuffle_edge_four_certificate.json)
preserves the four branch witnesses, independent audits and controls. Its
SHA256 is `b32aa82ed25d1e4969114185a5b93bb6ef5cdd446d9c2c70dfb185ade47d0418`
and its size is 47,137 bytes.

## Fixed actions, alphabet and clock

The deck has 83 distinct cards. Emit the card at rank q, rotate left by q,
then pull the snapshot through `B[p]=(m*p+b) mod83`:

```text
new_D[p] = rotated_D[(m*p+b) mod83]
```

The fixed book is exactly `Q={0,33,34,...,58}`, representing space and
uppercase ASCII after subtracting 32. Each of the eight bodies starts from
the same unknown initial deck. One leading marker stays text and is omitted
from the body; no marker action is inferred. The first body emission has
index 0. All 914 body emissions and 906 interior adjacent edges are retained,
with the index reset for each body. No crop, wrap or cross-message edge is
added.

| Retained original menu action | m | b | Repeat rank h | Allowed interior ranks |
|---|---:|---:|---:|---|
| `move_top_to_82` | 1 | 1 | 82 | Q |
| `reverse` | 82 | 82 | 82 | Q |
| `interleave_cut41_first1` | 42 | 41 | 1 | Q |
| `inverse_interleave_cut41_first1` | 2 | 1 | 41 | Q without 41 |

If x(c) is card c's unknown initial coordinate, every interior event i>=1
necessarily obeys

```text
x(c_i)-x(c_(i-1)) = m^(i-1)*(m*q_i+b) mod83.
```

The immediately repeating rank is `h=-b/m mod83`. The selected adjacent
ciphertext labels never repeat, so only h is removed from Q. **Interior
rank 0 remains allowed for every action.** This test does not collapse
spaces. It uses no first-rank equation, head anchor, coordinate gauge,
equal-plaintext template, language model or scale fit.

The trial executes only the original menu's two owned definitions and
compares each complete 83-entry pull vector with its retained menu entry.
The independent post holds that source as provenance and checks the saved
vectors against the literal affine formula and fixed names. It does not
independently reexecute the original menu construction.

## Necessary graph layers and four proofs

For each observed ordered pair a,b, intersect the allowed differences from
every edge site and the negatives required by reverse observations. These
original domains are S0. Every action produces 1,430 observed oriented
relations from the complete 906-edge input. An empty S0 domain is a direct
contradiction.

Otherwise one simultaneous triangle pass intersects each domain with
`S0(a,c)+S0(c,b) mod83` for its observed common neighbors. Both operands
always come from untouched S0; there is no iterative closure. Finally,
distinct neighbors of one root require distinct differences: a deficient
domain union or two identical singleton domains contradicts the common
bijective coordinate map. There is no matching or key search.

| Action (m,b) | Accepted contradiction | Saved witness |
|---|---|---|
| (1,1) | Empty triangle projection | Pair (19,43); centers 18,26,47 |
| (82,82) | Duplicate singleton differences | Root 14; neighbors 60,78 |
| (42,41) | Empty direct domain | Pair (21,60) |
| (2,1) | Empty triangle projection | Pair (13,62); centers 9,26,31,37,48,49,64 |

For example, the second witness forces equal differences from root 14 to
two distinct cards, hence equal initial coordinates for cards 60 and 78.
The triangle witnesses identify the original-domain projections whose
intersection is empty. Each witness is necessary for every possible common
initial deck, rather than a failed attempt to find one.

The independent checker freshly parses the selected input and reconstructs
ordinary sets. It checks each saved contradiction with Cartesian modular
addition and literal cardinalities, without importing the producer core or
trusting its counters. The four actual proofs use 13,135 scalar pair
additions; actual proofs plus controls use 279,047. The sole trial and
independent post both exit 0, and ROOT acceptance binds their actual process
terminals to the saved receipts. All four are excluded; no branch is a
candidate key.

## Fresh controls and input boundaries

Eight fixed known-key positives use the identity deck and
`D0[p]=(17*p+9) mod83` for each action, with 128 emissions per case. The first
rank is 0; interior ranks cycle through the ascending Q without h. These
streams contain eight first-zero and 40 interior-zero selections. Every true
coordinate difference survives S0 and the triangle revision, and every
positive returns NO_EXCLUSION. The known maps are checked after inference;
they are not supplied to its graph predicates.

Four fixed negatives comprise three bidirected triangles and a
17-neighbor star with only 16 possible differences. They contain 52 abstract
edge requirements in total, not complete-message fixtures. The independent
post regenerates all eight positives by transporting old slots through
`m^-1*(p-q-b) mod83`, and reconstructs all four negative witnesses.
Known-key survival calibrates soundness; it is not unknown-key recovery.

The exact 3,714-byte CSV envelope is hashed completely, including opaque
ninth-record bytes. Only its header and first eight physical records enter
UTF-8, CSV and integer decoding. Each scientific process consumes its own
exclusive marker before custom code, controls or input access. Held sources,
authorities and input pass final bounded extent/hash/identity checks and
handle closure before result publication. The scientific stages enforce a
512 MiB traced-memory ceiling and bounded output records. Resource or
boundary failure supplies UNKNOWN, not an exclusion; consumed attempts are
not retried.

## Portable preservation

```text
python scripts/affine_shuffle_edge_four_checkpoint_archive.py
```

The [archive](../data/generated/affine_shuffle_edge_four_checkpoint_archive.json)
contains 30 exact members: 469,773 decoded bytes, including 10 Python
sources. Its outer size is 631,918 bytes and its SHA256 is
`efdc141d80a43b4e824e84e53e85fd3c7f855784298ca6d8f9e857ae71b5dc53`.
No raw CSV, private fixture, native dependency or cache is included.

The default checker verifies canonical archive bytes, hashes, extents,
UTF-8, Python AST syntax and small authority/descriptor links. Its outer and
total decoded limits are 8 MiB; sources and authorities are limited to
1 MiB. The trial, post and public certificate bodies remain opaque UTF-8
bytes: the checker neither interprets their numerical JSON nor replays
arithmetic proofs or scientific code. It offers no extraction option.
This preserves the accepted evidence; decoding all nine messages with an
independently verified mechanism remains the active goal.
