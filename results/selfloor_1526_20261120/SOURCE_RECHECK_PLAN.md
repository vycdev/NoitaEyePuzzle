# Correct the held-out source inventory

The first panel missed an older numbered source receipt. The fresh 1525
source reservation rejected Gutenberg 73276. Its older step 1076 source
receipt lists that edition in the Finnish FOLD11 gate allocation.

Expand the source audit to the older numbered source, calibration and
model receipts. Verify each of the sixteen works against the expanded
inventory. Retain the works that pass in their original slots and fill
the remaining slots in the seeded candidate order. Eligibility depends
only on publisher metadata and archive provenance. Reuse the original
pool and residual-profile digests, draw seed, eight floor scores, cutoff
formula and 90% rule. Archive the initial measurement at commit
`12e73ea0b` and publish the corrected measurement separately.
