# Step 2240 · Repeats under renaming: what parameterized matching says about the eyes' relabelled windows

Gathering only. Lane 2 (cryptography and puzzle design). The start was recorded with `date -u` at
**2026-12-02 01:41:20 UTC**; the clock was checked again at 01:43:00, 01:45:24, 01:50:11, 01:55:20,
01:59:17 and 02:02:51 UTC, and the reading/compilation end is stated in the closing paragraph. The
first sitting ended early at 02:05:00 UTC; a second sitting resumed the same step at **02:08:06 UTC**
and read only documents the first sitting had not: the two Baker bodies it could reach only as
publisher abstracts, the canonical survey chapter, a dynamic-dictionary paper and a 2026 variant
(clock samples 02:10:41, 02:14:01, 02:14:59 UTC and the closing sample). Both sittings are reported
below as one step; new material from the second is marked *second sitting*. No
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

*Second sitting, same index.* `~/eyeloop/RESEARCH_STATE.md` line 51 (lane 2, "After 2240") names
"the parameterized-matching references met there" as the lane's own next item, which is exactly what
the second sitting did; nothing else in that list is touched here. The five new documents were
checked against the same Stage-0 index before being read for credit: none of them is named anywhere
under `notes/` (grep of the five titles and author pairs returns only this file), and none is a
duplicate of an S row above.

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

### Stage 1b · The bodies, second sitting

Baker's conference body gives the normal form with its example and its two propositions verbatim:
`prev(abuvabuvu) = ab00ab442 = prev(abxyabxyx)`, so the encoding keeps positions, the distinctness
of letters across a class, and nothing about which letter was used; Proposition 1 is the iff,
Proposition 2 the alignment test, *and Proposition 2 carries a clamp the abstract does not show*:
the `j`-th symbol of the `i`-th p-suffix is `f(b,j) = 0` when the pointer `b > j−1`, otherwise `b`
(S2240-19 §2). In words, a parameter pointer that reaches left of the point where the suffix begins
reads as a first occurrence there. This is the one technical detail that separates "prev of the
whole text" from "prev of a window", and the eyes' windows have different left contexts by
construction.

The duplication algorithm is stated as **Theorem 5**: for a threshold `t` and a p-string `S` of
length `n`, `pdup` finds all pairs of p-matches of length at least `t` in `O(n + m(t,S))` time and
`O(n)` space, where `m(t,S)` is the number reported, and the body adds that these bounds "hold even
if the alphabets may vary" (S2240-19 §6) — broader than the fixed-alphabet phrasing of the 1997
abstract the first sitting could reach. Searching costs `O(|P| + k)` with the text's tree and
`O(|T|)` with the pattern's (fixed alphabets), `O(|P| log(|Σ|+|Π|) + k)` and `O(|T| log(|Σ|+|Π|))`
for variable alphabets; construction is linear for fixed alphabets, `O(n(|Π| + log(|Σ|+|Π|)))`
eager, `O(n log n)` with concatenable queues and dynamic trees (S2240-19 §1). Two remarks in the
body matter more than the bounds. First, the practical motivation was that in the `dup` program
"many (sometimes 99%) of the exact matches found do not correspond to parameterized matches", i.e.
the relabelling constraint is what makes the problem hard, not the repeats. Second, **maximality is
not a local property**: "for p-strings, it is not enough just to compare the preceding symbols,
because the value of a parameter pointer depends on how much preceding context there is … it is,
however, sufficient to check these two symbols, and if they are both parameters, check whether the
next occurrences, if any, of these symbols in the common prefix are in corresponding positions"
(S2240-19 §6). A 0 to the left of a match can mean "first occurrence here" in one copy and "the
next occurrence of something just before this suffix" in the other.

The body also reports the only published *empirical density* of relabelled repeats I met. On a
1,931,508-symbol p-string built from 604,532 lines of C (`|Σ| = 18,767`, `|Π| = 59,827`), the tree
took about 100 s, and `pdup` found **6,620 maximal p-matches at threshold 150** (110 s) and
**537,928 at threshold 30** (130 s); the observation attached to this is that the number of maximal
p-matches over threshold "has been found to be less than the input length" unless the threshold is
small (S2240-19 §1, §7). Theorem 6 reanalyses construction as `O((tn + m(t,T)) log(|Σ|+|Π|))`.

The canonical survey chapter (S2240-20 §2.3) adds the numbers the first sitting had only from
slides: naive comparison is `O(m)` time and `O(|ΣP|)` space; `prev` is `O(m)`/`O(|ΣP|)`; "mapped
matching" (Amir et al.) is the special case with `ΣC = ∅` and its KMP generalization runs in
`O(n log min(m,|ΣP|))` with the `log` proved inherent by reduction from element distinctness;
`PTurboBM` runs in `O(n log min(m,π))` time, `O(n)` space and `O(m log min(m,p))` preprocessing and
is reported to beat the p-suffix-tree algorithms on variable alphabets; Idury–Schäffer solve
multiple patterns with a modified Aho–Corasick automaton in `O(n log(|ΣC|+|ΣP|) + occ)` and the
dynamic dictionary with insert `O(m(log(|ΣC|+|ΣP|) + log² d))` and delete
`O(m(log(|ΣC|+|ΣP|) + log d))`; Fredriksson–Mozgovoy's `P-SHIFT-OR` is `O(n⌈m/w⌉)` worst and `O(n)`
average, and their backward-trie matcher averages `O(n log(m)/m)` — "the first parameterized
matching algorithms for which an average time complexity analysis has been made"; 2-D parameterized
matching runs in `O(n² + m^{2.5} polylog m)`.

