Status: completed Tier1 NOTHING. The deterministic support gate fails before
crib access;0 actual plaintext outputs or reading/ordinary reencryption credit.
October15,2026. No claim about arbitrary shuffled initial books or general GAK.

The [declared model](../../notes/INVERSE_FREE_CUT_PREFLIGHT_20261015.md) has
J(0)=0,J(x)=x^-1 modulo83, emitD[b_p], gatherD[b_p+J(i)], where each letter
has any fixed injective cut b_p. The initial book is any s*i+rho modulo83,
s!=0; independent message initializations and even separate cutbooks are
permitted for this necessary test. Small plaintext inventories have27--34
letters/space/punctuation. c0metadata, c1 first text; header15 carries.

The first event gives D1(i)=c1+s*J(i), independent ofrho. Relative to baseline
s=1, a coordinate scale alternates s^-1 ands, because J(k*i)=J(i)/k, including
zero. Thus later cut at textindex t is s*b_t for odd t and s^-1*b_t for even t.
Its support is s*Odd union s^-1*Even. The first cut can add support, never
reduce it. Counting required later cuts is therefore a lower bound for every
one of6,806 affine initializers per message. No alphabet-order/rank guess.

| Message | Minimum later-cut support over all82 slopes |
| --- | ---: |
| E1 | 47 |
| W1 | 53 |
| E2 | 55 |
| W2 | 53 |
| E3 | 61 |
| W3 | 57 |
| E4 | 59 |
| W4 | 59 |
| E5 | 55 |

All9 messages individually require more than34 distinct letter actions under
this update/initialization/frame. This precludes every27/30/31/34-letter cut
assignment, regardless of crib or natural language, for these initial books.
It does not apply to arbitrary83-card permutations as initial keys, homophonic
or changing per-letter actions, other update rules or header/body resets.

One actual gate at09:34:16UTC took0.031s. Nine baseline trajectories cover1,018
later events; all738 saved message/slope rows exceed34. No crib-source file,
guess, plaintext decoding, output reading or actual ordinary re-encryption.
Four public complete-cut/key/text cases and1,338 assertions test independent
card-position replay, all82 slope parity identities, rho invariance, zero and
unused-zero rules. These controls earn no blind fitted-key recovery gate credit.
Root verified7 artifact hashes, all738 saved support rows and9 trajectories
without rerunning the actual experiment. No p-value, reviewer or map entry.

Reproduce with Python3.12 standard library from repository root:

```
python scripts/tier1_inverse_free_cuts.py controls
python scripts/tier1_inverse_free_cuts.py actual --out results/tier1_inverse_free_cuts_20261015/generated/reproduction
```

INPUTS.json pins the single canonical message file. No other scientific input
is read. MANIFEST.json pins executed source, compact results and ignored
generated baseline trajectories/support rows/source snapshot. The585,938-byte
support table stays generated; use a fresh output path. gzip timestamps may
vary, decoded JSONL is deterministic.
