# W698 — Does the deck predict when new labels first appear? (Claude Opus agent, claude-opus-5-5, 09:00–09:33 UTC)

## Result
- **Test.** Suppose the author handed out a fresh label "on demand" whenever the text first needed one, taking it from near one end of the 74 cards the seeded shuffle did not deal.
  Then the order in which those 74 labels first appear in the bodies should follow the pack.
  I measured the smallest buffer (how deep into the remaining pack each new label must reach) for the full shuffle D and the nine-swap deck D9, each read in both directions.
  Each was tested with the header and without it, with one pool shared across panels (best of all 9! panel orders) or with a fresh pool per panel: 16 cells in all.
- **Result: NOTHING.** Every cell looks like a random ordering of the same 74 cards. The best is D forward without the header, one pool, where new labels need a buffer of 54 of the 74 cards, p = .139.
  The other 15 cells give p = .32–.91. Holm at .01 needs p <= .000625 for the best cell.
  A robustness follow-up, total depth instead of worst depth, also gives nothing (best p = .119).
- **What it shows.** An on-demand assigner drawing from either end of D's (or D9's) undealt pack is impossible below the exact minimum buffer of each cell: 54-68 cards with one pool, 66-69 with fresh pools.
  Under these two scores, the order the remaining 73 swaps put the cards in shows no sign of governing when labels first appear.
  Because D9's first 74 slots are almost the identity, near-numeric (ascending-label) assignment fails too.
  Planted encoders with buffers of 1, 4 or 16 were caught in 100% of 1,536 packets (all at p = .0001). Any pure buffer under about 39 cards (one pool) or 57 (fresh pools) would have scored below every null pack.
- **What it does NOT show.** It does not exclude on-demand labels from another order (another shuffle, a cut or rotated pack, the middle of the pack), labels assigned all at once up front, or homophone tables.
  It says nothing about what a label means after its first use. There was no decoding, no label recovery and no readable text.

## Test as fixed before running
Written 2026-12-14 at about 09:05 UTC. At that point no first-use order, buffer cost or score had been computed on the eye data.
Before writing this I had read only the brief, the W698 queue section and its batch header, and the W673, W679 and W694 notes.
W687 had not yet been published.

**Question.** Suppose an encoder assigns an unused label "on demand" each time the text needs a new symbol, and takes it from near one end of the shuffled pack.
Then the order in which the 74 undealt labels first appear should follow the pack order closely, whatever the cipher does with a label after its first use.
This test asks whether the 74 undealt cards of the posted deck predict that first-appearance order better than random orders of the same cards.

**Inputs.**
- The data are `data/derived/messages.json` from origin/main, in E1 W1 E2 W2 E3 W3 E4 W4 E5 order (east1, west1, east2, west2, east3, west3, east4, west4, east5).
- They are independently rebuilt from `data/derived/trigrams.csv` (message, index, value) and must match exactly. Index from c0.
- The nine dealt labels are 50 80 36 76 63 34 27 77 33, one c0 per panel.

**Decks.**
- Start from S = 234899046. Before each draw advance s <- 16807 s mod p, with p = 2^31 - 1.
- R(n) = floor(((n-1)s + floor(p/2))/p). Starting from the identity deck, swap slot i with slot R(i+1) for i = 82 down to 1.
- D9 is the deck after the first nine swaps (i = 82..74). D is the deck after all 82 swaps, ending at state 278659395.
- D must equal `results/work/W671/deck.json` and both decks must carry the c0 tuple in slots 74..82. B means D9 or D.
- The pack is B[0..73]. Forward means B[0] is the first card; backward means B[73] (next to the dealt tail) is the first card.

**Frames.**
- F1 processes each body from c1 to the end. F3 processes it from c3 to the end; c1 and c2 (66, 5) are copied verbatim and not processed.
- In both frames every occurrence of any of the nine dealt labels is deleted ("ignored everywhere"). They are not in the pack.

**Cost of a first-use sequence.**
- Given a pack and the set of labels already used, walk the processed symbols. A label not yet used is a request.
- A request's rank is one plus the number of pack entries before it that are still unused. The label then becomes used.
- Repeats cost nothing. The cost is the largest rank over all requests. It is exactly the smallest buffer b such that every request can be served from the first b remaining cards.

