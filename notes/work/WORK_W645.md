# W645 — Read Finnish vowel groups with their consonant margins (Codex worker, GPT-6, 2026-12-14T00:39:30Z–2026-12-14T01:19:32Z UTC)

## Result

No continuous passage in this Finnish Kalevala edition matched any complete payload under any of the four rules.
The best fixed opening reached 23 chunks. Allowing a passage to start anywhere inside a panel raised that to 32.
Even with vowel splits and consonant cuts chosen separately at each occurrence, the best opening reached 35 and the longest internal match reached 43.
A coarse three-class test admitted two panels only after removing word boundaries. Every survivor crossed lines and failed literal spelling.
This excludes the tested continuous-verse readings. It gives no plaintext, metre or general exclusion of Finnish.

## Test as fixed before running

Frozen 2026-12-14T00:40:06Z. This is Batch 31 C, a conditional crib screen. I2253-1 and T2253-1 in notes/IDEAS.md warn against inferring metre. W318 uses selected Manala syllable cribs and W328 scores supplied layouts. Targeted ledger and research-map searches on vowel runs/groups, consonant margins and syllables found no identical full-book test.

Use scripts/corpus.py and independently check physical rows against messages.json and trigrams.csv in data/derived. Drop raw index 0, rank the body inventory by value, check body head 66 and compare only body [1,end), in natural order. Use data/reference_texts/kalevala_finnish_pg7000.txt, W372 samples.audit_books Finnish boundaries, NFC uppercase alphabetic runs. Keep each runo separate. Test maximal AEIOUYÄÖÅ nuclei or each vowel separately, each with all intervening consonants going to the next or the previous nucleus. Edge consonants stay attached and a vowelless word stays whole. Reverse scan independently and reassemble every word. Flag copies 2,4,… within consecutive identical chunk runs across words, starting at each runo. Clipped windows inherit flags. Word-aligned windows require both ends at word boundaries.

Exhaust all full-payload source starts in each runo for each panel. Record maximum compatible prefix among eligible starts, tie count and earliest (one-based runo, zero-based chunk offset), first conflict and all complete coordinates. Require token equality iff rank equality at every pair within a placement. Compare first-occurrence codes and direct pair constraints. Inject 24 legal edge/interior matches and 24 forced errors. Control or replay failure leaves the affected result unclear. The menu is eight conventions × nine panels. One convention must cover all nine even allowing separate placements and charts. A missing panel under every convention excludes this edition/menu. Full hits give compatibility only. For nonzero arms compare total panel hits per convention to 999 N independent panel payload shuffles rejecting doubles including the head and 999 consistent distinct-word letter permutations with tokens rebuilt, SHA256(W645|arm|replicate) big-endian, inclusive plus-one tails, Holm .05 over 16 tests including unit tails for zero arms. Require both adjusted tails for attention. No key recovery or metre inference.

### Follow-up 1 — Allow every local segmentation

Fixed 2026-12-14T00:42:37Z after the primary scan. Every book word has a vowel. Let a chunk take any positive number of successive vowels within one maximal within-word vowel run, with arbitrary splits even within a long vowel and arbitrary cuts through intervening consonants. Drop consonants and flags entirely and require only that equal ranks have identical vowel strings. Different ranks may give identical strings. Every valid original placement projects to such a path, even if a chunking rule varies by occurrence and a vowel string has many glyphs. No chart is sought. On all nine panels search every clipped start for the full payload, reporting longest prefix and suffix of this necessary condition even at runo edges. A missing path excludes that panel under every such segmentation. A survivor is inconclusive. Use a forward path traversal and separately verify each extremum by finding a witness for that length and excluding the next length from the opposite direction. Include synthetic paths and impossible repetitions and compare small exhaustive examples.

### Follow-up 2 — Splices and missing material

Fixed 2026-12-14T00:44:55Z. The prefix and suffix bounds in Follow-up 1 suggest a single break cannot suffice. Compute the exact minimum number of independent verse fragments under that same necessary vowel condition. Allow a fresh rank interpretation, source runo and clipping at every splice, and ignore all cross-fragment constraints. Greedily take the longest feasible prefix of what remains, then repeat. Replay from the other end, and check against exhaustive partitions on small inputs. Feasibility is hereditary under slicing, so extending the first fragment can only shorten or remove later ones. Disagreement invalidates the count. Also bound a single arbitrary replacement block by payload length minus the two maximal outer lengths (nonnegative part), exact in the restart relaxation. These are necessary limits on editorial breaks, not identifications of fragments.

