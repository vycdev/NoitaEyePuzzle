# W477 — Measure split-edge dependence after removing reused pairs (Codex worker, GPT-6, 2026-12-12 00:49:46–01:11:43 UTC)

## Result

At the five published cuts, the middle digits shared 0.946 bits after removing reused pairs. One cell earlier they shared 1.103 bits.
Counting each distinct opening path once reversed the contrast, but its exact permutation tail was 13.18%.
Both tests missed. They detected all 24 strong injected controls and all 24 strong controls with the observed branching.
There is no evidence here for extra coupling at these five clocks across the panels. The test often misses coupling limited to the panels actually branching.

## Test as fixed before running

I2298-8 and I2301-2 in notes/IDEAS.md and the corresponding gather notes propose marginal pairing and removing repeated pairs. No matching completed test located by targeted research-map/ledger searches. W457 tested detachable tags and exact recurrence. Here the unexamined quantity is a pooled dependence contrast on known cuts, using all nine exposed panels.

Use queue E, physical triangles via corpus.py, JSON and CSV, natural order, remove external c0 only. Reconstruct branch depths by shared prefixes. For d in 2,5,9,20,24 and s in −1,0,+1 take actual body[d+s−1], body[d+s]. Count ordered full glyph pairs over every adjacent position in that body. Retain iff multiplicity one. Tabulate plug-in MI in bits on glyphs and on middle base-five digits (value // 5 % 5), before and after retention. One primary T = retained pooled middle MI(0) − max(MI(−1), MI(+1)). No selection on raw or unfiltered diagnostics.

A shuffles the nine right vectors jointly across the 15 positions within exact 15-bit retention strata. B first keeps one retained vote per distinct complete prefix through the right cell inclusive at each edge, then independently permutes rights within each (cut,shift). Recompute T on that collapsed sample. Count labeled and effective support. Each arm uses 9,999 independent uniform draws with replacement, inclusive plus-one upper tails (1e−10 bit tie tolerance), both T positive and both p ≤ .05 required for a signal (one conjunctive prediction). Constant score or fewer than 20 distinct right arrangements in either arm, missing cells or failed controls give UNCLEAR. Otherwise a miss means no evidence. Check MI by direct entropy sums.

Seed NumPy PCG64 20261203477, eye A then B then 24 independent positive cases, each generated then A then B. Use nine independent synthetic bodies matching lengths and initial 66, uniform over the body alphabet excluding immediate repeats, restrict each of the five right cells to match the preceding middle digit with a different glyph. Recompute embargo and collapse. Require ≥18/24 joint detections. Synthetic edges use fixed clocks regardless of trie. No fitted keys or plaintext trials.

### Follow-up 1 — independent exact check

Before replay, fix an exact check for A by exhaustive permutation and for B by combining within-cut contingency distributions separately by shift, then integrating over the central score. Use CSV digit strings directly, scan other occurrences and compare prefixes directly, verify all tables, use inclusive tails, and report attainable score support. The two original tests retain their decision rules. Check floating ties by integer products of cell counts raised to themselves. If large, compress equal sufficient statistics without sampling.

### Follow-up 2 — controls with the observed branching

The independent controls need not reproduce the tree. Before running this check, replace each trie edge by a uniform legal glyph, sampled without replacement among siblings and excluding the parent glyph. Keep 66 fixed. Match the middle digit at all five clocks as before. Generate 24 positives and 24 unforced controls with the same tree, embargo and nulls, seed 20261203478, positives first, in increasing depth and then natural first-panel order. Count joint and individual detections, comparing positives with the same 18/24 benchmark for transfer. This tests sensitivity on shared paths, without changing primary calibration.

### Follow-up 3 — preserve the openings and shared cells

Both requested nulls separate cells which actually overlap between shifts. For a sensitivity check, generate coherent bodies. Randomize only d itself at the five cuts by permuting observed glyphs uniformly among outgoing paths of equal panel count and equal number of retained central votes at that depth. Preserve the observed tree, forbid adjacent equals, and require the complete original eligibility mask on all 15 edges per panel after recomputing whole-body counts. Accept entire joint draws only. Keep other cells fixed. Compare both T values on 9,999 accepted draws, same inclusive tails, seed 20261203479, cap 2 million attempts. This conditions on the entire left shift and updates the right shift along with the central pair. Record effective movement by cut, distinct outcomes and null means. Diagnostic only, no rescue of primary. Separately restrict the pairing question to the branching node itself at each clock, checking whether permutations at a node could ever change the joint counts.

### Follow-up 4 — where the test loses power

The five published depths are global clocks, but the branching node includes only 9, 6, 4, 3 and 3 panels respectively. A null result on all clocks may mask an effect confined to those nodes. Before running, fix 512 fresh tree packets per arm to resolve detection rates to about ±4.4 percentage points at worst (individual 95% Wilson intervals). Use the Follow-up 2 generator with no matching, with independent 25%, 50%, 75% chances per outgoing path to require a middle match at all five clocks, and with compulsory matching only for children of actual forks. Draw the match decision before the glyph and leave unforced draws unrestricted. Include a final arm with compulsory matching everywhere to a common random nonidentity cyclic offset of 1..4 modulo five (dependence without equality). Arms in listed order, PCG64 from SeedSequence([20261203477,4,arm index starting at zero,case starting at zero]). Use the original two tests including 9,999 draws each. Count individual and joint detections, separate score-sign failures from tail failures and low support, and tabulate achieved match rate among retained panels. This is a sensitivity curve for specified synthetic alternatives only, no new Eye statistic or selection. The 75% detection benchmark is descriptive here.

### Follow-up 5 — separate clock effects and path multiplicity

The first left-shift table includes nine copies of the shared opening. Before computing influence, fix five leave-one-clock-out contrasts in A and B, without changing the embargo, and decompose all three pooled digit scores by reporting conditional MI given the clock (weighted within-clock mean) and the difference pooled minus conditional. For context show the same deletion contrasts before the embargo. These signed diagnostics have no decision threshold, ranking or new test. For a check on interpretation also compute the expected conditional MI under the same two pairing nulls by finite hypergeometric sums, cross-checking by enumeration per cut. This compares within-clock information to the sparse-table baseline.

### Follow-up 6 — enumerate coherent support

Fix a second route to Follow-up 3. Enumerate assignments by permuting the multiset of glyphs at each clock over the distinct paths, then checking weights, siblings and neighbors directly. For each panel precompute which complete five-glyph combinations reproduce its mask by rewriting the actual body and recounting bigrams. Combine assignments across panels with those constraints. Count all valid whole-body draws, attainable digit contrasts and exact inclusive tails for both diagnostics (1e−10 bit tolerance). Cross-check identity, expected sampling acceptance, and the Monte Carlo estimates. Also count how often the sign alone reverses between the two views under coherent draws. No new discovery criterion.

### Follow-up 7 — can these margins ever pass?

Only 2,636,928 of the 48,384,000 coherent openings are positive in both views. Before checking significance, count exactly how many of the full support would pass the two ideal permutation tests (inclusive exact p ≤ .05 and both T positive, as distinct from the Monte Carlo decision). This distinguishes a structural ceiling from the observed miss. B's per-cut margins should be invariant across these assignments. Verify this, compute its fixed score distribution and use the exact upper 5% threshold with ties. For remaining distinct digit arrays enumerate all A permutations, counting by glyph multiplicity. Certify the score ordering using the same prime log bounds as the replay, or audit any close ties separately. Report the resulting conditional size, the largest possible T in each view, and the pass fraction among openings maximizing the number of retained digit matches (as in the injection controls). This checks attainable sensitivity on the observed margins only, with no change to the Eye test.

### Follow-up 8 — can the screen reject the two proposed confounds?

The eye embargo eliminates just two central votes. In synthetic cases test the mechanism directly. Cycle all ten triples of the five clocks in lexicographic order, 24 independent trees each. Match middle digits on the selected three clocks only. Compare the original with a paired version copying those three ordered pairs verbatim to three nonoverlapping later sites in every panel. Require no adjacent doubles and no change in any tested eligibility except removing all selected central votes. Preserve trie and all opening cells. Seek sites in increasing order from body 32 with at least one unused cell between copies. Cap at 100,000 site triples per panel. Verify the raw tables agree. Count losses, gains and residual joint calls with the frozen screen. Separately generate 240 trees where every post-66 transition, including both shifts, has independent .75 forcing probability per outgoing path, to test diffuse dependence at the strength where localized coupling was usually detected. Use SeedSequence([20261203477,8,arm,case]) for arms 0 (paired original then copied) and 1 (diffuse), cases 0..239. Report low support separately and count all cases in denominators. These are stress tests, with no new threshold or Eye search.

### Follow-up 7 verification

The product of the five counts of movable columns equals the full coherent support. Independently generate each column with the other four fixed to observed values and check the product and per-panel eligibility across their combinations. Rebuild the 234,000 configurations by digit counts. Replay A on all configurations with T_A positive and T_B above its fixed critical point using direct permuted pairs and entropy sums, compare the complete weighted tail histogram, verify the B threshold with a floating distribution from the shift laws, and reconcile both coherent tails. This is a code check, no extra contrasts.

### Follow-up 9 — control the eligibility pattern

The diffuse control lost support in 116/240 cases. Before retesting, hold the exact original removal pattern and trie fixed to separate support loss from locality. Generate 1,024 trees each with independent 75% middle forcing per outgoing path (i) everywhere or (ii) only at the five central clocks. PCG64 SeedSequence([20261203477,9,arm starting at 0,case starting at 0]). Keep all 15 tested bigrams unique in each prefix through b25 by rejecting whole prefixes. Grow suffixes while excluding those bigrams, inserting the three observed recurrences at the same panel and original repeat clocks using each new prefix's own glyphs. Exclude doubles including seams. If no eligible forced choice remains, restart that packet. Bound 1,000 prefix/packet draws per case. Check mask, repeat locations, path representatives and trie. Count individual and joint calls, low support and Wilson intervals. This is a designed matched control, not a uniform conditional draw or another significance test. One thousand cases per arm gives roughly ±1.4 points at a 5% rate.

## What was run

From the repository root, using the existing eyeloop Python 3.12.15 and NumPy 2.5.4. The default shell's python3 lacked NumPy. No installation. All output is in `results/work/W477/`. Reproduce with

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for script in screen replay tree coherent power clock_effects support ideal verify confounds matched
do
  python -B "scripts/work/W477/$script.py" || exit 1
done
```

| Script | Receipt | Seconds |
|---|---|---:|
| screen | screen.json | 3.37 |
| replay | exact.json | 2.20 |
| tree | tree.json | 5.74 |
| coherent | coherent.json | 8.37 |
| power | power.json | 303.33 |
| clock_effects | clock.json | 1.54 |
| support | support.json | 3.30 |
| ideal (imports ceiling) | ideal.json | 77.36 |
| verify | verify.json | 182.33 |
| confounds | confounds.json | 89.57 |
| matched | matched.json | 254.38 |

Times are completed runs and overlap. Three slow preliminary exact checks were interrupted during large rational arithmetic. The final replay compares prime exponents of the same products and completes both arms. One power setup failed on a list used as a dictionary key before any case was scored. Converted rows to tuples and restarted from the specified seeds.

## Results

### Which edges counted

All 1,027 body glyphs agree across physical triangles, JSON and CSV. Branch depths and child counts are 2→2, 5→3, 9→2, 20→3 and 24→3. All 45 edges at each shift used actual cells. Only three of the 135 were ineligible. E5 lost the edge ending at 4 (also ending at 67) and 2 (also 36). E3 lost 24 (also 95). A therefore has a freely permutable group of seven plus E3 and E5 fixed separately. B has 19, 26 and 27 retained paths in shift order. Counts per cut and every contingency table are in screen.json.

| Votes | Shift | n | Glyph MI | Middle MI |
|---|---:|---:|---:|---:|
| All | −1 | 45 | 3.299224 | 1.099617 |
| All | 0 | 45 | 2.896075 | 0.894384 |
| All | +1 | 45 | 3.735507 | 0.440561 |
| A | −1 | 44 | 3.305610 | 1.103016 |
| A | 0 | 43 | 2.815086 | 0.945527 |
| A | +1 | 45 | 3.735507 | 0.440561 |
| B | −1 | 19 | 3.366091 | 0.616679 |
| B | 0 | 26 | 2.753163 | 0.813841 |
| B | +1 | 27 | 3.958229 | 0.393828 |

### One prespecified contrast, two required checks

| Pairing | T in bits | Monte Carlo p | Distinct drawn digit arrangements | Exact p |
|---|---:|---:|---:|---:|
| A, panel vectors | −0.157489 | 0.8319 | 4,343 | 0.827381 |
| B, distinct paths | +0.197162 | 0.1342 | 9,999 | 0.131838 |

The unfiltered panel contrast was −0.205234. Removing reused pairs moved it toward zero by 0.047744 bits. Neither required test clears .05. All 24 independent matched-digit plants passed both tests. The same was true on 24 shared trees, with 0/24 joint detections on unforced trees (two individual calls per arm).

Follow-up 1 rebuilt all 18 tables from CSV and verified entropy and count formulas. A had 4,170/5,040 assignments at least as large as observed, 12 tied and 416 distinct T values. In B, counting identical digits only once leaves 100,800 × 10,584,000 × 381,024,000 equally weighted right assignments, versus 357,966,689,961,470,635,435,622,400,000,000 labeled ones. They give 35, 84 and 155 distinct shift scores and 15,204 contrasts. The inclusive numerator is 53,592,407,998,245,270,000 of 406,502,008,012,800,000,000. For each table with n votes, exp(n MI in nats) is nⁿ times the product of joint counts raised to themselves divided by the two analogous marginal products. Clearing sample-size denominators gives prime exponents. Equal vectors certify ties. Rational series bounds on log primes separated every unequal comparison used in the replay.

### Why collapsing paths changes the sign

Follow-up 5 gave these T values after omitting one cut at a time. Removing the shared opening alone leaves the signs intact. The positive collapsed contrast disappears without either late cut.

| Omitted | 2 | 5 | 9 | 20 | 24 |
|---|---:|---:|---:|---:|---:|
| A | −.0854 | +.0548 | −.1930 | −.4125 | −.4162 |
| B | +.1502 | +.2979 | +.1438 | −.2485 | −.0543 |

Pooling mixes clocks with different marginals. Within clocks, the weighted central digit MI for B is .4089 bits, below its permutation expectation .4995. The corresponding left and right shifts give .8290 and .6734 against .9234 and .6936. A has a .1020-bit central excess over its conditional expectation, smaller than the .3738 and .2071 excesses one cell away. Finite hypergeometric sums and separate per-clock enumeration agree. At a single branching node every child has the same left glyph by definition. Permuting rights there preserves every pair count. This places a hard limit on interpreting a pooled score as evidence specifically at forks.

### Whole-body controls and attainable significance

Follow-ups 3 and 6 agree. The coherent sampler accepted 9,999 of 14,181 draws with 9,998 distinct openings. Its A and B tails were .7453 and .4647. Enumeration gave 48,384,000 valid openings (70% of local combinations), with 1, 2, 10, 504 and 4,800 possible columns respectively. Replaying all body constraints gave exact tails .7530 and .468294. Mean contrasts were −.11075 and +.18162 bits. **89.23%** of coherent assignments have the observed negative A and positive B signs. Keeping actual cells shared across shifts makes this sign pattern ordinary.

Follow-up 7 counted 234,000 distinct central digit arrays. The separate maxima of A and B are .11250 and .53389 bits. B had invariant per-clock margins and required at least .291725 bits for an exact pass. Of 12,208 arrays passing B with positive A, we checked all 5,040 A assignments each (61,528,320 comparisons). The fixed side columns distinguish all seven movable panels. Only 87,792 of the full 48,384,000 openings (.18145%) pass both ideal tests. All 508,032 arrangements maximizing retained middle matches (15/43) miss at least one test. This is a highly constrained sensitivity calculation. Its frequency is neither a p-value for the eyes nor a global false-positive estimate. The second implementation reconstructed the five independent column sets, reproduced the B cutoff gap (.291583 to .291725), and matched all 810 bins of the weighted A tail histogram by direct entropy sums.

### Sensitivity and confounds

Follow-up 4 used 512 independent tree packets per row. “Matched” counts retained votes following the injected relation, including accidental matches. The final row uses the nonzero offset relation. All fractions include low-support cases as misses.

| Forcing | Matched | A calls | B calls | Joint | Joint 95% Wilson |
|---|---:|---:|---:|---:|---:|
| None | 19.24% | 18 | 26 | 9 | 0.9–3.3% |
| 25% | 39.28% | 33 | 70 | 22 | 2.9–6.4% |
| 50% | 58.50% | 203 | 322 | 194 | 33.8–42.2% |
| 75% | 79.71% | 434 | 500 | 433 | 81.2–87.4% |
| Actual branching nodes only | 64.12% | 169 | 252 | 151 | 25.7–33.6% |
| Fixed offset everywhere at cuts | 100% | 500 | 512 | 500 | 95.9–98.7% |

In the fork-only arm A lost five packets to low support, 109 to nonpositive T and 229 to a positive T with insufficient tail evidence. B lost 89 to sign and 171 to tail. Full counts are in power.json.

Follow-up 8 held every raw edge fixed while copying three forced pairs later in each panel. All 2,160 panel constructions succeeded within 12,485 tries each. Retained central votes fell from 10,636 to 4,268 across the 240 packets. Joint detections fell from 138 to eight (131 lost, seven survived, one gained). Diffuse forcing produced 10/240 calls, with 116 low-support packets.

Follow-up 9 fixed the exact three repeat sites. All 2,048 packets had adequate support. Diffuse forcing yielded 128 A calls, 82 B calls and 62/1,024 joint calls (6.05%, 95% Wilson 4.75–7.69%). Localized forcing yielded 924 A calls, 983 B calls and 918/1,024 joint calls (89.65%, 87.63–91.37%). Central digit agreement was 78.4% versus 79.7%. The distinction came from the neighbors, which matched at 78.6% and 78.0% under diffuse forcing versus 17.9% and 19.1% under localized forcing. No packet took more than 18 attempts. The pairing tests do not guarantee a 5% joint call rate for arbitrary diffuse processes.

## Limits

The 45 central observations include shared history. They cannot be treated as 45 independent samples. A preserves panel vectors, B equalizes path weights, and neither generates literal contiguous bodies. The coherent calculation preserves such bodies under a narrower set of exchanges with one immovable cut. It conditions on observed margins and cannot establish how often puzzle makers choose those margins. Sampling and exact tails answer the stated pairing questions only. Sparse plug-in MI is biased upward, especially on whole glyphs.

The test covers middle-digit association above the stronger adjacent shift on these five known clocks. It leaves weak, branch-specific, differently located and other digit dependencies open. The synthetic sources describe detector behavior only. There was no fitted recovery, plaintext selection or owner gate.

## Next

No further W477 run proposed. Both specified permutation laws have been evaluated exactly and the entire coherent exchange set has been counted. The remaining limitation at an individual fork is a constant left side. More shuffles cannot supply missing variation. Testing another digit or choosing new boundaries would be a different prediction.

WORK_SUMMARY id=W477 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
