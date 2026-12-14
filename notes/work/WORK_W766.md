# W766 — Do the forks leave one fixed card relabelling? (Claude Opus agent, claude-opus-5-5, 18:47–19:03 UTC)

## Result
- Tested whether the eyes' near-copy pairs, after their first fork, fit one fixed card relabelling σ (the signature of
  card decks whose letters only move slots). **UNCLEAR by the fixed rule:** E4/E5 fits one σ through c25–47, covering its
  window c25–42; E1/W1 fits one σ from c29 to c49 and breaks at c50, its third unequal block, short of c55.
- The check is weak on these windows. Random unequal partners (Null B) fit as well: the eyes' extents are 21 cells for
  E1/W1 (null median 21, p = .52) and 23 for E4/E5 (p = .098). Random partners cover both windows 4.9% of the time.
  So the fixed SUPPORT outcome (joint p ≤ .001) was unreachable with this check. The forks neither favour nor rule out
  card decks started from D.
- W679's dealt-card loophole cannot explain the later forks. After the first return only 1 of 16 unequal pairs has both
  cards dealt; the loophole needs all 16. Over all 24 fork cells, 2 pairs are dealt-dealt (null mean 0.24, p = .023).
  One of the two is the post-hoc cell that prompted the subtest; without it, p = .22.
- Post hoc: on E4/E5, σ already moves at least 13 cards. If the E4/E5 edit is at most 4 letters (c21–24, as the
  class needs for σ to start at c25), that rules out laws whose actions at each clock share a slot: U1, U7 and W701's
  M U0 (at most 2k+1 = 9 cards) and U10, U11 and U12 (at most 3k = 12). Single-transposition laws (U6, U16, U17, random
  transposition: at most 16) and whole-deck laws remain.
- Not shown: which cipher, any key or any text. The 16 header packets are code checks here; they cannot act as nulls,
  because σ is unchanged by relabelling and does not use the deck.

## Test as fixed before running
Written 18:48–18:52 UTC, before any σ check, null or subtest touched the eye glyphs; the eye run was at 18:54. Known
beforehand only from the batch 47 header: the equality masks of E1/W1 and E4/E5 (where they agree and differ), and
W679's post-hoc remark that the first differing glyphs at the two long splits include dealt cards 80, 77 and 33.

**Class and claim.** Deck d (slot → card). Each letter prints the card at a slot chosen from the letter and slot-only
state, then the deck is right-multiplied by a slot permutation chosen from the letter and slot-only state (time may enter,
e.g. a stream cursor shared by both panels). Two panels that share a start and differ in a block of letters then satisfy
d_Q = σ ∘ d_P at every later clock where their letters agree again, with σ one fixed card permutation, so the printed
glyphs obey g_Q = σ(g_P). Card relabelling commutes with encryption. σ becomes the identity again only if the slot
permutations of the two letter blocks agree.

**Inputs.** `data/derived/messages.json` (origin/main), glyphs also rebuilt independently from the base-five digits in
`data/derived/trigrams.csv` and compared; raw c indices with c0 at index 0. Dealt set S9 = D[74:83] =
{50, 80, 36, 76, 63, 34, 27, 77, 33} from `results/work/W671/deck.json` (checked against a replay of the shuffle).
Kalevala texts `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`, normalised as in the batch 46 header
(NFC uppercase, runs outside A–Z (+ÅÄÖ) to one space, trim; EN27 / FI30, space last).

