# W495 — Test East 1’s six ties against continuous verse (Codex worker, GPT-6, 2026-12-12 04:03:22–04:20:17 UTC)

## Result

Four distinct passages in the two Kalevala editions repeat a complete word at the required distance.
Every one contradicts the E1 glyphs within its first six cells. Across all four scans the best whole-word score was 49 pair errors (word-shuffle p = .342).
No aligned signs match, and only one of the nine held-out signs occurs in training. A single fixed substitution cannot meet the six forecasts for any text.
The result leaves changing encoders and other interpretations of the repeat open. No Eye plaintext was recovered.

## Test as fixed before running

Frozen 2026-12-12 04:04:10 UTC. G2291 F2291-1 fixes the two nine-cell legs. Use the six explicit pairs in I2291-2 despite the gathering note's inconsistent prose count. I2295-2 motivates a second unit. Targeted ledger/map checks for these IDs, six ties, 40/68, distance 28 and repeated words found no matching continuous census. G2291 also discusses ten-cell passive-shuffle restrictions and W458 checks nine-cell shapes. Neither supplies the test below. No unused-message or blind claim.

* Cross-check all raw values and indices in data/derived/{messages.json,trigrams.csv} via scripts/corpus.py triangles, natural order, c0 external, body starts at raw 1. Use only E1 raw [40,77), legs at 40 and 68. No unknown-key search. Check only equalities forced by each supplied span.
* K = data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt, 50 runos each, omit headings, English titles and separate epilogue, stop before boilerplate. Use W485's heading convention and W490's epilogue cut. NFC uppercase Unicode alphabetic words (maximal letter strings), retain their letter intervals, concatenate inside each runo. Enumerate every 37-token span in letters and in maximal runs (letter,length) across word and line cuts. Each nine-token endpoint must cover exactly one complete word for whole-word credit, with no straddling token. Count six equalities at offsets 0,2,4,5,7,8 versus +28, all nine, and both word-restricted versions before filtering.
* Train the forced injection on [0,28), then require ≥6 of nine positions bound by training alone and exact extension including new signs. Also count distinct predicted types. Primary statistic is minimum disagreement of token and sign equalities over all 666 unordered pairs among six-tied whole-word spans, infinity if empty. Also tabulate the stricter nine-tied subset. One pooled minimum over four scans, versus 999 independent within-runo word permutations rebuilding both tapes from the same permutation per language (SHA256 W495|arm|case). Inclusive lower tail with add-one, including infinity ties. A lead needs an exact whole-word survivor repeating all nine, ≥6 forecasts and p≤.05. Otherwise no lead. Report six-only outcomes regardless. No inference from a source match to readable decryption.
* Replay via previous-occurrence distances, independently parse verse and compare offsets. Require a synthetic repeated word under an injective chart to pass in both units and an internal tied-letter substitution to fail. Check untied internal damage too. Any unresolved implementation discrepancy makes the affected result uncertain.

### Follow-up 1 — condition on the words already repeating

The initial scan found four distinct whole-word passages, three shared between views. The unconditional null may rarely supply candidates. Freeze a second comparison before computing it. Hold each of the four physical pairs of words fixed. Permute the intervening printed letter strings exactly as distinct word orders, retaining a permutation only when it preserves both original eligibility flags (letters and runs). Keep the exterior runo context at both seams. For each passage use the best eligible view. Compute the inclusive exact lower tail of the pooled minimum under an independent uniform feasible order per physical passage (Cartesian product, count via complements). This is a sensitivity test at .05, never a new lead route. Replay the pair score by counts of tokens, signs and joint cells. Verify that an unchanged bridge belongs to each set.

### Follow-up 2 — separate the word shape from its intervening constraints

Before testing the alternatives, fix three necessary tests on the same six-tied spans, with and without whole words. (i) Allow a separate injective substitution on each nine-token leg and ignore the middle. Count compatible pairs and separately all individual nine-token windows/whole words of the required shape anywhere in K, independent of spacing. (ii) Permit homophones throughout the 37 cells, requiring only equal signs to have equal tokens. Count first-leg, both-leg, training and full passes. Decompose contradictions into within legs, within bridge and across blocks. (iii) Permit arbitrary contiguous chart resets. Find the minimum number of injective segments needed, by greedy maximal prefix and independent dynamic programming. These are necessary-condition diagnostics only. A zero closes only that exact relaxation. A fit without trained predictions cannot qualify. Use positive and deliberately damaged synthetic charts. No fitted key, language search or additional significance test.

