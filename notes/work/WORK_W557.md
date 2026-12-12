# W557 — Screen Finnish verse with harmony marked on consonants (Codex worker, GPT-6, 2026-12-12T15:45:19Z–2026-12-12T16:15:44Z UTC)

## Result

No full payload matched Finnish Kalevala verse with consonants tagged by the vowels of their printed word. The class-blind screen also found zero matches.
The nine payloads need 56–68 distinct signs. At those lengths the richest harmony passages have just 44–48 types.
Even giving each printed word a fresh chart fails. The longest exact fragment spans 22 cells, with only one repeated sign, and is ordinary in the controls.
This excludes the specified continuous readings of this edition. It gives no plaintext and leaves other sources and changing encoders open.

## Test as fixed before running

Batch 27 conditional crib, fixed 2026-12-12T15:46:31Z. No alphabet fitting, decoding or gate. Public all-nine facts are prior information. W532 tested running vowel clocks, and the research map's “Finnish vowel harmony needs independently fixed word boundaries” deferred a ban on mixed words. The three harmony classes in notes/IDEAS.md and I2261-31 suggest testing contrasts. I found no previous full-placement test using future vowels of the printed word.

- Reuse scripts/work/W532/prepare.py eyes() to check physical triangles, JSON and CSV and rank the 83 body labels. Exclude raw index 0, leave body head 66 outside each payload. Natural order E1 W1 E2 W2 E3 W3 E4 W4 E5. Use Finnish PG7000 from the K manifest, NFC uppercase, 50 verse runos only. Words are maximal alphabetic strings, including at apostrophe, hyphen and line breaks as separate pieces. Check against an independent parse.
- Each word has B if only AOU occurs among nonneutral vowels, F if only ÄÖY, N if both or neither. Tag every non-AEIOUYÄÖ letter by this class. Vowels keep only letter identity. Strip separators and alternate plain, marked, plain, marked within each run of equal tokens including across words. Do all this before clipping. Also scan the identical construction without classes. A placement must fit 83 types (also report global inventory) and match the full payload's equality partition in both directions. Count every start in each runo including both extremes. No joint chart assumed.
- Roll polynomial fingerprints of previous-occurrence distances (zero for first in window), verify hits directly from words. Independently compare pair equalities and canonical first occurrences, recording the earliest conflict by later then earlier payload index. Test 24 injected legal placements per mode including runo edges, plus 24 errors per mode forcing incompatible equalities or inequalities. Controls must pass and replays agree or UNCLEAR.
- For each mode count total full hits over all nine panels. Use 999 N1 packets shuffling payloads inside panels, rejecting adjacent doubles including head joins, plus 999 T packets shuffling word classes within runo and letter length, letters unchanged. T leaves the blind mode invariant. Recompute the full census, permitting exact indexing. Big-endian SHA256 of W557|arm|case, cases 1…999 per null, arms N1 and T. Inclusive plus-one upper tails, Holm .05 over four comparisons. Require a full hit, both corrected tails and strictly more hits than blind for class attribution. A hit alone means compatibility. Zero hits excludes this finite menu. No first-conflict or prefix significance in this test.

### Follow-up 1 — Could a different class rule fix the failures?

Fixed 2026-12-12T15:49:54Z after observing the distinct-count gap. On every original window compute three necessary conditions separately. No statistical claims or chart assignments.

1. Even if each consonant occurrence gets its own choice of three tags, letter x contributes at most min(frequency, k + min(k, number of positions immediately preceded by x)), where k=1 for vowels and 3 otherwise. Count the left neighbor outside the window. Report maximum sum and placements reaching the payload inventory. Check independently by sorted position lists and a sliding table, and against legal plants.
2. Free consonants completely. For each fixed vowel token including alternation, at most the largest equal-glyph group can stay. Sum remaining positions. This lower-bounds required erasures of aligned cells even with unrestricted consonant splitting.
3. Free all tags and allow unlimited splitting, even on vowels. Each equal glyph still needs one underlying letter. Sum over glyphs the frequency minus its largest same-letter group. This is the exact erasure count for that one implication alone and a lower bound for repairs by aligned letter substitutions in any such model. Check both group bounds by two independent counting routes, with injected cases and tiny brute force. Report zero counts and minima. Positive minima in (3) exclude every unedited deterministic refinement preserving letter identity on the tested text. They say nothing about shifts.

