# W099 — Test copied cribs with a deterministic homophone tag (Codex worker, gpt-6.2-sol, 2026-12-03 12:48:06–13:41:05 UTC)

## Result

The frozen deterministic filter uniquely recovered all 48 synthetic passages and rejected all 144 original controls.
The second window resolved an ambiguity in 31 of 9,684 English starts and none of 10,489 Finnish starts when both single windows were ambiguous.
When the overlap was selected to match first, high-richness exterior shuffles produced false singletons at mean rates of 25.4% in English and 11.4% in Finnish.
Different natural passages reproduced both exact observed windows while disagreeing inside the aligned plaintext in 35 strict cases, including 18 for which the crib filter returned a singleton. All 35 admit complete no-double bodies.
The filter is a synthetic crib-screening tool. Its applicability to the Eye Messages and complete-message recovery remain unknown.

## Test as fixed before running

Frozen 2026-12-03T12:49:51Z. This is a synthetic crib prerequisite. Inputs are the two local Gutenberg editions `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`, the three named W072 scripts and their imported W012/W072 helpers. W072's independent-tag copy calculation found only 2.19–2.36% identical partitions conditional on two admitted encodings. Its shared-chart and chart-redaction experiments supplied a relation between charts. The earlier full-body Kalevala screen applied repeated-label consistency. W099 uses deterministic tags and independent charts with no disclosed glyph ties. The targeted ledger and map checks found no prior test of this specified pair. [W072](WORK_W072.md) · [I2228-2 audit](../check/CHECK_2228.md) · [Earlier Kalevala screen](../HOMOPHONIC_KALEVALA_SCREEN.md)

**Menu and sources.** Use W072's UTF-8/NFC/uppercase/NFC and A–Z/ÅÄÖ word tokenizer. Pool every start at a normalized word boundary on a physical verse line in runes I–L. Exclude headings, English titles and epilogue, and material outside the runes by the W072 delimiters. Accumulate exactly 32 letters, crossing verse lines as needed and staying within the rune. The last letter can fall inside a word. Include the first word of each line. Keep placement counts and grade uniqueness over distinct normalized 32-character strings. There is one menu per edition, with no ranking or extra offsets. In each edition, order the eligible first-word starts in runes XXVI–L by physical occurrence. Draw 24 uniformly in sequence using rejection of physical overlap within the same rune or duplicate normalized source. Use separate seeded streams per language, with an explicit 10,000-attempt cap for the entire 24-source draw. Source truths are freshly sampled and used for evaluation. Each truth remains in the dictionary by design.

**Encoding and observations.** Use three legal tags per letter. Rank is the zero-based index in `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ`. Emit the current letter with tag `(rank(previous) + 2 * rank(before previous)) mod 3` and a two-zero history at the start of each body. In each body, apply a separately shuffled bijection from all three tags of every letter appearing in that edition's verse to `0..3*a-1` for `a` attested letters. Body carriers are two uniformly drawn distinct 32-character normalized candidates from runes I–XXV. Split each carrier after 16 letters and insert the test source there. Require different final two letters before insertion and different suffixes, rejecting carrier pairs up to 10,000 attempts. Publish the 26 glyphs at source-relative offset 2 and the 24 at offset 6, zero-based. The 22 aligned cells occupy source offsets 6 through 27. The filter gets just these windows and their offsets, without carrier, source, tag or chart access. Index every candidate by the complete equality partitions predicted in both windows and query their intersection. Compare individual window list sizes, paired sizes and copy overlap equality. Keep all draws, including low richness and adjacent doubles, and report exact distinct-glyph counts for each window and joint richness strata.

**Controls.** One pair per plant per arm. (1) Encode the same source in the same carriers and charts with fresh uniform independent tags per position and per body. (2) In each window role, draw a fresh source placement uniformly from the edition's corresponding deterministic window-richness bin, rejecting the original normalized source and requiring the two replacement sources to be different normalized strings and physically nonoverlapping. Sample a pair independently before these exclusions, cap at 10,000 attempts, and encode in the same carriers and charts with the deterministic rule. (3) Use the deterministic plant and advance the right window one source cell, to offset 7, while disclosing offset 6 to the filter. All control arms use the same search menu and no other filter. Any control singleton counts as a false acceptance of the joint protocol. Record separately whether it returns the original source or a replacement and whether the overlap itself is compatible. Do not select among controls or combine their false acceptance rates.

**Decision.** Qualify the paired filter only if each language retains at least 18/24 true sources and gives at least 12/24 exact-source singletons, with at most 2/24 singletons in every control arm in each language. Failure to complete a control arm or an independent check leaves qualification unresolved. To test the claim about copies, also report aligned overlap agreement and the gain in exact singletons over the stronger single-window count. This is one tag law and one disclosed framing, without a fitted key, actual Eye input or owner recovery gate. Seeds are `99001..99005` for sources, carriers, charts, random tags and matched sources in English, with 100 added in Finnish. Draw all sources before constructing body pairs. Independently tokenize and enumerate the full candidate menu, re-encode every body and replay each observed overlap with explicit glyph-map checks. Brute-scan the candidate menu using bijections in both directions for cases 1, 7, 13 and 19 in every language and arm, and read every singleton in the receipt.

### Follow-up 1 — Enumerate the gain from the second window

