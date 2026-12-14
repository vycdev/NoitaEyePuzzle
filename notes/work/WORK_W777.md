# W777 — Does the next shuffle predict where the deck is read? (Codex worker, GPT-6, 2026-12-14 21:45:40–22:45:37 UTC)

## Result

Undoing the next or preceding shuffle left the early glyphs no more concentrated than in either null. The 20-cell maximum was 1.2933% (p=.6372 and .6427).
Both tests together detected all 256 plants and flagged two of 256 unrelated moves. Conditioning on the opening did not explain the gap.
Every one of the 20 primary cells needs at least three active letters if each can make only one fixed swap. This bound also occurs on controls.
A wider scan found no 2% collision rate in the first 1,073,741,824 generator states. The remaining 1,073,741,822 are untested.
The result challenges a particular link between the deal and the bodies. It leaves the deal intact and does not rule out more disruptive decks or give plaintext.

## Test as fixed before running

Fixed before scoring or planting. The untested prediction is an excess of cross-clock coincidences after undoing one more rounded shuffle or the one immediately preceding the deal. The deal, opening tree, forks, 18 atlas alignments and W773's post-hoc activity comparison are known on all nine panels. No held-out claim. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for Park–Miller, the seed, pre-deal, next shuffle, projection and reader collisions found no identical test. W679 U13 already uses the next gather for opening agreement, W675 supplies action tables, W687 tests rotations and top-27 mass, W767 and W773 simulate random moves. Here only the common move and initial deck are supplied. No fitting, gate, letter inference or key selection.

