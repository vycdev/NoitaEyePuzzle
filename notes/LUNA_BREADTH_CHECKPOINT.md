# Luna breadth checkpoint

All 100 requested Luna research workers have returned, after launch in waves under
the limit of three workers plus the coordinating agent. Their work includes
actual tests, synthetic controls, historical sources, mathematical proofs
and independent reviews; this does not mean 100 discoveries or a solution.
The [saved campaign ledger](../results/luna_breadth_campaign_v1.json) records
all 100 launches and their outcome limitations. The final periodic-key screen
has been independently verified. No Eye plaintext or complete generating
mechanism has been recovered; the original solve goal remains unfinished.

This checkpoint starts with five mathematical results from different branches,
then records independent source, recurrence, overlap and periodic-key checks.
The maintained verifiers independently implement their calculations using
the eight bodies already stored in `results/breadth_first_eight_v1.json`.
They import no worker implementations, check that input's exact SHA-256, and
do not read RAW, private fixtures, or the ninth message. These eight bodies
have been examined repeatedly; they are not a fresh statistical holdout.

## Verified results and their limits

| Hypothesis | Result on eight bodies | Scope |
| --- | --- | --- |
| Periodic injective substitution, shared phase-zero reset | At each period 1–32, compute the largest distinct-label support of any phase. For a 30-character alphabet, only periods 25, 26, 28, 29, 30, 31, 32 pass this necessary bound. | Phase-specific injective encoders only. Long-period survivors are sparse-data compatibility, not recovered periods. Homophones and independent message phases are outside this test. |
| Coordinate register differences | All 124 nonzero elements of F5³ occur among 906 adjacent differences. | With canonical base-five coordinates and fixed lag one, differences cannot be a shared character codebook with at most 30 entries. Other register/feedback rules remain open. |
| Quinary pair-prefix grammar | Four of 50 settings consume all eight streams exactly; all four reverse the complete digit stream and use all 29 possible leaves. | Syntactic compatibility only. No character assignment or plaintext follows. |
| Two-character affine block encoding over F5 | All 3,906 projective nonzero linear forms were evaluated on 455 complete two-token blocks. Two forms have support 4; the other 3,904 have support 5. None has the required support at most 2. | Excludes the fixed canonical rank-0–29 plaintext encoding under a common invertible affine six-coordinate transform, forward pairing from offset zero. Arbitrary sparse codebooks, digit permutations, and other block sizes are outside scope. |
| Relative turtle commands with closed paths | Across all 120 bijections from five digits to forward, backward, left turn, right turn, and no-op, per-body closing counts are 0, 0, 4, 0, 0, 0, 0, 0. No assignment closes every body. | Canonical three-digit expansion, body reset, forward reading, unit movement and quarter turns. Closure is an additional hypothesis; this does not reject drawings generally. |

For periodic substitutions, the necessary surviving periods are:

- Alphabet size 26: 30, 31, 32.
- Alphabet size 27: 28, 30, 31, 32.
- Alphabet size 29: 26, 28, 29, 30, 31, 32.
- Alphabet size 30: 25, 26, 28, 29, 30, 31, 32.

In the prefix grammar, each ordinary digit pair is a leaf, except a chosen
escape pair that consumes one further digit and selects one of five leaves.
Thus there are 24 length-two leaves and five length-three leaves. Parsing
starts afresh for each body; dangling digits or an incomplete escape reject
the setting. The surviving escape pairs are (0,3), (1,0), (1,3), and (4,0),
each with full-stream reversal. Independent worker 14 and the maintained
verifier reproduce these results and all decoded leaf counts. This does not
identify a language. Exploratory surrogate checks are still under review;
their conditional tail rates must not be read as significance across the
many representations searched in this project.

The affine-block condition follows without enumerating matrices. For
plaintext ranks 0–29, each character's leading base-five coordinate lies in
{0,1}. Under an invertible affine map, recovering that coordinate is a
nonzero linear functional of the ciphertext plus a constant. It therefore
must take at most two values. Adding a constant or scaling by a nonzero
element does not change support size, so one representative per projective
class suffices. An odd final token is omitted, which relaxes the rejection.

The subsequent affine extension also allows every global orientation-digit
renaming and both pairing offsets, independently for each body. The 120 digit
permutations reduce to six representatives by post-affine normalization to
p(0)=0 and p(1)=1; that normalization is absorbed into the unknown affine block
map. All 96 body/renaming/offset cases have exact minimum support 4 across
3,906 forms each. The verifier establishes a lower bound by clipping support
counts at 4 and provides an explicit coordinate functional with support 4.
This remains a rejection even if each body selects its own settings and map.
It still does not cover arbitrary sparse plaintext codebooks, separate digit
permutations for each coordinate, or other block sizes. Worker 35's attempted
independent enumeration was incomplete and remains UNKNOWN; root's separate
enumeration completed all 96 cases and independently verified the extension.

## Research and verification provenance

