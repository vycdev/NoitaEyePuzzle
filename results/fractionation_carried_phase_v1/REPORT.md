# Carried-phase fractionation screen

The bounded actual screen completed all **838,124** settings in 6.687 seconds:
every period `T=1..914` and initial phase `0..T-1`, both forward and per-body
complete-digit-stream reversal, plus the exact `T>914` quotient of no interior
cut or one cut inside a body. One common phase advances by prior payload
lengths only; each message boundary truncates its block. The first chunk uses
`T-phase` digits-in-symbol positions (or T at phase zero), followed by full T
blocks and a final short block. The necessary codebook is one shared injective
map into at most 30 of the 125 possible triples.

Pooled support minimum was **83**; there were no settings with support ≤30.
The complete support histogram and per-setting rows are preserved in
`result.json` and `support_rows.csv`. Histogram counts sum to 838,124; the
long-period quotient contributes 1,814 rows. The isolated first-eight input
hash matches the SHA copied from the brief before the exclusive STARTED
receipt. No RAW, ninth message, private fixture, language model, or native
optimizer was used. Synthetic direct round-trips, four fixed-shape plants, and
the `T>N` single-cut quotient controls passed.

This exact failure excludes only the declared carried-phase block model; it
does not exclude other transpositions, per-message phase choices, stateful or
homophonic encoders, or non-injective/polygraphic codebooks. The result does
not need a statistical null calibration because support ≤30 is a necessary
condition of this exact model; a pass would only establish compatibility.

## Separate six-setting gap

The carried-phase menu used the canonical coordinate order within each
ciphertext trigram. It did **not** try a single shared permutation of the
three coordinate positions within every ciphertext trigram. There are exactly
six such global permutations. This is different from an output-axis relabeling:
the permutation is applied before regrouping/interleaving, so it need not act
as a simple rename of recovered triples. It is also different from 6 choices
per glyph. This separate six-setting variant remains open and should be added
only as an explicitly frozen next menu.
