# W787 — Can a clock bit switch the two history shuffles in verse? (Codex worker, GPT-6, 2026-12-14 23:02:19–23:37:34 UTC)

## Result

Neither the continuing generator bit nor any shared bit sequence fits a 64-character pair from the two Kalevala books.
E1 reached at most 19 characters, E4 at most 20. Shuffled controls reached similar lengths.
Even allowing each position its own sequence of up to three shuffles, no 64-character excerpt fit anywhere in the nine panels, with or without spaces.
At the original starts, changing the fixed history length or allowing two columns per character also failed.
These are tests of supplied verse. They leave the source text and the solution unknown.

## Test as fixed before running

Tier 1, W787 only. Protocol written before testing. These are supplied-text decisions. The exposed opening tree and the deal are controls. No attempt to infer other text or recover an Eye key. No blind claim or owner gate. I use only this note and scripts/work/W787, results/work/W787 and generated/work_W787 in worker 2's checkout.

**Overlap.** Targeted searches in notes/IDEAS.md and data/research-map.json for history shuffles, class shuffles, binary tapes, clock bits, vowel membership, gather/scatter and the related work IDs found no exact run. [W725](WORK_W725.md) and [W748](WORK_W748.md) keep the meaning of the history rows fixed. [W772](WORK_W772.md) counts coincidences, [W763](WORK_W763.md) uses class-preserving word replacements and [W733](WORK_W733.md) cancels additive digits. Here a single switch interchanges both row names throughout the current history, with exact letter equality constraints across both supplied passages.

**Inputs.** Follow batches 46, 47, 50. Compare data/derived/messages.json with base-five reconstruction from data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check the opening tree from c1 at 2/5/9/20/24, c1,c2 = 66,5 and external c0 by panel from slots 74..82 against results/work/W671/deck.json. Start at s=234899046. Before R(n) multiply by 16807 mod p=2147483647, then take floor(((n−1)s+floor(p/2))/p). Swap i with R(i+1) descending from 82 on identity. Stop D9 after nine draws, D after 82, D1 after 83 including the singleton (1465118639, 278659395, 1914101305). From each stop shuffle two fresh lists 0..81 consecutively, i=81..1. Fixed tape continues with R(2) from that cursor, free tape allows every 64-bit string including the fixed one. Tape restarts per panel.

- Use W725 model.py, W733 shared.py including W721 SD, and W763 w763lib.py vowel classes. Begin at c1 with previous B[0] or c3 with previous c2, preserving earlier fields. At t=0 history is empty. Delete the previous printed glyph from a fresh B. Apply the last up to three bits oldest first, each XOR the **same current** k[t]. With row P use new[i]=old[P[i]] for gather or new[P[i]]=old[i] for scatter throughout. Read one fixed column per character, injective including space. Append its original bit, drop excess history. No copy condition.
- Normalize data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately including book matter. NFC uppercase, runs outside A–Z (also ÅÄÖ for FI) to one space, trim, space last. Every word start with 64 characters available, including duplicate offsets by text. Use vowel membership AEIOU / AEIOUYÅÄÖ or membership in each of the eight W709 KEYWORDS. Space always zero. Per packet 3 stops × 2 directions × 2 starts × 2 languages × 9 classes = 216 cells per tape arm. Check aliases. Use every ordered E1/E4 offset pair in a cell, including self-pairs, by first pruning each side separately. No mixing books.
- For each occurrence invert the SD rank to two columns. Forbid each pair of settings that would give different columns for equal characters or equal columns for different characters. Solve the binary clauses exactly, including within a clock across panels (opposite values inconsistent by definition, equal values can impose a unit). Fixed uses the prescribed bits. Record first failures, survivors at body lengths 24 for E1 / 20 for E4, then 40 and 64 for both. Join distinct 64-character survivors, retaining multiplicities. Recheck all constraints including cross-panel ones. Verify independently with column domains and physical list replay. In-memory witnesses only.
- **Decision.** NOTHING requires checked absence of all 64 pairs. Any supplied pair is UNCLEAR. A failed check, a cap of two million distinct joins per cell or 1,500 CPU seconds per implementation leaves affected unfinished work UNKNOWN. A side rejection eliminates its whole strip of pairs. Counts describe a finite menu, with no statistical promotion. No literal decryption.
- **Controls first.** Python Random with separate streams named 787:arm. Use 48 bilingual positive pairs split by language and tape law across the 12 mechanical cells, random injections, full physical replay, one-sided positive controls with impossible joins and exhaustive short tape checks on single and joined passages. Check equal-clock conflicts and a late failure. Then run identical screens on eight global body relabellings (c0 unchanged, c3 uses relabelled c2) and eight random heads (permute B[:74], retain B[74:], rows and tape unchanged). An impossible first deletion fails immediately. Report fixed/free counts against both null families.
- **Fork check.** Descriptive only. In each mechanical, language, class and tape cell use 2,000 planted edits per k=1..4. Uniform eligible starts, random injective columns, continuing tape or fair bits. After 20 shared characters replace k consecutive characters by independent uniformly different alphabet characters, then copy. X₄ counts from first differing glyph until the first four consecutive matches begin, censored at 40. Report medians and shares ≤4. No inference from these practice cases to the actual edits.