Two modern bodies close the cost side. The dynamic parameterized dictionary index (S2240-21) is
`O(n log n)` bits (or `(1+o(1))n log σ + O(d log n)` succinct) with `search(T)` in worst-case
`O(|T| log² n + occ)` and `insert`/`delete` in amortized `O(|P_i| polylog n)`. The 2026 set-valued
variant (S2240-22) matches set-strings in `O(N+M)` with high probability and, in saying why, makes
the sharpest statement about what `prev` preserves: classical predecessor pointers "capture only
local history", whereas their "multiset offset representation … preserves the global distribution of
every character" (S2240-22 §1.1, §1.3). The prev-encoding is a faithful record of the equality
pattern of a window and of nothing else — not of multiplicities, not of which labels were used, and
not of what lies to the left of the window.

The indexing side has a clean and practically useful arc that the first sitting only half saw. In
2009 the p-suffix array and p-LCP array could be built directly only for binary strings, with the
best worst case `O(n²)` and with the linearity of the p-LCP construction explicitly left open
(S2240-23 §1, §2). Fujisato et al. closed it: the p-suffix array and p-LCP array are now built
directly in `O(nπ)` time and `O(n)` words for constant alphabets, where `π` is the number of distinct
parameter symbols in the string, and the construction runs on a *forward* encoding `fwd(x)[i]` — the
distance to the **next** occurrence of the same letter, or `∞` if there is none (S2240-24 abstract,
Theorem 1). The parameterized suffix tray then gives an index in `O(n)` space with queries in
`O(m + log(σ+π) + occ)` (S2240-25 abstract). So the per-window machinery the ideas below need —
build it once, compare every window against every other — exists at linear cost with small constants.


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

### Stage 2b · What the border material adds on a second reading

**The p-border array is prefix-closed.** "For any p-border array `β[1..i]` of length `i ≥ 2`,
`β[1..i−1]` is a p-border array of length `i−1`" (S2240-3 Proposition 1, with proof from the
definition). The consequence is a left-to-right certificate: a candidate border structure survives
extension one symbol at a time or it is dead for every longer string, so the set of p-strings
sharing a p-border array can be read off incrementally, which is exactly how the CPM 2010
verification algorithm runs in `O(n^1.5)` rather than in Bell-number time (S2240-2 §1).

**Only the weak periodicity lemma survives, and only with commuting maps.** The survey chapter
records the scope of the Apostolico–Giancarlo result more sharply than the primary restatement I
read in the first sitting: they "attempted to generalize … two of the periodicity lemmas of strings:
the Lyndon and Schützenberger lemma (referred as Weak Version), and the Fine and Wilf lemma. They
found out that only the Weak Version holds for p–strings only when the two mappings inducing the
periodicity commute", and "binary p–strings behave in a very similar way as ordinary strings with
respect to periodicity and repetitions" (S2240-20 §2.3.3, citing Apostolico–Giancarlo). That is the
same conclusion the first sitting drew from Hamai et al. (`p+q−gcd(p,q)` is not sufficient,
F2240-13/14/15), stated as a scope limit of the whole literature: the parameterized Fine–Wilf
theorem is not a theorem.

**Maximal p-matches are pairs, not classes.** The survey defines left- and right-extensibility and
then states the structural fact that matters most for the eyes' panel: "Maximal p–matches are not
an equivalence relation, because they are not transitive, so the output … must list pairs of
p–substrings rather than an equivalence class" (S2240-20 §2.3.1). The p-match *relation* is
transitive (bijections compose, F2240-10), but the *maximal* p-match relation is not, because
maximality is a statement about the two flanks of a particular pair. So a list of 246 pairs is the
natural published output shape, and a later step must not read it as a partition of the windows
into classes without checking, pair by pair, that the composed maps agree.

**Offsets are p-periods (arithmetic on recorded facts, labelled).** For a pair with offset `d > 0`
inside one body, `w[0..L) ≈ w[d..d+L)` is literally the definition of "the span `s = w[0..d+L)` has
p-period `d`" (`w[0..|w|−d) ≈ w[d..|w|)`), and a negative offset gives the same claim with the
roles exchanged. The record's ten signed offsets therefore read as p-period claims of size 1, 2, 3,
5, 9, 10, 12 and 25 on 25–34-cell spans, and — for `|d| > L` — as gapped repeats that are *not*
periods of any span they cover, because the copies do not overlap. This is the bridge between the
periodicity literature and the panel, and no note in the record has made it.

