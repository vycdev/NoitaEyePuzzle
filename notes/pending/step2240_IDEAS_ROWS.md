# Step 2240 pending rows for the IDEAS ledger (lane 2 · gather, reading only)

Twelve untested ideas from `notes/gather/GATHER_2240.md`, the stringology of matching up to a bijective
renaming. Every one is a proposal about the eyes' 18 relabelled windows and 246 aligned pairs; none was run.
Each carries what it predicts about the published glyphs and a rough cost, per the gathering rules. The step
recorded 27 sources and 39 information items, which are not ideas and are not counted here; three further
candidates were marked already covered (the composed-map cycle test is EYE_FACTS fact 34, the p-border chain
is the same algebra as fact 490, and the abelian-square census is I2237-18).

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2240-1 | Complete parameterized-match enumeration: build the prev-encoding of the nine bodies with separators and use Baker's `O(n+occ)` maximal-match-over-threshold algorithm (or the `O(n log π)` scan plus maximal extension) to list every maximal relabelled repeat of length ≥ 20, then compare the list with the recorded 18 windows and 246 pairs. | If the panel is complete, the enumeration reproduces it up to endpoint trimming; an extra maximal pair of length 25–34 shows the panel is a selection, and a missing recorded offset falsifies a recorded pair. This is the first test that treats the panel as an output of a published algorithm rather than a curated list. | 3–4 h, no key, no plaintext |
| 2026-12-02 / Tier1 / I2240-2 | p-border and p-period profiles: compute every body's and every window's p-border array and p-period set, plus the reach of each prefix period. Test `p = 1` first, which is a running substitution `w[i+1] = f(w[i])` and is *not* excluded by the no-double fact; the published extension threshold `p(σ−1)+1` is 34 for `p = 1` and 67 for `p = 2` with `σ = 34` in the overlap. | A sporadic panel has no small p-period and a shortest one near half the window; a periodic or substitution-driven source shows small p-periods with long reach. Two small p-periods together in one body would force, through the optimal periodicity lemma, a single bijection applied at every step of the whole body. | 60–90 min, linear, no solver |
| 2026-12-02 / Tier1 / I2240-3 | The correct chance null for relabelled repeats: evaluate the Bell-number sum (the number of pv-strings of length `L` is the `L`-th Bell number) at `q = 83`, `L = 25..34`, and multiply by the alignment count, replacing the exact-match chance table behind I2228-1. | The p-match probability is dominated by the all-distinct case: `(83)_L/83^L` is about 2.5×10⁻³ at `L = 30`, so two random 30-windows p-match with probability about 6×10⁻⁶ against `83⁻³⁰ ≈ 3×10⁻⁵⁸`; the expected number of p-matching pairs is of order 10² at `L = 25`, 3 at `L = 30` and 0.07 at `L = 34`. The 18 windows will look far less causal at the short end, and the correct null is strongly length-dependent. | 2–3 h, derivation plus a small table |
| 2026-12-02 / Tier1 / I2240-4 | Order-preserving test under the declared base-5 digit order: check whether the 246 aligned pairs are order-preserving matches, i.e. whether every aligned map is increasing. | Order-preserving match implies parameterized match, so a clean miss is expected at `q ≫ m`; a hit would be a designed signature and would explain why a relabelling exists at all. Not a duplicate of EYE_FACTS fact 67, which tests digit translations rather than relative order. | 45–60 min |
| 2026-12-02 / Tier1 / I2240-5 | Independent p-square finder through the σ-mismatch reduction: encode each cell by the number of distinct letters since the last occurrence of its letter and run a k-mismatch square finder at `k ≤ 83`, which the ESA 2025 paper proves must find every p-square. | The two implementations must agree exactly on the p-square set; a disagreement localises an error in I2240-1 or in the reduction. It supplies no cipher claim either way. | 3–4 h |
| 2026-12-02 / Tier1 / I2240-6 | Parameterized distance on the rejected pairs: compute the Hamming distance under the best bijection for the endpoint-trimmed pairs the panel discarded. | A designed text gives a bimodal profile (0 or large); a noisy copy gives intermediate distances, which would say whether the trims were marginal or wholesale. | 3 h |
| 2026-12-02 / Tier1 / I2240-7 | Charge-count consistency check: for each of the 1,027 cells count the p-square classes that start there and occur nowhere else, against the published bound of at most `σ = 83`. | Every count must be ≤ 83; a violation means a recorded alignment is wrong. | 30 min |
| 2026-12-02 / Tier1 / I2240-8 | Bound relabelled repeats in a **no-adjacent-repeat** word: the published tightness family for the `σn` bound is a run-length blow-up (each letter repeated `k` times), so it does not show that a no-double word can be extremal. Derive the no-double maximum, or a family, and compare the panel against that maximum rather than against `σn`. | If the no-double maximum is still `Θ(σn)` — plausible, because all-distinct windows p-match freely — then fact 2 has no suppression power and the panel's causality rests entirely on the length-dependent null of I2240-3; if it is much smaller, the panel becomes more surprising. | 3–4 h, combinatorial construction |
| 2026-12-02 / Tier1 / I2240-9 | The ten signed offsets are relabelled-period claims: a pair with offset `d`, `|d| < L`, is the statement that the span it generates has parameterized period `|d|`. Compute each period's reach (the published object `reach_w(p) = max{r : p ∥ w[0..r]}`) and compare it with the span and with the window length. | If the recorded pairs are exactly maximal, each reach equals the span up to one cell; a shorter reach says a pair was carried past what the period supports, a longer reach says its endpoint was trimmed too early. Offsets of 1, 2, 3 and 5 are testable in minutes; |d| ≥ 25 are gapped repeats and are not period claims. | 45–60 min, linear, no solver |
| 2026-12-02 / Tier1 / I2240-10 | Re-decide maximality under the published rule rather than the flanking symbols: Baker's §6 shows a `0` in the common prefix can mean different things on the two sides, so the correct test also compares the next occurrences of two parameters inside the prefix. Re-run only that comparison on the 246 pairs. | Either the panel shrinks — some pairs are extendable under the correct rule, so the endpoint trim was convention-dependent — or it is unchanged, which makes the panel robust to the fine convention. | 1 h, needs only the stored windows |
| 2026-12-02 / Tier1 / I2240-11 | Prefix-closure certificate for the spans two aligned windows generate: parameterized border arrays are prefix-closed, so validity can be checked one symbol at a time up to the first failing cell. | A designed panel is valid across its aligned cells and fails at the first non-aligned one; a coincidence fails early and repeatedly, which is a shape a single p-value cannot express. | 30 min, linear |
| 2026-12-02 / Tier1 / I2240-12 | Calibrate the panel against the only published density of relabelled repeats: 6,620 maximal matches at threshold 150 and 537,928 at threshold 30 on 1.93 million symbols of C code, i.e. about 0.28 and 0.0034 pairs per symbol, against the recorded 246 pairs over 1,027 cells. | The eyes' density (about 0.24 per cell) is the same order as duplicated code at threshold 30, so at 25–34 glyphs the panel is dense by the standard of real text and the "18 windows" is partly a threshold artefact rather than only a designed signature. | 20 min, arithmetic on published numbers |

