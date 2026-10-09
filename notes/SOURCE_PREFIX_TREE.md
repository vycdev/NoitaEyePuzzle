# Exact source-prefix compatibility across reset ciphers

The public `lumikki` association motivates the already archived Finnish Grimm
anthology. It does not select a language, edition or key. The earlier
[whole-archive test](WHOLE_FINNISH_SOURCE.md) used a first-trio prefix condition
and additional plaintext equalities inferred conditionally from later
isomorphs. This test uses only complete shared-prefix relationships.

## Family and falsifier

Each record begins at the same full state. On a plaintext unit a in state s,
the encoder emits exactly one ciphertext symbol f(s,a), then updates by a
fixed deterministic rule. At every reachable state, f(s,.) is injective on
legal inputs. State size, transition rule, key, and output labeling are
otherwise arbitrary. This is next-input reversibility, not merely eventual
decodability of a complete block. Record-dependent resets, homophonic random
choice, inserted/deleted units, and delayed output are not silently included.

For two messages, equal input prefixes produce equal states and outputs.
At their first differing input, the states are still equal, and injectivity
forces different outputs. Therefore their longest common prefix lengths
(LCPs) agree exactly, including when one message ends inside the other.
This quantifies over every encoder/key in the stated family. It never infers
identical plaintext from a later ciphertext isomorph. The prefix principle
is elementary and already used partially in the previous source test; no
community-first mathematical result is claimed here.

Choose one complete source window per message, with the same unit length as
its ciphertext body. All 28 pairwise LCPs of the eight chosen windows must
equal the ciphertext LCPs. A missing assignment rejects this source/framing
intersection for the whole stated encoder family. It does not reject Finnish,
Grimm, another edition, or ciphers with different units or resets.

## Exact finite source search

Compress the ciphertext prefix trie at branching and terminal nodes. For
subtree T and required prefix length k, retain a map from each literal source
prefix of length k to one complete offset witness for T. A leaf of length L
admits every offset i with i+L <= source length, indexed by its first k units.

At an internal node of depth d, get each child's domain at length d+1.
For each literal length-d source prefix z, connect a child to character a
when it has a witness beginning with z+a. A bipartite matching must assign
distinct next characters to all children. Combine those complete witnesses;
their message-ID sets are disjoint. A terminal at the internal node may reuse
any descendant's offset for its shorter window. Duplicate complete ciphertext
records share a terminal and may reuse a source offset.

Inductively, each child witness satisfies its internal pairs. Distinct next
characters under the same z make every cross-child LCP exactly d. This also
proves completeness: every valid assignment induces such a matching. No
internal node denotes a fixed physical source occurrence; only the leaf
offsets are variables. Consequently one witness per literal prefix suffices
for a parent's existential test. Project accepted prefixes to length k.

The result records domain counts and one deterministic witness if any exists.
That witness is an arbitrary feasible selection, not the best or most likely
text, a uniquely recovered source assignment, or an encoder. Passing alone
does not authorize known-plaintext recovery on those selected excerpts.

## Frozen inputs and controls

Use only the existing first-eight marker-omitted packet and the existing
Gutenberg 45046 bytes, at their recorded hashes. The full anthology includes
paratext and cross-boundary windows. Apply exactly the earlier `finnish_letters`
normalization: uppercase, keep A-Z and U+00C5/U+00C4/U+00D6. No spacing policy,
accent folding, different book, reordered units or extra isomorph constraints
will be tried after this result. This is retrospective reused-data analysis;
all-nine public facts are exposed and no ninth holdout is claimed.

Before these inputs are opened, freeze source, protocol and budgets. Controls
compare existence and every returned witness with direct Cartesian enumeration
on all binary sources through length 5, all ordered pairs of binary records
through length 3, and all ordered triples through length 2. They include empty
records, duplicates and records ending at internal trie nodes. Separately check
the LCP invariant on all two-state, two-input, two-output machines with
statewise injective outputs and arbitrary transitions, both reset states, and
all word pairs through length 3. The protocol fixes the exact counts and caps.

Any control failure/cap prevents the actual screen. Any actual cap is UNKNOWN,
not exclusion. The root owns implementation; reviewers are read-only on named
files, then the two explicitly allowed inputs. No private fixtures, ninth raw
message, language score, cipher solver or historical truth artifacts are used.

Reproduction (Python standard library):

```text
python scripts/source_prefix_tree.py controls
python scripts/source_prefix_tree.py screen
```

The script refuses to overwrite receipts and checks its frozen source hash.
Full source contents and candidate excerpts are not copied into results;
offsets, lengths and hashes are sufficient to replay a witness.