The contributing workers were 6 (phase support), 7 (register differences),
13/14 (prefix grammar and independent replication), 15 (affine blocks), and
16 (turtle closure). Workers' complete local artifacts and attempt histories
remain in their individual `scratch/luna_*` directories. Worker 7 overwrote
its first start record after a schema repair; worker 15 hashed input bytes
before its start record, parsed afterward, and failed a final exclusive
marker reopen after successfully saving its result. Worker 16 retained
several parser, coordinate, and representation repairs before its final run.
These branches are **not described as flawless single-execution blind trials**.
The deterministic results above have been reimplemented and verified; that
verification does not erase those procedural limitations.

The campaign also checked source quotations, historical mechanisms,
language statistics, and controls for apparent leads. Synthetic roundtrips,
historical resemblance, alphabet sizes, and a worker's plausible narrative
are not treated as evidence of a solution. Broad language or cipher-family
exclusions do not follow from the bounded tests in this checkpoint.

A complete [fixed-width polygram quotation replication](HOMOPHONIC_FIXED_POLYGRAM_SCREEN.md)
is now preserved separately. Its 256 cases and 153,347,872 eligible offsets
have zero matches under the named source and encoding policies; its report
discloses the faulty earlier control and the independent replacement run.

## Reproduce

From the repository root, using the Python standard library:

```powershell
python scripts/luna_breadth_verify.py
```

The latest saved verification is `results/luna_breadth_invariants_v2.json`;
the earlier v1 result remains preserved. The script
prints JSON by default. `--output <new-path>` creates an output exclusively;
it will not replace an existing result. It does not rerun the campaign or
modify any worker's historical artifacts.

## Independent recurrence verification

`scripts/luna_recurrence_verify.py` independently audits direct autonomous
affine recurrences of orders 1 through 8. Its 32 cases cover the eight
canonical label streams over F83 and their 24 separate base-five coordinate
streams over F5. Coefficients, constants, and seeds may differ in every
stream. Every case is inconsistent: the exact augmented rank exceeds the
coefficient rank. An order-eight inconsistency also rules out lower orders,
which embed by setting the extra coefficients to zero. The saved result
contains a finite inconsistent prefix for each case.

All 18 independent synthetic controls pass: 16 planted recurrences and two
contradictions with identical preceding states. This does not exclude
hidden-state generators, recurrences driven by plaintext, arbitrary digit
renamings, or general stream ciphers. It independently confirms the bounded
claims of workers 32 and 49. Reproduce with a fresh output directory:

```powershell
python scripts/luna_recurrence_verify.py --output-dir results/luna_recurrence_new
```

The preserved run is `results/luna_recurrence_v1/result.json`.

## Withdrawn worker inference

Worker 50 initially filtered cumulative cube orientations by requiring all
eight messages to emit the same state at corresponding token positions.
A common state-to-character mapping imposes no such cross-message equality.
That extra-condition result has been withdrawn and does not reject the
cumulative model. Its original files and explicit correction remain local.

## Independently verified overlap models

`scripts/luna_overlap_verify.py` checks fixed injective maps from ciphertext
labels to character tuples. Adjacent tuples share the stated suffix/prefix;
loop edges are allowed. All eight bodies independently, and a shared
codebook pooled across their separate streams, force distinct labels to
have identical tuples for two models: length-two tuples with one-character
overlap, and length-three tuples with two-character overlap. This excludes
those injective models over any plaintext alphabet. Worker 69 independently
confirms the second model; its result field called labels counts retained
signatures incorrectly, so the maintained verifier reports the actual count.
Worker 64 failed its synthetic controls and never established an actual
edge result; root implemented and completed that check separately.

Length-three tuples with one-character overlap always admit an unlimited
alphabet construction: assign label c the tuple (0,c,0). Passing an
unbounded-alphabet consistency check is therefore nondiscriminating.
However, labels forced to share both outer characters need distinct middle
characters. The resulting necessary alphabet bounds for the eight bodies
are 8, 14, 41, 7, 42, 33, 24, 21, in input order. They are lower bounds,
not generally the exact per-body minima. The pooled bound is 83 and is
exact: the universal construction uses 83 symbols, attaining that bound.
Thus this shared-codebook model also fails for ordinary letter alphabets.
Homophonic/noninjective maps, other overlaps, variable lengths and other
reading orders remain outside these conclusions.

The source imports no worker implementation and uses the pinned tracked
first-eight projection only. All seven synthetic controls pass, including
generated valid overlapping words, exact collision fixtures, and a valid
graph with a loop. The 27 preserved cases are in
`results/luna_overlap_v1/result.json`. Reproduce with a fresh directory:

```powershell
python scripts/luna_overlap_verify.py --output-dir results/luna_overlap_new
```

The Latin substitution control from worker 63 is not a valid blind
calibration: it trained its language model on the plaintext windows used
to generate its fitting ciphertext. That claim is withdrawn. Worker 70
reported a disjoint-source correction, but neither the claimed source file
nor a completed result was found at the supplied paths; it remains UNKNOWN. Neither
control was applied to Eye data.

## Algebraic extensions and repeated-search coverage

