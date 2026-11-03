# Frozen non-affine naming menu

Every family uses exactly two A27 keyword symbols. Only non-affine bijections survive; aliases keep their full raw description price. No affine multiplier/offset is added.

KM: expand each keyword letter a to labels a,a+27,a+54,(a+81 when<83), deduplicate, then append unused labels in ascending or descending order.

CT: keyword-mix27 column indices (two keyword indices then unused ascending), fill a ragged83-cell row-major grid, read its columns in that order.

G5: committed notes/EYES_AS_SEED_20261023.md records three base5 orientation digits. For rank27a+b, choose a digit permutation rank%120 and a digit-position order floor(rank/120)%6; sort exactly the retained numeric labels0..82 lexicographically by transformed base5 digits. Sorting the retained set avoids inventing missing glyphs or reducing modulo83. This is a prior over orderings, not an asserted physical glyph decoding.

|Family|Raw parameters|Distinct non-affine maps|Naming bits|Total with six-symbol rule word|
|---|---:|---:|---:|---:|
|KM|1458|1458|10.509775|39.039100|
|CT|729|702|9.509775|38.039100|
|G5|729|718|9.509775|38.039100|

Rules and truncation: MENU_FREEZE.json. No answer-dependent parameter choice.