### Follow-up 1 — how far from a supplied passage?

Fixed after the first Eye traversal reported a maximum of 20 and before computing the distances. Keep E1 and E4, both frames, stops and directions. Enlarge to **every** 64-character start, including inside words, in the same two books. For each of the 48 panel × language × mechanical cells per packet let each clock choose any of the 15 row words of lengths zero to three. Allow separate choices across panels, arbitrary resets, arbitrary class definitions and even column collisions between different letters. Keep just one column per repeated character. For each character x count its largest possible support, the maximum over columns of how many occurrences can be explained. Sum and subtract from 64. This is the exact minimum number of supplied positions to erase in the relaxation. It lower-bounds the number of substitutions in any original fit, even if a substitution changes all following history choices. Erasing a position leaves the observed predecessor for the next SD lookup intact. It does not model insertions, deletions or changes to the observed glyphs.

Compute the minimum and its offset multiplicity per cell. Use independent bit-set counts and column tallies, compare all offsets or prove the same minimum independently. Check tiny exhaustive column choices, clean physical cases, deliberately damaged excerpts and both 8-packet nulls. A strictly positive checked minimum excludes exact excerpts in this larger class, a zero is inconclusive. Keep the CPU ceilings and no statistical claim. No new encoder proposed.

### Follow-up 2 — can insertions and deletions rescue a verse opening?

Fixed before alignment tests. A substitution margin need not survive a missing word or a changed space. Return to all original eligible **word** starts, both languages, E1 and E4 separately. Compare the 64 observations to any supplied length 60..68 available from that start, allowing a total of up to **four** single-character insertions, deletions and substitutions in any order. Keep the 12 mechanical cells. At each observed t allow any row word of exactly min(t,3) bits, independently even for repeated histories, using the observed SD predecessor. Require one column per unchanged character with no constraint between different characters. Never name or constrain the edited letters. Do not join surviving sides. The exercise only tests whether an unaltered part of a supplied passage can still fit. The 16 null packets receive the same menu.

Filter with a further relaxation allowing new columns after each edit. Along a diagonal an exact run needs a nonempty intersection of possible columns for every repeated character. Advance the farthest possible endpoint at each edit count and relative displacement. Cross-check in reverse from allowed endpoints. Check residuals without column resets by searching the edit choices, independently checking aligned column intersections. Exhaust tiny grids and use clean and edited physical cases, including compensating length changes. Zero checked survivors rules out that edit ball, survival gives no positive evidence. Report filter and final counts. Same overall CPU limits, no extension on a cap. No new encoder or statistical claim.