### Follow-up 2 — Could the same sign system read different text?

Fixed 2026-12-12T15:51:41Z. Keep alternating marks and a fixed injection within each chart. Drop all word and language constraints except eight vowels, C consonants each with three classes. No key search. Across any subset of payloads sharing a chart, ignore predecessors of the first cell of each. A marked sign with an observed predecessor must always follow its unique plain partner. Thus every sign with two or more different predecessors must be plain. If d distinct signs occur, at least ceil(d/2) plain **slots** are needed too. Bound the number of possible marked signs by counting distinct predecessors of single-predecessor signs plus signs only at first cells. Take the strongest of these plain-slot bounds. Report for all 511 nonempty subsets, and minimum charts needed just to pass these inequalities at C=12 (K) and C=18…22 (sensitivity only). Check by two predecessor representations and by independent subset cover recurrences. A failed bound rules out that chart size, a pass alone gives no sufficiency.

Also bound the number of vowel cells possible in each panel irrespective of C. For each observed predecessor p credit its frequency plus the maximum frequency of any sign with exactly predecessor p. Take the eight largest credits. Add the count of distinct first-only signs and clip at panel length. This overcounts freely but each vowel needs at most one plain and one marked sign. Compare this ceiling with minimum vowel counts of eligible K windows. Check on all 48 plants and tiny generated marked strings with clipping. Deterministic conditions only.

Follow-up 2 control correction 2026-12-12T15:52:38Z, before subset evaluation. A tiny two-piece plant [1,2,0] [1,0,2] exposed that the single-panel vowel bound cannot simply be pooled. Sign 1 is marked twice at clipped starts. For pooled diagnostics add the **frequency** of first-only signs. The specified single-panel formula is unchanged. The plain-slot count still uses distinct signs. Rerun all controls.

### Follow-up 3 — Resolve W2 and allow arbitrary reordering

Fixed 2026-12-12T15:53:43Z. Keep all complete K windows and allow arbitrary transposition **after** tokenization. For each panel require all plain vowel cells to fit in the eight most common signs. Separately require the eight plain vowel frequencies sorted descending to be dominated componentwise by the top eight sign frequencies. Try even the looser full vowel bound of 16 signs in total. Record the W2 exception from Follow-up 2 with counts. For both original modes count the minimum replacements forced by complete token histograms after arbitrary permutation. Compare unlabeled histograms by summing positive excesses of numbers of types at frequency at least j, over j. Independently check via sorted padded count vectors. No chart evaluation. Check plants and tiny permutations. A positive minimum in each panel excludes any unedited transposition of the encoded slices for that mode. With arbitrary consonant changes the plain-vowel ceiling alone applies if plain vowels still have one sign per letter.

### Follow-up 4 — What if editions differ in length or spelling?

Fixed 2026-12-12T15:55:15Z. For each payload minimize unit-cost insertion, deletion and replacement over all within-runo substrings with free endpoints. After every edit grant a fresh chart. Compare (H) edits on already encoded harmony tokens with (L) actual letter edits where all consonant distinctions may change anywhere. For H require the exact partition on each unchanged stretch. For L require equal signs to have equal underlying letters, and equal vowel tokens iff equal signs among vowels, permitting either alternating phase on the first vowel run if the stretch begins with a vowel. Thus a change even outside the stretch affecting its initial mark cannot invalidate the bound. Consonants have unlimited splitting. Report the two relaxed minima separately, no comparison of their magnitudes as forecasts. A minimum k rules out fewer than k edits under the stated assumptions. Use a last-edit dynamic program inspired by W532/gap.cpp. Compare with exhaustive small cases, positive plants and independent reverse traversal on every runo. No key recovery or statistical inference.

### Follow-up 5 — Are 44 plain slots even enough separately?

Fixed 2026-12-12T15:56:49Z. Strengthen Follow-up 2 without looking for a key or assigning letters. Make an undirected edge for every sign with a unique observed predecessor to that predecessor. Any two observed signs sharing a plain slot must use one such edge, and such pairs are disjoint. A sign seen only at clipped starts might instead be marked with no visible predecessor. For safety join it to **every** other sign as a possible partner. Count matchings by size via vertex deletion, cross-check maximum cardinality via independent leaf reduction and branching on residual edges. Use each panel alone and all nine together. With d signs and maximum size m, at least d−m slots are necessary. Check legal plants and toy graphs exhaustively. Also count original harmony windows with enough marked cells, even ignoring their identities, to supply d−44 distinct marks. Each observed marked sign costs at least one such cell. Report ceilings and minima only, no selection of pairings, no sufficiency claim.

