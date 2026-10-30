# Independent natural fork-duration recount — step 508

**Verdict: PARTIAL.** All nine numerical censuses and the corrected duration diagnostics agree with step 490, and the independent census was reproduced from raw files in separate empty storage. The requested pre-pilot protocol was not fully executed: the artificial route compared a generic schema and report string, rather than the historical schema and numerical prose, and the weighting/one-bin control used an explicitly constructed histogram rather than a controlled artificial whole book with independently known histogram. These omissions cannot be retroactively made pre-pilot after observing the real books. Thus the numerical agreement is strong evidence, but is not labeled EXACT_RECOUNT. The empirical histogram was not changed by step 490's subsequent geometric correction.

Started 2026-10-30 05:24:10 UTC; stage clocks are in the generated manifest. One Python worker was used. This was an exhaustive arithmetic census of public text, not a statistical power test or a claim of independent natural forks. No Eye input or fitting, cipher simulation, model run, recovered text, source law or recovery-gate credit occurred.

## Definition and independent implementation

The frozen strict allowlist consists of the nine exact paths, byte lengths and SHA-256 values in [FREEZE.json](../results/natural_fork_durations_independent_recount_20261030/FREEZE.json), derived from the 490-pinned catalogue SHA-256 `3b4f0739d628279181fb83ac1c5150abd83910ce2245ae20baeb5ffdc0385e05`. All nine original raw pins matched. Only those files under the specified lane-1 root were read. Each was decoded as strict UTF-8. Case-insensitive marker grammar is `*** START OF (THE|THIS) PROJECT GUTENBERG` through its following newline, and `*** END OF (THE|THIS) PROJECT GUTENBERG` through its marker start. A missing marker leaves that side untrimmed; all nine books had both. Uppercase is Python Unicode uppercase, before replacing maximal runs outside A–Z, or A–ZÄÖÅ for Finnish, with a single space and stripping. For example ß expands to SS, composed Finnish letters survive, accented é is replaced, and combining marks are not normalized into composed letters. Spaces are symbols.

Within each book, positions satisfy `p >= 10` and `p + 128 < len(text)`: an endpoint equal to the length is excluded. Each unordered distinct pair `a < b` with exactly equal ten-character preceding slices and unequal current symbols is counted once, including overlapping occurrences. Exact string slices are dictionary keys; no producer rolling key or grouping code was imported. For each pair, K is its first equal aligned continuation at lags 1–127, or the right-censored bin 128 if none. A literal O(n²) pair oracle checked every serialized artificial book and deterministic 700-character excerpts from the beginning, middle and end of each real book. The producer implementation was inspected only after the scientific seal.

| Book | Language | Pairs | Fork contexts | Distance < 10 | Censored pairs |
|---:|:---:|---:|---:|---:|---:|
| 1400 | EN | 1,199,351 | 51,736 | 34 | 57 |
| 1342 | EN | 1,027,532 | 36,397 | 5 | 81 |
| 5186 | EN | 1,699,486 | 36,098 | 35 | 136 |
| 11940 | FI | 253,948 | 27,860 | 44 | 34 |
| 13691 | FI | 307,886 | 38,433 | 17 | 40 |
| 13920 | FI | 541,969 | 44,102 | 20 | 75 |
| 36190 | FI | 222,059 | 23,739 | 5 | 33 |
| 7000 | FI | 288,739 | 18,952 | 22 | 46 |
| 45046 | FI | 234,639 | 22,495 | 27 | 33 |

Total 5,775,609 pairs, including 3,926,369 EN and 1,849,240 FI. Equal-book-within-language probabilities average each book's normalized histogram; they are not pair-pooled. For comparison, pooled EN/FI means are 13.345748/13.747064 and pooled P(K≤4) are 0.284435/0.298374.

