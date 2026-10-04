# Language-informed stationary homophone search

## Question and scope

Can one fixed mapping from cipher symbols to letters produce coherent language
across several Eye messages, without assuming identical plaintext in guessed
motifs or a quotation from a particular source? The completed Kalevala and
Newton source-window screens did not answer this broader question.

This is a heuristic search for a shared key. Several cipher labels may decode
to the same character. A label has one fixed character throughout the tested
messages. Nulls, letter groups, transposition, changing codebooks and feedback
are outside this model. A failed search cannot exclude the model or a language.

## Method

English and Finnish character models use the already archived Kalevala source
editions. A model based on poetry is an imperfect model of arbitrary prose.
Finnish retains its distinct accented letters. Text normalization, corpus
splits, search budgets and random seeds are recorded in the driver.

The search mutates a shared mapping and scores decoded four-character groups
without joining message boundaries. An entropy factor discourages collapse to
only a few frequent letters. This is a scoring heuristic, not a probability or
evidence of a decipherment by itself. The native kernel updates only affected
positions; a separate Python implementation checks complete scores.

A fixed portion of each reference text trains the character model. Different
portions supply known plaintext for synthetic encryption and subsequent key
validation. The optimizer receives ciphertext and the language table, never
the planted key or plaintext. Its best key is chosen using fitting messages
alone, then applied unchanged to withheld messages. A matched scrambled
control gets the same search budget. All restarts and failed calibrations must
be retained; results cannot be selected for readability.

Capability requires recovering known plaintext, with at least 95% withheld
character accuracy and 95% accuracy on mappings observed during fitting.
Exact recovery and unobserved cipher labels are reported separately. Allocating
83 labels does not mean all 83 appear in a short synthetic sample; coverage
limits the strength of calibration. Calibration failure must be addressed
before interpreting an unsuccessful Eye search.

For an eventual Eye experiment, the planned split uses the first six of the
first eight bodies for fitting and the last two only for scoring the frozen
key. This is an optimizer holdout, not a claim those messages have never been
inspected in earlier research. No ninth-message numeric decoding is part of
this preparation. Any promising mapping still needs independent validation
and an encoding mechanism that explains all nine messages.

## Methodological sources