### Follow-up 3 — what if the verse is embedded later or spaces were dropped?

Fixed after the two Eye edit checks, while nulls run. Look anywhere inside all nine bodies, without assuming that verse starts at the opening. Use every 64-character start in the two normalized books both as written and after removing all spaces. Every complete 64-glyph interval beginning at raw c1 or later, within one panel only. Take the actual previous glyph, except B[0] at c1. A c3 start with c2 preserved has exactly the same SD ranks as that slice of the c1 trace. Include the same 16 null packets. Six stop × direction cells. Allow any zero-to-three row word separately per occurrence as in Follow-up 1, ignoring history coherence, switch sharing, injectivity, and constraints outside the window. No inference on adjacent text.

A necessary and sufficient condition for this relaxation is a nonempty common column set for each supplied character's occurrences. First method indexes possible observed windows for equal-letter triples, then checks all repeats for survivors. Independent method checks the shared interior of blocks of nearby starts, then extends surviving interiors in both directions. Count all compatible full alignments with multiplicity by panel and source, without saving witnesses. Check against direct enumeration on short data and planted embedded full windows, including boundary starts. If both agree on zero this excludes exact embedded passages in scope. Any match is inconclusive. The same CPU ceilings apply, no claim of statistical significance.

### Follow-up 4 — is three the wrong memory length?

Fixed before any variable-depth test. Return to the original supplied word starts, both languages, both panels and all original classes, stops, directions, frames and nulls. Permit **any fixed nonnegative history length** m, keeping the last min(m,t) bits at clock t. Values ≥63 are identical through length 64. Use the same switch on every retained bit. For each of 64 depth representatives require that each character have a common column across its occurrences under free bit choices, even permitting different characters to collide. Each occurrence on one side has its own clock, so this is an exact decision for that relaxation. It contains the continuing tape and the arbitrary tape, and any real pair must pass on both sides. A checked zero excludes that side. A surviving relaxation is inconclusive.

A contradiction no later than clock m also excludes all larger depths, since the prefix is still untruncated. Compare direct depth-by-depth column intersections to an independent first-repeat filter followed by checks of remaining widths. Record counts by width with repetitions. Check all widths on tiny tapes, random short sources and known physical plants, and the same two null sets. For X₄ keep the original 2,000 trials per cell and extend the same inputs to each depth, checking depth three against the existing table. Report descriptive counts only. Stop within the original cumulative CPU ceilings, with any unfinished scope UNKNOWN.

### Follow-up 5 — could the bit also switch column tables?

Fixed after the all-depth opening test found no surviving side. Keep Follow-up 4's menu and relax the one-column assumption. Allow two arbitrary columns per character and let **either** column work under **either** switch choice. Ignore collisions between letters. This contains the more natural two injective tables selected by k[t]. With each occurrence giving two possible columns, require a set of size at most two meeting every occurrence of each character. Compare disjoint-set witnesses plus direct checking with an independent test conditioning on the first covered occurrence. Use all previous word starts, depth representatives and nulls. Retain the same early-depth implication. Exhaust short cases over a small column alphabet and plant physical pairs of switch-selected tables. For that explicit encoder also measure X₄ with two independent injections, otherwise the Follow-up 4 design. Checked emptiness excludes both column rules on these excerpts. A survivor is inconclusive, and any budget limit leaves unfinished work UNKNOWN. This is the last extension. Higher column counts would need a selection rule beyond the proposed bit.

## What was run

Commands below use the pre-existing eyeloop Python 3.12.15 with NumPy 2.5.4 and the installed clang++. The system python3 lacked NumPy. No installation. From repo root, with one CPU thread per process and at most two processes at once. The input hashes are under `data` in [clauses.json](../../results/work/W787/clauses.json). Temporary native builds went in generated/work_W787. No bulk data retained.

### Why the opening decisions are exact