The recurrence exclusion also covers a specific hidden-state family. Let
x(t+1)=A*x(t)+b over the same finite field, with state dimension d, and let
y(t)=c^T*x(t)+e. Applying the characteristic polynomial of A to the shift
operator gives a constant vector: the state-dependent term vanishes by
Cayley-Hamilton. Hence y obeys an affine scalar recurrence of order at most
d. The verified failures through order eight therefore also exclude this
autonomous affine-state family with d<=8 and affine-linear observations of
the canonical F83 labels or F5 coordinates. Nonlinear output encodings,
unknown nonlinear digit renamings, plaintext inputs, varying transitions
and larger states remain outside the conclusion. This theorem extends the
original scalar interpretation; it is not a general hidden-state exclusion.
Worker 83 independently derived the proof. Root also checked the dimension-2
identity for all 625 matrices over F5 with fixed bias, observation and initial
state (11,250 exact equations); these synthetic controls support implementation
checks, while the symbolic proof establishes the general result.

For a turtle command word, reversing its order and inverting every primitive
gives the inverse rigid motion. Its translation vanishes exactly when the
original translation vanishes. Command inversion merely permutes the five
commands, already covered by all 120 assignments. Full-stream reversal thus
adds no position-closure cases to the verified screen. Reversing digits only
within each trigram is a different operation and is not covered by this proof.

The exact stationary homophone source scans depend on ciphertext equality
patterns. Any global bijective relabeling preserves those patterns, including
all global orientation-digit permutations and fixed permutations of the
three digit positions inside every token. Such renamings need no repeat
source scan; transformed numeric labels need not remain within 0..82.
Position-dependent renamings, regrouping, and noninjective collapses can
change equality and are outside this invariance result.

The reported worker 70 corrected calibration source was not found at its
claimed path when root checked; no result was found either. Its artifact and
execution remain unverified. No corrected unknown-key Latin recovery is
claimed.

## Independent periodic-key exclusion

`scripts/luna_periodic_interval_verify.py` tests periods T=1 through 64 for
an additive periodic key over F83, allowing a nonzero global scale and
plaintext ranks from a consecutive cyclic alphabet of at most 30 symbols.
Each body may choose its own scale, key and starting phase, which is more
permissive than requiring a shared key. For a fixed scale and period, the
scaled labels at each residue class must fit a cyclic interval of 30 ranks.
The shortest interval has cardinality 84 minus the largest cyclic gap.
Phase shifts only permute residue classes; opposite scales have identical
interval cardinalities, leaving 41 scale representatives.

The independent root run completed all 20,992 body/period/scale cases.
Every individual body/period pair has zero surviving scales. Worker
85 independently obtained the same 512 sets of surviving scales after repairing
serialization, compiler-availability and input-shape errors; its failed
attempts remain preserved. Root's separate implementation completed five
interval boundary controls, one planted periodic case, 164 sign-equivalence
comparisons and 41 negative full-residue checks. A further source-only audit
by worker 99 found no mathematical or implementation defect in this scope.

This is an exact necessary-condition exclusion, so it needs no statistical
significance correction. Surviving a necessary condition would not establish
language, a common key or plaintext. Nonconsecutive codebooks, periods above
64, and other readings remain open. In particular, the proposed period-83
follow-up was not run in this campaign. Reproduce with a fresh directory:

```powershell
python scripts/luna_periodic_interval_verify.py --output-dir results/luna_periodic_interval_new
```

The preserved independent run is `results/luna_periodic_interval_v1/result.json`.

## Focused follow-up: prefix grammar plus unknown text

The four syntactically compatible reversed grammars now have a complete
English/Finnish language test. `scripts/prefix_language_search.py` maps their
29 leaves to letters with one stationary, potentially many-to-one map shared
across bodies. It permits no COPY operator. Finnish bijective substitution
is not separately optimized or claimed. The native optimizer and its fixed
12 restarts of 200,000 proposals are unchanged from the earlier ordinary
homophone implementation.

Before actual input, eight constructed positives matched the four known
grammar length vectors in each language. Language weights use the first 60%
of the corresponding letters-only public Kalevala stream; planted fitting
and withheld passages come from the later 20% partitions, with four-character
buffers. Every selected positive recovered all 29 fitting key entries and
the withheld text exactly. The full-coverage plants use balanced homophone
selection; they are capability controls, not an inferred Eye encoder or a
model of the physical 83-label restriction. Related shapes reuse passages,
and text repetition within a work is not eliminated by positional separation.

The fixed actual test then fitted the first six bodies and applied each
unchanged map to the last two, for all four escapes in both languages.
All 29 leaves occur during fitting, with no withheld-only labels. No coherent
complete plaintext was recovered. Short familiar fragments embedded in
incoherent output are not treated as candidates.

| Language | Escape | Actual withheld score per quad | Paired shuffle |
| --- | --- | ---: | ---: |
| English | (0,3) | 0.9698 | 0.9158 |
| English | (1,0) | 0.9312 | 0.9531 |
| English | (1,3) | 0.9095 | 0.9326 |
| English | (4,0) | 1.1703 | 0.8709 |
| Finnish | (0,3) | 1.1094 | 0.9149 |
| Finnish | (1,0) | 1.1160 | 1.1131 |
| Finnish | (1,3) | 1.0948 | 0.9497 |
| Finnish | (4,0) | 1.1912 | 1.1053 |