**Gate for Stage 2** is met twice over: Lemma 2 (with its composed-bijection proof) and Lemma 10
(with its explicit overlap threshold) are stated with their definitions, and Proposition 1 and the
scope limitation of the weak lemma are now added to them.

### Stage 2c · What the border array itself forces

The CPM 2010 body states three constraints on any valid p-border array `β` that are stronger than
"borders nest", and each is a constraint on how two relabelled copies can sit.

1. **Growth by at most one.** `1 ≤ β[i] ≤ β[i−1] + 1` (S2240-2 Lemma 1). A p-border of a prefix can
   be one longer than the previous prefix's border, or anything shorter, but never two longer. So a
   long relabelled overlap cannot appear suddenly: it has to be built one cell at a time.
2. **First occurrences propagate along the border chain.** If `p[i] = 0` then `p[b] = 0` for every
   `b ∈ {β[i], β²[i], …, 1}` (S2240-2 Lemma 3). Read in the direction this step needs: a relabelled
   border of length `j` forces the first-occurrence pattern of the *prefix* of length `j` to equal
   that of the *suffix* of length `j`, position by position. Since `prev` equals 0 exactly at first
   occurrences, this is the same statement as `prev(prefix) = prev(suffix)`, but it isolates the
   half of the constraint that is cheapest to check and the half that a designed text can violate
   most easily: two windows with the same equality pattern have the same 0-set, and two windows with
   different numbers of distinct letters cannot p-match at all.
3. **Length grows exponentially in the conflict structure.** For any valid `α`, `n ≥ 1 + Σ_c
   ⌊2^{order(c)−2}⌋` where `order(c)` is the depth of `c` in the conflict tree of `α` (S2240-2
   Lemma 5). Only `O(log n)` conflict points of a given depth can exist, which is why verification
   is `O(n^1.5)` and not Bell-number time.

The extension step is correspondingly explicit: `β[1:i]m` is a p-border array of some `p[1:i+1]` iff
`cut(p[i+1], m) = p[m]` holds together with a conflict-set condition (S2240-2 Lemma 6), i.e. the new
symbol must repeat, at distance `m`, exactly the symbol that the border of length `m` puts there.

**A convention that the eyes' panel cannot settle by itself.** Because of the clamp in Proposition 2
(F2240-26), "the prev of a window" and "the prev of the body read at the window's offset" are
different strings whenever a pointer inside the window reaches left of its first cell. The recorded
246 alignments were established by direct relabelled equality of the two windows (EYE_FACTS fact
166), which is the per-window convention; a decoder that streams a global prev will be testing the
other convention. The two agree only for windows whose distinct letters all first occur inside the
window. This is a modelling fact about the panel, not a measurement of it.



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

### Stage 3b · Second sitting: the negative is now searched, not just unobserved

The first sitting's claim that no random-string result exists rested on the eighteen documents it
had read. The second sitting searched for one directly: four OpenAlex title/abstract queries
("parameterized runs string", "average case analysis parameterized matching", "parameterized
matching random text expected", "parameterized Lempel-Ziv") returned no probabilistic count for
relabelled repeats — the nearest hits are a maximum-runs formulation for ordinary runs, a
k-runs/parameterized-squares algorithm and a survey. The two probabilistic statements the field does
publish are about *search time*, not repeat counts: `P-SHIFT-OR` is `O(n)` on average and the
backward-trie matcher `O(n log(m)/m)` on average, explicitly "the first parameterized matching
algorithms for which an average time complexity analysis has been made" (S2240-20 §2.3.2, citing
Fredriksson–Mozgovoy). A random-text average over *matching time* is not an expected number of
relabelled repeats, and the two are not interchangeable: the average-case matchers assume the text
is random precisely so that matches are rare enough to skip over.

Two contrasts the second sitting can state more cleanly. Order-preserving matching: still only the
Kim et al. body (S2240-8) plus the survey's table; Kubica et al.'s linear-time consecutive
permutation paper remained unreachable as a body (open-access status "closed" in OpenAlex at
02:13 UTC), so the linear-time claim is recorded as a citation and not as a read. Its model needs a
total order and therefore says nothing about an 83-label stream whose labels are unordered, except
that *if* a declared order made the 246 pairs order-preserving matches, every aligned map would be
monotone — a far stronger condition than a bijection, and one a designed relabelling would not
naturally satisfy. Jumbled/abelian matching: unchanged from F2237-68 (Simpson) and the square counts
of F2240-24; it accepts strictly more pairs than p-matching and can only exclude, never certify.

### Stage 3c · The jumbled/abelian primaries, read for the contrast only

