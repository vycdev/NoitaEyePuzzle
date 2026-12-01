# Step 2228 · pending IDEAS rows (lane 2)

Lane 1 owns `notes/IDEAS.md`; this file carries the rows for that step and a two-sentence summary.
Nothing below was run. No Eye statistic was computed in step 2228. Sources: `notes/gather/GATHER_2228.md`.

Two-sentence summary. I read eighteen public sources on isomorph, chain and period-detection attacks and
found that every method anchors on the repeat alignment itself, using three-letter-or-longer repeats
with a binomial chance baseline for factoring, a fixed component order for very short isologs, about
sixty recovered key elements for wheel-state reconstruction, and 30–64 characters before a
pattern-dictionary solver is reliable. The statistics that work from repeats alone are factor
constancy, the expected-repeat table, trial-period autocorrelation, key-element period probing and
loop counts, while the chi cross-product is the one listed test that needs frequencies; nothing here
touches the Eyes and no readable text appeared.

| Idea | Hypothesis (Tier 1) | Prediction for the published structure | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2228-1 | Eighteen 25–34-glyph windows far exceed the classical chance-repeat expectation for 1,027 glyphs over 83 values, so they are "causal" repeats and may be treated as alignments; their offsets then either share a period structure (periodic reading) or do not (state reading). | Either a common divisor structure across the eighteen offsets, or none; a matched count/no-double shuffle should almost never produce eighteen such windows. | 2 h | unrun |
| I2228-2 | A pattern dictionary at 83-value resolution pins only a minority of windows: 7–9-letter pattern words already admit about six candidates each, and a 25–34-glyph window needs several resolved words at once. | At most a few windows become uniquely determined; the rest remain in large pattern classes. | 3 h | unrun |
| I2228-3 | A reciprocal or small-coordinate state alphabet (Porta-type pairing, bipartite coordinates) forces a two-class partition of the 83 labels that every aligned window map preserves, as the worked isolog produced ADFGLNORTX versus BCHKLMPSVZ. | No 2-colouring satisfies all 246 aligned pairs unless the generator has such a pairing; if one exists it is unique up to the swap. | 1.5 h | unrun |
| I2228-4 | If the generator resynchronises, differencing an aligned pair exposes latent equalities that direct window matching misses, and those equalities extend beyond the eighteen accepted windows. | A small number of new alignments appear, all at offsets consistent with the existing ones; random offsets give none. | 2 h | unrun |
| I2228-5 | Loop counting is the cheapest relabelling-invariant descriptor: involutive or reciprocal maps make every repeat pair generate a closure, and closures of length three or more are what permit state recovery. | The correspondence graph over the eighteen windows has many short loops and few long ones, indicating shallow state. | 1.5 h | unrun |
| I2228-6 | With a self-similar key, some genuine repeats sit at non-multiples of the period (the sub-cycle caveat), so a period search requiring every offset to be a multiple will under-count. | Any single recovered period candidate leaves a minority of window offsets unexplained. | 2 h | unrun |
