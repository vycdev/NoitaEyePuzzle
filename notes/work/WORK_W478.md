# W478 — Use the three Nullifying Altar materials as a feedback key (Codex worker, GPT-6, 2026-12-12 01:03:28–01:48:36 UTC)

## Result

None of the six orders of BLOOD, WHISKEY and SILVER produced coherent English or Finnish with forward, reversed or omitted coupling.
All 162 panel readouts re-encrypted exactly. The longest run of letters and spaces was 15, matched or exceeded by 40 of 99 shuffled packets.
Even if every position of the three words had an arbitrary rank, the three couplings need at least 74 distinct plaintext ranks on the sorted chart.
This closes the 18 literal trials. Neither the spelling bound nor the null score rules out other encodings or a different use of the altar.

## Test as fixed before running

2026-12-12 01:04:15 UTC. [Batch 23 E, K, N, L and W478](IDEA_QUEUE.md#batch-23-2026-12-11t230131z-ranking-job-by-worker-1) govern. [F2265-38](../gather/GATHER_2265.md) names the materials, without prescribing this cipher. Targeted searches for whiskey, Blood/Whiskey, Nullifying Altar, W326 and shears in IDEAS and the research map found no exact prior. Compare 1007/M73-CROSS3 and the prior modular shear pairs, [W004](WORK_W004.md) for a one-stream additive clock and [W326](WORK_W326.md) for the value-dependency check. Here three different periods feed an ordered within-triple operation. Known shared openings and no doubles inform framing and controls. There is no held-out claim or fitted key.

Check messages.json physical rows via corpus.triangles against values and trigrams.csv digits, in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. External raw c0 and body-first glyph 66 are copied. Ascending chart of all body glyphs, including 66. Payload starts at raw 2. Use W004 A–Z ÅÄÖ space, then remaining printable ASCII by code point up to 83 characters. Reset every panel. In permutations order from BLOOD WHISKEY SILVER, take group t from zero and add each lane's word[t mod length] rank mod 83 to the plaintext. Encrypt with updated operands b+=a, c+=b, a+=c (F), those same instructions in opposite order (R), or none (I). Skip unavailable operands. No carry between groups. Subtract in reverse order then remove the words. 18 settings. Re-encode independently via matrix products, including both short tails and both external cells.

Before Eye decoding round-trip all 83 ranks in each active lane of widths 1,2,3 and EN/FI K verse (one-based lines 1110–1229 and 98–217 respectively, uppercase W004 letters and collapsed spaces, lengths 900–902). Test unit impulses on both sides, matrix inverses, and each actual payload position with the chart fixed. Mutations test dependence, without requiring the mutated panel to obey no doubles. Require all checks to pass. Use 99 N packets. Random seeded with big-endian SHA256 of W478|N|case for cases 1..99, natural panel order, redraw each payload from its original ranks until no doubles including the 66 seam. Preserve lengths and histograms. Repeat all selections. Compare maximum within-panel consecutive letters (including lowercase) or spaces over all 18 settings with inclusive plus-one tail, one contrast. Ties first by case then menu then panel then start. Keep literal spacing and punctuation. Read every distinct actual output and the entire strongest null setting. Require coherent EN or FI clauses on two panels and supporting continuation on a third under the same setting, independent exact replay of all panels and no comparable readable null. Stop on credible text. A run score alone cannot qualify. Completed failure means NOTHING for this menu only. Failed checks mean UNCLEAR, capped work UNKNOWN.

### Follow-up 1 — Preserve the opening tree and all equality patterns

Fixed 2026-12-12 01:06:11 UTC after reading the primary outputs. Replay all 100 packets with W004's CSV reader, closed-form decoding, a streaming run counter, and fresh N regeneration. Check all 1,800 score rows plus every retained text and the selected indices. In the first null the shared openings can disappear. As a sensitivity check, generate 999 additional independent common rank permutations fixing 66 (same SHA seed scheme with arm chart and cases 1..999, shuffle remaining ascending ranks). This preserves every equality, including shifted repeats, and no doubles, while disrupting numerical distances. Reapply the same 18-arm maximum, ties, strongest-null reading and exact re-encryption. Report its inclusive plus-one tail descriptively, without changing the primary rule or granting any new route to a lead. Check all-filler, boundary-tie and lowercase-only counter cases.

### Follow-up 2 — Are the particular spellings or three shears the limiting assumption?

Fixed 2026-12-12 01:07:41 UTC. The literal settings leave hundreds of nonletters. Test a necessary condition on complete triples only. Allow **every** fixed invertible linear mixing of the three ranks mod 83 after key addition. Each plaintext lane must then equal a nonzero linear projection of the ciphertext triple minus a shift. For each of the 83³−1 projected rows, partition by group clock mod 5, 6 or 7 (the three word lengths). Each bucket can be translated independently. Bound the unavoidable number outside any circular interval of 30 ranks (W004 capitals and space) or 45 ranks (all W004 letters and space, wrapping from o to A) by bucket size less its maximum circular occupancy. Sum bucket losses, take the minimum over nonzero rows for each period, then add all three period bounds. Dropping linear independence is a relaxation. Also allow independent shifts in each panel at each phase, or a common but otherwise arbitrary nonrepeating stream per lane indexed by t. For the latter use three times the single-lane bound. Give ragged cells free passes. Report analogous bounds with just the F/R/I inverse rows and best of six period assignments. Positive losses exclude only an all-in-interval source and quantify exceptions that even different word values or couplings must permit. No language judgement from these bounds, no key output, fit or plaintext selection. Compare the six orders' actual losses on complete triples against their bounds. Check synthetic known-matrix verse, wraparound and all-equal controls, and independently reproduce the aggregate bounds via a different occupancy algorithm. [W360](WORK_W360.md) used different names and routing and considered the distinct inventory of literal outputs. This test instead varies the entire linear mixing and relaxes the key schedule.

### Follow-up 3 — Remove the contiguous alphabet assumption

Fixed 2026-12-12 01:09:46 UTC. For the shared-period arm of Follow-up 2 allow an arbitrary common set of ordinary ranks. For a lane and period p, let S_i be the distinct projected values at phase i. Regardless of additive shifts, the union of phases i and j has at least U_ij = |S_i| + |S_j| − max_d |S_i ∩ (S_j+d)| distinct symbols. At least max(0,U_ij−m) positions in that pair are exceptions to any m-symbol inventory. Add over pairs and divide by p−1, rounding up. Also sum individual bucket excesses and take the stronger bound. For m=30 and 45, sum the minima by period over all projections and separately report the F/R/I bounds. A pure inventory needs at least max U_ij symbols for each lane. Nonzero scalar multiples permute residues and differences, so use all 6,973 projective rows, with first nonzero coefficient 1. Check with direct difference histograms independent of bit rotation and with small exhaustive shift/inventory controls. Only necessary conditions. No reconstruction of key values.

For the literal F/R/I couplings, sharpen the inventory test across all lanes together. An omitted set must have some translate in every projected phase complement. Test omitted subsets in increasing size anchored at zero (translation symmetry), with exact pruning if a subset has no translate in any required complement. Count normalized feasible shapes, stopping at first empty size per setting. Cap at 120 seconds per setting. A completed empty level k forces at least 84−k distinct plaintext ranks, even if the three words have arbitrary rank values. If capped, report UNKNOWN for that level. Replay via enumeration inside a smallest complement and independent translation tests. Validate on small finite instances with direct brute-force minima. Use complete triples only. Do not select any shifts or plaintexts.

### Follow-up 4 — What if sorting the ciphertext chart hid ordinary text?

Fixed 2026-12-12 01:14:03 UTC. Follow-ups 2–3 keep ascending input ranks. Now allow an arbitrary common bijection of the 83 ciphertext labels, keeping the actual word ranks. Use contradictions only, without finding a chart. On complete ciphertext triples (a,b,c), F makes a−c and c−b the first and third keyed ranks. R makes b−c and b−a the first and second. For each of these differences, two occurrences on the same unordered pair of glyphs constrain one unknown modular difference (up to sign). For any pair, at most the maximum depth among its 82 nonzero values can be satisfied. A loop has only difference zero. Sum deficits over disjoint occurrence bins. For I group by single glyph and allow any rank, also bound the number outside the union of possible keyed ranks via the least frequent glyphs that must be omitted by injectivity. Test W004 rank intervals [0,30), [0,36) and [−15,30) mod 83. For [0,w) also find the first w from 1 through 83 at which these contradictions vanish. A positive deficit forces at least that many exceptions among complete triples for **every** ciphertext chart. A zero deficit is inconclusive. Keep a conflicting pair or group as a certificate where possible. Replay via all-residue voting from closed forms and separately via inverse-matrix row masks, including reversed edges and loops. Check all settings on both verse streams under shuffled charts and on finite examples with known conflicts. Do not recover a chart or score its language.

### Follow-up 5 — Do the three named words explain the lack of doubles?

Fixed 2026-12-12 01:14:03 UTC. Isolate the source prediction of the same 18 encoders. With W004 ranks 0–29, count exact adjacent equality opportunities at both internal seams, the cross-group seam and both ragged tails, over the complete 210-group joint phase cycle. Use independent uniform rank variables on the involved groups, exhaustive 30³ counts per triple by the literal transform, histograms for independent adjacent groups, and independent modular convolutions for replay. Report structural zeros separately from source-dependent low rates. Check K natural verse at the actual nine payload lengths, all possible single-panel starting offsets within the fixed verse excerpts, clocks reset. Score whether any one order and direction can simultaneously avoid all doubles on a nine-panel draw of independent, uniformly chosen starts from the same language. Count the exact union across 18 via intersections of survivors' bit masks, replay via inclusion–exclusion or an independent subset transform. Test payload only, leaving the leading 66 seam unconstrained to favor the model. Compare a same-multiset random reorder of each source excerpt (99 per language, W478|verseEN or verseFI|case, cases 1..99). This is a finite source diagnostic, without any inference that the Eyes are sampled from K or additional route to a signal. Zero frequency excludes only those exact windows. Compare with [W360](WORK_W360.md) which used a different cipher. Do not use these data to select new settings.

### Follow-up 6 — Could a different naming of the letters hide just a few clauses?

Fixed after the full-panel bounds and before any local-window tests. Keep ascending ciphertext ranks, the same grouped inverses including ragged tails, six orders and three directions. Discard the first group in each panel for the window search only. Allow the same material letter to have any additive value everywhere, with no injectivity restriction. As a more permissive control give each position in each word a separate value (including the two Os of BLOOD). For the 30- and 45-rank circular palettes, find the maximum common length L of one uninterrupted in-palette window in each of 1, 2 or 3 distinct panels, over **all** independent starts. For each bucket a necessary condition is a common circular arc of the given width covering all inverse projections in the selected windows. Compare bit-set intersection with direct circular-gap tests at the passing and first failing lengths. Do not recover any key or retain candidate locations. Use full-verse plants and finite brute force on a small prime. Additionally bound total out-of-palette positions for any three length-24, 36 or 48 windows by summing the three pairwise minimum exception costs and dividing by two, rounded up. Relax the starts separately for each pair and compare to individual panel minima. Verify pair costs by direct rank counts and circular sweeps. These are deterministic necessary conditions, independent of the primary readability rule.

### Follow-up 7 — Does seeing an ordinary continuation identify the order and direction?

Before running the discrimination control, fix all 153 unordered pairs of different literal settings. Use supplied settings only on synthetic data. With W004 capital letters and spaces as input, how often does a wrong arm also admit a capital-and-space reading? For every ordered pair and all possible single-panel starts in both K excerpts, encrypt under the first arm, check under the second. Tabulate the number of windows per panel that stay in the palette after the first group, with and without a no-double payload filter. Count support separately for same-direction and changed-direction pairs, and require a positive count at every panel length for nine-panel possibility with independent starts. Independently replay the classifications via the affine composition of the two maps. Do not equate palette with language or grade synthetic gate recovery.

Separate any source-specific result from a finite-domain ambiguity proof. For each unordered pair and actual length, decide whether any ciphertext payload free of adjacent doubles has both full inverses in ranks 0–29, and the minimum Hamming distance between these two plaintexts if so. Use all 30^n inputs per group (n=1,2,3) and dynamic programming retaining the previous last ciphertext rank. Ignore the marker seam as in Follow-up 5. Verify by exchanging the two settings with a separate encoding path, plus exhaustive short messages. With all nine bodies independent, sum the minima, or mark infeasible if any length fails. A zero sum means the same text can be common to both maps. A positive finite sum means the two ordinary texts must differ, while alphabet and repeat checks alone cannot tell them apart. These are counts or feasibility checks only. No natural-language attribution.

### Follow-up 8 — Locate the obstruction between different directions

After the synthetic ambiguity split, fix a sharper local test. At each of the 210 group phases and all 153 setting pairs, test whether the same complete ciphertext triple admits two in-palette inverse triples. Use capitals and space first, with or without the two internal no-double restrictions. For the constrained version repeat with all W004 letters and space. Cross-group seams are relaxed. Check by traversing the first setting's in-palette input triples and reversing the two roles. Independently test phase obstructions from opposite differences for F versus R. Count zero-intersection phases per pair, first post-primer zero, and longest cyclic stretch of potentially confusable groups. At the observed panel lengths count fully impossible groups after group zero, ignoring tails. Each such group forces at least one exception across two readings. Identify phases which force separation for every order pair in a direction comparison. Failure of this necessary test rules out simultaneous in-palette readings there, while nonzero overlap alone cannot establish sustained language or even seam compatibility.

### Follow-up 9 — Would actual feedback from the previous group change the obstruction?

After the local tests, fix an extension that distinguishes within-group shearing from feedback across groups. Keep each F/R/I encryption matrix M, but allow C_t = M(P_t + K_t + H C_(t−1)) mod 83 with **any** constant three-by-three matrix H. This includes any fixed linear contribution added outside M by absorbing M inverse. Allow arbitrary initial triples by dropping the first group in each panel. Use complete triples only. For each distinct row of M inverse, enumerate all 83³ previous-group rows without keeping minimizers. Reuse Follow-up 2's circular-interval lower bounds on exceptions for periods 5,6,7, as well as common unrestricted clock shifts. Sum independent row minima and minimize over the six orders, separately by mode. Compare zero feedback on identical spans and per-panel shifts. A positive bound rules out an entirely in-palette source for the named feedback family. No inferred H or candidate plaintext. Require two complete occupancy routes (direct histograms and an independently grouped sweep or interval-event count), zero-feedback comparison and synthetic translated verse witnesses with dense previous-group feedback. This extension addresses the most immediate interpretation absent from the queue's strictly local formula.

### Follow-up 10 — Check influence on admitted physical inputs

The primary impulses hold the chart fixed and can introduce doubles. Before the final physical audit, require independent writing of the forwarded triples back to every original physical row for every actual readout, including the frame, indicator and staggered row tails. At each payload location enumerate all changes of exactly one of its three base-5 pupils to another legal digit that preserve the 83-symbol chart and adjacency including the indicator seam. Check the exact changed block, the untouched blocks and the forwarded physical delta under every setting. If a location admits no such edit, report that constraint and test the first legal chart-preserving whole-glyph substitution there. Test rejection of a changed fixed indicator. These are replay checks only. They cannot qualify a language result.

## What was run

From the repository root with Python 3.9.6 (standard library) and the existing Apple clang++ 21 toolchain. Use `sh scripts/work/W478/build.sh interval pairs holes doubles windows discriminate phase feedback` and `python3 -B scripts/work/W478/NAME.py` for each row below, in order. The build helper places binaries under ignored `generated/work_W478/`. The C++ programs take their inputs from their corresponding Python drivers. The 15 result files total 352,763 bytes. The largest is 123,643 bytes. [Source directory](../../scripts/work/W478/) · [Receipts](../../results/work/W478/). Elapsed seconds below include each final driver's validation, exclude builds, and can overlap.

| NAME | Scope | Seconds |
|---|---|---:|
| trial | 18 settings × 100 packets × 9 panels | 19.20 |
| verify | Primary replay plus 999 common permutations | 76.82 |
| interval | 571,786 nonzero rows, two algorithms | 154.47 |
| pairs | 6,973 directions × 3 periods | 5.24 |
| holes | All 18 settings, two exact enumerations each | 14.71 |
| chart | 18 settings, three profiles and width thresholds | 6.30 |
| doubles | 18 settings, two excerpts and 198 shuffles | 700.28 |
| windows | 72 variants, 3 panel counts and 3 lengths | 126.33 |
| discriminate | 153 finite pairs, 306 ordered verse pairs | 8.46 |
| phase | 153 pairs × 210 phases × 3 profiles | 5.34 |
| feedback | 8 projections up to sign × 571,787 rows, twice | 1211.73 |
| physical | Forward physical replay and legal edits | 96.47 |

The independent replay initially included the last four ASCII punctuation marks beyond W004's cutoff, then passed a string to W004's Path reader. Its preflight checks stopped both attempts. The corrected replay uses the same W004 alphabet and paths as the primary. A first direct Python intersection-counting pass in doubles was stopped for speed during the English shuffles. Its completed English natural count agrees exactly with the final method, which intersects bit vectors of starts for the independent check. Same settings and samples. A process-status diagnostic was denied by the sandbox. Only the worker's own calculation was interrupted. The clang++ wrapper could not cache in the system temp directory, so builds use the installed compiler directly with local temporary storage.

## Results

### Literal outputs and Follow-up 1

I read all 162 distinct panel strings from the 18 settings in [read.json](../../results/work/W478/read.json) plus the complete winning settings from both nulls ([verify.json](../../results/work/W478/verify.json) includes the second). No coherent clause on even one panel. Shared opening fragments recur, as expected from equal ciphertext groups and reset clocks. For example BWSF starts six panels with `MOI`, then immediately breaks into incompatible continuations. The strongest run has no word break. Offsets below are payload-relative. The first three letters in a tag give the material order, the fourth the coupling.

| Packet | Setting | Panel and run | Text | Inclusive tail after maximizing |
|---|---|---|---|---:|
| Eye | BWSF | E5 [78,93) | `gcQQIVadÖRRMUET` | — |
| Eye tie | SWBF | E5 [77,92) | `bgcQJIÖkdSDRÅDE` | — |
| N 53 | SBWI | W1 [65,87) | `mZLg EVPDQCUnÅjKhQUhFh` | 41/100 |
| Chart 88 | SWBF | W3 [87,113) | `W jfZFmYGXSCLlWKLÅBHEÅUXÖN` | 425/1,000 |

The primary comparison uses a single maximum across the entire menu. The second tail checks sensitivity to preserving every equality. Neither supplies language evidence. Across the six orders, letters and spaces occupy 541–573 of 1,018 cells with F, 555–592 with R and 540–573 with I. The alphabet includes lowercase a through o. [All scores](../../results/work/W478/scores.json) give length, panel, start, uppercase-plus-space count and all-letter-plus-space count.

The two carriers agreed on all 1,036 raw cells. Removing nine external cells and nine indicators gives lengths 97, 101, 116, 100, 135, 122, 117, 118 and 112. These make 336 complete triples, four one-cell tails and three two-cell tails. All 108 K round trips, 8,964 rank cases, 17,928 synthetic impulses and 18,324 actual position impulses passed. Forward products in row notation were F = (211,110,111) and R = (101,111,011). The two-cell product in both directions is (10,11), the singleton identity. Thus an impulse can affect other coordinates of its group only. [Matrices and counts](../../results/work/W478/summary.json). Both implementations regenerated all 1,800 primary scores, including ties and offsets, and the second checked another 161,838 panel re-encryptions.

### Follow-ups 2–3 — Necessary counts on complete triples

Each entry is a lower bound on exceptions among 1,008 cells for **30 / 45** ordinary ranks, minimized separately. Periods 5, 6, 7 occur once each. The clock column replaces all periods by unrestricted aligned shifts shared across panels. The last column also removes the requirement that ordinary ranks be consecutive, keeping the shared periods.

| Coupling | Shared periods | Panel-specific shifts | Common clock | Arbitrary ordinary inventory |
|---|---:|---:|---:|---:|
| F | 489 / 321 | 311 / 148 | 321 / 154 | 199 / 63 |
| R | 485 / 312 | 307 / 145 | 297 / 141 | 199 / 63 |
| I | 500 / 315 | 320 / 142 | 326 / 152 | 187 / 53 |
| Any fixed invertible matrix | 412 / 241 | 239 / 86 | 240 / 87 | 170 / 36 |

[Histogram and sorted-window replay](../../results/work/W478/interval.json) agree. The translation-invariant pair calculation needs at least 56 distinct ranks even under arbitrary fixed invertible mixing. Its two union calculations agreed throughout, with 224,750 tiny comparisons passing ([pairs](../../results/work/W478/pairs.json)).

For F/R/I the joint omitted-set test is stronger. In 17 settings eight ranks can be omitted but nine cannot. In BSWI two translation classes of nine omitted ranks survive and none of ten. Hence the exact minimum inventory under independent word-position translations is **75 in 17 settings and 74 in BSWI**, on complete triples. This gives independent values even to identical letters. For completeness, each search grows subsets by adding successively larger elements. The smallest integer rotation of a bit mask has a largest cyclic gap at its end. Deleting its highest element strictly enlarges that gap, so the prefix remains canonical. One method intersects allowed anchors, the other forms extensions inside translated complements and checks the gap sequence. All shape counts agree including 120 small prime examples checked by brute force. No cap reached. [Shape counts](../../results/work/W478/holes.json)

### Follow-up 4 — What survives an arbitrary input chart

| Coupling | Exceptions [0,30) | [0,36) | [−15,30) | First width with no local contradiction from zero |
|---|---:|---:|---:|---:|
| F | 13–22 | 3–9 | 0 | 70–77 |
| R | 11–19 | 2–8 | 0–1 | 37–41 |
| I | 230 | 170 | 93 | 60 |

Ranges span six orders, with two tested lanes per full group in F/R and all three in I. For example W3 payload [24,27) has equal outer glyphs, forcing F's first keyed rank to zero under every bijection. At t=8 the three possible key ranks are 14, 7 and 11. The corresponding plaintext would need 69, 76 or 72. In R a different contradiction arises in BWSR. E1 and W1 payload position 37 and E2 position 67 use opposite orientations of the same pair (sorted ranks 21 and 70). Their positive keyed values are at most 33 and 36, too small to sum to 83. Both deficit calculations agreed, including shuffled chart positives and 1,080 small chart checks. A width at which the test falls silent need not admit a global chart. [Witnesses and bounds](../../results/work/W478/chart.json)

### Follow-up 5 — No-double behavior

Write x,y,z for plaintext plus key, each between 1 and 53 before shearing. R produces (x+z,x+y+z,y+z). An internal double would need y=0 or x=0 mod 83, both impossible. F gives (2x+y+z,x+y,x+y+z), so its second seam is protected by z but its first can collide when x+z=83. A coupled two-cell tail cannot double internally. No mode protects the join to the next group. Over the uniform phase and rank census, F's first seam doubles 0.263–0.579% of the time. At consecutive complete-group joins the rates are 1.161–1.189% for F, 1.708–1.866% for R and 2.375–2.474% for I. Literal enumeration and modular convolutions agreed on all 108 counts, including joins to short tails.

K contributes 3,654 English and 2,650 Finnish characters, with 31,877 and 22,841 starts respectively summed over nine lengths. The following are exact proportions of independent starting tuples avoiding every payload double under **at least one common setting**, with all 18 reconsidered in every shuffle.

| K excerpt | Original | Median of 99 shuffled excerpts | Shuffled range |
|---|---:|---:|---:|
| EN | 6.7021% | 3.6466% | 2.9677–4.1227% |
| FI | 4.6513% | 4.5382% | 3.7499–5.2671% |

[Counts by setting, exact numerators and denominators](../../results/work/W478/doubles.json). The independent bit-vector intersections and the superset transform agreed. This control uses no opening tree constraint, no indicator seam and no assertion about the actual source. A property that holds inside R triples need not hold for an entire packet.

### Follow-up 6 — Post-primer windows

The first three columns are the longest common length that passes the arc test on one, two or three different panels. The last three columns bound exceptions across **three** independently placed windows, each of the indicated length. Entries are minima from single-panel costs / stronger pair costs. Columns optimize separately over the 18 settings.

| Shift sharing and palette | One | Two | Three | 24 | 36 | 48 |
|---|---:|---:|---:|---:|---:|---:|
| By word position, 30 | 44 | 24 | 20 | 0 / 2 | 2 / 11 | 10 / 24 |
| By word position, 45 | 67 | 45 | 33 | 0 / 0 | 0 / 0 | 0 / 5 |
| By letter, 30 | 31 | 21 | 19 | 0 / 5 | 7 / 17 | 16 / 31 |
| By letter, 45 | 54 | 34 | 29 | 0 / 0 | 0 / 4 | 1 / 11 |

Every interval and start is post-primer, with the original phase retained. Each pair charges each panel at most once, so the sum over three pairs counts each exception twice before division. Different pairs can relax to different starts. Positive lower bounds survive this relaxation. Sixty finite seven-rank tests and 72 supplied verse cases passed, with all arc and cost boundaries checked twice. [Window results](../../results/work/W478/windows.json)

### Follow-ups 7–8 — Can an ordinary reading occur under a wrong setting?

Across 16,743,708 ordered cross-setting K window checks, none of the wrong settings kept a complete post-primer continuation within ranks 0–29, even before imposing no doubles. The affine composition agrees. But on general 30-rank input, all 45 pairs sharing the same coupling admit ciphertexts with no adjacent doubles and two in-palette plaintexts. Their minimum total Hamming distances range from 644 to 994 of 1,018. All 108 pairs changing coupling fail simultaneously on each length. This is a distinction between the finite K excerpts and the broader rank domain. The two directions of the dynamic program agreed at every boundary, and nine four-cell examples matched direct enumeration of 810,000 inputs each. [Per-pair counts](../../results/work/W478/discriminate.json)

At phase 1, for example, F requires c−b and R requires b−c to be keyed ranks. The letters L, H, I have ranks 11, 7, 8. Both differences must be positive and at most 40, so their sum cannot vanish mod 83. The phase census gives the following ranges across 36 order pairs per comparison. Allowing internal doubles gives exactly the same disjoint phases in the 30-rank test.

| Modes | Disjoint phases of 210 | First disjoint t after zero | Longest cyclic stretch with overlap | Forced exceptions across both readings, post-primer full groups |
|---|---:|---:|---:|---:|
| F and R | 80–168 | 1 | 2–4 | 133–271 |
| F and I | 66–155 | 1–3 | 2–11 | 107–239 |
| R and I | 42–100 | 3 | 5–14 | 64–154 |

With the 45-rank alphabet every phase admits a common triple for every pair, even excluding both internal doubles. That need not give a valid chain across group boundaries. [Forward sets and independent inverse-mask check](../../results/work/W478/phase.json)

### Follow-up 9 — Cross-group feedback

On 327 complete post-primer triples (981 cells), the table gives 30 / 45 exception bounds. Each row with H=0 is measured on the same positions. H is fixed across all panels. In the last column the key contribution at each group clock is arbitrary and common across panels. No periodicity or distinctness constraint is imposed in that column or in Follow-up 2's clock control.

| Mode | Shared periods | Panel-specific shifts | Common clock |
|---|---:|---:|---:|
| F, H=0 | 484 / 316 | 299 / 137 | 321 / 154 |
| F, any H | 400 / 232 | 226 / 79 | 237 / 90 |
| R, H=0 | 478 / 309 | 297 / 137 | 297 / 141 |
| R, any H | 397 / 229 | 227 / 80 | 238 / 91 |
| I, H=0 | 491 / 312 | 307 / 136 | 326 / 152 |
| I, any H | 397 / 224 | 227 / 79 | 228 / 88 |

The third inverse row of F is the negative of the first of R. Negating the projection permutes the feedback rows and reverses the circular interval without changing its width. This leaves eight enumerations per route. All 108 lane controls with dense known feedback passed. [Individual projection bounds](../../results/work/W478/feedback_rows.json) · [Combined bounds](../../results/work/W478/feedback.json)

### Follow-up 10 — Physical check

All 162 readings reproduced the complete physical rows independently. Every payload location had at least one chart-preserving, no-double single-pupil intervention. The 25, 5 and 1 place values admitted 2,351, 3,689 and 3,908 changes respectively. All 179,064 setting-by-edit checks had exactly the predicted text changes and forwarded glyphs. All 738 changed indicators failed the framing rule. [Physical checks](../../results/work/W478/physical.json)

## Limits

The literal result uses three spelled English names, a particular assignment of numeric ranks, per-panel resets and the three specified coupling choices. The source documents material names. It supplies no evidence that the game enciphers text by these operations. The exact bounds each change specific assumptions. For example, an arbitrary ciphertext chart in Follow-up 4 keeps the literal key ranks, whereas arbitrary shifts in Follow-up 3 keep the sorted chart. They cannot be combined to claim both freedoms at once. Punctuation and digits may be intentional. Exception counts and support sizes do not define readability.

No fitted Eye key recovery, recovery gate, or fresh held-out claim. The synthetic ambiguity and source controls describe the model only.

## Next

I stopped before the hour because the literal test and all ten follow-ups were complete and I found no remaining distinct question within W478. The local menu, alternative ordering of its steps, word-position and letter-sharing relaxations, chart dependence and the immediate linear feedback extension have been tested. Further literal keys or nonlinear state updates would need a separate reason to choose them.

WORK_SUMMARY id=W478 verdict=NOTHING readable=no gate=none eye_data=yes minutes=45