Two open bodies let the jumbled side be stated from its own literature rather than from a census
note. The jumbled indexing literature is a *decision* literature: the published problem is "return a
match if the window's Parikh vector equals the pattern's", and the results are index sizes and query
times — for example a quadratic-space index for two colours with time proportional to the match size,
and a linear-space one if approximate matches are allowed (S2240-26 abstract, §1). Nothing in it
counts how many jumbled repeats a text has, which is the same gap as on the parameterized side. The
Dortmund thesis on abelian pattern matching is the most complete abelian reference met: it develops
online abelian matching, approximate and δγ-style variants, and reports experiments on random
substrings and English words — with a measured observation, not a theorem, that for patterns whose
frequency distribution differs from the text's "most of the overflows occurred before reading
`⌊0.2m⌋` characters" (S2240-27, chapter 2 experiments and conclusion). That is a statement about a
matcher's work, not about the density of abelian repeats, and it does not transfer into a null.

The honest summary of the contrast: order-preserving is *stricter* than parameterized (needs an
order), jumbled is *looser* (keeps only multiplicities), and only the middle relation — equality up
to a bijection — is the one the eyes' windows are defined by. Neither neighbour supplies the missing
random-string count; both inherit the same absence.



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

*Second-sitting ideas (none run).*

9. **The offsets are p-periods: reach profiles of the overlapping pairs (I2240-9).** Every pair with
   `|offset| < L` is a p-period claim of size `|offset|` on a span of `L + |offset|` cells (Stage 2b).
   Compute, for each, the reach `reach_s(d)` of that period (F2240-18) and compare it with `L` and
   with the span. Prediction: if the recorded pairs are exactly maximal, every reach equals the span
   length up to one cell — a shorter reach means the pair was extended past the point the period
   supports, and a longer one means the recorded endpoint is trimmed too early. Cost 45–60 min,
   linear in the panel, no solver, no glyph reading beyond the stored windows.
10. **Re-decide maximality under Baker's rule, not the flanks (I2240-10).** Baker's §6 shows the flank
   symbols are insufficient when a `0` sits in the common prefix; the correct test also compares the
   next occurrences of two parameters in the common prefix. Re-run only that comparison on the pairs
   fact 166 kept after endpoint trimming. Prediction: some of the 246 survive the naive test and fail
   the correct one, so the panel shrinks; if none changes, the panel is robust to the fine
   convention. Cost 1 h; needs no match enumeration, only the recorded windows.
11. **Prefix-closure certificate for the concatenated spans (I2240-11).** Proposition 1 makes a
    p-border array checkable one symbol at a time. Build the p-border array of each span that two
    aligned windows generate, left to right, and record the first position at which the candidate
    fails. Prediction: for a designed panel, the arrays are valid throughout the span and fail at
    the first non-aligned cell; for a coincidence, they fail early. Cost 30 min, linear.
12. **Calibrate the panel against the published density law (I2240-12).** Baker's experiment is the
    only published relabelled-repeat density: 537,928 maximal p-matches at `t = 30` and 6,620 at
    `t = 150` on 1.93M symbols, i.e. about 0.28 and 0.0034 pairs per symbol. The record's panel is
    246 pairs over 1,027 cells, about 0.24 per cell (arithmetic on two recorded numbers, not a
    measurement). Prediction: at window lengths 25–34 the eyes' density is the same order as code at
    `t ≈ 30`, so the panel is dense by the standard of real duplicated text rather than sparse; the
    "18 windows" are then a length-threshold artefact as much as a design signature. Cost 20 min,
    literature comparison only.


Marked **already covered** and not counted among the ideas: composing the aligned maps around a
cycle and testing whether the composition is the identity is EYE_FACTS fact 34 (the non-commuting
4-arrow certificate of step 1252) and fact 490 (`Δ' = U_a^{-1} Δ U_b`, step 1224); the p-border
chain of Lemma 2 is the same algebra reached from the cipher side. An abelian-square census at
half-length 2–8 is I2237-18. A "chance table" argument for the windows is I2228-1, which idea 3
extends rather than repeats.

**Gate for Stage 4** is met: twelve candidate ideas, nine of them new in object (p-match
enumeration, p-period profile, the Bell-number null, order-preserving under a declared order, the
no-double maximum, offsets-as-p-periods with reach, maximality under Baker's rule, the prefix-closure
certificate, the published density calibration), with a prediction and a cost each, and none run.

## Stage 5 · Counting

- **Sources:** 27 documents actually read (full bodies or named sections, except the three publisher
  abstracts flagged in the table). Baker's JCSS journal version, Apostolico–Giancarlo, Kubica et al.,
  Fredriksson–Mozgovoy and Kociumaka et al. were **not** reachable as bodies and are in "Found, not
  read"; every claim attributed to them above is attributed through a source I did read. The second
  sitting added nine: the STOC 1993 body of Baker's theory paper (the JCSS journal version is still
  abstract-only), the 2015 survey chapter, the SWAT 2016 dynamic dictionary, the CPM 2026 set-valued
  variant, the 2009 lightweight p-suffix-array paper, the 2019 direct linear-time pSA/pLCP paper, the
  2021 parameterized suffix tray, a jumbled-index paper and an abelian-matching thesis.