Summary for the ledger (two sentences):

Reading only, with nothing run and nothing measured on the published glyphs; the step read twenty-seven
documents on matching up to a bijective renaming and wrote down thirty-nine checkable facts and twelve
untested ideas. The literature supplies an exact normal form (each repeat encoded as the distance to its
previous occurrence, with a left-edge rule that matters for windows), a border chain whose proof composes the
relabelling bijections, and a published worst-case count of `σn` relabelled squares that is tight only for
words with long runs, but it supplies no random-string expectation at all; the single most useful new
observation is that the panel's ten signed offsets are relabelled-period claims of size 1 to 25, which makes
the periodicity theorems directly testable against the eighteen windows.


## Third sitting (same step, 2026-12-02 02:26–02:5x UTC): six further untested ideas

The step was resumed and read fourteen more bodies (the substring-consistent-equivalence framework,
its covers, order-preserving periods, Cartesian-tree matching, a parameterized position heap, SCER
dictionary costs, a two-sense palindrome paper, a random-word palindrome-richness paper, a repetitions
survey, jumbled indexes, Abelian periods and consecutive-permutation matching). Six ideas follow; the
earlier twelve above are unchanged and still untested. Counts for the whole step: 41 sources,
59 information items, 18 ideas (3 candidates marked already covered).

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2240-13 | **Difference and doubling closure of the panel's periods.** Published lemma: if `a` and `b` are overlap-based relabelled periods of a span with `a + b < n`, then `b + a` is a period, and `b − a` is a period of the shorter prefix; multiples `qp` are periods while they fit. Several recorded offsets (+1, +2, +3, +5, +9, +10, +12, −1, −2) sit on overlapping pairs, so their differences and doubles must reappear as periods. | A designed panel reproduces its own differences as recorded or as short unrecorded periods; a curated coincidence mostly does not. Uses only the stored windows and offsets — no enumeration, no key. | 30–45 min |
| 2026-12-02 / Tier1 / I2240-14 | **Minimum-length relabelled-cover test of each body.** Run Breslauer's shortest-cover algorithm unchanged on each body's parameterized border array (published: cover arrays cost the border array plus `O(n)`), with a declared minimum cover length, and read the unique primitive cover length of every prefix. | If a body is quasiperiodic under relabelling, its shortest cover is unique and its length should land on a recorded window length or a small multiple; an independent selection puts covers elsewhere. The minimum-length declaration is required because single glyphs p-match freely. | 1–2 h, `O(n log|Π|)` |
| 2026-12-02 / Tier1 / I2240-15 | **The ten offsets as a shift set.** With the shifted (general) period definition — a period is a pair `(p, s)` where the repeat starts at shift `s` — enumerate each body's shifted periods with the published `O(n log n)` method and ask whether the eyes' ten signed offsets are the shift set of one or two periods `p ≈ 1..40`. | A copied-window panel scatters its offsets over many `p`; a shape-periodic source clusters them as shifts of a few `p`. This is the only idea that tests the shift structure, which the record has never used and which the literature insists on. | 2 h |
| 2026-12-02 / Tier1 / I2240-16 | **Block-based periodicity of the bodies.** For each `p` up to half a body, test whether consecutive length-`p` blocks p-match the first block (and the tail the last `r` cells) — the block notion, which is *not* implied by, and does not imply, the overlapping one. | The recorded shared openings with forks at 2, 5, 9, 20, 24 are consistent with block size 1–2 and no larger `p`; a clean negative closes the family cheaply. | 30 min, linear |
| 2026-12-02 / Tier1 / I2240-17 | **Two-sense palindrome census.** Count relabelled palindromes in both published senses — each 25–34-cell window against its own reversal (rev), and every maximal symmetry-based centre of the nine bodies (sym) — with the published linear-time extension and its `O(1)` per-centre test. | Exact palindromes are rare at 25–34 cells but relabelled ones are not, so the sym census will be dense and uninformative while a rev palindrome of length ≥ 25 would be a designed signature. Expected outcome: zero rev, flat sym. | 1 h, linear |
| 2026-12-02 / Tier1 / I2240-18 | **Null for relabelled repeats from the published random-word template.** For each length `L`, take `P(L) = Σ_patterns (Pr[pattern])²` (dominated for `L ≪ 83` by `((83)_L/83^L)²`) and multiply by the number of aligned pairs per offset, following the published linearity-of-expectation and border-polynomial method that gives `Θ(√n)` repeats in a random word. | The decay is in `L²`, so expected chance p-matches fall from order `10²` at `L = 25` to below one near `L = 34` — the panel's own length range, i.e. the windows sit where chance matches are becoming rare, not impossible. The derivation must also predict an offset distribution, since the eyes have ten distinct offsets and a chance model favours none. | 3–4 h, derivation and a small table |

