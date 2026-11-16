# Exact synthetic puzzle model and necessary domain deletions

For each move and each merged known-text prefix, store both directions of a permutation on 29 positions. A forward edge `P(r)=y` is present exactly when its inverse edge `P^-1(y)=r` is present. Every message starts at the same `Q`. An observation before letter `x` fixes `G_prefix(reader[x])` to the supplied glyph. A nonterminal update adds `C=B o F_x`, with `F_x(r)=(T_x(r)+1)%29`. Terminal updates constrain no observation and are omitted; their move rows still obey all legal-key restrictions.

For each link, the following deletions are necessary for every complete solution:

1. Retain `s` in `D_F(p)` only if `D_B(s)` and `D_C(p)` intersect.
2. Intersect `D_C(p)` with the union of `D_B(s)` over remaining `s` in `D_F(p)`.
3. Intersect `D_B(s)` with the union of `D_C(p)` over remaining possible preimages `p` in `D_F^-1(s)`.

The third rule uses bijectivity: exactly one position maps to `s`. The same three rules apply to `C^-1=F^-1 o B^-1`. These are pointwise necessary-condition filters, not a claim of global consistency for the whole coupled puzzle.

Each permutation also receives singleton filtering and exact perfect-matching/SCC filtering. A failed perfect matching proves that permutation impossible. With a perfect matching, an unmatched edge can occur in another perfect matching only along an alternating cycle; edges outside the corresponding strongly connected components are deleted. The forward/inverse representation records both ends of every deletion.

For W8, a row lacking its baseline edge `(p+1)%29` is forced to move that position. More than eight such rows is a conflict; at eight, every remaining row must retain only its baseline edge. Full assignments therefore satisfy the hard support cap. Free rows have no support cap. `T0` is identity. For every other letter `x`, forbid `F_x(reader[j])=reader[x]` for every reader position, preserving the frozen generator's no-adjacent-equal-output rule.

Final v2 search chooses the smallest nonsingleton forward or inverse domain across moves, starting naming and trajectory states; ties favor frequently used moves. Branches assign an edge or delete it. Domain changes are trailed and undone exactly. Restarts have geometrically increasing node allowances and seeded tie/value choices; no learned nogoods are retained. Finite caps yield UNKNOWN, never a family exclusion. No language model or character scorer participates.

A completed key is checked using the preserved pull-encryption and independently oriented push-decryption routines. Correctness receipts compare full raw key sets with brute force and SAT, rather than auxiliary state assignments.

For uniqueness, trace each observed reader backward through the found key. Mark every traversed move entry and the reached starting-name entry. Block the found values only on this marked set, leaving unread entries free. UNSAT would certify no alternative differing on those observed paths; SAT is a physically checked alternative; a cap is unknown. The four-card tests include 24 solutions, with 16 remaining after this block, and four solutions all in one observed-path class, with none remaining after its block. No full-size uniqueness result is inferred from these implementation checks.

The optional arm adds root-domain exclusions and singleton move edges as unit clauses to the unchanged 1330 SAT model. It validates that these roots came from the same packet with all 26 nonidentity moves hidden and the same supplied starting naming. Six complete tiny key sets remain unchanged after adding the units. Names-conditioned roots must not be reused for an unknown-naming experiment; that experiment would require roots computed with naming unknown.
