Status: completed Tier1 NOTHING, October15,2026. No readable text or SIGNAL.

The [selected model](../../notes/SPACE_TRIGGERED_DECK_PLAN_20261015.md) uses
83 cards, four fixed small plaintext inventories and eight existing literal
keyword shuffles. SPACE triggers the shuffle; other characters swap the emitted
card with the top. Initial deck is `(i+rho) mod83`, cut is `(p+v) mod83`.
c0 is metadata, c1 starts text, the15 header events carry into the body.
Same keyword/inventory/rho/v applies across allnine messages. No P83 catalog.

The actual batch ran once, at09:02:13UTC, in0.156s after controls passed.
9,984 nominal tuples comprise3,752 unsupported and6,232 eligible tuples.
Those eligible tuples repeat779 alphabet/crib pairs for8 keyword choices.
All779 pairs fail the same two-event identity: with two distinct first letters
and a non-SPACE first letter, no adjacent ciphertext repeat requires
`c2-c1 = p1-p0 mod83`. Both groups start66,5, so the required difference is22.
None of the eligible source openings supplies it. All83 rho branches per
tuple are precluded (517,256 total). No keyword gather is reached, so the
eight keywords do not add independent evidence or new Q coverage.

There are zero complete keys tested after the first-pair filter, full-prefix
or shared-member checks, decoded outputs/readings, or ordinary prefix/full/body
re-encryption checks. The cryptographic controls, including four public known
keys/texts and1,523 assertions, test implementation rather than an unknown-key
recovery method. They earn no blind planted-key gate credit.

This closes the declared crib/initialization/read/update/frame combinations.
It leaves other opening phrases, arbitrary or keyed initial books, other
actions and header rules open. It is not an exclusion of general deck/GAK.
Root inspected all9,984 saved statuses, the empty output/reading packets and
all10 manifest artifact hashes. No actual experiment was rerun for this check.

Reproduce with Python3.12 standard library from repository root:

```
python scripts/tier1_space_triggered_cribs.py controls
python scripts/tier1_space_triggered_cribs.py actual --out results/tier1_space_triggered_cribs_20261015/generated/reproduction
```

INPUTS.json pins six exact files; the script reads no other scientific input.
MANIFEST.json pins executed source and generated streams. TRIALS/OUTPUTS gzip
streams and the byte-identical source snapshot stay ignored under generated/;
gzip container timestamps can vary, decoded JSONL is deterministic. The two
compact empty candidate/reading packets are retained for explicit zero counts.
No source text is silently clipped, padded, transliterated or repaired.