Summary for the ledger (supersedes the two sentences above; two sentences, plain English):

Reading only, with nothing run and nothing measured on the published glyphs; the step read forty-one
documents on matching up to a bijective renaming and wrote down fifty-nine checkable facts and eighteen
untested ideas. The literature gives an exact normal form, a border and cover theory that transfers
only because relabelled equality is substring-consistent, a period notion that splits in two (consecutive
blocks keep the classical periodicity lemma, overlapping copies lose it, yet their lengths still add and
subtract), and a published random-word template whose `Θ(√n)` count nobody has yet adapted to
relabelling — which is why the honest null for the eyes is still to be derived rather than looked up.

## Fourth sitting (same step, 2026-12-02 02:46–03:0x UTC): eight further untested ideas

The step was resumed a third time and read thirteen more bodies: the Fredriksson–Mozgovoy average-case
paper, the Hazay–Lewenstein–Sokol approximate and two-dimensional paper, order-preserving squares,
order-preserving matching with `k` mismatches, a partition variant, binary parameterized suffix arrays,
a parameterized gapped-dictionary paper, the combinatorics of the interrupted period, and four Prague
Stringology Conference papers (jumbled search, Abelian periods, Abelian covers and runs, average runs
and squares in necklaces). Eight ideas follow; all earlier ones are unchanged and still untested.
Counts for the whole step: 54 sources, 75 information items, 26 ideas (3 candidates marked already
covered).

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2240-19 | **Mismatch-pair witnesses on the rejected pairs.** The published mismatch-pair predicate (two positions that agree on one side and disagree on the other) gives a linear-time lower bound on the parameterized distance of two equal-length strings; run it on the candidate pairs the panel discarded and read the maximal disjoint collection size. | A designed panel shows a clean gap — recorded pairs have zero mismatch pairs, near-misses a handful, unrelated pairs many; a curated coincidence shows a continuum. Cheaper than I2240-6 and a refutation certificate rather than a distance. | 1–2 h, no solver |
| 2026-12-02 / Tier1 / I2240-20 | **Partitioned relabelled match at the forks.** Define the p-analogue of the published partitioned order-isomorphism (a cut `t` with both halves matching) and ask, for each recorded pair, which cuts are admissible. | The recorded openings fork at 2, 5, 9, 20, 24; if the panel is partition-structured those are the admissible cuts and few others are, whereas a naked p-match admits every `t` and makes the criterion vacuous. | 30–45 min, `O(L²)` per pair |
| 2026-12-02 / Tier1 / I2240-21 | **Triangulate the null.** Put three published baselines side by side at `q = 83`, `L = 25..34`: the exact-square average `(n−1)/σ` from the necklace formula, the Bell-number p-match sum of I2240-18, and the jumbled hitting probability `ζ ≈ σ^σ/(2πm)^{(σ−1)/2}`. | The three disagree by orders of magnitude, so "18 windows are surprising" is model-relative: exact repeats at 1,027 cells expect about 12 squares, relabelled pairs order 100 at `L = 25` and under 1 at `L = 34`, and abelian coincidences are impossible. Extends I2240-18 (one template) rather than duplicating it. | 2–3 h, derivation and a table |
| 2026-12-02 / Tier1 / I2240-22 | **Binary projection filter.** Project each cell to two classes by a declared threshold on its digit and use the published linear binary pSA/pLCP; a projected p-match is necessary for a full one. | At 25–34 cells almost every binary projection collides with almost every other, so the filter passes nearly everything and discriminates nothing — a negative about the tool, not about the corpus. | 45 min, linear |
| 2026-12-02 / Tier1 / I2240-23 | **Abelian emptiness by Parikh gcd.** Every Abelian period is `p = d·n/g` with `g` the gcd of the letter counts, so `g = 1` admits no non-trivial Abelian period; compute `g` for each window and body. | Near-injective windows have `g = 1`, which would close the abelian comparison in one line instead of a census. | 15 min |
| 2026-12-02 / Tier1 / I2240-24 | **Bounded-removal order test.** Under the declared base-5 order compute the smallest `k ≤ 4` of aligned removals that makes each recorded pair order-isomorphic (the published `k`-isomorphism), extending I2240-4 from `k = 0`. | A designed pair matches at `k = 0` or needs a large `k`; a noisy copy needs a small non-zero `k`, and the cost `k log log k` makes `k ≤ 4` nearly free. | 45–60 min |
| 2026-12-02 / Tier1 / I2240-25 | **Static-anchor sensitivity.** Rerun the maximal-match enumeration twice, with no symbol declared constant and with the leading glyph declared a constant, and compare the panels. | The published sublinear average analysis needs a fraction of constant symbols; if the two panels differ, the record's "18 windows" is partly a statement about a convention, and the no-constant run is the one that matches the eyes. | 2–3 h, reuses I2240-1's code |
| 2026-12-02 / Tier1 / I2240-26 | **One-gap relabelled matching for the large offsets.** Treat each pair with offset `|d| ≥ 25` as a published one-gap pattern whose two parts must p-match, and record the narrowest admissible gap window; the cost is linear in its width. | A designed colinear copy needs a narrow window; coincidental pairs need wide ones. The source is ambiguous about whether one bijection spans the gap or two, and that choice is itself a testable prediction. | 2 h |

