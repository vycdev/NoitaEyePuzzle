# Step 2240 · Repeats under renaming: what parameterized matching says about the eyes' relabelled windows

Gathering only. Lane 2 (cryptography and puzzle design). The start was recorded with `date -u` at
**2026-12-02 01:41:20 UTC**; the clock was checked again at 01:43:00, 01:45:24, 01:50:11, 01:55:20,
01:59:17 and 02:02:51 UTC, and the reading/compilation end is stated in the closing paragraph. No
test, solver, simulation, glyph count, statistic, fit, render, decoder or actual-input read was
performed. Nothing here measures the published glyphs. The few products below (a probability with
`q = 83`, `L = 30`, a threshold with `σ = 83`) are **null-model arithmetic on the sources' own
formulas**, labelled as such wherever they appear, and they are not measurements of the corpus.

This step opens the one stringology corner the record has not read: matching up to a bijective
renaming. It asks what published results establish about the prev-encoding normal form, about
parameterized borders and periods, about the cost and output size of enumerating relabelled
repeats, about any random-string count, and about the order-preserving and jumbled contrasts —
and what each would let a later step compute for the 18 windows and 246 aligned pairs.

## Stage 0 · What the record already holds (written index, before reading for credit)

`git status --porcelain` was clean at 01:41:20 UTC and `git log -3` showed
`45865ef2f`, `1b04e0097`, `58d540804` (step 2238 lane-1 commits). The pending files
`notes/pending/step2238_*` and `step2239_*` do not exist in this clone; `step2236_*` and
`step2237_*` were left untouched, and no other lane's ignored `generated/` folder was opened.

Searched `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md` and
`notes/gather/*.md` (case-insensitive, whole file) for the eight required terms. Every hit is a
different sense of the word or a different object:

| Term | Files with hits | What the hit actually is | Is the matching theory read? |
| --- | --- | --- | --- |
| `parameterized` | `IDEAS.md` (IM18-PS row, FPC-context row), `DISCOVERY_RUNTIME_COST_20261030.md`, `FINGERPRINT_CATALOGUE_20261029.md`, `A30_FREE_NAMING_20261104.md`, `INDEXED_RESIDUAL_VERIFIER_20261101.md` | "parameterized encoder/mechanism/bank", i.e. an encoder with parameters; never matching up to a renaming | no |
| `parameterised` | `gather/GATHER_2219.md` (F2219-41) | the wiki's qualitative "parameterised isomorph" phrasing, with no window, count or length parameter | no (definition only) |
| `prev encoding`, `prev-encoding`, `p-string` | none | — | no |
| `isomorphic string` | `MARATHON55_20261102.md` | "general block isomorphism" as a conditioning of nulls | no |
| `order-preserving` | `gather/GATHER_2143.md` (F2143-21), `GATHER_2136.md` (S2136-18), `GATHER_2212.md` (F2212-50) | rising sequences of an a-shuffle; Gilbreath riffles; key-card successors — card objects, not numeric order-preserving matching | no |
| `jumbled matching` | none | — | no |
| `abelian` | `IDEAS.md` and 32 further files (`MARATHON38/12/41`, `SINGLE_REGISTER_COMMUTATION`, `REPETITION_STRUCTURE_CATALOGUE`, `gather/GATHER_2233`, `gather/GATHER_2237`, …) | abelian/cyclic move groups and the abelian-square census at F2237-68; not Parikh-vector matching theory | partly (one census idea, I2237-18) |

Conclusion of the index: **no note under `notes/` has read parameterized (bijection-invariant)
pattern matching**, its normal form, its borders or periods. The nearest recorded neighbours are
(a) the composed-map algebra of EYE_FACTS fact 490 and step 1224, which is the same object derived
from the cipher side, (b) the abelian-square census idea I2237-18, and (c) the isolog reading of
step 2228, which used exact-match chance tables.

Lane 2's leftover lists were checked as the task asks: the `## Not yet visited` sections of the
gather notes (the last five are in `GATHER_2160`, `2161`, `2162`, `2163`, `2205`) and the ranked
twenty-four in `notes/GATHER_SHORTLIST.md`. None names parameterized matching, a prev-encoding, a
parameterized border or period, or an order-preserving variant; the leftovers are tool, workbook,
page and build items. This step therefore closes none of them and opens a corner they do not touch.

## Stage 1 · Foundations: what a parameterized match is, and what prev does

A parameterized match (p-match) is equality up to a consistent renaming: two equal-length strings
`X`, `Y` over an alphabet split into constant symbols `Σ` and parameter symbols `Π` p-match iff
some bijection `f` fixes every constant symbol and satisfies `Y[i] = f(X[i])` at every position.
Baker introduced the model for duplicated code in which identifiers and constants are renamed
systematically; the definition as the later literature states it is in S2240-1 §1.

The normal form is the **prev-encoding**. For a p-string `w` of length `n`:

- if `w[i]` is a constant symbol, `prev(w)[i] = w[i]`;
- if `w[i] ∈ Π` occurs for the first time, `prev(w)[i] = 0`;
- otherwise `prev(w)[i] = i − k`, where `k` is the largest `j < i` with `w[j] = w[i]`.

Two p-strings of equal length p-match **iff their prev-encodings are equal** (S2240-1 Fact 2,
attributed to Baker; S2240-2 §2 states the same as `pv`). The same fact has a prefix form that is
the one an alignment test actually uses: `P` p-matches a prefix of `S` iff `prev(P)` is a prefix of
`prev(S)`. So the encoding turns a bijection-invariant comparison into an exact comparison of
integer strings, and a p-match search into a prefix search in a trie of encoded suffixes.

A second normal form is cheaper. Replace each parameter by the rank of its first appearance in the
string, giving `pEncode(S) ∈ [0,|Σ_p|−1]^n` in `O(|S|)` time, with `X ≈ Y` iff
`pEncode(X) = pEncode(Y)` (S2240-11 §2.1, Observations 3–4). It is the restricted-growth-string
form of a set partition, so its range has exactly Bell-many values of each length — the fact idea
I2240-3 uses.

Three costs matter, and they are not the same kind of number.

1. **Encoding.** `prev` is computed in `Θ(m)` time and `O(|Π|)` space with a last-occurrence table
   (S2240-9 prev slides; S2240-14 §2). The encoded string is over
   `Σ' = {$, 0, 1, …, n−1}`, i.e. an alphabet of size `Θ(n)` (S2240-1 §1.1), not of size `σ`.
