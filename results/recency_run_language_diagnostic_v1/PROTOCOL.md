# Training-prefix `XXX` run-count diagnostic

## Question and fixed event

In a depth-one one-character pool, five observed internal `ABA` ciphertext windows necessarily decode to five `XXX` plaintext windows. This diagnostic measures how often a count of at least five `XXX` starts occurs across overlapping 914-character windows in the already-selected English and Finnish Kalevala reference sources. Each 914-character window is split at the fixed body lengths `[98, 102, 117, 101, 136, 123, 118, 119]`; a triple is counted only when all three characters lie inside one body. A run of `k` identical letters therefore contributes `max(k-2,0)` overlapping starts, while triples crossing any body boundary contribute zero.

## Source and normalization freeze

Use only the two pinned public reference texts named in `contextual_fresh_recovery_v1/prepare.py` and `recency_natural_plant_v1.py`; the two files must agree on source path, alphabet and SHA-256. Apply the exact `normalize_pg` function in `recency_natural_plant_v1.py`: remove the single outer Project Gutenberg START/END marker lines, NFC-normalize the body, uppercase, NFC-normalize again, and retain only fixed-alphabet code points, deleting all others. Hash the raw reference bytes before normalizing. For each normalized source of length `N`, the analyzed training prefix is exactly `normalized[:floor(3N/5)]`; no later source positions enter this diagnostic.

The body-length list and source definitions are frozen in `prepare.py`; the normalization implementation and matching source definitions are pinned in `recency_natural_plant_v1.py`. `SOURCE_FREEZE.json` pins those files, the two public reference byte streams, this protocol and the scanner code before the toy validator or training-prefix scan runs.

## Window enumeration and statistics

Enumerate every start `s=0..M-914`, inclusive, for prefix length `M`. For each start, split the 914 code points into the eight fixed body lengths and count each index `r=0..body_length-3` where the three letters are equal. Report the complete histogram of total within-body `XXX` starts per window, the number and fraction at least five, and the maximum. Also report aggregate `XXX` counts by letter over all windows and over threshold windows, plus the number of threshold windows containing each letter. This is a descriptive census of overlapping windows in the selected training prefix, not a sample of independent observations.

The optimized counter scans each absolute `XXX` start once. For each body segment `[C,C+L)`, a triple at absolute index `p` is internal exactly for window starts `s` satisfying `p-(C+L-3) <= s <= p-C`. Intersect this interval with valid 914-window starts and use difference arrays to add the event to all eligible windows. This excludes boundary-straddling triples exactly. Before reading either public reference file, validate the optimized method against a literal substring scan on a synthetic toy source that contains repeated letters and body-boundary-crossing runs.

## Interpretation and limits

Five internal `ABA` observations force five `XXX` windows under the specified depth-one singleton-pool implication; this diagnostic supplies the corpus frequency of that threshold under the chosen normalization and source prefix. The sources were already used in language/model and control work, so this is a post-hoc, source-selected descriptive diagnostic. Overlapping windows share almost all characters and are strongly dependent. The fraction is not a language p-value, does not estimate the probability of independent plaintext, does not exclude other languages, and is not independent evidence about the actual representation. No candidate or truth map, target body, fresh recovery artifact, Eye/raw/private/ninth input, or scratch data may be read.