Summary for the ledger (supersedes the two sentences above; two sentences, plain English):

Reading only, with nothing run and nothing measured on the published glyphs; the step read fifty-four
documents on matching up to a bijective renaming and wrote down seventy-five checkable facts and
twenty-six untested ideas. The cost side is now settled — the best practical matchers get their speed
from a share of non-renaming symbols, almost-right comparison is a bipartite matching, and a gapped
pair costs linear in its gap — but the counting side is not: relabelled repeats have a tight `σn` worst
case and their neighbours have exact random averages, yet no published formula gives the expected
number of relabelled repeats in a random word, so the honest null for the eighteen windows still has
to be derived rather than looked up.

### Fifth sitting (2026-12-02 03:08 UTC onward): the periodicity abstract and the random-word template

Two more documents were read as bodies-versus-abstracts: the Apostolico–Giancarlo periodicity abstract
(S2240-55, both full texts refused again) and the random-word borders/periods abstract (S2240-56).
Five information items follow (F2240-76..80) and three ideas (I2240-27..29); two of the earlier counts
move: the step now holds 56 sources, 80 information items and 29 ideas, of which four candidates are
marked already covered in whole or part.

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2240-27 | **Commutativity precondition for chaining two overlaps.** For each pair of recorded alignments that share a span, recover the two induced bijections from the aligned cells and test whether they commute; the parameterized Weak Periodicity Lemma is published only under that premise. | If the panel is one substituted source its overlapping maps commute; otherwise at least one label fails. **Partly already covered:** EYE_FACTS fact 34 settles noncommutation for the maximal survivor sets by another certificate, so the residue is only the overlapping-pair version, which no recorded step computes. | 45–60 min on stored windows, no solver |
| 2026-12-02 / Tier1 / I2240-28 | **Period-set fingerprint above three letters.** Compute each window's full relabelled period set and ask whether any binary string of that length could realise it; the published result says a three-or-more-letter parameterized string need not. Use the yes/no as a feature. | A random 83-label window has almost no such periods, so a tame, binary-realizable set would be a designed signature and a wild set is the null. Never needs a key. | 1 h, `O(L²)` per 25–34-cell window |
| 2026-12-02 / Tier1 / I2240-29 | **Derive the missing expected count.** Move the published exact random-word border derivation to the relabelling case by replacing the exact-match probability with the Bell-number relabelling probability, and report a first-moment estimate of relabelled borders per window of 25–34 cells. | Exact matching expects of order `1/σ` borders; the relabelled template must expect far more, and the size of the gap is the quantitative form of "relabelled repeats are cheap". Extends I2240-18/21 by supplying the period statistic rather than a pair count. | 3 h, derivation and a small table, no corpus count |