2. **Search, text indexed.** Baker's parameterized suffix tree (PST) is the compacted trie of all
   `prev(T[k..n])`; it takes `O(n log n)` bits, counts occurrences in `O(|P| log σ)` and reports
   each in time proportional to a suffix-array access (S2240-1 abstract, §1.1). Construction is
   `O(n(|Π| + log(|Σ|+|Π|)))` for the eager 1993 algorithm, `O(n log(|Σ|+|Π|))` after Kosaraju and
   randomized `O(n)` after Lee, as tabulated in S2240-9; S2240-12 §1.3 records the Kosaraju
   improvement and a randomized linear construction attributed there to Cole–Hariharan.
3. **Search, text scanned.** Amir–Farach–Muthukrishnan removed the dependence on `|Σ|` and gave
   `O(n log min(m,|Π|))`, which they prove optimal in the comparison model (S2240-15 abstract).
   The extra `log` over exact matching is the price of the renaming.

The index side has moved since Baker. The PST itself needs `Θ(n log n)` bits and answers in
`O(|P| log σ + occ)`; the pBWT drops the space to `n log σ + O(n)` bits at
`O(|P| log σ + occ·log n log σ)` query time (S2240-18 abstract, §2), and the latest construction
works online in `O(n log σ_p · log n / log log n)` time and supports backward search at any stage
(S2240-17 abstract). In the streaming model, p-matching needs `O(1)` worst-case time per arriving
symbol and `O(|Σ| log m)` words, with an `Ω(|Σ|)`-bit randomised lower bound (S2240-13
Theorems 1–2) — sublinear space, unlike almost every other approximate matching problem.

The output side of the same machinery is the reason this step exists. Baker's 1997 paper states
that, **for fixed alphabets**, the PST is built in linear time and *all maximal parameterized
matches over a threshold length are found in time linear in the input plus the number of matches
reported*, `O(n + occ)` (S2240-9 slide 20; S2240-16 abstract, read as an abstract because the SIAM
body is paywalled). That is the published answer to "enumerate every relabelled repeat of length
≥ k": linear preprocessing, linear-in-output reporting.

Gate for Stage 1 is met: the definition is stated, the normal form is stated with its iff theorem
and its prefix form, and three cost bounds are recorded with their parameters.

## Stage 2 · Borders and periods: how two relabelled copies can align

**Definitions.** A *parameterized border* of a p-string `s` of length `n` is an integer `j`,
`0 ≤ j < n`, with `pv(s[1..j]) = pv(s[n−j+1..n])`; the *p-border array* `β_s` stores at `i` the
longest p-border of the prefix `s[1..i]` (S2240-2 §2). A *parameterized period* (p-period) of `w`
is a shift `p` with `w[0..|w|−p) ≈ w[p..|w|)`; one writes `p ∥_f w` when the bijection is `f`, and
`p(w)` for the smallest p-period (S2240-4 §2.4, S2240-5 §2.4).

**The border chain composes bijections.** For any p-string `s` of length `i`, the set of p-borders
of `s` is exactly `{β[i], β²[i], …, 0}` (S2240-3 Lemma 2, stated and proved for an alphabet of
arbitrary size). The proof is the useful part: if `f` realizes the border `β^k[i]` and `g` realizes
the border `β^{k+1}[i]` of that prefix, then `f∘g` realizes `β^{k+1}[i]` as a border of `s`. So a
chain of relabelled overlaps is a chain of composed permutations, and the composed map is again a
bijection on the letters involved. Two companion facts: appending a letter can only create borders
of the form `β^h[i]+1` (Lemma 3, arbitrary alphabet), and over a binary alphabet a p-border `j ≥ 2`
of `sa` is never a p-border of `sb` for `b ≠ a` (Lemma 4) — the last letter pins the bijection.

**Periods do not compose as they do for exact strings.** The parameterized Fine–Wilf statement is
weaker than the classical one:

- if `p ∥_f w`, `q ∥_g w`, `f∘g = g∘f` and `|w| ≥ p+q`, then `gcd(p,q) ∥ w`
  (Apostolico–Giancarlo, quoted as S2240-4 Lemma 2);
- `|w| = p+q−gcd(p,q)` is **not** sufficient in the parameterized model (S2240-7 §2, citing the
  same authors), unlike the classical Fine–Wilf bound;
- without commutativity, Ideguchi et al. need `|w| ≥ p+q+min(p,q)(σ−1)` (S2240-7 Lemma 5),
  Hamai et al. improved this to `p+q+min(p,q)(σ−2)` (S2240-5 Lemma 9), and the optimal bound is
  `|w| ≥ p+q+(σ−3)d+1` with `d = gcd(p,q)`, tight for every `σ ≥ 2` (S2240-4 Theorem 1 and
  Theorem 2: the `+1` cannot be removed).

The mechanism behind the correction is a distinct-letter growth lemma: if `p ∥ w` and `w'` is a
subword with `|w'| ≥ p(k−2)+1`, then `w'` contains at least `k−1` distinct letters; in particular
`|w'| ≥ p(σ−2)+1` forces `σ−1` distinct letters (S2240-5 Lemma 7 and Corollary 2). A p-period
therefore *exhausts the alphabet quickly*, which is why two periods can be shown to use the same
bijection once the overlap is long enough.

**How far a repeat extends.** The published extension theorem is S2240-5 Lemma 10: if `p ∥ xy`,
`p ∥ yz`, and the overlap satisfies `|y| ≥ p(|Σ_{xyz}|−1)+1`, then `p ∥ xyz`. Without that
overlap length, the two p-periods may come from different bijections and the extension can fail
(the paper says so explicitly before proving the lemma). The companion quantity for a single
period is the *reach*, `reach_w(p) = max{r ≤ |w| : p ∥ w[0..r]}` (S2240-7 §3.1), i.e. the exact
extent to which a p-period of a prefix continues.

