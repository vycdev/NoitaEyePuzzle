# Can the search recover a fully observed 83-symbol codebook?

## Reason for this control

The [COPY search](HOMOPHONIC_COPY_LANGUAGE_SEARCH.md) passed its original
known-answer controls but produced no verified Eye plaintext. Its plants
exposed only 62-76 fitting labels, compared with 82 in the Eye fitting data.
That difference leaves an unresolved question about search difficulty.

This study tests the unchanged decoder, language models and optimization
budget on fixed known text encrypted so that all 83 labels appear during
fitting. It reads public references only, with no new Eye run or private
fixture. It is a deliberately constructed capability test, not evidence that
the Eye encoder allocates or selects homophones in this way.

## Fixed inputs and construction

English and Finnish use the same public reference snapshots, normalization,
60/20/20 language-model/fitting/withheld partition and eight plaintext passages
as the preceding calibration. There are 680 fitting characters in six bodies
and 243 withheld characters in two. No source window or plaintext character
is changed to improve recovery. Both languages' fixed withheld passages use
only characters already present in fitting.

Two encoder variants share the existing decoder model: ordinary homophones,
and 82 ordinary labels plus one COPY label. The latter emits COPY on a repeated
plaintext character unless the previous emission was already COPY. This rule
resets independently for every body. Pool allocation counts the ordinary
fitting emissions after this placement, rather than counting COPY positions
as ordinary letters.

Every fitting-supported character receives at least one ordinary label.
Without COPY, a character that doubles within any fixed body requires at least
two labels to avoid adjacent identical ciphertext symbols. These minima
consider the fixed withheld passages only to ensure they can be encoded;
pool allocation uses fitting counts, never recovery or language scores.
Alphabet characters absent from the passages receive no pool. The decoder
already permits such nonsurjective mappings. Unsupported withheld characters
or infeasible counts cause an explicit error, not altered text or new windows.

Let n[c] be eligible ordinary fitting occurrences and m[c] the minimum pool
size. For the available ordinary-label budget M, choose the smallest positive
integer B satisfying:

```text
sum_c max(m[c], ceil(n[c] / B)) <= M.
```

Initialize pools to those sizes, then allocate remaining labels to the
character with the largest n[c]/pool_size[c], using exact rational comparison
and alphabet order for ties. No pool exceeds its ordinary fitting count.
Any assignment with maximum ordinary-label count at most B needs at least
ceil(n[c]/B) labels for c. Balanced bags achieve that bound; extra pool labels
cannot increase it. Thus B minimizes the largest ordinary fitting-label count
under these explicit minima. The COPY label's fixed frequency is separate.

Random seeds determine label-to-pool assignment and shuffled bags. Each bag
uses every pool label once before refilling. At refill, a first label that
would duplicate the preceding ciphertext label is swapped with a seeded
choice from the rest of the bag. Partly consumed bags cannot cause such a
conflict: within a pool labels are unique, and different character pools are
disjoint. Bags persist across the six fitting bodies to guarantee coverage;
fresh bags start the withheld portion. The key and pool sizes remain fixed.
Every body's previous-character/COPY state resets independently.

These balanced choices add structure to synthetic homophone selection. They
are valid examples of the decoder family but not an exact match to the Eye
histogram, shared motifs, language or unknown generating process.

## Search protocol and interpretation

There are three fixed seed replicates for each language and variant: twelve
positives. Every positive has an independently searched, per-body count-
preserving shuffle constrained to avoid adjacent identical labels. All 24
searches use the unchanged COPY kernel, 12 restarts of 200,000 proposals,
temperature 20 to 0.05, 2% opcode proposals and 20% swaps conditional on an
ordinary mapping move. Total budget is 57.6 million proposals.

The plant seed is 831006 + 10000*replicate + 100*language_ordinal +
10*mode_index, with replicates 0-2, English/Finnish ordinals 0/1 and
COPY/ordinary mode indices 0/1. Shuffle and search seeds add 1,000,000 and
2,000,000 respectively. Every outcome is retained; there are no seed retries
based on recovery. Winners depend only on fitting scores. Known answers are
used afterward for scoring and recovery assessment, never supplied to the
optimizer.

Each positive needs at least 95% withheld character accuracy and 95% fitting
ordinary-key accuracy. COPY positives also need the true opcode. Exact text,
opcode exposure and all coverage counts remain separate measurements. The
full calibration passes only if all twelve positives pass. Nulls are
descriptive controls, not p-values; COPY can change decoded counts and
shuffling can change admissible opcodes by moving body starts.

The known plaintext is independently scored under the same fitting objective:

- A failed recovery below the known key's score shows the search failed to
  reach an available valid reference score. It does not prove the objective
  is adequate or that the true key is the global optimum.
