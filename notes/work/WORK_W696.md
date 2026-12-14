# W696 — Test verse openings against the unresolved seeded cuts (Codex worker, GPT-6, 2026-12-14 08:29:18–09:35:49 UTC)

## Result

Neither long opening fits a contiguous English or Finnish Kalevala passage in the 248 named settings.
The longest joint prefix is seven characters. Allowing a different supplied cut at every visit still leaves both openings incomplete.
Each opening would need at least four character edits. Assembling both openings from unedited pieces would need at least nine fragments in total.
The joint score was zero on the Eyes and all 199 controls (p = 1). No reading was produced.
This rules out these excerpts under the named settings. Other sources and the general seeded-cut question remain open.

## Test as fixed before running

Fixed before generating controls or testing the Eyes. This is a Tier 1 compatibility check on previously exposed openings. No recovery, fitted naming, key completion, extrapolation or source text output. Counts only. W675 Follow-ups 6 and 9 relaxed the association of readers to actions. W685 Part B enforced one action per reader but capped on 129 cut settings under its main C2 rule. W652 instead constrained letter-specific permutations on observed edges. The targeted IDEAS and research-map checks found the I2253 verse discussion and separate Kalevala mapping and wheel screens, no identical test. Here each *supplied excerpt* specifies successive readers, leaving at most one intervening cut.

- Rebuild W671 D by separate arithmetic, verify its draws and the nine deals, reconstruct the natural order of messages.json from trigrams.csv. Use only E1 and E4 from c1, both reset to D, c0 outside. W696 specifies this start explicitly. Restrict the Eye menu to W685 partB.json rows with C2=cap, cut tags, D and skip, preserving safe vs any, including the six C2 caps with physical closures. Check against W675's open flags and table sizes. Never substitute sorted reader order for generated order.
- Use W675 legal.Draws, shared with one class (including the mixed draw where specified), then hybrid cutall/cuthalf. Require the regenerated ordered action list, distinct supplied menu and every entry of q_k[j] = Q[(j+k) mod 83] to agree, with Q taken before hybrid. Independently regenerate via the jump-ahead schedule. No limit on reuse of an action across readers. A safe row forbids k at reader p if p is in q_k(R), for R the entire reader set, even if a particular next letter would work.
- Use both full local Kalevala texts, English PG5186 for 27 readers and Finnish PG7000 for 30. Use W685 normalization (uppercase, keep A–Z and additionally ÅÄÖ for Finnish, collapse every intervening nonalphabetic or out-of-set run to a single space, trim ends). Assign readers in order to the batch alphabet or W675 timing.FREQ, space first or last for each. Count all contiguous offsets including overlaps, identical strings and boundary starts.
- Walk a prefix trie for lengths 24 (E1) and 20 (E4). At the first letter require T[p] to match. Given current reader p and supplied next reader r, force k = (Q⁻¹[T⁻¹[next glyph]] − r) mod 83. Require supplied membership, safety if enabled, and equality to every prior demand at p. Gather T' = T ∘ q_k. The last emission has no outgoing demand without a successor. Join the two lists on all common bindings, allowing equal offsets. Extend joined pairs to 32/32 and 48/48 at those offsets, adding demands at former terminals. Cap at 2,000,000 offset-pair checks per setting per replicate across tiers. Any incomplete negative is UNKNOWN. Record first failures by prefix length with offset multiplicities.
- Require agreement with a separate direct action trial at every transition, tiny exhaustive joins against all legal assignments, explicit cross-excerpt conflicts, repeated readers, reuse, terminal and cap cases, and supplied-action bilingual planted windows in the actual books. A discrepancy leaves the affected result UNKNOWN until resolved and retested.
- Before any Eye subset scan, use **every** W675 legal.py cut tag, unrestricted within its supplied menu, all four names, for each of 199 controls. Python Random(696), shuffle a fresh list of D[:74] excluding 66, keep 66 in its slot and D[74:] fixed. Share one such deck across both excerpts and all tables for that replicate. Use a separate Random(696) for synthetic tests. Statistic is the longest joint tier anywhere (0, base 24/20, 32, 48). Inclusive upper p = (1 + number of control maxima ≥ observed maximum)/200, conservatively count unresolved controls as 48. Only a verified 48 pair with p ≤ .01 earns a source lead. No pair closes just these named windows under the stated settings. Neither compatibility nor a plant is a reading.