Frozen 2026-12-03T12:55:25Z after the 48 plants each gave a singleton from either window alone. Keep the primary corpus, tag and framing. For every distinct dictionary string and every eligible later-half verse-line placement, count source-compatible strings from the left, right, and joint views. Also count them for the 22 aligned cells alone, the full same-chart union of 28 observed cells, and the strongest oracle with the actual tagged types in that union disclosed. Check the latter against the explicit sufficient statistic `(rank[letter 0] mod 3, rank[letter 1] mod 3, letters 2..29)`. Report singletons, how often the joint view resolves a case where **both** single windows are ambiguous, and how often the union or perfect chart could resolve residual joint ambiguity. Call the second chart-free window a material improvement in source identification only if it resolves at least 5% of the eligible later-half physical starts in each edition that were in the full primary source population, with both single views ambiguous. This 5% decision is separate from the primary qualification.

The census also prices attainable coverage. Retain every eligible first-word start and report counts for all, both windows with no adjacent doubles, both windows with no doubles and at most two repeated occurrences per window (at least 24/22 distinct glyphs), and the corresponding at-most-three condition. Repeat the fixed displaced control exhaustively. As absent-source controls, remove the exact normalized truth everywhere, and separately remove both the truth and every placement of a candidate within the source's rune when that candidate occurs nowhere else. Grade singleton impostors in each menu over the same source placements. Report the 32-character single-physical-line interpretation as a nested census using the very same full search menu and the same measures. Verify all compatible-set sizes with an independent representation that packs equal-position pairs rather than first-occurrence labels, independently recalculate the same-chart and oracle keys, and preserve representative residual collisions.

### Follow-up 2 — Exact false acceptance under full multiplicity matching

Frozen 2026-12-03T12:55:25Z. Use the same 48 truths, widths, candidate menu, and fixed offsets. Count discoveries only in the declared dictionary and give exact finite rates. For each plant, re-evaluate the independent-tag arm in two menus: (a) all uniform independent tag assignments per glyph position and per body, and (b) this same law conditioned to have the plant's full within-window multiplicity histogram in each window. Count both any candidate and a singleton. Sum each indexed pair's assignment weight `(3)_k` for each source letter with `k` induced classes, including weight zero for a mixed-letter class or more than three classes per letter. Compute the shape-conditioned denominators separately by a multinomial count over all three-tag occupancies per letter. Check weighted totals against exhaustive tag assignment on small strings and against a separate bitmap/mapping route on a fixed sample of actual positive and negative keys.

For unrelated deterministic sources, compute the exact false-acceptance probabilities under the primary matched-richness law, including its distinct-normalized-text, source-withheld and physical nonoverlap exclusions. Accumulate matching keys by product of their placement frequencies and subtract excluded pairs. Also run a stronger version with full within-window multiplicity histograms matched in both roles. Replay the corrections by direct Cartesian enumeration on tiny menus and 12 fixed seeded actual-pool subsamples per edition. Treat a null law as a material source of false singleton support if its mean exact per-plant probability exceeds 2/24 in either language, using the primary count threshold as a rate. These null calculations quantify the observed cohort without changing its decision and without extending the candidate menu.

The pre-run implementation fixes the actual-pool audit at the first six planted cases, both matching modes, with seeds `992201` in English and `992202` in Finnish. Draw up to 32 starts in each role pool and add nearby physical starts around the first eight such draws to exercise the overlap subtraction. Use both candidate-counting routes on these placements.

### Follow-up 3 — Compare with free homophone tags on the same glyphs

Frozen 2026-12-03T13:01:30Z. W072's reported rates condition on a different richness and admission rule. Make a direct comparison using the observed glyphs from all 48 primary plants and all three existing control arms. Also use every later-half first-word start in the independently counted no-double, at-most-two-excess census cohort (155 English and 31 Finnish placements). Keep the 32-character dictionary and offsets fixed, and check these strict plants using their deterministically emitted partitions with unrelated local glyph names. Use independently shuffled charts in each strict pair, drawing in verse order from seed `993301` in English and `993302` in Finnish.

Compare W099's deterministic lookup with two versions of W072's free three-tags-per-letter compatibility. In the first version, independently enforce the full glyph-to-letter consistency and three-glyph-per-letter cap in each window and intersect the two lists. In the second, also require a single free tagged stream over the overlapping source used in both bodies, with separate charts. A consistent overlap fixes a partial cross-chart bijection. For each source letter, link observed classes dictated by that bijection and pair as many other left/right classes as possible. The minimum pooled use is the larger of that letter's two local usages. Thus a copy-consistent overlap plus the two local capacity checks is necessary and sufficient for some shared stream. Verify this completion by direct finite enumeration and construct witnesses for sampled actual hits. Use repeat-equality bitsets for the free filter and brute-check both full local lists with W072's direct mapping method on primary cases 1 and 13 in all four arms per edition and the first, middle and last strict starts per edition. Retain all match counts and example competing strings. Call the deterministic law materially more selective on this calibration if it retains the truth for all primary plants and gives at least a 10 percentage-point higher exact-singleton yield than the free shared-stream rule in each language. Report the same comparison on the strict cohort and all control tallies, with no change to the primary qualification.

### Follow-up 4 — Hide the absolute window starts and the residue rule

Frozen 2026-12-03T13:04:50Z. Keep the two widths, source dictionary and reset convention. Search the complete left starts 2–6 and right starts 2–8, a menu of 35 offset pairs inside 32 copied letters after the two-cell warm-up. Test all nine homogeneous linear tag rules `a*rank(previous)+b*rank(older) mod 3` up to multiplication of tag labels by 2. Use the five representatives `(0,0), (1,0), (0,1), (1,1), (1,2)`. The other four have exactly the same partitions as their corresponding representatives under a within-letter label permutation. Apply four menus to the primary glyphs by crossing disclosed versus hidden offsets with fixed W099 versus pooled residue rules. The largest menu has 175 settings. The displaced arm knows only its actual `(2,7)` as the comparison truth so the flexible menu can legitimately recover it. The two unrelated primary arms are still false controls. Repeat the two hidden-offset menus on every strict plant from Follow-up 3.

