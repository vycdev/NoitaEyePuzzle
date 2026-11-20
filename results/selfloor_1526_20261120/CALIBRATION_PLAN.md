# Readability calibration protocol

The archive replay and diagnosis use only opened synthetic puzzles. Their
plant scores and high-accuracy candidate scores do not enter calibration.
The archived pool supplies all certified negatives below 980 correct and
all matched-shuffle certificates. Positives come from separately alias-checked
public works. The only other archive inputs to calibration are aggregate
residual counts across suffix positions and relative substitution statistics.

Select eight independently audited works in each language from the
Gutenberg catalog in a deterministic order with seed 1526001. For every work
and both framing lengths, draw nine independent normalized prose windows.
Use the two frozen suffix-length vectors and keep their preceding text as
language-model context. Evaluate clean windows and versions with 11, 15 or
20 suffix positions changed, corresponding to 1% to 2% of the full 1,027
characters. Draw residual locations within the nine suffixes from counts
in eligible 1,007–1,026-letter archived certificates. Draw the replacement
symbol by the observed shift modulo 27, independent of original text.
Apply Laplace smoothing to both sampling distributions.

Use four independently drawn word salads and four character shuffles of
the suffixes per work and framing. Sample salad words independently with
replacement from the same normalized work and join them with one space.
Preserve original context and suffix lengths in all generated controls.
Include all archived wrong and shuffle rows, counting a distinct text once
per panel case and retaining the same text when it occurs in a separate
archived view. Report unique hashes by language and framing as a separate
coverage count. If a reference is ambiguous, label a negative only when
every admissible reference grades it below 980.

The finite floor menu uses the frozen language models, with counts
normalized per observed suffix length. Use the following scores, in tie
priority order. A higher score indicates more plausible language.

1. Pooled mean four-gram term.
2. Pooled mean five-gram term.
3. Average of the pooled four-gram and five-gram means.
4. Five-gram pooled mean and weakest-message mean weighted 3 to 1.
5. Five-gram pooled mean and within-five-character space-context mean weighted 3 to 1.
6. Five-gram pooled mean and mean of the worst quarter of five-gram terms weighted 3 to 1.
7. Five-gram pooled mean with the lowest 10% of terms winsorized.
8. Five-gram pooled mean and final-quarter-of-each-suffix pooled mean weighted 3 to 1.

For each language independently, set the cutoff at least 0.015 table
log units above the maximum across all its negatives, with the next
representable float above that boundary. Choose the menu entry accepting
the most positives with zero negatives and the margin, using the order
above for ties. Include a 90% acceptance requirement independently in
both languages. Record every candidate's distribution and acceptance. Report C1's global floor separately as a diagnostic.
If either language fails, stop. Stage 2 and prospective use require a
passing calibration and its published freeze. No archived ranking
scores, shortlist, consensus rule, or shared-text fallback change.