## Follow-up rules fixed before each extension

### Follow-up 1 — locate the first failure of *joint* support

Fixed during the primary controls. For each of the same capped settings and namings, truncate both openings to t = 1..20, then E1 alone to t = 21..24. Retain the original eligible source offsets (24 and 20 characters available). Count the largest t with at least one compatible pair and the number of settings still possible by t. A shared deterministic reset with injective readers forces plaintext equality up to exactly the first wire split. Use that necessary condition, and independently compare compatibility by merging demands. Test descending lengths, use monotonicity below a witness, and cap at two million pair trials per setting total. Count any capped upper bound separately. Check synthetic wire splits, repetition and full witnesses. This is a descriptive diagnostic, with no new significance claim.

### Follow-up 2 — condition the null on the next common card too

Fixed during primary controls. Repeat the same 199-deck full-menu control design with both 66 and 5 fixed in place in addition to the deal (fresh Random(696) stream). This preserves the first transition's entire test, not only the first reader. Compare the same joint tiers to the original Eye run for sensitivity. This cannot promote a result or change the primary threshold.

### Follow-up 3 — remove the repeated-letter constraint

The primary scan failed separately on both panels. Keep the 248 settings, starts and supplied cuts. As an upper bound allow the cut to change on *every* visit, even across excerpts. Retain the safety flag. In a separate diagnostic also drop safety. Require neither repeat equality nor cross-excerpt agreement in these relaxations. Count local windows, longest prefixes and the number of settings with both windows possible. Use two independent implementations (forced rotation and physical menu), test on fixed and changing-action plants, and require relaxed prefix counts to dominate the original at every depth. A miss in the looser model means fixed-cut consistency was not necessary for that local contradiction. No extra source credit.

### Follow-up 4 — test uncertainty in word spacing

Replace the normalized book by its letters only. At every boundary in a contiguous excerpt, including either endpoint, independently permit zero or one space. This includes the original normalized windows and complete omission of spaces, and admits artificial breaks. Use the same alphabets including the space reader, lengths 24 and 20, flags, D and c1. Enforce all local and cross-excerpt constraints. Count distinct admissible strings with multiplicity of offsets separately. Check by traversing the letter trie with optional space edges and separately by trying all supplied actions with an independent offset index. Require original unedited and respaced plants, including boundary spaces and repeated letters, plus tiny brute-force spacing masks. Two million distinct pair checks per setting, same cap rule. A failure applies even with this spacing freedom. These and subsequent robustness checks cannot promote a source lead.

### Follow-up 5 — bound spelling and transcription errors

Fixed after the optional-space check. Keep W696's original 248 settings and both opening lengths. Permit any contiguous substring of the corresponding normalized book with at most **two single-character Levenshtein edits per excerpt**, independently. Include all substitutions, insertions and deletions in the respective space-bearing alphabet, including endpoints. Keep every edited output length exactly 24 or 20. Require the exact supplied cut test at every transition of the edited string. Count distinct compatible local strings and joined pairs, never list them, and retain the best length reached by a partially aligned string. No claim about unknown next characters or action assignments beyond these source windows. Use the same two-million pair cap per setting. If neither side has support, each would need at least three edits. If only joint support fails, at least one side would need three.

Cross-check a source-first edit traversal with inverse positions against a physical gather traversal using the supplied menu. Check complete small input/output sets against ordinary edit-distance dynamic programming and all supplied fixed choices, and require supplied-key edited plants including both languages, both ends, all operation types and unedited controls. Check the zero-edit case against the primary. Do not claim a negative on disagreement or incomplete searches. Allow up to 600 elapsed seconds per language for the two-edit screen. Any higher radius will be declared separately after seeing the cost.

### Follow-up 6 — fixed shifts, strides and rank conventions

The primary negative depends on the naming conventions. Test a separate finite larger name menu, preserving the original readers, base, supplied menus, flags and c1 framing on the same capped rows. For each of the two published orders including space last, assign letter of rank i to site number (u·i+v) mod A with every v and every unit u modulo A. Take site numbers in four predetermined lists, generated order, numerical slot order, ascending D[slot] and ascending D⁻¹[slot]. This includes space first by cyclic shift. No optimization or data-dependent order. Deduplicate identical namings per row. W675 Follow-up 8 paired fixed actions with readers by rank permutations. Here the actions are still forced separately by the named passage.