### Follow-up 3 — absolute bounds and robustness to printed boundaries

The failures already occur inside the first word. Compute the sharp minimum pair error over arbitrary source alphabets under six or nine equalities, with no verse restriction. Contract mandatory source ties, enumerate partitions inside connected components of ties plus equal-sign edges (merging components only adds errors), and independently derive the weighted edge lower bound when attainable. Count admissible homophone equality classes by transitive closure, and the minimum number of source-token changes required for each original whole-word passage to obey those classes. Replay the edit distances by enumerating retained subsets on each component. These are bounds in unconstrained token space, with no projection back into verse.

Also check two possible meanings of a word cut. Retain the same NFC letter stream and the original two scans. (a) Allow any number of complete words in each nine-cell endpoint. (b) Treat apostrophes, curly apostrophes and hyphens between letters as internal to a single word. Additionally count runs restarted at every original word cut, to check losses from cross-seam doubles. Report tied, full-repeat, homophone and injective compatibility under these alternatives. No p-values or promotion from these diagnostics. Replay the new run scan independently by previous distances and a direct token comparison. Controls must include a doubled letter touching a word cut.

### Follow-up 4 — overlapping copies and a verse-preserving comparison

The English census is much larger than the Finnish census. Test the counter-explanation that long repeated passages supply many overlapping starts. Within each runo group six-hit windows by connected overlap of their full 37-token intervals. Record distinct clusters, maximum non-overlapping selections, and maximal contiguous +28 equality stretches supporting the nine-hit starts. Compare descriptively to 999 within-runo permutations of complete printed verse lines (same seeds convention, lines-EN and lines-FI), preserving local phrasing and rebuilding seam runs. Record medians and central 95% ranges of six, nine, disjoint hits, whole hits and paired minimum, no new lead tests. Independently recount the original 999 word shuffles with a second implementation, and cross-check at least four line menus by direct Python replay. A source-order effect alone cannot support E1.

### Follow-up 5 — remove the source-tie prefilter

As a final sensitivity check, count all 512 patterns of agreement at the nine offsets for every window and for whole-word endpoints, with bit 0 for offset 0. Report each prescribed marginal, matches at exactly five of six and their overlap with local sign constraints. Test training, exact extension and forecast opportunity even for windows outside the required tie set. Compute a source-independent upper bound on the number of already-named cells in an exact extension by intersecting the glyph inventories. Verify all-mask counts by independent bit-plane intersections and the chart test by comparing predecessor codes to an incremental pair check. This census cannot rescue a failed primary rule.

### Follow-up 6 — exercise the dormant positive branches

Because no original tied window trains successfully and the simple repeated-word control lacks long runs, stress the implementation with exact synthetic controls before concluding. Use 32 random renamings per condition. Include 5/6/9 previously bound positions, previously unseen tokens sharing a sign illegally, tied-letter damage, and a length change affecting one tied run. Require correct training, prediction threshold and extension decisions where applicable, identical fast and direct tallies, and a positive with the same letter in two different run lengths mapped to distinct signs. These are implementation checks, without gate credit.

### Follow-up 7 — locate the excess English ties

The observed English counts exceed the descriptive line-shuffle ranges. After seeing the four whole-word passages, count the starts where the two legs begin on successive nonempty verse lines at equal normalized letter columns, and separately where their nine-token spans occupy single lines. Compare to all possible starts with the same geometry. For runs use the first letter of each token and the last letter of the ninth token. Repeat on the same line permutations, retaining physical line identities and rebuilding columns, and cross-check locations from line interval lookup and expanded per-letter metadata. This partitions the source count by a property of the text only. It adds no Eye test or search over lags.

## What was run

All W495 code is in `scripts/work/W495/`. Compact receipts are in `results/work/W495/`. From the repository root, reproduce on this Mac with the already installed Python 3.9.6 standard library and Apple Clang. Each C++ scanner runs inside the calling Python process. The three locally built libraries are temporary. No downloads or installations.

