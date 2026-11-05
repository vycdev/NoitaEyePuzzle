# Exact output-glyph gauge

Let lambda be any bijection of the output glyph alphabet. For the same source
and class map, replacing the initial deck D0 by lambda composed D0 replaces
every emitted ciphertext glyph y by lambda(y). Every update acts on deck
positions and is unchanged. Thus arbitrary glyph renaming gives a bijection
between all legal models, with exactly the same plaintext classes.

Before recovery plants, the final circuit implementation therefore renames
observed glyphs in order of first occurrence, then completes unused glyph
names in ascending order. It solves this canonical input and composes the
inverse output renaming onto the returned initial naming. The recorded input
and final key stay in the original glyph names, allowing direct literal
re-encryption by an independent reader.

This is an input gauge, not a source-letter permutation or a change to the
bank, actions, reset or source prior. It removes arbitrary numeric output
names from solver heuristics; it does not promise faster search. Four
nontrivial relabellings preserve the selected reduced plaintext, and ten
entire reduced plaintext class sets agree with the all7!/8! naming oracle.
The four full-size supplied-key controls also pass in both decision and
census roles.

A first-witness recovery call stops on its first exact SAT model; its total
number of legal plaintext classes remains unknown. Exact census calls block
each complete plaintext and continue. Both roles, their120-second cap,
one-worker setting and fixed seed are specified before any fresh recovery
plant. Only a completed infeasibility proof can supply an empty Eye census
or an exact zero-class null count. A capped call supplies neither.
