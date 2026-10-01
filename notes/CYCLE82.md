# Fixed hold and one 82-cycle, without motif equalities

The nine Eye bodies cannot arise from the specified common-reset fixed-hold
swap cipher with one cycle on the other 82 positions and a common arbitrary
plaintext code set of size at most 35. This is an exact finite capacity
exclusion. It does not exclude the mechanism with larger alphabets, other
cycle structures, moving holds, or separate reset decks, and does not supply
an Eye decoder.

## Operation and unknown key

Each step selects plaintext position `p`, emits `D[p]`, swaps the selected
card with a distinguished hold `h`, then moves every old position `q` to
`B[q]`. The base fixes `h` and cycles through every other position in one
82-cycle. Plaintext cannot select the hold. The nine messages reset to a
common initial deck and share one arbitrary code set `P`; its coordinates
need not be consecutive.

An unknown common reset deck can be gauged to identity by relabeling every
position by the card initially at that position. This conjugates `B`, changes
`h`, and moves every code position together, while retaining the observed
ciphertext card labels. All 83 gauged holds are considered.

The script implements the operation literally, without importing the other
holdswap tools. In the frame that cancels the base movement, ciphertext and
a candidate hold determine coordinates `r_t` by ordinary deck swaps alone.
If `x[label]` is its unknown cycle address, the true selected coordinate's
cycle address is

`z_t = x[r_t] + t (mod82)`.

The 82 nonheld labels have distinct addresses in `Z82`. Adding a constant
to every address changes neither the base cycle nor the plaintext support
size, so one nonheld address may be fixed to zero as rotation gauge. No
other cycle ordering or code coordinate is fixed.

For each frame label `l`, let `T_l` be the set of all step residues `t mod82`
where that label appears, pooling all nine bodies. Every candidate key must
satisfy `T_l+x[l] subset P`. Thus any chosen three or four distinct labels
give a necessary bound on `|P|`, independently of plaintext equality motifs.

## Exact Eye certificates

Input is `data/derived/messages.json`; its SHA-256 is frozen in
`results/cycle82_probe.json`. Only each initial marker is removed. All 1027
body events participate, including first and last values. There are zero
conditional equal-plaintext equations.

Hold 66 fails at the first body event, which emits card 66: with the gauged
identity deck this selects the forbidden hold. For every other hold the
probe selects the three, then four, frame labels with the largest time-residue
sets, breaking ties by numeric label. Selecting any subset is valid for a
necessary bound; this ordering is a deterministic capacity probe, not an
attribution of cipher intent.

For three labels it fixes the first address to zero and checks every
`81*80=6480` distinct address assignment for the other two. Their exact
minimum translated union is 32 or 33, depending on the hold.

For four labels it checks or safely prunes all `81*80*79=511920` distinct
assignments. A partial union already as large as the best completed union
cannot improve when a fourth set is added. The final exact minima are:

| Candidate hold | Exact four-label minimum support |
|---|---:|
| 76 holds | 36 |
| 8,17,57,60,75 | 37 |
| 72 | 38 |
| 66 | Forbidden first selection |

For hold 0, the selected labels are 57,60,75,8. Addresses `[0,53,9,48]` attain
the minimum 36. This is a witness for those four sets alone; it is not a full
82-label cipher key. The artifact preserves all time-residue sets, their
source message/step events, the minimizing addresses, and search coverage.
Seven unique set patterns cover the 82 nonforbidden holds.

A separate ordinary-Python-set verifier reconstructs each translated union.
It proves that no distinct-address assignment yields fewer coordinates and
checks an assignment attaining the stated minimum. It uses set arithmetic,
instead of calling the bitmask search routine. The source events are also
recorded so the sets can be rebuilt directly from the ciphertext and hold.

Since even these four labels require at least 36 distinct coordinates for
every allowed hold, no complete address permutation can use a common code
set of size<=35. This concerns numeric code support. It is not a blanket
exclusion of natural text: case, punctuation, accented letters, or other
encoding conventions may use more codes.

## Positive calibration and its limit

The frozen positive uses seed 8202701, a shuffled 82-cycle fixing an unknown
hold, a shuffled common initial deck, 27 arbitrary nonheld plaintext code
positions, and exactly the nine Eye body lengths. Both primitive literal
encryption/decryption and the gauged cycle-frame identity are checked over
all 1027 outputs. The common code support is exactly 27. Its three-label bound
is 25 and four-label bound 26, correctly permitting the true 27-code key.
These are known-key algebra and bound controls, not actual unknown-key
recovery claims.

There is also a finite ciphertext-only address solver. It receives the first
eight positive ciphertexts and support limit 27, leaving the ninth entirely
withheld. It gets no hold, cycle order, reset deck, code coordinates, plaintext
symbols, or motif equalities. It fixes one address only by rotation gauge,
then searches translations while tracking the common union and distinct
addresses. Bipartite matching prunes impossible address domains. Once the
union reaches 27, matching gives an exact completion because no new support
coordinate can be added.

This solver rejects candidate holds 0 and 1, then finds a training cardinality
fit at hold 2 in 7 nodes. Literal deck reencryption matches all 914 training
outputs. However, the planted gauged hold is 37; the fitted base differs from
the planted base and fails the withheld 113-coordinate plaintext prediction.
Accordingly `actual_unknown_key_and_withheld_recovery_passed` is **false**.
The first small-support fit is not a recovered decoder. The exact negative
Eye certificates do not depend on this incomplete recovery calibration or
an optimizer timeout.

## Reproduction

```text
python scripts/cycle82_probe.py
```

This deterministic stdlib run takes about two seconds on the current host.
It creates `results/cycle82_probe.json` and requires no external solver. No
game execution, GUI, Git mutation, shared test-runner edit, external posting,
or source manifest modification is involved. No optional solver artifact is
needed for these bounds.
