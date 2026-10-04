# Language search with an unknown repeat symbol

## Question

Can a language-guided search recover a shared homophonic character mapping
and one optional symbol that copies the preceding decoded character? This
extends the [stationary search](HOMOPHONIC_LANGUAGE_SEARCH.md) to unknown
plaintext. It does not assume that messages quote a particular historical
source. The [exact source screen](COPY_OPERATOR_SOURCE_SCREEN.md) describes
the historical motivation and the separate, completed quotation test.

Every symbol emits one character. Ordinary labels have one common character
mapping across all bodies; several labels may share a character. COPY can
follow any character, including a space, but cannot start a body. Each body
resets, and neither an earlier message nor an omitted marker supplies a seed.
Only one shared COPY label, or none, is allowed. Multiple operators, changing
keys, transposition and multi-character emissions are outside this model.

## Search and controls

For a proposed COPY label, replace each occurrence by the most recent
ordinary label in the same body. Mapping the resulting sequence gives exactly
the sequential COPY decoder's output, including chains of COPY symbols. This
transformed sequence can contain repeated adjacent labels even when the
original ciphertext does not.

The new C++ kernel jointly searches this optional opcode and the character
map. Opcode choices are restricted only by fitting-body starts. Restarts
initialize uniformly over the admissible choices, including no opcode.
Opcode moves rebuild transformed fitting counts and four-character windows;
ordinary map changes update affected scores incrementally. Both use the
previous entropy-weighted character-model objective. No word dictionary or
semantic judgment selects a key.

English and Finnish use the same fixed public reference editions, 60/20/20
language-model/fitting/withheld partitions, normalizations and synthetic
passage lengths as the stationary calibration. A plant with COPY reserves one
of 83 labels for the operator and distributes the remaining 82 among ordinary
character pools. It emits COPY on repeated plaintext characters when that
would not repeat the preceding ciphertext label. Ordinary no-COPY plants use
all 83 labels. All plants prohibit adjacent repeated ciphertext labels.

The fixed calibration has four positives: each language with and without
COPY. Each has a separately searched matched shuffle. Shuffles preserve
original per-body ciphertext counts and prohibit adjacent identical labels.
After the COPY transformation, decoded character counts and entropy need not
be preserved. These controls therefore test ciphertext order under the same
search procedure, not order at fixed decoded frequencies.

Each of eight searches uses 12 restarts of 200,000 proposals, temperatures
20 to 0.05, a 2% opcode-proposal probability and a 20% swap probability
conditional on an ordinary mapping move. Winners are selected using the six
fitting bodies alone. The two withheld bodies receive the frozen opcode and
map. A withheld body starting with that opcode is invalid; no seed is invented
and no replacement candidate is selected from withheld performance.

Capability requires at least 95% withheld character accuracy and 95% accuracy
on ordinary label mappings observed during fitting for all four positives.
The denominator includes every true ordinary fitting label; a label wrongly
selected as COPY counts as an incorrect ordinary assignment. COPY positives
also require the exact planted opcode. An ordinary plant need not select
"none": an unused or observationally redundant COPY label can have the same
output. Coverage and the distinct plaintext characters emitted by the true
opcode are reported separately. Passing this limited calibration would not
establish full 83-label recovery or performance on arbitrary natural language.

The independent Python decoder emits plaintext sequentially, without using
the C++ label-collapse implementation. It fully rescores each restart's
fitting output and the selected candidate's withheld output. Synthetic
checks compare transformation against direct decoding, message resets,
accepted and rejected map moves, and opcode changes followed by cached map
updates. No Eye data or private fixture is used in calibration.

## Calibration result

The fixed calibration completed on 2026-10-04: all four positives passed
the preset recovery thresholds. The eight searches used 19.2 million
proposals in total. Each positive has 680 fitting and 243 withheld characters.

| Language | Plant | Withheld character accuracy | Ordinary fitting-key accuracy | Correct COPY opcode | Exact withheld text |
| --- | --- | ---: | ---: | --- | --- |
| English | COPY | 99.18% | 73/75 = 97.33% | Yes, 35 | No |
| English | Ordinary | 97.12% | 73/75 = 97.33% | Not applicable | No |
| Finnish | COPY | 100% | 61/61 = 100% | Yes, 70 | Yes |
| Finnish | Ordinary | 99.18% | 60/62 = 96.77% | Not applicable | No |

The English COPY label emits 18 fitting characters across seven different
plaintext characters; Finnish emits 29 across ten. The operator therefore
cannot be replaced by one fixed ordinary character on either known fitting
text. Withheld COPY counts are 2 and 12, respectively. Both COPY plants have
one label seen only in withheld data, whose mapping has no fitting support;
even the exact Finnish withheld sample does not establish recovery of an
unobserved key entry. Ordinary plants selected unused labels as opcodes
(English 17, Finnish 71), so their output is equivalent to having no COPY
operator. Merely reporting a selected opcode cannot establish its existence.

| Language | Plant | Withheld score per quad | Paired shuffle score per quad |
| --- | --- | ---: | ---: |
| English | COPY | 4.1099 | 0.4254 |
| English | Ordinary | 3.9400 | 0.6049 |
| Finnish | COPY | 3.4089 | 0.7159 |
| Finnish | Ordinary | 3.3703 | 0.8510 |

These within-row contrasts are descriptive; four single shuffled controls
do not supply significance probabilities. Shuffling also changes body starts
and therefore which opcode choices are admissible; it does not preserve the
planted operator's admissibility. Observed fitting label counts are
76/75 for English COPY/ordinary plants and 62/62 for Finnish. This calibration
does not establish recovery at full 83-label exposure or for other languages,
styles, homophone-selection policies or operator definitions.