**Two policies.**
- G (one global pool): panels are processed one after another in some serial order, sharing one pack that is used up as they go.
  The score is the exact minimum cost over all 9! serial orders. It is computed by subset dynamic programming:
  best(empty) = 0, and best(T) = min over p in T of max(best(T \ p), cost(p given the labels used by T \ p)).
  This is valid because the set of used labels depends only on which panels have been processed.
- P (independent fresh pools): every panel starts with the full pack. The score is the worst panel cost.

**Menu.** 2 decks x 2 frames x 2 directions x 2 policies = **16 cells**. This is the whole primary menu.

**Null.**
- Generate 9,999 uniform orderings of the 74 undealt cards with Python `random.Random(698)`, by repeated `shuffle` of the sorted 74-card list.
- The wire (the eye data) and the dealt tail stay fixed. Each null pack is scored with the same frame, policy and full order optimisation.
- A uniform pack does not depend on the deck or the direction. The same 9,999 packs therefore serve as the null for all four cells sharing a frame and policy (common random numbers).
- The tail is inclusive plus-one and lower: p = (1 + #{null score <= observed}) / 10,000. A low score means first appearances concentrate at the front of the pack.

**Decision (fixed now).**
- Apply Holm step-down at .01 over the 16 cells.
- **SIGNAL for the full shuffle**: some D cell passes Holm AND its score is strictly below D9's score in the same frame, direction and policy.
- **UNCLEAR**: a D9 cell passes Holm, or a D cell passes without strictly beating D9. D9[:74] is close to the identity, so this would point to a near-numeric assignment order, not to the shuffle.
- **NOTHING**: no cell passes.
- In every case each cell's score is reported as the exact minimum buffer. Under that cell's pack, direction and policy, any smaller buffer is impossible.
- No label recovery, decoding or fitting.

**Planted controls (bound and power).**
- For each of the 16 cells and each width w in {1, 4, 16}, make 32 planted packets. The randomness comes from `random.Random(698)` streams, separate from the null.
- Keep the eye wire's pattern and relabel its undealt labels. Walk the panels in a uniformly random serial order (policy G), or treat each panel with a fresh pack (policy P).
- In processed order, each new label gets a card drawn uniformly from the first min(w, remaining) remaining cards of that cell's pack, which is then removed. Repeats reuse the card. Dealt labels are unchanged.
- **Bound check**: every planted packet must score <= w under the planting policy. Any violation is a bug and blocks interpretation.
- **Power**: the fraction of plants whose plus-one tail meets the first Holm threshold .01/16.
  - For G plants the null distribution equals the eye's (frame, G) null exactly, because the plant is a one-to-one relabelling of the 74 undealt labels and a uniform pack absorbs it.
  - For P plants the relabelling differs per panel, so each P plant is scored against the same 9,999 null packs itself.
  - The G invariance is also checked empirically on four plants with their own 999-pack nulls.

**Independent checks** (a separate implementation, in Node, with no shared code):
- Costs by physical deletion: a list of cards, find the index, then splice it out.
- Exhaustive enumeration of all 9! serial orders for the eight G cells on the real packet, and for 40 null packs per frame. These must equal the DP exactly.
- Exhaustive tiny instances: packs of 3-7 cards and 2-5 panels. Check that the DP equals brute force over all orders, and that the cost equals the smallest b for which a literal buffer simulation succeeds.
- Disagreement blocks interpretation until resolved.

### Follow-up 1: total depth instead of worst depth (fixed 09:21 UTC, after the primary result, before running)
The primary score is a maximum. One label chosen by hand, or one late exception, can push it up even if almost every other new label sat near the front of the pack.
This follow-up asks the robust version of the same question.
- **Score**: the sum of the ranks of all requests, i.e. the total depth into the remaining pack. Everything else is unchanged: frames, dealt labels ignored, packs, directions and the 16 cells.
- **Policy G**: the exact minimum total over all 9! serial orders, by the same subset dynamic program with sums in place of maxima. It is exact because the cost of a panel depends only on the set already used.
- **Policy P**: the sum over panels of each panel's total against a fresh pack.
- **Null**: the same 9,999 null packs. Lower tail, plus one, Holm .01 over the 16 cells.
- **Decision**: the same as the primary, but as a follow-up after a NOTHING its error budget is separate. Any pass is exploratory and needs a fresh prediction before it counts. D still has to beat D9 strictly in the same cell.
- **Checks**: the DP is tested against brute force over all orders on tiny instances. The eight G cells on the eye data are tested by Node enumeration of all 9! orders, with physical deletion.
- **Power**: the same planted packets (widths 1, 4, 16) are rescored by total depth. For G plants the eye null serves by the same invariance; for P plants the sum is vectorised over the null packs.

## What was run
Python 3.12 (standard library plus numpy, already installed) and Node 24, no installs or downloads. At most two processes ran at once.
The scripts are in `scripts/work/W698/`. Run them from a folder holding `messages.json` and `trigrams.csv` (from `data/derived/`) and `deck_W671.json` (= `results/work/W671/deck.json`):

```
python -I w698.py prep            # decks, checks against W671, frames
python -I w698.py tiny            # 2,983 tiny instances: DP = all orders = literal buffer
python -I w698.py null F1         # 9,999 null packs, G and P (12.7 s); same for F3 (13.3 s)
python -I w698.py plants          # 1,536 planted packets, bound check (21.6 s)
python -I w698.py power           # plant power; numpy P recount of both eye nulls (165.5 s)
python -I w698.py invariance      # G-null invariance on four plants, 999 own null packs each
python -I w698.py eye             # 16 eye cells, p-values, Holm, verdict
python -I fu1.py                  # follow-up 1 (total depth): tiny checks, nulls, eye, plants (218 s)
node check.cjs                    # independent Node replay: physical deletion, all 9! orders (79 s)
```

The plants continue the same `random.Random(698)` stream after the 9,999 null packs. `fu1.py` regenerates exactly the same planted wires and asserts that their max scores equal the stored ones.
Compact receipts are in `results/work/W698/`:
- `eye.json`: 16 cells with scores, p, Holm, optimal orders and request-rank profiles.
- `fu1.json`: follow-up cells, null summaries and plant power.
- `plants.json`, `invariance.json`, `tiny.json`, `check.json` (the Node replay) and `null_hist.json` (histograms of the four null distributions).
The bulk null score lists and planted wires were left out; the commands above rebuild them.

**Checks, all passed.**
- The data match `trigrams.csv` exactly. D equals W671's deck, the end state is 278659395, and both D and D9 carry 50 80 36 76 63 34 27 77 33 in slots 74..82.
- The Node replay rebuilds data and decks itself and recomputes every cost by deleting cards from a list.
  It enumerates all 362,880 serial orders for the eight one-pool eye cells (max and sum scores) and for 40 null packs per frame.
  Its tiny-instance checker compares brute force, a literal buffer simulation and the Python DP on 1,500 instances.
  There were 0 mismatches.
- numpy's vectorised fresh-pool cost reproduces the bitmask cost on all 2 x 9,999 null packs.
- 2,000 further tiny instances check the sum DP against all orders.
- The four plants' own 999-pack nulls have the same quantiles as the eye null: median 60-62 against 60-62, 1% point 47-48 against 48.

**Overlap.**
- W673 tested direct generator columns, and W679 tested decoders from a common start. W694 looked at dealt labels at forks.
- W680, W682-W692 and W697/W699 all decode with D or the stream. None of them asks when each label is first used, so nothing here repeats their menus.
- W687 (undealt order against the openings, by a clock residue measure) was not yet published when this note was written.

## Results

### Primary score: the exact minimum buffer (worst request rank)
The processed bodies hold 86-125 undealt symbols per panel (frame F3). They use 51-62 distinct undealt labels each and all 74 together.
In each cell, "one pool" is the minimum over all 9! panel orders and "fresh pools" is the worst panel.

| Deck | Direction | Frame | One pool: buffer (p) | Fresh pools: buffer (p) |
|---|---|---|---:|---:|
| D9 | forward | F1 | 67 (.796) | 67 (.507) |
| D9 | forward | F3 | 57 (.316) | 67 (.353) |
| D9 | backward | F1 | 68 (.837) | 68 (.632) |
| D9 | backward | F3 | 58 (.393) | 69 (.618) |
| D | forward | F1 | 68 (.837) | 68 (.632) |
| D | forward | F3 | 54 (.139) | 68 (.478) |
| D | backward | F1 | 65 (.710) | 66 (.376) |
| D | backward | F3 | 67 (.910) | 68 (.478) |

- **Null (9,999 random orders of the same 74 cards).**

  | Frame, policy | Min | 1% | Median | Max |
  |---|---:|---:|---:|---:|
  | F1, one pool | 39 | 48 | 62 | 74 |
  | F3, one pool | 40 | 48 | 60 | 73 |
  | F1, fresh pools | 57 | 60 | 67 | 74 |
  | F3, fresh pools | 58 | 62 | 69 | 74 |

- **Decision.** No cell passes Holm (the smallest p, .1391, is far above .01/16 = .000625), so the verdict is **NOTHING**. The D-beats-D9 comparison never arises.
- In F1 every panel's first request is the header's 66, so 66's pack position alone fixes the fresh-pool score of every panel. This is why the fresh-pool scores for F1 are equal across panels. F3 removes that.
- The best one-pool orders (diagnostic only): for D forward F3 the order is E2 E5 W4 E4 W3 E3 W2 W1 E1. Its 74 request ranks start 50, 16, 6, 46, 39, 43, 54, 45, 1, 47, i.e. scattered over the whole pack.

### Follow-up 1: total depth (sum of request ranks)

| Deck | Direction | Frame | One pool: total (p) | Fresh pools: total (p) |
|---|---|---|---:|---:|
| D9 | forward | F1 | 1277 (.512) | 11746 (.351) |
| D9 | forward | F3 | 1309 (.706) | 11756 (.353) |
| D9 | backward | F1 | 1342 (.808) | 12195 (.657) |
| D9 | backward | F3 | 1356 (.885) | 12161 (.653) |
| D | forward | F1 | 1213 (.218) | 11829 (.405) |
| D | forward | F3 | 1176 (.119) | 11403 (.145) |
| D | backward | F1 | 1262 (.441) | 12112 (.598) |
| D | backward | F3 | 1294 (.631) | 12514 (.864) |

- **Null medians.**

  | Frame, policy | Median | 1% point |
  |---|---:|---:|
  | F1, one pool | 1275 | 1087 |
  | F3, one pool | 1269 | 1088 |
  | F1, fresh pools | 11972 | 10663 |
  | F3, fresh pools | 11952 | 10773 |

- **Decision.** None passes; the verdict is NOTHING. D forward without the header is the best cell under both scores, but only at p = .12-.14, one of 16 cells and 32 tests in all.

### Planted controls
- The 16 cells x 3 widths x 32 packets give 1,536 planted packets.
- **Bound.** There were 0 violations: every plant scored at most its width under the planting policy. Widths 1 and 4 hit their bound exactly; width 16 scored 15-16.
- **Power.** It was 100% at the first Holm threshold for every cell and width, under both the max and the sum score (all p = .0001).
- **The two policies are not interchangeable.**
  - A one-pool planted encoder scored under fresh pools gives 55-74, indistinguishable from the null. That is why both policies were tested.
  - Fresh-pool plants also pass the one-pool score.

## Limits
- The menu is 16 cells, plus 16 in the follow-up (32 tests). There is one shared null of 9,999 uniform orders of the 74 undealt cards per frame and policy, used as common random numbers across decks and directions.
- The scope is exactly what is stated: on-demand assignment from the front of D[:74] or D9[:74] in either direction, with the dealt cards outside the pack, starting at c1 or c3. The one-pool score is the best of all 9! serial panel orders; the fresh-pool score is per panel.
- **Not tested:**
  - other pack orders (the next shuffle N, cut or rotated packs, a start in the middle);
  - dealt cards returned to the pack;
  - processing within a panel in any order other than reading order;
  - labels assigned all at once before encryption;
  - homophone tables.
- The score uses only the order of first appearances. It makes no assumption about, and gives no information on, what happens to a card after its first use.
- Both policies are compatible with W679's common start. Fresh pools literally reset per panel. With one pool, an already assigned table repeats the labels of a repeated text.
- No decoding, label recovery, fitted key or gate. The eye data were read only for this structural score. The usage cap was not reached (7% at the last check).

## Next
1. **Cut and next-shuffle packs** (about 30 min): the same DP for on-demand labels from any of the 74 cyclic cut points of D[:74], D9[:74] and the next full shuffle N continuing from 278659395. The null takes the same minimum over cuts. It closes "the author cut the pack first".
2. **On-demand homophones** (about 40 min): if each letter received a new label whenever its current label had been used k times, first-use times would be tied to later label frequencies and to repeat gaps. Test this pack-free prediction against a label-shuffled null that keeps the opening tree.

WORK_SUMMARY id=W698 verdict=NOTHING readable=no gate=none eye_data=yes minutes=33