Draw 24 fresh first-word sources per edition from the later halves, excluding normalized duplicates and physical overlaps with the primary and earlier fresh draws. Uniformly choose both absolute offsets in their respective menus and encode with W099's rule, the primary carrier law and independent charts. Controls keep the same framing distribution. Encode the same source with fresh independent uniform tags; separately use two distinct nonoverlapping sources, excluding the truth, whose window richness matches the respective observations at the chosen offsets. Keep every fresh plant. Use the 10,000-attempt primary caps, running seeded streams for source, offsets, carrier, chart, IID tags and richness-matched replacements in that order. Seeds are `99401..99406` English and `99501..99506` Finnish. Grades require at least 18/24 truths retained and at least 12/24 unique exact (source, offsets, rule class) triples per edition in both cohorts for a hidden-offset menu. Apply the primary at-most-2/24 threshold to each unrelated control arm and cohort, counting any singleton source as false acceptance. Report source, law-class and offset identification separately, retaining the exact matching triples without tie-breaking.

Before querying source, reject an offset pair only if the two window restrictions disagree as partitions on their proposed intersection. Independently validate that pruning with direct glyph bijections and compare all accepted tuples with a different tag calculation and packed pairwise-equality keys for cases 1 and 13 from each fresh and primary copy cohort, both inherited unrelated control arms for case 1, and the first strict plant per language. Verify the inevitable subset of aliases obtained by moving the 32-character dictionary start along the same rune to a neighboring word while leaving the observations on the same physical letters. Record the lower bound separately from other aliases.

### Follow-up 5 — Condition the controls on no doubles and high richness

Frozen 2026-12-03T13:08:58Z. Use all 155 English and 31 Finnish strict source placements from Follow-up 3. Their no-double and at-most-two-excess cut applies to the actual observations in both roles. Under independent uniform tags on the same source, condition on no doubles and the full multiplicity histogram in each role. Compute exact false-acceptance probabilities under that condition. Independently check the per-window denominator by summing the exact histogram counts at that excess and comparing to W072's proper-coloring occupancy formula. On unrelated deterministic sources, match both full multiplicity histograms and both no-double states, sampling from each source edition with the primary exclusions. Count both nulls exactly with the standard same-edition menu and with the union of the two edition menus. The pooled menu pretends the language is undisclosed. Also report cross-edition candidates and changes to plant uniqueness. In each menu, require at least half the strict plants in each edition to give the correct singleton and a mean exact singleton rate at most 2/24 in each fully defined control. Keep the denominator of all original eligible verse-line starts visible so this conditional grade supplies no claim about unconditional yield.

Use the first six qualifying physical placements per language (both source specification modes) for the actual-pool overlap replay with seeds `995501` and `995502`. Run the paired-tag shape check on all strict observations. Repeat against whole tiny tag menus up to width 6 and direct equal-pair reconstructions on the strict cohort. These are additions to the fixed primary result.

### Follow-up 6 — Can the strict windows extend to complete no-double bodies?

Frozen 2026-12-03T13:11:37Z. The window test leaves both ends of each 32-character copy and its carriers unconstrained. With the fixed tag law, any adjacent equal letters at source positions `i,i+1` for `i>=2` emit equal glyphs exactly when the residues of source letters `i-2,i-1,i` sum to zero modulo three. Such a double is independent of the prior carrier or glyph chart. Count intrinsic blockers in the full 32-character strict sources, including the two trailing pairs beyond the observed union. Recheck the criterion by a complete encoder replay. Evaluate the original body law exactly for the 186 strict placements and the 48 primary plants: insert the same source between the 16-letter halves of each early-half carrier candidate from runes I–XXV. Count the probability both full 64-glyph bodies have no doubles under the same ordered-pair carrier law as the primary, including its requirement for distinct final-two prefix strings and distinct suffixes. Precompute carrier interiors and inspect the three potentially context-sensitive adjacent pairs per join. Independently re-encode every full body in a fixed sample of 256 carriers for the first, middle and last case of both source cohorts and both editions, and replay the probability arithmetic by a direct Cartesian comparison within the first 32 of those carriers. Seeds `996601` English and `996602` Finnish. Report the actual 48 inherited pairs as well.

As a second control, use IID tags on each full body with its letters fixed. Give the probability that a pair has no adjacent equal glyphs under the exact same carrier law. Each equal-letter neighbor is an edge of a path on IID tags, with proper-coloring survival `(2/3)^k` for `k` such edges. Independently count colorings by a three-state dynamic program on the audited full bodies. Call the short-window result broadly viable under the complete carrier law only if the mean paired no-double probability is at least one-half in each edition's strict cohort. In a separate natural-context census, center each eligible later-half 32-character first-word start in a contiguous 64-, 96- or 128-character body of the same verse, with equal-sized left and right flanks and a reset at body start. Drop only the contexts that would cross the rune's ends. Count no-double bodies and the strict-window intersection at all widths, compare with the exact same-source IID expectation, and independently replay all bodies using direct type generation. No Eye body lengths are inputs.

