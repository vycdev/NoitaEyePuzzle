# RELABELJOIN — step 1224, lane 3

The all-18 literal-copy interpretation contradicts the letter-only right-action
TC/K0 model. No readable Eye text has appeared.

Started 2026-11-09T09:46:21Z. The 12,600-second awake deadline is
2026-11-09T13:16:21Z; every UTC second is charged. One numerical worker,
serial owned children, no job submission. Launches require 6 GiB free;
owned children stop below 3 GiB. Bulk, caches and temporary files are in
`generated/rj1224/`; compact receipts are in
`results/relabeljoin_1224_20261109/`. Shared ledgers and other pending files
are not edited.

## Exact law and its limits

Write permutations as functions, with `FG = F o G`. A deck `D` maps sites
to glyphs. TC emits `D(r_a)`, then updates `D <- D U_a`, where
`U_a(p) = (T_a(p)+1) mod 83`. This is exactly rotate then apply the
canonical insertion swaps; the reader is `r_a=3a`, `T_0=id`, and the
no-double condition is `U_a(R)` excluding `r_a`. TC2 and TC4 restrict the
even transposition distance of `T_a`; changing that radius does not change
the following law. The historical finite-m8/12/16/20/24 members with free
common frame/read bank have the same right-action form. No fitted naming
or reader chart is assumed in the law.

For equal source word `v` beginning at decks `D` and `E`, let `W_t` be the
product of its first `t` letter actions. The two states are `D W_t` and
`E W_t`, so their unique full glyph map is

`M_w = E W_t (D W_t)^-1 = E D^-1`.

This proves the fixed per-window map, including arbitrary entrance decks.
For two entrances `p<q` in the same body, put
`W_pq = U_a[p] ... U_a[q-1]`. Their state transport is
`H_pq = D_q D_p^-1 = D_p W_pq D_p^-1`, hence has exactly the cycle type
of the segment word product. A path of certified copy edges supplies a
partial map of `H_pq`; each supported cycle is a required cycle, and open
paths constrain its possible cycle completions. The implementation uses
all same-body pairs connected by the copy graph and a fixed shortest path.
It does not pretend that maps from two windows sharing only one body
eliminate their otherwise free entrance decks.

More generally, assign each cell its before-emission state chart. Copy
edges have the full map `D_target D_source^-1`; same-body segment edges
have `H_pq`. All full maps around any closed state walk telescope to the
identity. For two windows from `A,p` to `B,q` and from `A,p'` to `B,q'`,

`M_0^-1 M_1 = D_A,p (W_B,qq' W_A,pp'^-1) D_A,p^-1`.

The relative map therefore constrains the relative segment product, not
either segment in isolation. When windows overlap at the same alignment,
the common intervening words are equal: `W_A=W_B`, so **their full maps
must be identical**. Giving each window a separate variable cannot remove
this equality. This observation applies to letter-only TC/K0 just as it
does to the autonomous cache in step 1222.

For unequal next letters, `Delta=D^-1 E` obeys
`Delta_next=U_a^-1 Delta U_b` (fact 490). Consequently the cycle type of
`M_old^-1 M_new` is that of `U_b U_a^-1`. A changed map implies a letter
difference only when comparing these adjacent state maps under this
letter-only law; an arbitrary detected isomorph is not itself a literal
plaintext certificate.

## Prior work and input boundary

IM16-HC and facts 198/490 already give output-relabelling preservation.
The 1088 joint-passage work already uses entering-state transport.
The 920/962/964 predecessor uses delayed-reader I_ARC. The inspected
1159/1165/1168/1171 TC decoders do not contain the new explicit
segment-word/cycle constraints. The new claim is their TC application and
the exact source-contract audit, not discovery of the underlying identity.
The novelty audit searched IDEAS and the research map for every requested
term; excerpts and pinned documents are retained.

Stage 0 reserves four English and two Finnish public books, with IDs,
titles and content hashes checked against accessible committed reservation
metadata through 1223 and the inherited public-book audit. The task's
explicit 1223 reservation requirement is treated as a book-metadata-only
exception; its committed Git object is read, without implementation or
generated paths. Missing separate FI gate/contrast roles would reuse the
pilot book under fresh frozen seeds, without independent-book credit.
Early source preflight found the first proposed ID range fully reserved
and only two fresh Runeberg books; no plants had been generated. The
source allocator was corrected before any model test. An initial
filename-only discovery was broader than the exact-path rule; no private
fixture, scratch content, forbidden implementation or historical answer
was opened. All later content reads are exact-allowlisted.

Synthetic proof and extraction results are appended at stage checkpoints.
