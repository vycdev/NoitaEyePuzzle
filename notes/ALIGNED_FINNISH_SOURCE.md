# Finnish anthology compatibility with the full aligned profile

This is one source-compatibility test for the already studied Gutenberg 45046
archive. The `lumikki` association motivates checking that existing lead; it
does not establish its language, edition, source or key. The new input constraint
is the [exact aligned profile](ALIGNED_HOLD_PLAINTEXT.md), not guessed later
isomorph plaintext. All prior source and ciphertext observations are reused.

## Fixed family and source

The family emits a selected card, swaps it with a fixed hold, and applies one
common base permutation fixing the hold. All bodies share one initial deck and
reset. Characters map injectively and stationarily to selectable positions.
Every initial deck, hold, base permutation, selector inventory and character
assignment is quantified; none is searched or recovered here. The profile
therefore fixes character equality **and inequality within each aligned column**.
It supplies no equality between different columns.

Use E1, W1 and E2, the same first trio used in the earlier archive investigation,
with complete marker-omitted lengths 98,102,117. Test every aligned pair column.
This is a necessary condition for all eight or nine records sharing this source
law. A surviving trio is only compatible with the profile, not the full cipher.
A missing trio rules out this source/framing intersection for the whole stated
family; it does not rule out Finnish, other books or other deck ciphers.

The exact original archive is `data/raw/gutenberg_45046_finnish.txt`, SHA256
`b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`.
Use the single prior `finnish_letters` normalization: UTF-8 decode, uppercase,
keep A-Z and U+00C5/U+00C4/U+00D6. Every complete contiguous window is allowed,
including paratext, overlapping windows and cross-boundary material. An offset
may be reused if the constraints permit it. No spaces, accent folding, story
selection, revised wording, different source or marker policy will be added.

The earlier [whole-archive test](WHOLE_FINNISH_SOURCE.md) imposed conditional
isomorph equalities. The [prefix test](SOURCE_PREFIX_TREE.md) used a broader
reset-encoder family and ignored all post-divergence relations. This test uses
the complete aligned profile under the narrower fixed-hold family. Neither
older outcome is silently promoted into its result.

## Complete finite search

Derive the all-three-equal initial prefix length k from the saved profile.
Index all offsets with a complete shortest-length window by their literal
length-k source prefix. Per record, retain only offsets with its full length
available, and bucket those offsets by their character at k. If the record ends
at k, use a sentinel and impose no nonexistent column-k pair constraint.

Enumerate bucket triples whose defined column-k equality predicates match.
Enumerate every Cartesian product of their offset lists and test all remaining
pair columns, in fixed pair/time order. The shared prefix and bucket test cover
earlier columns exactly. Every valid triple has one indexed prefix and one
admissible bucket triple, proving completeness. Requiring at least two source
occurrences when a column-k inequality exists is a safe indexing optimization;
all otherwise unique prefixes remain allowed when no such inequality exists.

Record complete candidate/survivor counts and aggregate first-failure columns.
Keep at most the first successful offset witness, with window hashes and no
plaintext dump. No ranking, language score or physical key fit is performed.
The witness cannot be called decoded plaintext or used to bypass recovery gates.

## Controls and caps

Freeze source, note, packet hashes, decisions and budgets before execution.
Compare the indexed search against direct Cartesian enumeration for all binary
sources through length five and all ordered triples of nonempty binary records
through length two. Add all ternary sources through length four and all triples
of one-character records so three distinct branch characters are exercised.
Check normalization explicitly, including the inherited uppercase expansion.

Any control failure or 45-second cap prohibits archive access. The actual run
has a 60-second budget and a 100,000-candidate-triple cap after the exact prefix
and branch filter. Any cap means UNKNOWN, with no extension or rescue variant.
This tests a family-level necessary property against one fixed source law;
it is not unknown-key recovery, a planted-key capability claim or a holdout.
No ninth raw message, new language corpus or private fixture is used.

```text
python scripts/aligned_finnish_source.py controls
python scripts/aligned_finnish_source.py screen
```

Python standard library only. Root owns this note, the script and
`results/aligned_finnish_source_v1/`; reviewers are read-only on exact paths.
The producer refuses to overwrite receipts. The frozen source profile remains
unchanged, regardless of the archive result.