### Follow-up 6 — Would word-boundary changes suffice?

Fixed 2026-12-12T15:58:07Z. Keep every eligible K start and end. Give every printed word a separate chart, so only within-word equalities matter, even in the two clipped pieces. Count incompatible words per placement. Test H and blind with inherited marks. Also grant each word either phase on its initial equal-letter run, regardless of preceding text. This last case covers arbitrary per-word classes, arbitrary choice of reset or continuation at each boundary and arbitrary word-local charts. Within a word the class is constant and cannot distinguish repeated copies of one letter. Check per-word first-occurrence codes against explicit pair matrices with both possible phases, including clipped starts, and positive controls. Report full hits and minimum number of incompatible word pieces. If the relaxed minimum is positive, no rule in this extension can succeed unedited. No statistical credit.

### Follow-up 7 — How long can an uninterrupted fragment be?

Fixed 2026-12-12T16:00:02Z. Keep the two original streams, within-runo boundaries and all nine payloads. Allow a fragment to start and end anywhere on both sides. Compute each panel's maximum compatible length and the longest across both modes and all starts. Verify maxima by independent reverse canonical patterns and replay ties directly. Explicitly check for any length ≥25, the lower end of the familiar long repeated windows. Calibrate the joint maximum descriptively against all 999 N1 and 999 T packets, repeating the full selection by the equivalent existential test at the observed length, in both directions. Count equal-or-longer, plus one. Include these two exploratory tails with the four primary ones for Holm if interpreting. No attribution or SIGNAL from a fragment, regardless of tails. Verify injected fragments and a false pair. Count all placements mathematically even when indexing.

### Follow-up 8 — Could other consonant tags explain the repeated passages?

Fixed 2026-12-12T16:02:09Z after observing the 22-cell maximum and the two fragment tails. Use both legs of all 18 Batch 27 A pairs as fixed windows, checking exact endpoint lengths, coordinates and equality patterns. Drop every consonant rule except that a repeated sign must still have the same letter. Keep exact vowel identities and the alternation of identical vowels, including preceding runo context. Compare each leg with every within-runo K slice, and also test all payload windows of length 25 (a necessary subwindow for any longer reading). Compare previous occurrences to direct pair tests in reverse, verify on injected cases. Report survivors and longest compatible prefixes of atlas legs. A failure even here rules out changes to word segmentation, class choices and unlimited consonant splitting with the same vowel rule. This is a deterministic relaxed filter. No leads from compatibility.

Follow-up 8 implementation correction 2026-12-12T16:02:55Z. An injected positive failed before scanning. The relaxed stream had retained marks on consonants and treated those marks as vowels. Strip those consonant marks before both comparisons, retaining exactly the specified vowel rule. Repeat all controls.

### Follow-up 9 — Resolve the relaxed 25-cell survivors

Fixed 2026-12-12T16:03:59Z after seeing nonzero E2 counts. Reconstruct every surviving placement directly in Python by comparing equality pairs, allow every partition of its printed words into at most three consonant classes, and independently enumerate ternary class strings. Include earlier adjacent equal consonants outside the slice back to the start of the letter run, and keep actual vowel phase. Count compatible partitions without selecting tags or deriving a chart. Also try all nine deterministic policies retaining pure front/back, independently mapping mixed and neither to any class. Use consecutive aligned 25-cell hits to detect every possible longer extension and replay those directly. The result is only a deterministic bound for short passages. No fitted reading, p-values or credit from arbitrary classes.

### Follow-up 10 — Does the screen distinguish future vowels in full packets?

Fixed 2026-12-12T16:05:48Z. The actual nulls are structurally tied. Test sensitivity on 24 supplied-chart nine-panel packets from Finnish K, each paired with a matched rival on the same starts. Draw independently per panel uniformly among all full placements. Positives use whole-word classes, rivals the same B/F/N function applied to just the prefix seen within the same word (reset on word boundaries). Alternate throughout the runo as before. Use one random injection for the union of observed tokens in each paired packet, redrawing for legal head joins, rejecting the draw of windows only if >83 token types or impossible join. Hold head 66 fixed. SHA256 arms windows and chart, cases 1…24, Python Random. No chart inference.