All 17 ordinary-move and 21 opcode-handoff snapshots agreed with independent
full scoring. Six native transform cases and 31,356 exhaustive small
sequential-decoding/reset comparisons also passed. The driver checked all
96 restart fitting scores and eight selected withheld scores. The
[complete calibration](../results/homophonic_copy_calibration_v1.json)
retains every search, planted text/key, ciphertext, recovery count and code
identity. No Eye input was read for this calibration.

A separate audit rebuilt both public language models and independently
decoded and rescored all 96 restart fitting outputs and eight selected
withheld outputs. It confirmed the earliest-best fitting-only winners, all
recovery/exposure counts, the four thresholds and all 32 per-body matched-null
count/no-repeat checks. It neither imported the COPY driver nor reran the
native search or opened Eye input.

## Reproduction

Use an existing C++17 compiler and Python standard library, with a fresh
output path:

```text
clang++ -std=c++17 -O2 scripts/homophonic_copy_anneal.cpp -o scratch/homophonic_copy_anneal.exe
python scripts/homophonic_copy_language_search.py --kernel scratch/homophonic_copy_anneal.exe --self-test
python scripts/homophonic_copy_language_search.py --kernel scratch/homophonic_copy_anneal.exe --output scratch/homophonic_copy_calibration_reproduction.json
```

Source, binary and reference identities are retained with every calibration.
Different floating-point libraries may change stochastic search paths.
Search failure is a limitation of this procedure and budget, not an exclusion
of a language or the general decoder family.

## Fixed Eye experiment

Following successful calibration and independent checking, the separate
wrapper tests English/Finnish and forward/reverse reading, each with a paired
shuffle: eight searches at the unchanged calibration budget and schedule.
Run seeds are 831005 plus the language ordinal; one original-count/no-repeat
shuffle uses seed 833005 and is reversed along with the real bodies. These
choices are fixed before the new Eye input is opened.

The first six bodies fit the shared map and opcode. The last two receive the
frozen winner, even if it cannot decode their initial symbol. They are
withheld from this optimizer; earlier studies have examined these messages.
The initial markers are omitted and the ninth numeric record stays opaque.
A fresh exclusive marker precedes the immutable first-eight reader. The
result retains the eight input bodies, shuffle, every restart, raw/effective
label coverage, and separate fitting/withheld decodings for independent
checking without another RAW read. No settings may be tuned against these
withheld results.

After compiling and reproducing calibration above, use fresh marker and
output paths, with the calibration from that same binary:

```text
python scripts/homophonic_copy_language_eye.py --kernel scratch/homophonic_copy_anneal.exe --calibration scratch/homophonic_copy_calibration_reproduction.json --started scratch/homophonic_copy_eye_reproduction_STARTED.json --output scratch/homophonic_copy_eye_reproduction.json
```

## Eye result: inconclusive

The fixed first-eight experiment completed on 2026-10-04. Eight searches used
19.2 million proposals in total, fitting 677 symbols and withholding 237.
All selected candidates were syntactically valid on the withheld bodies.
None yielded a verified coherent complete message.

| Language | Reading | Selected opcode | Fitting score per quad | Withheld score per quad | Paired shuffle withheld score |
| --- | --- | ---: | ---: | ---: | ---: |
| English | Forward | 27 | 2.1910 | 0.6279 | 0.6750 |
| English | Reverse | 27 | 2.1708 | 0.8936 | 0.4621 |
| Finnish | Forward | 27 | 2.0364 | 0.5811 | 0.6451 |
| Finnish | Reverse | 51 | 2.0121 | 0.6580 | 0.7328 |

Label 27 appears zero times in fitting and once in withheld bodies. For the
three candidates selecting it, COPY has no effect on fitting and its role
receives no fitting evidence. Its sole withheld output follows the frozen
rule; it was not used to select a key. The Finnish reversed candidate instead
selects label 51, appearing six times in fitting and twice in withheld bodies.
This is an observed operator candidate but supplies no validated plaintext
or evidence of a generating mechanism by itself.

Raw fitting data expose 82 labels. COPY leaves 82 effective ordinary labels
for the three opcode-27 choices and 81 for opcode 51. These are more than the
ordinary-label exposures of the calibration plants. The real-data outputs
contain familiar-looking fragments amid incoherent text. Their withheld
scores are far below the corresponding COPY positive controls (English
4.1099; Finnish 3.4089). Three configurations score below their paired
shuffle; reversed English scores above it. Neither direction of that
comparison is a significance result or a general cipher exclusion.

This finite search **does not exclude** English, Finnish, homophones or
context-dependent ciphers. The shared key, exact COPY rule, two poetry-based
language models, alphabet choices and limited optimization are explicit
restrictions. No setting was tuned against the new withheld outputs. No
ninth numeric record was decoded and no solution to all nine was recovered.

The [complete new Eye result](../results/homophonic_copy_language_eye_v1.json)
retains all eight searches, 96 restart outcomes, input/shuffle bodies, exact
source identities and candidate decodings. The driver independently checked
every restart fitting score and each selected withheld score by sequential
decoding and complete rescoring.

A separate saved-result audit rebuilt both public models and used its own
sequential decoder to verify all 96 restart scores, eight selected withheld
scores and 16 saved decoded splits. It confirmed fitting-only winner
selection, original/effective coverage, paired nulls/reversals, source
identities and opcode occurrence counts. It used the new result's recorded
first-eight bodies; it did not reread RAW or rerun the native search.

The lower label exposure of these plants motivated a subsequent
[full-coverage control](HOMOPHONIC_HIGH_COVERAGE_CALIBRATION.md). With all 83
labels observed during fitting, all twelve positives passed and eleven
recovered the withheld text exactly. That addresses this specific capability
gap under a deliberately balanced selection policy; it does not establish an
Eye language, key or encoder, or remove the other calibration differences.
