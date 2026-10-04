# Unknown-text homophone search without word spaces

## Question

The preceding [spaced-text search](HOMOPHONIC_COPY_LANGUAGE_SEARCH.md) found
no verified Eye plaintext. A [full-symbol calibration](HOMOPHONIC_HIGH_COVERAGE_CALIBRATION.md)
showed that its optimizer can recover constructed examples with all 83 labels
observed. Neither answers whether the messages decode to text with word
spaces removed: the language statistics used so far were trained with spaces.
Allowing a mapping that happens not to emit a space does not rebuild those
statistics for the alternative plaintext convention.

This experiment changes the normalization and resulting language model.
It retains one shared many-to-one character mapping, with zero or one shared
COPY symbol that repeats the immediately preceding output character. Every
input label emits one letter. COPY cannot start a body, and no external seed,
previous body or omitted marker supplies an initial character. Other cipher
families and languages remain outside this model.

## Fixed calibration

The same public English and Finnish Kalevala snapshots are normalized to NFC
uppercase using the existing character policy. After whitespace is normalized
to ASCII space, **remove every space before splitting the corpus**. English
then has 26 candidate letters and Finnish 29, including Å, Ä and Ö. Punctuation
and unsupported letters follow the existing explicit deletion policy.

Rebuild the 60/20/20 model/fitting/withheld split, four-character buffers,
quadgram table and fixed 680/243-character passages from this letter stream.
Do not reuse spaced weights or merely strip spaces from the earlier planted
messages. Removing spaces creates cross-word letter groups and can create
new repeated-letter pairs; the COPY placement and ordinary pool minima are
computed from the new passages.

Public-reference preflight found no unsupported withheld characters or
infeasible minimum pools in either new passage set. The unchanged coverage
generator therefore uses all 83 labels during fitting. Its balanced symbol
selection is a constructed capability control, not a proposed Eye encoder.
It does not replace windows, insert letters or select passages by recovery.

There are three fixed seed replicates for each language and encoder variant
(COPY and ordinary), each paired with a count-preserving, no-adjacent-repeat
shuffle: 24 searches and 12 positives. Plant seeds are 841006 +
10000*replicate + 100*language_ordinal + 10*mode_index; shuffle and optimizer
seeds add 1,000,000 and 2,000,000. The language and mode orders are
English/Finnish and COPY/ordinary. All results remain available.

The native kernel and objective remain unchanged: 12 restarts of 200,000
proposals, temperatures 20 to 0.05, 2% opcode moves, and 20% swaps conditional
on ordinary mapping moves. Each winner is selected by fitting score alone.
Known plaintext is withheld from the optimizer and used afterward for
recovery statistics and comparison against a known feasible key's score.

Every positive must recover at least 95% of withheld characters and 95% of
fitting-observed ordinary key entries. COPY positives must also recover the
planted opcode. Exact recovery remains a separate result. These are new
encryption/search seeds for the same fixed passages, not twelve independent
corpora. Scores cannot rank languages or spaced versus letters-only policies.
Null shuffling preserves ciphertext counts, not decoded counts or which
opcode choices are admissible at body starts.

Calibration uses public references only. A new Eye run may follow successful
capability checks; a failed calibration must not be presented as evidence
against letters-only plaintext or the cipher family.

## Reproduction

Use an existing C++17 compiler and Python standard library, preserving the
source and corpus identities checked by the driver. Choose a fresh output:

```text
clang++ -std=c++17 -O2 scripts/homophonic_copy_anneal.cpp -o scratch/homophonic_copy_anneal.exe
python scripts/homophonic_letters_language_search.py --kernel scratch/homophonic_copy_anneal.exe --output scratch/homophonic_letters_calibration_reproduction.json
```

The driver runs three literal normalization checks covering whitespace,
punctuation, composed/decomposed Finnish characters and a doubled letter
created by removing a word boundary. Every restart fitting score and selected
withheld score is checked by independent sequential decoding and full scoring.
It records exact code/reference/binary identities with every result. Native
floating-point libraries can change stochastic paths across platforms.

## Calibration result

The fixed calibration completed on 2026-10-04 with **12/12 positives passing**
and all 83 labels observed during fitting in every positive. Nine recovered
both the ordinary fitting map and the withheld text exactly. Every COPY plant
recovered the correct opcode; every ordinary plant selected no opcode.

| Language | Variant | Withheld accuracy across three seeds | Ordinary-key accuracy | Exact withheld text |
| --- | --- | ---: | ---: | ---: |
| English | COPY | 99.18%, 99.18%, 100% | 98.78%, 98.78%, 100% | 1/3 |
| English | Ordinary | 100%, 100%, 100% | 100%, 100%, 100% | 3/3 |
| Finnish | COPY | 99.59%, 100%, 100% | 98.78%, 100%, 100% | 2/3 |
| Finnish | Ordinary | 100%, 100%, 100% | 100%, 100%, 100% | 3/3 |

The two imperfect English cases each mapped one D homophone to S and recovered
241/243 withheld characters. The imperfect Finnish case mapped one P
homophone to T and recovered 242/243. All three selected wrong keys scored
above the planted key on fitting data, by approximately 3.6424, 1.2411 and
0.2122 respectively. These passes establish approximate recovery capability;
they also show that the objective is not an exact plaintext certificate.