The corresponding positive-control withheld ranges are 3.3967–3.4136 for
English and 2.9344–2.9413 for Finnish. These are descriptive heuristic scores,
not probabilities, language rankings or an exact family exclusion. One
count-preserving shuffle per case is a sanity control; it does not repeat
grammar selection or establish a global significance level. The last two
bodies are optimizer holdouts only: all eight were reused and had already
selected the four parse-compatible grammars. The ninth was not read.

Separate auditors rebuilt the public models without importing the producer
and verified all 192 restart fitting maps and scores in each of calibration
and actual output, as well as selected withheld scores and fit-only winners.
Only selected positive winners are all exact: 53 of 96 individual positive
restarts reached 95% withheld accuracy. Audit sources and receipts are saved
with `results/prefix_language_calibration_v1` and
`results/prefix_language_actual_v1`.

To reproduce, compile `scripts/homophonic_anneal.cpp` with an existing C++17
compiler, then use fresh output directories:

```powershell
python scripts/prefix_language_search.py --mode calibrate --kernel scratch/prefix_language_native_v1/homophonic_anneal.exe --output-dir results/prefix_language_calibration_new
python scripts/prefix_language_search.py --mode actual --kernel scratch/prefix_language_native_v1/homophonic_anneal.exe --calibration results/prefix_language_calibration_new/result.json --output-dir results/prefix_language_actual_new
```

## Focused follow-up: corrected Latin calibration

A new ordinary-homophone calibration uses the pinned Perseus Latin edition
of Caesar books 1–7 and Hirtius book 8, with uppercase letters, U folded to V,
and the stated 23-letter alphabet. Books 1–6 train the model; consecutive
passages from book 7 fit the key and book 8 assess withheld recovery. Paragraphs
are concatenated within each book, and quadgrams never cross book boundaries.

All three fixed-seed positives pass the predeclared 95% thresholds, with
75–76 fitting labels observed, key accuracy 97.37–98.68%, and 241/243 withheld
characters correct each. None recovers both withheld passages exactly; two
plants also contain a withheld-only label. These controls do not establish
full 83-label recovery or an Eye plaintext. Root independently reconstructed
all plants and paired shuffles, checked 72 restart maps and all selected
scores, and confirmed the figures without importing the producer or rerunning
the optimizer. The original source, start record, result, reference provenance
and independent audit are preserved in `results/latin_language_calibration_v1`.

The subsequent fixed ordinary-homophone Eye test used that same Latin model
and native binary, with separate forward and reverse readings. It selected
each key on the first six bodies and applied it unchanged to the last two.
No coherent complete Latin plaintext was recovered. Forward/reverse withheld
scores per quad are 1.0274/0.9924; the paired shuffled controls are
0.8977/0.9716. The positive-control range is 2.8612–2.8712. These descriptive
heuristics provide no significance claim, and a failed finite search does
not exclude Latin or ordinary homophones.

Both readings observe 82 labels during fitting; label 27 occurs only in the
withheld bodies and its mapping has no fitting evidence. The calibration's
75–76 observed fitting labels also make its coverage less demanding than
the actual sample. Source style, book partitions and normalizations are
explicit assumptions, not an identification of the puzzle's language.

An independent audit rebuilt the Latin model and verified all 48 restart
fitting scores, four selected withheld scores, fit-only winners, complete
decoded strings, coverage, and the shared reversed-shuffle relation. Maximum
score difference was below 5e-13. It read saved actual outputs, not RAW or the
ninth, and did not rerun the optimizer. The runtime calibration gate checks
reference/native identities and recovery thresholds; this run also received
source review and independent calibration reconstruction. The gate alone does
not compare every calibration-driver setting or its identity, so arbitrary
other calibration receipts must not be treated as interchangeable with the
audited one.

`scripts/latin_homophonic_search.py` provides calibration and actual modes,
with an exclusive start record, pinned XML/source identities, a passing
calibration gate and full score checks. The original frozen calibration
producer is retained separately. To replay actual mode in this checkout:

```powershell
python scripts/latin_homophonic_search.py --mode actual --reference scratch/latin_caesar_source_v1/data__phi0448__phi001__phi0448.phi001.perseus-lat2.xml --native-source scripts/homophonic_anneal.cpp --kernel scratch/prefix_language_native_v1/homophonic_anneal.exe --calibration results/latin_language_calibration_v1/COMPLETION.json --input results/breadth_first_eight_v1.json --output-dir results/latin_homophonic_actual_new
```

On another machine, obtain the exact public XML identified by
`results/latin_language_calibration_v1/reference.json`, compile the fixed C++
source, and run `--mode calibrate` with the new binary and a fresh output
directory first. Actual mode requires a passing calibration for the same
binary and XML. The preserved actual outputs are in
`results/latin_homophonic_actual_v1`; the ninth message remains unread by
these follow-ups, and the full solve goal remains unfinished.

## Cumulative cube model: corrected structural preparation

The earlier worker-50 exclusion is withdrawn: a common orientation-to-letter
map does not require corresponding positions in different messages to have
the same orientation. A corrected model now has independent matrix and
six-face-permutation derivations, preserved with provenance in
`results/cumulative_cube_structure_v1/manifest.json`.

