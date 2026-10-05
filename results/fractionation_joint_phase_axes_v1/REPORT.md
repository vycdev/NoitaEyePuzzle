# Joint carried-phase and within-glyph-axis screen

The exact actual menu completed all **4,190,620** rows in 27.703 seconds:
five nonidentity common permutations of the three coordinate positions within
every ciphertext trigram, crossed with both body-wise full-digit directions
and the frozen carried-phase menu (T=1..914, every initial phase, plus the
T>914 no-cut/single-interior-cut quotient). The identity permutation and
reset-aligned phase model were not repeated.

Every one of the ten permutation-by-direction groups had 419,062 cases,
histogram totals matched that count, and minimum pooled support was **83** in
each group. There were zero support-≤30 survivors. The complete per-case
support vector is one byte per row in `support_rows.u8`; menu ordering and all
per-group histograms/minima are in `result.json`. `COMPLETION.json` binds the
source, STARTED, result, and vector hashes. The input identity matches the
literal SHA in the brief. Synthetic direct controls passed 1,620 tiny joint
roundtrips, four fixed-shape known-key plants, and 5,796 long-period quotient
checks; their receipt is embedded in `STARTED.json`.

This is an exact necessary-support failure for the declared joint model only:
one common nonidentity within-ciphertrigram coordinate permutation, one
shared carried phase, body-truncated period blocks, and a common injective
codebook of at most 30 triples. It does not exclude other fractionation,
per-message phases, homophones, stateful/polygraphic models, or other
coordinate transforms. A support pass would have shown compatibility only,
not a key or plaintext. The first-eight projection is reused data, not a fresh
statistical holdout. No RAW, ninth message, private fixture, language model,
or native optimizer was accessed.