```sh
export TMPDIR="$PWD/generated/work_W495"
mkdir -p "$TMPDIR" results/work/W495
for lib in scan check geometry; do
  /Library/Developer/CommandLineTools/usr/bin/clang++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -O3 -std=c++17 -dynamiclib scripts/work/W495/$lib.cpp -o "$TMPDIR/$lib.dylib"
done
for task in main replay conditional relax bounds boundaries lines masks controls geometry report; do
  python3 -B scripts/work/W495/$task.py
done
```

`common.py` uses only the derived carriers and the two K books, with input hashes in `observed.json`. The two scans of a language share each permutation. The first scanner built through the clang++ wrapper despite a denied xcrun cache write. The commands above use the direct SDK path used for the later builds. Python Random uses the full big-endian SHA-256 integer of the UTF-8 string `W495|words-EN|0` etc., cases 0–998, shuffling original lists in runo order, with words-FI, lines-EN and lines-FI as the other arms. The synthetic stress checks use stress and 0–31. Runo and file lines are one-based, window, letter and word indices zero-based. In the compact results 667 denotes infinity, view 0 letters and 1 runs.

An initial parser stripped end whitespace before removing the inter-book heading BOOK II, retaining six nonverse letters. The independent line parser exposed the difference. I discarded that run and repeated the same test and seeds after removing the heading first. A guard also rejected the obsolete word receipt when the line scan finished before the corrected word scan. I used `lines.py --words-only` for the separate word replay. The relaxation control's initial expectation of two segments was corrected to three before the verse diagnostic. Its altered token at 1 conflicts with both 0 and 7, requiring cuts on both sides. No Eye decision criterion changed.

Corrected wall times in seconds (some runs overlapped) were 284.02 for the word scan, 268.62 for full word replay, 117.29 for the line scan, 12.98 for Python replay, 3.33 for conditional orders, 12.79 for relaxations, 3.43 for bounds, 14.38 for boundaries, 33.20 for masks, 0.20 for additional controls and 50.98 for line geometry. The discarded heading-contaminated scan took 278.65 seconds.

## Results

### Why a fixed chart fails

The actual two legs in raw order are

```
47 44 48 42 19 48 13 47 19
71 11 74 56  4 74 19 71  4
```

Both have pattern ABCDECFAE (positions 0=7, 2=5, 4=8), but **zero of nine aligned signs agree**. Even one prescribed tie requires two different signs for the same token. Independently, only the final leg's offset 6 (glyph 19) occurs in the training inventory. Any exact injection could therefore predict at most **one** of nine positions, even without the six ties. This contradiction precedes any source search. The null minimum measures degree of mismatch only.

### Before applying the substitution filter

| Edition and unit | Spans | Both endpoints whole | Six incl. nine | Six but not nine | Nine | Whole six / nine | Min any six / whole six |
|---|---:|---:|---:|---:|---:|---:|---:|
| EN letters | 579,296 | 38 | 244 | 35 | 209 | 3 / 3 | 40 / 49 |
| EN runs | 560,078 | 16 | 175 | 21 | 154 | 3 / 3 | 38 / 49 |
| FI letters | 448,947 | 58 | 9 | 1 | 8 | 1 / 1 | 62 / 98 |
| FI runs | 420,524 | 76 | 2 | 1 | 1 | 0 / 0 | 59 / ∞ |

There are 430 six-tied starts across the four views, 372 matching all nine. Seven whole-word hits reduce to four physical passages. I read all four. They are known source fragments, with no decoded Eye output. Here are the normalized spans with the first contradictory cell relative to raw 40, and errors out of 666.

| Runo and file lines | Span | First conflict | Errors |
|---|---|---:|---:|
| EN XIII 6868–69 | THEREFORE PRAY THOU FOR MY MAIDEN THEREFORE | 4 | 60 |
| EN XVIII 9647–48 | SOMETHING DARKLE IN THE SUNLIGHT SOMETHING | 5 | 49 |
| EN XXIV 13613–14 | DAUGHTERS OF THE GREAT BEAR OF THE DAUGHTERS | 5 | 61 |
| FI XXVI 13229–31 | TUUITTELI VE EN HENKI HEILUTTELI TUUITTELI | 2 | 98 |

