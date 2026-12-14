# W716 — Can a scattered alphabet rescue the deck autokey? (Claude Opus agent, claude-opus-5-5, 10:25–11:34 UTC)

## Result
- **Tested:** W701's swap-to-top deck autokey on the seeded deck (D or D9; common-start frames only, as W679 requires),
  with the letters now allowed to sit on **any** set of at most 37 of the 82 ranks (holes, any order, any naming), and the
  autokey arithmetic done on those scattered rank values: y = x +/- k, k = a shared primer for the first L letters, then
  the earlier letter, earlier rank or their sum. 48 machines x primer lengths 1-41 = 1,968 cells, each an exact yes/no
  question over every primer and every scattered set: is there a primer whose decoded letters use at most 37 ranks in all?
- **Result: NOTHING.** No cell admits one. All 1,968 are proved impossible at 37 letters (so also at 30 and 27) by a
  branch-and-bound search, and every proof was confirmed by a second, independently written breadth-first search
  (1,966 on the whole cell, 2 on a 12-chain subset). No primer and set survive, so there was nothing to decode or read.
- **Why it fails:** for primers up to about 16-23 letters a single residue chain already needs more than 37 different
  ranks for every primer digit; beyond that each chain alone fits, but two chains together (712 cells) or three or more
  (327 cells, all at L >= 21) cannot be fitted inside one 37-set. A planted English or Finnish text under the same rules
  always fits in its own 27 or 30 ranks (768/768 planted runs).
- **Not shown:** primers longer than 41 letters (the per-position version of this question is still open), homophones
  (several ranks per letter), arithmetic mod 83 on slots, per-panel starts, and decks or updates other than W701's.

## Test as fixed before running
Written 2026-12-14 about 10:30 UTC, before any search ran on the eye data (two additions at 10:57 and 11:07, both still
before the eye run, are marked). Spec: `### W716` in `notes/work/IDEA_QUEUE.md` (batch 39) plus the batch header. Built
on W701 (consecutive-rank autokey closed, scattered sets open), W088 (primer elimination), W693 follow-up 3 (set-union
obstruction with complementary masks), W679 (one common start; F1 excluded).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from c0;
re-derived from the base-5 digits in `data/derived/trigrams.csv` and compared cell by cell. D9/D regenerated (S =
234899046, s <- 16807 s mod p before each draw, swap i with floor((i s + floor(p/2))/p) for i = 82 down), compared with
`results/work/W671/deck.json`, end states 1465118639 / 278659395, c0 in slots 74..82. Nothing fitted on the eyes.