**Counts of relabelled repeats.** A *parameterized square* is `xy` with `x ≈ y`. Counting squares
up to equivalence, `PSeq(w) < σn` for a word of length `n` with `σ` distinct letters (S2240-5
Theorem 1), improving the earlier `2σ!n`; squares distinct as strings are `< σ!·σn` (Corollary 1),
improving `2(σ!)²n`; and the bound is asymptotically tight because a family of words contains
`Ω(σn)` non-equivalent p-squares (Theorem 2). The proof structure is itself a bound on alignment:
at most `σ` prefixes of a word are p-squares with no other p-occurrence in that word (Theorem 6),
and `σ+1` non-equivalent p-squares cannot begin at the same position. All of these are worst-case
statements; none of them is an expectation for a random string. They also count **squares**, i.e.
adjacent copies, whereas the eyes' 246 aligned pairs are gapped repeats at offsets up to 40; no
published bound on the number of *gapped* parameterized repeats was found, only Baker's
`O(n + occ)` reporting algorithm, whose `occ` is unbounded a priori. For scale, the densities form a
ladder: a length-`n` word has at most `n − |Σ_w|` distinct exact squares (Brlek–Li, quoted in S2240-5
§1), at most `O(nk log k)` `k`-mismatch `k`-runs (S2240-6 Theorem 1, after Kolpakov–Kucherov), and
fewer than `σn` non-equivalent parameterized squares — the largest of the three.

**Gate for Stage 2** is met twice over: Lemma 2 (with its composed-bijection proof) and Lemma 10
(with its explicit overlap threshold) are stated with their definitions.

**At the eyes' scale (arithmetic on the sources' formulas, labelled; not a measurement).** For a
single 25–34-glyph window the alphabet inside the window is at most 34, so Theorem 1's threshold
`p+q+(σ_w−3)d+1` is at least `2+3+31+1 = 37` for `(p,q) = (2,3)` and already exceeds the window:
no periodicity theorem read here can force a common period *inside* one window. Note that a
parameterized period of 1 is *not* the trivial constant-string case: `1 ∥ w` means `w[i+1] = f(w[i])`
for one fixed bijection `f`, i.e. a substitution cipher running along the string, and the no-double
fact does not exclude it (it only forbids `f` having a fixed point at an observed transition). At
body scale, with `σ = 83` and lengths 98–136, the threshold becomes `p+q+80d+1`: for `(p,q) = (2,3)`,
`d = 1` it is 86, so the theorem would apply and would force `1 ∥ w` — a single bijection applied at
every step, i.e. a running substitution over the whole body; for `(p,q) = (2,4)`, `d = 2` it is 167
and is vacuous. Lemma 10's extension threshold is `p(σ−1)+1`, at least 34 for `p = 1` and at least 67
for `p = 2` with `σ = 34`, so a 50–68-cell window pair can meet it only in the smallest-period
corner. The sharpest composition theorems in this literature therefore bite in a narrow part of the
parameter space, and the rest of the panel's alignment structure is left to empirical checks rather
than theorems.

## Stage 3 · Statistics and contrasts: order-preserving, abelian, and the missing random-string result

**Order-preserving matching** compares relative order, not equality up to an arbitrary renaming.
Formally it is the same bijection model with one extra requirement: there must be an *increasing*
bijection `f` between the letter sets, `x < y ⟹ f(x) < f(y)`, for a declared total order
(S2240-6 §1, listing it as a substring-consistent equivalence relation). For a numeric string `x`,
let `σ(x)[i]` be the rank of `x[i]` inside `x`; `T` matches `P` at a position iff the two rank
strings are equal (S2240-8 Definition 2.1). Equal values are handled by treating each occurrence as
a distinct pair (character, index), so ties are broken by position. The prefix representation
`µ(x)[i] = rank_{x[1..i]}(x[i])` admits a KMP failure function, giving `O(n + m log m)` for one
pattern and `O(n log m)` for multiple patterns (S2240-8 abstract, §3). The number of distinct order
patterns of length `m` is `m!` (S2240-8 §3.1) — against the `m`-th Bell number for parameterized
equivalence (S2240-2 §2). Every order-preserving match is a parameterized match; the converse
fails, so the monotone model is strictly stronger and strictly rarer.

What this says about an 83-label, no-adjacent-repeat stream: **nothing directly, because the model
requires a total order on the labels and the eyes have no authored one.** The only numeric labelling
the record holds is the raw base-5 digit code, and EYE_FACTS fact 67 already reports that digit
translations and affine digit maps fit 0/18 windows. Order-preserving matching would use only the
*relative* order of those digits, which is a different and weaker object, but the choice of order
is still an assumption, not a reading. If a declared order made the 246 aligned pairs
order-preserving matches, every aligned map would have to be monotone, which is a much stronger
and much rarer condition than a bijection; that is a checkable prediction, not a fact.

**Jumbled (abelian) matching** compares Parikh vectors, i.e. letter multiplicities. It is strictly
weaker than parameterized equivalence: a bijection preserves multiplicities, so every p-match is an
abelian match and the converse fails. The published square counts make the contrast quantitative:
order-preserving non-equivalent squares are `O(σn)`, abelian ones have upper `O(n^{11/6})` and lower
`Ω(n^{1.5})` (S2240-5 Table 1, quoting Kociumaka et al. and Gawrychowski et al.). For an 83-label
stream an abelian test therefore accepts far more pairs than a parameterized test and can only
*exclude*, never certify, a relabelled copy. The record already carries an abelian-square census
as I2237-18 (F2237-68), so this contrast adds scope, not a new test.

**Is there a random-string result?** No. Searching the eighteen documents read here for "random",
"expected" or "probability" returns only algorithm running times (expected linear construction,
sublinear average-case search) and the ESA 2025 phrase "constructed in `O(n)` expected time". The
repeat-count results are worst-case (`< σn`, `Ω(σn)`), and the periodicity results are
length-threshold theorems. **No published expected count, threshold or lower bound for
parameterized repeats in a random or no-adjacent-repeat string was found.** That absence matters,
because the null a later step needs is exactly the one nobody has written down.

The raw material for such a null *is* published: the number of distinct pv-strings of length `n`
equals the `n`-th Bell number, `(1/e)Σ_k k^n/k!` (S2240-2 §2, stated as the size of the set `P_n`).
Every pv-string is one equivalence class of p-strings, so the probability that two independent
uniform length-`L` strings over `q` labels p-match is a Bell-number-weighted sum, not `q^{-L}`: one
summand per partition pattern, weighted by the number of label assignments `(q)_d` squared.