The English passages occur in both scans. The Finnish word starts with TUU and also doubles T, so it loses cells under run encoding. No six-tied span in any view reached the end of training. Thus there were zero viable forecasts, exact extensions or survivors.

### Nulls and independent checks

The pooled minimum was 49. Among 999 word-shuffled menus, 341 scored ≤49, including 50 ties, and 89 had no eligible span. Thus **p = 342/1,000 = .342** for the one primary comparison. The pooled median was 52. Requiring nine ties instead gave 334 menus at or below 49, with 93 empty. Line shuffling gave 532 at or below 49, including 43 ties, with 93 empty and median 49. No null in either set had a trained six-tied chart. No individual language, unit or source count was selected for significance.

**Follow-up 1.** With both endpoint words fixed, the four passages in table order admitted 120/120, 18/24, 120/180 and 24/24 middle orders under the boundary and run constraints. Their score ranges were 58–60, 47–49, 59–61 and 94–98. Every observed order attained the *highest* error of its set, with ties. All 6,220,800 joint permutations matched or beat 49 (exact inclusive tail 1). Thus the middle adds no favorable evidence even conditional on the repeated words. Pair errors replayed using the number of equal token pairs plus equal glyph pairs minus twice the equal joint pairs.

**Follow-up 2.** Even allowing independent charts for the two legs, none of the 430 starts works. The local pattern alone occurs in 44, 46, 36 and 36 nine-token windows respectively (table order), never as one whole word. Allowing many glyphs per token also fails on the first leg of every tied start. In particular, even this relaxation requires offsets 0=7, 2=5 and 4=8. Of the ten equal-sign pairs across the full span, the four passages violate 8, 10, 10 and 10 respectively. All four break both internal bridge equalities (relative 9/19 and 12/25) and both cross-leg equalities (4/34 and 8/34). Arbitrary contiguous injection segments require at least 7, 6, 7 and 11 segments respectively, counting the initial segment. The minimum over all tied starts is five. The greedy maximum-prefix split is optimal because any suffix of a legal segment is legal. A shortest-path replay using predecessor codes agreed.

**Follow-up 3.** Six compulsory source pairs force at least 14 equality errors over any alphabet, rising to 17 for nine. Within each contracted tie group every unequal glyph pair costs one. Between groups, merging costs the number of unequal pairs and splitting costs the number of equal pairs. Summing the cheaper options gives a lower bound. Component partition enumeration attains it (`bounds.json` includes witnesses). With homophones and six ties the 37 sites reduce to 25 free classes, and with nine, to 22. In the latter case the repeated word must also agree at offsets 4, 6 and 8 because glyph 19 recurs at final offset 6. The four passages would need at least 7, 9, 9 and 9 token changes under the six ties or 8, 10, 10 and 10 under all nine. These are unit-edit costs without preserving lexical validity.

Allowing multiword endpoints gives 26, 22, 1 and 0 six-tied starts, all also nine-tied. Joining internal apostrophes and hyphens leaves the primary whole-word counts unchanged. Restarting runs at word boundaries gives 191 EN and 3 FI tied starts (201 and 3 with punctuation joined), still just three EN whole pairs, no FI whole pairs, and zero complete charts, even allowing homophones. These variants do not change the main result.

**Follow-up 4.** In table order, 89, 73, 3 and 2 non-overlapping six-tied spans remain. These equal the counts of connected overlap clusters. The nine-tied starts come from 68, 57, 2 and 1 maximal stretches of +28 agreement, longest 20, 18, 12 and 9 tokens. Thus the raw counts include overlapping copies. Descriptive null summaries below give median [25th, 975th ordered value of 999]. The last column counts six-tied whole-word spans.