Write r(i,b) for the column forced by the supplied letters and observed glyph at occurrence i if the current switch is b. The full history is known before each clock because switches never enter storage. For every forbidden pair a,b add both implications k[tᵢ]=a ⇒ k[tⱼ]≠b and k[tⱼ]=b ⇒ k[tᵢ]≠a. When tᵢ=tⱼ, opposite values give tautologies and equal values forbid that value. A satisfying tape therefore defines one consistent, distinct column per observed character, and the unused alphabet fits in the remaining columns since A≤82. Conversely every legal tape obeys all clauses. The first switch has no effect because history is empty. The free arm covers all 2⁶⁴ tapes, including that twofold alias. D and D1 share a deck but their continuations differ. All 12 mechanical cells are distinct even after ignoring row order, and all nine class masks per language differ.

[clauses.cpp](../../scripts/work/W787/clauses.cpp) checks fixed columns directly, stops at a repeated letter with disjoint choices, then uses strongly connected components and monotone prefix search between those bounds. A variable and its opposite in one component mean contradiction. [domains.cpp](../../scripts/work/W787/domains.cpp) independently intersects each character's sets, maintains a matching by augmenting paths for a single side, and branches on the remaining columns with shared bit requirements for a join. On one side each clock occurs only once, so a matching permits independent bit choices. The two bulk methods use different history indexing and independent SD/row inversions. [common.py](../../scripts/work/W787/common.py) checks all short history tables and applies the raw gather/scatter operations on physical lists for witnesses. Earlier fields are preserved. No supplied window was rendered as a decoding.

### Reproduction

Run at repository root on the same macOS toolchain. Each pair can be run concurrently, or all commands sequentially. Run the controls first. Filenames below include the local module renames that avoid older scripts named screen and forks.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
s=scripts/work/W787
g=generated/work_W787
mkdir -p "$g" results/work/W787
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
for unit in clauses domains erase alignment windows depth two
do
  clang++ -std=c++17 -O3 -Wall -Wextra -dynamiclib "$s/$unit.cpp" -o "$g/$unit.dylib"
