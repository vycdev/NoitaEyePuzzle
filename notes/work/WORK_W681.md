# W681 — Trace the shuffle state to a Noita lore word (Codex worker 2, GPT-6, 2026-12-14 07:19:38–08:17:13 UTC)

## Result

**No word in the prescribed test produced the pre-shuffle state 234899046.**
The 1,176 registry rows produced 24,031 seeds. Across 16 setup lengths they reached 384,450 distinct targets. Of 99,999 uniform targets, 17 matched.
Additional hash functions, seed conversions and setup programs reached 16,559,714 states in total (0.7711%). None reached the known state.
Under the posted rounding or floor rules, no seed can finish two consecutive 82- or 83-bin rows at this state by discarding repeated draws. More general sampling rules can evade that limit.
The source of the known deal remains unknown. No message body was decoded.

## Test as fixed before running

Fixed 2026-12-14 07:21:11 UTC.

[Batch 34](IDEA_QUEUE.md#batch-34-2026-12-14t071717z-ranking-job-by-worker-3) supplies a public, previously selected pre-draw state S = 234899046 for multiplier 16807 and p = 2147483647. [W671](WORK_W671.md) already verified the deal. Here the prediction is that an existing spelling, conversion and setup end **exactly** at S. No body use, unknown-key fit, gate, word fragments, invented strings or adjustable delays.

Prior overlap checked in notes/IDEAS.md and data/research-map.json for 234899046, CRC, S01/A40, BZIP2, Lumikki and lore seeds. S01 and A40 tested stored 32-bit words. A40's header association was selected after exposure. The October seeded inverse decks used removal sampling, and idea 37 tested prefix cuts on the registry. None of those tests asked for this pre-deal state. W671 provenance.py tested lower/upper/title of nine short names, ISO-HDLC/FNV-1a/djb2/31, u32/low31/mod p, at 0..9. Recreate it, flag all shared numeric seeds, (seed,offset) pairs and reachable targets, including coincidences by a different path. No new credit for previously tested targets.

* Read only the JSON string fields word and seed_spelling, with one-based line numbers, in results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl. Preserve raw origin aliases, NFC before and after stored/lower/upper, UTF-8 without terminator. Unsigned CRC-32/BZIP2 and ISO-HDLC, integer as conventionally printed (BE) or byte-reversed (LE), h mod p, h & 0x7fffffff, 1+(h mod (p−1)). Reject outside [1,p−1]. Use setup lengths 0,1,2,9,26,29,73,74,81,82,83,2214,2460,6068,6724,6806 only. Compute exact union of states reached, merging setup aliases. Retain every origin in a reversible join.
* Compare to scripts/tier1_game_seeded_keyword_autokey.py, zlib, a separate GF(2) polynomial division and check vectors empty/123456789. Verify the October registry CRCs without consulting any other registry field by rebuilding the entire serialization per scripts/tier1_sorted_seeded_deck.py and scripts/tier1_lore_prefix_cuts.py against the published SHA-256 in results/tier1_lore_prefix_cuts_20261015/MANIFEST.json. Plant positive routes for each CRC × endian × fold × offset and check illegal edges. Cross-check all targets by separate enumeration and reverse S at all offsets.
* Use engine IDs 0..8 in data/derived/messages.json, c0 only. Independently read the first triangles in data/derived/trigrams.csv. Advance before swapping i = 82..1 with floor((i*s+floor(p/2))/p). Check D9, D, S, states after 9 and 82 (H=278659395), and increasing slots 74..82. Independently replay the whole deal plus every preceding whole shuffle for any hit, including plants. Check the real state from H by reversal. A setup shuffle uses its own identity pool. Only the consumed draws matter. R(n) rounds (n−1)s/p to nearest and F(n) takes the floor of ns/p.
* With replacement draw 99,999 uniform targets from 1..p−1 (Python random.Random(68120261214).randrange), score each against the **whole** menu, report empirical hits and exact coverage distinct reachable targets / (p−1). The latter governs. Require a new exact hit, successful checks and coverage ≤.01 for a provenance candidate. Exact hits above threshold are collisions, zero hits is NOTHING for this menu. Failed verification or incomplete enumeration leaves the affected result UNKNOWN. No authorship inference or p-value for the original discovery.

Inputs additionally include AGENTS.md, ~/eyeloop/RESEARCH_STATE.md, data/README.md, scripts/corpus.py, scripts/tier1_hash_dictionary.py, scripts/noita_native_rng.py, scripts/work/W671/{count.py,port.mjs,provenance.py} and results/work/W671/provenance.json for conventions and prior checks. Writes limited to this note, scripts/work/W681/, results/work/W681/ and ignored generated/work_W681/.

### Follow-up 1 — independent replay and conditioning on partial deals

Fixed 2026-12-14 07:23:41 UTC after the primary miss. Rebuild the union without importing the primary implementation. Check the source-to-seed map with bytewise table CRCs, enumerate each seed by actually advancing through 6,806 draws, reproduce all aliases and simulated hits, and independently invert every fold from the 16 predecessors to its complete 32-bit hash preimage. Any mismatch suspends the conclusion. As a sensitivity control count exactly how many legal pre-deal states can deal the last k positions correctly for k=1..9, then intersect those with the hash menu. Use uniform PM state conditional on those k observed cards and the published procedure. Compare counts to W671. These nested fractions measure how the conditioning changes coverage. No partial match, multiple testing of k or recognition of the known tail earns credit.

### Follow-up 2 — historical byte and hash conventions

Fixed 2026-12-14 07:24:52 UTC. A UTF-8/CRC miss need not survive the actual broader menus in S01 and W671. Keep only the same two spelling fields. Use S01's four cases (add title) × four strict encodings (UTF-8, Latin-1, UTF-16LE/BE without BOM, skip unencodable), twelve CRC parameter sets in scripts/tier1_hash_dictionary.py and FNV-1a, djb2, ×31 from W671 over the resulting bytes. Retain the same two integer orders, three folds and sixteen offsets. Use the complete target union including primary, the same 99,999 draws and the exact .01 criterion. Count overlap with W671 hashes. Recompute all CRCs by polynomial division and all other hashes with independent arithmetic, verify the twelve check vectors and W671 prior, invert each offset and fold, replay hits. Plant every hash/encoding/order/fold. Retain origins through deterministic replay of the finite Cartesian product. This checks W671's bytewise 31 recurrence, not a Unicode Java hash. No other word sources.

### Follow-up 3 — how the program imports a word hash

Fixed 2026-12-14 07:27:26 UTC independently of the expanded-menu result. Test a second failure mode on the primary 9,600 ordered hashes and original offsets. A program might take (1) the absolute value of signed i32, (2) signed i32 reduced modulo p, (3) the binary32-rounded unsigned integer reduced modulo p, or (4) the high 31 bits. Also test W671's direct/native construction, halving if ≥p with and without 0x0e4bc7e0 XOR, each before and after the documented one constructor advance, plus one constructor advance on each primary fold. Finally use each u32 as input to seed_map in scripts/noita_native_rng.py, and as the world argument to seed_state at just (0,0) and (1,2), the origin and W671's perk example. No coordinate search. Reject illegal states. The [placement trace](../EYE_PLACEMENT_TRACE_20261025.md) motivates a conversion only. No claim that world position changes the stored panels. Check the port against its known vectors, a second implementation on every input, forward union and reverse membership, positive examples per adapter. Use the same draws and require a new exact replay and cumulative coverage ≤.01 across all work here. A later hit cannot regrade the primary miss.

### Follow-up 4 — setup with complete tables

Fixed 2026-12-14 07:29:44 UTC. A prior table may have 82 *eligible entries* rather than 82 swaps. In particular scripts/tier1_game_seeded_xgak.py consumes 83+83×82, including singletons. Test the primary seeds with exactly the following complete programs. Optionally advance once on construction (W671). Before k rows of size m, permute either nothing, k row indices, or an auxiliary deck of 83. Use k in {27,30,74,82,83}, m in {82,83}. One sampler throughout, either descending R swaps at n−1 draws or the earlier removal loop including singleton at n draws. Count all 120 programs, group identical draw costs, flag primary overlaps. Cross-check the latter physical convention with the prior code, plant one start per program, replay each setup and resulting deal physically, check the exact union by independent state stepping and reverse membership including the nulls. Same criterion, measured cumulatively.

### Follow-up 5 — setup by keeping the first occurrence of each draw

Fixed 2026-12-14 07:29:44 UTC. A program that repeatedly samples a fixed range until it has a permutation need not have a fixed setup length. For n = 27,30,74,82,83 use R(n) or F(n). Keep first occurrences in draw order until n distinct labels, or stop at n−1 and append the remaining label without another draw. For all n test one completed permutation. For n=82,83 also test k=27,30,74,82,83 successive freshly cleared rows, one stream. These 60 setups have no optional draws or reseeding. Use all 24,031 primary seeds. Verify complete forward outcomes, timed counts, distinct coverage, the same uniform nulls and exact cumulative criterion, and a planted route per setup. A retry limit of 100,000 draws per row is UNKNOWN if reached.

Independently work backward from S. On the infinite unrolled periodic stream, the finish time of a row is monotone in its start time. Find the full interval of possible preceding boundaries for each rule by comparing minimal backward distinct-label windows ending at and immediately before the target, then compose. Exhaust tiny periods, compare forward vs backward on positives and on every possible preimage of S. An empty interval rules out that last setup even with an arbitrary seed. This structural exclusion is scoped to the specific immediate boundary, regardless of statistical surprise. Positive weight still requires exact word origin. Charge the whole union, no optimized wait. An incompatible endpoint is not evidence *for* the original deal.

### Follow-up 6 — is an impossible stopping point unusual?

Fixed 2026-12-14 07:33:18 UTC before inspecting the retry result. A random nonzero PM target is the requested null. For retry setup it need not represent a non-lore program that prepared the same tables. For each of the 60 rules in Follow-up 5, count the entire legal PM cycle by last occurrences. Report both the proportion of legal endpoints attainable at all, and the chance that an unrelated **uniform legal seed**, after that particular setup, lands in the **entire cumulative menu**. Count the union of possible endpoints across rules and check against the fixed S independently. This is a sensitivity check, no extra search settings or new success rule. Count preimage sizes with multiplicity, require total p−1 per rule and the same S preimage size as the backward route. Verify by direct enumeration on tiny complete cycles and by physical replay on samples. Only complete counts earn exact credit. A timing or storage cap leaves this extra control UNKNOWN.

### Follow-up 7 — trace all control hits

Fixed 2026-12-14 07:37:22 UTC. For auditability, invert each of the 782 matched null draws and all overlaps with W671's short hash menu back to the full input routes. Keep all source references. Replay each distinct setup and 82-swap output, including all table aliases, and compare the null indices and overlap counts at every stage. No additional menu or test statistic. This also distinguishes the rare chance matches from the many equivalent origin descriptions.

### Follow-up 8 — could skipping a held label evade the obstruction?

Fixed 2026-12-14 07:41:57 UTC. A size-82 row could be drawn in **83 bins** with one held label discarded, as suggested by the earlier position-dependent table construction. To test only impossibility, overestimate all such programs. At every row allow either R or F, any one excluded label or none, and either singleton convention. Also allow the preceding 82-bin variants without a held label. No skipped draws between rows. Starting from S, can even this relaxation support 27 complete rows (the shortest table in Follow-up 5)? Propagate the possible earlier boundaries one row at a time, checking them against a second direct reverse method and positive plants. Limit 100,000 distinct boundaries per layer, 100,000 backward draws per boundary. Emptiness excludes that table length and longer for any seed. Any survival or cap is UNKNOWN for exclusion, earns no provenance credit and triggers no word search. This is a feasibility check, with no new target in the hash union.

### Follow-up 9 — which collisions inflate the matched null?

Fixed 2026-12-14 07:44:53 UTC after seeing the weighted range. The 0.879%–4.635% weighted chance range straddles the primary 1% criterion. Recount independently and separate matches to the **same retry program** from matches anywhere in the 60 retry programs and from matches only elsewhere in the whole menu. Use the same primary seed set, with no new words or delays. For each program also count how many of its 24,031 seeds share a target with another of those seeds. For chance of an exact same-program collision from a different numerical source, condition on a uniform legal seed outside the 24,031. Report all ranges, without converting them into a new success rule. Use a backward traversal with forward sliding distinct-count windows over the entire period, without the complement shortcut or last-occurrence lists. Cross-check all support, weighted hit and S counts with Follow-up 6 and require tiny complete-cycle controls. Disagreement or unfinished counting makes the affected sensitivity result UNKNOWN.

### Follow-up 10 — does the obstruction depend on exact rounding?

Fixed 2026-12-14 08:02:31 UTC. W671 found that several rounding conventions reproduce the known deal. For the structural check only, use its entire triangle of rules floor((n−1+a)x/p+b), a,b ≥ 0, a+b ≤ 1, subject to all nine known swap indices at S. This checks how a program using the same sampler for setup and deal could end a row. Use 82 or 83 bins, and the same optional exclusion in 83 bins as Follow-up 8. Test the final row and, for every surviving start, a preceding row. Enlarge the family by allowing a fresh eligible pair (a,b) between rows. A proof of impossibility in this relaxation applies to any fixed pair. Check by exact polygon subdivision and a separate sweep of critical lines. Require full agreement and verify positive boundaries on synthetic streams. Limit to 4,096 reverse draws per row, 200,000 cells per partition, 100 distinct preceding endpoints and ten minutes of computation. No survival gets attribution, delay or key credit. A cap leaves its part UNKNOWN. No new hash target or body search.

### Follow-up 11 — can a different sampler have prepared the rows?

Fixed 2026-12-14 08:06:58 UTC. Last robustness check, still only a necessary condition on preceding setup. Drop the assumption of a common sampler with the deal. Enlarge the entire W671 triangle to **any** partition of [0,1) into n=82 or 83 contiguous left-closed bins with each internal width in [1/n,1/(n−1)] and either outer width in [0,1/(n−1)]. One partition per row. Require the final bin to have been absent from the earlier draws of that row, and at least 81 bins occupied on completion, as in Follow-up 8. Use exact interval propagation and a separate computation with samples reflected and inequality direction reversed. Compare against exhaustive tiny partitions and physical standard plants. Test the final and penultimate rows. Stop at 4,096 reverse draws per endpoint, 250 earlier endpoints or ten minutes. Empty for the enlarged family gives a stronger exclusion. Survival is UNKNOWN for any specific actual sampler, with no attempt to select one or match a word. No new hash or timing search.

### Follow-up 11b — locate the limit of that relaxation

Fixed 2026-12-14 08:08:56 UTC. The variable-width relaxation admitted a second row in 16 endpoint/range cells. To distinguish an effect of unequal widths from an effect of removing the common-deal constraint, check the intermediate family on all potentially relevant cells. Use the complete triangular sampler of Follow-up 10 without its nine inequalities. Allow independent parameters in each row. Compute possible final row lengths and intersect with the possible prior row endpoints by exact vertical-line sweep and independent integral polygon clipping. Same two-row question, no search for a word or specific parameters. Count a negative only if both methods agree and no pair survives. Any survivors give no attribution. Ten minutes, 200,000 cells per partition. The earlier variable-width result stands separately.

## What was run

Reproduce from the repository root with `bash scripts/work/W681/replay.sh`. The [scripts](../../scripts/work/W681/) use Python 3.12.15 from the existing eyeloop environment, NumPy 2.5.4 and Apple clang++ 21.0.0, arm64, C++17 -O3. Each of the two cycle counts uses two concurrent partitions. The remaining jobs run individually. [Manifest](../../results/work/W681/manifest.json) records the field projection, input pins and the two regenerable bulk arrays in generated/work_W681/. A local ignore rule keeps bulk files out of version control. The 24 compact results total 893,511 bytes, largest 456,757 bytes, checked directly because staging belongs to the job script.

| Scripts under scripts/work/W681/ | Measured work | Seconds |
|---|---|---:|
| common.py, screen.py | Primary, registry, deal, plants, uniform controls | 4.46 |
| audit.py | 163,554,986 equivalent scalar steps and exact tail controls | 3.05 |
| expanded.py | 54,190,080 raw routes | 95.27 |
| imports.py | 6,322,176 raw routes | 7.53 |
| tables.py | 120 programs, 1,537,984 distinct seed/length pairs | 10.36 |
| retry.cpp, retry_forward.py | 6,106,315,959 advances, sharing row prefixes | 132.92 |
| retry_inverse.py | 1,441,860 start/rule pairs, inverse certificates | 19.13 |
| union.py | Rebuild, sort, deduplicate and check every component digest | 109.49 |
| cycle.cpp, cycle.py | All legal starts for each of 60 retry rules, in two halves | 293.67 and 293.43, then 5.78 |
| trace.py | Physical audit of positive controls and overlap | 19.44 |
| witness.py, held.py | Ten obstruction witnesses and the held-label relaxation | <1 and 27.09 |
| sliding.cpp, sliding.py | Second full-period count, partitioned by draw rule | 841.49 and 845.66 |
| rounding.py | Last-row sensitivity to W671's continuous sampler family | 92.81 |
| intervals.py | Exact propagation for unequal bin widths | 21.73 |
| equal_width.py | Independent setup sampler, full parameter triangle | 394.95 |

The initial port control caught my transcription of 12 for 120 on the second draw at (1000,500). I corrected the copied vector against scripts/noita_native_rng.py before testing any imported state. All eight state vectors, ten draw series and 106 boundary inputs passed. In an initial tiny-period check I stopped my own test loop because R(7) with modulus 11 cannot emit either extreme. The revised check returns an empty preimage after an unproductive full period and keeps that case. No real search was capped or regraded. All times are elapsed seconds measured by the scripts, with the subsecond witness check timed externally.

## Results

### The deal and the primary miss

The two data formats and the upper/lower row reconstruction agree on **50, 80, 36, 76, 63, 34, 27, 77, 33** in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Starting at S the first nine zero-based swap indices are 33,77,27,34,63,76,36,27,50. The eighth swap takes 80 from slot 27. The post-draw states at 9 and 82 are **1465118639** and **278659395**. Reversing H by lifting to a multiple of 16807 and dividing returned S. A second implementation used Schrage stepping and tracked card positions. It agreed on all 82 states and indices, D9 and D. The [full trace](../../results/work/W681/deal.json) is a control. The nine known cards only check the first nine draws.

The primary menu has 1,176 × 2 fields × 3 cases × 2 CRCs × 2 byte orders × 3 folds × 16 offsets = **1,354,752** descriptions. The 7,056 spelling origins reduce to 2,400 distinct UTF-8 strings. No NFC changes or illegal states occurred. All 9,600 ordered hashes differ. Of 28,800 spelling/conversion pairs, 4,769 seeds occur twice because the low-31 and modulo-p rules coincide below p. Thus 24,031 seeds remain. [Origins](../../results/work/W681/origins.json) keeps every reference and every seed column. Each seed s in that file produces s × 16807^d mod p at its listed offsets d.

* [Primary receipt](../../results/work/W681/primary.json) gives 12,029 BZIP2 and 12,002 ISO-HDLC seeds. They reach 192,456 and 192,014 states respectively and intersect at 20. Among the 384,496 seed/offset pairs, 46 targets have two routes and 384,404 have one. W671's 324 short-list hash entries give 192 numbers, 150 legal seeds. The shared nine seeds are ISO-HDLC variants of Noita and Sampo, with 36 common seed/offset pairs and exactly 36 shared targets. **384,414 targets are new** relative to those short-list hash checks.
* The 4,806 independent polynomial comparisons and 9,600 recipe comparisons passed. BZIP2 and ISO-HDLC of 123456789 gave FC891918 and CBF43926, both empty CRCs were zero. BZIP2 of lowercase lumikki gave 7486F6AC, reversed ACF68674. Reconstructing the registry from its two allowed strings per row gave the archived 290,860 bytes' SHA-256 `cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe`. [All 192 plants](../../results/work/W681/plants.json) matched, including every fold, endian and setup length.
* [Independent audit](../../results/work/W681/audit.json) reproduced the complete sorted target digest by stepping every seed. For an offset d, let s = S × 16807^(−d) mod p. Possible 32-bit inputs have the form s + j p, s + j 2³¹, or s−1 + j (p−1), for nonnegative j within u32. Their union has **80 distinct integers across the 16 offsets below**. None belongs to the 9,600. This checks exact absence without relying on the forward search.

| d | Required seed | d | Required seed | d | Required seed | d | Required seed |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 234899046 | 26 | 315037197 | 81 | 54854256 | 2460 | 1237807406 |
| 1 | 816101205 | 29 | 1152981028 | 82 | 733165706 | 6068 | 1075543037 |
| 2 | 613231994 | 73 | 2079756922 | 83 | 2025887213 | 6724 | 102185994 |
| 9 | 1563305479 | 74 | 904630005 | 2214 | 2044476855 | 6806 | 1800843566 |

Conditioning a uniform PM state on matching the last 1, 2, 3 or 4 slots gives 4,751/26,188,825, 56/323,376, 1/4,049 and 0/50 in the primary menu. At 5 through 9 slots it gives 0/1 each. These denominators agree with W671. The 3-slot coincidence has no weight.

### Follow-ups and whole-menu coverage

Each fraction below has denominator 2,147,483,646. These are counts of distinct **pre-deal states**. The same 99,999 uniform targets are compared with each nested union. The rows are dependent.

| Last menu included | Own targets | Added | Union | Union % | Null hits in union | Expected | S |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 384,450 | 384,450 | 384,450 | 0.017902 | 17 | 17.90 | absent |
| Historical hashes | 12,676,544 | 12,292,094 | 12,676,544 | 0.590298 | 596 | 590.29 | absent |
| Program imports | 1,649,666 | 1,389,495 | 14,066,039 | 0.655001 | 666 | 654.99 | absent |
| Complete tables | 1,537,400 | 1,288,995 | 15,355,034 | 0.715024 | 732 | 715.02 | absent |
| Discard repeated draws | 1,226,471 | 1,204,680 | 16,559,714 | 0.771122 | 782 | 771.11 | absent |

* [Historical hashes](../../results/work/W681/expanded.json) used 10,614 byte strings, 15 hashes each, 794,482 seeds. No encoding failed. All 159,210 hash values and 360 plants checked. [Program imports](../../results/work/W681/imports.json) yielded 109,202 distinct legal states across 14 conversions and 14 successful plants.
* [Complete tables](../../results/work/W681/tables.json) gave 64 distinct setup costs. Five exactly repeat primary offsets. The 120 plants replayed 7,184 setup permutations, including the previous 6,889-draw XGAK expansion. All end at the correct planted deals.
* [Retry setups](../../results/work/W681/retry.json) used 33–41,962 draws per tested program and at most 2,429 in any single row. All 60 plants and 6,560 small inverse checks passed. The starting seed fixes when each row stops.
* [Union](../../results/work/W681/union.json) includes 130 W671 hash targets. Charging its entire 1,500-target list as well gives 16,561,084/2,147,483,646, still below .01. This overlap accounting concerns the short hash test only. The older world-coordinate and generator searches have different hypotheses.

[Control paths](../../results/work/W681/control_paths.json) link 782 distinct simulated matches and 130 prior overlaps to 1,098 routes before expanding input aliases. All 824 ordinary, 140 table and 59 retry setup replays agreed exactly. For example, 1395741121 is reachable in the expanded menu from 943799458 after nine steps, and in W671 from 1953700377 after four. Counting only identical (seed,offset) pairs would miss that overlap. This is a control target, unrelated to S.

### Follow-up 5 certificate — why a whole row cannot always end here

For an independent short witness, look back to the immediately preceding draw of the same bin as the final one. Let b be the number of distinct other bins strictly between those two occurrences. A row ending on this draw must have started after the previous occurrence. If b < q−1, no start can produce q distinct bins for the first time on this draw. Otherwise the backward window formula gives the exact interval. The test only checks the already specified q=n,n−1.

| Range | F last bin | Prior gap | b | R last bin | Prior gap | b |
|---:|---:|---:|---:|---:|---:|---:|
| 27 | 2 | 24 | 16 | 3 | 21 | 16 |
| 30 | 3 | 21 | 15 | 3 | 95 | 28 |
| 74 | 8 | 252 | 73 | 8 | 252 | 72 |
| 82 | 8 | 131 | 67 | 9 | 252 | 78 |
| 83 | 9 | 252 | 80 | 9 | 252 | 78 |

[Ten short witnesses](../../results/work/W681/witness.json) from witness.py. For instance, 243144623 × 16807^252 mod p = S. Under R(83) both give 9. Only 78 distinct bins occur in between, and finishing even 82 accepted draws requires at least 81. This rules out any positive number of such rows immediately before S, including setups with earlier unrelated steps.

More generally let L(t) be the shortest suffix through draw t with q different labels. The latest possible state index before starting a row that finishes **by** t is G(t)=t−L(t). So all start indices giving a finish in [u,v] are exactly [G(u−1)+1,G(v)]. Propagate this interval backwards for each row. Here 56/60 intervals are empty. In backward distances d from S the only nonempty cases are R(30) with forced last at 68–95, F(74) full at 225–252, F(74) forced at 209–224 and R(74) forced at 225–252. Those are 100 rule/start pairs, **72 different starts**. All re-simulated to S. None is a primary seed.

### Held-label relaxation

A held-label row in 83 bins can finish with only 81 accepted labels if the last remaining label is forced. Across all allowed variants the necessary test is now at least 80 other distinct bins since the previous occurrence of the last bin. The test is also sufficient for some permitted row because with exactly 80 one can exclude an unseen bin and force the last, and with 81 or 82 one can omit the exclusion. I cross-checked this reasoning by explicitly skipping each possible label.

**At most one such row can end here.** Only F(83) survives, with boundaries 251 and 252 draws before S. Neither boundary has even one incoming row of this broader kind. Thus two or more contiguous rows are impossible, including all five table lengths, even with arbitrary changes of held label, range and draw convention between rows. [Both inversions and 340 positive controls](../../results/work/W681/held.json) agree. This says nothing against ordinary descending swaps or removal from a shrinking pool.

### How often an unrelated source would match

The [exact cycle count](../../results/work/W681/conditional.json) uses the last occurrence of each bin to update G. For k consecutive rows, the difference Gᵏ(t)−Gᵏ(t−1) counts starts ending at t. All 60 totals equal 2,147,483,646. The generator has full order by testing every prime factor of p−1. Advancing half a period negates every state modulo p, which reflects each bin and preserves the equality pattern. The counter tested menu membership for **both** states in each pair. The two partitions handled disjoint pairs, with history loaded before counting. Each start multiplicity at S agrees with the separate backward interval. Small cycles passed 4,320 exhaustive start tests. Replaying both extremes of the largest interval for every rule also passed.

Only **466,592,722/2,147,483,646** states (21.73%) can end even one of the 60 retry programs. S can end four. This is a weak diagnostic on its own. More importantly the 0.7711% uniform-target coverage measures a different experiment from selecting a random start and finishing a particular retry program. The latter lands somewhere in the full menu with exact probability **0.8792% to 4.6350%**, exceeding 1% in 54 of 60 programs. The extremes are F(27) with a forced last bin for one row (18,880,077 starts) and R(82) collecting all bins for 30 rows (99,534,894 starts).

[The independent count](../../results/work/W681/collision.json) walked all 2,147,483,646 states backwards separately for each range and draw rule. It maintained the shortest forward windows containing the required number of distinct labels, then composed the finish indices. It reproduced every reachable count, match count, weighted total and S multiplicity. Both implementations passed separate exhaustive tests at moduli 31 and 43.

The following probabilities partition the whole-menu match for a uniform starting state passed through each of the 60 programs. Extrema in different rows need not occur in the same program.

| Matching route | Minimum starts | Maximum starts | Range |
|---|---:|---:|---:|
| Same retry program | 618,920 | 11,410,510 | 0.0288%–0.5313% |
| Only other retry programs among the retry hits | 3,020,613 | 73,426,466 | 0.1407%–3.4192% |
| Fixed-length menus only | 14,630,889 | 15,241,203 | 0.6813%–0.7097% |

Restrict the source to the 2,147,459,615 other numerical seeds by subtracting 24,031 from both the first row's numerators and the full denominator. A chance same-program attribution then occurs in 0.0277%–0.5302%. Even inside the list, 12–140 seeds per program share a terminal state with a different seed. Accepting any program greatly increases the scope for collisions. **No match to S was observed under any of these menus.**

### How much the stopping-point test depends on rounding

For x fixed, (n−1)x divided by p has remainder r. The only possible change in the integer index over the triangle is an increase by one across **ax+bp=p−r**. Ties take the high side. Moving slightly towards (0,1) makes every tie strict high and preserves finitely many strict comparisons, so no additional path exists only on a boundary. I used the exact clip helper from scripts/work/W671/rounding.py and independently swept the open intervals between line intersections. All calculations for the subdivision use integers or rational numbers.

* [Same convention as the deal](../../results/work/W681/rounding.json). The nine known indices leave 4.446% of the triangle. Through the previous repeat, the 82- and 83-bin cases have 310 and 282 distinct paths. They reach at most 78 and 80 distinct other bins respectively. No ordinary full row works, even forcing the last label. With one exclusion in 83 bins, the last row can start 225–252 steps back. At those 28 endpoints, both ranges together give 2,566 paths, at most **79** distinct other bins. Thus no second row works. The two algorithms agree on all paths and four positive controls.
* [Freely varying widths](../../results/work/W681/intervals.json). Scale the cut points by p n(n−1). All sample positions and width bounds are then integers. Rounding each cut up preserves both width bounds and all memberships in left-closed bins. For each bin and number of empty bins allowed, propagate intervals of reachable right cuts. Count a bin as occupied only with a sample inside. The bin containing the last sample has to exclude its two nearest neighbors. Once those neighbors are both present and their separation is at most 1/n, no earlier start can work. Reflecting the integer lattice gave the same decisions. The method passed 1,248 comparisons against 14,545 tiny partitions, plus four physical plants.
* The unequal-width test admitted 209–252 steps for the last row in 82 bins and 219–252 in 83 bins. Among the 88 preceding endpoint/range cells, 16 passed this necessary test, covering 216 possible total lengths. This weakens the exclusion for more general samplers. It yields no seed attribution.
* [Independent triangular sampler](../../results/work/W681/equal_width.json). Dropping the nine deal constraints admitted 225–252 steps for the last row with either 82 or 83 bins. This leaves 56 possible penultimate endpoint/range cells. The wider interval test already excludes 46 of them. Seven of the remaining ten admitted a second row, covering 196 distinct total lengths. Integer polygon clipping and the vertical sweep agreed on the 9,137 last-row paths and 17,525 paths in the ten preceding checks, with four positive controls. Thus even equal interior widths can escape the two-row obstruction if the sampler can change. Whether a **fixed** alternative setup sampler can produce a full table remains UNKNOWN. No resulting lengths were searched against words.

## Limits

The miss applies only to the listed words, conversions and setup programs. The 1,176 registry entries come from a prior research list. They do not establish which strings an author used. The tests did not cross every expansion with every other expansion. Spelling sources outside the list, other byte constructions, initialization code, reseeding and other program boundaries remain unknown. Accepting a free delay would make every legal seed appear to work because the multiplier has full period. The structural stopping-point results require consecutive draws immediately before S. They apply only when the program builds rows by collecting distinct bins.

The controls condition on a public candidate. They do not account for the original search that identified S or establish that a developer used the generator. No attempt was made to read a plaintext or infer an unknown key. The only observed Eye labels used were the nine known first cards, read in full and replayed. No gate was run.

## Next

I would stop this word list here. If an independent source documents how the program converts text to bytes and how many draws it consumes, a check against the predecessor table would take about 10–20 minutes. Without such evidence, more spelling changes or timing choices would mostly increase collision opportunities.

WORK_SUMMARY id=W681 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