### Follow-up 7 — Test one source substitution in either copy

Frozen 2026-12-03T13:16:58Z. Keep the disclosed offsets, fixed tag law, and 32-character edition menu. Use all 48 primary plants and all 186 strict placements. For each, change one normalized source letter in just one body. Enumerate both roles, all 32 sites and every different letter from the edition's verse inventory. Count exact-filter truth retention, candidate singletons and visibly changed partitions by position and role. A change at site `i` can affect only latent types at `i,i+1,i+2`. Implement the enumerator by updating those types and check against full independent re-encoding for all substitutions in the first, middle and last case of both source cohorts and both editions.

Then evaluate a repair filter that accepts a source if one window fits exactly and the other fits after at most one substitution in that body. Either side may be the changed one. Draw one substitution per primary plant, independently and uniformly over roles, sites and alternate letters. For a strict sensitivity, draw up to 24 different physical placements without replacement from each strict pool and apply the same mutation law. Process primary plants first, then strict draws, with seeds `997701` and `997702`. Keep invisible mutations in the denominator and summarize visible cases separately. Use the existing IID tag, richness-matched unrelated and displaced primary pairs as nulls at the disclosed registration. Qualify repair only if it retains at least 18/24 correct primary sources and uniquely identifies at least 12/24 in each language, with at most 2/24 singleton controls per arm and language. This can only certify a near-copy candidate. Independently replay the whole candidate set for primary repair cases 1 and 13, strict repair cases 1 and 13, and the first case of each null arm by testing glyph bijections on fully re-encoded strings.

### Follow-up 8 — Condition the nulls on the overlap already matching

Frozen 2026-12-03T13:23:24Z. A corpus search prompted by a known isomorph starts with matching overlap partitions. The primary controls usually fail this condition before the crib search. Keep the 48 primary and 186 strict sources and the same-edition dictionary. For each plant, fix its exact observed 22-cell partition as well as both full-window multiplicity histograms and each window's binary no-double status. In the first null, choose each role independently and uniformly over equality-partition extensions of that fixed overlap to the role's full window, preserving its two fixed shape properties. The outside cells are the left four and right two. Count all extension pairs and count those that lead to some dictionary source or a singleton. Also give wrong singleton rates when the plant truth is removed everywhere from the dictionary. Independently replay extension denominators for the first, middle and last case of both cohorts in both editions by enumerating canonical assignments to observed and new classes in a different order. Check the matching numerators by explicit candidate glyph bijections and overlaps on those cases.

In the second null, draw two unrelated deterministic source placements from the fixed edition, each matching its role's full multiplicity histogram, no-double status and exact overlap partition. Exclude the plant truth, identical normalized sources and overlapping placements as in the main matched-source null. Count exact probabilities over all available draws. A source could have no unrelated controls with this conditioning, so report support counts and leave those probabilities undefined. Independently replay the exact grouped numerators and denominators via literal pair enumeration on the first, middle and last plant in each cohort and each edition. The fixed threshold is mean singleton probability at most 2/24 over supported cases of each law, cohort and edition. Report separately how often the fixed overlap alone gives a singleton, how often a matched completion returns the original, and whether most apparent uniqueness was already selected by the overlap. This follow-up explicitly separates evidence from a matching overlap from evidence added outside it.

### Follow-up 9 — Replace the residue formula with any table on the same nine histories

Frozen 2026-12-03T13:27:31Z. Keep the two disclosed window offsets and the same-edition menu. Replace the fixed linear coefficients with an unknown table `T[3*(rank(older)%3) + (rank(previous)%3)]`. Each of nine histories takes one of three tags. Identify tables that differ only by a global renaming of the tags, leaving 3,281 canonical tables. Keep independent charts and require one table for both windows. Start with the two-window free-homophone candidate set. For occurrences of the same candidate letter in one window, equal observed glyphs constrain the two history entries to agree, and different observed glyphs constrain them to differ. Check the intersection of exact table masks. Verify the table census against all 3⁹ labelled assignments, and audit the complete table as well as a competing source, when present, for primary and strict cases 1, 13 and 24 in both languages and both copy and null arms. Use literal re-encoding under every canonical table in those audits.

Use the 24 primary sources per edition and sample 24 physical strict starts per edition without replacement. Give each plant one control from Follow-up 8's uniform exterior extensions, so the control shares the exact overlap partition, full histogram and binary no-double status with the plant. In English use seed `999901` and in Finnish use `999902`. Draw the strict roster first, then process primary and strict in that order. Draw independently from sorted canonical extension lists for each role. Run both the fixed W099 rule and the full table menu on the same packets. Report exact retained-source, unique correct-source and uniquely identified-table counts and false singleton counts. A menu qualifies in a cohort if each edition retains at least 18/24 truths, gives at least 12/24 correct source singletons, and gives at most 2/24 control singletons. Retain all draws, including a control equal to the original partition pair. This measures the cost of allowing arbitrary tag values on the same two-letter history.

### Follow-up 10 — Certify natural false copies with the full observed fingerprint

Frozen 2026-12-03T13:30:05Z. Follow-up 8 includes controls with exactly the original two fingerprints. Separate this irreducible case from controls with genuinely different exterior cells. For each of its 48 primary and 186 strict placements, remove the original fingerprint pair from the uniform exterior null and recompute the singleton rate on the remaining support. Also subtract all replacement source pairs that yield that exact original fingerprint pair from the matched natural null, and recalculate its remaining rate. In both cases remove only the fingerprint pair, rather than deleting the true source or an entire matching class of overlaps. Keep the same 2/24 threshold and require at least half the strict placements in each edition to have support in a restricted arm before interpreting its mean as a cohort calibration. Record unsupported denominators.