Use the original normalized books and a second letters-only sensitivity, retaining the same 27/30-site banks including the unused space reader. For each side require full compatibility to 24 and 20, and test common constraints with the same pair cap. Check independently by direct trials of all supplied actions, check the primary-name subset against its original result, require plants with nontrivial shifts and strides for every list and language, and count distinct tests, aliases and matches. An empty result only excludes this larger fixed menu for these excerpts. This is a deterministic stress test without additional significance or reading credit.

### Follow-up 7 — can three edits rescue a window?

Both two-edit checks stop at or before 16 letters. Raise the same Levenshtein radius to three. Test each distinct tag and name once without the optional safety restriction, since every selected safe tag also has its unrestricted counterpart (verify this before taking the shortcut). Recheck any surviving windows under the relevant safety flag. Check E1 and E4 separately. The aim is a per-panel lower bound even when no extension of the shorter panel is needed. Count distinct hits, join as before, and compute the earliest length at which every candidate has failed. No source claim from an edited window.

Use exact prefix pruning with letter masks over the same source trie. Independently search using supplied-action inverses and a different order of edit operations, check any survivors by physical gathers and edit-distance DP. Verify against all fixed choices and DP on toys, the two-edit physical results per row and both-language planted windows, including full-book starts. No rejection based on a partial run. Allocate up to 2,400 seconds per language, including validation, in at most two single-core processes. If the limit binds, report completed cells and leave the rest UNKNOWN.

### Follow-up 8 — how many changes to the letters themselves?

Fixed after the three-edit run. The two robustness results above are separate. Combine them in a stronger relaxation. Ignore all spaces in computing distance to the source, allowing even leading, trailing or repeated spaces at zero cost. Keep each emitted space as a real character with its original reader and cut constraints. Require that the stripped candidate be within **two** insertions, deletions or substitutions of a contiguous substring of the corresponding stripped book. Permit empty substrings. The wire lengths, 35 unrestricted tags and four original names are unchanged. Recheck any hits with applicable safety flags, use the same pair cap and apply no significance rule.

Implement the zero-cost space as a source-stationary edge on emission. Replay with a second traversal testing that the space reader was reached by a supplied gather, without advancing the letter index. Check all tiny strings against ordinary DP after removing spaces and all fixed choices. Include plants with doubled spaces, endpoint spaces, letter edits and both restrictions, and compare the unedited single-space subset to Follow-up 4 for containment. Cap each language at 1,200 seconds. If no local hits, each side would need at least three edits to letters however the word gaps are written. No inference about more distant or alternative books.

### Follow-up 9 — what if an opening splices passages?

Fixed before testing splices. A crib assembled from disconnected parts of the book might fail all local edit tests. For each original named setting and the same two openings, permit **up to three nonempty contiguous fragments** of that one normalized book per opening. All split positions, all offsets including endpoint fragments, arbitrary order, overlap and reuse. No separator is supplied between pieces. The physical deck and all demands continue across a split, including the cut that produces the first letter of the next piece. No cuts are completed beyond the given windows. This tests assemblages, not an assertion about actual verse boundaries.

Use the 35 unrestricted tags first, as in Follow-up 7, and retain the corresponding safety flag on any applicable reruns of surviving local strings. Count support separately for one, two and three pieces, deduplicating by full candidate string with its minimum number of pieces. Join on all action demands with the original two-million distinct pair cap. Check independently by explicit trie restarts and by the greedy longest dictionary prefix (a suffix of a source fragment is itself a fragment, so taking the longest available prefix cannot require more pieces). Replay hits by physical gathers and ordinary segmentation DP. Require agreement with all fixed assignments on tiny cases and planted split passages across both languages. Cap each language at 1,000 seconds and leave incomplete cells UNKNOWN. If neither side has support at three pieces, each would need at least four, even without line or word alignment. This does not alter the published primary rule.

### Follow-up 10 — are eight source fragments enough in total?

Three fragments reached E4 in two unrestricted Finnish settings but failed everywhere on E1. All one- and two-fragment possibilities have failed. Therefore a pair costing at most eight fragments can use only (4,3), (5,3) or (4,4), in E1/E4 order. Test the first two possibilities on the **two** E4 survivors by retaining their demands during the E1 search, at the same settings. Then test four plus four on the original unrestricted menu, doing E1 first and checking E4 only conditional on a supported E1 string. The safe subset cannot rescue a negative. If a pair survives, recheck under any applicable flag. Never assign unobserved actions.