### Follow-up 3 — Scattered exceptions

Fixed 2026-12-14T00:45:44Z. Keep Follow-up 1's arbitrary vowel splits and source starts. Permit floor(0.05 × payload length) arbitrary positions per panel to violate the repeated-rank test without shifting the other positions. This deliberately generous allowance tests resilience to occasional nonliteral chunks. For each rank on a path the minimum number to exempt is its frequency minus the largest multiplicity of one vowel string. Sum over ranks. This nondecreasing conflict count allows early rejection. Decide whether any whole path fits that budget. Replay in reverse skipping singleton ranks and using independent conflict arithmetic. Check on small exhaustive cuts and known threshold cases. A positive means only that this relaxation survives. Cap at 20 billion visited states per panel per direction, cap or disagreement UNKNOWN. A certified failure supplies a strict lower bound on exceptions even before consonants, flags and reverse equality.

### Follow-up 4 — What if only a vowel feature survives?

Fixed 2026-12-14T00:47:47Z. Return to one unbroken, error-free passage. Permit the same free local cuts as Follow-up 1. Discard length, order, multiplicity, consonants, flags and even the requirement of one identical nucleus. For each rank ask only whether all its chunks share at least one vowel class somewhere. Use two incomparable printed-letter partitions, {AÄÅ, OÖ, UY, E, I} and {AOUÅ, ÄÖY, EI}. The first permits diacritic and paired-vowel collapse. The second keeps just back/front/neutral categories with Å grouped by convention. This is a necessary condition for a common representative class per rank. It asserts no word harmony rule (compare the research map's deferred Finnish vowel harmony entry). No assignments will be selected. A failed intersection on every path excludes that projection, a path only shows feasibility. Enumerate partitions directly by mask intersections. Replay by scanning backwards for a subsequence containing one representative per chunk, using at least one letter from every maximal run traversed. For the latter, consecutive chosen letters can stay within a run or enter the very next run but cannot skip a whole intervening run. Conversely cuts can always separate the chosen letters. Cross-check both on tiny exhaustive divisions and deterministic full positives and negatives. Limit to 20 billion nodes per panel, direction and projection, any incomplete comparison UNKNOWN. No statistical attribution.

### Follow-up 5 — Full-length placement controls

Fixed 2026-12-14T00:50:02Z. The short C injection tests exercise equality and parity but do not test the whole search at book scale. For each of the four rules and both endpoint conventions, plant one start-edge, one end-edge and one internal match in a full runo, selecting the first fit in runo then natural payload-length order. For the internal clipped case require neither edge aligned and search outward from the midpoint (increasing distance, earlier first). Require fewer than 83 different flagged tokens. Use first-occurrence numbers shifted cyclically from 0 to avoid 66 at the head join. Replace the last repeated token occurrence with a previously unused rank. Require the exact injected coordinate reported by both scans, and on mutation a first conflict at exactly the changed cell and no hit at that coordinate. No claim about other coordinates. Check that the direct and pair scans agree on the entire hit set including both endpoint conventions.

### Follow-up 6 — Two alignment errors

Fixed 2026-12-14T00:51:40Z. Follow-up 3 does not cover loss of synchronisation. Test up to two single-chunk insertions, deletions or substitutions total on the free vowel paths of Follow-up 1. Treat substitutions as unconstrained on both sides. Retain the single runo and relax equality across a middle cut. With maximum prefix P, maximum suffix S and length n, the first edit must follow at most P exact payload chunks. The last must start at or beyond n−S−1 because it consumes at most one payload chunk. If P+S+2≤n, cut at floor((P+n−S)/2). Otherwise use both P and P+1 (W2). One of those cuts leaves at most one edit on each side. In the borderline case both edits can start at P only if the first consumes no payload, and then the source boundary can fall between them. An edit that consumes no payload at a cut can be put on either side. The same argument covers a lone edit.

Search each half with zero or one edit. Require the exact same source vowel boundary at the cut but permit different rank interpretations on the two halves. Enumerate direct edit transitions and independently replay by editing the equality pattern (remove one rank, add a singleton or replace by a singleton). Test small exhaustive cases. Any surviving join gives compatibility in this relaxation only. No joins at all the required cuts excludes up to two edits. Cap each implementation at 30 billion visits per cut, cap or disagreement UNKNOWN. Never concatenate runos.

### Follow-up 7 — Unmarked word boundaries

Fixed 2026-12-14T00:53:37Z. The preceding scans preserve printed word divisions even when they ignore consonant assignment. Ask whether a stream written without breaks could evade the vowel argument. Permit any subset of interword boundaries to disappear, including across lines but never across runos. Keep every vowel, with at least one per chunk and no consonant between vowels of the same nucleus. Concatenate a runo's letters, take the resulting maximal vowel runs and allow all within-run cuts. This covers every such boundary choice because a retained vowel-to-vowel word break just forces an available cut. Check the two representative-class projections of Follow-up 4, including the same independent subsequence replay and controls, 20 billion visits per direction per panel and projection. Verify the merged run list independently by streaming words and joining only vowel-facing ends. If a merged run exceeds five vowels, enlarge the option array before testing. A full intersection is only a survivor. If both projections fail this also excludes the finer literal chunk reading without relying on any printed word division. No exceptions or edits in this arm.

### Follow-up 8 — Explain every coarse survivor

Fixed 2026-12-14T00:56:59Z after seeing a three-class E1 survivor in the boundary-free relaxation. For each confirmed positive panel and partition in Follow-up 7 enumerate all successful vowel cuts from both ends. Retain the exact coordinates, number of paths, distinct source spans, word and line boundaries crossed inside a chunk, and repeated ranks whose chunks lack even one common literal vowel. Distinguish literal-vowel loss from failure of exact vowel-string equality. A path is counted once regardless of how many class representatives work. Independently validate each path directly against book and panel, with no choice of chart. Require matching path lists. Cap at 20 billion states or 100,000 paths per direction per cell. Any cap leaves counts unknown. This is diagnostic only. A coarse survivor cannot rescue a failed C match.

### Follow-up 9 — Maximum possible internal passage

Fixed 2026-12-14T00:59:13Z. An unmodelled introduction and ending could conceal a shorter continuous core. Bound it without selecting a framing. Permit any trimming at both ends of a payload, a clipped source anywhere inside one runo and no changes inside the retained core. Compute the longest compatible contiguous interval for each panel under each original flagged convention and under the union of all local cuts projected to exact vowel strings as in Follow-up 1. Count all source/payload start pairs at each fixed-rule maximum. These are deterministic ceilings. No short hit can earn attribution or rescue full coverage. For the flagged scan compare direct extensions from every start against a longest-suffix recurrence along every alignment. For free cuts find the maximum by testing one more position than the current best at each offset and independently test every interval one longer than the final maximum, plus a witness at the maximum. Use the small exhaustive controls for both checks. Cap the free scan and its replay separately at 30 billion visits per panel. A cap leaves its exact maximum UNKNOWN. No statistical inference over selected cores.

### Follow-up 10 — Exact openings with free cuts

Fixed 2026-12-14T01:02:42Z. The maxima in Follow-up 1 ignore consonants and reverse equality. Bound the exact clipped prefix under arbitrary local cuts by projecting onto every matching vowel path, then testing the actual spelling and flag constraints. Each path fixes the first and last vowel within every chunk. Its margins can be any split of each intervening consonant gap, but an edge at a word boundary is fixed. Adjacent chunks must tile, equal ranks must have identical raw strings and flags, unequal ranks must differ as flagged tokens. Permit either initial flag as an upper bound and require a complete concrete preceding segmentation for a lower witness. Preserve enough following vowels to fit the rest of the payload by splitting every vowel. No new framing. Check the first impossible length independently by reverse projection and separate cut constraints, or by the already verified vowel ceiling if tight. Verify every lower witness directly by reassembly, parity and all pairs. Test synthetic divisions exhaustively. Cap per queried length and panel at 500,000 projected paths, 5 million cut-search nodes and 5 billion projection nodes per direction. A cap, unattained initial parity or failed replay leaves the corresponding endpoint UNKNOWN. This measures a limit of the same conditional crib relation even with occurrence-dependent spelling cuts. No statistical attribution.

### Follow-up 11 — Longest internal passage with free cuts

Fixed 2026-12-14T01:08:19Z. The exact fixed rules top out at 32 cells anywhere, and the arbitrary-cut vowel relaxation reaches 61. Compute the global longest continuous match over all nine payloads allowing both end trims and all local cuts, now enforcing whole flagged spelling in both directions. Reuse Follow-up 10's relaxed first flag for impossibility and require an actual runo segmentation for the lower bound. Search by testing lengths near the middle of those bounds, prioritising intervals with fewer repeats for finding witnesses. For a ceiling at H, rule out every interval of length H+1. A shorter failed subinterval suffices for any interval containing it. Verify the ceiling separately by changing traversal order and checking margin conflicts independently. Cross-check reduced cases exhaustively. Cap at 35 billion vowel states and 50 million margin nodes per traversal for this global question, or 40 minutes elapsed from this freeze. Incomplete proof leaves upper and lower bounds separate. No significance or reading credit for a selected internal interval.

### Follow-up 12 — Independent upper certificate and repeatable cuts

Fixed 2026-12-14T01:13:18Z after the first Follow-up 11 replay stopped at the inherited five-million chronological search limit. That replay remains UNKNOWN. The primary search found a length-43 E3 witness with different cuts on the two occurrences of KUKKALATVAN. Verify the 44-cell upper certificate separately, keeping the alternative ordering and changing the margin proof to propagation on individual letter spans with explicit pair tests. Use the same 35-billion projection and 50-million margin caps for that independent certificate. Confirm on exhaustive short controls. Then ask whether 43 itself is possible with a repeatable rule. First require a fixed segmentation for each printed word, including clipped overlaps, then test the stronger rule with one fixed split per distinct intervening consonant string and one fixed partition per distinct maximal vowel string. Repetition of either a word or gap imposes the same letter cut decisions. For both rules a positive requires concrete full-runo reconstruction with the pattern and flags independently checked. A negative requires independent replay of all 43-cell starts under relaxed initial parity. Cap each traversal as for the certificate. No shorter-length tuning. Preserve the Follow-up 11 deadline.

## What was run

Run from the repository root with the installed python3 (3.9.6), standard library only, and clang++ in C++17 mode. Use the following commands. Each binary is single-threaded. The commands run sequentially below. The two faults scans ran concurrently. At most two heavy processes ran together.

```sh
S=scripts/work/W645
R=results/work/W645
export TMPDIR="$PWD/generated/work_W645"
mkdir -p "$TMPDIR/cache" "$R"
python3 -B "$S/screen.py"
python3 -B "$S/replay.py"
python3 -B "$S/prepare.py" > /dev/null
for program in paths opposite splice faults features shifts explain fixed core anywhere
do
  clang++ -O3 -std=c++17 -fmodules-cache-path="$TMPDIR/cache" "$S/$program.cpp" -o "$TMPDIR/$program"
done
"$TMPDIR/paths" < "$TMPDIR/tapes" > "$TMPDIR/log"
(cat "$TMPDIR/tapes"; cut -d' ' -f2 "$TMPDIR/log") | "$TMPDIR/opposite" > "$TMPDIR/recheck"
python3 -B "$S/witness.py"
"$TMPDIR/splice" < "$TMPDIR/tapes" > "$R/splice.txt"
"$TMPDIR/faults" < "$TMPDIR/tapes" > "$R/forward.txt"
"$TMPDIR/faults" reverse < "$TMPDIR/tapes" > "$R/backward.txt"
"$TMPDIR/features" < "$TMPDIR/tapes" > "$R/features.txt"
"$TMPDIR/features" reverse < "$TMPDIR/tapes" > "$R/subsets.txt"
python3 -B "$S/controls.py"
(cat "$TMPDIR/tapes"; cut -d' ' -f2 "$TMPDIR/log") | "$TMPDIR/shifts" > "$R/shifts.txt"
(cat "$TMPDIR/tapes"; cut -d' ' -f2 "$TMPDIR/log") | "$TMPDIR/shifts" variants > "$R/variants.txt"
python3 -B "$S/merged.py"
"$TMPDIR/features" < "$TMPDIR/merged" > "$R/joined.txt"
"$TMPDIR/features" reverse < "$TMPDIR/merged" > "$R/rejoined.txt"
(cat "$TMPDIR/merged"; awk '$3==1{print $1,$2}' "$R/joined.txt") | "$TMPDIR/explain" > "$TMPDIR/success"
python3 -B "$S/explain.py"
python3 -B "$S/internal.py"
"$TMPDIR/fixed" < "$TMPDIR/fixed_input" > "$R/fixed.txt"
"$TMPDIR/core" < "$TMPDIR/tapes" > "$R/core.txt"
(cat "$TMPDIR/tapes"; cut -d' ' -f2,3 "$R/core.txt") | "$TMPDIR/core" replay > "$R/core_check.txt"
clang++ -O3 -std=c++17 -fmodules-cache-path="$TMPDIR/cache" "$S/project.cpp" -o "$TMPDIR/project_checked"
python3 -B "$S/tiny_project.py"
python3 -B "$S/margins.py"
python3 -B "$S/anywhere.py" 0
python3 -B "$S/span.py" 1 44
python3 -B "$S/repeatable.py" 0
python3 -B "$S/repeatable.py" 1
python3 -B "$S/check.py"
```

The main scan took 45.92 s. Independent replay took 7.56 s. Projected path enumeration, opposite-direction decisions and the splice calculation took 6.57, 3.25 and 26.43 s respectively on the Eye input. The first faults control run stopped before the Eye loop because a synthetic positive had more than eight copies of a rank. The occurrence array now holds 140, enough for a whole panel. No decision rule changed.

## Results

The physical rows, orthodox triangles and CSV agree. The 1,027 body cells include nine 66 heads, leaving 1,018 payload cells. The 50 runos contain 68,189 words. Their vowel runs have lengths 1 through 5 with respective counts 138,997, 35,639, 1,525, 73 and 1. Each vowel policy has the same number of chunks for either margin choice. Flags change with that choice.

| Nuclei | Consonants go to | Chunks | Flagged | Clipped trials | Both ends aligned | Full hits |
|---|---|---:|---:|---:|---:|---:|
| Groups | Next | 176235 | 331 | 1535665 | 230786 | 0 |
| Groups | Previous | 176235 | 151 | 1535665 | 230786 | 0 |
| Single | Next | 215147 | 1043 | 1885873 | 189830 | 0 |
| Single | Previous | 215147 | 616 | 1885873 | 189830 | 0 |

Aligned windows are a subset of the 6,843,076 clipped trials. Both C upper tails are one for every convention. No null simulation was needed. No candidate plaintext was selected. All 24 supplied placements passed and all 24 changes failed, covering both splitting a repeated token and merging distinct ones. The independent scan eliminated entire sets of starts by comparing every earlier pair at each new position. Its histograms, earliest maxima and complete hit lists agreed throughout.

The four middle columns show longest prefixes as clipped / aligned. The free-cut columns use the weaker repeated-vowel condition and allow the partial match to reach a runo edge. The final column is the minimum intervening replacement size if the flanks may come from independent passages.

| Panel | Length | Group next | Group previous | Single next | Single previous | Free prefix | Free suffix | Fragments | Replacement |
|---|---:|---|---|---|---|---:|---:|---:|---:|
| E1 | 97 | 20/19 | 19/19 | 20/19 | 20/19 | 45 | 48 | 3 | 4 |
| W1 | 101 | 20/19 | 19/19 | 20/20 | 20/20 | 41 | 32 | 3 | 28 |
| E2 | 116 | 20/20 | 19/19 | 20/19 | 20/19 | 45 | 36 | 3 | 35 |
| W2 | 100 | 22/21 | 22/21 | 22/21 | 22/21 | 43 | 56 | 3 | 1 |
| E3 | 135 | 13/11 | 15/15 | 15/14 | 15/14 | 39 | 43 | 4 | 53 |
| W3 | 122 | 18/18 | 18/18 | 22/18 | 20/18 | 41 | 52 | 3 | 29 |
| E4 | 117 | 23/18 | 17/17 | 23/18 | 23/18 | 47 | 45 | 3 | 25 |
| W4 | 118 | 19/19 | 17/17 | 22/17 | 19/19 | 55 | 48 | 3 | 15 |
| E5 | 112 | 21/18 | 17/17 | 21/18 | 21/17 | 38 | 39 | 3 | 35 |

In `results/work/W645/screen.json`, panels list clipped then aligned. Each `at` holds runo, chunk offset, physical book line (one-based), word offset within runo and chunk offset within word. Each `conflict` holds the earlier and breaking payload indices, both flagged tokens and both ranks. `hist` counts all eligible starts by prefix length. Input SHA-256 digests are there too. See `replay.json` for the independent denominators.

For Follow-up 1 the exhaustive traversal visited 393,060,978 states. The reverse decision procedure skipped unconstrained singleton stretches. In a stretch of k chunks, any endpoint between taking k individual vowels and consuming k successive maximal runs is attainable by splitting runs. The opposite scan confirmed all 18 endpoints and rejected the next length in each case. The separate witness reader checked source letters, boundaries and every equality. In `paths.json` the vowel digits are one-based in AEIOUYÄÖÅ order and offsets count vowels from the scanning end. For Follow-up 2 both greedy orders returned the same fragment counts. `splice.txt` lists forward lengths, backward lengths in traversal order and replacement size.

The projection controls include 96 small cases with exhaustive within-run cuts, then 24 positive passages of 36 units and 24 impossible three-unit repetitions. Each small case uses seed SHA256(W645|tiny|i) as a big-endian integer for i=0…95. Draw five successive lengths from 1…3, each followed by that many AEI choices with replacement, then nine labels from 0…4. The splice control enumerated every subset of eight internal cuts on each small case.

An example of the first conflict is E4 with groups and consonants going to the next nucleus. At runo 16 chunk 1238 (book line 6680), payload positions 13 and 23 have the same rank 18. The two unflagged chunks are TTOA and SAA, breaking the match at position 23.

**Follow-up 3.** Neither direction found a path within the exception allowances of 4, 5, 5, 5, 6, 6, 5, 5 and 5 cells. Thus at least 5, 6, 6, 6, 7, 7, 6, 6 and 6 cells respectively must be exempted, at least 55 across all nine even with unrelated readings. These are lower bounds, not estimates of transcription noise. The forward scan updated the running maximum frequency per repeated rank. The reverse scan recounted equal subsets from scratch and skipped singleton stretches. Total visits and times were 9,310,840,477 in 188.37 s and 8,956,232,233 in 406.42 s. In `forward.txt` and `backward.txt` columns are panel index from zero, allowance, decision (0 absent, 1 present, −1 capped), visits and seconds.

**Follow-up 4.** Both feature partitions failed on every panel, including when a different vowel within a chunk could supply the shared feature. For example, the first partition does not even require distinguishing A from Ä. The two scans visited 742,659,215 and 1,095,924,049 states in 17.45 and 32.84 s. In `features.txt` and `subsets.txt` the first two fields are partition index (0 for five classes, 1 for three) and panel index. Remaining columns match Follow-up 3. The second program checks every distinct choice needed for one or more representatives per maximal run. An outermost partial run can absorb unused vowels since expanding a chunk cannot remove a shared class.

**Follow-up 5.** All 24 full-size placements were reported. Both scans rejected all 24 mutations at the planted coordinates and agreed on the complete hit sets. Run `python3 -B scripts/work/W645/controls.py` (6.04 s). See `controls.json` for rule, alignment, edge, runo, length, start and mutated index.

**Follow-up 6.** The 10 middle-cut tests returned zero joined boundaries. The direct transition search took 179.88 s for 9,628,372,923 visits. Its independent pattern enumeration took 188.21 s for 7,434,948,127 visits. They agreed even on the first-side candidate counts. Both methods matched explicit division and alignment on all 96 small cases. Thus two edits do not suffice on any panel under this projected model. In `shifts.txt` and `variants.txt`, fields are panel, cut, first side (1 left, 0 right), surviving boundaries after that side, joined boundaries, visits and seconds. Side order favours early repeats and affects only work.

**Follow-up 7.** Ignoring 7,547 vowel-facing word boundaries reduced the number of maximal runs to 168,688. Three runs now have length six, so the feature replay's option arrays were enlarged from five to six. All nine panels still failed the five-class test. In the three-class test two panels survived, E1 and E5. All 18 decisions agreed. Times were 85.50 and 206.89 s for 4,019,479,298 and 7,384,276,278 visits. See `merged.json`, `joined.txt` and `rejoined.txt` with the same decision format as Follow-up 4.

**Follow-up 8.** Both directions enumerated the same 183 cuts in 41.12 s. I read both passages in the book. They are repeated verse in the input, with no full C match. Every path crosses a printed line boundary inside a chunk. Keeping just the line breaks would remove all of them.

| Panel | Runo | Vowel spans | Book lines | Cuts | Word boundaries crossed | Line breaks crossed | Ranks lacking any common vowel |
|---|---:|---|---|---:|---:|---:|---:|
| E1 | 46 | [4854,4968) | 21263–21276 | 165 | 10–12 | 5–8 | 17–21 |
| E5 | 40 | [2728,2860) or [2729,2860) | 18693–18707 | 18 | 1 | 1 | 17–18 |

E1 begins at AVUKSI within the first listed line. Six specific joins are forced, including AVUKSI to EN across lines 21263–21264. E5 always joins KASUAVASSA to EIKÄ across lines 18694–18695. Exact vowel strings disagree at 22–27 ranks on E1 and 21–24 on E5. In `explain.json` all paths are recorded as consecutive vowel counts and zero-based runo vowel offsets. These post-screen descriptions have no statistical weight.

**Follow-up 9.** The fixed-convention scans compared 796,853,752 source/payload start pairs in 23.99 s. Every result agreed with the independent suffix count. If the preceding equal-token distance differs from the preceding equal-rank distance, a suffix ending here cannot include the nearer preceding copy. Therefore cap the previous diagonal length plus one at the smaller distance. Equal distances require no cap. Current and previous copies enter together on both sides or neither. Both implementations matched explicit pairs on 96 short tests (SHA256 seeds W645|internal|i with i=0…95, draw 16 source then 13 panel labels from 0…4). In `fixed.txt` columns are rule in table order from zero, panel index, start pairs, maximum, ties, first runo, chunk offset and payload offset. Even the 32-cell maxima have only one or two copies beyond first occurrences in the stored witnesses.

The free-cut scan raised the current length only when a longer match existed. Feasibility passes to every subinterval, so for each offset it suffices to test successive lengths starting one above the current record until failure or the panel edge. A second traversal checked the witness interval and every interval one cell longer than the final maximum. The 96 tiny controls enumerate all cuts and offsets. The two searches visited 2,746,370,499 and 5,877,532,916 states in 74.99 and 122.16 s. In `core.txt` and `core_check.txt` fields are panel, maximum, first payload offset, decision calls, visits and seconds. The initial fixed-input helper used the same basename as its executable. The missing input stopped that launch before execution. The corrected helper writes `fixed_input`.

**Follow-up 10.** The first replay detected an overcount in the forward projection. It reserved one vowel per remaining prefix cell but did not keep enough vowels beyond the prefix to fill the rest of the payload. A small exhaustive check on AAIEE AKEAE caught a remaining edge case where a final multi-vowel chunk used the reserved space. The final implementation enforces that check before accepting a leaf. Only the corrected complete rerun is reported. The four-rule scan and the intentionally unrestricted partial lengths in Follow-ups 1 and 9 do not use this code.

For each panel the program descends from the free vowel ceiling. It intersects possible spellings at repeated positions and checks adjacency of cut coordinates, flag transitions and distinctness. A reverse pass generates the same list at the first impossible length using direct string comparisons. An independent chronological splitter rejects that list by explicit pair constraints, even allowing either first flag. Longer openings would contain the failed one. For each lower witness the program splits every exterior vowel separately, reconstructs the runo with all its word breaks, flags the full token stream from its beginning and checks the prefix two ways. This certifies attainability under the inherited flag convention. In `openings.json`, widths count vowels per chunk and offsets count vowels from runo start. Letter coordinates are in the concatenated normalized runo.

The cut controls use 96 pairs of words of length six (five AAEKT draws and a final A), enumerating all 1,024 possible internal break masks. Compare a random no-double pattern and the least feasible pattern with both solvers, 192 tests. The projection controls separately enumerate all 256 masks on each of 96 pairs of five-letter words (A, three AEITK draws, E), including adjacent vowels, clipping and spare-room requirements. Both projectors matched the exact sets, and the two margin solvers agreed on 279 paths, 262 feasible under the initial-flag relaxation. Seeds are SHA256 of W645|margins|i and W645|projection|i respectively, i from 0 to 95. Draw both words first, then the successive pattern increments in 1…4 and 1…3 respectively.

Follow-up 10 took 101.07 s including its margin controls. The additional projection controls took 2.64 s. The table compares longest internal passages under the fixed rules (Follow-up 9), the permissive internal vowel ceiling and the exact opening using arbitrary local cuts (Follow-up 10). The final column counts vowel paths checked and rejected at one position beyond that opening, with sufficient room to finish the payload.

| Panel | Group next | Group previous | Single next | Single previous | Internal vowel ceiling | Exact free opening | Next-length paths |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 29 | 27 | 27 | 27 | 52 | 31 | 3332 |
| W1 | 25 | 27 | 25 | 27 | 48 | 35 | 1297 |
| E2 | 28 | 28 | 29 | 28 | 55 | 28 | 2286 |
| W2 | 29 | 27 | 28 | 27 | 56 | 29 | 2578 |
| E3 | 32 | 32 | 32 | 32 | 61 | 18 | 597 |
| W3 | 30 | 32 | 30 | 29 | 57 | 26 | 2069 |
| E4 | 32 | 31 | 31 | 30 | 54 | 35 | 1038 |
| W4 | 31 | 28 | 28 | 28 | 60 | 30 | 2909 |
| E5 | 30 | 28 | 28 | 27 | 57 | 28 | 403 |


**Follow-ups 11 and 12.** E3 payload [43,86) fits runo 10, starting at vowel 277 and covering normalized letters [573,673). I read that source span. It has five repeats beyond first occurrences. It splits the two instances of KUKKALATVAN as KUK·KA·LA·TVAN and KUKK·A·LATV·AN. This illustrates what freedom to choose cuts for each occurrence permits. No 44-cell window fits anywhere. Any longer passage would contain such a window, making 43 exact under these assumptions.

For each window, expand a contiguous interval by one step at either end. The program favours early repeats. The traversal order affects cost alone because every complete division restricts to a legal path on each interval. Equal ranks must have equal vowel strings. A necessary spelling screen also assigns each possible raw chunk to a bit in a 64-bit mask. Intersect the masks across equal ranks. An empty intersection proves incompatibility. Bit collisions can admit extra paths, so the exact test uses the strings themselves. The first search considered all lengths 46, 45 and 44 and found a length-43 witness on its second trial. It used 1,868 intervals, 3,966,270,828 vowel states, 37,098 margin nodes and 132.93 s. See `anywhere.json`.

The first replay (`python3 -B scripts/work/W645/anywhere.py 1 44`) stopped at the inherited single-query cap and supplies no upper certificate. The independent Follow-up 12 check changes traversal costs, tie direction and hash, then propagates letter intervals, adjacency, equal-token intersections and forced inequalities before branching. It ruled out all 631 length-44 intervals in 55.84 s, with 1,444,324,527 states and 14,673 margin nodes. See `upper.json`. Both versions matched exhaustive cuts on 24 small two-word sections and 72 equality patterns. Use SHA256(W645|anywhere|0) big-endian and draw each word as A, three draws from TAEI, E.

Both repeatability rules failed at all 640 length-43 intervals. The first implementation attached a choice to each successive vowel pair in a word or gap and propagated it across all occurrences. The second marked individual letter boundaries as cut or uncut and tested agreement between positions. Neither allowed even a relaxed initial flag solution. The two traversals took 103.25 and 94.47 s, with 1,400,805,852 and 1,493,354,482 vowel states and 48,089 and 71,903 margin nodes across the two rules. Both passed 240 comparisons on repeated four-letter word pairs with complete internal cut enumeration. See `repeat.json` and `repeat_review.json`. Thus a repeatable rule reaches at most 42. The exact shorter maximum for this subfamily is unknown.

The final `check.py` run verified the input hashes, both quantitative panel tables, all nine opening witnesses and the internal witness against the book and pair constraints, and the complete 44-cell coverage in both proofs. `generated.json` records the regenerated data sizes and hashes. The local results total 209,864 bytes, largest 90,447 bytes. The staged artifact check had zero staged files. No changes were staged, committed or pushed.

## Limits

These are conditional crib exclusions for this edition, payload definition and equality relation. The proof uses a single continuous runo passage for each panel except in the explicit splice relaxation. Edit, feature and boundary allowances were tested separately. The numbers do not estimate the probability of a source or identify a cipher. All comparison text was supplied in advance by the public book. Short matched passages are selected examples and provide no decryption. No fitted key, planted recovery gate or metrical claim is involved.

## Next

No further W645 run is warranted. All four requested conventions and both endpoint choices have complete negative results. Even allowing every local cut and dropping unrelated material from both ends leaves at most 43 cells, less than half the shortest payload. Refining the shorter repeatable maximum cannot change panel coverage. A different edition or a different relation between units and ranks would be a separate hypothesis.

WORK_SUMMARY id=W645 verdict=NOTHING readable=no gate=none eye_data=yes minutes=40