Independently count all pairs of distinct nonoverlapping verse placements that reproduce the two exact observed fingerprints while excluding the original normalized source. Among them count pairs with unequal normalized plaintext in the 22 aligned cells. Compare literal pair counts with placement-frequency products corrected for same-text and physical overlap. For every plant with a witness, construct a complete independent chart for each replacement body, using the observed glyph names in the primary cohort and fixed anchor names in the strict cohort. Re-encrypt the two windows fully and verify that the substituted bodies can be different plaintexts on their aligned cells. Report the same distinctions for cases whose original corpus source was a singleton. These witnesses concern the published synthetic windows and do not claim equivalence of complete ciphertexts.

### Follow-up 11 — Check whether an overlap repeat rescues strict calibration

Frozen 2026-12-03T13:34:18Z. Stratify the complete strict cohort by the excess of the 22-cell overlap, which can be zero, one or two. Use the same exact conditioned nulls from Follow-up 8 and the exact-fingerprint witnesses from Follow-up 10. Form one prospective diagnostic subset by requiring at least one repeated class in the overlap. For that subset to support calibration, require at least half the strict cohort to qualify for the subset in each edition, at least half of its cases to give the correct singleton, at least half to have defined probabilities in each null, and mean singleton probability at most 2/24 in each supported arm. Retain the zero-excess and smaller strata and their exact denominators. Compare the overlap excess from the latent types with the count from the released glyph equality partitions under independently renamed charts. This is a fixed stratification of the finite cohort.

### Follow-up 12 — Check exact false copies against the complete-body no-double rule

Frozen 2026-12-03T13:37:52Z. For all 35 strict placements with exact false-copy witnesses that disagree on at least one aligned letter, revisit every distinct replacement pair with those exact fingerprints and different aligned plaintext. Require two complete clean 64-character bodies under the same early-half carrier law as Follow-up 6, including different final-two prefix strings and different suffixes. Also require a legal clean pair for the original copied source. Count all such replacement placements, and count plants with at least one witness, including original dictionary singletons. A single certified witness establishes that the complete-body no-double condition alone is insufficient to resolve that observation. Zero would close this finite carrier/placement intersection.

Use the intrinsic-source and carrier-interior checks from Follow-up 6. Compress each compatible carrier set to at most five representatives that preserve existence under the carrier-pair exclusions. Starting with one feasible carrier, keep two distinct suffix values among carriers with a different final-two prefix, and two distinct prefixes among carriers with a different suffix. Verify the compression exhaustively for all subsets of a 3×3 prefix/suffix grid and compare with a direct scan of all early-half carriers for the first, middle and last involved source in each edition. Re-encrypt each retained original and replacement body under a complete chart and check every full body for adjacent doubles. Check that the selected originals and alternatives reproduce the same observed glyphs in the two windows. Count and retain unsupported pairs as zeros in this exact feasibility pass.

## What was run

Run commands use `python3 -B` from the repository root. The receipts contain input SHA-256 values, menus and case rows.

| Run | Entry point under `scripts/work/W099/` | Completed work | Wall seconds |
|---|---|---|---:|
| Fixed test | `paired.py` | 48 plants, 144 controls, 384 body re-encodings and 32 brute-force query replays | 137.215 |
| Full verse census | `corpus_census.py` | 192,032 distinct strings across the two edition menus and 20,173 later starts, with 1,152,192 signature checks | 100.686 |
| Exact nulls | `exact_nulls.py` | Four finite null laws per plant, two exact arithmetic routes, 1,790 tag-weight checks and 24 actual-pool Cartesian audits | 144.088 |
| Free-tag comparison | `free_tags.py` | 192 inherited pairs and 186 strict plants, 22 full-menu brute query replays and 55 finite shared-chart completion checks | 99.244 |
| Unknown offsets and tag law | `registration.py` | 522 scored pairs, including 48 new copies and their 96 controls, and 70 independent packet/rule replays | 441.027 |
| Strict nulls and pooled dictionary | `strict_nulls.py` | 186 strict placements, 192,032 pooled strings, 241 tiny shape counts and 55,350 eligible audited source pairs | 270.988 |
| Complete no-double bodies | `body_support.py` | Exact carrier expectations for 234 plants, 3,072 complete-body checks and 11,760 independently checked carrier pairs | 228.623 |
| Single-source-letter edit | `one_edit.py` | 353,280 mutation trials, 8,448 independent mutation re-encodings and 14 complete repair query replays | 67.266 |
| Nulls with a preselected overlap | `known_overlap.py` | 234 conditioned cases, 24 independent extension-set checks and 74,162 direct physical-pair comparisons | 143.567 |
| Arbitrary tag table | `table_bank.py` | 3,281 canonical tables, 96 copy/control pairs and 134,521 literal table replays | 34.749 |
| Exact false-copy witnesses | `false_copies.py` | 234 exact-fingerprint pools, with 70 full chart/body re-encryptions | 21.737 |
| Strict overlap-repeat strata | `overlap_strata.py` | 186 strict placements re-encoded with independent charts | 1.715 |
| No-double false-copy witnesses | `clean_false_copies.py` | All 35 distinct-plaintext cases, 8,192 finite carrier-exclusion checks and 140 full chart/body re-encryptions | 28.361 |
| Final audit | `verify.py` | All 192 primary query sets, 6,371,479 exact exterior pairs counted, 1,598,018 natural control pairs replayed and 210 stored witness bodies checked | 53.394 |