Assign the five digits bijectively to identity and positive/negative quarter
turns about the x and y axes. Reset to identity at each body, accumulate the
three commands in each canonical trigram, and emit its endpoint orientation.
There are 24 states. The command-set normalizer has order eight and acts
freely on the 120 assignments, leaving 15 global assignment classes. This
is a relabeling of every prefix state across all bodies, not merely an
endpoint-frequency coincidence. A common reset is absorbed into the shared
output map; left/right multiplication conventions are covered by inverting
the primitive assignments and output states.

Two physical readings remain distinct: forward, and reversal of the entire
expanded digit stream within each body. That reversal changes both trigram
order and within-trigram digit order. The menu does not cover arbitrary
coordinate permutations, per-body assignments, or per-body resets.

All 125 possible triples reach 23 rotations. The canonical 83 labels reach
21--23, with the reversed physical-wire interpretation checked separately.
Partitioning the 24 states into three fixed letter classes of eight gives
at least five reachable destinations for every next letter from every state.
After excluding the previous wire label, at least four choices remain.
The physical encoder controls recover three fixed strings under every one
of the 15 assignments in both directions, with valid labels and no adjacent
wire repeats. These are small-alphabet synthetic controls; they do not
establish that a natural-language passage over 19--24 letters can be encoded
under a map fixed independently of that passage, or that the Eye uses this
mechanism.

The next step is a separately labeled conditional 24-state language-search
calibration. The same native optimizer and search budget must recover known
text before an actual-data trial. The 83-slot kernel can represent 24 active
states, but many proposals affect only unused slots; its applicability alone
does not establish sufficient recovery power. No Eye input was read during
these structural preparations, and no plaintext was recovered by them.

The maintained `scripts/cumulative_cube_language_search.py` subsequently
passed nine conditional state-to-letter calibration cases: three fixed keys
for each of English, Finnish, and Latin. Every selected fitting-score winner
recovers all 24 fitted state mappings and both withheld passages exactly.
The nine paired count-preserving shuffles and every restart are retained in
`results/cumulative_cube_language_calibration_v1`. An independent auditor
rebuilt all plants, shuffles, language models and source partitions, checked
216 restart maps and scores, and verified the selected-winner and recovery
figures. Three plants per language reuse the same text, so these are key
replicates, not independent source samples. This is per-configuration
optimizer capability; it does not estimate a false-positive rate across the
90-setting actual menu.

English and Finnish use letters-only normalized Kalevala text split 60/20/20
with four-character buffers. Latin uses the same pinned Perseus XML as the
earlier study, with books 1--6 for the model, book 7 for fitting and book 8
for withheld recovery. All three use lengths 98, 102, 117, 101, 136, 123, 118,
and 119. The native budget is unchanged: 12 restarts of 200,000 proposals,
using only the first six bodies to select a key. Only the 24 observed state
slots contribute to scores; the remaining slots in the 83-slot kernel
reduce search efficiency. Calibration measures that same implementation.

Source review caught and fixed a command-index/matrix mismatch in the
actual transformation call and corrected inherited passage-length metadata
before the source was frozen or calibration ran. The corrected physical
transform was checked independently on 1,200 synthetic emitted states using
face permutations. Calibration records the compiled binary hash and checks
its incremental scores; actual mode requires the same sources, binary,
references and settings. A fresh build must obtain its own passing
calibration first.

The frozen actual run completed all 15 assignment classes in both physical
reading directions for English, Finnish and Latin: 90 settings and 90 paired
within-body state-count shuffles. Each setting fits one shared map to the
first six bodies and applies it unchanged to the last two. Review of all
720 real decoded bodies found no coherent complete plaintext candidate.
The English/Finnish and Latin reading assessments are saved with
`results/cumulative_cube_language_actual_v1`; they are assessments of these
selected keys, not proofs about every key or language. No score threshold or
isolated readable fragment was accepted as a solution.

| Model | Positive-control withheld score per quad | Actual range over 30 settings | Paired-shuffle range |
| --- | ---: | ---: | ---: |
| English | 3.4304 | 0.6756--1.4151 | 0.7000--1.1829 |
| Finnish | 2.9094 | 0.8653--1.6374 | 0.6805--1.1461 |
| Latin | 2.9440 | 0.7829--1.4098 | 0.7608--1.1222 |

These descriptive heuristic scores cannot rank languages or establish a
global significance level. One shuffle per setting does not repeat the
whole research-selection process. All eight bodies have been reused; the
last two are optimizer holdouts only. The ninth and the private fixture were
not accessed by this follow-up. The finite search remains inconclusive for
the cumulative-cube family; source styles, other command sets, reset rules,
and coordinate permutations are explicit limits.

The independent numerical audit verified all 2,160 restart fitting maps and
180 selected withheld scores, all transformations and seeded shuffles, and
the complete saved decodes. It also compared each saved input body with the
authorized pinned first-eight projection after freezing its own start record.
Maximum score roundoff was below 4.6e-13. Its first attempt compared integer
state IDs from two differently ordered representations directly; the second
uses the complete matrix/face-state bijection. Both attempts and the original
sources are preserved. This audit repair required no producer change or
optimizer rerun, and the original all-nine RAW file was not opened.

