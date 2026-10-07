# Fixed-depth reinsertion: necessary invariants and a small prospective gate

## Scope and mechanism

The reviewed primary implementation is `LookupDeck.enc` in
[`mech.py`](https://github.com/trapperl/noita-eye-puzzle/blob/main/harness/mech.py):
for plaintext symbol `a`, use its fixed slot `r = key[a]`, emit the card at `D[r]`,
remove that card, and insert it at fixed depth `k`. This note analyzes that rule
as a candidate mechanism only. It does not establish that the game uses it.

Positions are zero-based; removing and reinserting at index `k` means that the
emitted card occupies position `k` after every event. The plaintext-to-slot map
is assumed fixed and injective, matching the implementation's unique slot
selection. An input event at slot `k` emits the current pivot card and leaves the
permutation unchanged.

## Exact L / pivot / R decomposition

Write the current deck as `D = L · [x] · R`, where `L=D[:k]`, `x=D[k]`, and
`R=D[k+1:]`. Then:

- If rank `r<k` selects `y` from `L`, the new state is
  `L'=(L without y) followed by x`, pivot `y`, and `R'=R`.
- If `r=k`, the selected card is the pivot and the state is unchanged.
- If `r>k` selects `y` from `R`, the new state is `L'=L`, pivot `y`, and
  `R'=x followed by (R without y)`.

These equations follow directly from list deletion followed by insertion at
index `k`. They give an exact three-list implementation without materializing
all 83 positions: left selections are move-to-back operations on the left list,
right selections are move-to-front operations on the right list, and every
non-pivot event exchanges the output with the pivot. This is not the local
rotate-then-swap operation, whose update rotates the full order to the selected
rank and then swaps two adjacent cells. The move-to-depth rule reduces to
move-to-last only at `k=N-1`, and to move-to-front only at `k=0`; an interior
`k` is a distinct two-sided update.

## Joint repeated-label constraints

Let ciphertext labels `A,B` be distinct. If a ciphertext window is `A B A`,
then immediately after the first `A`, pivot is `A` at slot `k`. Because the
middle output is `B`, its selected rank is not `k`:

- If the middle plaintext selects from the left (`r<k`), moving `B` to the
  pivot shifts `A` to slot `k-1`. Therefore the third plaintext must select
  exactly `k-1` to emit `A`.
- If it selects from the right (`r>k`), `A` shifts to slot `k+1`; the third
  plaintext must select exactly `k+1`.

Consequently, across the entire ciphertext, every position `i` for which
`C[i]=C[i-2] != C[i-1]` must contain plaintext selecting one of the same two
fixed slots `{k-1,k+1}`. Under an injective fixed plaintext-to-slot map, those
positions can contain at most two distinct plaintext symbols, one mapped to
`k-1` and one mapped to `k+1`. At an endpoint depth only the in-range neighbor
is possible, so the set has size at most one. If the middle plaintext selects
left, the third plaintext is specifically the one fixed symbol for slot `k-1`;
if it selects right, it is the fixed symbol for `k+1`. This links all ABA motifs
jointly, rather than assigning each return its own convenient nearby rank.

This is a falsifiable plaintext-side prediction: once a complete plaintext
candidate and its fixed injective slot map are proposed, scan all ABA ciphertext
positions. If their third-position plaintext symbols are not contained in the
one or two fixed neighbor symbols, the candidate is impossible under this
mechanism. Ciphertext alone does not reveal which side the middle plaintext
uses, so this is a candidate gate, not a ciphertext-only rejection.

A second necessary bound follows because after output at time `t`, a label is at
`k`; each intervening operation moves a non-emitted tracked label by at most
one slot. If that label next appears after gap `Δ`, its selected slot must lie
in `[k-(Δ-1), k+(Δ-1)]`. This bound is weaker than the ABA rule at gap two but
covers arbitrary returns.

If all 83 ciphertext labels must be emitted, let `H` be the interval hull of
`P ∪ {k}`, where `P` is the fixed plaintext slot support. Every operation moves
cards only within the interval between its selected rank and `k`; slots outside
`H` are never selected or shifted. A card initially outside `H` can therefore
never be emitted. All 83 labels appearing forces `H=[0,82]`, equivalently
`min(P∪{k})=0` and `max(P∪{k})=82`. This is a support prerequisite, not a key
recovery result.

## Cheap joint side-membership relaxation

For a proposed plaintext and injective fixed slot map, let each event's side be
`L`, `pivot`, or `R` according as its slot is `<k`, `=k`, or `>k`. Maintain only
which ciphertext labels are in the left set, at pivot, or in the right set;
ignore order within each side. The exact set-level transitions are:

- left output `y`: require `y∈L`; replace it by old pivot `x` in `L`, and set
  pivot to `y`;
- right output `y`: require `y∈R`; replace it by old pivot `x` in `R`, and set
  pivot to `y`;
- pivot output: require output equals `x`, leaving the state unchanged.

This is a sound necessary-condition propagator and costs linear time in message
length with bitsets for the label sets. It can reject a plaintext/key proposal
without assigning ranks inside either list. Retaining the ordered lists gives
the exact decoder. An efficient next implementation could add this side gate
before full list/rank search and enforce the joint ABA clauses above in the
plaintext-to-slot solver.

## Relationship to nearby local branches

A bounded search of `notes/` and `scripts/` for remove/reinsert, move-depth,
fixed insertion, and recency terminology found rotate-then-swap/prefix-update
models, rank deletion, and recency constraints, but no exact fixed-depth
remove-selected/insert-at-`k` leaf. The extreme cases coincide with familiar
move-to-front or move-to-back list updates; interior depth is not the stationary
adjacent swap model and is not the shuffled-pool recency model. The side-set
relaxation is newly proposed here and has not been run on Eye inputs.

## Prospective synthetic controls

`controls.json` supplies hand-trace fixtures for a small 7-card deck. They are
specifications for a future positive/negative unit test only; no script was run
and no Eye sequence was read. These controls test the update and ABA rank lock,
not whether this is the intended cipher.