The first strict-null run stopped on an assertion that required every exact-shape source pool to support a nonempty pair draw. I corrected the reporting path to retain zero-denominator rows and ran the same frozen law from the start. The first false-copy run reached receipt writing with byte-valued synthetic glyph names. I serialized those names as integer arrays and reran the identical test. Neither correction changed the test settings or decision rules.

The final audit independently reproduced the seeded primary roster, glyphs and candidate sets. It recomputed every fixed-overlap denominator by counting attachments of exterior blocks, and reproduced the conditioned natural null by direct Cartesian comparison. The Finnish strict null with no support had zero eligible left sources after withholding the original and 866 eligible right placements. The 14 receipts total 3,042,883 bytes, with a largest file of 535,881 bytes. [Verification receipt](../../results/work/W099/verification.json)

## Results

### Fixed paired test

| Edition | Dictionary placements / distinct strings | Source-line starts | True texts retained | Correct paired singletons | Left / right singletons | Controls with any match, tags / unrelated / displaced |
|---|---:|---:|---:|---:|---:|---:|
| English | 128,941 / 127,142 | 9,684 | 24/24 | 24/24 | 24 / 24 | 0 / 0 / 0 of 24 each |
| Finnish | 68,004 / 64,890 | 10,489 | 24/24 | 24/24 | 24 / 24 | 0 / 0 / 0 of 24 each |

Both languages cleared the frozen qualification. All 48 correct overlaps agreed, and all 144 controls disagreed on the proposed overlap. In the unrelated control, at least one window matched a dictionary source on all 48 trials. Pairing is useful here to reject the false copy relation. It added no new correct singleton on the primary plants. I read all 48 selected normalized snippets. Examples are `NURSEDBYFOULANDSLIMYSERPENTSNORT` (English rune XXX) and `LÄHENYTTIELTÄMATKAMIEHENEESTÄKUL` (Finnish rune XXVI). [Primary receipt](../../results/work/W099/primary.json)

English richness ranged from 17–23 in the 26-cell window and 17–22 in the 24-cell window. Finnish ranged from 15–22 and 14–20. Twenty English and nine Finnish pairs had no doubles in either window. All 48 plants stay in the denominator, and the receipt gives exact counts for each ordered pair of window richness values. The verse inventories used 78 English and 60 Finnish legal tagged types before either chart relabelled them. [Primary receipt](../../results/work/W099/primary.json)

### Census of identification and unavoidable ambiguity

| Later-half start census | English | Finnish |
|---|---:|---:|
| Later-half line starts | 9,684 | 10,489 |
| Left / right singleton | 9,234 / 9,176 | 10,320 / 10,250 |
| Joint singleton | 9,483 | 10,393 |
| Joint singleton with both single windows ambiguous | 31 (0.32%) | 0 |
| Full 28-cell union recovers a singleton where joint was ambiguous | 8 | 4 |
| Known tagged types still admit more than one 32-character source | 116 | 68 |
| No doubles in both windows | 7,078 | 6,044 |
| No doubles and at most three excess cells in each window | 628 | 151 |
| No doubles and at most two excess cells in each window | 155 (1.60%) | 31 (0.30%) |
| 32 normalized characters from the first word on one physical line | 370 | 1 |

The second window fell below the frozen 5% improvement threshold. The strict English cohort gives a qualified contrast. In that cohort 18/155 placements became singletons where both single views were ambiguous. The corresponding Finnish count was 0/31. Even with the named tags known, `SPAKETHERECKLESSLEMMINKAINENTHES` and `SPAKETHERECKLESSLEMMINKAINENTHUS` remain indistinguishable by these windows. The displayed cells end before the differing letter. [Census receipt](../../results/work/W099/census.json)

Removing the known normalized truth returned a wrong singleton on 143 English and 85 Finnish starts. Removing its rune as well left 86 and 51. The one-cell displaced control returned four English and one Finnish singleton in the complete later-half census. All five named the original passage at the wrong registration. The nested same-physical-line interpretation had 369/370 English and 1/1 Finnish correct singletons on its small enrolled census. [Census receipt](../../results/work/W099/census.json)

### Exact false acceptance on the primary cohort

| Null law | English mean singleton probability | Finnish mean singleton probability |
|---|---:|---:|
| Independent tags | 3.60 × 10⁻⁵ | 1.83 × 10⁻⁸ |
| Independent tags, full multiplicity matched | 3.34 × 10⁻⁴ | 1.59 × 10⁻⁶ |
| Unrelated deterministic passages, richness matched | 8.22 × 10⁻⁷ | 1.11 × 10⁻⁶ |
| Unrelated deterministic passages, full multiplicity matched | 1.10 × 10⁻⁶ | 2.43 × 10⁻⁶ |

These are finite probabilities averaged over the 24 observations per edition. All 192 null cells had a defined denominator. The strongest trial-specific singleton probabilities were 0.00625 in English and 0.0000233 in Finnish. The per-window weights matched complete tiny tag enumerations for 63 source strings. Ten finite source-pair cases and 61,964 admissible Cartesian actual-subset pairs checked the exclusion arithmetic. [Exact-null receipt](../../results/work/W099/exact_nulls.json)

### Free tags on the same glyphs