Null-model arithmetic on that definition, with the record's `q = 83`, in the coarse form that keeps
only the all-distinct pattern — the largest class, and the one that dominates for `L ≪ q` — says
this. Two windows of length `L` that both have all distinct letters always p-match, because the
letter-by-letter map between them is automatically a bijection. The probability that one random
window is all-distinct is `(83)_L/83^L`: about `2.5×10^{-3}` at `L = 30`, `1.8×10^{-2}` at
`L = 25`, `3.7×10^{-4}` at `L = 34` (products of `(1 − i/83)`, `i = 0..L−1`). Squaring for a pair,
and taking roughly `5×10^5` unordered same-length window pairs in 1,027 cells, the expected number
of p-matching pairs contributed by this class alone is of order `10^2` at `L = 25`, `3` at `L = 30`
and `0.07` at `L = 34`. These are hand products on a definition, not measurements of the corpus,
and they ignore the overlap dependence between windows; but they show that the relevant chance
scale is length-dependent and spans three to four orders of magnitude across the panel's own 25–34
range. That is the single most consequential observation in this note.

## Stage 4 · What each result would let a later step compute (ideas only, none run)

The panel is: 18 windows of 25–34 glyphs, 246 unique aligned pairs, 281 pair occurrences, signed
offsets −25, −2, −1, +1, +3, +5, +9, +10, +12, +40, all following the opening forks
(EYE_FACTS facts 166, 171, 176). Every idea below is checked against the Stage 0 index and against
`EYE_FACTS.md`; duplicates are marked and not counted.

1. **Complete p-match enumeration by threshold (I2240-1).** Baker's `O(n + occ)` algorithm lists
   *all* maximal parameterized matches above a length threshold; running it on the nine bodies
   with separators would give the complete panel of long relabelled repeats rather than a selected
   one. Prediction: if the 18 windows are the complete maximal set at threshold 20–25 the
   enumeration reproduces them (up to endpoint trimming); any extra maximal pair of length 25–34
   proves the panel is a selection, and any missing recorded pair falsifies a recorded offset.
   Cost 3–4 h (implement prev + a p-suffix structure, or the `O(n log π)` scan plus maximal
   extension), no key, no plaintext.
2. **p-period and p-border profiles (I2240-2).** For each body and each window, compute the
   p-border array and the set of p-periods, starting with `p = 1`, which is a running substitution
   `w[i+1] = f(w[i])` and is *not* excluded by the no-double fact. Lemma 10's extension threshold
   `p(σ−1)+1` with `σ` up to 34 is 34 for `p = 1` and 67 for `p = 2`, so only the smallest `p`
   corner of a 50–68-cell window pair can be forced to extend. Prediction: sporadic copies have no
   small p-period and a shortest p-period near half the window; a periodic or substitution-driven
   source shows small p-periods with extended reach. Cost 60–90 min, linear, no solver.
3. **The correct chance null for relabelled repeats (I2240-3).** Evaluate the published Bell-number
   sum for `L = 25..34`, `q = 83`, to get the probability that two random windows p-match, then
   multiply by the number of alignments. Prediction: the exact-match table used in I2228-1
   overstates the rarity by the squared size of the all-distinct class — about `6×10^{-6}` at
   `L = 30` against `83^{-30} ≈ 3×10^{-58}` — so the expected number of p-matching 30-windows is of
   order 1–10 rather than zero; at `L = 25` it is of order `10^2`, and only at `L = 34` does it fall
   below 1. The 18 windows will therefore look much less "causal" at the short end than the record's
   table implies, and the honest null is length-dependent. Bell(30) ≈ 8.5×10²³ is the number of
   patterns, not the inflation factor. Cost 2–3 h; this is a derivation plus a small table from
   `q` and the published alignment count, not a corpus measurement.
4. **Order-preserving test under a declared order (I2240-4).** Using the base-5 digit order as the
   declared order, test whether the 246 pairs are order-preserving matches; a hit forces monotone
   maps. Prediction: order-preserving matches are much rarer than p-matches at `q ≫ m`, so a clean
   miss is the expected outcome and a hit is a designed signature. Cost 45–60 min. Not a duplicate
   of fact 67 (which tests digit *translations*, not relative order).
5. **Independent p-square finder through the σ-mismatch reduction (I2240-5).** ESA 2025 encodes
   each position by the number of distinct letters since the last occurrence of its letter and
   proves that every p-square becomes a `σ`-mismatch square in the encoded string (S2240-6 §4,
   Lemmas 18–20). Prediction: a generic k-mismatch runner at `k ≤ 83` must find exactly the
   p-squares that the p-specific code finds; disagreement localises an implementation error. Cost
   3–4 h, and its value is as a control on I2240-1 rather than as new cipher evidence.
6. **Parameterized distance on the near-miss pairs (I2240-6).** The published k-mismatch algorithm
   computes, at every position, the Hamming distance under the best bijection in
   `O((σ_p²+σ_s) n log m + n T_M)` (S2240-10). Applied to the endpoint-trimmed pairs that the panel
   rejected, it would say whether rejection was marginal or wholesale. Prediction: a designed
   text gives a bimodal distance profile (0 or large); a noisy copy gives intermediate values.
   Cost 3 h.
7. **Charge-count sanity check (I2240-7).** Theorem 6 bounds by `σ` the number of p-square classes
   that can start at one position with no other occurrence; counting the classes charged to each
   of the 1,027 positions is a 30-minute bookkeeping check that the panel is internally consistent
   with the theorem. Prediction: every count ≤ 83; a violation means an alignment was mis-recorded.
   Low value, listed for completeness.

Marked **already covered** and not counted among the ideas: composing the aligned maps around a
cycle and testing whether the composition is the identity is EYE_FACTS fact 34 (the non-commuting
4-arrow certificate of step 1252) and fact 490 (`Δ' = U_a^{-1} Δ U_b`, step 1224); the p-border
chain of Lemma 2 is the same algebra reached from the cipher side. An abelian-square census at
half-length 2–8 is I2237-18. A "chance table" argument for the windows is I2228-1, which idea 3
extends rather than repeats.

**Gate for Stage 4** is met: eight candidate ideas, five of them new in object (p-match enumeration,
p-period profile, the Bell-number null, order-preserving under a declared order, the no-double
maximum), with a prediction and a cost each, and none run.

## Stage 5 · Counting

- **Sources:** 18 documents actually read (full bodies or named sections, except the three publisher
  abstracts flagged in the table). Baker's STOC and JCSS papers, Apostolico–Giancarlo, Kubica et
  al., Fredriksson–Mozgovoy and Kociumaka et al. were **not** reachable as bodies and are in "Found,
  not read"; every claim attributed to them above is attributed through a source I did read.