| Shuffle and scan | Six | Nine | Disjoint six | Whole six |
|---|---:|---:|---:|---:|
| Words EN letters | 10 [1,24] | 8 [1,22] | 5 [1,10] | 1 [0,3] |
| Words EN runs | 8 [1,21] | 7 [0,19] | 4 [1,9] | 1 [0,3] |
| Words FI letters | 9 [1,22] | 7 [0,20] | 4 [1,9] | 0 [0,2] |
| Words FI runs | 7 [0,18] | 6 [0,15] | 4 [0,8] | 0 [0,2] |
| Lines EN letters | 49 [18,105] | 45 [16,100] | 14 [7,21] | 2 [0,5] |
| Lines EN runs | 28 [7,70] | 26 [5,67] | 9 [3,15] | 1 [0,4] |
| Lines FI letters | 1 [0,6] | 0 [0,5] | 1 [0,3] | 0 [0,1] |
| Lines FI runs | 1 [0,8] | 1 [0,6] | 1 [0,4] | 0 [0,1] |

**Follow-up 5.** Removing the tie filter yields **zero** compatible first-28 charts among 2,008,845 windows. Exactly five of the six pairs hold at 636, 496, 78 and 58 starts. None even satisfies the first leg's three required glyph equalities. Individual marginal counts at offsets 0, 2, 4, 5, 7, 8 follow. Full 512-mask tables are in `masks.json`.

| View | 0 | 2 | 4 | 5 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|
| EN letters | 41673 | 41674 | 41678 | 41678 | 41683 | 41680 |
| EN runs | 37366 | 37368 | 37371 | 37370 | 37374 | 37370 |
| FI letters | 33969 | 33965 | 33965 | 33967 | 33978 | 33990 |
| FI runs | 28421 | 28424 | 28421 | 28421 | 28412 | 28415 |

**Follow-up 6.** The clean synthetic word passed both views. The tied internal mutation broke the six ties, while an untied mutation passed the six and failed extension. All 384 additional fast/direct checks passed, covering exactly five, six and nine known cells, incorrect reuse of a new sign, tied mutations and distinct A versus AA tokens. The five-cell controls test the chart directly because they cannot pass the six ties. A separate seam check distinguishes BAA AAC as three global runs versus four word-local runs.

**Follow-up 7.** Equal printed-line positions account for much of the English excess. Of 579,296 letter starts, 61,784 align to the same letter column on successive nonempty lines. These contribute 129 of 244 tied starts (line null median 20 [1,64]). Of those 129, both legs stay inside their respective lines in 127 cases. For runs, 45,251 of 560,078 starts align and supply 105 of 175 hits (median 8 [0,43]), with 102 contained. Across all starts, including unaligned ones, the two legs each stay within a line in 188/244 and 140/175 hits. This accounts for a feature of the verse. It supplies no forecast of an E1 sign.

### Verification and scope of replay

The JSON row triangles, stored trigram fields and CSV agree throughout, including raw offsets. A second read used the CSV base-five digits directly. The independent verse reader agreed on all 100 runos. Direct forward and inverse token tables, predecessor distances and pair comparisons reproduced the tied starts and scores. The second native scanner uses word ordinals at both token edges, a sliding nine-bit equality mask, and predecessor comparisons for the chart. The Python replay also checks null cases 0, 1, 494 and 998 for each shuffle family. The 512-mask census was checked by intersecting bit planes. The English line-geometry scan matched independent interval lookup and every line-null total.

The two native scans agreed on every one of the 15 primary fields for each of the 3,996 word-shuffle scans. See `words.json`, `observed.json` and `summary.json`. All 13 compact receipts together use 536,404 bytes. Temporary libraries were removed after verification.

## Limits

This tests the specified raw coordinates and forward, continuous verse from two editions. Neither a known verse repetition nor the shape of the two E1 legs proves that plaintext repeats. The chart contradiction is independent of language, but assumes the same token always emits the same glyph. The homophone and local-chart findings depend on the tested verse. They leave contextual encoders, other texts and other units open. No unknown-key fit or recovery gate was run.

I stopped before the hour because the single-chart requirement is impossible even without the source ties, the finite census and controls are complete, and the weaker local and homophone checks already fail within the first leg. More shuffles cannot restore the missing forecasts. A different encoder would change the question.

## Next

No further run under this rule. If an independently motivated changing encoder supplies a specific transition between the two legs, checking its necessary equalities on the 430 recorded starts should take about 15 minutes.

WORK_SUMMARY id=W495 verdict=NOTHING readable=no gate=none eye_data=yes minutes=17