Repeat the exact two-mode menu for each of the 48 packets, including 999 T controls from the primary and 999 independent N1 controls per packet. N1 uses arms powerN{truth}_{packet} (truth 0 whole, 1 causal, packet 1…24), cases 1…999, C++ mt19937_64 initialized by seed_seq from the eight big-endian 32-bit digest words, draw in panel order, uniform permutation rejection. Count full hits with multiplicities. Verify by a separate reverse census or independent necessary-condition indexing and exact confirmation. Require correct injected coordinates, direct replay of all hits, legal shuffles and at least 18/24 positive calls with at most 2/24 rival calls. A call requires at least one full H hit, strictly more H than blind hits, and both H inclusive tails passing Holm .05 over four comparisons within the packet. Report also total coverage and calls after pooling the multiplicity correction over the 48 packets. These are control diagnostics only, no statistical or cryptanalytic credit on actual data. No owner gate.

### Follow-up 11 — How often could a full placement actually identify the lookahead?

Fixed 2026-12-12T16:09:59Z after three planted placements also matched the blind mode. This is a finite K-only audit. At each of the 4,006,273 starts and panel lengths use the H partition as a known source target. Count how many also occur in (i) blind, (ii) causal as in Follow-up 10, (iii) H withholding the class only on consonants before the first AOUÄÖY in that word. The last contrast isolates anticipation while leaving the mixed-word convention intact. For each rival count same-coordinate matches and any-coordinate matches anywhere among 50 runos at that length. Also count H targets recurring elsewhere, separating identical from different letters. Verify using forward and reverse indexing with exact partition checks. Report finite fractions with placement weighting, no extrapolated rates or support for a real reading.

## What was run

Run `sh scripts/work/W557/run.sh` from the repository root with Python 3.9.6 standard library and Apple clang++ (C++17, -O3, assertions enabled). I ran the components individually with at most two single-thread jobs at once. The wrapper runs sequentially. Results are in `results/work/W557/`, including a size and SHA-256 manifest for the regenerable data under `generated/work_W557/`. No downloads, key fitting or recovery gate.

| Stage in scripts/work/W557 | Scope | Elapsed seconds |
|---|---|---:|
| prepare557.py | both parses, frames, planted controls, N1 and T | 86.7 |
| scan.cpp / replay.cpp | rolling census / direct conflicts and null certificates | 44.6 / 16.9 |
| bounds.cpp / slots.py / hist.cpp | class, erasure, predecessor and histogram bounds | 13.8 / 9.5 / 71.0 |
| gaps.cpp / pairs.py / words.cpp | free-end edits, slot pairs and word changes | 138.8 / 6.0 / 24.0 |
| islands.cpp | both directions and both nulls | 47.1 |
| atlas.py + free.cpp / resolve.py | atlas and free consonants / survivor partitions | 60.1 native / 3.3 |
| power.py + sample.cpp / powercheck.cpp / extra.py + grade.py | paired controls and exact replays | 2.5 + 460.8 / 70.5 T and 17.8 N1 / 3.4 replay |
| alias.cpp | K-only cross-rule census | 9.2 |

Times exclude compilation. After factoring out hash.hpp I reran scan.cpp (45.6 s) with the same null and placement totals. I stopped the slow first matching-polynomial implementation after its replacement completed, then ran the replacement again and compared the tables byte for byte. It factors the same recurrence over connected components. No incompletely searched cell contributes to the result.

### Inputs and independent checks