| Cohort | Free shared-stream singleton | Deterministic singleton | Free / deterministic median lists |
|---|---:|---:|---:|
| English primary | 21/24 | 24/24 | 1 / 1 |
| Finnish primary | 24/24 | 24/24 | 1 / 1 |
| English strict | 0/155 | 139/155 | 94 / 1 |
| Finnish strict | 3/31 | 30/31 | 13 / 1 |

The frozen 10-point improvement on the primary cohort held only in English. On the strict cohort the same deterministic rule reduced the free-tag lists substantially in both languages. In the IID tag controls the free independent-window filter produced 23/24 English and 24/24 Finnish singletons. All could be rejected by requiring the registered overlap to come from one tagged copy, without knowing the tag law. [Free-tag receipt](../../results/work/W099/free_tags.json)

### Hidden registration and tag-rule class

| Cohort | Fixed tag, hidden offsets, correct unique triple | Five rule classes and 35 offsets, correct unique triple |
|---|---:|---:|
| English primary | 23/24 | 23/24 |
| Finnish primary | 24/24 | 24/24 |
| English fresh | 21/24 | 21/24 |
| Finnish fresh | 24/24 | 24/24 |
| English strict | 123/155 | 105/155 |
| Finnish strict | 30/31 | 30/31 |

Both expanded menus qualified. The 175-setting menu returned no candidate in any of the original or fresh unrelated and IID-tag controls, 192 pairs across the two editions and cohorts. With the offsets undisclosed, it correctly identified the offset-7 registration in all 48 original displaced pairs. Every copied truth remained in the menu. In strict English, the larger menu gave 106 unique sources but only 105 unique source/rule/offset triples. [Registration receipt](../../results/work/W099/registration.json)

Some ambiguity comes from the source boundary. `EATTHEGOODTHINGSFROMHISBASKETKUL` at offsets (5,8) and the next word-start source `THEGOODTHINGSFROMHISBASKETKULLER` at (2,5) use the same physical cells in the verse. This unavoidable word-start alias was certified for one original and two fresh English pairs and for two strict English pairs. The recorded alternative laws and offsets distinguish source uncertainty from cases where only the settings were ambiguous. [Registration receipt](../../results/work/W099/registration.json)

### Strict false acceptance with or without a supplied edition

| Strict cohort and dictionary | Correct singletons | IID tags matched on histogram and no doubles | Unrelated source null with the same matching |
|---|---:|---:|---:|
| English, own edition | 139/155 | 1.586% | 0.755% |
| English, pooled | 138/155 | 1.545% | 0.717% |
| Finnish, own edition | 30/31 | 0.459% | 0.018% |
| Finnish, pooled | 30/31 | 0.600% | 0.025% |

These are mean exact singleton probabilities under the two shape laws. One Finnish placement had no legal unrelated control draw in either dictionary. The unrelated Finnish mean covers the other 30, and the missing value remains undefined. The largest individual English IID-tag false singleton rate was 1/3, even though its mean was under the frozen threshold. Pooling added foreign-edition candidates to two English placements and one Finnish placement. For example, `INTHEPATHWAYIWOULDTRAVELWHOBESTO` and `VAIONKOSUENREPIMÄMETSÄNKARHUNKAA` match the same partitions. [Strict-null receipt](../../results/work/W099/strict_nulls.json)

### Complete-body no-double support

| Cohort | English deterministic / IID no-double pair | Finnish deterministic / IID no-double pair |
|---|---:|---:|
| Primary sources | 35.02% / 28.44% | 8.90% / 6.64% |
| Strict sources | 45.09% / 30.54% | 22.09% / 10.67% |

Neither strict edition reached the frozen 50% complete-pair viability rule. The actual primary carriers gave 8/24 clean English pairs and 3/24 Finnish. An intrinsic double outside the warm-up is unavoidable under any prior carrier on 5/24 English and 15/24 Finnish primary sources, and 1/155 English and 0/31 Finnish strict sources. The other failures are sensitive to carrier choice. The exact law enumerates 5,285,392,576 English and 1,323,738,008 Finnish allowed ordered pairs through counts, with no simulation cap. [Body-support receipt](../../results/work/W099/body_support.json)

| Centered verse length | English clean / all | Finnish clean / all | English strict and clean | Finnish strict and clean |
|---|---:|---:|---:|---:|
| 64 | 4,773/9,653 | 2,896/10,439 | 111/155 | 18/31 |
| 96 | 3,326/9,608 | 1,573/10,393 | 77/155 | 11/31 |
| 128 | 2,344/9,583 | 839/10,351 | 54/155 | 8/31 |

For comparison, the same-source IID tag expectation at length 128 was 2,427.58 clean English and 786.10 clean Finnish in the full populations, and 42.12 and 3.09 in the strict subgroups. These outcomes use natural flanks in the same edition. [Body-support receipt](../../results/work/W099/body_support.json)

### One source substitution

The exact filter retained the true source only when the substitution left the observed equality partition unchanged. This happened in 13,295/38,400 English and 8,799/29,184 Finnish primary mutations. In the strict sets, 110,844/248,000 English and 15,109/37,696 Finnish mutations were invisible. The exact filter returned a wrong singleton on 801 strict English mutations and zero in strict Finnish. The two unused trailing letters of the right-hand recording can never change that window, and a substitution at source offset 4 can change it through the two-letter history. [Single-edit receipt](../../results/work/W099/one_edit.json)