done
python -B "$s/controls.py"
python -B "$s/forks787.py"
python -B "$s/w787.py" clauses
python -B "$s/w787.py" domains
python -B "$s/distance.py" masks
python -B "$s/distance.py" tally
python -B "$s/edits.py" 0
python -B "$s/edits.py" 1
python -B "$s/sliding.py" triples
python -B "$s/sliding.py" interiors
python -B "$s/memory.py" depths
python -B "$s/memory.py" repeats
python -B "$s/memory.py" forks
python -B "$s/double.py" disjoint
python -B "$s/double.py" condition
python -B "$s/compare_forks.py"
python -B "$s/audit.py"
```

[Audit script](../../scripts/work/W787/audit.py) checks the [compact results](../../results/work/W787/) including first-failure hashes, per-width zero masks and artifact sizes. Timings can vary. Seeds are the strings `787:` followed by the arm name. Controls use `short` and `plant:LANG:arm` in mechanical cell order (D9,D,D1 then gather/scatter then c1,c3), drawing columns, two offsets, free bits if needed, then mutations. Each null family starts a new stream (`label`, `head`) and shuffles identity eight times from fresh lists, using the same index order on both decks. Forks use `fork:LANG:k` for offsets, changed characters, injections then fair bits, and `extra:LANG:k` for the extra injection. Other practice streams use `erase`, `gaps`, `sliding`, `memory` and `tables`.

### Measured cost

Both columns are process CPU seconds. Shared controls and return trials are charged in full to each total. The runs overlapped in wall time.

| Test | First implementation | Independent implementation |
|---|---:|---:|
| Opening decisions | 77.96 | 54.67 |
| Substitution margin | 179.75 | 148.45 |
| Four edits | 405.07 | 266.46 |
| All windows | 37.94 | 97.66 |
| All depths | 76.33 | 59.89 |
| Two columns | 558.65 | 507.38 |
| Shared controls and return trials | 79.87 | 79.87 |
| **Total** | **1,415.57** | **1,214.38** |

The table includes final runs and the full 500 seconds charged for an interrupted process described below. It excludes compilation, report checks and setup errors. Earlier partial practice and distance checks cost about another 4 and 11 CPU seconds respectively per affected implementation. Both paths stayed under 1,500 CPU seconds. The repository staged checker had no staged files. Direct checks on the 18 result files give 2,518,148 bytes total, largest 413,519.

## Results

### Fixed menu and controls

The 804,424-character English and 539,802-character Finnish books give 145,983 and 71,536 eligible offsets, respectively 145,231 and 70,726 distinct 64-character strings. Each packet has 23,492,052 offset × setting tests per side per tape arm. The represented number of ordered offset pairs is 108 × (145,983² + 71,536²) = **2,854,271,043,180 per arm**. These are logical possibilities, not individually executed joins.

All 48 positive E1/E4 practice pairs passed both decisions in the intended arm, 12 per language × tape combination. Both implementations rejected all 48 fixed-side column collisions and 48 pairs requiring opposite switch values only at t=63, while accepting the sides separately. They agreed with direct enumeration on 307,020 tapes in 1,395 short decisions (990 yes, 405 no) and checked 1,920 single-glyph mutations. An initial control check multiplied a NumPy byte by four, overflowing for length 64. I widened it to a Python integer and reran the controls before Eye use. The full per-offset first-failure arrays have matching SHA-256 values for both implementations on every packet, **798,729,768** paired fixed/free boundaries overall. Histograms use t=0 for failure on the first observation and 64 for completion.

| Packet | E1 fixed max / ≥24 | E1 free max / ≥24 | E4 fixed max / ≥20 | E4 free max / ≥20 |
|---|---:|---:|---:|---:|
| Eyes EN | 18 / 0 | 19 / 0 | 18 / 0 | 20 / 1 |
| Eyes FI | 17 / 0 | 19 / 0 | 16 / 0 | 18 / 0 |
| 8 relabellings pooled | 18 / 0 | 21 / 0 | 20 / 1 | 21 / 12 |
| 8 shuffled heads pooled | 18 / 0 | 22 / 0 | 18 / 0 | 23 / 15 |

The one E4 hit uses D1, gather, c3, the eighth keyword and a free tape. Physical replay checks 20 positions. The next one fails. Counts of free E4 hits by null were 2,0,1,1,2,1,2,3 and 0,3,1,2,1,5,0,3. There were **zero** 40- or 64-character survivors, zero 64-character joins to execute and no caps in any packet. No impossible first deletion occurred. No statistical lead is claimed. In the compact cell records the four rows in the same order as the table columns store maximum matched length and counts at the three thresholds. The fifth stores distinct candidate joins then distinct and weighted successes for fixed and free.

### Return after a planted edit

[The fork table](../../results/work/W787/forks.json) contains 1,728 cells × 2,000 trials = 3,456,000 cases. Within a language and edit size the same book draws, replacements, injections and fair tapes are reused across settings. For each cell two trials on both sides were checked by physical lists. No censoring. The median ranges below span the 108 mechanical/class choices per language and both arms. Shares pool the 108 choices per arm.

| Language | Replaced | Median X₄ range | Fixed ≤4 | Fair bits ≤4 |
|---|---:|---:|---:|---:|
| EN | 1 | 2 | 86.30% | 86.11% |
| EN | 2 | 3–5 | 52.62% | 52.71% |
| EN | 3 | 5–6 | 30.80% | 30.68% |
| EN | 4 | 6–7 | 14.35% | 14.25% |
| FI | 1 | 2–4 | 84.68% | 84.47% |
| FI | 2 | 4–5 | 47.68% | 47.49% |
| FI | 3 | 5–6 | 26.40% | 26.54% |
| FI | 4 | 6–7 | 11.54% | 11.48% |

A common switch does not change whether two stored histories are equal. After three unchanged letters all edited bits have left. If the preceding glyphs still differ, deleting different cards may postpone the first equal glyph. From the first equal glyph with identical histories and shared suffix the paths coincide permanently. X₄ can also count an earlier accidental return.

### Follow-up 1 results

For a fixed column z, its support for x is the intersection of two sets of positions, those containing x and those allowing z. One route counts 64-bit intersections. The other walks previous occurrences and sums 82-entry rows. They agree on all **548,392,800** losses across 17 packets (32,258,400 each). Controls passed 240 tiny exhaustive decisions, 24 clean and 192 damaged excerpts. In the initial follow-up, physical replay caught W725's literal predecessor 5 at c3 on the first relabelled null. I replaced that lookup with W721's actual preceding glyph and reran both traversals from scratch. The main test had already used this convention.

| Minimum erasures | E1 anywhere in book | E4 anywhere in book | Pair, common setting | Pair, word starts only |
|---|---:|---:|---:|---:|
| EN | 9 | 9 | 20 | 21 |
| FI | 10 | 10 | 21 | 24 |

Pair bounds minimize the sum of the two single-side minima at the **same** mechanical setting and language. The sides can still take independent columns, so the numbers are lower bounds for the original rule. Best single-side losses across the whole menu were 9 on the Eyes, 8–10 on relabellings and 8–10 on shuffled heads.

### Follow-up 2 results

Among **5,220,456** word-start, panel and setting combinations per packet, the filter retained 15,378 on the Eyes. These split into 7,010 EN E1, 6,904 EN E4, 751 FI E1 and 713 FI E4. Resetting columns at edits admitted 13,977–19,103 starts per relabelled packet and 11,685–19,389 per shuffled head. Restoring one column per character left **zero** in every packet. Both methods agree at all 88,747,752 starts including the 272,591 that passed the filter.

The filter is safe because taking a suffix of a compatible run preserves compatibility. At fixed edit count and source-minus-observation displacement a farther endpoint can start after the same next edit farther along the same new diagonal. It can reach at least as far by using the suffix of the earlier run, or has already passed it. The next edit resets the columns in this filter. In reverse start from every allowed endpoint and minimize the reached coordinate. Padding unavailable final book positions with distinct fresh symbols only enlarges the filter. Final checks use actual available lengths.

[alignment.cpp](../../scripts/work/W787/alignment.cpp) either explores all three edit types with persistent intersections or enumerates gaps alone and charges each character's minimum necessary substitutions on the retained diagonals. In the latter calculation a column allowing j errors so far can still do so if the current position admits it, or if it previously needed at most j−1. Costs cannot decrease. Controls passed all 1,200 small grids against complete column enumeration and ordinary edit distance (467 early failures, 184 late failures, 549 successes), plus 480 physical trials with zero through four changes. The search node counts of 80,215,971,116 and 21,074,494,094 include recursive calls, not distinct excerpt pairs. No joins were required.

### Follow-up 3 results

From raw c1, the complete 64-glyph interval counts by panel are 35, 39, 54, 38, 73, 60, 55, 56, 50. These sum to 460. In book order EN, EN without spaces, FI, FI without spaces there are 804,361, 658,368, 539,739, 468,193 starts. Six matched row settings give **6,819,024,360** possible placements per packet, 115,923,414,120 with nulls. The two frame choices coincide here because c2 is the predecessor either way at c3 and arbitrary row words already allow empty history.

**Zero** matches on every packet. In fact, for every alignment some three occurrences of the same character already have no column common to all three. The triple index tests consecutive occurrences of each character and intersects the possible observed windows. There were no survivors to extend. Independently, a block of at most 16 adjacent book starts shares at least 49 characters. The second method tested every placement of those shared interiors, with no compatible interior left to extend. It does not exclude arbitrary 49-character passages. Both methods agreed with direct enumeration on 7,506 short-source placements (4,222 positive) and 96 embedded practice windows, including boundary starts.

### Follow-up 4 results

**No 64-character side at any fixed depth**, on the Eyes or on any null. Each packet represents 46,984,104 side tests × 64 widths. The two implementations agree on every offset's full survivor mask. One intersects the two columns at every occurrence. The other first checks the earliest repeated letter then tests only repeated characters. Both passed 1,536 full physical controls and 3,072 exhaustive short depth decisions (591 positives). I generalized the physical control helper after its first variable-width call looked for a nonexistent width-zero row table. Row generation depends only on the stop and direction. The width-three rule is unchanged.

All 1,728 original X₄ histograms agree exactly at width three with the all-depth position replay. Files `returns_EN.json` and `returns_FI.json` store twice the median and the count within four for every depth 0..63, 2,000 trials each. For four replacements the EN median range grows from 4 at depth zero to 6–7 at depth three and 11–12 at depth eight. FI has the same ranges. At depth 63 every four-replacement median hits the censoring value 40. These are paired descriptive trials.

### Follow-up 5 results

Neither side survived any depth, even allowing two columns per character independently of the switch. Each of the 17 packets covers 3,006,982,656 side × depth combinations. A contradiction at t≤m disposes of all larger depths without running those settings separately. Both implementations passed all 2,462 small exhaustive depth decisions (1,020 positive) and all 1,536 switch-selected two-table plants.

For any character, think of each occurrence as a set of one or two possible columns. If every set intersects the first, the first itself is a valid cover. If some set is disjoint from the first, try one member of each of those two sets, at most four pairs. Three pairwise disjoint sets suffice to reject. The other implementation takes each possible member of the first set and checks whether the sets still uncovered have a common column. Both procedures are exact for the relaxed decision.

The first method's process stopped at its local 500 CPU second limit after printing totals for the Eyes, all eight relabellings and shuffled heads 0–5. I kept its 15 completed totals in the `terminal` field of [disjoint.json](../../results/work/W787/disjoint.json) with their cumulative CPU times. Their per-offset hashes were lost. I discarded any partial packet and ran heads 6 and 7 only, with unchanged test and code for deciding each case, in 58.65 more CPU seconds. The wall time field there covers only that process. The second method ran uninterrupted on every packet. Its masks are all zero. The audit checks the 15 earlier totals against those masks and checks both later packets in full. No unfinished cells remain. The clean reproduction command runs all 17 packets in one process with a 600-second local guard within the same overall limit. Its receipt will have full hashes instead of terminal totals.

For each of the one- and two-table practice encoders there are 221,184,000 return trials across the 64 widths. At width three, pooling both tape arms, the two-table shares returning within four were 86.10%, 52.90%, 30.95%, 14.37% for EN and 84.37%, 47.47%, 26.57%, 11.38% for FI in edit-size order. The second table does little to those rates on these paired inputs. The comparison uses the original first injection, an independent second injection and one shared bit selecting both the table and the row convention. One physical replay per base cell checks a varying depth. After sharing the position loop between both encoders I also checked 168 single-table edits against physical lists.

## Limits

The exclusions concern the named books, normalization, matched deals, two rows, stable deletion and stated switch rules. The follow-ups widen different assumptions separately. The all-depth result starts at word boundaries on the two original panels. The anywhere-in-any-panel result allows at most three row applications per position and one column per character. The four-edit bound is for the original word starts with 64 characters available. These results cannot be combined to exclude all edited, embedded passages at arbitrary depth. Other texts, other shuffles and the actual puzzle mechanism remain unknown. No fitted recovery, selected plaintext, gate credit or new Eye signal.

## Next

No further W787 run proposed. The named menu, independent checks, nulls and five extensions exhausted the useful tests of this switch within the CPU allowance before an hour of wall time. A new source or a different mechanism would need separate evidence and a different item.

WORK_SUMMARY id=W787 verdict=NOTHING readable=no gate=none eye_data=yes minutes=35