- W532's loader reconciled JSON, CSV, the corpus routine and direct up/down extraction. The payloads contain 1,018 cells. All offsets below index normalized letters within a runo or cells within a payload from zero. Runos are 1–50. Numeric panels 0–8 in the tables follow natural order. H or mode 0 uses harmony, mode 1 ignores classes.
- The manifest hash of PG7000 passed. Heading splitting and a separate line walk agree on 68,189 words and 450,747 letters. There are 46,141 B, 14,644 F and 7,404 N words. The actual letters are AEIOUYÄÖ and GHJKLMNPRSTV. H produces 77 types and 27,568 marked cells across the book, blind 37 and 28,331. No 83-type overflow. Python's tagged tuples and an independent numeric encoder agreed up to token names on every runo.
- A window code gives the distance to the previous equal token or zero if none remains in the window. Removing the left edge zeroes its next copy if still inside. Shift by multiplying by 1,000,003 modulo 2⁶⁴ and append the clipped new distance. A hash can only nominate a placement. Independently I compared the pair matrix up to the first contradiction to the first-occurrence code at every start. The bulk file `conflicts` gives two unsigned bytes (later, earlier) per failure in mode, panel, runo, start order. `prefix.tsv` gives a best witness and multiplicity per panel. Injected controls passed 48/48, including 16 left and 16 right edges, and all 48 forced errors failed at the expected cell, half splitting an equality and half creating one.
- N1 uses Python Random in panel order. T uses the same generator family in sorted (runo, length) order and shuffles labels in printed order within each stratum. Each packet preserves all 778 stratum counts. Of 67,886 words in variable strata, 30,897–31,583 changed class per T draw. For N1 one source pass indexes all 1,000 target packets by length and pattern. For T the unchanged blind result is reused. Each of the 999 controls of either kind represents the full two-mode menu.

## Results

### Complete windows

There were **4,006,273 starts per mode**, 8,012,546 comparisons on the eyes and 16,017,079,454 including the two null ensembles. Every hit count was zero. All four inclusive upper tails equal 1 before and after Holm. N1 preserves each sign count. Independently, every shorter window extends to length 135 within its runo, and no T packet exceeded 51 types even at that length. This proves the null ties without trusting the fingerprints. No selected full outputs existed to read.

| Panel | Length | Starts | Signs | H max types | Blind max types | H best prefix | Blind best prefix | Free three-tag upper bound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E1 | 97 | 445947 | 56 | 44 | 28 | 18 | 17 | 50 |
| W1 | 101 | 445747 | 56 | 44 | 28 | 18 | 17 | 51 |
| E2 | 116 | 444997 | 61 | 47 | 29 | 18 | 17 | 53 |
| W2 | 100 | 445797 | 61 | 44 | 28 | 19 | 16 | 51 |
| E3 | 135 | 444047 | 67 | 48 | 30 | 14 | 15 | 54 |
| W3 | 122 | 444697 | 65 | 48 | 29 | 18 | 17 | 53 |
| E4 | 117 | 444947 | 61 | 47 | 29 | 17 | 16 | 53 |
| W4 | 118 | 444897 | 68 | 47 | 29 | 17 | 16 | 53 |
| E5 | 112 | 445197 | 63 | 46 | 29 | 17 | 16 | 52 |

The last column (Follow-up 1) permits independent tags even inside a single word. Each marked copy still requires an adjacent identical letter. Sliding counts and explicit previous-position tests agree. Every ceiling is too low. This covers other word boundaries and mixed-word policies that preserve the normalized letter stream and alternation.

### How much would have to change?

The first two columns below count minimum erasures for separate implications in Follow-up 1. V enforces one sign per vowel token. G enforces one underlying letter per sign, even with unlimited splitting. The next two columns count minimum token replacements after free reordering (Follow-up 3). The two gap columns give relaxed costs on H tokens and on letters (Follow-up 4). The last column gives incompatible pieces even with a fresh chart and free initial phase in every word (Follow-up 6). Each column minimizes separately over the book.

| Panel | V | G | Reorder H | Reorder blind | Gap H | Gap L | Word pieces |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 26 | 26 | 20 | 36 | 8 | 7 | 1 |
| W1 | 27 | 28 | 20 | 37 | 9 | 7 | 1 |
| E2 | 34 | 37 | 27 | 46 | 10 | 9 | 1 |
| W2 | 28 | 24 | 22 | 38 | 9 | 7 | 2 |
| E3 | 41 | 46 | 32 | 54 | 13 | 10 | 2 |
| W3 | 36 | 39 | 27 | 49 | 12 | 10 | 2 |
| E4 | 34 | 38 | 24 | 42 | 11 | 8 | 2 |
| W4 | 34 | 33 | 30 | 52 | 11 | 8 | 2 |
| E5 | 32 | 32 | 25 | 45 | 10 | 8 | 2 |