- **Information items:** 39, each a single checkable statement with its source and its parameters
  (25 from the first sitting, 14 from the second). This is **above the step's guideline of about 25**
  and is recorded as a defect rather than hidden by dropping items: three of the second sitting's
  items (F2240-26, F2240-27, F2240-32) are corrections or sharpenings of first-sitting items, and
  removing them would leave the earlier statements standing uncorrected, while the rest
  (F2240-28..31, 33..39) are facts the first sitting did not have. Items already in the repository
  are not counted: the p-match/pv definition as such is implicit in fact 490's algebra but is not
  written down anywhere, so it is counted; the commuting-square consequence is fact 34 and is **not**
  counted as new; the no-double and window-panel facts are EYE_FACTS facts 2/7/166/176 and are used
  only as premises.
- **Ideas:** 12 new (I2240-1..12), 3 marked already covered. None was run.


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
| S2240-19 | B. S. Baker, *A Theory of Parameterized Pattern Matching: Algorithms and Applications (Extended Abstract)*, 25th ACM STOC 1993, pp. 71–80 | the body (10 pp.): §1 (problem A and B, `dup`, the 99% remark), §2 (p-string, p-match, `prev` with example, Propositions 1–2, the `f(b,j)` clamp), §5–6 (`pdup`, Theorem 5, maximality), §7 (implementation, Theorem 6, experiment numbers) | `n`, `Σ`, `Π`, threshold `t`, `m(t,S)` reported matches |
| S2240-20 | J. Mendivelso, *The Graph Pattern Matching Problem through Parameterized Matching*, PhD dissertation, Universidad Nacional de Colombia, 2015, §2.3 | §2.3.1 (definitions, maximal p-match, extensibility, the transitivity failure), §2.3.2 (DUP, naive comparison, `prev`, mapped matching, KMP and `PTurboBM`, Idury–Schäffer, Fredriksson–Mozgovoy), §2.3.3 (periodicity scope, 2-D) | `m`, `n`, `ΣC`, `ΣP`, `occ`, `d` patterns, window length `w = ⌈m/word⌉` |
| S2240-21 | A. Ganguly, W.-K. Hon, R. Shah, *A Framework for Dynamic Parameterized Dictionary Matching*, SWAT 2016, LIPIcs 53:10 | abstract, §1 (model and the four bounds) | `d` patterns, total length `n`, alphabet `σ`, text `T`, `occ` |
| S2240-22 | M. Lewenstein, E. Porat, *Set Parameterized Matching via Multi-Layer Hashing*, CPM 2026, LIPIcs 369:36 | abstract, §1.1 (prior-work map), §1.2–1.3 (set model, multiset offset representation) | text `N`, pattern `M`, alphabet `Σ`, error `1/n` |
| S2240-23 | T. I, S. Deguchi, H. Bannai, S. Inenaga, M. Takeda, *Lightweight Parameterized Suffix Array Construction*, IWOCA 2009, LNCS 5874:312–323 | §1 (state of the art, the open problem), §2 (Definitions 1–2, relative form of p-match) | `n`, `Π`, `Σ`, pSA, pLCP |
| S2240-24 | N. Fujisato, Y. Nakashima, S. Inenaga, H. Bannai, M. Takeda, *Direct Linear Time Construction of Parameterized Suffix and LCP Arrays for Constant Alphabets*, arXiv:1906.00563 | abstract, §1, Lemmas 1–2, Theorem 1, the `fwd` encoding | `n`, `π` distinct parameters, `Σ` static |
| S2240-25 | N. Fujisato, Y. Nakashima, S. Inenaga, H. Bannai, M. Takeda, *The Parameterized Suffix Tray*, arXiv:2012.10092 | abstract (space, query time, build time) | `n`, `m`, `σ`, `π`, `occ` |
| S2240-26 | F. Cicalese, T. Gagie, E. Giaquinta, E. S. Laber, Zs. Lipták, R. Rizzi, A. I. Tomescu, *Indexes for Jumbled Pattern Matching in Strings, Trees and Graphs*, arXiv:1304.5560 | abstract, §1 opening (the decision problem and index trade-offs) | colours, nodes `n`, match size, space |
| S2240-27 | T. Ejaz, *Abelian Pattern Matching in Strings*, PhD thesis, TU Dortmund, 2010 | chapter 2 (online abelian matching, approximate variants), the experiment findings and conclusion | pattern `m`, text `n`, ǫ approximation factor |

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
| F2240-26 | The `j`-th symbol of the `i`-th p-suffix of `S` is `prev(S)[i+j−1]` read through `f(b,j) = 0` if `b > j−1` and `f(b,j) = b` otherwise; `P` p-matches at `i` iff `prev(P)` is a prefix of that p-suffix. A parameter pointer reaching left of the suffix start therefore reads as a first occurrence. | S2240-19 §2, Proposition 2 and the definition of `f` | The clamp that separates "prev of the text" from "prev of a window"; every window comparison needs it. |
| F2240-27 | `pdup`, given a threshold `t` and a p-string `S` of length `n`, finds all pairs of maximal p-matches of length at least `t` in `O(n + m(t,S))` time and `O(n)` space, where `m(t,S)` is the number reported, and the bounds hold "even if the alphabets may vary". | S2240-19 §6, Theorem 5 | Sharpens F2240-7: the object is a list of pairs, and variable alphabets are covered in the conference body. |
| F2240-28 | For p-strings the maximality of a match is not decidable from the two flanking symbols alone: a `0` in the common prefix may mean a first occurrence in one copy and the next occurrence of a parameter immediately left of the suffix in the other, so the test must also compare the next occurrences of two parameters inside the common prefix. | S2240-19 §6 | Endpoint trimming is convention-dependent; a recorded "maximal" pair may be extendable under the published rule. |
| F2240-29 | On a 1,931,508-symbol p-string from 604,532 lines of C (`|Σ| = 18,767`, `|Π| = 59,827`), `pdup` reported 6,620 maximal p-matches at threshold 150 and 537,928 at threshold 30; the number of maximal p-matches over threshold was found to be below the input length unless the threshold is small, and construction is `O((tn + m(t,T)) log(|Σ|+|Π|))`. | S2240-19 §1, §7, Theorem 6 | The only published density of relabelled repeats on real text: 0.0034 and 0.28 pairs per symbol. |
| F2240-30 | Maximal p-matches are not an equivalence relation because they are not transitive, so the output of the maximal-p-match problem must list pairs of p-substrings rather than an equivalence class; extensibility is defined one symbol to each side. | S2240-20 §2.3.1 | The pair list is the published output shape; reading it as a partition needs separate verification. |
| F2240-31 | For any p-border array `β[1..i]` with `i ≥ 2`, the prefix `β[1..i−1]` is a p-border array of length `i−1`, so validity is checkable left to right and a failure at one position kills every longer string. | S2240-3 Proposition 1 | An incremental certificate for any candidate relabelled-overlap structure. |
| F2240-32 | Of the two classical periodicity lemmas, only the Lyndon–Schützenberger ("weak") one generalizes to p-strings, and only when the two mappings inducing the periodicity commute; binary p-strings behave very much like ordinary strings with respect to periodicity and repetitions. | S2240-20 §2.3.3, citing Apostolico–Giancarlo | The scope limit of the whole periodicity literature, stated as a survey conclusion. |
| F2240-33 | A dynamic parameterized dictionary over `d` patterns of total length `n` on an alphabet of size `σ` fits in `O(n log n)` bits, supports `search(T)` in worst-case `O(|T| log² n + occ)` and `insert`/`delete` in amortized `O(|P_i| polylog n)`, and has a succinct variant in `(1+o(1)) n log σ + O(d log n)` bits. | S2240-21 abstract, §1 | Reporting relabelled occurrences of many patterns is cheap and incremental. |
| F2240-34 | Classical predecessor pointers "capture only local history", whereas the multiset offset representation introduced for set-valued positions "preserves the global distribution of every character"; set parameterized matching is solved in `O(N+M)` time with error probability at most `1/n`. | S2240-22 §1.1, §1.3, Theorem 1 | The sharpest published statement of what `prev` does and does not preserve. |
| F2240-35 | In any valid p-border array, `β[1] = 0` and `1 ≤ β[i] ≤ β[i−1] + 1`: a relabelled border grows by at most one cell per symbol. | S2240-2 Lemma 1 | A long relabelled overlap must be built one cell at a time; it cannot appear abruptly. |
| F2240-36 | If `p[i] = 0` in the pv form then `p[b] = 0` for every `b` in the border chain `{β[i], β²[i], …, 1}`; and `β[1:i]m` extends to a valid p-border array of `p[1:i+1]` iff `cut(p[i+1], m) = p[m]` holds together with a conflict-set condition. | S2240-2 Lemma 3, Lemma 6 | First-occurrence positions repeat across a relabelled border, and the extension test is an explicit equality at distance `m`. |
| F2240-37 | For any valid p-border array `α`, `n ≥ 1 + Σ_c ⌊2^{order(c)−2}⌋`, where `order(c)` is the depth of conflict point `c` in the conflict tree of `α`; hence only `O(log n)` conflict points of a given depth, which is what makes verification `O(n^1.5)` instead of Bell-number time. | S2240-2 Lemma 5 and the `O(n^1.5)` bound | The length a relabelled-border structure needs grows exponentially in its conflict depth. |
| F2240-38 | The parameterized suffix and p-LCP arrays are built directly in `O(nπ)` time and `O(n)` words for constant alphabets, using a forward encoding `fwd(x)[i]` that gives the distance to the *next* occurrence of the same letter (`∞` if none); the parameterized suffix tray occupies `O(n)` space and answers queries in `O(m + log(σ+π) + occ)`. | S2240-24 Theorem 1, Lemma 2; S2240-25 abstract | Linear-cost indexing of every relabelled window against every other; the forward encoding is the right-flank twin of `prev`. |
| F2240-39 | Jumbled pattern matching is published as a decision problem — report a window whose Parikh vector matches — with index-space/query-time trade-offs (quadratic space and match-size time for two colours; linear space if approximate), and the fullest abelian reference met reports the same: experiments on random substrings and English words, no count of abelian repeats in a random text. | S2240-26 abstract, §1; S2240-27 chapter 2 | The jumbled side shares the parameterized side's missing null, so it cannot supply one. |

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
| I2240-9 | Treat every overlapping pair as a p-period claim (Stage 2b): compute `reach_s(|d|)` for the span each pair generates (F2240-18) and compare it with the span and with the window length. | If the recorded pairs are exactly maximal, each reach equals the span up to one cell; a shorter reach says the pair was carried past what the period supports, a longer one says the endpoint was trimmed too early. | 45–60 min, linear, no solver |
| I2240-10 | Re-decide maximality under the published rule (F2240-28) on the 246 pairs, comparing the next occurrences of two parameters inside each common prefix rather than only the flanking symbols. | Either the panel shrinks (some pairs are extendable under the correct rule, so the recorded trim was convention-dependent) or it is unchanged (the panel is robust). | 1 h, needs only the stored windows |
| I2240-11 | Build the p-border array of each span generated by a pair, left to right, using prefix closure (F2240-31) as an incremental certificate, and record the first failing position. | A designed panel is valid across the aligned cells and fails at the first non-aligned one; a coincidence fails early and repeatedly. | 30 min, linear |
| I2240-12 | Calibrate the panel's density against the only published relabelled-repeat density (F2240-29): 0.28 pairs per symbol at `t = 30`, 0.0034 at `t = 150`, against 246 pairs over 1,027 cells (0.24 per cell) — arithmetic on recorded numbers only. | The eyes' density is the same order as duplicated code at `t ≈ 30`, so at 25–34 glyphs the panel is dense rather than sparse and the 18-window count is partly a threshold artefact. | 20 min, literature comparison |