Use the explicit split and greedy segmenters again, seeded only with the demands of the other supported excerpt. Count jointly admissible pairs by minimum combined number of fragments, cap at two million pair checks per setting, and independently replay and verify minimum segmentation on all joined witnesses. Test against exhaustive tiny assignments and independent two-language plants including identical starts, disjoint fragments and shared-reader conflicts. Give each language 1,200 seconds, prioritizing the two E4 cases before the 4+4 test. A certified 4+3 miss raises the lower bound to eight. Only a complete miss through all three combinations raises it to nine. Capped cells stay UNKNOWN. These are counts of source fragments, not recovered passages.

## What was run

All code is under `scripts/work/W696/`. From the repository root, use Python 3.9.6 with assertions enabled. The edit and rank extensions compile C++17 helpers with the installed Apple clang++ 21.0.0, `-O3 -Wall -Wextra`, in a temporary directory under `generated/work_W696/`. No outside inputs, installations, retained binaries or bulk text dumps. The two language jobs may overlap, with at most two heavy processes total.

```
python3 -B scripts/work/W696/run.py
python3 -B scripts/work/W696/prefix.py
python3 -B scripts/work/W696/conditioned.py
python3 -B scripts/work/W696/relax.py
python3 -B scripts/work/W696/spacing.py
python3 -B scripts/work/W696/edit.py 2
python3 -B scripts/work/W696/affine.py
python3 -B scripts/work/W696/three.py 30
python3 -B scripts/work/W696/three.py 27
python3 -B scripts/work/W696/gaps.py 30
python3 -B scripts/work/W696/gaps.py 27
python3 -B scripts/work/W696/splice.py 27
python3 -B scripts/work/W696/splice.py 30
python3 -B scripts/work/W696/joint.py 30
python3 -B scripts/work/W696/joint.py 27
python3 -B scripts/work/W696/verify.py --native
python3 -B scripts/work/W696/verify.py
```

Inputs are `data/derived/{messages.json,trigrams.csv}`, `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt`, `results/work/{W671/deck.json,W675/trie.txt,W685/partB.json}` and the W675 and W685 generators and definitions named above. `inputs.py` imports the historical code without invoking its experiment drivers. The W671 draws and swaps were independently recomputed by modular exponentiation from S=234899046, multiplying by 16807 modulo 2147483647 before each draw, with nearest-integer rounding of i times the state divided by the modulus. Both the ninth and the 82nd swap gave all nine c0 labels in slots 74..82. The post-shuffle state was 278659395. W675's CSV replay reconstructed the base-five labels and matched all JSON panels.

The control construction used 17 generator schedules × two alphabet sizes × plain or mixed shared draw × all or half activity. Each shared base Q and its ordered readers were obtained *before* generating the cuts. A preflight error in my first replay adapter stored generator closures for later use, so they shared the final schedule parameters. Consuming each schedule inside the live iterator fixed that. I also corrected an initial count assertion from 272 to 136 tags before any screen. Forward and jump-ahead generation agreed on all 136, including the ordered actions, consumption and rejections. All 321,708 entries of the 3,876 generated actions were checked. There were 2,179 distinct actions summed within tags, 134 distinct ordered reader and action-set combinations. Counts retain nominal aliases on controls.

For the Eye scan, W685's 129 refers to the **main C2 cap** among W675-open cut rows across decks and frames. D/skip accounts for 62, with 35 unrestricted and 27 safe rows on 35 tags. The six cases with an independent C2p closure are included as requested by the main-cap definition. The 56 double caps alone give the same negative. Row indexes in compact receipts are W685's zero-based idx. Naming codes 0..3 mean alphabetical space last, alphabetical space first, frequency space last, frequency space first. All 248 named settings are distinct including flags.

### How to check the counts

`match.py` represents each fixed-length source trie by intervals of lexicographically sorted windows. Equal prefixes share their tests, and an entire interval contributes its size at the first failed character. The state maps each card to its slot. Since Q, T and a rotation are permutations, T[Q[(r+k) mod 83]] equals the next glyph for exactly one k modulo 83. Its gather moves every old slot s to (Q⁻¹[s]−k) mod 83. The safety test is equivalent to that position for the emitting slot lying outside the entire reader set.