- Group maxima and pairwise clique counts agree with all 4,096 tiny binary cases checked by subset enumeration. Even for G alone at least 303 aligned positions across the panels must change. The V sum of 292 is a cell-erasure bound. A letter edit can affect multiple vowel marks.
- For free reordering, the j-th occurrence of a type can be retained only if a sign also reaches count j. Sorting both count lists in descending order attains all those overlaps simultaneously. Sorted counts and level counts agree, including 729 tiny permutation checks. The H and blind deficits sum to 227 and 399. Allowing all 16 vowel signs interchangeably leaves 441,179 placements. Separating plain vowels closes that loophole.
- In the edit grid each path ends with an edit or a compatible diagonal stretch after its last edit. The reverse pass considers every allowed stretch, the forward pass uses the longest feasible suffix because trimming the final aligned pair cannot increase cost. The checks agree on every runo, 48 plants and 15,876 binary string pairs per mode with an exhaustive small recurrence. Even with chart restarts the summed costs are 93 token edits or at least 74 letter edits under the separate L relaxation. This does not identify a corrected text.
- The inherited-phase word minima are 1,2,3,2,4,3,3,3,3 for both modes. Initial-phase freedom only affects pairs with one endpoint in the initial letter run and another later copy. Toggling those pairs independently confirms the word-wise first-occurrence codes.

### What follows from the sign patterns alone?

With a shared chart, all 83 observed signs have at least two different visible predecessors across the payloads. **None can be length-marked.** The 12 K consonants with three classes plus eight vowels have only 44 plain slots. Even a hypothetical 22-consonant version has only 74. This deduction uses neither printed words nor an assumed text. It requires a fixed injection and alternating marks with the indicated predecessor rule.

Follow-up 2's first bounds leave only the nine singleton subsets at 12 consonants. Every two-panel group needs at least 53 slots. At 18,19,20,21,22 consonants the numbers of subsets passing the inequalities are 28,36,44,56,88 of 511. Covering all panels needs at least 5,5,4,4,3 separate charts respectively. Partition and overlapping-cover recurrences agree. Passing these tests alone promises no chart.

Follow-up 5 tightens the singleton bounds. In the table, pairs is the maximum number of disjoint possible plain/mark partners. Slots is distinct signs minus pairs. Vowel cap (Follow-up 2) includes both forms and uses predecessor information. K min is the lowest total vowel count among eligible windows. The last two columns ignore order and compare how many plain vowel cells can fit into eight signs with how many are needed.

| Panel | Pairs | Slots | Vowel cap | K min | Top eight sign mass | K min plain vowels |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 20 | 36 | 33 | 37 | 27 | 35 |
| W1 | 19 | 37 | 34 | 39 | 28 | 37 |
| E2 | 17 | 44 | 34 | 45 | 27 | 43 |
| W2 | 23 | 38 | 38 | 38 | 28 | 37 |
| E3 | 21 | 46 | 43 | 54 | 35 | 50 |
| W3 | 19 | 46 | 38 | 48 | 30 | 45 |
| E4 | 19 | 42 | 38 | 46 | 31 | 43 |
| W4 | 23 | 45 | 37 | 46 | 29 | 43 |
| E5 | 19 | 44 | 36 | 44 | 28 | 41 |

E3, W3 and W4 each exceed 44 slots on their own. W4 would also require at least 24 marked cells, against a maximum of 21. Across all panels, only W2, runo 25 offset 12694 passed the total vowel bound. It needs 37 plain vowel cells, nine above capacity. The componentwise plain histogram deficit there is 13. The checks include 6,561 clipped toy cases, all 1,024 simple graphs on five vertices and the injected placements.

### Shorter readings and the known repeated windows

Follow-up 7 covered 52,671,349,650 pairs of substrings across both modes and all positive lengths, indexed by tries. Forward previous distances and reverse first occurrences agree on all panel maxima and multiplicities. I checked the exact ties directly. The H maxima in order are 21,20,21,21,21,21,21,22,21. Blind reaches 20 on W1 and 19 elsewhere.

The only 22-cell placement is W4 payload [8,30), runo 36 [6611,6633). I read the source fragment `HOASYYTTÖMÄNKIJUONVERT` in the printed words `LIHOA SYYTTÖMÄNKI JUON VERTA`. It has 21 types. Only O repeats, at relative cells 1 and 16, aligned to rank 55. This is a known source fragment with a weak pattern, no recovered message. The blind maximum is W1 [23,43), runo 42 [3026,3046), `LLÄKYNTISAMMONJUURET`, with 18 types.

