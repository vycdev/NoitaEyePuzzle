# W678 — Test the West 2 deck-lookup chain with a fixed rule and nulls (Claude Opus agent, claude-opus-5-5, 07:01–07:14 UTC)

## Result
I counted every deck lookup link in all nine bodies. A link is a symbol whose slot in the seeded deck holds an earlier symbol 1-4 places back. The search covered the rounding and truncation decks, D, its inverse and powers up to 3, and compared the real decks with 1,000-20,000 random decks per null.
- **The other eight messages show no excess.** They have fewer such links than random decks give (410 against about 472). The best single cell (D^-1, gap 2: 19 links against about 10) is not significant once the 48-cell menu is counted (corrected p 0.09-0.17).
- **West 2's six-symbol chain is rare but isolated.** About 1 random deck in 350-450 gives a chain that long somewhere in the 12-map menu, and about 1 in 7,000-20,000 under the rounding D itself. But it is the only such chain, it was found after looking, and nothing like it appears elsewhere.
- **Stage 2 was not run.** Under the rule fixed in advance the excess is not established, so the swap-updated deck rule was not tried. The verdict is UNCLEAR only because the chain's rate (0.2-0.3%) falls between the rule's two thresholds.
- **The deck-autokey reading fails outright.** The obvious mechanism behind the chain is x = D[c_k] - c_(k-m). In every one of its 48 settings the bodies need 73 or more distinct values to cover 95% of symbols, far more than a 27-30 letter alphabet allows.

This closes lookup chains as evidence that the bodies were made by looking cards up in D. It does not test other ways the deck could enter the cipher.

## Test as fixed before running
Written 2026-12-14 07:03 UTC, before any lookup statistic was computed on the eye data. The only exception is the W2 chain itself, which was given in the queue.