To reproduce with the pinned public Latin XML and a compiled native kernel,
use fresh output directories for each run:

```powershell
python scripts/cumulative_cube_language_search.py --mode calibrate --latin-reference scratch/latin_caesar_source_v1/data__phi0448__phi001__phi0448.phi001.perseus-lat2.xml --native-source scripts/homophonic_anneal.cpp --kernel scratch/prefix_language_native_v1/homophonic_anneal.exe --output-dir results/cumulative_cube_language_calibration_new
python scripts/cumulative_cube_language_search.py --mode actual --latin-reference scratch/latin_caesar_source_v1/data__phi0448__phi001__phi0448.phi001.perseus-lat2.xml --native-source scripts/homophonic_anneal.cpp --kernel scratch/prefix_language_native_v1/homophonic_anneal.exe --calibration results/cumulative_cube_language_calibration_new/COMPLETION.json --input results/breadth_first_eight_v1.json --output-dir results/cumulative_cube_language_actual_new
```

## Separate arithmetic follow-up: period 83

`scripts/period83_difference_verify.py` tests the natural period-83 extension
separately from the earlier periods 1--64. Its fresh start record freezes
the source and criterion before reading or hashing the pinned first-eight
projection. It allows each body its own nonzero multiplier, additive key,
and starting phase over F83, with plaintext ranks in a translated cyclic
interval of at most 30 residues.

An additive key of period 83 cancels between positions separated by 83.
Every body is shorter than 166, so each phase contains at most two entries.
For some nonzero multiplier, every such pair must have cyclic distance at
most 29. Reflection identifies multipliers a and -a; phases merely relabel
the residue classes, and reversing token order negates the differences.
This is an exact necessary condition even for independently chosen body
keys. It does not assume equal plaintext at corresponding positions.

All 328 body/multiplier cases fail. The minimum required cyclic interval
sizes across the 41 multiplier representatives are respectively
31, 32, 38, 33, 40, 39, 39, and 38 in the fixed body order. Each rejected
multiplier has a saved pair witnessing a distance greater than 29. Controls
include all 6,889 residue pairs checked against explicit enumeration of
translated intervals, eight planted bodies, eight distance boundaries, and
sign/token-reversal comparisons. The result and frozen specification are
in `results/period83_difference_v1`.

An independent implementation froze its own specification before input access
and reproduced all 328 decisions, 10,250 lag-pair distances, 328 failure
witnesses, and the same eight minimum-rank bounds. Its source, start record,
result, and original/local versus repository hash provenance are saved with
the maintained result.

This excludes only that period-83, F83, consecutive-rank model under the
declared tokenization. Nonconsecutive codebooks, other periods, nonlinear
rules, and other digit regroupings remain outside its scope. It is not a
solution of the Eye messages.

## Feedback, fractionation gaps, and variable-length capability

This follow-up reused workers 85, 99, and 100 after all 100 requested Luna
workers had returned. It adds no new worker launches. The three actual
screens below have independently reproduced scoped exclusions; none recovers
plaintext. The first-eight bodies are reused research data, and no ninth
numeric message or private fixture was accessed in this follow-up.

| Model | Complete menu | Result |
| --- | --- | --- |
| Third-order input-driven affine feedback over F83 | 564,898 filters per body; 4,519,184 body/filter cases | No residual alphabet of at most 30 codes for any body |
| Coordinate-block period with phase carried across bodies | 838,124 phase/direction partitions, including the quotient for all periods above 914 | Minimum pooled codeword support 83; no support at most 30 |
| One common permutation inside each ciphertext trigram, then reset-aligned coordinate-block decoding | 5 new permutations, 136 periods, 2 directions: 1,360 settings | Minimum pooled codeword support 83; no support at most 30 |

The third-order model is
`c[i] = a*p[i] + b1*c[i-1] + b2*c[i-2] + b3*c[i-3] + k (mod 83)`.
Here `a` and `b3` are nonzero; `b1,b2,k` are arbitrary constants. The first
three outputs are discarded to allow arbitrary initialization. If plaintext
uses at most 30 numerical codes, the residual after subtracting the three
ciphertext terms must have support at most 30. Codes need not be consecutive.
Each body may choose its own coefficients and codebook in this necessary
relaxation, so failure also excludes a shared choice. The case `b3=0` belongs
to the previously examined lower-order model and was not replayed.

The complete forward coefficient menu also covers token-order reversal:
with `r=1/b3`, the reversed coefficients are `(-b2*r,-b1*r,r)`, and their
residuals are `-r` times the reversed original residuals. This transformation
is a bijection; it does not justify halving the forward menu. Global
invertible affine ciphertext relabelings also preserve support. Nonlinear
label maps, homophonic codebooks above 30 codes, varying keys and other state
rules are outside the exclusion. In particular, an autonomous recurrence
screen is a different model from this input-driven cipher.