The [AZdecrypt author's documentation](https://github.com/doranchak/azdecrypt)
describes homophonic hill climbing and entropy weighting to reduce degenerate
ngram solutions. Our small kernel is independently implemented and does not
claim the performance of that mature solver.

[Megyesi et al., HistoCrypt 2023](https://ecp.ep.liu.se/index.php/histocrypt/article/view/701)
test how historical and period-specific language models affect English and
German homophonic decipherment. This motivates reporting corpus/orthography
choices; it does not establish the language of the Eye messages.

[Ravi and Knight, ACL 2011](https://aclanthology.org/P11-1025.pdf) combine
character models and word dictionaries in a different Bayesian method. Their
known-answer evaluations illustrate why a score increase alone is an
insufficient test of a decipherment tool.

## Calibration result

The first calibration completed on 2026-10-04. Each of four searches used
12 restarts of 200,000 proposals (9.6 million proposals in total), with a
fixed cooling schedule from 20 to 0.05 and a 20% swap probability. Six
synthetic fitting bodies contain 680 characters; two withheld bodies contain
243. These are fixed synthetic lengths, not copied Eye messages.

| Language | Withheld character accuracy | Fitting-observed key accuracy | Labels observed in fitting / overall | Exact withheld text |
| --- | ---: | ---: | ---: | --- |
| English | 98.35% | 96.05% | 76 / 77 | No |
| Finnish | 99.18% | 98.39% | 62 / 63 | No |

Both positives passed the preset 95% recovery thresholds. Each had one
withheld character whose cipher label had never appeared in fitting. This
supports testing the prototype, but does not establish full recovery at the
83-observed-label difficulty of the Eye corpus.

The fit-selected keys scored as follows on the withheld bodies:

| Model | Planted text, score per quad | Matched shuffle, score per quad |
| --- | ---: | ---: |
| English | 3.9631 | 0.6368 |
| Finnish | 3.3694 | 0.6401 |

Compare positive and control **within each row**. Scores are not comparable
between language models and these two controls do not provide a p-value.
The control independently permutes each body's symbols, retaining its counts
and rejecting adjacent repeated labels. For a fixed key, its character counts
and entropy match the corresponding plant, so the difference probes order
rather than a changed unigram distribution. A shuffle is not proof that a
language or cipher is absent.

Independent full rescoring agreed on 17 tiny snapshots exercising accepted
and rejected substitutions/swaps, repeated-label windows and a label absent
from fitting. The Python driver also rescored every restart's final fitting
map and the selected map's withheld output. Keys were selected by fitting
score alone; reported recovery statistics did not affect selection. A
separate implementation also reconstructed the public corpus splits and
passages, rescored all 48 restart maps and independently confirmed the
recovery counts and within-model control comparisons.

The [complete calibration](../results/homophonic_language_calibration_v1.json)
contains planted keys/texts, ciphertexts, every restart's best map, separate
recovery measurements and exact code/reference identities. No Eye input was
used for calibration.

## Reproduction and next test

An existing C++17 compiler and Python standard library suffice:

```text
clang++ -std=c++17 -O2 scripts/homophonic_anneal.cpp -o scratch/homophonic_anneal.exe
python scripts/homophonic_language_search.py --kernel scratch/homophonic_anneal.exe --self-test
python scripts/homophonic_language_search.py --kernel scratch/homophonic_anneal.exe --output scratch/homophonic_calibration_reproduction.json
```

Use a fresh output path. The reference hashes are fixed; cross-platform
floating-point libraries may change stochastic search paths. The run used
Clang 21.1.8 on Windows x64; binary and source hashes are in the result.

The completed Eye screen reused the same models, objective and search
budget for English/Finnish and forward/reverse body reading. It fits the first
six bodies and scores the last two without modifying the chosen map. A
count-preserving, no-adjacent-repeat shuffle receives the same search for
each configuration. These four configurations were fixed before opening the
new Eye experiment.


## Eye result: inconclusive, no verified plaintext

The first-eight screen completed on 2026-10-04. Each of four configurations
received 12 restarts of 200,000 proposals, and its paired shuffle received the
same budget: 19.2 million proposals across eight searches. The fitting bodies
contain 677 symbols and the two withheld bodies contain 237. Fitting observes
82 cipher labels; the remaining label appears once in the withheld bodies and
its mapping has no training support.

| Model | Reading | Fitting score per quad | Withheld score per quad | Paired shuffle withheld score |
| --- | --- | ---: | ---: | ---: |
| English | Forward | 2.1741 | 0.7263 | 0.4902 |
| English | Reverse | 2.2210 | 0.7120 | 0.4770 |
| Finnish | Forward | 2.0074 | 0.7380 | 0.6465 |
| Finnish | Reverse | 2.0353 | 0.7175 | 0.4920 |

The selected decodings contain word-like fragments but no coherent complete
message or verified plaintext. Withheld scores are far below the corresponding
known-text calibration scores (English 3.9631; Finnish 3.3694). The Eye outputs
score somewhat above their paired shuffles. One shuffle per configuration,
shared structure across messages and optimizer uncertainty prevent treating
that difference as a significance result or a discovery of the cipher family.

This is **not an exclusion** of English, Finnish or stationary homophones.
The model assumes one common character mapping across bodies, the language
models use particular poetry corpora, the search is finite, and the calibration
plants exposed fewer distinct labels than the Eye fitting sample. Changing
codebooks, polygraphs, transposition, feedback and other languages are outside
the test. No ninth numeric record was decoded. No settings were changed after
examining these withheld results.

The [complete Eye result](../results/homophonic_language_eye_v1.json) preserves
all eight runs, every restart's fitting-selected map, candidate texts, source
identities, coverage and matched controls. The wrapper is
`scripts/homophonic_language_eye.py`.
The native results were checked by the independent full-score implementation
on every restart and on each selected withheld decoding.
A separate result audit rebuilt both reference models, directly rescored all
16 selected fitting/withheld decoded strings and confirmed the eight fitting-only
winner selections and paired-null consistency. It did not reread raw Eye data
or rerun the native search.

To reproduce after building the kernel and running a fresh calibration, use
fresh marker/result paths and pass that calibration explicitly. The wrapper
checks the unchanged source identities, fixed settings, successful recovery
status, and the binary identity from the supplied calibration. This supports
rebuilds whose executable hashes differ, without changing the search method.

```text
python scripts/homophonic_language_eye.py --kernel scratch/homophonic_anneal.exe --calibration scratch/homophonic_calibration_reproduction.json --started scratch/homophonic_eye_reproduction_STARTED.json --output scratch/homophonic_eye_reproduction.json
```

The next study should test an explicitly different decoder assumption rather
than tune this search against its now-observed withheld messages. A bounded
letter-group or context-dependent decoding is a possible next experiment;
it needs its own known-answer control before an Eye failure is interpreted.