- A failed recovery above that score shows the objective prefers the selected
  incorrect output to the known plaintext on fitting data.
- Equal scores with failed recovery are reported separately.

Such a calibration failure weakens interpretation of the prior Eye failure;
it does not exclude a language or cipher. Passing this constructed stress test
would still leave differences between the plants and Eye messages.

## Reproduction

Use the existing C++17 COPY binary, or build it from the unchanged source.
Python uses only its standard library. Use a fresh output path:

```text
clang++ -std=c++17 -O2 scripts/homophonic_copy_anneal.cpp -o scratch/homophonic_copy_anneal.exe
python scripts/homophonic_coverage_plant.py --self-test
python scripts/homophonic_coverage_calibration.py --kernel scratch/homophonic_copy_anneal.exe --output scratch/homophonic_high_coverage_reproduction.json
```

The result records code, reference and binary identities, all planted inputs,
every restart, recovery statistics, score comparisons and matched controls.
Floating-point libraries can change stochastic paths on different platforms.

## Result

The fixed run completed on 2026-10-04. **All twelve positives passed**, with
all 83 labels present during fitting in every case. No optimizer setting or
seed was changed. All six COPY plants recovered the planted opcode, and all
six ordinary plants selected no opcode. Eleven cases recovered both the
ordinary fitting map and withheld text exactly.
The replicates use new encryption/search seeds for the same passages, not
twelve independent plaintext samples.

| Language | Variant | Withheld character accuracy across three seeds | Ordinary-key accuracy | Exact withheld text |
| --- | --- | ---: | ---: | ---: |
| English | COPY | 100%, 100%, 99.59% | 100%, 100%, 97.56% | 2/3 |
| English | Ordinary | 100%, 100%, 100% | 100%, 100%, 100% | 3/3 |
| Finnish | COPY | 100%, 100%, 100% | 100%, 100%, 100% | 3/3 |
| Finnish | Ordinary | 100%, 100%, 100% | 100%, 100%, 100% | 3/3 |

The remaining English COPY case recovered 80/82 ordinary mappings and 242/243
withheld characters. It changed one Y homophone to E and one J homophone to C.
Its fitting score, 2679.783381, is slightly **higher** than the true key's
2679.183435. Thus a passing 95% threshold is not exact decipherment, and this
objective can prefer a slightly incorrect candidate even at complete fitting
label coverage. No claim that the correct key is a global optimum follows.

English ordinary-label fitting counts range from 1 to 10 in both variants;
Finnish counts range from 2 to 9 with COPY and 2 to 10 without it. The computed
optimal B values are 10, 9 and 10 respectively. COPY itself occurs 18 times
in English fitting and 29 times in Finnish, with output diversity of seven
and ten characters. Its count is deliberately excluded from the ordinary
balancing bound.

Within-language withheld score ranges were:

| Language | Positives, score per quad | Matched shuffles, score per quad |
| --- | ---: | ---: |
| English | 4.0728-4.1292 | 0.4126-0.7495 |
| Finnish | 3.4089 | 0.6323-0.7652 |

All selected withheld decodings were syntactically valid. These twelve
shuffles are descriptive controls for their paired plants; they are not
independent Eye null draws or a significance test of the real messages.

The generator's 187 synthetic checks passed. Every native restart's fitting
score and every selected withheld score were independently recomputed by the
Python sequential decoder during the run. The [complete result](../results/homophonic_high_coverage_calibration_v1.json)
preserves all 24 searches and 288 restart outcomes, including the imperfect
positive, planted keys/texts, pool construction, histograms and all seeds.

A separate saved-result audit rebuilt both public language models and used
its own sequential decoder to confirm all 288 restart fitting scores, all
24 selected withheld scores and all 24 fitting-only winner selections.
Maximum score discrepancy was below 7e-13. It also checked every positive's
recovery, full coverage, pool feasibility/minimal B, balanced counts, COPY
masks, known-plaintext scores, seeds, source identities and per-body matched
null conditions. It did not rerun the generator or native search, inspect
older numerical results, or open Eye input.

This closes the narrow question of whether 83 observed labels alone defeat
the procedure on these constructed texts. It does **not** eliminate other
calibration differences or exclude homophonic/COPY decoding of Eye messages.
No new Eye input was opened, no ninth message was decoded, and no Eye plaintext
or generating mechanism was recovered.

The next distinct assumption to test is spacing. The current unknown-text
language scores are trained on text with spaces. A model trained on letters
only is needed to test unspaced plaintext fairly; allowing a map to omit the
space character does not retrain its four-character statistics. That change
requires fresh known-answer calibration before any new Eye experiment.
Public-reference preflight confirms that the newly split letters-only
passages have no unsupported withheld characters or infeasible repeated-letter
pool minima in either language. The passages have not been optimized for
recovery, and no letters-only search has yet run.