The native implementation uses two bitsets and stops a rejected filter at
its 31st distinct value. Its saved histograms describe those prefix lengths;
they do not claim exact final support minima. Tiny-field exhaustive oracles,
a de Bruijn negative, and planted F83 alphabets of sizes 26, 30 and 31 passed.
An independent array-stamp implementation reproduced every body histogram,
survivor list and coefficient count, verified both input projections contain
identical bodies, and independently checked the controls. Its first audit
attempt had a list-wrapper comparison error in the negative-control adapter;
the original failure/source and fresh corrected attempt are preserved. No
producer change or actual-search retry was needed.

For carried phase, a common period and initial phase advance by payload
length across bodies, while each body boundary truncates the transposition
block. The first block may be short; final blocks use their actual lengths.
This is a precise boundary policy, not a test of every possible framing.
All periods 1 through 914 and all their initial phases were tested. For
periods above total payload length 914, at most one period boundary can occur:
no internal cut and each possible single cut inside a body exhaust the
distinct partitions. This gives 836,310 finite-period settings plus 1,814
long-period representatives across two directions. Reversal applies to each
body's entire digit stream, with body order and phase-advance policy unchanged.

The separate coordinate-permutation screen applies one common nonidentity
permutation to the three digits of every ciphertext symbol before optional
full-digit reversal and block decoding. This operation differs from simply
renaming the three axes of recovered plaintext triples. Identity was already
covered and was not rerun. Blocks reset per body in this screen; periods above
136 are equivalent to a whole-body block. Both fractionation exclusions
assume one shared injective plaintext-character-to-triple codebook with at
most 30 codewords. Homophones, larger alphabets, variable emissions and the
joint combination of phase carry with input-axis permutation remain outside
these separate menus.

The independent fractionation implementation reconstructed every block from
coordinate rows and enumerated both complete menus. All 1,360 axis cases
match individually. For phase carry, four complete histograms match, split
by direction and finite/long periods; all 838,124 saved producer CSV rows have
complete unique menu coverage. This is an independent exhaustive computation
and histogram comparison, not a per-setting join of the two phase outputs.
A source reviewer initially confused the finite loop's upper bound 914 with
the per-body optimization threshold 136, then corrected that review after
checking the actual loop. No source change resulted.

The variable-length branch tested capability before touching Eye data.
A known synthetic shared map assigns each of 83 labels a string of length
1--3; eight messages have the real body lengths, and one 2,182-character
synthetic source contains their complete generated texts. The source matcher
reached its fixed 200,000-node cap despite that valid witness. A root check
independently verified every planted text and source offset and reproduced
the same cap using the same solver. This is UNKNOWN, not source rejection.
The literal fixture alphabet contains 23 letters; the original worker README
mistakenly calls it 24, and is preserved with this correction. Full-size
constraint propagation is needed before applying that matcher to historical
texts. A separate lagged plaintext-memory bound has synthetic controls only;
it was not promoted to an actual-data result.

The summary and byte/hash provenance are in
`results/feedback_fractionation_followup_v1`. Sources and receipts are preserved
in `results/third_order_feedback_v1`, `results/fractionation_carried_phase_v1`,
`results/fractionation_cipher_axes_v1`, `results/fractionation_gap_independent_v1`,
and `results/variable_units_fullsize_control_v1`. The full phase table is stored
as lossless `support_rows.csv.gz`. The context archive includes the exact
isolated worker input in gzip form and the worker brief. The accompanying
`original_text_bytes.tar.gz` preserves exact source/receipt bytes, including
original CRLF endings, despite Git text normalization. Restore archived files
and their recorded scratch paths when reproducing original hash identities. Executed sources
are frozen; use a fresh checkout or fresh named attempt when reproducing
one-use output/build directories. These results narrow the stated models;
the goal of decoding all nine messages remains active and unsolved.

## Joint fractionation, lag-2 memory, and variable-length source matching

The joint fractionation follow-up closes the combination left open above:
five common nonidentity permutations inside the physical ciphertext triples,
both full-digit reading directions, and carried block phase. Its 4,190,620
settings cover periods 1--914 with every phase and the complete single-cut
quotient for longer periods. Every setting still requires at least 83 distinct
decoded triples. This excludes only the declared framing with a shared
injective codebook of at most 30 characters. The independent implementation
enumerated the entire menu and matched all ten permutation/direction
histograms. It did not perform a per-setting join of the output vectors.
Artifacts: `results/fractionation_joint_phase_axes_v1` and
`results/fractionation_joint_independent_v1`.

The separate plaintext-memory model is
`q[i] = c[i] + beta*q[i-2] + delta (mod 83)` for `i >= 2`, with free
`q[0],q[1]` included in the output support. A common translation removes
`delta` when `beta != 1`; when `beta == 1`, it sets `q[0]=0` and leaves the
relative second seed and `delta` free. This gives exactly 571,787
representatives for each body and token direction, or 9,148,592 in total.
The search counts the union of both parity chains, not their separate minima.
Every case needs more than 30 codes; the smallest support is 43. Allowing
each body its own parameters and codebook is a necessary relaxation of a
shared model. The independent implementation reproduced all 16 histograms,
1,328 per-beta minima, and all saved minimizing witnesses. This result
does not exclude nonlinear, changing-key, or general plaintext-memory rules.
The initial producer attempt failed a synthetic bookkeeping check before
reading Eye input; its fixed-menu repair and failure are both retained in
`results/plaintext_memory_lag2_actual_v1`.