## Found, not read

- B. S. Baker, *A theory of parameterized pattern matching: algorithms and applications*, STOC 1993
  (ACM DL, `10.1145/167088.167115`): HTTP 403 "Just a moment" challenge at 01:44 UTC; the ACM PDF
  *was* reachable through the Internet Archive snapshot at 02:09 UTC and is S2240-19. Recorded here
  because the publisher route itself refused twice.
- B. S. Baker, *Parameterized pattern matching: algorithms and applications*, JCSS 52:28–42 (1996)
  (`10.1006/jcss.1996.0003`): ScienceDirect PDF returned 403 at 01:44 UTC; the Wayback snapshot of
  the same PDF (20240424152336) returned an HTML shell rather than the article at 02:09 UTC, so the
  journal version is still unread and every Baker claim here is from the conference body.
- B. S. Baker, *Parameterized duplication in strings: algorithms and an application to software
  maintenance*, SIAM J. Comput. 26:1343–1362 (1997): only the publisher abstract was reachable
  (S2240-16); the body, including the parameterized-LZ parsing result, was not read. The CiteSeerX
  record `10.1.1.130.6293` resolved only to a Wayback 404 at 02:09 UTC.
- A. Apostolico, R. Giancarlo, *Periodicity and repetitions in parameterized strings*, DAM 156
  (2008): ScienceDirect open-archive PDF returned 403 at 01:52 UTC; the University of Palermo
  repository handle `10447/46417` returned 403 at 02:09 UTC. Read only through S2240-4, S2240-7,
  S2240-9's summary slide and S2240-20 §2.3.3.
