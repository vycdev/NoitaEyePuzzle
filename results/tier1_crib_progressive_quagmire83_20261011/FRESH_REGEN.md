# Fresh regeneration

Run from a checkout containing the exact source and root-relative input pins in INPUTS.json. Python 3 standard library only. The new output directory below must not already exist. These commands do not overwrite the historical package.

```text
python scripts/tier1_crib_progressive_quagmire83.py --root . --out results/tier1_crib_progressive_quagmire83_FRESH_REGEN_20261011 --stage prepare
python scripts/tier1_crib_progressive_quagmire83.py --root . --out results/tier1_crib_progressive_quagmire83_FRESH_REGEN_20261011 --stage run
python scripts/tier1_crib_progressive_quagmire83.py --root . --out results/tier1_crib_progressive_quagmire83_FRESH_REGEN_20261011 --stage finalize
```

Actual disposition: 91,200 nominal; 56,468 capacity skips; 34,732 first-six identified tuples; 265 q0 exact prior preclusions with 11,403 post-identification equations skipped; 34,467 retained degree-six children, all contradictory after 1,553,037 remaining equations. Constant-b/LFSR aliases pending: 0. Complete crib hits, semantic keys, plaintext decodes, full/header/body readings and historical word credit: all 0.

The original source was not changed after Eye access. Raw and canonical-LF source SHA256 are both bf5359b7b4bce088518d03c21ddfb3f617118eb6faafa79c7394c5b4ab7c6fc8 (30,150 bytes); exact executed bytes are in generated/EXECUTED_SOURCE.py. RESULT.json generated_manifest keys are filenames relative to generated/. All seven generated artifacts stay ignored. All 91,200 saved attempt rows were checked for disposition totals and manifest integrity; this is implementation receipt QA, not another cipher run or independent review.

The result excludes no whole cipher family. q0 used the exact prior Quagmire result; no queued LFSR negative was used. No candidate existed to read. No p-value, scoring or source fetch was used.
