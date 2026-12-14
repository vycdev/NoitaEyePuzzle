# W749 — Can a short word key work with any letter placement? (Codex worker, GPT-6, 2026-12-14 14:07:48–15:04:51 UTC)

## Result

- No lore word gave a complete English or Finnish panel. The longest legal prefix had ten characters.
- Every original key class fails in all 16 machines even when the letters can occupy arbitrary positions.
- Removing every word-length rule still leaves each panel needing at least 39 nonspace positions, above the largest allowance of 36.
- Keeping the word rules but allowing 81 nonspace positions also rules out all progressions through width six, flat period seven and the specified registry and single-digit extensions.
- This leaves unrestricted 33-digit keys and other reset mechanisms open.

## Test as fixed before running

Fixed before decoding on 2026-12-14 at 14:09:03 UTC. [Batch 44 and W749](IDEA_QUEUE.md#batch-44-2026-12-14t134902z-ranking-job-by-worker-1), Tier 1. All panels, the deal and prefix structure are previously exposed. No holdout, statistical claim, unknown-key recovery or gate. Only this note and the W749 paths under scripts/work, results/work and generated/work_W749 are for writing.

* Prior check of notes/IDEAS.md and data/research-map.json for word/space resets, restart, word keys, scattered ranks and Park–Miller found earlier different rules (e.g. 2106 at word limit 12, IM11-AS full deck reset). [W715](WORK_W715.md) let all 33 clock digits vary with **consecutive** letters. [W739](WORK_W739.md) allowed scattered positions with **supplied verse**. [W703](WORK_W703.md) used the registry for deck moves. Here there is no passage assumption, the alphabet can have holes and key shapes are restricted.
* Use data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Independently rebuild base-five values from data/derived/trigrams.csv. Check results/work/W671/deck.json, c0 at slots 74..82, 66,5, the two 24/20 body prefix triples and Batch 44 trace controls. With p=2147483647, S=234899046, draw by s←16807s mod p before R(n)=floor(((n−1)s+floor(p/2))/p). Swap i with R(i+1) on identity down from 82. D9 stops after nine at 1465118639, D after 82 at 278659395. Check singleton 1914101305 separately.
* W715's 16 cells only. At c1 start with B[0] deleted or at c3 with 5 deleted, B=D or D9 at its own stop. Preserve the earlier frame verbatim. Each glyph has rank y in B with the previous glyph stably deleted. For u=16807s mod p take a=y−R(82) from u modulo 82. Keep the emitted glyph as predecessor. Space resets s to stop and j to 0 as at each panel start. Otherwise increment j and set s to u+z or uz mod p, z=1+glyph or 1+its zero-based B slot. Reject zero state. Require 1..32 letters per word, accepting final space or unfinished word.
* Literal menu uses only word and seed_spelling in results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl, skipping empty, normalized via scripts/tier1_keyword_deck.py as W703. Deduplicate. Use k[j]=cyclic Unicode code point mod 82, X(i)=floor(82i/A) for keyed order (distinct in-alphabet keyword characters first, then unused in A–Z [ÅÄÖ for FI] space order). Decode each panel independently until first violation of a=X(i)+k[j] or word rules. Read every complete panel and check independent forward replay including frames. Stop widening on sustained English/Finnish. A solution needs one common readable rule and exact re-encryption of all nine.
* Decision menu uses all 82 translates h=k+X(space) of every registry word and h[j]=b[j mod d]+q floor(j/d) mod 82, d=1,2,3 with free q and d=4 with q=0, b entries arbitrary. Test j=0..32, one h across all words and panels. Count aliases separately. Precompute possible word traces with W739/W715, force zero residue a−h to space and charge distinct nonzero residues across panels against 26, 29 and 36. Stop per bound on the first invalid word, zero state or excess. Independently traverse events from glyphs, comparing counts and first contradictions. Cap each traversal at 1,500 CPU seconds. Require verified exhaustive zero for exclusion by cell, class and size. Any pass gives compatibility only. No fitted text, name or key output. Caps, failed checks and incomplete negatives remain UNKNOWN. No conclusion for unrestricted 33-digit keys.
* Before target decisions compare to tiny explicit space values and injective placements, plant both languages with holes, progressing keys, wrap, length 32, final forms and a contradiction only on panel three. Test empty words, length 33 and zero-state faults. Use Random(749), supplied-key physical replay, W715/replay715 and W739's equation checker. Text controls from data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, runs outside language letters to space, trimmed.

### Follow-up A — Are word boundaries alone enough?

Fixed at 14:15:07 UTC while the primary scans were running, after literal failure and looking at initial primary rows. Remove the letter-capacity test entirely. Keep one dedicated space and allow all 81 other residues. For the primary families count how many h survive each panel cumulatively with word rules alone. Test additional periods in order of free coordinates, first d=4 with all q and flat d=5, then progressing d=5 and flat d=6, then progressing d=6 and flat d=7. Progressing extensions may omit q=0 when covered separately. Try larger flat periods up to 9 only if measured costs leave room. Complete strata only. A verified zero rules out even a full 82-symbol permutation for that family. Otherwise report counts, with no attempt to choose a naming.

Use symbolic branches over the first space in a word, retaining allowed values per phase and counting unused choices. Check by a different traversal using the first hit per phase from raw glyphs, with independent arithmetic. Start with E3 and W3 in opposite orders, then remaining panels in natural order. Require identical cumulative counts and sums of mixed-radix indices (mod 2^64) from the pair onward, plus tiny exhaustive and full-size planted tests including word length 32. Report nominal strata with their overlaps. Retain the 1,500 CPU second limit per traversal. Unfinished groups stay UNKNOWN.

### Follow-up B — Could long words alone rescue a short key?

Fixed at 14:20:20 UTC after seeing the primary segment results and part of the word-only counts. Take the original five classes (including the registry translations) exactly as defined, continuing cyclically or by the given progression past j=32. Remove all word-length restrictions, even allowing leading and consecutive spaces. A hit still always resets the state and key, and a zero letter state is illegal. Count the minimum number of nonspace positions needed by **each panel alone**, permitting a fresh key, cell and alphabet for every panel. This deliberately relaxes sharing. Start with E3 and W3, then the remaining panels in natural order. A minimum above a given bound excludes that panel for the corresponding class, even under the relaxation. Compatibility alone is inconclusive.

Use precomputed first matches and unions of shifted sets, checked independently by reading successive events from a newly built word trace. Compare distributions and minimum counts including zero faults, with explicit controls for long words, repeated spaces and bilingual plants. Cap each traversal at 1,500 CPU seconds across panels and report only matched complete cells. Prioritize the two longest panels if the full nine are too costly. This follow-up does not extend the unrestricted-length result to Follow-up A's added periods.

### Follow-up C — Does it help to cycle through a longer lore word with a moving offset?

Fixed after A, during B on 2026-12-14 at 14:42:39 UTC. A allows a freely progressing key of width up to six. The original registry law fixes the initial letter, direction and lack of progression. Combine the two ideas at the remaining registry widths d≥7. For either spelling order w (forward or reversed), every cyclic start r=0..d−1, take the code point of w[(r+j) mod d], plus any constant, plus q times either floor(j/d) or floor((r+j)/d), all modulo 82. The two clocks advance on finishing d letters or crossing the end of the spelling. q=0..81. Omit d≤6 since the wrap choice there just changes the initial b entries of a covered progression.

Deduplicate through j=32 up to translation and remove schedules already covered in A, then test all translations of the remainder using A's word-only relaxation. Require two independent constructions of the new schedules to agree, two independent word checks (group translations at first word versus screen first-word intersections followed by individual replay), paired and cumulative counts in A's order after the first two panels, tiny brute-force comparison and supplied-key controls with wraps. The same 1,500 CPU second limit per traversal applies. A complete joint zero rules out this added menu for the 1..32 law. A survivor would remain undecided for alphabet size and readability. No new literal readings.

### Follow-up D — Can a single exceptional word position rescue a short key?

Fixed after A and during B and C on 2026-12-14 at 14:49:57 UTC. For each **original** base h (registry with translation, d≤3 progressing, d=4 flat), let any one clock e=0..32 have any replacement value. The same exceptional digit is in force at that clock in every word of every panel, including as a possible separator. This changes neither the reset law nor the 32-letter cap. Keep the 81-nonspace relaxation in A. Count per exceptional position for the free-base families, using A's two independent domain traversals with a new phase used only once. For the registry take the union of the normalized one-edit schedules over words and e, check the generation independently and reuse the two C traversals. Include unchanged choices. Report aliases and require agreement from the initial pair onward. Check tiny full enumerations and bilingual planted substitutions including clocks 0 and 32. No naming. Zero jointly excludes this extension. All caps or discrepancies remain UNKNOWN. Cap each traversal including its registry part at 1,500 CPU seconds.

### Follow-up verification of the primary exit status

Fixed at 14:56:23 UTC after the anomalous background wait described below. Require a checked foreground process exit, the identical primary counts, extrema and checksums, and an additional physical forward check on **every** visited glyph including the point of failure. For free bases cycle the reference space across settings and subtract it from the base rather than keeping one per cell. Keep registry space choices unchanged. Use at most 975 further CPU seconds so both event passes together remain within 1,500. This verification adds no menu coverage.

## What was run

Run from the root with system Python 3.9.6, standard library and Apple clang++ (C++17). The paths below are under [scripts/work/W749](../../scripts/work/W749/) and [results/work/W749](../../results/work/W749/). Use an empty generated/work_W749 directory for a fresh run. The sweep driver keeps a cumulative CPU ledger and opens output files exclusively.

```sh
s=scripts/work/W749
t=generated/work_W749
sh "$s/build.sh" segments events boundary hits longsets longscan
python3 -B "$s/plants749.py"
python3 -B "$s/literal.py"
"$t/segments" < "$t/packet.txt" > "$t/segments.jsonl"
"$t/events" < "$t/packet.txt" > "$t/events.jsonl"
python3 -B "$s/report.py"
python3 -B "$s/aliases.py"
python3 -B "$s/breakcheck.py"
for run in boundary hits
do
  python3 -B "$s/sweep.py" "$run" R 1 2 3 4 4+ 5 5+ 6 6+ 7
done
python3 -B "$s/breakreport.py" R 1 2 3 4 4+ 5 5+ 6 6+ 7
python3 -B "$s/longcheck.py"
for run in longsets longscan
do
  "$t/$run" < "$t/packet.txt" > "$t/$run.jsonl"
done
python3 -B "$s/longreport.py"
sh "$s/build.sh" rotkeys rotsearch
python3 -B "$s/rotcheck.py"
python3 -B "$s/rotations.py"
"$t/rotkeys" "$t/new.bin" < "$t/packet.txt" > "$t/independent.json"
for mode in forward replay
do
  "$t/rotsearch" "$mode" "$t/new.bin" < "$t/packet.txt" > "$t/rot_$mode.jsonl"
done
python3 -B "$s/rotcheck.py" report
sh "$s/build.sh" edit_boundary edit_hits edits
python3 -B "$s/editcheck.py"
"$t/edits" "$t/edited.bin" < "$t/packet.txt" > "$t/edit_independent.json"
python3 -B "$s/editrun.py" hits
python3 -B "$s/editrun.py" boundary
python3 -B "$s/editreport.py"
sh "$s/build.sh" physical
python3 -B "$s/physical.py"
python3 -B "$s/receipt.py"
```

I overlapped at most two heavy processes. The controls and literal trials took about 10 and 3 seconds. The A controls took about 2 seconds. After adding optional compilation modes for D and the physical audit, I rebuilt the original programs and repeated the controls on byte-identical packets. bulk.json pins the generated input tables and normalized schedule files by size and SHA-256. The 1,500 CPU second limit is per traversal. Follow-up A's driver additionally sums CPU across period groups, including the registry. The 25 compact results files total 329,763 bytes with a maximum of 48,495 bytes. The original scan used 200.18 CPU seconds for segments and 518.95 for events. The background shell's second wait returned 145 after the final row. Its cause is unknown. All 80 flushed rows on each side match, each at full cardinality, including the last 45,212,176 settings and all three bounds.

**Exit verification passed.** The instrumented foreground process exited with status 0 and matched all 80 rows. It reinserted the skipped slot into the reconstructed rank and checked the resulting glyph against the input at 53,962,045,023 visited events. These include first failures and are checks of the rank arithmetic only. They are separate from re-encrypting legal plaintext. The foreground run took 467.85 CPU seconds, bringing both event passes together to 986.80 seconds. See physical.json. The separate word-only checks below also cover the entire primary menu independently.

**Input checks.** JSON and base-five CSV values in W715’s loader agree on 1,036 glyphs, giving payloads of 1,027 or 1,009. The draw-by-draw deal and jump-ahead checks, both stops, singleton, dealt labels, common 66,5 and 24/20 triples pass. All 12 Batch 44 traces round-trip over nine panels each. Python lacked NumPy, so common.py takes only the four pure Python trace functions from W721 via its syntax tree with N=83. Only SD enters the trials. The other traces are framing checks.

**Decision proof.** Write s₀ for the fixed space coordinate. For any key translate h=k+s₀ the residual a−h equals X(symbol)−s₀ modulo 82. Injection makes zero necessary and sufficient for space. The old glyph, current state and clock are known at every event given earlier spaces, so induction gives exactly one boundary path per h. A space uses the draw but skips feedback. A nonzero residual consumes one letter position when first seen, even across panels. More than A−1 is impossible. Conversely, assign distinct names to the observed nonzero residues, translate back by s₀ and put unused names anywhere free. This works since A≤82, and adding k and the draw recovers every rank and hence the same glyph by stable deletion. For the registry take the tested s₀, and for free bases subtract any s₀ from all b entries. No candidate plaintext is needed to decide existence.

**Replay.** segments.cpp follows W739/W715 rows from each word start and accumulates a 128-bit set. events.cpp uses the raw glyphs, predecessor slot comparisons, rational rounding and an absolute space value, tracking positions in a byte array. Its key loop uses direct multiplication instead of adding q to the previous cycle. For each of 16 cells × 5 classes × 3 bounds the two implementations must agree on first-failure category totals, minimum and maximum valid prefix lengths, and a 64-bit checksum mixing each setting index with its first-failure offset and reason. Agreement is a check on the direct enumerations. A checksum alone cannot prove equality.

## Results

### Controls

* Tiny moduli 4 and 5, 16 packets, 3,048 key rows. Trying every actual space position and 322,880 explicit injections over three capacities gives exactly the same best legal prefix and pass decision as the residue count. The tiny positives include unused letters.
* 160 supplied-key packets, 117,600 characters in total. Both languages, every cell, one registry choice, d=1..3 with wrap, d=4 flat. Synthetic prose and book excerpts include spaces at clock 32, final spaces and unterminated 32-letter words. Physical list encryption, independent Schrage/slot traversal and the W739 equation system with re-encryption all agree. For 48 further packets all three pairs fit their bound but panel three forces one extra letter in the full packet.
* 64 word-edge and 12 state-edge checks cover forbidden leading and repeated spaces, the 33rd letter, wrap through zero, zero on a letter and the same would-be fault on a space. The first run exposed an accidentally reused mutable stop in the test builder. I gave the second case its own machine and reran before the eye tests. Both native traversals then matched all 3,476 expected triples. See controls.json.

### Literal readings

The two fields normalize alike on each of 1,176 lines. No empty spelling was present. There are 1,176 distinct spellings, including two non-ASCII and 55 longer than 33 positions. They give 1,162 distinct key streams through clock 32 and 1,165 distinct (stream, placement) pairs per language. The nominal 37,632 packet trials give 338,688 panel trials. **No panel completed.** All legal prefixes re-encrypt with their frames, and the independent decoder agrees at every first contradiction. There was no complete reading to review. The longest partial strings I read included `XJQJKM CT` and `BCUOGKEYH` (EN) and `ÅYXIYWSRKM` (FI). Nothing sustained. See literal.json for the counts, sample prefixes, trace hashes and first-failure digest.

| Literal alphabet | Hit a hole | Empty word | Longest legal prefix |
|---|---:|---:|---:|
| EN27 | 167,124 | 2,220 | 9 |
| FI30 | 166,548 | 2,796 | 10 |

### Arbitrary placement

**Zero survivors for each of the 240 cell/class/bound combinations.** Every first contradiction occurs inside E1. Each row below includes the 16 cells. The last three columns count valid symbols before the latest failure in that row. The largest, 86, is in D/c3/multiply/slot with d=3, against 96 payload symbols.

| Class | Settings | 26 letters | 29 letters | 36 letters |
|---|---:|---:|---:|---:|
| Registry × 82 | 1,542,912 | 51 | 57 | 76 |
| d=1, all q | 107,584 | 48 | 55 | 69 |
| d=2, all q | 8,821,888 | 55 | 59 | 77 |
| d=3, all q | 723,394,816 | 57 | 64 | 86 |
| d=4, q=0 | 723,394,816 | 59 | 66 | 84 |

| Bound | Empty word first | 33rd letter first | Excess positions first |
|---|---:|---:|---:|
| 26 | 24,352,684 | 482,477,915 | 950,431,417 |
| 29 | 25,004,367 | 976,996,444 | 455,261,205 |
| 36 | 25,696,684 | 1,159,951,235 | 271,614,097 |

No zero-state failures. Each bound covers 1,457,262,016 nominal settings. In capacity.json d0 denotes registry. The rows contain the two prefix extrema and decimal-string checksums. Counts include aliases.

**Overlap.** For free q the 32 successive differences of h have period d, and conversely summing a period gives q. Periods 2 and 3 together imply constant differences (compare adjacent entries via shifts +3 and −2, or reverse at the end). This accounts for d=1 and subtracts 82² from the sum for 2 and 3. A flat period 4 intersects d=2 when 2q=0, giving 2×82². Its intersection with 3 already lies there since periods 3 and 4 also force constant differences. Subtracting the initial digit leaves 1,156 registry translation classes. Of these 143 are already present, leaving 1,013×82 additions. Thus there are 91,038,614 distinct h schedules per cell and 1,456,617,824 cell/schedule pairs. Different schedules may share a truncated path.


### Follow-up A results

**Even with all 81 nonspace positions available, no setting survives.** The extra periods cover every progression of widths 4, 5 and 6, plus flat period 7. The first pair below means E3 and W3. Each subsequent column adds one panel, keeping one h. The 25 nominal settings reaching E4 all fail on it. No path reaches W4 or E5. The final column is the number surviving E4.

| d and q | E3 ∩ W3 | +E1 | +W1 | +E2 | +W2 | +E4 |
|---|---:|---:|---:|---:|---:|---:|
| Registry | 3 | 0 | 0 | 0 | 0 | 0 |
| 1, all | 1 | 0 | 0 | 0 | 0 | 0 |
| 2, all | 38 | 0 | 0 | 0 | 0 | 0 |
| 3, all | 2,099 | 22 | 0 | 0 | 0 | 0 |
| 4, zero | 1,880 | 19 | 1 | 0 | 0 | 0 |
| 4, nonzero | 174,757 | 1,943 | 28 | 0 | 0 | 0 |
| 5, zero | 194,889 | 2,051 | 20 | 0 | 0 | 0 |
| 5, nonzero | 14,174,741 | 150,519 | 1,999 | 14 | 0 | 0 |
| 6, zero | 12,501,142 | 164,472 | 1,632 | 13 | 0 | 0 |
| 6, nonzero | 1,174,893,725 | 13,054,370 | 198,491 | 1,351 | 11 | 0 |
| 7, zero | 1,216,140,134 | 15,354,526 | 176,079 | 1,861 | 14 | 0 |

For fixed q, a separator at j forces one value of b[j mod d]. Each earlier letter forbids exactly one such value in its own phase. Thus every path leaves independent sets of possible digits. boundary.cpp branches at each possible first separator, removing its value before trying later ones. hits.cpp rebuilds the word rows from the glyphs and buckets each phase's values by first hit. A bucket wins only if every other phase hits later. Both include the all-miss terminal case only for ≤32 remaining letters with no zero fault. Count a compatible product by multiplying its set sizes. This includes every choice of untouched digits and counts each key once within a fixed d and q.

The two orders (E3 first and W3 first) agree from the pair onward on counts and 64-bit sums of base-82 digit indices, within each cell and group. Single-panel counts describe the first panel of the corresponding order. For example, 1,789 registry settings pass E3 alone, 3,985 pass W3 alone, just three pass both. boundaries.json stores counts, branches, CPU and hashes of agreed values. Replay controls in boundary_checks.json cover 31,460 explicit assignments in 66 small packets. Each of 16 full-size plants has exactly one accepted base vector at its supplied d and q. Four unused-phase plants check multiplicities through width nine.

In total these are 802,637,664,801,472 nominal cell/schedule pairs, counted in 34,361,619,248 and 35,613,433,422 visits respectively (including direct registry trials). CPU totals were 1,187.85 and 1,171.75 seconds. The flat sweep ends at seven. Its visit count grew about fifteenfold from six and took 183 and 174 seconds at seven, leaving insufficient projected budget for eight. No partial stratum is credited.

There are 50,164,807,691,228 **distinct** schedules per cell through j=32. To check the union, strip off h[0] and count difference sequences of least period d≤6 by subtracting the counts for proper divisors from 82^d. This works here because if the 32 differences have periods a<b≤7 they also have b−a. To compare positions i and i+b−a, move by +b then −a if i+b fits, otherwise by −a then +b (32≥a+b). Iterate to the gcd. Flat period 7 consequently overlaps smaller periods only at constant increments with 7q=0, hence q=0. Add 82^7−82 such new schedules and 805×82 from the remaining registry translation classes. See aliases.json. This counts schedules, not independent samples.

### Follow-up B results

**Every single panel needs more than 36 nonspace positions** under the five original classes, even after allowing arbitrary word lengths, initial spaces and adjacent spaces. Each entry is the exact minimum over all 16 cells and the indicated schedules, allowing the other eight panels to be ignored. Space is additional. The cheapest case requires 39 letters plus space. There is no need to assume a common cell, placement or key across panels for this negative.

| Panel | Registry | d=1 | d=2 | d=3 | Flat 4 |
|---|---:|---:|---:|---:|---:|
| E1 | 42 | 43 | 40 | 39 | 39 |
| W1 | 44 | 46 | 42 | 41 | 41 |
| E2 | 48 | 49 | 46 | 44 | 45 |
| W2 | 42 | 45 | 43 | 40 | 40 |
| E3 | 52 | 53 | 51 | 48 | 48 |
| W3 | 49 | 51 | 49 | 46 | 46 |
| E4 | 47 | 49 | 46 | 44 | 44 |
| W4 | 48 | 50 | 46 | 45 | 45 |
| E5 | 47 | 47 | 45 | 43 | 43 |

longsets.cpp finds the earliest hit across phases and rotates each pre-hit set by its negative base digit. longscan.cpp builds a separate trace with Schrage steps and physical list ranks. It follows all translations together until their first occurrence as a space, then scans each suffix separately. Registry entries continue by their actual full spelling in both. The compiler warned that one loop unrolling request could not be fulfilled. This affects optimization only.

20 synthetic packets cover 65 and 132 consecutive letters, adjacent spaces, wrap, both languages and zero faults. The engines agree on 192,040,064 control decisions by histogram and indexed checksum, including 164,000 explicit Python checks. They agree on all 720 panel/cell/class histograms and checksums for 13,115,358,144 nominal trials per traversal, with zero state faults on the eyes. Timings were 392.02 and 811.21 CPU seconds. See long_checks.json, long.json and long_PANEL.json (bin 82 reserved for fault). The full-length schedules have 1,170 registry translation classes at each payload horizon, including 1,027 outside the short families. This gives 91,039,762 distinct schedules per cell and panel.

### Follow-up C results

**Zero survivors with 81 available nonspace positions.** 878 registry words have length at least seven. The two progression conventions, all rotations in either direction and all q give 5,860,376 declarations before translation, 7,688,813,312 nominal settings with translations and cells. The Python generator translates chunks of the rotated spelling. The C++ generator walks the letters, wrapping a cursor and advancing the offset. Sorting and comparing all normalized 33-byte schedules gives 4,109,600 distinct patterns, 864 already in the original registry and another 767 covered by A. This leaves 4,107,969 new patterns and **5,389,655,328 new settings**.

A translation marks its first space at its first occurrence among the unshifted residuals. The forward scan groups by that occurrence on E3, discarding leading spaces and misses through j=32. The second scan computes possible space values independently on both first words from raw glyphs, intersects those sets and directly replays every candidate starting with W3. 1,729,472,911 and 647,863,667 settings respectively needed extension. Cumulative survivors were 6,178,339 on E3 alone, 16,130 on the pair, 186 through E1, three through W1 and zero through E2. Counts and checksums agree from the pair onward.

rot_checks.json covers 26 tiny and 16 full-size cases, 9,170 explicit trials including translated, rotated and wrapped plants. Generation took 22.15 seconds in Python and 1.31 CPU seconds in C++. The scans used 79.99 and 307.99 CPU seconds. See rotations.json and rotated.json.

### Follow-up D results

**One exceptional digit never suffices.** The two symbolic implementations used one extra phase at clock e only, retaining the original phase and quotient at every other clock. All 16×4×33 groups agree at the pair and beyond. The registry row uses distinct schedules within that row. Other rows include the unchanged cases for each e. No row survives W2.

| Base with one free digit | E3 ∩ W3 | +E1 | +W1 | +E2 | +W2 |
|---|---:|---:|---:|---:|---:|
| Registry | 9,724 | 36 | 0 | 0 | 0 |
| d=1 | 1,961 | 1 | 0 | 0 | 0 |
| d=2 | 93,284 | 482 | 5 | 0 | 0 |
| d=3 | 5,791,803 | 63,251 | 370 | 2 | 0 |
| Flat 4 | 5,122,936 | 53,921 | 2,131 | 3 | 0 |

Only e=17 at width three and e=7,19,24 at width four get through E2. For the registry, editing normalized schedules in Python and replacing the raw digit before normalization in C++ give identical sets after sorting. edit_checks.json covers 48 tiny cases (10,320 explicit parameter assignments) and 16 full-size bilingual plants including changes at e=0 and e=32. See edit_registry.json and exception.json. The latter records cells in W715 order, then e=0..32 and prefix stage. The two sides used 70.33+41.87 and 96.85+194.29 CPU seconds, including their registry scans.

**Within D**, 3,943,351,015,296 nominal declarations reduce to 3,894,993,993,664 cell/schedule pairs. The 90,955,548 distinct free-base schedules per cell each give 1+33×81 variants. No two such bases differ in only one or two digits. Indeed, if the bases differ at most twice, the second base's differences at distance d of the first must equal the first drift except at most four times. These differences have period at most four, with at least seven samples per phase. They must be constant everywhere. Now both follow the same recurrence and any difference repeats at least eight times. Thus the radius-one sets are disjoint.

The 3,089,568 normalized registry patterns include 382,382 already within those sets. To check for overlap, at each d the first five differences at distance d recover the only possible drift by majority (at most two damaged comparisons). Require zero drift for flat four. Three samples per phase after removing drift recover the only possible base digits by majority, then check all 33 residuals for at most one mismatch. This is a calculation on the declared key menu alone. Multiply the remaining patterns by 82 and add them to the free-base union. D overlaps the previous tests, so these numbers should not be added across follow-ups.

## Limits

All negatives concern this deletion rule, two specified stops and two frame choices, with glyph or slot feedback and one fixed space rank. They depend on an emitted space resetting both the word clock and the generator while retaining its glyph. The unrestricted-length result applies only to the original five key classes. A, C and D keep the 32-letter cap. An unrestricted 33-digit key, other reset states, homophones, silent separators and different generators remain open. No fitted key, unknown text or fresh statistical signal was sought. No gate was run.

## Next

1. Test the same word-only obstruction for flat period eight using a bound from two panel heads before descending into the remaining words. Estimate 1–2 hours of implementation and validation. Direct extrapolation of A exceeds its budget.
2. Test independent progression increments for the two or three base positions, keeping one common key across panels. Estimate 45–90 minutes for a phase-domain implementation and tiny controls. The present proof uses one common increment within a key.

WORK_SUMMARY id=W749 verdict=NOTHING readable=no gate=none eye_data=yes minutes=57