* Follow batch 49 and 46. Compare base-five digits in `data/derived/trigrams.csv` with all `data/derived/messages.json` values in natural order. Check W671's deck.json draws, c0 in slots 74–82, common 66,5 and all 36 prefix lengths. Reset to B per panel, no updates on external fields. Use W773 P with the repository atlas and entire normalized Kalevala EN27 and FI30. No change to prior files.
* Start with s=234899046, p=2147483647. Before a draw multiply by 16807 mod p. Descending i=82…1 swaps i with floor((i s + floor(p/2))/p). Pair B=D9 with the continuation after 9, D with those after 82 and 83 (singleton). Shuffle fresh identity, including for the run starting 82 steps before s and ending at s. Merge its two D copies. Thus five B/stream pairs × two directions × c1,c3 = 20 cells (24 before merging). c3 is a new clock on unchanged B, no M top swap. Report any further aliases and zero-count reader banks.
* In each frame retain the terminal glyph of each distinct nonempty payload prefix with t=length−1 in 0…47, counting separate prefixes even at equal clock and glyph. Compute r=S^(−t)(slot_B(g)) for gather new[j]=old[S[j]]. Score unordered equal-r pairs divided by all pairs with different clocks. Compare exact fractions, maximize over all cells. Replay with a second prefix traversal and physically advanced labelled slots. Report per-cell within-menu and null ranks (also against null maxima), no key.
* Two independent nulls, inclusive (1 + #max ≥ observed max)/(1 + draws). First apply one uniform label permutation shared by every panel and cell, fixing the nine dealt labels and 66,5. Second draw uniform nonzero pre-deal states, rebuild all S with the same offsets, inverse and alias relations, keep actual B for slot lookup. 9,999 draws each on target and batch-47 controls. Eight common bijections of all body glyphs, c0 fixed, and eight uniform head reorders with tail fixed (same position permutation of both B heads). Statistic is label sensitive. Include 99 W773 N3 controls too at 199 draws per null. Batch controls are descriptive, no extra veto chosen after inspection. Use labelled deterministic substreams rooted at 777.
* First rotate 64 fresh P packets through the 20 cells in each language × letter activity (.5, 1) stratum. At c1 encode the entire W773 text, at c3 retain 66,5 and encode from the third letter. Keep c0. No conditioning on c1/c2 when they are emissions, or on external seams. Sample exactly uniform independent reader subsets of size A along cycles of S by counting binary completions including the closing edge, then permute letter assignments uniformly. For each letter independently draw activity once, then redraw its transposition until S∘T_a(R) excludes its own reader, as W767. Use W767's encoder and verify by a second physical route. For each packet use the same text, B, frame and activity probability with a new unrelated uniform S and fresh legal bank and swaps. Skip infeasible S explicitly, redraw infeasible random controls. Exhaust toy banks.
* At 199 draws per null count a hit only when both p ≤ .01. Power requires ≥48/64 true hits and ≤3/64 unrelated hits **in each** of four strata. Powered double hit at .01 on eyes → SIGNAL, powered miss → NOTHING within this prediction. Otherwise UNCLEAR, no positive claim. Run calibration and controls before target scoring, report ranks descriptively even if underpowered. Unverified/capped scopes remain UNKNOWN.
* Batch 47 companion, descriptive only. W767's shared 20-letter burn, 60-letter continuation with first and last of a k=1…4 replacement different. Predict a fast return because sparse disturbances often spare the next reads. For each distinct oriented shuffle, language, activity and k, 2,000 pairs, X₄ first offset ≥1 starting four equal outputs through offset 40, else censored. Report median and fraction ≤4. B and framing before reset only rename labels. Include unrelated S controls.

### Follow-up 1 — condition the synthetic comparison on the frame

Fixed after the primary miss, before conditional draws. All 256 primary true scores exceeded the Eye maximum. A detection test against unrelated shuffles does not itself test whether a true-shuffle model would give such a low score. Keep the **same 20-cell maximum**, with no reselection. Generate a fresh reference distribution for **each** generating cell × EN/FI × .5/1 × W773 P/N (N omits shifted atlas ties). These 160 simple laws all condition on the observed c1,c2 and no seam double. This is a post-primary model check on exposed data.

* For c3, the header is external. Reject banks/assignments giving 5 as any first emission. There are always two distinct first letters. For c1, condition exactly on emitting 66 then 5. Put x=slot_B(66), y=S⁻¹(slot_B(5)). All ten oriented deck/move pairs have x,y,S(x),S(y) distinct. Count independent banks containing x or both x,y by forcing those vertices. Let p be the ratio of the two-vertex count to the x count divided by A−1. For distinct opening letters this is the prior probability of the second site being y, conditional on the first site x. Of C=3403 pairs, A are illegal for the first letter (join S⁻¹(x) to a reader). At activity q, F=1−81q/(C−A) is the chance a reader at y stays there. E=q/(C−A) is the chance a specific other reader swaps to y. Accept W773 text with relative weight E for a doubled initial letter and E+(F−E)p otherwise. In the latter case mix the x-only prior (weight E, y still allowed) with forcing x,y for the respective letters (weight (F−E)p). Draw the first action from the appropriate conditional law, then ordinary legal actions elsewhere. Verify the weighting by exhaustive miniature enumeration. No test uses the identities of any later real letters.
* For each law use 999 reference packets and lower tail (1 + #max ≤ Eye max)/1000. Require **every** law's tail ≤ .01 to challenge their union (intersection–union test). Also measure rejection on 99 fresh own-law packets per cell and on the batch controls using the same empirical tails. Require pooled own rejection ≤2% and rejection of ≥90/99 N3 by all laws. Check every synthetic score independently, including legality and header emission, plus physical re-encoding on a subsample. This cannot exclude other swap priors or other text sources. It cannot upgrade the primary verdict.

### Follow-up 2 — hidden calls before the common move

Fixed after the primary test and before any delay score. The secret table could have been drawn first. Allow **every** 0…65,535 intervening raw calls after each of the three stops or between the end of the earlier shuffle and the original deal. This covers a complete 83-row setup with room for rejection. Keep B fixed, rounded fresh identity, both directions, both frames, t≤47, same prefix rule and pair fraction. Measure one maximum. Relative start states are at offsets [9,65544] for D9, [82,65618] for D (merge the overlap), and [−65617,−82] for both. Thus 262,145 (B,offset) pairs or 1,048,580 cells after specification aliases. Count any further exact aliases. No position, reader or key will be selected.

* Statistic is the menu maximum as before. Independently replay the whole observed menu by unrolling permutation cycles or forward slot motion, including the shared-frame identity below. Audit the null scorer by independent complete comparisons on a subset and recheck crossing witnesses. Use 199 draws per original null, inclusive plus one. For batch controls permit mathematical short-circuit once two draws meet/exceed (p ≥ .015, so a hit is impossible). Record bounds, never call a partial maximum a complete scan. Repeat on the same eight all-body and eight head permutations before examining the real result. Cap this extension at 35 elapsed minutes of numerical work, with incomplete decisions UNKNOWN.
* For effect size use a fixed floor .020, below all primary true maxima and above both primary 9,999-draw null maxima. In each language × .5/1, generate 999 fresh W773 P cases, uniform over the distinct delay cells feasible for that alphabet. Use primary framing and swaps. Score just the planted **true cell**, independently replay it and report sensitivity to the floor. Require ≥95% reaching .020 per stratum and no more than one of the 16 header controls reaching the floor for a strong-effect interpretation. For the mixture lower tail, (1 + #true scores ≤ observed menu max)/1000 is conservative because a planted maximum dominates its true score. Require ≤.01 in all strata to challenge all four mixtures. This does not test each delay as an individual generative law. A candidate extension needs both familywise p ≤ .01 and the floor. Exploratory, no change to the primary verdict.
* Shared-frame optimization applies to packets with identical c1,c2 across panels. Shared c3…48 prefixes are then the very same nodes, and shifting the time origin permutes every r by one common power. Thus the two scores differ only by dropping c1,2 and adding c49,50 with the respective pair contributions and denominators. An independent implementation must agree without using this identity.

### Follow-up 3 — necessary disturbance counts without a text prior

Fixed before computing bounds. The collision screen assumes random legal swaps on a particular source. Ask instead how much disturbance **any** separated bank under these common moves needs. Keep the 20 cells and distinct prefix observations. Use first 48 clocks and separately the complete payload of every panel, sizes A=27,30,37. No inferred assignments or sites are returned. This is a necessary-condition calculation only.

* If a glyph's path was never struck before its emission then its projected slot r must be a reader. Independently of plaintext, minimize the count of nodes outside a separated size-A subset, requiring every t=0 site in the subset. This lower bounds emissions whose cards must have been struck. Equivalently maximize the covered weight on disjoint cycles. Even struck cards can return to their clean projection.
* At the first strike after a gather the card is on the clean trajectory. At least one swap endpoint must therefore lie in {r,Sr,…,S^(t−1)r} for every observation whose r is outside the subset. For repeated r keep just the shortest such interval. A t=0 interval is empty. Compute the **minimum number of distinct endpoints** consistent with these necessary conditions and exactly A separated sites. This allows endpoints on every update regardless of the previous letter. An active letter supplies at most two, so the ceiling of half this count lower bounds the number of active letters. A contradictory cell has no such separated bank. A feasible relaxation does not establish a cipher. Optimize the two bounds separately.
* Compute scalar optima by cycle DP in both directions (outstanding deadline vs distance to the next endpoint), combine counts over cycles. Exhaust toy cases against direct subsets. Check every possible claim on planted W773 packets with known legal actions, including zero activity, and compare the same minima on the eight plus eight batch controls. Require no violation on any plant and independent agreement on every reported cell. Only a bound holding simultaneously over all cells can exclude that smaller budget across the menu. No positive statistical or reading claim.

### Follow-up 4 — does any rounded generator state give a plant-sized effect?

Fixed after the delay scan and before the wider computation. The delay maximum was .01660. The sharp finite question is whether even forgetting the delay entirely can produce the .020 effect specified above. This removes any claim of linkage to the deal's phase. Count only threshold crossings, score histograms and extrema, never emit a state or fit readers. Same statistic, decks, directions, c1 and c3 as Follow-up 2. At every tested nonzero state start a new 82-draw shuffle from identity. Eight nominal cells per state. Cover states by iterating from the published pre-deal state after verifying the multiplier's order. No warm-up limit if the full orbit completes. The all-state second null would be invariant by construction, so there is no significance or candidate-link claim.

* Two independent numerical traversals, one forward in the stream and one backward. Require identical per-chunk integer score checks for all eight cells and exact coverage at the seams. Validate against physical gather on scattered points. Exercise the same decision code first on each of the 16 header controls over 1,048,576 consecutive states per control at a job-seeded random phase (controls are explicitly limited to these subranges). Also plant 64 P packets per language and activity at random phases and verify their true cells and the .020 floor, require ≥60/64 in each stratum. A control crossing is recorded, never a proof of a link. Do not compare unequal menu maxima as a p-value.
* Before target, price the traversals from control runtimes. Aim for full coverage in two concurrent processes, with 65 minutes per traversal allowed after calibration. If projected over budget use the largest power-of-two prefix of the orbit that fits the projection. Report the exact common coverage if either caps or if hardware limits coverage. A cap cannot exclude untested states. Only complete agreement, power and zero crossings throughout a range demonstrate a miss at that **effect size** in that range. Even a complete miss cannot exclude a lawful plaintext or key with a smaller score.

### Follow-up 4b — conditional completion of the orbit

Fixed after control pricing and before the first target chunk. The slower mean of the two routes was 2.404 s per million states, so Follow-up 4 is fixed at the first 2³⁰ states. Timings varied substantially. If the measured first traversal of that prefix finishes within 32 minutes, use the remaining time under the **same** 65-minute wall budget to attempt the complementary 2³⁰−2 states, without rescoring the first half. This timing decision is independent of scores. Otherwise do not start a second range. Report each part and the total separately. No full-state conclusion on partial coverage.

### Follow-up 5 — alias and rank audit

Fixed during the two orbit traversals, before this audit. For fixed frame and B, a later node at clock u can collide with an earlier one at t only when its glyph equals (B S B⁻¹)^(u−t) applied to the earlier glyph. Check this third count by direct glyph transport on the 20 observed cells, using the trigrams in natural order. Count distinct conjugated moves in both the primary and the delay menus, also across different B. Test for same-direction generator aliases globally. If two shuffles coincide, descending swaps must select identical indices at each width. Their positive first-draw difference is at most floor((p−1)/82), and after j steps its least modular magnitude cannot exceed floor((p−1)/(82−j)). Enumerate that necessary condition until empty or width one. A remaining difference would be unresolved. This establishes no arbitrary-direction cross-deck uniqueness for the orbit. Audit ranks, coverage and result size without changing decisions.

## What was run

From the repository root, with the supplied Python 3.9.6 and clang++ (C++17, -O3), assertions on. No installation. Python on this machine lacks NumPy. W767 only needs W721's scalar deck functions, so `model.py` executes that source through `decks()` with the unused NumPy import omitted. It gives W773 six symlinks to the public inputs in ignored `generated/work_W777/`. Other generated files are local executables and compiler intermediates, no bulk research data. The commands below regenerate the compact [receipts](../../results/work/W777/). All scripts are in [scripts/work/W777](../../scripts/work/W777/).

```sh
w=scripts/work/W777
sh "$w/build.sh" screen known delay bounds orbit aliases
python3 -B "$w/model.py"
python3 -B "$w/forks.py"
for part in power controls eyes; do python3 -B "$w/run.py" "$part"; done
python3 -B "$w/conditional.py"
for part in controls power eyes; do python3 -B "$w/delay.py" "$part"; done
for part in controls eyes; do python3 -B "$w/disturbance.py" "$part"; done
for part in controls eyes; do python3 -B "$w/orbit.py" "$part"; done
python3 -B "$w/verify.py"
```

The actual runs overlapped independent jobs with at most two CPU workers. Seeds are the first 64 bits drawn by Python Random from the slash-joined string beginning with 777, then the labels in the scripts. For instance the Eye label and state streams use `777/eyes/labels` and `777/eyes/states`. Two setup errors stopped their commands before scoring. A receipt guard expected 288 instead of 144 fork rows (288,000 trials), and the delay controller initially imported a same-named module from W773. The row check and import order were corrected. No statistic or rule changed.

| Stage | Elapsed seconds |
|---|---:|
| Public inputs, toy banks, plant smoke checks | 1.06 |
| Forks | 169.53 |
| Power / batch controls / Eyes, including both traversals | 21.51 / 32.09 / 1.48 |
| Conditional reference and validation | 269.30 |
| Delay controls / plants / Eyes | 93.29 / 31.54 / 73.94 |
| Disturbance checks and controls / Eyes | 108.38 / 1.64 |
| Orbit pricing and plant controls | 64.91 |
| Orbit target, both routes concurrently | 2,180.02 |

## Results

### Fixed screen

The original 82 draws and swaps, the three stop states 1465118639, 278659395 and 1914101305, all 1,036 glyphs and the public opening tree checked. The pre-deal block is common to D and D9 but their lookup maps differ. The unique post-9, post-82, post-83 and earlier shuffles respectively have cycle lengths (76,6,1), (77,5,1), (82,1) and (82,1). A cycle of length L holds at most floor(L/2) readers, including zero on a fixed point. Capacities 41,40,41,41 make **all 20 cells feasible** for both languages. [checks.json](../../results/work/W777/checks.json) gives the exact numbers of subsets. Every one of 116,303 legal subsets over 5,913 permutations of sizes 1…7 was reproduced once. No unrelated redraws in the main pairs.

For c1 the prefix tree gives 323 nodes and 50,918 eligible pairs. For c3 it gives 339 and 56,134. When two branches emit the same glyph at the same clock, each contributes against other clocks. They never count against each other at that clock.

| P packet | True double hits /64 | Unrelated /64 | True median max | Unrelated median max | True minimum max |
|---|---:|---:|---:|---:|---:|
| EN .5 | 64 | 0 | .04611 | .01319 | .03085 |
| EN 1 | 64 | 1 | .02963 | .01316 | .02350 |
| FI .5 | 64 | 0 | .04453 | .01324 | .03102 |
| FI 1 | 64 | 1 | .02947 | .01317 | .02353 |

[Power](../../results/work/W777/power.tsv) passed in all four strata. The supplied true cell ranked first 135 times and in the first two 256 times. This is poor resolution for the starting frame. For shared clocks, a two-clock shift simply renames every projected site, leaving its equalities unchanged. The two end slices carry the difference. [Batch controls](../../results/work/W777/batch.tsv) gave 0/8 all-label, 0/8 head and 1/99 N3 double hits.

The Eye maximum was **726/56,134 = .01293334**. The second row in the table below uses new random states without conditioning them on producing the deal. The slot lookup still uses the two published decks.

| Null for 20-cell maximum | Median | 99th percentile | ≥ Eye | Ties included | Plus-one p |
|---|---:|---:|---:|---:|---:|
| 72 free labels | .013060 | .014337 | 6,371 | 69 | .6372 |
| Pre-deal state | .013076 | .014317 | 6,426 | 84 | .6427 |

[Per-cell receipt](../../results/work/W777/eyes.json). Plus and minus denote using the generated list or its inverse as the gather. Pair denominators are fixed by the frame. L and R are inclusive upper ranks including the observed draw among 10,000 for the label and state nulls. The last two columns compare with their full-menu maxima. Only the maximum test determined the verdict.

| Cell | Equal pairs | Menu rank | L | R | L max | R max |
|---|---:|---:|---:|---:|---:|---:|
| D9.9+.c1 | 573 | 20 | 9229 | 9169 | 10000 | 10000 |
| D9.9+.c3 | 632 | 19 | 9282 | 9277 | 10000 | 10000 |
| D9.9-.c1 | 586 | 15 | 8053 | 8153 | 10000 | 10000 |
| D9.9-.c3 | 645 | 16 | 8216 | 8396 | 10000 | 10000 |
| D.82+.c1 | 591 | 13 | 7508 | 7704 | 10000 | 10000 |
| D.82+.c3 | 660 | 10 | 6737 | 6907 | 10000 | 10000 |
| D.82-.c1 | 621 | 7 | 4468 | 3925 | 9973 | 9963 |
| D.82-.c3 | 673 | 8 | 5594 | 5354 | 9997 | 9995 |
| D.83+.c1 | 647 | 2 | 1616 | 1559 | 8414 | 8437 |
| D.83+.c3 | 706 | 4 | 1978 | 1955 | 9153 | 9229 |
| D.83-.c1 | 644 | 3 | 1568 | 1662 | 8803 | 8857 |
| D.83-.c3 | 726 | 1 | 756 | 772 | 6372 | 6427 |
| D9.pre+.c1 | 583 | 18 | 8737 | 8433 | 10000 | 10000 |
| D9.pre+.c3 | 652 | 12 | 8027 | 7748 | 10000 | 10000 |
| D9.pre-.c1 | 584 | 17 | 8052 | 8309 | 10000 | 10000 |
| D9.pre-.c3 | 661 | 9 | 6283 | 6724 | 10000 | 10000 |
| D.pre+.c1 | 594 | 11 | 7449 | 7421 | 10000 | 10000 |
| D.pre+.c3 | 647 | 14 | 8263 | 8272 | 10000 | 10000 |
| D.pre-.c1 | 631 | 5 | 2913 | 2848 | 9793 | 9799 |
| D.pre-.c3 | 690 | 6 | 3390 | 3314 | 9915 | 9919 |

`screen.cpp` used explicit prefix sets, inverse powers and an accumulated histogram updated after each clock. Independently, it classified child edges by (parent, glyph), gathered physical decks of labels, counted pairs in each slot across the whole window and subtracted same-clock pairs. It also checked the state streams by modular powers and inverse swaps in ascending order. These comparisons covered **11,675,440 cell scores**, including every main null draw. For all 512 power packets W767 gathering and a card-location simulation agreed on every synthetic emission and final deck. No candidate plaintext was generated from the Eyes.

### Descriptive fork check

[Full distributions](../../results/work/W777/forks.tsv) have 144 rows of 2,000 pairs each. The two earlier-shuffle base decks are equivalent here, because both passages see the same card renaming. The eight distinct oriented moves therefore give 32,000 pairs per pooled entry across the two languages. Each unrelated control entry has 4,000. Replacing the return search by literal slice comparison agreed on all 288,000 pairs, with physical simulation checked on 2,880.

| Activity | k | Median X₄ in every cell | Scheduled X₄ ≤4 /32,000 | Unrelated /4,000 |
|---|---:|---:|---:|---:|
| .5 | 1 | 1 | 31,079 | 3,889 |
| .5 | 2 | 2 | 28,859 | 3,597 |
| .5 | 3 | 3 | 25,862 | 3,203 |
| .5 | 4 | 4 | 22,122 | 2,811 |
| 1 | 1 | 1 | 30,092 | 3,769 |
| 1 | 2 | 2 | 25,698 | 3,213 |
| 1 | 3 | 3 | 20,438 | 2,570 |
| 1 | 4 | 5 | 14,808 | 1,898 |

Only one trial was censored. Small edits commonly return quickly under either shuffle source. Four-letter edits at full activity often take longer, with fewer than half returning by four.

### Follow-up 1 — conditional lower tails

The first action check on 186 toy cases enumerated 44,336 candidate swaps. For the full-size simulation, 178,771 source draws produced 175,680 conditional packets. Of the 87,840 c1 packets, 1,601 used a first swap that moved the second emitted card. Both scoring routes agreed throughout. Fully replayed 11 packets per cell including one own-law check, 1,760 in all.

| Activity and text law | Minimum of 39,960 reference maxima | Range of 40 reference medians | Own rejections /3,960 |
|---|---:|---:|---:|
| .5 P | .02304 | .04382–.04810 | 40 |
| .5 N | .02294 | .04293–.04782 | 44 |
| 1 P | .01887 | .02895–.03209 | 45 |
| 1 N | .01901 | .02883–.03184 | 47 |

Each [conditional law](../../results/work/W777/conditional.tsv) gave lower p=.001. The worst-case p over 160 laws is therefore .001. Requiring rejection of **every** component is conservative for the union because the event implies rejection of whichever component generated the data. The [checks](../../results/work/W777/conditional.json) rejected 176/15,840 own-law packets (1.11%) and all 99 N3, eight relabelled and eight reordered-deck packets under every law. This is evidence against those source and swap distributions conditional on the openings. The empirical minimum below .020 also shows why the larger search's floor cannot be a logical requirement of encryption.

### Follow-up 2 — hidden calls

[Delayed menu](../../results/work/W777/delay_eyes.json). All 1,048,580 cells were scored for each of the target and 398 null draws. The maximum **845/50,918 = .01659531** had 16/199 label and 8/199 state exceedances or ties, giving p=.085 and .045. Neither met .01. No cell reached .020. The [16 controls](../../results/work/W777/delay_batch.json) ranged from .015770 to .016694. Each null on each control reached two exceedances, so the possible plus-one p was at least .015 even if every unneeded draw fell below the observed score. The 311 visited control draws included 249 complete menu traversals and 62 stopped at a verified crossing. They covered 290,445,068 cell evaluations.

The fast route stored cyclic offsets and reused common clocks. Reverse state traversal with reversed swaps and direct physical decks reproduced all observed and batch-control scores, two complete null menus, and the crossing or maximum on every other visited null draw. No extra equal or inverse-list aliases were found within either deck. [Fresh true cells](../../results/work/W777/delay_plants.json) all exceeded the floor, 999/999 in each stratum. Minima were .02620, .02096, .02799 and .02156 in table order EN .5, EN 1, FI .5, FI 1. No infeasible draw occurred. All four conservative mixture tails were .001.

### Follow-up 3 — necessary disturbance counts

[Per-cell bounds](../../results/work/W777/bounds.tsv). For all prefixes we counted 918 c1 nodes or 916 c3 nodes. The table gives ranges over the 20 cells. The column for controls gives the range of the **minimum** struck count over all cells in each of the [16 controls](../../results/work/W777/bounds_batch.tsv).

| Clocks | A | Eye lower bounds on struck nodes | Control minima | Required distinct endpoints | Required active letters |
|---|---:|---:|---:|---:|---:|
| First 48 | 27 | 152–179 | 146–159 | 6–9 | 3–5 |
| First 48 | 30 | 140–169 | 138–149 | 6–9 | 3–5 |
| First 48 | 37 | 122–158 | 125–136 | 6–9 | 3–5 |
| Full | 27 | 509–549 | 504–528 | 6–9 | 3–5 |
| Full | 30 | 479–517 | 473–497 | 6–9 | 3–5 |
| Full | 37 | 422–466 | 421–441 | 6–9 | 3–5 |

The forward DP keeps the preceding membership bit, count and the earliest outstanding endpoint deadline. A marked site clears every open interval. The reverse DP stores the successor bit and distance to the next mark. In both, close the boundary state on each cycle, then minimize over allocations of A between cycles. Intervals longer than a cycle need only one turn. The count outside the bank uses separate minimum uncovered and maximum covered recurrences. Both formulations agreed with exhaustive subsets and endpoint masks on 20,866 small inputs. The 120 plants at zero, half and full activity, each at two horizons, never required more disturbed nodes or endpoints than their actual witnesses.

Hence even unrestricted text cannot rescue **at most two active letters** under these reader and single-transposition assumptions on the primary menu. The bound counts emissions whose cards must previously have moved off the clean route. A single swap can account for many later emissions. Neither these bounds nor their frequency in controls identify readers.

### Follow-up 4 — generator orbit

The prime factors of p−1 are 2,3,7,11,31,151,331. For each distinct factor q the multiplier raised to (p−1)/q differs from 1 modulo p, while raising it to p−1 gives 1. Thus consecutive phases of this length visit every nonzero state exactly once. Within a phase the two decks, directions and frames give eight nominal scores. This sweep tests a declared **effect size**. The all-state maximum would be invariant to starting the sweep at any other nonzero state.

The [pricing controls](../../results/work/W777/orbit_batch.json) each ran both implementations on 1,048,576 states, 134,217,728 nominal cells in total. The largest control score was .018422. All 256 true-cell plants cleared .020. The control sweeps cover much shorter ranges than the target. They serve to check implementation and cost, with no tail estimate from comparing the maxima.

The first traversal walks forward, applies the rounded swaps in descending order and counts previous visits via repeated cycle lists. The second runs the generator backward, applies ascending swaps to build the inverse, and composes powers via quotient and remainder of the clock modulo seven. It builds the middle 46 clocks and adds the appropriate two-clock boundary, then sums within-slot pairs. Both remove same-clock pairs. At both ends of each 16,384-state block each traversal checks the phase and physically replays all eight scores. In each chunk of 16,777,216 states the traversals must match on the sum, sum of squares, state-weighted sum modulo 2⁶⁴, coarse histogram (64-count bins), maximum and count reaching the floor for each of the eight columns. The receipt stores aggregate checks. The two traversals do not compare every score individually.

[Orbit receipt](../../results/work/W777/orbit.json). The first 64 chunks agreed over phase offsets 0…1,073,741,823 from the published pre-deal state. **Zero of 8,589,934,592 nominal scores reached .020.** The maximum was 916/50,918 = .01798971. Both traversals took 2,180.02 seconds together, past the 1,920-second trigger for Follow-up 4b. The specified first range finished. The other 1,073,741,822 starting states remain UNKNOWN. The number of phases priced on a rerun can vary with hardware. To audit the exact recorded ranges independently of timing, use `python3 -B scripts/work/W777/verify.py replay` with the supplied receipt after building the binaries. Appending one or more zero-based chunk numbers checks only those chunks. A separate replay of chunk 63 matched in 29.96 s.

### Follow-up 5 — alias and rank audit

The third implementation transported glyphs forward by each clock gap. All 20 counts and denominators agreed. All 10 primary oriented moves were distinct in glyph coordinates, as were the 524,290 oriented moves of Follow-up 2. Equality of two generated lists would require the same first swap because the final slot 82 is never touched again, and induction gives every subsequent index. The possible positive state differences surviving the first through sixth bin-width bounds numbered 26,188,824, 645,176, 16,131, 406, 10 and **zero**. This rules out same-direction state aliases for one B throughout the full generator orbit. Inverse or different-deck aliases in the large orbit count are not discounted.

The final receipt check initially treated the DP's infeasible sentinel as a count. I changed the report to print `infeasible` and reran the control checks (42.21 s). Independently forcing the t=0 emissions in the bank polynomial confirmed all 96 infeasible rows. These are 16 control cells × 3 sizes × 2 horizons, each already conflicting at reset. All target cells are feasible at reset. The control minima above use feasible entries only. This reporting correction changes no score or bound.

[Verification](../../results/work/W777/verify.json) includes the difference counts, orbit total and SHA-256 digests of the other receipts. The 15 compact results total 271,024 bytes, largest 68,894. The staged-only repository budget check had no staged files. The local verifier checked the actual W777 outputs separately.

## Limits

The original inference concerns the 20-cell score at the specified reset, exposure and generator conventions. The nulls test different comparisons on the same nine panels. Their p-values are dependent and are never multiplied. The fixed deal and the copy model were known beforehand. Follow-ups are exploratory on those same panels. The delay and orbit checks do not provide a fresh significance test for the original observation. The source-independent bounds apply only with separated sites, a common move and at most one fixed transposition per active letter. The simulations cannot exclude other swap placement, site laws, clocks or text sources. No fitted recovery, plaintext selection, readable text or gate attempt.

## Next

* Complete the remaining 1,073,741,822 phases with the same counter and independent replay. At the observed rates allow 40–65 minutes on two CPUs. This would settle the .020 floor for the whole generator cycle.
* Test how many legal transpositions per letter erase the signature under the primary 20 moves, using fresh conditional controls and no fitting. Estimate 15–25 minutes for two through four swaps and separate held-out calibration.

WORK_SUMMARY id=W777 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