**Machines (W701's, common-start frames only).** Deck B in {D9, D}. Frames: F2 = payload c3.. with 5 swapped into slot 0
at reset (66, 5 kept verbatim); F3 = payload c1.. with B untouched (common held top). F1 (c0 swapped to the top, a
different start per panel) is left out because W679 excludes per-panel starts. Per symbol c: r = current slot of c, r = 0
rejected; y = r - 1 in Z82; swap slots r and 0; U0 nothing more, U1 rotate slots 1..82 left by r. Autokey y = x + sign*k
mod 82, sign in {+1, -1}; k[t] = p[t] for t < L (primer common to all nine panels, restarted per panel), else x[t-L]
(KX), y[t-L] (KY) or x[t-L] + y[t-L] (KXY). 2 x 2 x 2 x 2 x 3 = 48 machines; L = 1..41 gives 1,968 (machine, L) cells;
limits A = 37, 30, 27.

**Family (universally quantified).** Plaintext letters sit on ANY set X of at most A of the 82 ranks (holes allowed,
any order, any injective naming); the arithmetic uses those rank values. Primer digits are any of the 82 values (this
includes primers spelled in the alphabet). Necessary and sufficient for this family: some primer makes the union of all
decoded x over the nine panels have at most A distinct values. Each residue chain j (t = j, j+L, ...) depends only on
p[j], so the question is: choose one of the 82 sets S_j(p) per chain so that the union has at most A members.

**Method, implementation A (direct).** Decode every chain for each of the 82 primer digits (sequential decoder) and
store S_j(p) as an 82-bit mask, digit identity then discarded. Drop options with more than A members (a chain with none
left = single-chain exclusion). Drop duplicates and supersets (a subset option is never worse). Compulsory bits: the
union U of each family's intersection must be used; drop options with |S u U| > A and repeat to a fixed point. Pairwise
consistency: an option survives only if every other family has an option whose union with it and U has at most A
members (pair tables by integer matrix products; a family pair with no compatible option = pair exclusion). Then a
depth-first search: branch on the family with fewest remaining options, forward-filter all families against the new
union and pair tables, back off on any empty family. Cap: 5,000,000 mask extensions (each union tested in the search)
per (machine, L, limit); pair tables are counted separately. Over the cap = UNKNOWN.

**Implementation B (independent).** Chain cells as affine formulas x = a + s*p (s in {+1, -1, 0}) built from the y
stream by coefficient recursion, never by decoding; option masks from these; complement masks; breadth-first
intersection in layers (start full, intersect one allowed complement per family, keep residues with at least 82 - A
free ranks, merge identical residues, drop residues contained in another), families in ascending order of option
count. Empty layer = REJECT. Same 5,000,000 extension cap. A and B must agree wherever neither caps; any disagreement
stops the run for debugging. Both implementations together get at most 25 CPU minutes each on the eyes.

**Exact symmetry reduction (added 11:07 UTC, before any eye search, after the controls showed caps on artificial
sign-minus cases).** For sign -1 with KX or KXY every chain cell is x = a + p (coefficient +1), so adding d to every
primer digit shifts the whole union by d and keeps its size. Feasibility is therefore unchanged when one chain is pinned
to digit 0: A pins the chain with the most distinct legal options, B independently pins chain 0. Applies to 16 of the 48
machines; checked before the eye run against exhaustive enumeration (tiny decks), full-size brute force (L = 2, 3),
unpinned verdicts and bilingual plants (`controls_sym.py`).

**Second pass for capped cells (added 10:57 UTC, still before any eye search).** A cell where A hits the cap gets the
same search on subsets of its chains (a contradiction on a subset closes the whole cell): first the 12 chains with the
largest minimal option sets, then every window of 12 consecutive residues, same 5,000,000 cap per subset; a subset
REJECT must also be confirmed by B on that subset (B cap counts as unconfirmed, reported separately). Cells still open
stay UNKNOWN.

**Order.** Lengths upward; limit 37 first; a proved REJECT at 37 is inherited by 30 and 27, otherwise those limits run.
For every cell record: verdict, the reason (single chain / compulsory bits / pair table / joint search), the number of
chains individually excluded, extensions used. Margin statistic (context only, not part of the rule): the smallest
union over all primers where it can be computed under the same cap (searching limits upward from the best single-chain
bound), else a lower bound.

**Success / failure rule.** REJECT in every cell at 37 closes this family (every common primer of length 1..41, every
set of at most 37 ranks, every naming) for the 48 machines. A feasible cell (some primer and set with at most 37 ranks):
decode the rank streams for every surviving primer up to 20, check exact re-encryption of all nine panels by W701's
independent forward encoder, report index of coincidence and repeat structure of the rank streams against the
planted English/Finnish packets, render them under a fixed frequency-order display (most frequent rank shown as space,
then ETAOIN... for EN / AIETNS... for FI; no naming search) and read them. Readable only with sustained English or
Finnish; a frequency display cannot be a solution by itself. UNKNOWN cells stay UNKNOWN.

**Controls, all before the eye run.** (1) data and deck checks; (2) tiny decks (6-8 cards, modulus n-1, 2-3 random
panels, L = 1-3, limits 1 to n-1): exhaustive enumeration of whole primers gives the exact minimum union; A and B verdicts
must match at every limit, random and planted; (3) full-size brute force for L = 2 and 3 on the jointly impossible plants
(all 82^L primer combinations): exact minimum union equals the search verdicts; (4) sparse bilingual plants: English EN27
and Finnish FI30 Kalevala text (Python Random(716) windows, eye payload lengths, the eye's shared openings copied so the
ciphertext openings agree as on the eyes) named onto a random scattered set of 27 / 30 ranks that contains 0 and 81 (so
x + k crosses slot 81), random primer, encrypted by W701's forward encoder under all 48 machines at L in {1, 7, 23, 41}:
the true primer's union must equal the set used, A must report FEASIBLE at the plant's limit and at 37 (B at the plant's
limit, smaller cap), and any returned primer must decode and re-encrypt exactly; (5) artificial jointly impossible chains:
plants where residue j draws its letters from its own rank set (disjoint 20-sets for L = 2-4, random 18-sets for
L = 7, 23, 41; each chain individually legal at 37): verdicts checked against the exhaustive brute force at L = 2, 3 and
between the implementations at larger L.

## What was run
Python 3.12 with numpy 2.5, no installs or downloads; scripts in `scripts/work/W716/` plus W701's
`scripts/work/W701/w701lib.py` (deck, frames, y streams, decoder, forward encoder), run from a folder holding
`messages.json`, `trigrams.csv`, `deck_w671.json` and the two Kalevala texts as `kal_en.txt`, `kal_fi.txt`:

```
python controls.py       # data/deck, 400 tiny decks, 384 bilingual plants, 288 jointly impossible plants   (570 s)
python controls_sym.py   # translation-pin checks: 300 tiny decks, 80 artificial, 96 bilingual plants        (289 s)
python eyes.py           # 48 machines x L = 1..41, limit 37 first, A + B, subset pass                       (450 s)
python confirm2.py       # B confirmation on 12-chain subsets for the 2 cells where B capped                  (1 s)
python margin.py eyes 1,2,3,5,8,13,21,30,41 900          # context: smallest union, binary search             (225 s)
python margin.py eyes 13,21,30,41 600 38                 # context: upward walk from 38                       (600 s)
python spot.py           # third check: brute-force pair proofs and KY sets on 65 sampled eye cells
python summarize.py      # tables.json
```

CPU on the eyes: A 208 s, B 79 s (well under the 25-minute caps). Compact results in `results/work/W716/`:
`eye_cells.json` (every cell: verdicts, reasons, extensions, single-chain counts, pair exclusions, subset pass),
`eye_summary.json`, `tables.json`, `controls.json`, `controls_sym.json`, `confirm2.json`, `spot.json`,
`margin_eyes.json`, `margin_eyes_walk.json`.

Overlap: W701 closed the same machines for letters on any block of consecutive ranks; W088 and W678 used raw labels mod
83; W693 follow-up 3 used the same set-union idea for emitted-card row programs. None tested scattered rank sets inside
the deck-autokey arithmetic. Finished notes read before writing up: W700, W702, W703, W705, W707, W708, W709, W715, W717; no overlap.

## Results

### Controls (all passed, before the eye run)
| Check | Result |
|---|---|
| messages.json vs base-5 digits; D/D9 vs W671; c0 deal | 1,036 / 1,036 cells; equal; states 1465118639 / 278659395 |
| Option masks: direct decoding vs affine formulas | equal in every control and every eye cell |
| Tiny decks (6-8 cards, L = 1-3), A and B vs exhaustive whole-primer enumeration, every limit | 2,392 / 2,392 limits agree (400 cases, half planted) |
| Bilingual plants, scattered EN27 / FI30 sets containing 0 and 81, 48 machines x L = 1, 7, 23, 41 | 384 / 384 true unions = set used; A FEASIBLE 768 / 768 (plant limit and 37); 768 / 768 returned primers decode and re-encrypt exactly; B FEASIBLE 271, capped 113 (300,000 cap), never wrong |
| Jointly impossible plants (each chain legal alone) | 96 / 96 brute-force agreements at L = 2, 3; A and B never disagree; 26 / 288 unpinned cases capped (sign-minus, L = 23, 41) |
| Translation pin (sign-minus KX/KXY) | 1,814 / 1,814 tiny limits vs enumeration; 80 / 80 artificial cases decided by both pinned A and pinned B, agreeing with brute force (32) and with unpinned A wherever it decided (20; unpinned A capped 28); 192 / 192 plants still FEASIBLE with exact re-encryption |

The brute-force cases show why the joint search matters: with residue 0 drawn from one 20-set and residue 1 from a
disjoint one (planted union 40), other primers sometimes fit both chains in 30-36 ranks, so the planted union is not
the minimum; the searches found exactly the brute-force minima.

### Eye result: every cell excluded
| | Cells | REJECT at 37 (A) | confirmed by B | Feasible / UNKNOWN |
|---|---:|---:|---:|---:|
| all 48 machines, L = 1..41 | 1,968 | 1,968 | 1,966 whole cell + 2 on a 12-chain subset | 0 / 0 |

REJECT at 37 is inherited by 30 and 27. All eight (deck, frame, update) streams decode every body without a top read and
agree on every shared opening. One cell (D/F3/U0/+/KX, L = 41) needed the subset pass (A capped on the whole cell, the
12 chains with largest minimal sets were proved impossible by A and B; B also rejected the whole cell). Two cells
(D/F3/U0/+/KXY L = 41, D/F3/U1/+/KX L = 39) were proved by A while B capped on the whole cell; B rejected a 12-chain
subset of each that A also rejects (`confirm2.json`). Largest search: A 5,000,007 extensions (the capped cell), B
5,000,073.

### How each cell fails (limit 37)
| Primer length | Single chain needs > 37 ranks | Joint: some pair of chains already fails | Joint: needs 3+ chains |
|---|---:|---:|---:|
| 1-10 | 480 / 480 | 0 | 0 |
| 11-20 | 424 / 480 | 56 | 0 |
| 21-30 | 25 / 480 | 454 | 1 |
| 31-41 | 0 / 528 | 202 | 326 |

For L <= 16 every machine is excluded by a single chain (W701-style: the chain wanders over too many ranks for every
primer digit); the best single-chain bound over all machines falls from 82 ranks at L = 1 to 38 at L = 16, 37 at L = 17
and 19 at L = 41. The last single-chain exclusion is at L = 16-23 depending on the machine; for L >= 24 every chain fits
on its own and every exclusion is joint. By reason: single chain 929 cells,
compulsory bits 565 (mostly KY cells at long L: after the primer, KY's letters x[t] = y[t] -/+ y[t-L] do not depend on the
primer at all and already use more than 37 ranks; also pinned sign-minus cells), pair tables 349, full search 124,
subset pass 1. Per machine and length: `tables.json` (`per_machine_37`, `reasons_37_by_kind_L`).

### Margin (context only)
Smallest number of ranks that any common primer can get away with, by implementation A at increasing limits
(1,000,000-extension cap per tested limit; where the cap stopped it, a lower bound). Binary search for L = 1, 2, 3, 5,
8 (all 48 machines exact) and an upward walk from 38 for L = 13, 21, 30, 41 (174 of 192 cells reached in the 10-minute
budget):

| L | 1 | 2 | 3 | 5 | 8 | 13 | 21 | 30 | 41 |
|---|---|---|---|---|---|---|---|---|---|
| ranks needed (non-KY machines) | 82 | 81-82 | 80-82 | 79-82 | 78-82 | 76-77 exact (13), >= 70 (rest) | >= 58 | >= 47 | >= 38 |

KY machines need all 82 ranks at every L >= 21 (their primer-free letters already cover every rank; 40 / 40 spot cells).
For comparison, a planted text needs only its own 27 or 30. The long-L figures are cap-limited lower bounds, not
estimates; no null was run, so these numbers are context only.

**Third check (spot).** For 25 randomly chosen eye cells whose proof is a single pair of chains, plain sequential
decoding of all 82 x 82 primer-digit pairs (no masks, no search) confirms that the pair alone needs more than 37 ranks
(25 / 25); for 40 KY cells at L >= 24 the primer-free letters use all 82 ranks (40 / 40). `spot.json`.

## Limits
- Tier 1 on exposed data; no fitted key, no gate. A REJECT is a necessary-condition proof: no common primer of length
  1-41 and no set of at most 37 ranks (any naming) makes these 48 machines produce the nine bodies.
- Primers longer than 41 letters are not covered (W701's L >= 98 argument relied on consecutive ranks). For L at least
  the body length every cell is first-block, so the open question becomes whether translates (or reflections) of the nine
  ranks at each position all fit in one 37-set.
- Only W701's machine: rank = slot - 1 after a swap-to-top hold, optional tail rotation, arithmetic mod 82, one rank per
  letter. Homophones (several ranks per letter), mod-83 slot arithmetic, deck moves driven by the letter, per-panel
  starts (F1) and other decks are not covered.
- The search caps were never the deciding factor on the eyes (no UNKNOWN), but the proofs rest on the two
  implementations; both were checked against exhaustive enumeration only on tiny decks and at L = 2, 3.

## Next
1. **Long primers, L = 42-136 (about 40 min).** Same machinery; for L >= body length the question reduces to fitting
   translates of the per-position rank sets into one 37-set (a small exact covering search). This would close the
   scattered-alphabet autokey on these machines for every primer length.
2. **Stop shifting ranks on D (no cost).** W701, W716 and the W69x/W70x width results all say the same: with D as the
   deck, rank-shift rules need far more than 37 symbols. The next deck tests should let the plaintext move cards
   (letter-driven deck updates) rather than add another shift key.

WORK_SUMMARY id=W716 verdict=NOTHING readable=no gate=none eye_data=yes minutes=69
