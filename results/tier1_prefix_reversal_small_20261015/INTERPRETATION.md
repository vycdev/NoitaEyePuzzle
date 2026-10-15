Status: completed Tier1 NOTHING, October15,2026. No readable text or SIGNAL.

The [selected model](../../notes/PREFIX_REVERSAL_SMALL_PLAN_20261015.md) has
D0[i]=(i+rho) mod83, j=(p+v) mod83; emitD[j], then reverse0..j inclusive.
Four fixed small plaintext inventories; c0metadata, c1 first text,15 header
events carry; same inventory/rho/v and common reset across allnine messages.
No keyword expansion, arbitrary missing-card assignments or fitted solver.

The actual batch ran once at09:09:52UTC in0.063s after controls passed.
1,248 nominal alphabet/crib pairs comprise469 unsupported and779 eligible.
318 have no complete first-pair key.461 have one complete rho/v key each;
all461 contradict at event3 in allthree group members (1,383 member checks).
Zero complete crib keys survive; zero continuations, reading items or ordinary
prefix/full-message/body re-encryption checks were produced.

1,849 assertions, including four public complete-key/text fixtures, passed
before corpus access. Independent card-position reversal agreed with list
reversal; exhaustive finite checks cover both analytic first-pair branches,
wrapping and zero cuts, repeatedletter state restoration, Unicode and invalid
stops. These are implementation controls, not a blind unknown-key recovery gate.
Root verified all1,248 saved trial statuses and all9 artifact hashes without
rerunning the actual batch. Historical large-plaintext/keyword-book prefix
trials and reversal-plus-rotation models remain separate prior results.

This closes the declared model/crib combinations only: other initial decks,
read codebooks/actions and header conventions remain open. Pure reversal is
an involution, but the tested ordered deck/consecutive-cut encoding is only
one possible use of that operation. No general deck/GAK exclusion is claimed.

Reproduce with Python3.12 standard library, from repository root:

```
python scripts/tier1_prefix_reversal_small.py controls
python scripts/tier1_prefix_reversal_small.py actual --out results/tier1_prefix_reversal_small_20261015/generated/reproduction
```

INPUTS.json pins the six exact files, MANIFEST.json the executed source and
artifacts. Bulk TRIALS/OUTPUTS gzip and identical source snapshot stay ignored
under generated/. Use a fresh output directory; gzip timestamps may vary,
decoded JSONL content is deterministic. Source prefixes are unchanged.
