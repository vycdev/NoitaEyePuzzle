# Pair attribution of S2 — step 575

**ATTRIBUTION_UNSTABLE.** The Eye has 66 returns at 1,152 opportunities. E1/W1 carries 18/66 (27.3%), E4/E5 carries 11/66 (16.7%), and the six intended long-opening pairs carry 35/66 (53.0%); their opportunity share is 192/1,152 (16.7%). This is a descriptive comparison, not a random-cipher null or a cipher-family exclusion. No readable text appeared or was sought.

The Eye is above the 97.5th percentile of individual saved and fresh groups for both designated-pair and long-opening shares in both families. Its largest-pair share and concentration are above saved LF4, but inside the fresh LF4 central interval; all four placements remain above both K0 intervals. The predeclared placement rule therefore yields ATTRIBUTION_UNSTABLE. Individual-group intervals are prediction summaries, not confidence intervals for cohort medians.

|Reference|n|Designated share 2.5 / 50 / 97.5|Eye midrank|Largest pair share|Eye midrank|Long share|Eye midrank|Concentration|Eye midrank|
|---|---:|---|---:|---|---:|---|---:|---|---:|
|saved_K0|384|0.000 / 0.019 / 0.120|1.000|0.053 / 0.098 / 0.226|0.995|0.071 / 0.196 / 0.439|1.000|0.034 / 0.048 / 0.091|0.995|
|fresh_K0|64|0.000 / 0.019 / 0.118|1.000|0.057 / 0.096 / 0.203|1.000|0.082 / 0.192 / 0.451|1.000|0.034 / 0.048 / 0.096|1.000|
|saved_LF4|32|0.000 / 0.012 / 0.213|1.000|0.058 / 0.101 / 0.241|1.000|0.068 / 0.171 / 0.488|1.000|0.034 / 0.047 / 0.100|1.000|
|fresh_LF4|64|0.000 / 0.012 / 0.073|1.000|0.058 / 0.105 / 0.286|0.969|0.038 / 0.170 / 0.400|1.000|0.037 / 0.053 / 0.125|0.953|

Nearest-rank quantiles; midrank is (number strictly below Eye plus half ties) / number defined. Zero-S2 groups have missing shares. Full per-pair pooled numerators and denominators, group quantiles and rates, language and book strata, selected subsets and whole-group stratified bootstrap intervals are in the four SUMMARY files (for example [saved K0](../results/pair_s2_attribution_20261030/SUMMARY_saved_K0.json)). Saved K0, saved LF4, fresh K0 and fresh LF4 joint-floor subsets contain 179, 6, 30 and 12 groups respectively; those subsets are selected, not fresh unselected samples. The saved factories have unequal source allocations, and reused books are not independent corpora. Fresh comparisons preserve 64 matching trial/book/language blocks; the paired bootstrap resamples these whole blocks.

|Eye pair|Actual LCP|Intended role|Returns|Opportunities|
|---|---:|---:|---:|---:|
|E1-W1|24|24|18|32|
|E1-E2|24|24|2|32|
|E1-W2|2|2|1|32|
|E1-E3|2|2|0|32|
|E1-W3|2|2|1|32|
|E1-E4|2|2|1|32|
|E1-W4|2|2|2|32|
|E1-E5|2|2|0|32|
|W1-E2|24|24|2|32|
|W1-W2|2|2|1|32|
|W1-E3|2|2|0|32|
|W1-W3|2|2|1|32|
|W1-E4|2|2|2|32|
|W1-W4|2|2|2|32|
|W1-E5|2|2|1|32|
|E2-W2|2|2|1|32|
|E2-E3|2|2|0|32|
|E2-W3|2|2|0|32|
|E2-E4|2|2|1|32|
|E2-W4|2|2|1|32|
|E2-E5|2|2|0|32|
|W2-E3|5|5|1|32|
|W2-W3|5|5|2|32|
|W2-E4|5|5|1|32|
|W2-W4|5|5|2|32|
|W2-E5|5|5|2|32|
|E3-W3|5|5|1|32|
|E3-E4|9|9|2|32|
|E3-W4|9|9|1|32|
|E3-E5|9|9|2|32|
|W3-E4|5|5|1|32|
|W3-W4|5|5|0|32|
|W3-E5|5|5|1|32|
|E4-W4|20|20|1|32|
|E4-E5|20|20|11|32|
|W4-E5|20|20|1|32|

|Partition|Stratum|Pairs|Returns|Opportunities|Share of returns|Return rate|
|---|---|---:|---:|---:|---:|---:|
|observed|2|18|15|576|0.227|0.026|
|observed|20|3|13|96|0.197|0.135|
|observed|24|3|22|96|0.333|0.229|
|observed|5|9|11|288|0.167|0.038|
|observed|9|3|5|96|0.076|0.052|
|observed|OTHER|0|0|0|0.000|missing|
|intended|2|18|15|576|0.227|0.026|
|intended|20|3|13|96|0.197|0.135|
|intended|24|3|22|96|0.333|0.229|
|intended|5|9|11|288|0.167|0.038|
|intended|9|3|5|96|0.076|0.052|

Actual LCP is measured rather than forced into the intended tree. The Eye has the same observed and intended partition counts, but reference groups can differ. Every one of the 36 Eye pairs has 32 opportunities. The six intended long pairs are E1/W1, E1/E2, W1/E2, E4/W4, E4/E5 and W4/E5.

The independently written counter matched saved S2 and opportunities in all 384 + 32 + 64 + 64 groups, and all 36 Eye pair counts matched step 556. The explicit toys cover truncation, ineligible and zero-denominator cases; fixed-total 12-hit fixtures detected the predeclared 0.75 shift in both designated share and concentration at all four planned sample sizes, with a zero no-change effect. The pilot projected about 121 seconds including 120 seconds reserve. A hand-written toy expectation was corrected once (BC 3 to 2), and an independently identified pilot input-path mistake was corrected once to read step 570’s saved full rows; both failures and corrections are documented in [CONTROLS.json](../results/pair_s2_attribution_20261030/CONTROLS.json). No target results were changed.

All tables and per-group rows were rebuilt from original packets and saved scores in an empty owned directory, and passed JSON round-trip canonical equality. [Protocol](../results/pair_s2_attribution_20261030/PROTOCOL.md), [expected controls](../results/pair_s2_attribution_20261030/EXPECTED.json), [pilot](../results/pair_s2_attribution_20261030/PILOT.json), [input hashes](../results/pair_s2_attribution_20261030/INPUTS.json), [rebuild](../results/pair_s2_attribution_20261030/REBUILD.json), and [reproduction](../results/pair_s2_attribution_20261030/REPRODUCE.md) record scope and pins. Started 07:30:55 UTC and rebuilt at 07:33 UTC on 2026-10-30, one worker and numerical thread. No Eye fitting, family classifier, weight update, or recovery-gate credit.

NEXT: Repeat this frozen pair-attribution comparison on new allocation-matched complete-group factories, retaining the single-group placement and matched-block analysis.