**σ check (primary).** For a panel pair (P, Q), cells c = 1 .. min(len)−1. A start a is every c ≥ 2 with g_P[c] = g_Q[c]
and g_P[c−1] ≠ g_Q[c−1] (first equal glyph after a difference). From a, add cells b = a, a+1, ... as pairs
x = g_P[b] → y = g_Q[b] to a partial map f and its inverse; stop at the first cell that conflicts:
IMG (f(x) already ≠ y) or PRE (f⁻¹(y) already ≠ x). Subtypes: fixed→moved (the earlier assignment was a fixed point
x→x and the new pair is unequal), moved→fixed (new pair equal, earlier assignment unequal), moved→moved (both unequal).
L_σ(a) = number of consistent cells before the conflict, or "boundary" if the overlap ends first.
Pairs checked: E1/W1, E1/E2, W1/E2, E4/E5, E4/W4, W4/E5; every start reported with L_σ, conflict cell and type.
Decision windows: E1/W1 c29–55 (start c29, needs L_σ ≥ 27) and E4/E5 c25–42 (start c25, needs L_σ ≥ 18).
Fork-block fit: for the σ built from start c29 (E1/W1) / c25 (E4/E5) over its consistent extent, count how many pairs of
the preceding fork block (c25–28 / c21–24) fit it when added one at a time, and how many are already implied.
Independent route: a second implementation finds the longest window from a on which the two glyph strings are
isomorphic (pairwise equality kernels equal, O(n²)); it must give the same L_σ everywhere it is run.

