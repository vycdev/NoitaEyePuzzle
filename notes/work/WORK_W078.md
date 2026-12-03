# W078 — Try the locked-research quote under alternating alphabets (Codex worker, GPT-6.2 Sol, 2026-12-03T11:15:31Z–2026-12-03T11:37:08Z UTC)

## Result

Two alternating alphabets failed at all 12 predeclared placements of the 107-letter Abandoned Hut quote.
Every window assigned different glyphs to the two E’s in `HERE`, which fall in the same phase.
The no-double plant passed all 49 held-out predictions. A single withheld corruption broke exactly one prediction.
The quote still failed with freely chosen phases. Its letter counts also ruled out every one of the 90 full-width body placements, even with arbitrary reordering.
The result covers this wording and two fixed charts. Other wordings and encoders with more output choices per letter remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T11:17:03Z, before opening Eye inputs or generating controls.

- Use the exact contiguous Abandoned Hut quote in F2216-30 as normalized by W042. Uppercase and keep ASCII A–Z. Train on `HEREIMSAFEIAMSAFEILEFTTHEOTHERSBEHIND` (37 cells). Withhold `ANDIHAVELOCKEDMYRESEARCHSOTHATONLYTHOSEWITHREALUNDERSTANDINGCANREACHIT` (70 cells). [F2216-30](../gather/GATHER_2216.md#information), [W042](WORK_W042.md)
- Read `data/derived/trigrams.csv` in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop raw index 0 from each message. Evaluate zero-based body starts 0, 9 and 24, where all 107 cells fit. The published lengths 98,102,117,101,136,123,118,119,113 make 12 of 27 proposed cells eligible. Independently reconstruct the trigrams from physical rows in `data/derived/messages.json`. These are the only Eye data inputs. Evaluate no positions outside the quote at each tested alignment.
- At each window learn separate injective letter-to-glyph charts on the training prefix at even and odd body clocks. Cross-phase glyph overlap is legal and swapping the names of the two charts gives the same test. Predict every suffix cell whose letter was seen in training in the same phase, before inspecting any suffix glyph. Qualify only with an injective training map, at least six predicted cells per phase, every prediction correct and both charts still injective and consistent across the full quote. In both implementations verify that any qualifying alignment re-encrypts all 107 glyphs exactly. Record prefix, full and qualifying counts and the earliest within-phase pair contradiction, with ties broken by the earlier first index.
- For the positive control use the W042 placement E3 start 9 and all nine W042 body lengths. With Python `random.Random(78001)`, sample each chart as an independent ordered sample of 26 distinct glyphs from 0 through 82. Take the first of at most 10,000 attempts for which the encoded quote has no adjacent doubles and shares at least one glyph across phases for different letters. Fill the rest with uniform no-double glyphs, including joins. For the negative control replace the latest predicted suffix glyph by the smallest glyph unused in the encoded quote and different from its two current neighbors. The positive must qualify exactly at its planted alignment, and the corrupt control must qualify nowhere, retaining an exact prefix at that alignment and losing exactly one correct prediction.
- For 199 draws from `random.Random(78002)`, shuffle quote positions separately within each training or withheld piece and clock parity, ordered as piece then quote-relative parity 0, 1. Keep the Eye glyphs fixed and reuse each shuffled quote across all 12 windows. The statistic is the number of qualifying windows, and the inclusive tail is `(1 + null draws with at least the observed count) / 200`. Replay all 12 Eye windows, both controls and the null counts independently. A replayed qualifying Eye alignment with tail at most .05 gives `SIGNAL` as a conditional crib lead. Zero qualifying windows with passing controls gives `NOTHING` for the fixed quote and starts under alternating injective alphabets. A qualifying alignment without the tail criterion, or a control or replay discrepancy, gives `UNCLEAR`. The English crib was supplied, so a match alone carries no readable-decryption or recovery-gate credit.
- Targeted searches of the idea ledger and research map found the source and paraphrase proposal, plus W042 in the queue and work note. W042 failed with one fixed substitution. This screen uses two injective charts, which assign the adjacent T letters in `LEFTTHE` to different phases, and requires separate withheld prediction in each. I2216-2 itself was a documentary paraphrase comparison. No earlier exact two-phase test was located. Reuse W042's CSV reader, framing and fixed quote. [I2216-2 audit](../check/CHECK_2216.md#ideas)

### Follow-up 1 — Can a different schedule rescue two charts?

Fixed at 2026-12-03T11:21:35Z after the alternating screen and before scoring this relaxation.

- Use the same literal 107 letters, starts, eligible windows and body clock. Allow either injective chart at each quote position, even across a reset or phase slip. For each window build a bipartite graph between letters and glyphs, with one edge for each distinct observed pair. Every chart is a matching. Two charts suffice exactly when the graph's maximum degree is at most two, because each component then is a path, an even cycle or an isolated vertex. Report the first position exceeding degree two, prioritizing a letter witness if both sides first exceed the bound at that position, and give the three positions witnessing it. Check the prefix and clause separately, with the originally eligible menu held fixed, to see whether independent charts on each piece would help. Zero compatible full windows closes the exact crib for arbitrary schedules of two injective charts at those starts. A surviving window would establish compatibility only, and the original alternating prediction test would still govern the primary verdict.
- Replay the original plant and fault, and make a no-double two-chart plant for E3 start 9 with phase flipped from quote cell 37 through the end. Use disjoint ordered samples of 26 glyphs from seed 78003 and preserve the original plant's filler, repairing either join with the smallest permissible glyph if necessary. Require the phase-slip plant to pass the alternating prefix, fail alternating withheld prediction, and pass the arbitrary-phase graph. Independently re-encrypt its 107 cells using the supplied schedule. Corrupt the latest withheld cell whose letter has two distinct observed glyphs and whose original pair occurs more than once, assigning the smallest glyph unused in the quote and different from its two current neighbors. This must violate the two-chart bound on the letter side and be exactly one deletion from compatibility. Test the reverse constraint separately with three different letters emitting a single glyph in a tiny window.
- For robustness, find the exact fewest quote positions to omit before arbitrary two-chart compatibility becomes possible. Weight each edge by frequency, retain at most two distinct edges incident to each letter and glyph, and maximize retained weight. A retained pair can keep all its occurrences, and any compatible subset has this form. Compute the maximum via a unit-edge, capacity-two min-cost flow and independently replay by branching on an overloaded glyph after a letter-wise weight bound. Use a 100,000-node replay cap per window. Exhaustively enumerate subsets as a third check on 512 tiny seeded samples of lengths 1 through 12 over four letters and four glyphs, including explicit one-sided and mixed congestion examples. Use seed 78005, uniformly choosing length and then each pair. A cap, discrepancy or failed control makes the affected follow-up result UNKNOWN.
- Use a second control law for the robustness score. Draw 399 packets with seed 78004 by uniform position shuffles over the union of each body's eligible windows, independently by body, rejecting adjacent equal glyphs in that union. Keep the local glyph histogram, the quote, the overlap between tested windows and their body placements fixed. Allow up to 10,000 attempts per body per packet, and treat any cap as UNKNOWN. Leave any locations beyond those windows alone. Score the maximum retained weight over all 12 windows and compute the inclusive upper tail. Replay every score with the second optimizer, and the observed and control degree certificates from the physical glyph reconstruction. Use the robustness tail as a diagnostic of accidental partial agreement under this null. An exact false-crib certificate or small tail in this relaxation does not reopen the primary transcript or count as readable text.

### Follow-up 2 — Do the letter and glyph counts permit any alignment?

Fixed at 2026-12-03T11:27:29Z after the phase-schedule test and before computing the count-based result.

- Within each of the original 12 fixed 107-cell windows, allow arbitrary pairing of the quote's letter occurrences with the window's glyph occurrences, and up to any equal number of omissions on each side. Keep the two injective charts and free choice of phase. Use the counts of each letter and each glyph, with no position information. Report the exact maximum number of pairable occurrences, the resulting minimum equal omissions, and the gap from the fixed-pairing optimum in Follow-up 1. This also bounds any order-preserving alignment with equal gaps on the two sides. If the maximum is below 107, the entire unchanged quote cannot come from that window even with arbitrary reordering, and any balanced gap allowance below the measured deficit is impossible. A full pairing is compatibility with the counts only.
- An admissible pairing breaks each letter and glyph count into at most two nonempty groups, one per distinct incident pair. The two sides must share the same multiset of group sizes. Conversely, pair equal-sized groups on opposite sides and merge any duplicate letter–glyph edge. The resulting graph has degree at most two, so its edges split into two injective charts. Maximize the weight of the common multiset by dynamic programming over the counts of groups of size two and above, retaining the largest feasible number of singleton groups for each state. Singleton groups may be dropped individually. Cap a profile at 1,000,000 states. Independently compute the intersection using all group counts, including singletons, in a mixed-radix bitset capped at 50,000,000 bit positions. Any cap or disagreement leaves the affected result UNKNOWN.
- Require a full count pairing for the two clean 107-cell controls, and independently validate the two fixed one-sided capacity controls (one letter to eight different glyphs, and eight different letters to one glyph, both with exact retention two). Require a full count pairing after interleaving the four glyph types in the fixed eight-cell `AAAABBBB` count control, whose actual pairing exceeds degree two. Compare the profile methods with direct integer pair allocation on those tiny controls and 256 draws from seed 78006, each with a common length uniformly sampled from 2 through 8 and independently sampled letters and glyphs from four symbols on each side. No statistical tail is attached to these exact compatibility certificates, which use the same exposed quote and windows.

At 2026-12-03T11:30:31Z I stopped the initial run during the first synthetic control, before any count-based Eye evaluation. The planted multiplicities would require a 46.2-billion-position bitset in the replay. For these two controls the supplied full pairing is itself a certificate of the maximum. Both scripts check its degrees and exact counts directly. The state caps, tiny exhaustive checks, Eye method and decision rule are unchanged.

At 2026-12-03T11:32:16Z the first packed Eye replay had capped on E3 start 0. That attempt remains capped. For the replay retry use the same bit budget with a smaller exact encoding. Each group's count in a common profile is bounded by the smaller of the two inventory bounds. A bit mask before each shift removes states that would exceed that count. All future operations add groups, so this prunes only states that could never be shared. Retry the originally capped window with this representation and retain both bit-cap figures in the receipt. The primary optimizer and compatibility decision are unchanged.

### Follow-up 3 — Could another body start hide the same quote?

Fixed at 2026-12-03T11:33:24Z after the fixed-start count test and before scoring any additional placement. This expands only the placement menu for the same normalized 107-letter quote. The primary training boundary and original twelve-window grade stay fixed.

- Examine every start where the full quote fits after the same frame removal, 90 windows in all and 78 outside the primary menu. Use only a necessary count condition. Let `M` be the sum of the two highest glyph frequencies in a window. With at most two fixed letter-to-glyph charts, a letter can account for at most `M` of its occurrences. Thus the sum, over quote letters, of the positive excess above `M` is a lower bound on omitted letter cells, even if the positions can be arbitrarily reordered and the charts need only be functions. Any positive bound closes the full unchanged quote at that placement under this relaxation. A bound of zero leaves that placement open. No statistical tail or affirmative inference is attached to the bound.
- Maintain a rolling histogram on the CSV bodies. Replay from the physical rows by recounting each window and explicitly maximizing over pairs of distinct glyph types. Require the eight-A, eight-distinct-glyph control to give six omissions and a no-double two-chart copy of the exact quote placed at E3 body start 14 to give zero. Construct the latter from the first test's encoded quote, filling the rest of that synthetic body uniformly with no-double glyphs including the joins, seed 78007. Check that the supplied charts can still render the moved encoding with their phase names exchanged. No body text beyond the tested quote windows is graded.

## What was run

Python 3.9.6, with the commands below in order. The primary replay rebuilt all 1,027 body glyphs from physical rows and matched the CSV-derived body digests. Both implementations scored all 12 Eye windows, 24 original control windows and 2,388 permuted-quote windows.

```sh
python3 -B scripts/work/W078/screen.py
python3 -B scripts/work/W078/replay.py
python3 -B scripts/work/W078/schedule.py
python3 -B scripts/work/W078/schedule_replay.py
python3 -B scripts/work/W078/counts.py
python3 -B scripts/work/W078/counts_replay.py
python3 -B scripts/work/W078/placements.py
```

| Test | Exact work | First completed run and replay |
|---|---|---:|
| Alternating charts | 12 Eye, 24 control, 2,388 null windows | 0.10 s + 0.11 s |
| Arbitrary phase schedule | 180 fixed-window segments from the eyes and four control packets, 515 tiny checks and 4,788 null windows | 53.98 s + 5.33 s |
| Arbitrary pairing | 12 Eye windows, two full-pairing controls and 259 tiny cases | 7.80 s + 4.58 s |
| All placements | 90 Eye windows plus the relocated and eight-cell controls, with both recounts in one process | 0.11 s |

The schedule replay used at most 608 branch states in any search. No shuffle needed more than 36 attempts per body. The completed unrestricted-pairing replay matched all 12 exact scores. Its initial bitset cap for E3 start 0 is recorded as 184,602,600 positions. The exact masked retry used 410,256. Seven compact receipts total about 149 KiB. A second end-to-end run reproduced their contents apart from timing fields. [Receipts](../../results/work/W078/)

## Results

### Alternating charts

| Input | Windows | Exact prefixes | Exact whole quotes | Qualifying windows |
|---|---:|---:|---:|---:|
| Eyes | 12 | 0 | 0 | 0 |
| No-double plant | 12 | 1 | 1 | 1 |
| Withheld fault | 12 | 1 | 0 | 0 |
| 199 within-phase quote shuffles | 2,388 | 0 | 0 | 0 |

The first conflict was the pair of E’s at zero-based quote indices 1 and 3 in all 12 Eye windows. For example, E3 start 9 has glyphs 47 and 75 at those two cells. The adjacent T’s at quote indices 21 and 22 fall in opposite phases, so alternating addresses the double-letter issue without resolving the earlier E conflict. All 199 null draws tied the observed count of zero, giving the inclusive tail 200/200 = 1.00. [Primary screen](../../results/work/W078/screen.json), [physical replay](../../results/work/W078/replay.json)

The E3 start 9 plant re-encrypted all 107 cells and predicted 25/25 even and 24/24 odd withheld cells, covering 10 and eight distinct letters respectively. Glyphs 58 and 81 legitimately served different letters in the two phases. The fault at body index 115 changed glyph 75 to 1 and reduced odd predictions to 23/24; even predictions stayed at 25/25. The only coherent passage read in a qualifying window was the supplied quote on the plant. No Eye window reached the held-out prediction stage. [Control receipt](../../results/work/W078/screen.json)

### Arbitrary phases and arbitrary pairing

At quote indices 1, 3 and 9 every Eye window assigns the first three E’s to three distinct glyphs, so choosing either chart freely at each cell cannot repair the prefix. The clause separately needs three E glyphs at indices 44, 49 and 54 in all 12 windows. The maximum letter degree over each whole window lies between 14 and 16. The exact omission counts below are balanced between the two inventories in the last column. Omitting a fixed pair in the preceding columns removes one occurrence from each side. [Degree and weight certificates](../../results/work/W078/schedule.json), [independent branch replay](../../results/work/W078/schedule_replay.json)

| Body | Start | Prefix omissions | Clause omissions | Full omissions, fixed pairing | Full omissions per side, any pairing |
|---|---:|---:|---:|---:|---:|
| E2 | 0 | 14 | 35 | 67 | 28 |
| E2 | 9 | 14 | 37 | 68 | 31 |
| E3 | 0 | 14 | 37 | 67 | 28 |
| E3 | 9 | 13 | 37 | 69 | 29 |
| E3 | 24 | 14 | 37 | 67 | 30 |
| W3 | 0 | 14 | 36 | 69 | 31 |
| W3 | 9 | 13 | 36 | 64 | 31 |
| E4 | 0 | 13 | 38 | 68 | 27 |
| E4 | 9 | 14 | 37 | 68 | 28 |
| W4 | 0 | 14 | 38 | 66 | 33 |
| W4 | 9 | 13 | 38 | 70 | 35 |
| E5 | 0 | 13 | 36 | 66 | 32 |

The best fixed-pairing score kept 43/107 cells at W3 start 9. Across 399 matched no-double packets the maximum over the same menu ranged from 41 to 47 with median 43. There were 306 null maxima at least 43, giving an inclusive upper tail of 307/400 = 0.7675. The phase-slip plant had an exact alternating prefix and 0/49 correct alternating predictions. With the supplied slip schedule it reproduced all 107 glyphs. Both clean controls needed zero omissions. Each one-glyph corruption needed exactly one. [Schedule receipt](../../results/work/W078/schedule.json)

Reordering raised the exact retained totals to 72–80 out of 107, an increase of 33–41 cells across the windows. The strongest count-only pairing was E4 start 0, with 27 omissions required on each side. Both complete synthetic pairings passed. The two tiny one-sided capacity controls retained two of eight cells each, while the deliberately interleaved eight-cell sample supported all eight cells after reordering. The profile methods and direct integer allocation agreed in all 259 tiny cases. [Count results](../../results/work/W078/counts.json), [packed replay](../../results/work/W078/counts_replay.json)

### All body placements

The two most frequent glyphs together account for at most 11 glyph occurrences in any eligible window. The quote contains 16 E’s. Even if the positions are reordered and distinct letters can share a glyph, two fixed charts therefore leave at least five E occurrences unmatched. Summing the deficits over all letters gave a lower bound of 5–14 dropped quote cells across the 90 windows, with 0/78 additional windows passing the bound. The relocated 107-cell plant at E3 start 14 gave zero deficit and reproduced the encoded quote after the phase names were exchanged. The eight-A control gave a six-cell deficit. [All-placement receipt](../../results/work/W078/placements.json)

## Limits

The predeclared held-out test applies to the exact 107-letter A–Z quote at starts 0, 9 and 24. The all-placement result is a separate necessary count condition for the same quote anywhere it fits after the same frame removal. Its omission bounds are lower bounds. The stronger exact minima apply only to the 12 original placements and the stated relaxations. The shuffles condition on the original Eye windows, inventories and menu. They give no evidence about other quotes, different normalization, extra emitted glyphs or models with more than two fixed emissions per letter. No unknown-key recovery gate was run.

Work finished short of an hour because the phase, ordering and placement checks exhaust the fixed wording with two charts. Another clock, reset or alignment would still obey the count bound. A useful further trial would require a change to the quote, its normalization or the emission law.

## Next

If source evidence supplies a different wording or normalization, freeze it and apply the all-placement count bound before training charts. Estimated cost 10 minutes.

WORK_SUMMARY id=W078 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
