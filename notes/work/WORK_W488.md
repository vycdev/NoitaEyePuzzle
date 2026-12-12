# W488 — Try the cancelled game title as a self-keying primer (Codex worker, GPT-6, 2026-12-12T02:41:40Z–2026-12-12T03:35:39Z UTC)

## Result

Neither SANGUINARIUM nor SANGUISEXSANGUIS produced sustained English or Finnish under the mixed shift or its two decoys.
All 12 readings replayed exactly. The longest run of letters and spaces was 16, matched or exceeded by 24 of 99 shuffled packets.
All 12 used every rank after three primer lengths. No three panels contained 24-cell late windows within the 55-symbol set and three total exceptions.
Even allowing arbitrary linear weights on the three feedback terms, the late text needs more than 45 distinct ranks under either title pattern.
This closes the stated literal menu and a restricted-alphabet extension. Other ciphers and larger inventories remain open.

## Test as fixed before running

Fixed 2026-12-12T02:42:52Z. Use [Batch 23 E/K/N/L](IDEA_QUEUE.md#batch-23-2026-12-11t230131z-ranking-job-by-worker-1), with the specific L count overriding N and N seeds overriding the general seed. [Gather 2218](../gather/GATHER_2218.md) and [check 2218](../check/CHECK_2218.md), F2218-12/13, support the struck title and the label's attribution to Anna. The raised mark is disputed. Neither the label nor sheet establishes a cipher. Targeted IDEAS and research-map searches found no match for either joined primer or mixed/hybrid autokey by those names. Earlier lag-one LUMIKKI alphabet plaintext autokey controls in IDEAS use a scalar primer. [W004](WORK_W004.md) used a repeated keyword clock. Here both literal strings and the two feedback lags are fixed. Use [W326](WORK_W326.md) for the distinction between changing output and changing score.

Reconstruct triangles from JSON rows via corpus.py and cross-check CSV digits and values in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Use ascending ranks of all body values after raw index 0. Keep raw c0 and body 66 outside arithmetic. Reset t=0 at raw index 2 per panel. W004 alphabet is A–Z, ÅÄÖ, space then remaining printable ASCII in code order up to 83 total.

In order use SANGUINARIUM and SANGUISEXSANGUIS, sign s=+1 then −1, feedback M,P,C. Encrypt c[t]=shift+s*p[t] mod 83. For t<m use primer rank t. Later M uses p[t−m]+c[t−1], P uses p[t−m], C uses c[t−m]. M is the hypothesis, P and C are decoys. Verify chronological inversion by m residue histories supplied observed prior ciphertext, then independently regenerate ciphertext without observed history and restore both external glyphs.

Before Eye decoding round-trip the first 900 normalized letters/spaces of each K verse stream (W478 verses) and full ranks across all phases and generations in each arm. Add one to the last primer rank at decryption. Expect differences at m−1 then every m through and beyond 3m in M/P, only m−1 in C. Separately pulse each payload ciphertext cell by one on the fixed chart and require exact change locations and residues, including the last primer ciphertext position. These are arithmetic probes without adjacency filtering.

For each of 99 N packets seed Python Random by big-endian SHA256(W488|N|case), decimal cases 1–99, shuffle a fresh copy of each payload until no adjacent equalities including the 66 seam. Maximize uninterrupted letters (including lowercase) or spaces within one panel over all 12 settings per packet. Ties go to earliest case, setting, panel, start. One inclusive plus-one upper tail at .05. Read every distinct actual output and the entire winning null setting. Require coherent EN or FI clauses on two panels and supporting continuation on a third with readable material beyond 3m on each, exact replay and no comparably readable null. Report any such reading even if the run diagnostic misses. A score alone never qualifies. A decoy reading would pertain only to that decoy. No qualifying reading with passing checks means NOTHING for this menu. A failed check means UNCLEAR. No fitted key, held-out claim or recovery gate.

### Follow-up 1 — Preserve the shared openings

Fixed before the second null. Independently replay the original N draws from CSV with manual Fisher–Yates, verify all maxima, all actual texts and the winning packet by unrolling the linear recurrence and counting with a streaming counter. Repeat the 12-way maximum on 999 global rank permutations fixing 66 (SHA256 W488|labels|1 through 999), preserving all equality patterns, header sharing, no doubles and pooled count spectrum. Read the entire strongest setting. This sensitivity check cannot promote a score and earns no separate detection claim.

### Follow-up 2 — Does the recurrence force a large alphabet?

Fixed before computing bounds. Retain the sorted ciphertext chart and the six recurrences per length. Test whether any common primer could use at most 30 distinct plaintext ranks anywhere in the combined payloads (normalized bilingual verse) or even 45 (W004 letters and space). Do not solve for or select primers. M/P divide into m residue classes. Within a class a change of primer translates the zero-primer ranks by a constant per generation parity, constant across both parities for s=−1. For C use the fixed tail alone. Bound union size below by the largest single set and by the largest minimum union of three sets under arbitrary independent translations. For the latter allow even and odd sets to move independently, normalize one translation away and check every pair of shifts. Separately pool occurrences of identical primer letters first, relaxing their numeric values but preserving repetitions. Report full and t>=3m bounds. Failure to clear a threshold is inconclusive. Independently check certificates by counting holes via set intersections and replaying relative ranks from ciphertext differences. Demand bounds no larger than known supports on EN/FI plants. These are necessary conditions only, no statistical or readability test.

### Follow-up 3 — How many exceptions are unavoidable?

Fix the late region t>=3m. With Follow-up 2's relaxed independent translates, take M/P groups sorted by decreasing distinct count then tag, and form disjoint batches of five (final batch can be shorter). For each batch certify the least possible size of its union over all translations. Use bitsets, fixing one group and pruning branches only if already large enough. A batch needing D ranks forces at least max(0,D−k) occurrences outside any k-rank inventory. Sum across batches. Strengthen this by repeating at each multiplicity level (sets of ranks present at least j times within a group), using disjoint occurrence layers. Test k=30 and 45, both primer patterns and unrestricted common primers. Also retain the maximum single-batch width, testing whether late 45 remains possible in the two weak length-16 positive-sign cases. For C use the actual late histogram. Require a second implementation to verify all per-batch lower bounds, and zero required exceptions on normalized verse. No rank identities, optimal shifts or Eye keys will be proposed. Any positive count rules out strict containment only.

### Follow-up 4 — Could different feedback weights rescue a title?

Keep the two letter repetition patterns and lag m. Let q be any invertible affine relabelling of plaintext ranks, allowing any ordinary inventory of size 30 or 45. During the primer let q[t]=c[t]+u[letter]. Then q[t]=c[t]−b c[t−1]−d c[t−m]+r q[t−m]+f, all mod 83. Test both r=±1 and all b,d,f, including both prior ciphertext taps jointly. This includes affine ciphertext charts after normalization. For r=−1 the intercept is constant by parity and drops out inside a group. For r=1 it causes a generation drift, so keep all 83 values. In the late region measure distinct ranks per primer letter (also split parity when r=−1). Use the largest group and the sum of group excesses above each capacity. If the largest is <=45, test every pair under all relative translations, taking the strongest lower bound up to the decision at 46. No fitting or plaintext selection. Count survivors at both capacities. Verify the decision independently via explicit expansion and complement sets, and check normalized K examples including nonzero taps/intercept. Passing is only compatibility with the relaxation. This follow-up tests the common primer assumption across panels.

### Follow-up 5 — Unrestricted lagged plaintext coefficient

Allow r=0…82, keep d=0 and test b=1 first (the proposed mixed shift), then b=0 and the other 81 b values. Keep f free. Use only t>=3m. Give every (primer letter, generation number) its own independent unknown translation, since the true primer term and intercept are constant there. This even relaxes to arbitrary additive corrections by letter and generation. Form sets of ranks by the zero-offset recurrence. Sort by descending cardinality, then generation and letter. Check if these sets can fit inside 30 or 45 arbitrary ranks up to independent translations. Fix the first set by global translation. Recursively union shifted sets in order and prune above capacity. Stop at a compatible relaxation or exhaustion. Cap at 20 million partial unions expanded per case and 600 seconds per stage, mark caps UNKNOWN. Use only containment decisions. Verify exclusions by independent common-hole intersection and different rank calculation. Check known feasible alignments of normalized bilingual verses for every r with b=1, and small finite exhaustive comparisons. No working key is searched for or exported.

### Follow-up 6 — Close the joint coefficient gap

Combine Follow-ups 4 and 5 at k=45. Cover all three free coefficients b,d,r in 0…82 with arbitrary letter-by-generation additive terms on the two title patterns, testing late support alone. Reuse Follow-up 5 for d=0. For d=1…82 compute q[t]=c[t]−b c[t−1]−d c[t−m]+r q[t−m] after zero primer offsets. Use the same independent-translation relaxation, union and common-hole checks, with vectorized bit counts if available. A certified failure at 45 also fails at 30. A compatible set system by itself earns no lead. Cross-check all d=0 decisions where completed, finite boundary controls and EN/FI supplied offsets with both taps active. Two single-thread workers maximum, 20 million expanded partial unions per route per tuple and 65 minutes per worker or the item deadline less 15 minutes, whichever comes first. Preserve partial counts and mark anything incomplete UNKNOWN.

### Follow-up 7 — Could just three panels contain clean passages?

Return to the twelve stated feedback rules. The nine-panel union need not describe each local passage. For each of the 84 panel triples, allow independent window starts at or after 3m. Test lengths 16, 24, 32, 40 and 48, skipping triples too short. Test the 30 uppercase letters/space ranks, all 45 letter/space ranks, and those 45 plus punctuation (ASCII codes 46,44,33,63,58,59,39,34,45,40). For each palette allow 0 or 3 out-of-palette cells in the three windows combined. These are deterministic thresholds for containment, not definitions of readable text. Even let the numeric primer assignment vary, keeping equal letters tied across the three panels. Test only a necessary condition by relaxing the two generation parities to independent translates for s=+1. For C use its fixed tail. Compute contradiction counts by empty intersections of allowed translates with up to the stated number of deletions. Stop on the first unrefuted window triple per panel triple. No alphabet, key or text from a compatible relaxation will be extracted. Confirm every decision with a separate histogram method or an equivalent independent conflict check. Test matched supplied-key verse positives and exact budget boundaries. Caps at 300 seconds per route leave unfinished cells UNKNOWN.

### Follow-up 8 — Link the alternating generations

The wide-palette length-48 survivors in Follow-up 7 all have positive sign. For the same fixed grid and decision rule remove just the independent-parity relaxation. A given letter must shift all its even generations together and its odd generations by the opposite amount for s=+1. Use opposite rotations of the allowed-domain bitsets and an independent histogram over mirrored intervals from the literal origin. No shift choice or plaintext reconstruction. Require the previous compatible sets to contain the new ones, equality in all unchanged arms, and the same plants, boundary checks and time caps. Count any surviving triples only as compatibility. Also give the number of triples passing for the actual fixed primer with no shift freedom, independently recomputed from the saved literal transcripts.

### Follow-up 9 — Robustness to single-cell errors

The linked check closes both 48-cell decoy survivors. Test whether the local fixed-primer result depends on perfect transcription. Keep the 55-symbol palette with three total exceptions and the five lengths. Allow one wrong primer cell shared across panels, one wrong payload ciphertext cell per panel, and both together, all on the fixed rank chart. For each disturbance, forgive **every** influenced output cell, allowing independent arbitrary repairs there. Count all 84 triples per arm that can meet the condition under this optimistic bound. A contradiction is reliable even for interacting errors because the inverse is affine. A survivor establishes nothing about realizable corrections. For each residue, the earliest allowed ciphertext pulse covers all later pulses in that residue under M/P (including the t=m−1 boundary). Under C enumerate the separate one- or two-cell supports. Verify against direct changed-ciphertext and changed-primer decodes, testing all pulse locations. Cross-check the zero-error counts against Follow-up 8. Use both K languages with one primer mutation and one ciphertext mutation per panel and require the true traces to cover all damaged cells. No search for replacement ranks, corrected outputs or language score.

Correction before any fault-window counts, 2026-12-12T03:33:02Z. The first implementation stopped at a failed dominance assertion after the plants. For j<m−1 the adjacent ciphertext term at j+1 is still in primer time. Its pulse cannot start a second strand. Use j=m…2m−1 as representatives and compare supports restricted to t>=3m, where each is maximal for its residue. Check every position for inclusion and replay without the reduction. No alteration to the window or error budgets.

## What was run

Run from the repository root with Python 3.9.6, standard library, and the installed C++17 compiler. The literal screen reuses [W478](../../scripts/work/W478/trial.py) for the W004 alphabet, K verse normalization, carrier and score, and the [W004 CSV digit reader](../../scripts/work/W004/replay.py) for verification. The verse inputs start on lines 1110 and 98 of the named English and Finnish editions, respectively, with 120 lines per edition. Uppercase, retain A–Z, ÅÄÖ and space, collapse whitespace. [W088](WORK_W088.md) had different Kalevala primers and a single plaintext feedback term. [W307](WORK_W307.md) split the input into orientation streams. Neither specifies the cancelled titles and mixed shift tested here.

[Scripts](../../scripts/work/W488/) and [receipts](../../results/work/W488/) use these commands. Compiler products are disposable. The initial compiler wrapper reported a denied xcrun cache write but produced the unions executable. A direct compiler invocation without the SDK failed to locate iostream. The following explicit SDK setting avoids the wrapper and supplies the headers.

```sh
src=scripts/work/W488
bin=generated/work_W488
mkdir -p "$bin"
export TMPDIR="$PWD/$bin"
python3 -B "$src/screen.py"
python3 -B "$src/recount.py"
for name in unions layers weights generations joint windows
do
  /Library/Developer/CommandLineTools/usr/bin/clang++ \
    -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk \
    -O3 -std=c++17 -fno-modules "$src/$name.cpp" -o "$bin/$name"
done
for name in support layers weights generations
do
  python3 -B "$src/$name.py"
done
python3 -B "$src/joint.py" 0 &
first=$!
python3 -B "$src/joint.py" 1
wait "$first"
python3 -B "$src/windows.py"
python3 -B "$src/linked.py"
python3 -B "$src/faults.py"
```

| Stage | Work | Elapsed seconds excluding compilation |
|---|---|---:|
| screen + history | 12 settings × 9 panels × 100 packets, plus plants and pulses | 6.01 |
| recount | Reconstruct N, new label null, repeat maxima | 60.11 |
| support + unions | 48 Eye bounds and 96 verse bounds | 4.64 |
| layers | 322 Eye batches and 3,430 verse batches | 4.64 |
| weights | 1,157,352 coefficient classes and 32 plants | 23.00 |
| generations | 13,778 classes at both capacities, 332 plants per stage | 1.65 + 1.40 + 86.82 |
| joint | 1,143,574 classes, two simultaneous workers | 2,199.12 and 2,197.84 |
| windows | 30,240 triple decisions, two routes | 4.20 + 5.02 |
| linked | 30,240 linked, then 30,240 fixed, two routes | 3.87 + 3.99 + 1.87 + 1.53 |
| faults | 5,040 setting × triple × length checks under four error allowances | 65.07 |

## Results

### Literal readings

The nine payload lengths were 97, 101, 116, 100, 135, 122, 117, 118 and 112, totaling 1,018. Both external glyphs survived on every panel. The chronological inverse, independent strands, self-contained FIFO encoder and expanded inverse agreed. The 108 Eye re-encryptions reproduce all 12,432 raw values including framing. I read all 108 panel texts and both nine-panel null winners in full. There were no coherent clauses or later continuations in either language. [All literal texts and shuffled winner](../../results/work/W488/screen.json) · [Label-permutation winner](../../results/work/W488/labels.json)

Here + means c=shift+p and − means c=shift−p. Each run column gives the maximum across nine panels. The last three columns count late cells outside all W004 letters and space, out of 694 cells at m=12 or 586 at m=16. Every setting used **all 83 ranks** in that late region.

| Primer length | Sign | M run | P run | C run | M outside | P outside | C outside |
|---:|:---:|---:|---:|---:|---:|---:|---:|
| 12 | + | 9 | 11 | 10 | 312 | 324 | 331 |
| 12 | − | 16 | 9 | 7 | 312 | 300 | 318 |
| 16 | + | 8 | 14 | 11 | 269 | 266 | 264 |
| 16 | − | 15 | 8 | 9 | 272 | 262 | 251 |

The strongest Eye run was `ReKÅMjÅdFehWlIDb` in E3 payload [64,80), SANGUINARIUM, reciprocal M. In N, 24/99 maxima reached 16, inclusive p=25/100=.25. Draw 8, additive M at m=16, gave 25 in E5 [81,106), `ZXQnÅbiAbRÅL PYnRfDKEVLin`. Follow-up 1 gave 235/999 at least 16, inclusive .236. Draw 511, additive C at m=16, gave 27 in E3 [26,53), `AnlaPBM hiFZmWACONEGZgAcOXN`. These rank comparisons include the whole 12-way selection and do not test language comprehension.

All 24 supplied-key verse plants and 1,992 full-rank sequences passed, rotating each of the 83 ranks through every position in five primer lengths in each direction per setting. The last primer error moved 75 of 900 characters through index 899 at m=12 and 56 through 895 at m=16 under both M and P, only one under C. At generation g the difference is (−s)^(g+1) mod 83 for M/P. Ciphertext errors are distinct. All 12,216 unit pulses matched the predicted change vector. A pulse at j drives j+km by s(−s)^k in M/P. In M it also drives j+1+km with opposite sign if j+1>=m. C changes only j and j+m within range by s and −s. Thus a primer-error test alone cannot tell M from P.

### Follow-ups 2 and 3 — Supporting alphabet and exceptions

For each strand, subtract two candidate plaintexts produced with the same ciphertext but different primer ranks. The later difference is −s times the earlier difference one period back. Consequently pooled cells of the same residue and parity shift as one set. Repeated title letters permit pooling across residues. The checks allow the sets to shift independently, so failure also applies when their true shifts are linked.

For three sets, fix one by global translation, enumerate the 83² relative shifts and take the smallest possible union size. The maximum over triples is a lower bound. Independently count the largest common complement intersection for the certificate. For the occurrence bound, put the j-th occurrence of each rank in its group into layer j. A batch in one layer requiring D distinct ranks forces at least D−k exceptions when D>k. Batches and layers use disjoint cells, so these lower bounds add even if the same exceptional symbol recurs. The reversed complement search verifies that one more common hole is impossible.

Each pair below gives **free common primer / same title repetition pattern**. The first two columns are three-set bounds. The next three are late five-set batch bounds. They are separate valid lower bounds and need not improve monotonically across different partitions. C has all 83 ranks in its fixed tail. [Three-set certificates](../../results/work/W488/support.json) · [Batch certificates](../../results/work/W488/layers.json)

| Rule | Full width | Late width | Late batch width | Outside any 30 | Outside any 45 |
|---|---:|---:|---:|---:|---:|
| 12 + M | 58/73 | 52/68 | 59/72 | 117/110 | 43/56 |
| 12 + P | 57/74 | 51/68 | 60/72 | 117/105 | 43/56 |
| 12 − M | 73/80 | 67/78 | 72/78 | 119/119 | 61/70 |
| 12 − P | 71/80 | 66/77 | 70/78 | 113/113 | 58/67 |
| 16 + M | 48/75 | 38/69 | 46/70 | 67/90 | 1/43 |
| 16 + P | 48/72 | 39/66 | 47/69 | 70/90 | 2/41 |
| 16 − M | 68/81 | 57/76 | 63/77 | 93/105 | 48/60 |
| 16 − P | 68/80 | 59/77 | 65/77 | 93/98 | 48/53 |
| 12 ± C | 83/83 | 83/83 | 83/83 | 335/335 | 215/215 |
| 16 ± C | 83/83 | 83/83 | 83/83 | 294/294 | 186/186 |

Both 16-cell additive cases left open at 45 by free-primer triples close under the five-set check. The title constraint alone forces at least 41 late exceptions in every stated arm. This last number is an occurrence bound, even if the allowed 45 ranks are chosen arbitrarily.

### Follow-ups 4–6 — Feedback coefficients

Write q=s p for the literal menu. M has b=1, d=0, r=−s. P has b=d=0, r=−s. C has b=0, d=1, r=0. The primer gives q=c−key. For the extended test, subtract the trajectory with zero primer offsets and f=0 from the true q. The difference in generation g=floor(t/m) is

```
r^g u[letter] + (1 + r + … + r^(g−1)) f .
```

The sum is empty at g=0. Hence each (letter,g) set can only translate. This also covers adding a separate constant by letter and generation at each feedback step. The ordinary palette is arbitrary but must be shared, and the offsets must be common across panels. Replacing c by a c+h, a nonzero, can be undone by dividing q by a and absorbing the constants into u and f, preserving support size.

[Follow-up 4](../../results/work/W488/weights.json) checked all b,d with r=−1, pooling separate parities since f shifts each uniformly. For r=1 it checked all b,d,f because f causes a linear drift. The table gives minimum largest-group size and minimum sum of individual group excesses. The last column counts classes needing a pair check at 45. All of these failed that check under every relative translation. No class survived. The 32 normalized verse controls passed.

| m | r | Classes | Largest group, minimum | Excess over 30 | Excess over 45 | Needed pair |
|---:|---:|---:|---:|---:|---:|---:|
| 12 | −1 | 6,889 | 41 | 64 | 0 | 1,306 |
| 12 | +1 | 571,787 | 57 | 143 | 40 | 0 |
| 16 | −1 | 6,889 | 43 | 30 | 0 | 34 |
| 16 | +1 | 571,787 | 56 | 104 | 18 | 0 |

For general r, group by exact generation instead. A 45-rank cover exists in the relaxation precisely if some independent shifts leave at least 38 holes in common. A partial union cannot shrink. Fix the largest set by a common translation, add sets in descending size and discard each branch crossing 45. The complementary verification centers each set on one of its members, reverses shifts and intersects holes. No choice of a primer is needed. The searches check containment of rank sets and do not read out alternative texts.

With d=0, all 13,778 title × b × r cases failed at both 30 and 45, including 166 with b=1. Zero caps. For each stage 24 small triples were checked at the exact minimum and one below by direct 83² enumeration. The supplied-offset plants covered every r in each language and both lengths. [Mixed](../../results/work/W488/generations1.json) · [Plaintext term alone](../../results/work/W488/generations0.json) · [Other weights](../../results/work/W488/generations2.json). Rows give b, m, expansion count and then (unknown, excluded, compatible) at 30 and 45.

The joint test exhausted **2 × 83³ = 1,143,574** title and coefficient combinations, including a replay of d=0. No compatible 45-rank cover and no caps. The two routes expanded 20,489,753,738 partial unions or intersections in total. The second route used the expression

```
q[t] = c[t] + sum over j=0…g−1 of
       r^j ((r−d)c[t−(j+1)m] − b c[t−jm−1])
```

for the zero-offset trace. The finite check compared 28 three-set decisions against direct enumeration and the vectorized thresholds against scalar bit counts. Known verse alignments at b=19 and d=37 passed for all r, both titles and both languages, with nonzero letter and generation terms. [Worker 0](../../results/work/W488/joint0.txt) · [Worker 1](../../results/work/W488/joint1.txt). Columns give d, m, expansions, unknown, excluded, compatible, cumulative seconds. At d=0 the split is by parity of b, otherwise by parity of d. The several coefficient tests overlap and do not supply independent evidence.

### Follow-ups 7 and 8 — Local continuation

Each entry is the number of unrefuted setting × panel-triple combinations out of 12 × 84 = 1,008. The three counts per cell allow separate shifts by parity, then impose the actual sign link, then use the exact title ranks. The middle check keeps repeated letters tied but allows different letters to have equal ranks. Three exceptions means three positions across all three windows together. The 55-rank set adds a fixed punctuation sample and admits the lowercase a–o available in W004.

| Palette | Exceptions | 16 | 24 | 32 | 40 | 48 |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| 30 | 3 | 164/0/0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| 45 | 0 | 366/61/0 | 4/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| 45 | 3 | 670/670/0 | 289/1/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| 55 | 0 | 672/672/0 | 623/570/0 | 308/5/0 | 121/0/0 | 2/0/0 |
| 55 | 3 | 676/676/8 | 672/672/0 | 571/484/0 | 339/9/0 | 136/0/0 |

Both length-48 zero-exception cases in the wide relaxed palette were additive P decoys, one per title. Alternating signs eliminate both. All 30,240 decisions per variant agreed between bitsets with deletion budgets and per-shift histograms traversing windows in reverse order. All 24 supplied-key verse packets per variant passed across the grid. Synthetic 0–5 error controls crossed both exception budgets exactly. A direct scan of the literal texts agreed with the fixed column. [Relaxed](../../results/work/W488/windows.txt) · [Linked](../../results/work/W488/linked1.txt) · [Literal](../../results/work/W488/linked2.txt). Rows give zero-based menu index, palette size, length, budget and flags in lexicographic panel-triple order. No caps.

### Follow-up 9 — Error tolerance

Table entries give the smallest number of unmasked exceptions in any triple, followed by the number meeting the three-exception budget out of 1,008. The optimistic mask discards every cell a disturbance might change. The altered entries need not correspond to any simultaneous legal correction. The check therefore bounds the damage that single-cell transcription mistakes could conceal without reconstructing any input.

| Length | No fault | One primer cell | One ciphertext cell per panel | Both |
|---:|---:|---:|---:|---:|
| 16 | 3 / 8 | 2 / 54 | 0 / 417 | 0 / 674 |
| 24 | 8 / 0 | 6 / 0 | 3 / 1 | 2 / 31 |
| 32 | 12 / 0 | 9 / 0 | 7 / 0 | 5 / 0 |
| 40 | 19 / 0 | 15 / 0 | 12 / 0 | 9 / 0 |
| 48 | 26 / 0 | 21 / 0 | 18 / 0 | 14 / 0 |

No 32-cell triple meets the bound even after both allowances. At 24 cells, a primer error alone still cannot suffice. The sole unrefuted ciphertext-only case is the 12-cell reciprocal C decoy. Shorter survivors give no evidence of language. The supplied-key checks covered 24,432 paired mutations across both languages with ciphertext +17 and primer +1. Every cell outside the predicted union stayed unchanged. Direct pulse support, exhaustive location replay and the no-fault comparison passed. [Fault counts](../../results/work/W488/faults.json) use the table's column order and zero-based menu indices.

The final cross-check verified both null exceedance counts, coverage of the coefficient grid, nesting of all triple decisions, the fixed-versus-no-fault counts, and result sizes. The 14 receipts total 211,411 bytes, largest 46,323 bytes. Temporary executables were removed.

## Limits

This is a fixed-key Tier 1 negative. Re-encryption is necessary but holds for arbitrary ciphertext under each invertible rule. The score ignores case changes and the text judge was manual. N preserves each panel's multiset but breaks the opening tree. The permutation check preserves the tree but moves frequencies between ranks. Neither represents every possible cipher.

The support exclusions concern the stated rank chart up to affine changes, the two title patterns, shared resets and coefficients, and the specified linear feedback. A few punctuation marks can expand an inventory, and local clean intervals are neither necessary nor sufficient for language. The results leave nonlinear updates, non-affine chart orders, different framing, larger inventories and the authors' intent unknown. No fitted Eye key, synthetic recovery gate or authorization resulted.

## Next

No further literal variants are justified by the sheet. The original prediction, both controls, later generations, error sensitivity, and the family of linear weights at the same taps have been checked. A different primer or chart would need independent evidence.

WORK_SUMMARY id=W488 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