Two-sentence summary for this sitting, to sit under the earlier one: the paper behind every
"parameterized periodicity lemma" turns out to say that the lemma needs the two inducing renamings to
commute, that no Fine–Wilf analogue survives even then, and that at three or more letters the period
set of a relabelled string need not match any binary string's — which, read beside the record's
noncommuting survivors, limits the chaining ideas rather than licensing them. The random-word border
literature gives the exact-matching template and confirms, now by a directed search, that no published
expected count exists for relabelled repeats, so the null for the eighteen windows must still be
derived.

Addendum to the fifth sitting (same sitting, two more bodies): the Holub–Shallit random-word paper
(S2240-56) and an Osterkamp–Köppl slide deck on the extended parameterized BWT (S2240-57) add
F2240-81..82 and I2240-30. Counts at the end of that sitting (superseded by the sixth-sitting block
below): 57 sources, 82 information items, 30 ideas, of which four candidates are marked already
covered in whole or in part.

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2240-30 | **Rotation-normalised window comparison.** Re-encode each of the 18 windows with the rotation-commuting Hashimoto encoding and compare windows up to rotation as well as renaming; the ordinary `prev` encoding cannot see rotation at all. | If a copy was taken with a rotated start, some recorded pairs will match at a shifted start the prev-only comparison missed; otherwise the rotation-invariant panel equals the recorded one. | 40 min, `O(L)` per window on stored windows |