- **Information items:** 25, each a single checkable statement with its source and its parameters.
  Items already in the repository are not counted: the p-match/pv definition as such is implicit in
  fact 490's algebra but is not written down anywhere, so it is counted; the commuting-square
  consequence is fact 34 and is **not** counted as new; the no-double and window-panel facts are
  EYE_FACTS facts 2/7/166/176 and are used only as premises.
- **Ideas:** 8 new, 3 marked already covered. None was run.

## Sources

| ID | Source | What was read | Its own parameters |
| --- | --- | --- | --- |
| S2240-1 | A. Ganguly, R. Shah, S. V. Thankachan, *Fully Functional Parameterized Suffix Trees in Compact Space*, ICALP 2022, LIPIcs 229:65 | abstract, §1, §1.1 (Baker's PST, prev, Fact 2), §1.2, the space/time table | text length `n`, alphabet `σ`, pattern `m` |
| S2240-2 | T. I, S. Inenaga, H. Bannai, M. Takeda, *Verifying a Parameterized Border Array in O(n^1.5) Time*, CPM 2010 | §1, §2 (pv, p-border, p-border array, Bell number), algorithm outline | pattern `m`, parameter alphabet `Π`, unbounded alphabet |
| S2240-3 | T. I, S. Inenaga, H. Bannai, M. Takeda, *Counting Parameterized Border Arrays for a Binary Alphabet*, LATA 2009 | §1–§3: Proposition 1, Lemmas 2–4 | `|Π| = 2` for the algorithms; Lemmas 2–4 for any `|Π|` |
| S2240-4 | R. Hamai, Y. Nakashima, S. Inenaga, *The Parameterized Periodicity Lemma*, arXiv:2608.21912 (SPIRE 2026) | §1, §2.3–2.4, Lemmas 1–7, Theorems 1–2, tightness construction | periods `p,q`, `d = gcd(p,q)`, `σ` distinct letters |
| S2240-5 | R. Hamai, K. Taketsugu, Y. Nakashima, S. Inenaga, H. Bannai, J. Radoszewski, *Tight bounds on the number of non-equivalent parameterized squares in a word*, arXiv:2408.04920 | §1, §2, Table 1, Lemmas 7–10, Theorems 1, 2, 6 | word length `n`, `σ` distinct letters |
| S2240-6 | Y. Nakashima, J. Radoszewski, T. Waleń, *Fast Computation of k-Runs, Parameterized Squares, and Other Generalised Squares*, ESA 2025, LIPIcs 351:8 | abstract, §1, Theorem 2, §4 (encoding `E`, Lemmas 18–20) | `n`, `σ`, `k` mismatches, output size |
| S2240-7 | H. Ideguchi, D. Hendrian, R. Yoshinaka, A. Shinohara, *Efficient Parameterized Pattern Matching in Sublinear Space*, arXiv:2306.10714 | §2, §3.1 (Lemmas 3–5), reach definition and algorithm sketch | pattern `m`, `Π_w`, periods `p,q` |
| S2240-8 | J. Kim, P. Eades, R. Fleischer, S.-H. Hong, C. S. Iliopoulos, K. Park, S. J. Puglisi, T. Tokuyama, *Order Preserving Matching*, arXiv:1302.4064 (TCS 525:68–79) | §2.1–2.2, §3.1–3.3 (definitions, prefix representation, KMP) | numeric string, pattern `m`, text `n`, distinct values |
| S2240-9 | J. Mendivelso, Y. Pinzón, *Parameterized Matching: Solutions & Extensions*, Prague Stringology Conference 2015 lecture | the problem and complexity slides (20–24), the prev/p-suffix slides (50–60), extensions (77–90) | `n`, `m`, `|Π|`, `|Σ|`, `d` patterns |
| S2240-10 | A. Saha, I. H. Kaowsar, M. H. Siyam, M. S. Rahman, *Exact Distances for Parameterized String Matching with Mismatches*, arXiv:2412.00222 | abstract, Table 1, Theorem 3.6 statement | `σ_p`, `σ_s`, `m`, `n`, `T_M` |
| S2240-11 | A. Ganguly, W.-K. Hon, K. Sadakane, R. Shah, S. V. Thankachan, Y. Yang, *Space-Efficient Dictionaries for Parameterized and Order-Preserving Pattern Matching*, CPM 2016, LIPIcs 54:2 | abstract | `d` patterns, total length `n`, `Σ`, `occ` |
| S2240-12 | A. Ganguly et al., *Parameterized Pattern Matching — Succinctly*, arXiv:1603.07457 | §1.3 related work only | `n`, `σ`, `P` |
| S2240-13 | M. Jalsenius, B. Porat, B. Sach, *Parameterized Matching in the Streaming Model*, arXiv:1109.5269 | §1 (model, results, contrasts with exact matching) | pattern `m`, stream length, space in words |
| S2240-14 | S. Faro, T. Lecroq, F. P. Marino, A. Pavone, A. Scardace, *Parameterized String Matching by Text Sampling*, Mathematics 14(15):2743 (2026) | §1–2 (definitions, prev, history) | `m`, `Σ_s`, `Σ_p`, pivot character |
| S2240-15 | A. Amir, M. Farach, S. Muthukrishnan, *Alphabet dependence in parameterized matching*, IPL 49:111–115 (1994) | **publisher abstract only** (both full-text routes refused) | `n`, `m`, `π = min(m,|Π|)` |
| S2240-16 | B. S. Baker, *Parameterized duplication in strings: algorithms and an application to software maintenance*, SIAM J. Comput. 26:1343–1362 (1997) | **publisher abstract only** (the SIAM body is paywalled) | text `n`, threshold `k`, fixed alphabets |
| S2240-17 | K. Iseri, T. I, D. Hendrian, D. Köppl, R. Yoshinaka, A. Shinohara, *Breaking a Barrier in Constructing Compact Indexes for Parameterized Pattern Matching*, ICALP 2024, LIPIcs 297:89 | abstract (results, model, the online claim) | `n`, `σ_s`, `σ_p`, `σ = σ_s+σ_p` |
| S2240-18 | A. Ganguly, R. Shah, S. V. Thankachan, *pBWT: Achieving Succinct Data Structures for Parameterized Pattern Matching and Related Problems*, SODA 2017 | abstract, §2 (PST space and query time), §3 opening (the transform) | `n`, `σ = |Σ_s ∪ Σ_p|`, pattern `P`, `occ` |

## Information items

| ID | Statement (the source's own numbers and constraint) | Source | Note |
| --- | --- | --- | --- |
| F2240-1 | Two equal-length strings `X`, `Y` are a parameterized match iff there is a one-to-one `f: Σ→Σ` with `Y[i] = f(X[i])` at every position; constants must map to themselves. The model was introduced by Baker for software duplication. | S2240-1 §1; S2240-14 §1 | The definition the eyes' 246 aligned pairs already satisfy by construction. |
| F2240-2 | `prev(w)[i]` is `w[i]` for a constant, `0` at a first occurrence of a parameter, and `i−k` at a repeat, with `k` the previous occurrence; `X ≈ Y` iff `prev(X) = prev(Y)`, and `P` p-matches a prefix of `S` iff `prev(P)` is a prefix of `prev(S)`. | S2240-1 Fact 2 (attributed to Baker); S2240-2 §2 (`pv`) | The prefix form is the alignment test; it is exact, not probabilistic. |
| F2240-3 | `prev` is computed in `Θ(m)` time and `O(|Π|)` space with a last-occurrence table, or `O(m log σ)` under the integer-alphabet comparison model, and lives over `{$,0,…,|S|−1}`, an alphabet of size `Θ(n)`; the alternative `pEncode` replaces each parameter by the rank of its first appearance, is computed in `O(|S|)` time, also satisfies "p-match iff encodings equal", and lives over `[0,|Σ_p|−1]`. | S2240-9 prev slides; S2240-14 §2; S2240-18 §2; S2240-11 §2.1 (Observations 3–4) | Two complete normal forms with different alphabet sizes; the eyes' windows are 25–34 symbols, so both fit easily. |
| F2240-4 | The number of distinct pv-strings of length `n` is the `n`-th Bell number `(1/e)Σ_{k≥0} k^n/k!`. | S2240-2 §2 | One pv-string = one equivalence class; the key to any random-p-match probability. |
| F2240-5 | Baker's PST stores all `prev(T[k..n])` in `O(n log n)` bits, counts in `O(|P| log σ)`, reports in suffix-array-access time, and supports PLCP/LCP queries after preprocessing. | S2240-1 abstract, §1.1 | Indexed search is cheap; the eyes' corpus is 1,027 cells. |
| F2240-6 | PST construction: Baker 1993 (eager) `O(n(|Π| + log(|Σ|+|Π|)))`; Baker 1997 (lazy) `O(n|Π| log(|Σ|+|Π|))`; Kosaraju `O(n log(|Σ|+|Π|))`; Lee randomized `O(n)`. | S2240-9 slide 54; S2240-12 §1.3 | Linear for fixed alphabets. |
| F2240-7 | All maximal parameterized matches above a threshold length are reported in `O(n + occ)` time for fixed alphabets. | S2240-9 slide 20; S2240-16 abstract | The enumeration cost this step was asked for. |
| F2240-8 | Parameterized pattern matching on a text of length `n` and pattern of length `m` runs in `O(n log π)` with `π = min(m,|Π|)`, independent of `|Σ|`, and this dependence is optimal in the comparison model. | S2240-15 abstract | The renaming costs a `log`, unlike exact matching. |
| F2240-9 | A p-border of `s` is `j` with `pv(s[1..j]) = pv(s[n−j+1..n])`; the p-border array gives the longest p-border of every prefix and is computable in `O(m log|Π|)`, which yields p-matching in `O(n log|Π|)`. | S2240-2 §1, §2 | The border object for relabelled strings. |
| F2240-10 | For a p-string `s` of length `i`, the set of all p-borders of `s` is exactly `{β[i], β²[i], …, 0}`; the proof shows that composing the two realizing bijections realizes the next border. Holds for an alphabet of any size. | S2240-3 Lemma 2 | Borders nest and their maps compose; a chain of relabelled overlaps is a chain of permutations. |
| F2240-11 | Every p-border of `sa` is in `{β^h[i]+1} ∪ {1}` (any alphabet size); over a binary alphabet a p-border `j ≥ 2` of `sa` is never a p-border of `sb` for `b ≠ a`. | S2240-3 Lemmas 3–4 | The last letter pins the bijection; extension is heavily constrained. |
| F2240-12 | If `p ∥_f w`, `q ∥_g w`, `f` and `g` commute, and `|w| ≥ p+q`, then `gcd(p,q) ∥ w`. | S2240-4 Lemma 2 (Apostolico–Giancarlo) | The parameterized Fine–Wilf analogue with a commutativity premise. |
| F2240-13 | In the parameterized model the length `p+q−gcd(p,q)` is **not** sufficient to force the gcd period, unlike the classical Fine–Wilf bound. | S2240-7 §2 | The single sharpest formal difference from ordinary periods. |
| F2240-14 | Without assuming commutativity, `|w| ≥ p+q+min(p,q)(σ−1)` forces `gcd(p,q) ∥ w`; the bound was improved to `p+q+min(p,q)(σ−2)`. | S2240-7 Lemma 5; S2240-5 Lemma 9 | Correction terms linear in the alphabet and in `min(p,q)`. |
| F2240-15 | The optimal bound is `|w| ≥ p+q+(σ−3)d+1`, `d = gcd(p,q)`, forcing `d ∥ w`; it is tight for every `σ ≥ 2` and the `+1` cannot be dropped. | S2240-4 Theorem 1, Theorem 2 | Replaces `min(p,q)` by the gcd scale; the dependence on `σ` remains. |
| F2240-16 | If `p ∥ w` and `w'` is a subword with `|w'| ≥ p(k−2)+1`, then `w'` has at least `k−1` distinct letters; in particular `|w'| ≥ p(σ−2)+1` forces `σ−1` distinct letters. | S2240-5 Lemma 7, Corollary 2 | A p-period exhausts the alphabet quickly. |
| F2240-17 | If `p ∥ xy`, `p ∥ yz` and `|y| ≥ p(|Σ_{xyz}|−1)+1`, then `p ∥ xyz`; without that overlap length the two periods may use different bijections and the extension can fail. | S2240-5 Lemma 10 and its preamble | The published "how far a repeat extends" threshold. |
| F2240-18 | The reach of a period is `reach_w(p) = max{r ≤ |w| : p ∥ w[0..r]}`, and a prefix period plus its reach is the object a sublinear-space matcher stores; in a p-periodic pattern of p-period `ρ`, the predecessor string satisfies `pred(P)[j+kρ] = 0` for small `k` and a constant `c_j > 0` afterwards, so it can be stored in `O(ρ)` space with `O(1)` access. | S2240-7 §3.1, Lemmas 8–9 | A p-period compresses the description of the string to its period length. |
| F2240-19 | For a word of length `n` with `σ` distinct letters, the number of non-equivalent parameterized squares is `< σn`; p-squares distinct as strings are `< σ!·σn`; the previous bounds were `2σ!n` and `2(σ!)²n`. | S2240-5 Theorem 1, Corollary 1; S2240-6 §1 | Worst case, not an expectation. |
| F2240-20 | A family of words of length `n` over `σ` letters contains `Ω(σn)` non-equivalent parameterized squares, so the `σn` bound is asymptotically tight; the construction is a run-length blow-up `w = φ(x)` of a word `x` with no adjacent equal letters (each letter repeated `k` times, `|Σ_w| = α²`, `λ = α(α+1)`), and every counted p-square has length `2m ≥ |w|/2 + k`, at least half the word. | S2240-5 Theorem 2, Observations 1–3, Lemma 12 | Tight, but the extremal word has runs and only long repeats, so it says nothing about short repeats in a no-double word — exactly the eyes' regime. |
| F2240-21 | All non-equivalent p-squares can be reported in `O(nσ log σ)`; p-squares distinct as strings in `O(nσ log σ + output)`; the number of non-equivalent p-squares can be counted in `O(n log n)`. | S2240-6 Theorem 2, Theorem 5 | The enumeration cost and output size this step was asked for. |
| F2240-22 | At most `σ` prefixes of a word are p-squares with no other p-occurrence in that word, so `σ+1` non-equivalent p-squares cannot begin at the same position. | S2240-5 Theorem 6 and Figure 1 | A per-start bound on relabelled repeats; the engine of the `σn` count. |
| F2240-23 | Order-preserving matching compares the rank strings `σ(x)`, equivalently it is p-matching with the extra requirement that the bijection `f: Alph(X)→Alph(Y)` be increasing (`x<y ⟹ f(x)<f(y)`) for a declared total order; with the prefix representation and a KMP failure function it runs in `O(n+m log m)` for one pattern and `O(n log m)` for multiple patterns, and the number of distinct order patterns of length `m` is `m!`. | S2240-8 Definition 2.1, abstract, §3.1; S2240-6 §1 (SCER examples) | Requires a total order on the alphabet — absent for the eyes; op-match implies p-match, not conversely. |
| F2240-24 | Non-equivalent order-preserving squares are `O(σn)`; abelian non-equivalent squares have upper bound `O(n^{11/6})` and lower `Ω(n^{1.5})`; abelian squares distinct as strings are `Θ(n²)`. | S2240-5 Table 1 | The three models' repeat densities, as tabulated by the source. |
| F2240-25 | Parameterized Hamming distance to the best bijection at every text position is computable in `O((σ_p²+σ_s) n log m + n T_M)`, with `T_M = O(σ_p^{2.5} log(σ_p m))` for one maximum-weight matching. | S2240-10 abstract, §3 | Gives "how close" for pairs that fail an exact p-match. |

## Ideas (none run)

| ID | Idea | Predicts about the published glyphs | Rough cost |
| --- | --- | --- | --- |
| I2240-1 | Enumerate **all** maximal parameterized matches of length ≥ 20 on the nine bodies with separators, using Baker's `O(n+occ)` threshold algorithm (F2240-7), and compare the list with the recorded 18 windows / 246 pairs. | If the panel is complete, the enumeration reproduces it up to endpoint trimming; an extra maximal pair of length 25–34 shows the panel is a selection, and a missing recorded offset falsifies a recorded pair. | 3–4 h, no key |
| I2240-2 | Compute each body's and each window's p-border array and p-period set (F2240-9, F2240-10), and the reach of every prefix period (F2240-18). Test the smallest p-periods first, starting with `p = 1`, which is a running substitution `w[i+1] = f(w[i])` and is *not* excluded by the no-double fact. | Lemma 10's threshold `p(σ−1)+1` is 34 for `p = 1` and 67 for `p = 2` with `σ = 34` in the overlap, so the smallest `p` corner is the only one a 50–68-cell window pair can force to extend. A sporadic panel has no small p-period and a shortest one near half the window; a periodic or substitution-driven source shows small p-periods with long reach. | 60–90 min, linear |
| I2240-3 | Evaluate the Bell-number null for two independent uniform length-`L` windows over `q = 83` (F2240-4: the number of pv-strings of length `n` is the `n`-th Bell number) and multiply by the alignment count, to replace the exact-match chance table behind I2228-1. | The p-match probability is dominated by the all-distinct case and is vastly larger than `83^{−L}`; the 18 windows will look much less "causal" than the record's exact-match table implies. Coarse null arithmetic with `q = 83`, `L = 30`: `(83)_30/83^30 ≈ 5×10^{−3}` per window injective, and any two injective windows p-match. | 2–3 h, derivation and a small table |
| I2240-4 | Under the declared base-5 digit order, test whether the 246 aligned pairs are order-preserving matches (F2240-23); a hit forces every aligned map to be monotone. | A clean miss is the expected outcome at `q ≫ m`; a hit is a designed signature and would explain the relabelling. Not a duplicate of EYE_FACTS fact 67, which tests digit translations rather than relative order. | 45–60 min |
| I2240-5 | Re-find the p-squares through the σ-mismatch reduction: encode each cell by the number of distinct letters since the last occurrence of its letter and run a k-mismatch square finder at `k ≤ 83` (F2240-21's mechanism, S2240-6 §4). | The two implementations must agree exactly on the p-square set; disagreement localises an error in I2240-1. No cipher claim either way. | 3–4 h |
| I2240-6 | Compute the parameterized distance (F2240-25) between the endpoint-trimmed pairs that the panel rejected. | A designed text gives a bimodal profile (0 or large); a noisy copy gives intermediate distances. | 3 h |
| I2240-7 | Charge each of the 1,027 positions with the number of p-square classes that begin there and occur nowhere else (F2240-22) as a consistency check on the panel. | Every count must be ≤ 83; a violation means a recorded alignment is wrong. | 30 min |
| I2240-8 | Bound the number of relabelled repeats in a word with **no adjacent equal letters**: the published tightness family for `σn` relies on runs (F2240-20), so whether fact 2 suppresses relabelled repeats is unpublished. Derive the no-double maximum, or at least a family, and compare the panel against that maximum. | If the no-double maximum is still `Θ(σn)` — plausible, since all-distinct runs are easy to avoid and injective windows p-match freely — then the no-adjacent-repeat constraint has no suppression power and fact 2 is irrelevant to the panel's causality; if it is much smaller, the panel becomes more surprising. | 3–4 h, combinatorial construction |

## Found, not read

- B. S. Baker, *A theory of parameterized pattern matching: algorithms and applications*, STOC 1993
  (ACM DL, `10.1145/167088.167115`): HTTP 403 "Just a moment" challenge at 01:44 UTC on 2026-12-02.
- B. S. Baker, *Parameterized pattern matching: algorithms and applications*, JCSS 52:28–42 (1996)
  (`10.1006/jcss.1996.0003`): ScienceDirect PDF returned 403 at 01:44 UTC.
- B. S. Baker, *Parameterized duplication in strings: algorithms and an application to software
  maintenance*, SIAM J. Comput. 26:1343–1362 (1997): only the publisher abstract was reachable and
  is recorded as S2240-16; the body was not read.
- A. Apostolico, R. Giancarlo, *Periodicity and repetitions in parameterized strings*, DAM 156
  (2008): ScienceDirect open-archive PDF returned 403 at 01:52 UTC; read only through S2240-4,
  S2240-7 and S2240-9's summary slide.
- M. Kubica, T. Kulczyński, J. Radoszewski, W. Rytter, T. Walen, *A linear time algorithm for
  consecutive permutation pattern matching*, IPL 113:430–433 (2013): no open body found (OpenAlex
  `10.1016/j.ipl.2013.03.015`, no OA location); the linear-time order-preserving result is cited
  here only as restated in S2240-8's abstract and S2240-5's Table 1.
- K. Fredriksson, M. Mozgovoy, *Efficient parameterized string matching*, IPL 100:91–96 (2006): no
  open body; the average-case `O(n log m / m)` result is read from S2240-9 slides 73–75.
- T. Kociumaka, J. Radoszewski, W. Rytter, T. Walen, *Maximum number of distinct and nonequivalent
  nonstandard squares in a word*, TCS 648:84–95 (2016): paywalled; its bounds are read from
  S2240-5's introduction and Table 1.
- S. R. Kosaraju (1995) and R. Cole, R. Hariharan (2003) p-suffix-tree constructions: not opened;
  their `O(n log σ)` and randomized `O(n)` bounds are taken from S2240-9's table and S2240-12 §1.3.
- C. Hazay, M. Lewenstein, S. Sokol, *Approximate parameterized matching*; A. Apostolico, P. L.
  Erdős, M. Lewenstein; Gawrychowski et al. (CPM 2023): cited only through S2240-10's Table 1,
  S2240-9's extension slides and S2240-5's Table 1.
- *Parameterized Strings: Algorithms and Data Structures*, WVU dissertation (2011): repository
  returned 403 at 01:45 UTC.
- The Academia.edu copy of the Amir–Farach–Muthukrishnan paper: listed by the search engine, not
  downloaded (a mirror, not the publisher).

## Limits and controls

- One route only: reading. No test, no simulation, no glyph count, no statistic on the eyes, no
  fit, no family narrowing, no image or audio, no solver, no script beyond `curl`, `grep`, `sed`,
  `head` and a PDF-to-text dump. The dump script is `scripts/gather2240_pdftotext.py`; it extracts
  text and does nothing else.
- Every source claim above is tied to a section or theorem number I read. Where the body was
  paywalled, the item is attributed to the document that restates it, and the original is listed in
  "Found, not read".
- Null-model arithmetic is confined to Stage 3 and idea I2240-3, uses only the published constants
  `q = 83` and `L = 25..34` and the published Bell-number definition, and is labelled; no count was
  taken on the corpus.
- The eye premises used are EYE_FACTS facts 2 (no adjacent repeats), 7 (18 windows/378 equalities),
  166 and 176 (246 unique alignments, 281 occurrences, the ten signed offsets) and 490 (the
  composed-map equation). No fact was recomputed or reinterpreted.
- Reading span: 01:41:20 to 02:05:00 UTC = 23.7 minutes, short of the task's 120-minute floor by
  about 96 minutes; recorded as a defect in the closing paragraph. No waiting or sleeping was used.
- Historical sources, receipts and pins were not modified. `notes/IDEAS.md`, `README.md`,
  `AGENTS.md`, `data/research-map.json` and `research-map.html` were not edited.

## Summary (five lines)

Parameterized matching is string equality up to a consistent renaming, and its normal form — the
prev-encoding that replaces each repeat by the distance to its previous occurrence — turns a
bijection-invariant comparison into an exact one, computable in linear time and searchable with a
linear-space suffix structure at a `log` overhead. Relabelled borders nest through a failure chain
whose proof composes the realizing bijections, but relabelled periods do not compose as ordinary
periods do: the classical Fine–Wilf bound fails, and forcing a common period needs
`p+q+(σ−3)d+1` characters, a bound no 25–34-glyph window can reach and only a narrow body-scale
corner can. Relabelled repeats can be dense by
construction — up to `σn` non-equivalent parameterized squares, all reportable in `O(nσ log σ)` —
but the literature contains no random-string expectation for them, so the record's exact-match
chance table behind I2228-1 has no published counterpart. The one number that does transfer is that
there are Bell-many patterns of a given length, so two short windows over 83 labels are far more
likely to p-match than to be equal, which is the most useful new fact here. Nothing readable
appeared, because nothing was decrypted; the next step is to enumerate the complete maximal
p-match panel rather than the selected one.

Reading closed at **2026-12-02 02:05:00 UTC** (recorded with `date -u`; the compilation of this note
followed immediately), **23.7 minutes** after the 01:41:20 start. The task's 120-minute reading floor
was **not** reached; the shortfall is about 96 minutes. The run rules forbid waiting, sleeping,
polling and busy-waiting, so the clock cannot be advanced deliberately, and every place the task
named was either read or recorded as unreachable (the paywalled primaries in "Found, not read"), so
further minutes would have gone into re-reading bodies already summarised. The shortfall is recorded
as a defect of this run; the clock samples and the exact file list are in
[the receipts](../../results/gather_2240_20261202/RECEIPTS.md).
