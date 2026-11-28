# Exact zero-double conditions for the Separator16 join

The join reads before advancing. Write (R) for the reader bank, (s) for
the space site, and (M[d]) for the source site carried into destination (d)
by the move **after** unit advance. This is the row representation used by
the join. A physical card at (p) moves to (p-1) on an ordinary read and
to (M^{-1}(p-1)) on a space read. All sites are cyclic. Step 2006's
coordinate gauge lets any nonzero advance on 83 sites be expressed this way.

| Adjacent plaintext cells | Exactly when their glyphs repeat |
| --- | --- |
| Letter then letter | The second reader is one site below the first. |
| Letter then space | The letter reader is at (s+1). |
| Space then letter | (M[d]=s-1) at the second reader (d). |
| Space then space | (M[s]=s-1). |

The last row matters because the tree generator joins independently sampled
fragments and can put two spaces together. For a particular text, applying
the table only to the pairs present is necessary and sufficient. A reader
pair absent from the text may coexist with zero doubles. The task's (N)
is the stronger, source-independent practice sub-family. All 27 sites
are pairwise non-adjacent and (M^{-1}(s-1)) is outside all 27 readers.
Full bank separation also forbids a letter at (s-1). That extra
restriction is part of (N); the general no-double rule for a space read
uses the moved destination. An exact-width move can satisfy (N) while
moving (s-1), provided its destination is unoccupied.

The join and the step 1966 practice generator reset at the start of each
message and run the same law through each of the 1,027 cells. The first
and final in-message pairs follow the same table. There is no comparison
between the last glyph of one message and the first of the next. An
external frame glyph, if posited in a different model, would require its
own inequality against the neighboring payload glyph. The bank clauses
would not constrain that frame join.

## Existing CNF

- Crib observations at different offsets since the same reset or last
  space share a deck. `add_crib_relations` forbids the translated site
  equality for distinct glyphs. It covers adjacent known letter pairs
  and known letter-to-space pairs, including at the modeled endpoints.
- For a chosen space-to-next-cell pair with distinct glyphs, exact
  read/advance and move completion forbid the corresponding move arc
  at that chosen destination. `add_board_joins` can propagate a
  crib-derived version directly for eligible small site domains. It does
  not enumerate all space-to-reader arcs as a global cut.
- `add_suffix_relations` posts short-range exclusions where pure
  advance applies, guarded by the candidate's space choices. The
  full-depth replay enforces all selected transitions, even where the
  lazy SAT relaxation has not yet grounded a move arc.
- Neither the crib nor replay excludes unused reader pairs or unvisited
  destinations after a space. There is no separate frame state in this
  join.

The reusable module adds the binary clauses
`-bank[p] OR -bank[(p-1) mod n]`, and the clauses
`-arc[d,s-1] OR -bank[d]`. A fixed move arc becomes a unit bank exclusion.
An absent reader or impossible arc needs no clause. These clauses use
the join's existing literals and introduce no new variables.