**Null B.** Per pair, keep P's glyphs and the equality mask. Left to right, each unequal cell gets a Q glyph drawn
uniformly from 0..82 excluding g_P[c], the current Q glyph at c−1 and the Q glyph at c+1 when c+1 is an equal cell.
9,999 draws per pair, Python Random(766). One-sided p = (1 + #{L_null ≥ L_eye}) / 10,000 for each start. Joint p for the
two decision windows = (1 + #{draws (E1/W1 and E4/E5 drawn independently, same draw index) covering both windows}) /
10,000; the product of the two marginal coverage rates is reported too.

**Header packets (code checks).** 8 relabelled packets (one Random(766)-seeded bijection of 0..82 applied to every body
glyph from c1, c0 kept) and 8 random-deck packets (D[0:74] uniformly permuted, D[74:83] fixed). The σ check uses no deck,
and the dealt subtest uses only D[74:83], which these packets keep. So all 16 packets must reproduce the eyes' L_σ,
conflict cells and types exactly; any difference is a code bug. 99 relabelled packets also serve as a second null for the
dealt-card subtest (relabelling moves which glyphs are "dealt").

**Dealt-card subtest.** U = all unequal cells in E1/W1 c25–55 and E4/E5 c21–42 (both glyphs real). Count n_both (both
glyphs in S9) and n_any (at least one in S9), and the same on U_after = the unequal cells after the first return
(E1/W1 c29–55, E4/E5 c25–42). Null: 9,999 draws, Random(7660); in each unequal cell both glyphs are redrawn left to right,
uniform on 0..82, unequal to each other and to each panel's current neighbours (c−1 drawn or real, c+1 when real), so no
adjacent doubles. One-sided upper p. The loophole (σ moves only dealt cards) predicts n_both = |U_after| on U_after.

**Positive controls (σ must hold).** Laws: W679 card emission (Rcard, entry E0, base D) with every update U0..U17
(`scripts/work/W679/w679.py`; U12 uses W679's stream from cursor 0 per panel); W701's moving deck M U0 and M U1 at frame
c1 (B = D untouched; `scripts/work/W721/w721lib.py` enc_machine); RT = a random read slot per letter plus one random
two-slot transposition per letter applied after printing. Letters → slots by a fresh uniform injective table per plant
(slots 0..82; M: y in 0..81). Plants: random start in the normalised text, 20 letters burn-in, k = 1..4 letters at
offset 20 each replaced by a uniformly chosen different letter, then a shared 60-letter continuation. 1,000 plant pairs per
law × language × k (Random(766 + cell index)) as planned; the run used 2,000 (header default) with the same seeds.
Required: the σ check from the first clock after the edit to the end is consistent in every plant of every law (else the
code or the claim is wrong; report it). Also reported: the eye-style procedure (start = first equal glyph after the first
difference) consistency rate; the true σ from the two final decks and its number of moved cards; the fork lengths below.

**Negative controls.** N1 (as specified): memory-0 plants with the same edits, a fresh random per-clock injection of the
letters into SD ranks (y in 0..81) on D at frame c1, shared by both panels (enc_sd). Expected: exact return (σ = identity),
so σ consistency is trivially 100% here; the discriminating feature is the fork length. N2 (added): the same memory-0
encoder with two edits shaped like E1/W1: 4 edited letters at offset 20, 4 shared letters, 4 more edited letters, then 40
shared letters. Reported: share of N2 plants whose σ check from the first equal glyph after the first difference conflicts
by the end of the second edited block (the check's power against a second text edit), and the same for the positive laws
under the same two-edit plants (the class itself has to absorb a second edit with a new σ, so it conflicts too).

**Fork length (resync).** X_Q = offset (from the first difference) of the start of the first run of Q equal glyphs,
censored at 40, per the batch 47 header. Eyes: 4, 4, 4, 1 with Q = 4, 13, 3, 3. For every law, language and k: median X_4,
share X_4 ≤ 4, share censored, share with an equal run ≥ 13 after the fork, mean σ-moved cards. No compatibility p-value
(that is W767's job).

**Decision (fixed now).** SUPPORT if one σ covers E1/W1 c29–55 and E4/E5 c25–42 with joint Null-B p ≤ .001 → verdict SIGNAL.
STRAIN if both decision starts conflict by their second unequal block counted from the first fork (E1/W1 conflict cell
≤ c36; E4/E5 conflict cell ≤ c28), since the class then needs a second text edit in each → verdict NOTHING. Otherwise
UNCLEAR. The alternative reading (conflict by the second unequal block after the return: E1/W1 ≤ c54, E4/E5 ≤ c34) is
reported descriptively only. Failed positive controls make the eye result UNKNOWN. No decoding, no fitted recovery, no
gate run; if σ survives, report only the partial bijection it forces.

Menu: 6 pairs × their starts (descriptive), 2 decision windows (one joint p), 2 dealt counts × 2 cell sets; 21 positive
laws + N1 + N2 × 2 languages × 4 k.

## What was run
Python 3 standard library (plus numpy, imported by `w721lib.py`), one or two processes at a time, all finished; no child
processes left. Scripts in `scripts/work/W766/`, run from a folder `src/` holding `git show origin/main:` copies of
`data/derived/messages.json`, `data/derived/trigrams.csv`, `results/work/W671/deck.json`,
`scripts/work/W679/w679.py`, `scripts/work/W721/w721lib.py` and the two Kalevala texts (as `kal_en.txt`, `kal_fi.txt`):

```
python -I plants.py src en 2000 plants_en.json     # positive laws, N1, N2, fork lengths (84 s)
python -I plants.py src fi 2000 plants_fi.json     # same in Finnish (86 s)
python -I indep.py src                             # 600 independent replays of U1/U2/U16 and the sigma identity
python -I eyes.py src eyes.json                    # eyes: sigma check, Null B, 16 header packets, dealt subtest
python -I posthoc.py src x                         # post hoc: dealt count without the motivating cell
python -I movedbound.py src movedbound.json        # post hoc: true sigma moved-card counts per law, k = 1..4
```

Compact outputs in `results/work/W766/`: `eyes.json`, `plants_en.json`, `plants_fi.json`, `movedbound.json`.

## Results
**Code checks.** The trigram rebuild matches `messages.json` and the deck replay matches `deck.json`. The isomorphic-window
route agrees with the partial-bijection route at every eye start, on the first 100 Null-B draws and on every plant (0
mismatches). All 8 relabelled and all 8 random-deck packets reproduce every eye L_σ, conflict cell and type exactly. The
independent card-to-slot reimplementation of U1, U2 and U16 matches W679's `upd` in 600 cases, and g_Q = σ(g_P) holds
from the return to the end in all of them. W701's machine matches an explicit slot-list replay in every M plant.

**Positive controls pass.** σ from the true return holds in every plant: 21 laws × 2 languages × 4 k × 2,000 = 336,000
single-edit pairs, plus all two-edit pairs (checked from their final return). Zero failures. The eye-style start (first
equal glyph after the first difference) gives 98.9–100% consistency, among plants that have such a start, for the
sparse and letter-independent laws. The rare misses come from a chance equal glyph inside a multi-letter edit. Whole-deck
laws (cuts, rotations, row gathers) seldom print an equal glyph; when they do it is usually chance, and only 35–100% of
those are consistent.

**Eyes, σ check.** Equality blocks reproduce the header (E1/W1: eq 1–24, ne 25–28, eq 29–32, ne 33–36, eq 37–49,
ne 50–54, eq 55, ne 56–85; E4/E5: eq 1–20, ne 21–24, eq 25–27, ne 28, eq 29–31, ne 32–34, eq 35, ne 36–37, eq 38–40,
ne 41, eq 42, ne 43+), and so do the fork lengths 4, 4, 4, 1.

| pair | start | L_σ | conflict | type | Null-B median / 95% | p |
|---|---|---|---|---|---|---|
| E1/W1 | c29 | 21 | c50 (72→44; 44 fixed at c41) | PRE fixed→moved | 21 / 30 | .52 |
| E1/W1 | c37 | 13 | c50 | same | 17 / 22 | 1.0 |
| E1/W1 | c55 | 13 | c68 | PRE moved→moved | 12 / 18 | .44 |
| E1/W1 | c86, c97 | 10, 2 | c96, end | | 12, 2 | .64, 1.0 |
| E4/E5 | c25 | 23 | c48 (75→58 vs 75→49) | IMG moved→moved | 13 / 23 | .098 |
| E4/E5 | c29, c35, c38, c42 | 19, 13, 11, 9 | c48, c48, c49, c51 | | 14, 13, 12, 9 | .21, .52, .59, .70 |
| E1/E2 | c46, c49, c81 | 4, 4, 4 | c50, c53, c85 | | 11, 10, 11 | ≥ .96 |
| W1/E2 | c46, c49, c82 | 4, 4, 3 | c50, c53, c85 | | 11, 10, 7 | ≥ .96 |
| E4/W4 | c24, c63 | 8, 14 | c32, c77 | | 11, 12 | .77, .37 |
| W4/E5 | c22, c55, c58, c64, c72, c111 | 6, 8, 8, 14, 6, 3 | c28, c63, c66, c78, c78, end | | 10, 9, 12, 11, 8, 3 | ≥ .36 |

Decision windows: E1/W1 does not cover c29–55 (21 of 27 cells); E4/E5 covers c25–42 (23 ≥ 18). Null B covers the
E1/W1 window in 14.8% of draws, the E4/E5 window in 34.1%, both in 4.87% (joint p = .0487; product 5.0%). The
SUPPORT rule fails. The STRAIN rule fails too: the first conflicts come at c50, after E1/W1's c36, and at c48, after
E4/E5's c28. **Verdict UNCLEAR.** Under the alternative reading, E1/W1 conflicts by c54 but E4/E5 does not
conflict by c34.

What a surviving σ forces (no decoding; partial bijections only):
- E1/W1 c29–49: moved 51→26→20, 40→25, 65→54 (the whole unequal block c33–36). Fixed: 0, 13, 14, 19, 21, 42, 44, 47,
  48, 49, 70, 81. At least 7 cards are moved. The class then needs a second text edit at or before c50 (72 prints as 44,
  but 44 is fixed at c41).
- E4/E5 c25–42: moved 4→59, 17→12, 19→52, 58→79→5, 75→49, 80→27. Fixed: 18, 28, 34, 48, 54, 55, 60, 62, 63, 76. At least
  13 cards are moved, and c25–47 stays consistent.
- Fork-block fit: 3 of the 4 fork-block pairs fit the later σ in both pairs; none is implied. E1/W1 c27 (40→30) clashes
  with 40→25, and E4/E5 c23 (38→59) clashes with 4→59. So under the class the edits cover at least c25–27 and c21–23.

**Dealt-card subtest.** Over the 24 unequal cells, n_both = 2 (E4/E5 c21 77/33 and c33 80/27; null mean 0.24, p = .023;
2 of 99 relabelled packets reach 2). n_any = 5 (null mean 4.9, p = .56). After the return, among 16 cells: n_both = 1
(p = .15), n_any = 2 (p = .86). The loophole predicts 16 of 16 and is false. Post hoc, dropping c21 (the cell that
motivated the subtest): n_both = 1, p = .22.

**Fork lengths on plants (resync).** 2,000 pairs per cell. The eyes' forks are 4, 4, 4 and 1.

| law | k=1 median X4 EN/FI | k=1 X4<=4 EN/FI | k=4 median X4 EN/FI | k=4 X4<=4 EN/FI | k=4 run>=13 EN/FI | sigma moved k=4 mean / max | two-edit check conflicts by 2nd block EN/FI |
|---|---|---|---|---|---|---|---|
| W679:U0 | 1 / 1 | 1.00 / 1.00 | 4 / 4 | 1.00 / 1.00 | 1.00 / 1.00 | 0.0 / 0 | 0.91 / 0.91 |
| W679:U1 | 1 / 1 | 0.75 / 0.75 | 12 / 13 | 0.13 / 0.16 | 0.09 / 0.09 | 8.0 / 9 | 0.78 / 0.81 |
| W679:U2 | 7 / 7 | 0.42 / 0.42 | 40 / 40 | 0.04 / 0.05 | 0.02 / 0.03 | 51.8 / 83 | 0.27 / 0.25 |
| W679:U3 | 7 / 7 | 0.40 / 0.43 | 40 / 40 | 0.05 / 0.05 | 0.03 / 0.02 | 51.9 / 83 | 0.28 / 0.27 |
| W679:U4 | 40 / 40 | 0.00 / 0.00 | 40 / 40 | 0.01 / 0.01 | 0.01 / 0.01 | 82.0 / 83 | 0.02 / 0.02 |
| W679:U5 | 40 / 40 | 0.00 / 0.00 | 40 / 40 | 0.01 / 0.01 | 0.01 / 0.01 | 82.0 / 83 | 0.02 / 0.03 |
| W679:U6 | 1 / 1 | 0.80 / 0.82 | 13 / 11 | 0.15 / 0.18 | 0.08 / 0.12 | 12.5 / 16 | 0.40 / 0.44 |
| W679:U7 | 1 / 1 | 0.76 / 0.75 | 13 / 13 | 0.14 / 0.17 | 0.09 / 0.09 | 7.9 / 9 | 0.81 / 0.81 |
| W679:U8 | 1 / 1 | 1.00 / 1.00 | 4 / 4 | 1.00 / 1.00 | 1.00 / 1.00 | 0.0 / 0 | 0.41 / 0.40 |
| W679:U9 | 1 / 1 | 1.00 / 1.00 | 4 / 4 | 1.00 / 1.00 | 1.00 / 1.00 | 0.0 / 0 | 0.43 / 0.43 |
| W679:U10 | 1 / 1 | 0.95 / 0.95 | 4 / 4 | 0.54 / 0.56 | 0.79 / 0.79 | 11.3 / 12 | 0.38 / 0.40 |
| W679:U11 | 1 / 1 | 0.96 / 0.95 | 4 / 4 | 0.55 / 0.56 | 0.78 / 0.78 | 11.3 / 12 | 0.40 / 0.40 |
| W679:U12 | 1 / 1 | 0.84 / 0.88 | 9 / 9 | 0.13 / 0.15 | 0.69 / 0.73 | 10.9 / 12 | 0.35 / 0.36 |
| W679:U13 | 1 / 1 | 1.00 / 1.00 | 4 / 4 | 1.00 / 1.00 | 1.00 / 1.00 | 0.0 / 0 | 0.44 / 0.43 |
| W679:U14 | 40 / 40 | 0.00 / 0.00 | 40 / 40 | 0.00 / 0.00 | 0.00 / 0.00 | 82.0 / 83 | 0.04 / 0.04 |
| W679:U15 | 40 / 40 | 0.00 / 0.00 | 40 / 40 | 0.00 / 0.00 | 0.00 / 0.00 | 82.0 / 83 | 0.04 / 0.05 |
| W679:U16 | 1 / 1 | 0.79 / 0.82 | 13 / 12 | 0.15 / 0.18 | 0.08 / 0.10 | 12.3 / 16 | 0.38 / 0.45 |
| W679:U17 | 1 / 1 | 0.94 / 0.93 | 5 / 5 | 0.46 / 0.44 | 0.62 / 0.59 | 14.8 / 16 | 0.41 / 0.41 |
| M:U0 | 1 / 1 | 0.75 / 0.75 | 13 / 13 | 0.14 / 0.16 | 0.09 / 0.10 | 8.0 / 9 | 0.79 / 0.79 |
| M:U1 | 40 / 40 | 0.00 / 0.00 | 40 / 40 | 0.01 / 0.01 | 0.01 / 0.01 | 81.6 / 83 | 0.02 / 0.02 |
| RT | 1 / 1 | 0.93 / 0.94 | 4 / 4 | 0.54 / 0.57 | 0.66 / 0.69 | 12.1 / 16 | 0.88 / 0.88 |
| SD0 (N1/N2) | 1 / 1 | 1.00 / 1.00 | 4 / 4 | 0.66 / 0.66 | 1.00 / 1.00 | n/a | 0.34 / 0.33 |

Readings:
- Sparse card decks often fall back into step quickly after a one-letter change: X_4 ≤ 4 in 75–96% of plants, because
  σ moves only 3–4 cards and those are seldom printed. After a 4-letter change this drops to 13–57%. They never return
  exactly; σ keeps 8–15 moved cards.
- Updates that ignore the letter (U0, U8, U9, U13) are memory-0: σ is the identity and X_4 = k.
- Whole-deck moves (cuts, rotations, row gathers: U4, U5, U14, U15, M U1) essentially never print equal glyphs again.
  Move-to-front and move-to-back (U2, U3) do so rarely.
- The check's power against a real second edit (N2, memory-0 with E1/W1's 4-4-4 shape) is only 33–34% by the end of
  the second edited block, though 99% eventually. The STRAIN rule was therefore weak for memory-0 rules.
- Post hoc support bound (`movedbound.json`): if each panel's t-th action is a slot permutation, σ moves only slots in
  the union of their supports. When both panels' actions at clock t share a slot, that bound is 2k+1 for U1, U7 and
  M U0 (max observed 9 at k = 4) and 3k for U10, U11 and U12 (max 12). Laws without a shared slot can move up to 4k
  (U6, U16, U17, RT: max 16). E4/E5's σ moves at least 13 cards. With an edit of at most 4 letters, the first group
  cannot produce it.

## Limits
- With 4 to 12 unequal partners per window, the σ check has little power: random partners fit one relabelling 15–34% of
  the time. A consistent σ here is weak evidence, and the planned SUPPORT threshold (p ≤ .001) could not be reached even
  with full coverage (null joint coverage 4.9%). This was visible only after the null ran; the rule was not changed.
- The 8 relabelled and 8 random-deck packets cannot act as nulls for σ (relabel-invariant, deck-free); they are code
  checks only. Null B is the informative null; it keeps the equality mask, which the class does not explain.
- The class assumes substitution edits (positions stay aligned), injective letter→slot reads and an update that uses
  slots only (no card-value feedback). Position emission (W679 Rpos), card-dependent reads or skips, and homophones are
  outside it.
- The E4/E5 moved-card bound and the dealt-card count excluding c21 are post hoc. The bound assumes the E4/E5 edit
  ends by c24, which the class itself needs for σ to start at c25. Longer edits would need a chance-consistent σ.
- Fork lengths are reported per law; a compatibility p for the eyes' four forks is W767's job and was not computed.
- No decoding, keys, fitted recovery or gate run; no readable text.

## Next
1. W767 (queued) should take the fork-matching laws from here: single-transposition laws U6, U16, U17 and RT. It can drop
   U1, U7, M U0, U10, U11 and U12 for E4/E5 (support bound), unless their edit is longer than 4 letters. Cost: none
   extra; it fits W767's 80 minutes.
2. A sharper test of the same class: in a σ-class plant the unequal cells after the return are σ-moved cards, so
   whether a cell prints a moved card depends on the letters. Compare the eyes' within-window run structure (E1/W1:
   4 unequal, then 13 equal; E4/E5: 1, 3, 2 and 1 unequal among 18) with the transposition laws' run-length
   distribution, against Null B with the same number of unequal cells. Cost about 45 minutes.

WORK_SUMMARY id=W766 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=16