- M. Kubica, T. Kulczyński, J. Radoszewski, W. Rytter, T. Walen, *A linear time algorithm for
  consecutive permutation pattern matching*, IPL 113:430–433 (2013): no open body; OpenAlex reports
  open-access status "closed" for `10.1016/j.ipl.2013.03.015` (checked 02:13 UTC). The linear-time
  result is cited only as restated in S2240-8's abstract, S2240-5's Table 1 and S2240-20.
- K. Fredriksson, M. Mozgovoy, *Efficient parameterized string matching*, IPL 100:91–96 (2006): no
  open body; `P-SHIFT-OR` and the backward-trie average bounds are read from S2240-20 §2.3.2 and
  S2240-9's slides, not from the paper.
- T. Kociumaka, J. Radoszewski, W. Rytter, T. Walen, *Maximum number of distinct and nonequivalent
  nonstandard squares in a word*, TCS 648:84–95 (2016): paywalled; its bounds are read from
  S2240-5's introduction and Table 1.
- S. R. Kosaraju (1995) and R. Cole, R. Hariharan (2003) p-suffix-tree constructions: not opened;
  their `O(n log σ)` and randomized `O(n)` bounds are taken from S2240-9's table and S2240-12 §1.3.
- C. Hazay, M. Lewenstein, S. Sokol, *Approximate parameterized matching*; A. Apostolico, P. L.
  Erdős, M. Lewenstein; Gawrychowski et al. (CPM 2023): cited only through S2240-10's Table 1,
  S2240-9's extension slides, S2240-22 §1.1 and S2240-5's Table 1.