The second implementation partitions offsets in source order without sorting, holds slot-to-card decks and tries every supplied gather q. It locates the next card at q.index(T.index(glyph)), then checks the next reader, safety via W685 `domains`, and the saved action index. It never uses the forced-cut formula to choose the action. Both routes must agree on every first-failure histogram, surviving offset and binding. Extension at unchanged offsets is also checked with both direct and forced transitions. A dead branch at length t excludes every extension of that specific prefix.

The compact files in `results/work/W696/` contain counts only for candidate outcomes. `run.json` includes input hashes, test counts and timing. `eye.json` stores [row, naming, [side details, joint tier counts, pair checks, cap]]. Each fail vector indexes the number of characters already matched, with reasons in first-emission, absent-cut, unsafe, different-revisit order. In `controls.json` and `conditioned.json` the replicate rows are [tier, caps, base pairs, 32 pairs, 48 pairs, longest E1, longest E4]. Edit records in `edit2.json` and `three{27,30}.json` give row, naming, then [max prefix, first traversal visits, second traversal visits, full distinct strings] for each side, followed by checks, joined pairs, minimum combined edits (999 if absent), cap. Only synthetically supplied words were used as positive controls.

## Results

### Primary

The English text had 804,424 normalized characters and the Finnish text 539,802. There were 112 English and 136 Finnish settings. The counts below include each eligible starting offset once per setting, even when the passage occurs more than once.

| First failure or outcome | E1, 24 | E4, 20 |
|---|---:|---:|
| Tested offsets | 163,502,856 | 163,503,848 |
| First card at wrong reader | 156,712,178 | 156,713,118 |
| Cut absent from supplied menu | 6,541,078 | 6,561,388 |
| Present but unsafe | 229,540 | 213,299 |
| Different cut on revisit | 20,060 | 16,043 |
| Full local windows | 0 | 0 |
| Longest prefix, English | 8 | 10 |
| Longest prefix, Finnish | 9 | 10 |

The physical replay tried 160,363 and 159,003 supplied action transitions on the two prefix trees. No complete window entered the join, hence zero pair checks, zero pairs at all three tiers and zero caps. No reading was produced or selected. The primary run took 215.83 seconds including 16.59 for setup, 39.96 for validation, 157.72 for controls and 0.91 for the selected Eye settings.

All 199 controls used 544 nominal settings each or 108,256 in total. Both sides failed locally throughout, reaching at most 12 and 13 characters respectively. All control maxima and the actual joint score were zero. All ties count, giving **p = 200/200 = 1**. This statistic has a floor here. It cannot measure a preference between the decks from these shorter prefixes.

`checks.py` checked 8,192 toy wire pairs and 589,824 offset pairs against exhaustive fixed action maps. There were 3,780 compatible offset pairs including 336 reusing a start. In 324 wire pairs both local lists were nonempty but the joint list was empty. A deliberately capped join was detected. All 1,088 full-book positive pairs (272 per language and flag) retained the planted starts and passed through 48, with 1,110 total passing pairs counting alternative placements. The instances included first, last, random and 272 equal-start pairs. The 1,024 available deliberate cross-panel conflicts and 1,024 different-cut revisits were rejected. A terminal with no successor made no demand.

### Follow-up 1 — prefix boundary

`prefix.json`, 28.93 seconds. E1 and E4 have exactly two common initial body glyphs. Under equal prior letters the decks are identical, so an equal next glyph forces an equal reader, and a different glyph forces different readers. Induction therefore makes the first plaintext split equal the first wire split in every compatible pair. The alternate join checked this condition as well as equality on shared readers. The two implementations agreed, including 168 planted split checks, forced caps and 16 full-book pairs.

| Longest joint length | 1 | 2 | 3 | 4 | 5 | 6 | 7 | ≥8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Settings | 7 | 110 | 66 | 33 | 23 | 7 | 2 | 0 |

The join evaluated 52,099 distinct prefix pairs (maximum 3,429 in one setting) without capping. The two settings reaching seven had 6 and 1 distinct prefix pairs, representing 17 and 6 offset pairs. In 178 settings the joint limit was below the shorter of the individual maxima. The source matches at seven are a diagnostic only.

### Follow-up 2 — tighter controls

`conditioned.json`, 173.22 seconds including setup. Pinning the second shared card as well left all 199 joint scores at zero, no caps, p = 1 under this sensitivity as well. This is a second conditioning choice using the same Eye data.

### Follow-up 3 — revisit ablation