COPY occurs 29 times in English fitting across eight different output letters
and four times in withheld text. Finnish fitting has 37 COPY emissions across
eleven letters and withheld text has fourteen. These recomputed counts differ
from the spaced-text construction because the letter stream and selected
passages changed.

| Language | Positives, withheld score per quad | Paired shuffles, withheld score per quad |
| --- | ---: | ---: |
| English | 3.4377-3.4937 | 0.7243-0.9460 |
| Finnish | 2.8926-2.9159 | 0.8031-1.1510 |

Compare only within a row and this normalization policy. These are descriptive
control ranges, not significance probabilities or language rankings.

The [complete calibration](../results/homophonic_letters_calibration_v1.json)
preserves all 24 runs, 288 restart outcomes, fixed source identities, planted
keys/texts, source splits, space-removal metadata and recovery measurements.
No Eye input or private fixture was read for calibration.

A separate audit rebuilt the letters-only models directly from the public
sources and used its own sequential decoder. It confirmed all 288 restart
fitting scores, 24 selected withheld scores and 24 fitting-only winner
selections, with score differences below 7e-13. It also checked all recovery,
full-coverage/pool-count, COPY-mask, normalization, seed, source-identity and
paired-null fields. One Finnish COPY shuffle places the planted opcode at a
fitting-body start, correctly making it inadmissible there; the null is not
claimed to preserve the planted opcode's admissibility. The audit did not
import the new model module or rerun the generator or native search.

## Fixed Eye test after capability validation

The separate actual wrapper used the same shared reference-model function,
letters-only policy, kernel and budget. The first six bodies fit one opcode
and map; the last two receive the frozen candidate. These are optimizer
holdouts, not messages untouched by earlier research.

English/Finnish and forward/reverse body reading each receive an actual and
paired-shuffle run: eight searches. Native seeds are 2841006 plus the language
ordinal. One original-count/no-repeat shuffle uses seed 1841006 and is reversed
along with the real bodies. These choices were fixed before the new Eye read.

A fresh exclusive marker must precede the immutable first-eight reader.
Initial markers are omitted and the ninth numeric record remains opaque.
Invalid heldout COPY starts remain invalid, without replacement winners or
invented initial characters. Every restart and separate fitting/withheld
decoding is retained. No setting may be tuned against these withheld results.

## Eye result

The fixed first-eight run completed on 2026-10-04. **No verified plaintext was
recovered.** All four real-data candidates were syntactically valid, but none
gave a coherent complete decoding. Familiar short fragments within otherwise
incoherent output are not evidence of a solution.

| Language | Body reading | Selected COPY | Fitting score per quad | Withheld score per quad | Paired shuffle, withheld |
| --- | --- | ---: | ---: | ---: | ---: |
| English | Forward | 50 | 2.3052 | 0.9450 | Invalid COPY start |
| English | Reverse | None | 2.2704 | 0.9933 | 0.6184 |
| Finnish | Forward | 12 | 2.1418 | 0.7949 | 0.8067 |
| Finnish | Reverse | None | 2.1962 | 1.1761 | 0.9466 |

These descriptive scores are comparable only within the same language and
normalization. Real withheld scores are well below the corresponding
known-text positive controls. A single shuffled control per configuration
does not support a significance probability, and this finite heuristic search
does not exclude either language or the cipher family.

The English forward shuffle selected opcode 69 using fitting data. That
opcode begins west4, so its entire withheld decoding and score remain null.
The result is invalid, not a zero score. No alternate winner was selected.

Real English forward opcode 50 occurs four times during fitting and three
times in withheld data. Finnish forward opcode 12 occurs four times during
fitting and never in withheld data. The reversed real candidates use no COPY
opcode. The raw fitting sample contains 82 labels; after COPY collapsing the
forward candidates expose 81 ordinary labels, and the reverse candidates 82.
Label 27 occurs only in withheld data in all four real configurations, so its
ordinary mapping has no fitting evidence.

The [complete Eye result](../results/homophonic_letters_language_eye_v1.json)
preserves all eight searches, 96 restart outcomes, selected mappings, separate
decoded partitions, original and shuffled bodies, coverage, seeds and source
identities. The ninth numeric record was not decoded.

A separate audit rebuilt the public models and used its own sequential
decoder. It confirmed all 96 restart fitting scores, seven valid selected
withheld scores, all eight earliest fitting-score winners and all sixteen
decoded partitions, including the invalid partition. Maximum score difference
was below 5e-13. It also checked normalization, source identities, seeds,
coverage, null counts and the absence of adjacent equal cipher labels. It
did not import the new model module, reopen raw Eye input or rerun the native
optimizer. This verifies the saved computation, not a decipherment.

To reproduce the actual run, supply the calibration produced above and choose
fresh marker and output paths. The wrapper requires the same calibrated
binary and checked source/reference identities:

```text
python scripts/homophonic_letters_language_eye.py --kernel scratch/homophonic_copy_anneal.exe --calibration scratch/homophonic_letters_calibration_reproduction.json --started scratch/homophonic_letters_eye_reproduction_STARTED.json --output scratch/homophonic_letters_eye_reproduction.json
```