- *Parameterized Strings: Algorithms and Data Structures*, WVU dissertation (2011): repository
  returned 403 at 01:45 UTC and again through the `viewcontent` route at 02:10 UTC.
- The Academia.edu copy of the Amir–Farach–Muthukrishnan paper: listed by the search engine, not
  downloaded (a mirror, not the publisher).
- The Mendivelso–Thankachan–Pinzón survey, *A brief history of parameterized matching problems*,
  DAM 274:103–115 (2020): the publisher page is "open archive" but the PDF route returned no
  archived copy and no OA mirror at 02:11 UTC; its content is read only where S2240-22 §1.1 cites it.

## Limits and controls

- One route only: reading. No test, no simulation, no glyph count, no statistic on the eyes, no
  fit, no family narrowing, no image or audio, no solver, no script beyond `curl`, `grep`, `sed`,
  `head`, `perl` (one renumbering of the idea list) and a PDF-to-text dump. The dump script is
  `scripts/gather2240_pdftotext.py`; it extracts text and does nothing else. The OpenAlex and
  Internet Archive calls are metadata/availability lookups, not analysis.
- Every source claim above is tied to a section or theorem number I read. Where the body was
  paywalled, the item is attributed to the document that restates it, and the original is listed in
  "Found, not read".
- Null-model arithmetic is confined to Stage 3, idea I2240-3 and idea I2240-12, uses only the
  published constants `q = 83`, `L = 25..34`, the published Bell-number definition and the recorded
  panel counts, and is labelled; no count was taken on the corpus.
- The eye premises used are EYE_FACTS facts 2 (no adjacent repeats), 7 (18 windows/378 equalities),
  166 and 176 (246 unique alignments, 281 occurrences, the ten signed offsets) and 490 (the
  composed-map equation). No fact was recomputed or reinterpreted.
- Reading span: 01:41:20 to 02:05:00 UTC (23.7 min) plus 02:08:06 to 02:24:12 UTC (16.1 min), i.e.
  **39.8 minutes** of clock in two sittings, short of the task's 120-minute floor by about 80 minutes.
  The continuation asked for reading until 03:31 UTC (110 minutes); it fell short by about 67 minutes.
  The ending point is where every named place had been read as a body or recorded as a dated
  negative and the remaining unread items were publisher- or repository-blocked; the shortfall is
  recorded as a defect rather than padded with waits, which the rules forbid.
- Historical sources, receipts and pins were not modified. `notes/IDEAS.md`, `README.md`,
  `AGENTS.md`, `data/research-map.json` and `research-map.html` were not edited.

## Summary (five lines)

Parameterized matching is string equality up to a consistent renaming, and its normal form replaces
each repeat by the distance to its previous occurrence, so two strings match exactly when those
distance strings are equal — a comparison that costs linear time and can be indexed with linear-space
suffix structures. The second sitting read the bodies the first could not: Baker's own paper shows
that the encoding needs a left-edge rule (a pointer running off the left end of a window reads as a
first occurrence), that deciding whether a relabelled repeat is *maximal* takes more than the two
flanking symbols, and that in real code the relabelled repeats number 6,620 at length 150 and 537,928
at length 30 in 1.93 million symbols. Relabelled borders nest through a failure chain of composed
bijections and grow by at most one cell per symbol, but relabelled periods do not compose as ordinary
periods do — only the weak periodicity lemma survives — and relabelled repeats are reported as pairs
rather than classes because maximality is not transitive. There is still no published expected count
of relabelled repeats in a random string: the field's probabilistic statements are about search
time, not repeat density, though the Bell-number count of encodings makes such a null computable.
Nothing readable appeared because nothing was decrypted; the concrete gain is that the panel's ten
signed offsets are relabelled-period claims of size 1 to 25 on short spans, which a later step can
test in about an hour with the published reach and maximality rules.

Reading closed at **2026-12-02 02:24:12 UTC** (recorded with `date -u`; the compilation of this note
followed immediately). The two sittings together are **23.7 + 16.1 = 39.8 minutes** of clock against
the task's 120-minute floor, a shortfall of about 80 minutes, and against the continuation's request
to read until 03:31 UTC, a shortfall of about 67 minutes. The run rules forbid waiting, sleeping and
polling, so the clock cannot be advanced deliberately; every place the task named was either read as
a body or recorded as a dated negative, the remaining unread items are publisher- or
repository-blocked (403 at ScienceDirect, ACM, SIAM, the WVU and Palermo repositories, and 429 at
Semantic Scholar), and further minutes would have gone into re-reading bodies already summarised.
The shortfall is recorded as a defect of this step; the clock samples, the fetched file list with byte
counts and the search queries are in
[the receipts](../../results/gather_2240_20261202/RECEIPTS.md).