`relax.json`, 25.76 seconds. With changing cuts the longest prefixes rose to 11 and 12. Even after dropping safety too, the maxima were 11 and 12 and neither side had any full windows. Once flags are removed the 248 nominal settings cover 140 unrestricted settings, with duplicates retained. The fixed-cut rule does reject additional offsets, but **it is not needed for the full-length failure**. All 272 fixed and 272 changing-cut plants passed, including 256 with an actual change on a nonterminal revisit.

### Follow-up 4 — word spacing

`spacing.json`, 34.35 seconds. Removing spaces left 658,431 English and 468,256 Finnish letters. With any single spaces independently optional between or around the letters, both maxima were 12. No full strings, joined pairs or caps. All 1,250 toy wire and flag checks agreed with brute force, and all 136 original and 136 respaced planted pairs survived, including placements at the end of the letter stream.

### Follow-up 5 — two edits

`edit.cpp` uses a trie of source suffixes including end-of-book suffixes. A match consumes one source and one emitted character, insertion only the emitted character, deletion only the source character, substitution one of each. The two searches enumerate these transitions from opposite sides, one starting with source edges and transformed positions, the other trying supplied gathers on physical decks before checking admissible alignments. Neither test repairs the ciphertext. Compatible edited strings are deduplicated at their least cost. As an upper bound on prefix depth these walks include short suffixes even if there is insufficient book remaining to finish.

`edit2.json`. Both sides reached at most 16 characters in **each** language. No full string survived. The complete traversals checked 1,536 tiny two-panel packets at radii 0..2 against dynamic programming and exhaustive choices, and accepted all 80 positive pairs in 12,000-character book blocks. Each language had eight pairs of each kind, unchanged, substituted, deleted, inserted or mixed. Zero-edit local counts matched the primary throughout. The two full-book scans took 71.00 and 126.52 seconds, including the zero-edit checks. Total time was 226.50 seconds.

### Follow-up 6 — fixed naming conventions

`affine.json`, 701.28 seconds. There were 18 units modulo 27 and 8 modulo 30. Within each flagged row the four lists × two rank orders × all unit strides and shifts gave 3,888 distinct generated assignments in English and 1,920 in Finnish. No additional within-row aliases were removed. All 248 original assignments were included on the original books. The 64 positive pairs survived.

| Book | Settings | E1 max | E4 max | Full E1 / E4 |
|---|---:|---:|---:|---:|
| English, normalized | 108,864 | 13 | 13 | 0 / 0 |
| English, letters only | 108,864 | 13 | 12 | 0 / 0 |
| Finnish, normalized | 65,280 | 12 | 12 | 0 / 0 |
| Finnish, letters only | 65,280 | 12 | 12 | 0 / 0 |

No joins were needed and no cap was reached. These 348,288 nominal tests include shared actions, reader sets and duplicate conditions under the two flag choices. They are outside the primary null menu and earn no statistical credit.

### Follow-up 7 — three edits

`three27.json` and `three30.json`. All 35 tags have an unrestricted row, so failure there also covers the 27 safety-restricted rows. The first implementation in `three.cpp` uses masks of legal next characters and inverse transport on the remaining glyphs. It looks one character ahead in exact suffixes. The other precomputes where each supplied action takes each possible reader, composes the inverse gathers on one requested card at a time and considers source deletions before the next emitted character. Initial source deletions are redundant for arbitrary starts. Both implementations share the source index and compare complete distinct solutions, minimum costs, bindings and deepest prefixes. A separate physical forward pass and substring edit-distance DP check any hits.

| Language | Unrestricted settings | E1 max | E4 max | E1 / E4 hits | Full run, seconds |
|---|---:|---:|---:|---:|---:|
| English | 68 | 19 | 18 | 0 / 0 | 540.35 |
| Finnish | 72 | 18 | 18 | 0 / 0 | 1,148.36 |

No caps, no need to recheck safe duplicates. Both engines matched the earlier two-edit maxima and counts on every unrestricted setting. They also passed the 512 tiny packets at each radius 0..3, and two full-book edited pairs per language with the planted placements at opposite boundaries. **At least four edits per opening, eight in total**, would be necessary under the original names and normalized books. Four need not suffice.

### Follow-up 8 — free spacing with letter errors

Only changes to letters counted toward the two-edit limit. The emitting machine still consumes all spaces. The two searches treat the space reader as consuming no book letter. For the independent cost check, strip spaces and compute the minimum ordinary edit distance from the remaining string to any substring of the letter stream.

