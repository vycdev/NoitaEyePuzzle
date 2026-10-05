# Exact invariant for variable-width overlap words

## New bounded branch

The existing connected head/tail theorem covers one fixed word width `w` and a fixed overlap `r`. This design checks the heterogeneous-width case `|W_c| in {1,2,3}` with one shared one-character boundary overlap on every observed ciphertext adjacency `c -> d`:

`last(W_c) = first(W_d)`.

Build the same bipartite head/tail graph (`H_c -- T_d`). If it is connected, edge equalities propagate through all vertices, so every first and last codeword character equals one common symbol `a`. A width-1 word must be `a`; a width-2 word must be `aa`; a width-3 word must be `a x a` for one of the `K` alphabet symbols `x`. Thus an injective dictionary has at most `K+2` entries. This is exact: the dictionary `{a, aa} union {a x a : x in alphabet}` has `K+2` distinct words and satisfies every possible adjacency. Connectivity and injectivity are essential; a disconnected synthetic counterexample below exceeds the bound.

For 83 labels, this exact model needs `K >= 81`. If an already verified adjacency graph is connected, the bound can be applied to its saved graph certificate without re-reading message input. This is a new width-assignment variation of the overlap family, not a generic stationary-substitution exclusion.

## What the bound does not test

For ordinary stationary concatenation, adjacent labels do not impose equality between codeword suffixes and prefixes. With an alphabet of five symbols there are `5+25+125=155` distinct nonempty strings of lengths 1–3, enough to assign unique strings to all 83 labels. Any ciphertext stream then maps to some output string. Without a fixed source, language property, or another encoding constraint, no ciphertext-only dictionaryless contradiction follows. Homophones weaken the injectivity bound further.

A finite empirical test is still allowed without authenticated provenance. It must state an explicit mapping or structural rule and return a scoped compatibility result. Useful additional assumptions would include a fixed target/source, a prefix-free or synchronization policy, or the explicit shared-overlap equation tested here.

## Prior-work separation

- `notes/OVERLAP_FAMILY_BOUND.md` derives the connected graph invariant for fixed width and fixed overlap; it explicitly leaves variable lengths outside scope.
- `notes/BREADTH_SCREEN.md` describes `scripts/breadth_polygraphic.py`, a shared variable-length 1–3 character map searched against a complete specified target with tiny controls, two-body/16-position scope and search caps. That is source matching, not this dictionaryless head/tail equality bound.
- `notes/PREFIX_GRAMMAR_BOUNDARY_DIAGNOSTIC.md` establishes parser completion from short initial boundaries for a specific 2/3-digit quinary code; it does not provide an alphabet or semantics.

Synthetic controls exhaust all edge graphs and injective assignments for n=2 with K=1..3 and n=3 with K=1..2, plus an exact 240,240-assignment negative case, a tight connected 83-label positive plant, an 83-label K=80 capacity certificate, a disconnected counterexample, and an ordinary-concatenation dictionary witness. No actual message or numeric archive is included.
