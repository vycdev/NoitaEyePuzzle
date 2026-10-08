# Diagnostic metadata erratum

`DIAGNOSTIC_RESULT.json` reports `removed_unigram_fallback_mass: 0.25` for both languages. This field is wrong by a factor of two; it does not indicate a scoring-mixture error.

In `recover_word_distribution`, each `char_fallback[c]` is already `0.5 * P_smoothed_unigram(c)`. The map of these values sums to `0.5`, and these values are subtracted once from the old one-character token probabilities. The code then reports `sum(char_fallback.values()) * 0.5`, halving the already half-weighted total again and printing `0.25`. Independent reconstruction in `REVIEW_RESULT.json` reproduces every old token probability with maximum absolute error zero, recovers word-branch mass `0.5`, removes character-branch mass `0.5`, and obtains a normalized word distribution summing to one for both languages. Thus the actual scorer retains the intended fixed 1/2 word and 1/2 contextual character mixture; only the summary metadata field is defective.

The frozen diagnostic output and source files are preserved byte-for-byte. This note records the correction without modifying them.