The new `scripts/variable_unit_source_search.py` addresses a different
mechanism: one shared arbitrary map from each label to a nonempty string of
one, two, or three characters, with homophones allowed. Each decoded body
must occur as a complete substring of its named source. Repeated occurrences
of a label constrain the gaps between occurrences of its candidate string.
Exact domain filtering followed by a bidirectional anchored search preserves
all solutions. Exhaustion proves only the finite source/model combination;
a search or process cap remains UNKNOWN.

The matcher passes 180 tiny cases against literal exhaustive enumeration.
It also recovers all 83 planted mappings and all eight complete texts in
three fixed full-size random controls, using 1,653, 3,721, and 2,531 nodes.
The first is the unchanged fixture that defeated the earlier plain search
at 200,000 nodes. Node definitions differ between implementations, so this
is not a measured CPU-speed ratio. An independent audit checks all cases
and witnesses. An odd-cycle shared-key contradiction and a witness at the
last legal source offset supply additional adversarial controls.

Two natural-text controls recover all eight planted English and Finnish
Kalevala passages from fixed 8,000-character windows. They recover all used
mappings, respectively 65 and 49; the unused dictionary entries are not
recovered. Their dictionaries have 83 entries: English has 52 singleton,
15 bigram and 16 trigram entries, and Finnish has 58, 12 and 13. Independent
reconstruction verifies the normalized sources, dictionaries, encodings,
keys and literal placements. The original producer's false
`planted_offsets_exact` flag is a tuple-versus-list comparison error: all
returned offsets actually equal the planted offsets. The independent
receipt's phrase “full 83-entry key returned” is also incorrect; its numeric
coverage fields correctly report 65 and 49. Frozen records remain intact
and separate errata document the corrections.

Both attempts to recover those same plants from the entire normalized books
hit the 60-second process cap. The original runner did not record which
phase timed out. These outcomes are UNKNOWN, not source exclusions. The
next optimization replaces eager reachability evaluation with early exact
chain discovery, falling back to the original complete dynamic program
after a fixed local work limit. It must pass independent equivalence checks
before any larger-source comparison. No Eye variable-length plaintext has
been recovered, and the nine-message objective remains unmet.

The exact lazy-chain implementation subsequently passed 120,840 exhaustive
chain comparisons, the 180 whole-solver tiny controls and all three random
plants. An independent check covered 11,400 chain cases, an explicitly forced
fallback and an automatic 2,048-state fallback. That independent synthetic
audit omitted a pre-run STARTED marker and discloses the omission; it did
not access Eye or reference-corpus data. Replaying the natural windows with
the exact original normalization returned the same keys, texts and offsets.
One earlier replay accidentally used the helper's broader `isalpha()` filter;
its shifted offsets invalidate it as a same-fixture comparison. A proposed
NFKD repair failed to parse before corpus access. Both attempts are retained.

With lazy chains, the unchanged whole-book plants now finish within 60 seconds
but both reach the 200,000-node search cap. English domain filtering takes
48.51 seconds and Finnish 38.77 seconds; neither returns a key. This locates
two separate costs: eager domain construction and many unsuccessful starting
positions. The records in `results/variable_unit_lazy_chain_v2` contain phase
logs and the repaired normalization provenance.

A separate necessary filter uses a short repeated-label template to retain
only source positions admitting some local parse. Overlapping regex matches
capture strings of length 1--3 and use backreferences for repeated labels.
Only starting positions are retained: the full solver still explores every
width and does not adopt the regex engine's chosen captures as a key. The
initial template chooser violated its advertised global-shortest policy;
this affected selectivity, not the filter's necessary-condition proof. The
corrected integration passes the named counterexample, 930 independent
selector comparisons, 30,690 literal-oracle regex checks, all 180 whole-solver
tiny cases and all three random plants. Its random-plant node counts are
1,196, 4,771 and 1,346, so performance is mixed rather than uniformly better.
The isolated prototype, correction and audits are preserved separately.

The corrected template solver recovered both fixed 8,000-character windows.
Searching the full Finnish source then recovered all 49 used key entries,
eight complete plaintexts and their planted absolute spans at 163,491 nodes.
The English full-source comparison reached 200,000 nodes with no witness.
An independent root audit, without importing the solver, verifies every
returned key and complete literal span for the two window controls and the
Finnish whole-book control. These are synthetic plants, not Eye messages.
The exact positive outputs and phase logs are in
`results/variable_unit_template_fullsource_v1`; literal verification is in
`results/variable_unit_template_natural_independent_v1`.

The next isolated source version caches the same necessary unit-domain
predicate only when search considers a label/unit pair. Its 180 tiny controls
and three random plants passed, but the independent audit did not run and
no natural-corpus or Eye trial was performed. The first wrapper attempt had
a source-record field-name mismatch; its fresh corrected attempt is retained.
The user then requested the broad [research decision tree](../research-map.html),
which became the active deliverable. The prepared Eye source driver remains
unexecuted. Neither source-size calibration nor a map of exclusions meets
the nine-message completion objective.