### Sixth sitting (2026-12-02 03:14:54–03:31 UTC): two further untested ideas

The step was resumed a fourth time and read four more documents, all new to it: a linear-size index
for relabelled strings (read as a body), the primary paper of the permuted/multi-track relation (read
as a body), and two papers opened only to confirm that their sense of "parameterized" is the
fixed-parameter one, not renaming (abstract and abstract-plus-introduction). Two ideas follow; every
earlier idea is unchanged and still untested. Final counts for the whole step: **61 sources,
87 information items, 32 ideas**, of which four candidates are marked already covered in whole or in
part.

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| 2026-12-02 / Tier1 / I2240-31 | **Repetitiveness of the nine bodies, measured by a linear-size relabelled index.** Build the published linear-size relabelled index of each body and read two numbers: the count of added nodes of the type the structure introduces, and the size of its re-encoding (a subsequence of the body's distance encoding). The published finding is that both collapse toward zero exactly when a text is repetitive up to renaming and stay near the text length for random text. | If the 18 windows are a *selected* panel inside otherwise ordinary text, the added-node count stays near the body length and the index is larger than the classic parameterized suffix tree, i.e. the corpus carries no relabelled repetition beyond the recorded panel. If the bodies are repetitive far beyond the panel, the count drops sharply and the recorded windows are the visible tip of a dense structure; a per-body spread would say the nine messages are heterogeneous. Gives a number, not a verdict. | 2–3 h, linear, no key |
| 2026-12-02 / Tier1 / I2240-32 | **Track-permutation reading of the nine bodies under a declared layout.** Treat the nine bodies as the nine tracks of one multi-track string and, at each recorded alignment, compare the two 9×L blocks with the published criterion (two multi-tracks permuted-match iff their track-sorted forms are equal). Report how many recorded pairs are track-permutations and, if any, the permutation. | A lexicographic sort equality of nine 25–34-glyph rows is extremely strong, so a designed columnar construction satisfies it at the aligned offsets and almost nowhere else, while a coincidence satisfies it essentially never — a bimodal, cheap statistic. The degenerate whole-body case must be declared away (nine rows are always a permutation of themselves), and the layout is an assumption, not a reading. | 45–60 min on stored windows |

Summary for the ledger (supersedes the two sentences above; two sentences, plain English):

Reading only, with nothing run and nothing measured on the published glyphs; the step read sixty-one
documents on matching up to a bijective renaming and wrote down eighty-seven checkable facts and
thirty-two untested ideas. The sixth sitting closed the last two citation-only corners — the
linear-size relabelled index turns out to be smaller than the classic one only on repetitive text, so
its size is a published measure of how repetitive a corpus is up to renaming, and the same paper
states the window rule as an identity (the re-encoding of an encoded factor is exactly the encoding of
that factor) — while the permuted/multi-track relation turned out to permute coordinates rather than
labels and therefore needs a declared nine-track layout before it can say anything about the eyes.