**Inputs.** `data/derived/messages.json` on origin/main.
- Natural order E1 W1 E2 W2 E3 W3 E4 W4 E5. Positions are zero-based; c0 is the dealt first symbol.
- Bodies are c1..end. c1 = 66 starts the shared header. c0 is excluded because the deal fixes it.
- Two decks, both from state 234899046, descending i = 82..1, with one 16807 step before each draw:
  - rounding deck Dr: j = (i*s + p//2)//p
  - truncation deck Dt: j = floor((i+1)*s/p)
- Dr and Dt agree at 54 of 83 slots. Dt's tail is 51 80 36 76 63 34 27 77 33.

**Link.** For a map M, gap m and body position k (with k-m >= 1), a link is M[c_k] = c_(k-m).
- Maps: Dx^e for x in {r, t} and e in {+1, -1, +2, -2, +3, -3}, giving 12 maps. Identity is excluded.
- Both directions are covered: "D[c_(k-m)] = c_k" is the same link as "D^-1[c_k] = c_(k-m)".
- Gaps m = 1..4. Together this gives 48 count cells.
- Deduplication: a link event at (message, k, m) counts once per distinct body prefix c1..c_k. This stops the shared openings from being counted several times.

**Statistics.**
- C (count): link events per cell. Menu statistic: the smallest per-cell upper-tail p, menu-corrected by the null distribution of that minimum. The pooled total over all 48 cells is also reported.
- L (chain): the longest chain in one message under one map. A chain is a set of positions k1 < ... < kL with M[c_(k(j+1))] = c_(kj) and every step between 1 and 4. W2 under Dr gives L = 6 at positions 1, 5, 6, 7, 8 and 12 (symbols 66 54 69 46 32 26). Menu statistic: the maximum over the 12 maps.
- R (run): the longest run of consecutive gap-1 links. W2 has a run of 4 symbols at positions 5-8.

**Nulls.** 1,000 replicates each, with numpy seed 678 fixed before looking. Every replicate uses the same positions, gaps, maps, deduplication and messages.
- N1: two independent uniform random permutations, standing in for Dr and Dt.
- N2: the rounding and truncation decks of one uniformly random Park-Miller state per replicate. This keeps the Dr/Dt overlap.
- N3: uniform random permutations conditioned on the real decks' tails in slots 74..82. This matches the one property for which D was selected.

**Data sets.**
- A (primary, outside the selection): the eight messages other than W2. Every event whose prefix equals W2's is dropped, which also drops the shared 66 5 49 75 54 opening and the 54 -> 66 link.
- B: all nine messages, including the post-hoc chain.
- Sensitivity only: bodies from c0.

**Decision rule.** The excess holds if either of these is true under all three nulls:
- C on data set A has corrected p <= 0.01, or
- L on data set B has P(L >= 6) <= 0.001.

Otherwise the excess is not established and stage 2 is not run. The verdict is NOTHING if every decision p is above 0.05, and UNCLEAR if any falls in between.

**Power control.** Synthetic no-repeat bodies with the real lengths, with a fraction f of planted links c_k = Q^-1[c_(k-1)] under a random Q.

**Stage 2 (only if the excess holds).** Start from Dr at state 278659395 and predict c_k = Dcur^-1[c_(k-1)]. Between symbols, make one swap at slots round(82*u1) and round(82*u2) from the continuing stream, either carried across messages or reset per message.

**Added at 07:07, before running it, outside the decision rule.** A deck-autokey diagnostic: x_k = (M[c_k] - c_(k-m)) mod 83 for the 12 maps and lags 1-4. A lookup link is the case x = 0. The reading fails if every setting needs more than 30 values to cover 95% of events.

## What was run
Scripts are in `scripts/work/W678/`. To regenerate, run `git show origin/main:data/derived/messages.json > messages.json`, then in that folder:
- `python w678_links.py messages.json main_R1000.json 1000`
- `python w678_extra.py 20000`
- `python w678_fix.py`
- `python w678_autokey.py`
- `python w678_cycles.py`

They need Python 3 and numpy. Seeds are 678, 6781, 6782, 6783 and 6784.

**Self-checks.** The power-of-a-permutation identities are verified. The W2 chain is reproduced exactly: positions 1, 5, 6, 7, 8, 12 under Dr^1. Under Dt only D[69] = 54 and D[32] = 46 survive, so the longest Dt chain in W2 is shorter.

**Main run.** 3 nulls x 1,000 replicates x 4 data sets (A, B and two c0 sensitivities). A 50-replicate smoke run came first. Its menu-correction code was then made exchangeable (each null replicate scored against the other replicates plus the observed value). That is a code fix, not a rule change.

**Refined chain rate.** 20,000 replicates per null on data set B, plus an exploratory lower-tail view of the totals.

**Correction found during the power control (before the verdict was written).** The fixed min-p statistic has a resolution floor. With 48 discrete cells and ties, about 48 of every 1,000 null replicates sit at the smallest possible per-cell p. That makes the corrected p's floor about 0.05, so the pre-fixed bar of p <= 0.01 could never be met. The power control confirmed it: the min-p statistic detected 0 of 20 synthetic sets even with 10% planted links. I recomputed C with a max-z statistic (z-score per cell against the same null decks, with the maximum over cells calibrated by the same nulls) and kept the same threshold. With max-z the power control works: 2/20 detected at about 9 planted links, 18/20 at about 18, and 20/20 at 27 or more.

**Literal deck-autokey diagnostic.** 48 settings.

**Exploratory, not in the rule.** The lower tail of the link totals, an early/late split, and the cycle structure of Dr with the cycle distances of adjacent pairs.

## Results

| Test (data set) | N1 random perms | N2 random-seed decks | N3 tail-conditioned |
|---|---|---|---|
| C, max-z corrected p (A, eight messages) | 0.161 | 0.173 | 0.086 |
| C, max-z corrected p (B, all nine) | 0.246 | 0.276 | 0.095 |
| C, old min-p corrected p (A; floor about 0.05) | 0.221 | 0.200 | 0.124 |
| Pooled links, observed / null mean (A) | 410 / 470.9 | 410 / 472.2 | 410 / 474.6 |
| L: P(chain >= 6), 1,000 replicates (B, fixed rule) | 0.0020 | 0.0020 | 0.0020 |
| L: P(chain >= 6), 20,000 replicates (B) | 0.0022 (44 hits) | 0.0028 (56) | 0.0024 (47) |
| L: chain >= 6 under Dr^1 only, 20,000 replicates | 3 hits | 1 | 1 |
| L: chain >= 6 under any power of one deck | 21 | 35 | 21 |
| R: P(gap-1 run >= 4) (B) | 0.018 | 0.019 | 0.018 |
| Longest chain in A (eight messages) | 4 (P(>=4) about 0.6) | | |

- In every max-z test the strongest cell is Dr^-1 at gap 2 (19 links in A against about 10, z = 2.9-3.3). Its 48-cell corrected p stays at 0.09-0.28.
- In 20,000 random decks the null maximum chain is 7 four times. Chains of 6 or more occur at 0.22-0.28% under the full 12-map menu.
- Bodies from c0 give the same chain (6, P 0.002) and corrected count p of 0.32-0.63 (old min-p statistic).
- **Deck-autokey:** all 48 settings use all 83 values. The fewest values covering 95% is 73 (Dr^-1, lag 3), and the top 30 values cover at most 51% of events. A 27-30 letter cipher of this form is excluded for these maps and lags.
- **Decision:** the excess is not established, so stage 2 was not run. The verdict is UNCLEAR under the fixed rule, because the chain p of 0.0022-0.0029 lies between 0.001 and 0.05.

**Exploratory, outside the rule: a link deficit.** The bodies have fewer lookup links than random decks give.
- Most of the deficit is at gap 1. Summed over the 12 maps, data set A has 78 links against a null mean of 115-118 (sd 10.5-13.4), giving lower-tail p of 0.0005-0.002. The deficit appears in both the early part (k <= 40: 14 against 30.3) and the late part (64 against 87).
- By map, D^1 is normal (Dr^1 10, Dt^1 12 in A). The low counts are spread over D^-1, D^±2 and D^±3.
- Dr is one 79-cycle plus a 4-cycle. Dt is 78 + 4 + 1.
- The per-distance breakdown of adjacent pairs inside the big cycle shows no coherent avoidance pattern. Only distance 2 is low (3 against 9.7, p 0.007 among 14 bins).
- Allowing roughly 10 post-hoc looks (5 sums x 2 tails), this is a weak, unexplained anomaly at about p 0.005-0.02. It is not a lead.

## Limits
- The menu covers lookup links M[c_k] = c_(k-m) for 12 maps (two decks, powers ±1..3) and gaps 1-4. It does not cover:
  - lookups through a deck that changes between symbols (stage 2 was gated off),
  - lookups with offsets other than the 48 autokey settings,
  - decks other than the two posted ones.
- The chain rate of about 0.2-0.3% corrects for maps, gaps and messages, but not for the choice of the pattern type itself. The chain was noticed after the fact, among many kinds of pattern one could look for, so the real chance of "some striking pattern like this" is higher. Positions 2-4 and 9-11 break the chain.
- The pre-fixed count statistic could not reach its own threshold (the min-p floor described above). It was replaced by max-z with the same nulls and threshold before the verdict was written. Both versions give p above 0.05 for the count test, so the decision does not depend on the fix.
- The pre-fixed chain threshold (P <= 0.001 at 1,000 replicates) was missed at 0.002. The 20,000-replicate refinement estimates the same quantity and agrees (0.0022-0.0029).
- The link deficit was not part of the pre-fixed rule (a one-sided test for excess). Its p-values are exploratory. No fresh data exist to retest it directly.
- The data, the deck and the W2 chain were all known before this test. The drop-W2 data set A is the only held-out part.

## Next
- **Simulate deck ciphers started from D.** Encrypt public English and Finnish text with the repository's known-key deck ciphers (GAK, XGAK, near-class with one swap, ring), starting from Dr. Compute the same 48-cell link counts and gap-1 sums against random-seed decks. If ciphers that start from D naturally leave a deficit (or an excess) of D-lookup links, the observed deficit becomes a test of "D is the bodies' initial deck"; if they leave none, the deficit is noise. About 60 minutes.
- **Stop pursuing the West 2 chain** unless a stated cipher predicts it. One isolated six-symbol chain at about 1 in 400 for this menu, with no excess anywhere else, is not a foothold.

WORK_SUMMARY id=W678 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=13
