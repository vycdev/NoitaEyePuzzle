# Adjacent-swap return constraints and declared rank alphabets

The rotate-to-selected, swap-top-with-successor cipher cannot explain the Eye
messages with plaintext ranks 0..26, irrespective of its unknown initial order.
An observed return after three emissions is impossible in that specified rank
alphabet. Other frozen codebooks pass this necessary test and remain unresolved.

Run `python scripts/adjacent_codebook_probe.py`. This standard library experiment
needs neither plaintext motif assumptions nor an SMT solver. It saves every
finite reachable-position layer and one actual return word per nonempty layer.

Immediately after card c is emitted, it occupies relative position 1. Until its
next emission, let z be its current relative position and q the next selected
rank. An intermediate emission of another card requires q != z. Rotating that
card to the top changes z to u=(z-q) mod83. The top/successor swap then sends
u=1 to0; all other permitted u stay unchanged. When c finally returns, its
selected rank must equal z. The allowed rank codebook is common; rank1 is
forbidden after the first body event because it repeats the immediately previous
ciphertext. It can still occur as a message's first rank.

Breadth-first reachability on these83 target positions exactly decides whether
an isolated consecutive return gap is possible. It deliberately ignores the
rest of the deck, so a passing gap does not establish a simultaneous full fit.

The frozen families are:

| Character-to-rank family | Tested ranks | Result |
| --- | --- | --- |
| Contiguous English27 | 0..26 | gap3 impossible |
| Contiguous Finnish30 | 0..29 | all observed gaps possible |
| ASCII32 uppercase plus space | 0,33..58 | all observed gaps possible |
| Raw uppercase ASCII and space, modulo83 | ASCII values reduced mod83 | all observed gaps possible |

The names designate numerical representations, without asserting a plaintext
language. Rank1 is removed from intermediate/return transitions in every family.
The first gap3 witness is east1 body positions41/44, ciphertext card48; original
array positions42/45 include the marker. No intervening card48 occurs.

For ranks0..26 the only short backtracking rank is0. A three-emission return
would otherwise require a rotation sum near83, which three such ranks cannot
supply. The archived graph supplies the exact finite exclusion. Permuted rank
assignments and larger codebooks lie outside that result.

The graph is compared with240 exhaustive literal-deck enumerations at sizes3,
5 and7. Every attainable last rank and364 explicit return words agree. Sixty
random histories at sizes11/83 exercise6,576 actual consecutive returns and
verify their complete numerical rank paths, with code1 allowed at first events.
Every archived nonempty Eye-family layer also replays its witness on a literal
83-card deck. No order, alphabet substitution or Eye plaintext is recovered.

An independent review enumerated51026 literal tiny words across all nontrivial
codebooks at sizes3/5/7. All648 endpoint comparisons agreed, including324
with rank1 deliberately used at the first actual event. It separately checked
8856 target transitions and every456 saved reachability layer and451 return
witness. These are review checks in addition to the default producer controls.