| Equal-book quantity | EN (3 books) | FI (6 books) |
|---|---:|---:|
| E[min(K,128)] | 13.331316965 | 13.768564296 |
| P(K≤4) | 0.284868816 | 0.299390470 |
| Correct censored exposure | 13.331248172 | 13.768422504 |
| Correct censored geometric q | 0.924993429428 | 0.927380336587 |
| Original reported q | 0.924993816482 | 0.927381084442 |

An uncensored K=k contributes k trials and one stop; bin 128 contributes 127 trials and no stop. Thus q=1−stop mass/trial exposure. The original q used the descriptive mean with 128 trials in the censored bin; the corrected values match the separate 490 correction. This diagnostic makes no claim that natural continuations are geometric. Natural durations alone do not determine letter identities or temporal dependence.

## Controls, seal, and comparison

Artificial serialized books exercised both marker variants, CRLF, Finnish letters, whitespace, Unicode uppercase, missing markers, no-fork text, repeated and overlapping patterns, unequal sizes, boundary exclusion, and individual continuation witnesses at 1, 4, 8, 127, 128 and beyond. Whole-book exact pair sets agreed with the independent literal oracle. A strict boundary assertion excludes p+128==length and includes the preceding position. A known histogram calculation distinguishes a shifted bin and pair-pooled weighting. Rehashed normalization/count, bin, tail, weight and report mutations fail generic structural comparison, and EXACT_RECOUNT, DISAGREEMENT and PARTIAL branches execute. The control limitations in the verdict remain material: the generic comparison is not the historical-schema semantic validator requested, and the known-histogram calculation is not an independently specified whole-book census. See [CONTROLS.json](../results/natural_fork_durations_independent_recount_20261030/CONTROLS.json).

The fixed pilot books were 1400 and 11940. Their 1,199,351 and 253,948 pairs and normalized inputs were reproduced in the full run. Pilot elapsed 9.66 seconds; the conservative forecast of nine times two-book elapsed plus 1,200-second delivery reserve was 1,286.93 seconds, within the 10,800-second cap. The complete nine-book output, including normalized UTF-8 hashes and all histograms and mixtures, was sealed before opening producer tables in [SEALED_RECOUNT.json](../results/natural_fork_durations_independent_recount_20261030/SEALED_RECOUNT.json). A second raw-file reconstruction into separate empty owned storage matched the sealed rows and mixtures exactly; it did not reconstruct the full historical comparison/prose route.

After sealing, `NATURAL_K.json` and `DIAGNOSTIC_CORRECTIONS.json` were byte-authenticated against lane 2 and commit `2f2c5f41`. Every book's raw pin, normalized length and independently re-encoded normalized hash, all 128 duration bins, pair count, context count and overlap count match. All language mixture bins, counts, means, original q, and corrected duration diagnostic fields match within 1e−12; the non-duration deck correction was outside this census and was not independently checked. See [COMPARISON.json](../results/natural_fork_durations_independent_recount_20261030/COMPARISON.json), [PILOT.json](../results/natural_fork_durations_independent_recount_20261030/PILOT.json), and [REBUILD.json](../results/natural_fork_durations_independent_recount_20261030/REBUILD.json). Producer history was not overwritten.

## Reproduction and storage

From the repository root, with the nine allowlisted files present at their frozen lane-1 paths, run sequentially:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/natural_fork_durations_independent_recount_20261030/recount508.py controls
/Users/vycdev/eyeloop/venv/bin/python results/natural_fork_durations_independent_recount_20261030/recount508.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/natural_fork_durations_independent_recount_20261030/recount508.py full
/Users/vycdev/eyeloop/venv/bin/python results/natural_fork_durations_independent_recount_20261030/recount508.py rebuild
/Users/vycdev/eyeloop/venv/bin/python results/natural_fork_durations_independent_recount_20261030/compare508.py
```

The replay order does not retroactively supply the missing pre-pilot controls. Normalized texts and temporary artificial data are ignored under this task's `generated/`; sizes and hashes are in [GENERATED_MANIFEST.json](../results/natural_fork_durations_independent_recount_20261030/GENERATED_MANIFEST.json). Compact source, frozen pins, controls, output and comparison are tracked.
