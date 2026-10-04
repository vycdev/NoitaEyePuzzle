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