A joint maximum at least 22 is equivalent to any match in the 745,597,626 comparisons of length 22. This happened in 991/999 N1 and 516/999 T packets, inclusive tails .992 and .517, both Holm 1 across six comparisons. The joint result cannot support class attribution.

Follow-ups 8–9 used `results/eye_passage_context_atlas_20261029/ATLAS.json`. Both legs of each pair agree up to relabeling. Even with unlimited consonant splitting, zero of 16,177,192 atlas placements passed, with best prefixes of 18–22. Scanning all 802 payload windows of length 25 gave three hits in 360,536,694 placements under that relaxation. All were in E2. They fail for **any** partition of printed words into three classes.

- At payload start 57, runo 18 offset 13382, plain T in TYTTI at relative positions 10 and 12 would have to be both rank 21 and rank 4.
- At start 57, runo 33 offset 1051, plain L in KULLERVOLLE at relative positions 18 and 24 would have to be both 22 and 20. Shifting both starts by one preserves that contradiction, as does the combined 26-cell window.

Direct ternary enumeration and unnamed partitions (41 for the first, 14 each for the others) agree. None of the nine mixed/neither policies works. Any longer placement would contain a 25-cell placement. This argument depends on keeping vowel alternation and the printed words.

### Can the test detect the proposed distinction?

Follow-up 11 compared the H partition at every full start to every same-length placement in each rival stream. Forward and reverse constructions agree. Of 4,006,273 H targets, 17,587 recur at another H coordinate. Of these, 17,540 have an identical-letter copy and 53 have a different-letter copy, with six belonging to both groups. The blind rule matches 26,553 targets (0.663%). The causal rule matches just 32 (0.00080%), as does withholding only pre-harmony consonant tags. All rival matches counted as targets have a match at the original coordinate too. These are counts of overlapping verse positions.

Follow-up 10 tested the proposed rule on 24 pairs of full-size supplied-chart packets. A pair differed at 9–32 encoded positions per panel (median 18). The two arms together used 59–66 token types per packet. `sample.cpp` used partial Fisher–Yates draws, restarting at the first prohibited join. Each attempt starts with the same multiset, so each complete legal permutation has the same chance of acceptance. It took 1,996,336,635 proposals to obtain 431,568 legal panel shuffles. The indexed controls represented 768,819,813,792 full comparisons.

| Source rule | H hits | Blind hits | Injected starts found by H | Calls out of 24 |
|---|---:|---:|---:|---:|
| Whole word | 222 | 3 | 216/216 | 24 |
| Causal within word | 0 | 0 | 0/216 | 0 |

All six extra H matches were exact repeated text with identical tags, five in runo 20 and one in runo 37. The three blind hits were at the original starts. N1 gave zero hits. T gave 69 H hits across the 999 shuffles and 48 packets, all on the whole-word arm. T carries the unchanged blind counts. Each whole-word packet reached both H tails .001, adjusted .004 within its four tests. The stricter diagnostic pooling 192 tests yields **zero** calls because the smallest possible adjusted first tail is .192. The per-packet sensitivity rule passed. There is no pooled significance claim.

For T the separate letter and vowel filter retained 444 possible placements before testing individual class assignments. For N1 a reverse canonical suffix index of length 32 followed by full comparison provided the second census. All counts agree with the rolling scan. Direct word replay checked all 294 recorded T-side hits including the unshuffled packet and the blind baseline. `power.tsv` encodes tail values in thousandths, truth 0 whole-word and 1 causal. These are supplied-chart compatibility controls only.

## Limits

This screen assumes one token per normalized letter, printed word classes, the specified alternation, and a one-to-one token/sign relation within each tested chart. The broader bounds state which of these conditions they retain. Neither edition choice nor an actual Finnish source has been established. A switching system inside words, signs mixing different letters, changed text beyond the stated bounds or a different normalization remains open. Overlapping positions are counted as placements. Nothing here identifies an Eye key, a readable passage or the language of the messages.

## Next

No further W557 run is warranted. The full census, arbitrary consonant and word-class relaxations, independent word charts, short-window and edit checks already cover the proposed distinctions. More choices of class labels or larger nulls cannot repair the deterministic contradictions. A change to the letter/sign relation or the source would be a different hypothesis.

WORK_SUMMARY id=W557 verdict=NOTHING readable=no gate=none eye_data=yes minutes=30
