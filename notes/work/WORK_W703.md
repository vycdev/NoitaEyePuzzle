# W703 — Use a lore word to build the moves on D (Codex worker 2, GPT-6, 2026-12-14 09:38:16–10:42:56 UTC)

## Result

None of the 1,176 lore spellings produced a complete English or Finnish panel. The longest legal prefix on D9 or D was 12 characters.
All 112,896 primary settings needed more than 37 distinct letter slots before the first panel ended.
Across all possible shuffle stops after the deal, every common registry rule needed at least 80 slots, even with one panel omitted.
On D9 and D, every Unicode-sorted keyword through ten normalized characters needed more than 37 slots on E3 alone.
Other ways to use a keyword, including different moves or several slots for a single letter, remain open.

## Test as fixed before running

Fixed before decoding, 2026-12-14 09:40:03 UTC. [Batch 37](IDEA_QUEUE.md#batch-37-2026-12-14t090730z-ranking-job-by-worker-5), Tier 1. The deal, panel relationships and all nine texts have prior exposure. There is no holdout, key fitting or recovery gate.

* Prior check in notes/IDEAS.md and data/research-map.json for keyword XGAK, keyword deck, q_bank and lore prefix cuts. The October position-dependent XGAK trials (IDEAS, “Position-dependent XGAK”, 18,816 cases) built initial decks from keywords. The later dictionary work predates the deal. [W681](WORK_W681.md) used the registry to seek the deal seed. [W672 D](WORK_W672.md) and [W691](WORK_W691.md) used generator-built tails. Here only the moves and optional naming depend on the word, with the published deck at reset. No exact duplicate found.
* Own only this note, scripts/work/W703/, results/work/W703/ and generated/work_W703/. Use data/derived/messages.json in engine order E1 W1 E2 W2 E3 W3 E4 W4 E5, independently rebuilding the observations from data/derived/trigrams.csv base-5 digits. Check results/work/W671/deck.json by regenerating S=234899046, p=2147483647, s←16807s mod p before each draw, swapping i=82 down to 1 with floor((i s+floor(p/2))/p) on identity. Require D9, D stop states 1465118639, 278659395 and c0=slots 74..82, singleton 1914101305. Reset per panel at c1 or c3, keeping the earlier frame verbatim. Start from D9 or D as is or swap the preceding glyph into zero.
* Take only word then seed_spelling in line order in results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl. Normalize with scripts/tier1_keyword_deck.py normalized_keyword, merge equal words retaining origins. Use scripts/tier1_keyword_xgak.py q_bank unicode_sort and sha256_sort, separately supplied or inverted **tail** permutation. For each emission find the unique slot r of its glyph. Reject zero. Swap r with zero, gather slots 1..82 according to row r, constant row 0 or row (t mod normalized length) mod 83 with t starting at zero per payload. Count equal banks/schedules and naming aliases separately.
* Test 1..27 EN, 1..30 FI, and spread FI ranks 1+floor(81j/29), j=0..29. Use batch A–Z, optional ÅÄÖ, space last, and the same symbols reordered by first in-alphabet occurrences in the keyword then unused symbols. Stop each panel's literal test at first illegal slot or completion, independently for each set and regardless of packet status. Record first contradictions. Separately take the union of r in natural order without stopping at a literal failure, stopping only on a forbidden zero or 38th distinct slot. Since r is forced before naming, either contradiction rules out any common injective naming of ≤37 slots for that rule. A smaller union proves compatibility only.
* Check independent direct sorting and card-to-slot scatter for both directions, deck stops, all first mismatches and packet decisions. Plant both prose languages using data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, uppercased, runs outside respective letters collapsed to single spaces. Include non-ASCII, repeated words, long keys, top and off-inventory faults. Check forward replay with framing. Compare D to 99 Python Random(703) shuffles of its first 74 cards with fixed tail, one common shuffled head per replicate across the first 12 distinct normalized words and all D settings. Report maximum legal literal prefix on any panel, also common depth across all nine and across E1/E4 under a single setting. Descriptive only. No credit for the chosen deal, a score or a short match.
* Read every complete literal panel. Flag sustained English or Finnish anywhere and stop widening on credible text. A solution requires readable bodies under one rule across all nine with independent exact re-encryption including framing. A completed miss closes only this menu. Any unresolved caps or checks stay UNKNOWN.

### Follow-up A — Could the deal have stopped early, or the word change between panels?

Fixed while the primary pass runs, before examining any additional stops or uncut supports. A 38th slot in E1 could hide very different behavior elsewhere. The nine dealt labels cannot distinguish stops 9..82 ([W672 C, E, J](WORK_W672.md) studied other moves at these stops). Repeat the exact primary menu at **every** such stop, merging equal decks and marking overlap. Include the two primary decks for replay. Test every panel independently for literal readings and count its full distinct nonzero support through the end or forbidden top. For each panel retain only sets of at most 37 for the next check. Permit even unrelated registry words, row programs, deal stops, frames and resets by panel. If a panel has no set, or a pair has no union of size ≤37, that refutes the relaxed packet too. Count witnesses only, never infer a naming. A compatible pair alone earns nothing. Apply the same reading and exact replay rules.

Use a separate implementation that factors the current rank into a swap-only slot and a cumulative tail permutation. Compare first failures to the primary receipts, verify small cases including noncommuting rows, and check against explicit physical updates and bilingual synthetic packets. Record the per-panel minima, including whether a single damaged panel could explain a rejection. As a second descriptive control, for D and the same 12 words hold the positions of 66, 5, 48, 49 and the nine dealt cards fixed while uniformly shuffling all other slots with a fresh Random(703) stream for 99 replicates. This conditions on common early obstacles including the first ranks. Report the same three prefix maxima and minimum full-panel support. No significance claim.

### Follow-up B — Does the Unicode result depend on which short words are in the registry?

Structural test, conditional on no credible reading in the literal passes. No additional spelling inputs, names, candidate strings or fitted keys. A stable Unicode sort consults only the relative order and ties of the normalized code points. Exhaust ordered partitions of positions for lengths 1 through 9, including ties and all rotations. Attempt length 10 as a separate complete stratum if the observed rate permits within the job budget. Check counts independently by surjection counts. Report the last completed length, any cap UNKNOWN. Prior term check for ordered Bell, weak order, Fubini, tie and order patterns found e.g. 1169-FUBINI5 on a different source code.

For each pattern use the same two endpoint decks, both frames, both resets, three row selectors and both tail directions. Count only the support contradiction on E3, the longest panel, then extend any ≤37 case to the remaining eight panels in natural order without clearing support. Require zero compatible packets to close a length. Any pass stays unresolved, with no attempt to choose a naming or read a fitted key. Verify independently with direct stable sorting and physical replay on small exhaustive lengths, larger samples and every E3 survivor. Check the bound on complete planted packets, including ties, inverse and clock cases. Count nominal settings including rotational, periodic and registry overlap. This tests a whole move class and overlaps the registry trial.

### Follow-up C — How many slots would the whole registry packet actually need?

Fixed after A, while B finishes. The primary cutoff and A's individual minima cannot say whether a 74-character inventory (as in W672 C, motivated by the 74 undealt positions) could ever suffice. Reuse A's complete 73-deck menu, without enlarging the word or move choices. Take the uncut union of forced nonzero ranks under one common program and also the smallest union after allowing any **one** panel to be dropped. Count all union sizes and report the minima. A value above 74 rules out every fixed one-slot-per-symbol alphabet of that size or smaller in the corresponding scope. A smaller value implies only compatibility. No fitted names or additional literal readings. Require a second, physical card replay against the track method at every event, and check the union logic on the supplied-key plants. Failed verification or a cap stays UNKNOWN.

## What was run

Run from the repository root with the system Python 3.9.6 and clang++ (C++17). Use assertions throughout. All source is under [scripts/work/W703](../../scripts/work/W703/). Length ten splits into two parts according to whether the first symbol sorts strictly before the second. At most two compute processes ran concurrently.

```sh
src=scripts/work/W703
mkdir -p generated/work_W703/modules
export TMPDIR="$PWD/generated/work_W703"
for name in tracks patterns
do
  clang++ -std=c++17 -O3 -fmodules-cache-path="$TMPDIR/modules" "$src/$name.cpp" -o "$TMPDIR/$name"
done
python3 -B "$src/screen.py"
python3 -B "$src/report.py"
python3 -B "$src/follow.py"
python3 -B "$src/certify.py"
python3 -B "$src/patterns.py" 1 9
python3 -B "$src/patterns.py" 1 8 --fast
python3 -B "$src/patterns.py" 10 10 --fast --part 2
python3 -B "$src/patterns.py" 10 10 --fast --part 1
python3 -B "$src/follow.py" --full
```

* `inputs703.py` checked 1,036 base-5 triples, all draws and swaps against W671, both stops and the singleton. The deal from ascending slots 74..82 is 50, 80, 36, 76, 63, 34, 27, 77, 33. Those are frame controls. The c1 payload has 1,027 symbols and c3 has 1,009. The preceding symbol for c3 is 5.
* Both origins on every registry line normalize identically. There are 1,176 distinct keys, including two with non-ASCII and eleven longer than 83 code points. The clock uses the normalized length before reducing the index modulo 83. The twelfth distinct word is `LIGHT_BULLET_TRIGGER_2`.
* The menu has 1,176 × 2 sorts × 2 directions × 3 selectors × 2 decks × 2 frames × 2 resets = **112,896** nominal packet trajectories. Six literal displays apiece make 677,376 packet displays or 6,096,384 panel displays. Letter order cannot change a first illegal slot, so the two displays share one membership check. The spread test uses the October **ranks** with the batch FI30 letter order, including space last.
* There are 4,385 distinct directed 83-row banks among 4,704. Per frame, the 14,112 selector programs reduce to 13,147 by exact row equality at every possible nonzero rank or time through the longest payload, merging constant programs across selectors. Including both decks and both resets gives 105,176 such programs across frames. Keeping distinct naming orders with these programs gives 649,128 literal rules. These counts merge equal programs. The trials still overlap.
* `checks.py` and `screen.py` took 22.01 and 473.76 seconds for controls and the paired screen. `machines.py` compared 7,410,689 forced events on the targets and 3,805,667 on shuffled heads. One decoder swaps then gathers a physical list. The other sorts character/index pairs or UTF-8 SHA-256 hex keys directly, swaps the two label positions and scatters all positions by translation. Their traces and first failures agreed. `report.py` re-counted the saved contradictions.
* `follow.py` and `tracks.cpp` took 175.70 seconds including 12 bilingual planted packets, all stops and the pinned controls. Stop 78 is a self-swap and leaves stop 77 unchanged. All 74 nominal stops give 4,177,152 packet programs before this merge, 4,120,704 afterwards, with 4,007,808 beyond the two endpoints. The uncut pass checked 37,086,336 panel paths and 4,194,876,672 payload events, excluding controls. It matched every primary packet decision and 3,048,192 primary panel/inventory first failures.
* Receipts are in [results/work/W703](../../results/work/W703/). `registry.json` indexes words from zero, origins by one-based line and zero-based field, axes by mode, inverse flag, selector, then deck, frame and swap flag. `report.py:expand` reads the four compressed `first_*.json` tables. Each record has the packet's failing panel, payload offset, forced rank and support, then nine triples of (legal length, next rank). Add the frame length to get the raw column. See `main.json`, `complete.json`, `axes.json` and `audit.json` for rollups. In `tracks.json`, groups 0, 1, 2 and 102 respectively mean D9, D, other stops and D restricted to the first 12 words. The fourth entry of each minimum record gives the actual stop, overriding the D placeholder for intermediate decks.

## Results

### Primary literal trial

**No complete panel** under any ordinary or keyword-first order. There were no complete outputs to read. Every program reached 38 distinct slots inside E1. There was no forbidden top or cap. Offsets below are zero-based in the payload. Prefix maxima in the second column are for any one panel, with no reset after a mismatch.

| Deck and frame | Longest EN / FI / spread | Best common depth across all nine | Best common depth on E1 and E4 | E1 offset of 38th slot |
|---|---:|---:|---:|---:|
| D9 c1 | 0 / 0 / 0 | 0 | 0 | 37–77 |
| D9 c3 | 0 / 0 / 9 | 0 | 0 | 38–74 |
| D c1 | 0 / 0 / 12 | 5 | 7 | 37–69 |
| D c3 | 10 / 12 / 12 | 0 | 0 | 38–71 |

The first slot is independent of every keyword. At c1 the glyph 66 has rank 66 on D9 and 54 on D. Only 54 is in any of the three inventories, in spread FI. At c3 the first three panels start with 48 and the others with 49. Their ranks are 48 and 49 on D9, 49 and 6 on D. Neither pair is covered by one literal inventory. Swapping the preceding glyph to zero leaves these slots unchanged.

I read both renderings of the first maximum in each inventory. These incomplete prefixes reproduced the ciphertext up to the mismatch including framing. None gives sustained language.

| Word, rule, panel | Ordinary | Keyword first | Next illegal rank |
|---|---|---|---:|
| ATTAINMENT, SHA-256 rank, D c3 unchanged, W2 | `FPQNMJHTHV` | `EOPKJFCSCV` | 79 |
| REAPS, Unicode clock, D c3 unchanged, E4 | `FZJVINZDOWÖG` | `BZGVFKZPLWÖC` | 72 |
| CLOUD_WATER, inverse Unicode rank, D c1 unchanged, E4 | `T TJÅYAHBFHÖ` | `P PRÅYCTLWTÖ` | 4 |

### Controls

All 2,304 known-text round trips passed over 520,704 letters, including the full alphabet, repeated passages, repeated and accented keywords and a long clock wrap. All 2,304 off-inventory faults and 768 illegal top reads were located. All 384 tests of a late 38th slot followed by a legal panel passed. No scoring or readability threshold was trained on the controls.

For D only, the 12-word comparison covers 576 trajectories per deck or 31,104 nominal panel displays. In each column the same rule must reach the stated depth on the indicated panels. Counts include ties, with a larger prefix or smaller support favorable. The second control fixes the four early glyph positions in addition to the tail.

| Measure | D | Free head median | Free as good / 99 | Pinned median | Pinned as good / 99 |
|---|---:|---:|---:|---:|---:|
| Longest legal prefix anywhere | 8 | 8 | 50 | 8 | 76 |
| Best minimum over nine panels | 4 | 3 | 42 | 4 | 72 |
| Best minimum over E1 and E4 | 4 | 3 | 46 | 4 | 72 |
| Fewest slots on any full panel | 47 | — | — | 48 | 28 |

### Follow-up A

A card has a slot in a deck that performs only the swaps. Call it u. If P maps those slots to the actual slots, then the read is r = P(u). Both versions exchange the same two labels with the top, so P still relates them after the swap. Each tail scatter d then updates P to d ∘ P with slot zero fixed. Starting at identity proves the recurrence by induction, including when r selects the next row.

| Minimum distinct slots over all uncut paths | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D9 | 45 | 45 | 50 | 46 | 54 | 52 | 50 | 51 | 48 |
| D | 44 | 46 | 50 | 45 | 53 | 52 | 51 | 50 | 48 |
| Other distinct stops | 42 | 44 | 48 | 43 | 52 | 50 | 50 | 48 | 47 |

Every panel independently exceeds 37. No support sets remain to join. Even giving each panel a separate spelling, program, stop, reset, frame and naming cannot rescue a single panel in that range. The strongest individual obstruction is E3, which also rules out 38–51 slots for any complete packet in this registry menu. The longest literal prefix at intermediate stops was 14. Zero complete panels and zero top failures.

`certify.py` took 1.06 seconds. It restored intermediate decks by undoing swaps from D, independently sorted the rows, checked all 36 recorded minima (including the 12-word comparison) and re-encrypted 4,062 payload events plus framing. A separate four-card check compared every card's slot after each of 23,328 steps. It covered all 36 ordered pairs of tail permutations, including 18 noncommuting pairs, every three-read sequence and every choice between the two permutations at those steps.

### Follow-up B

In Unicode mode, two keys of the same normalized length with identical order and ties give identical rows. Assign each code point its index in the sorted set of distinct code points. A new position can join any one of g existing groups or start a new one in any of g+1 gaps. Removing the last position uniquely undoes that choice. This enumerates every possible order pattern once per length. Each count with g groups was checked independently by inclusion-exclusion, counting sequences on g symbols that omit none. Some patterns may be impossible after normalization. Testing this superset is conservative.

`patterns.cpp` used stable counting sort and the same slot recurrence. `patterns.py` first verified 30 full packets on known keys. The slower independent route used comparison sorting, explicit swaps and physical scatters. It checked every setting through length five, then all 48 settings on every 32,749th pattern starting with the first in each stratum, and any E3 survivor. The order of the 48 cells in `orders_*.json` is direction, selector (rank, zero, clock), deck, frame, swap. The E3 test uses 134 or 136 payload glyphs.

Lengths 1–9 took 669.63 seconds of native search. They covered 7,685,705 patterns, or 368,913,840 nominal setting checks. No E3 path used 37 or fewer ranks. For length ten the two reset variants of each deck/frame have identical swap-only slots for at least 63 E3 events. A common prefix that exceeds 37 therefore rejects both. With constant or clock rows the cumulative permutation is also shared across decks at equal payload times. All cases left by this shortcut go through the full test. Before expanding, both implementations agreed through length eight (fast repeat about 27 seconds). The split counts follow from swapping the first two positions, with the tied cases in bijection with length nine.

Length ten finished in two concurrent parts of 47,580,151 and 54,667,412 patterns, taking 1,422.30 and 1,755.36 seconds respectively. The 63-event shortcut covered 4,877,918,502 of 4,907,883,024 settings. Again none got through E3. All initial E3 slots are legal nonzero slots and consecutive glyphs differ, so a held-top rejection cannot explain this result.

Across lengths 1–10 that is **109,933,268 order patterns × 48 = 5,276,796,864 nominal checks** with 191,664 direct physical rechecks. There are aliases across periods, rotations and selectors. In particular 557 registry entries of these lengths account for 422 distinct patterns already represented here. This checks an entire class of Unicode sorts without adding strings to the literal registry. There is no comparable inference for a cryptographic hash, which depends on the actual bytes.

### Follow-up C

The minimum was **80 slots**, even after dropping whichever panel helped each rule most. The published deal leaves 74 positions outside the nine dealt cards. Even an arbitrary set of 74 positions anywhere in the pack is too small for one fixed slot per symbol under these moves.

| Number of distinct nonzero slots | Programs using all nine panels | Programs after best one-panel omission |
|---|---:|---:|
| 80 | 22 | 401 |
| 81 | 5,935 | 123,554 |
| 82 | 4,114,747 | 3,996,749 |

In `follow.py --full`, the physical pack and the swap-only recurrence agreed at every one of the 4,194,876,672 target events. The physical version found each glyph by searching the current deck, swapped with zero, then scattered every card. For each panel omitted, the calculation combined the union of all earlier panels with the union of all later panels. Each of the 12 known-key packets covered each inventory on three panels, preserving the expected union on omission. Full replay took 904.04 seconds. [unions.json](../../results/work/W703/unions.json) stores both histograms by stop group. This count requires a common program across panels, unlike the independent minima in A.

## Limits

The 80-slot bound applies to the registry and these deterministic programs, frames and resets. The all-short-word bound is only for the Unicode mode on D9 and D and a 37-slot limit. Lengths use normalized code points. Neither test covers a changing assignment of letters to slots, multiple slots per letter, different update rules or a different starting pack. A high slot count says nothing about readability under such systems. The controls are descriptive and the deal was known. No fitted key, planted recovery gate or cipher identification was attempted. All declared strata completed.

## Next

No further spelling sweep recommended. If independent evidence supplies a specific many-to-one assignment of 82 slots to letters and a rule for choosing among copies, test that rule against the forced paths and replay each copy choice (about 30 minutes for the endpoint decks).

WORK_SUMMARY id=W703 verdict=NOTHING readable=no gate=none eye_data=yes minutes=65