Allowing at most one substitution in either copy recovered 24/24 exact primary sources uniquely in each language, including all 19 English and 17 Finnish visibly changed calibration cases. It gave 23/24 strict singletons per language and rejected every inherited control. The two ambiguous cases include `KORVALLATULISENKOSKENPYHÄNVIRRAN` and `KORVALLETULISENKOSKENPYHÄNVIRRAN`, which can both fit without invoking a visible edit. The edit filter's grade covers near-copy source identification with a fixed one-letter budget. [Single-edit receipt](../../results/work/W099/one_edit.json)

### False acceptance when the overlap already matches

| Cohort | Overlap alone names one source | Exterior-shuffle singleton | Exterior-shuffle singleton with truth withheld | Matched unrelated-source singleton, supported cases |
|---|---:|---:|---:|---:|
| English primary | 24/24 | 3.594% | 0% | undefined, 0/24 |
| Finnish primary | 24/24 | 0.875% | 0% | undefined, 0/24 |
| English strict | 15/155 | 25.364% | 6.934% | 16.632%, 121/155 |
| Finnish strict | 6/31 | 11.359% | 3.230% | 0.163%, 6/31 |

Both strict exterior means exceeded 2/24. Forty-two English and four Finnish strict placements permitted only one exterior fingerprint pair under the conditioning, so those controls necessarily reproduce the planted pair. Even if that pair is removed, English strict unrelated-source controls yielded a singleton on average 14.816% of the time across 108 supported cases. Finnish had only five supported placements for that last comparison. The exterior-shuffle mean after removing the original fingerprint pair fell to 3.065% across 113 English cases and 0.0052% across 27 Finnish cases. [Conditioned-null receipt](../../results/work/W099/known_overlap.json) · [Exact-fingerprint receipt](../../results/work/W099/false_copies.json)

The exact-fingerprint test counted 5,934 English replacement-pair instances over 34 strict plants with differing aligned plaintext, and one Finnish pair. Eighteen English plants still had a singleton source in the crib dictionary. For example, the singleton `RUSHESBYTHEMONHISJOURNEYGALLOPSO` has a certified alternative made from `ITTHATSUCHEVILTHINGSCOULDHAPPENT` and `WITHLAMBKINSLINGEREDWITHTHEFERNS`. The two alternative passages differ at 21 of the 22 aligned letters. Two complete legal charts reproduce exactly the observed window glyphs from these different passages. [Exact-fingerprint receipt](../../results/work/W099/false_copies.json)

### Arbitrary history tables and repeated overlaps

| Cohort | Fixed rule correct singletons / control singletons | All 3,281 tables correct singletons / control singletons | Unique exact source and table |
|---|---:|---:|---:|
| English primary | 24 / 2 of 24 | 23 / 3 of 24 | 3/24 |
| Finnish primary | 24 / 1 of 24 | 24 / 1 of 24 | 1/24 |
| English strict | 23 / 8 of 24 | 5 / 2 of 24 | 0/24 |
| Finnish strict | 23 / 2 of 24 | 20 / 4 of 24 | 0/24 |

Allowing arbitrary tables on the same nine histories failed the paired calibration. All true sources survived, and additional tables or sources usually remained possible. In high-richness English the wider menu returned more nonempty controls while converting most to multi-source lists, so its lower count of control singletons does not signal improved discrimination. [Tag-table receipt](../../results/work/W099/table_bank.json)

Requiring a repeated glyph class in the common window kept 121/155 English and 29/31 Finnish strict placements. Mean exterior-shuffle singleton rates were still 30.32% and 12.13%. The two-excess overlap subtype consumes the entire permitted repeat budget, so neither exterior can add another repeat. The six exterior cells are therefore determined as distinct new classes, and the exterior control always matches for the 30 English and three Finnish cases in this subtype. Even in the one-excess English subtype, the unrelated-source singleton mean was 15.07% on 85 supported placements. [Repeat-strata receipt](../../results/work/W099/overlap_strata.json)

### Complete bodies for both explanations

All 34 English cases and the one Finnish case with a false exact fingerprint still had a false copy after requiring no doubles throughout both 64-glyph bodies, with separate eligible carriers and complete bijective charts. The genuine copies also had a feasible no-double pair for each observation. The constraint retained 5,570 English replacement-pair instances and the Finnish pair, with at least one witness for every contested plant. The English singleton example above still has seven false replacement pairs. The missing distinctions are in the plaintext and beyond the observed windows, so the certificates establish ambiguity under this disclosure even with the whole-body no-double prior. [Complete-body witness receipt](../../results/work/W099/clean_false_copies.json)

## Limits

The primary grade is for two short windows, one fixed deterministic law, two public dictionaries and synthetic independently labelled bodies. Source uniqueness inside a dictionary can coexist with a false assumption that the two observed passages have the same plaintext. The known-overlap controls and exact natural witnesses demonstrate that distinction even with perfect glyph recordings. The natural corpus census and carrier experiment leave the actual Eye source, chart, tag rule, no-double mechanism and full-text recovery unknown. No Eye data was read or fitted. The owner recovery gate remains untested.

The fixed source, tag, chart, offset, edit and carrier menus are complete. A further discrimination test would need additional observations or an independently chosen corpus and body law.

## Next

- Test whether a longer overlap or a third independently framed window rejects the certified different-source pairs, with full observed-overlap controls fixed before drawing new cases. About 50–70 minutes.
- Test the protocol on an independently sourced corpus under a rule that accounts for no doubles throughout complete bodies. Freeze the corpus and compare both fixed overlap and false-copy controls before any owner-gate proposal. About 60–90 minutes.

WORK_SUMMARY id=W099 verdict=TOOL readable=no gate=none eye_data=no minutes=53