| Language | E1 / E4 max, free gaps alone | E1 / E4 max, plus two edits | Full windows | Seconds |
|---|---:|---:|---:|---:|
| English | 11 / 12 | 18 / 19 | 0 | 96.97 |
| Finnish | 12 / 12 | 17 / 18 | 0 | 128.04 |

The unrestricted rows covered all 140 tag-name pairs with no caps. Each run checked 3,750 tiny packets and 16 full-book positive pairs. The zero-cost maxima and counts contained those from the single-gap test. At least three **letter** edits are necessary per opening even allowing unlimited spaces. `gaps{27,30}.json` uses the three-edit receipt layout with two extra numbers after naming, the zero-edit maxima.

### Follow-up 9 — splices without resetting the deck

`splice{27,30}.json`. Each break starts a new fragment and restarts only the source trie. The greedy checker chooses a break only when the next character cannot extend that prefix. To see why this is sufficient, start from any valid segmentation and lengthen its first piece to the longest available prefix. Drop pieces fully absorbed and shorten the first affected piece to its remaining suffix. The suffix is still in the book. This cannot increase the piece count. Repeat on the remainder. The two implementations compare the supported strings and minimum fragment counts. The DP check separately tests substring membership at every internal start.

| Language | E1 / E4 max with ≤3 pieces | Full E1 | Full E4 | Seconds |
|---|---:|---:|---:|---:|
| English | 20 / 19 | 0 | 0 | 61.94 |
| Finnish | 20 / 20 | 0 | 2 | 92.74 |

Each of two unrestricted Finnish settings admitted one E4 string needing three fragments. Both settings failed under their corresponding safe flags. Counts are per setting. No E1 candidate reached the join. The first toy packet used a four-cell index limit instead of six, triggering an input assertion before testing the Eyes. After correction all 3,750 toy packets passed, as did 24 planted pairs per language. No caps. Each record lists row and naming, then [max, strings needing one, two, three pieces] for each side, three pair counts by maximum pieces used, checks, pairs, minimum combined breaks and cap.

### Follow-up 10 — bringing the two excerpts together

The conditional search preserves the first excerpt's nonterminal demands while checking the second from D. The two checkers compare the minimum number of fragments and every shared constraint. For both Finnish three-fragment E4 anchors, even **five** E1 fragments reached only 12 and 10 characters respectively. That excludes the 4+3 and 5+3 allocations. In both languages the toy test agreed on 2,500 packets with exhaustive key and break-mask enumeration, including 49,590 incompatible local pairs, and the eight positive cases included shared and disjoint starts.

In the 4+4 test, English E1 stopped at 23. Finnish E1 admitted five four-fragment strings across three settings. Once their demands were retained, E4 reached at most seven characters. All 68 English and 72 Finnish unrestricted settings completed without a pair or cap. Thus **any such assembly requires at least nine fragments across the two excerpts**, even with overlap, reuse and arbitrary fragment order. This does not show nine suffice. `joint27.json` and `joint30.json` took 416.97 and 974.90 seconds respectively. Each row gives the index, naming, first side's depth and string count, second side's greatest conditional depth (zero when untested), pair checks, pairs, cap and pair counts by combined cost 2..8. The 5+3 arm starts with E4.

### Final checks

The final five native builds repeated 13,584 synthetic packet checks with the same counts, including the shared code after adding the gap and splice variants. `verify.py` recounts the settings, source window denominators, primary failures, controls, follow-up coverage and artifact sizes. The 17 compact receipts total 685,840 bytes, largest 236,285. The repository's staged-only checker saw zero staged files, as expected for this job. No commit or push.

## Limits

These are compatibility tests on two previously exposed openings under a common reset to D. They say nothing about the unseen assignments of a general cut table or about different starts, alphabets, sources or cipher families. In particular W685's general capped cases remain UNKNOWN. The primary control statistic gives no separation at this threshold. The later deterministic tests are separate relaxations and do not imply a bound when combined arbitrarily. No complete reading was selected, no Eye key was fitted and no recovery gate was run.

## Next

No further test of these two books under these settings is recommended without independent evidence for a new source rule. The original task and the stronger passage tests completed without unresolved caps.

WORK_SUMMARY id=W696 verdict=NOTHING readable=no gate=none eye_data=yes minutes=67
