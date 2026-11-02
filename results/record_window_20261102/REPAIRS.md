# Build repair round1, before Newton comparison output

What: the first all-Newton attempt stopped at source index1 with ZeroDivisionError in law894.book_for. The inherited picker alternated en/fi by packet index, while the declared untouched cohort correctly supplied only a Newton English book. No Newton aggregate comparison or confirmation number had been printed or inspected. Partial index0 rows and the entire key batch are preserved as generated/untouched_build0*; they earn no denominator or label credit.

Why: an implementation mismatch between the old balanced-book helper and the already-frozen requirement that ALL public material in the untouched cohort come from Newton English. This is not a source-law rejection or statistical failure.

Fix: repair894.py uses the same frozen source, encoder, null, observer and final decision code, but overrides book_for(index) to return the single Newton English book for every index. A six-index pre-encryption check covers odd and even indices, requiring en/A27/the Newton book. Original scientific files and FREEZE.json remain unchanged. The independently verified native inverse adapter is retained.

Fresh draw: source/null seed tags894|repair1|untouched|...; fresh key trial range894800000..894801023 replaces894700000..894701023. Entire1024 cohort is redrawn; the partial first attempt is never pooled or regraded. Window parameters, grid, selected cells, thresholds, floors, public text, n and labels are unchanged. This consumes one of the allowed two repair rounds. A persistent failure after round2 would be BUILD_BLOCKED; an incorrect surviving deliberate control would be FAILED_CONTROL.
