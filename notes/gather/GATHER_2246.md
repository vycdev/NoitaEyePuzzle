# Step 2246 · Latin squares of prime order and local permutation polynomials: what a per-letter rule can and cannot be

Gathering only, lane 2 (cryptography and puzzle design). The clock was started with `date -u` at
**2026-12-02 05:41:19 UTC**. Nothing in this note is a test: no solver, simulation, statistic on the
Eyes, fit or render was run, and no Eye input file was read, hashed or searched. The only arithmetic is
on a source's own criterion (Mollin–Small's quadratic/cubic permutation-polynomial tests, Mullen's
`Z_3` classification, Falcón's `|LP_q| = q!(q−1)!|RLP_q|`, Hulpke et al.'s class counts), on description
lengths at `p = 83`, and on the polynomial form of two *published* construction families. Each such
number is labelled **arithmetic**. The record's own published facts (`EYE_FACTS` 11, 13, 14, 34, 71) are
cited, not recomputed.

Final counts: **29 sources, 50 information items, 13 ideas**; three further rows are named as already
covered by step 2243 and earn no source. Reading ran 05:41:19–06:33:57 UTC — **53 minutes, so the brief's
120-minute reading floor is not met** — and writing plus correction ran from 06:33:57 to the commit. The
split, the `date -u` samples and the reason for the shortfall are in the last section.

## Answer in brief

The published literature closes the axis 2243 left open, and it closes it from the *low* end rather than the
high end. At an odd prime `p`, a LPP of **bidegree (2,2)** — the 9-coefficient, "57-bit" object — is
*exactly* an affine map `a·x + c·y + d` with `a·c ≠ 0`. Two lines from a published criterion give this
(below, F2246-4): a quadratic in one variable is never a permutation over an odd field, so every
`x²`-coefficient function must vanish identically; with it gone the `xy` coefficient is forced to zero by
the same argument one degree down. Hence

* `N(2,2) = p(p−1)² = 558,092 = 2^19.09` at `p = 83` — **arithmetic**, not 2^57.4, because the 9 nominal
  coefficients carry only 3 free ones;
* all 558,092 are isolinear in the sense of Falcón–Gutiérrez–Jiménez Urroz (Falcón et al. 2025, Lemma 4.2:
  `f = h₃(h₁(x)+h₂(y))` with `h₁,h₂,h₃` permutation polynomials), and their per-letter moves
  `M_b: s ↦ a·s + (c·b + d)` pairwise **commute**; each move is an 83-cycle when `a = 1` and otherwise has
  exactly one fixed label with the rest in cycles of length `ord(a) ∈ {2, 41, 82}` (**arithmetic** on
  `82 = 2·41`), so a fixed label is *not* by itself an anomaly — see the correction below;
* so the class is killed outright by the record's two-arrow certificate (`EYE_FACTS` 34: with literal
  copies, `F(G(33)) = 65` while `G(F(33)) = 77`; `EYE_FACTS` 71 repeats it after a nine-glyph trim), with no
  computation at all. The 2243 estimate of 4–6 h for a bidegree-(2,2) count is superseded: it is a theorem.

The second finding is a **correction to how the axis was framed** in 2243 and is the most useful thing here.
"Isolinear" is *not* the same as "commuting moves". A square isotopic to a group table has letter moves of
the form `M_b = h₃ T_{c_b} h₁` (T = translation); the **ratios** `M_b M_{b'}⁻¹ = h₃ T_{c_b−c_{b'}} h₃⁻¹` are
conjugate 83-cycles, but the moves themselves compose as `h₃ T h₁ h₃ T h₁` and do not commute unless
`h₁h₃` is affine. Worked example on a published family (**arithmetic**): for the separate-variable cubic
`x³ + y³` (an LPP at 83 because `gcd(3,82) = 1`), `M_bM_{b'}(s) = s⁹ + 3s⁶b'³ + 3s³b'⁶ + b'⁹ + b³`, which
is asymmetric in `b,b'`. So the whole isolinear class is *not* refuted by noncommutation; only its affine
core is. What survives of the axis is therefore (i) a universal Latin-square condition that is a *falsifier*
(no two moves may agree anywhere: `M_b M_{b'}⁻¹` is a derangement), (ii) the stronger isolinear condition
(each ratio is a **single 83-cycle**, not a product of shorter cycles), and (iii) bidegree (3,3) and above,
where nothing is published at 83 and the count is an explicit small polynomial system. The (3,3) rung is
demonstrably not empty of interest: Gutiérrez–Jiménez Urroz print an explicit non-isolinear bidegree-(3,3)
LPP over `F₅` (F2246-35). At 83 the question is quantitative and open.

Everything else in the reading is negative or bookkeeping. No LPP census exists at any `q > 13`: the
published degree histogram stops at 13 and its authors state that "there is no study on the distribution of
polynomials in `LP_q` with respect to their total degrees". Every published *construction* at odd prime `q`
lands on an already-excluded object: separate variables (isolinear), permutation-group polynomials (a
regular group of order `q`, which at prime `q` is cyclic, hence the group table, hence isolinear; the
published non-abelian families need `q = p²` in even characteristic or `q = p³` in odd), or the maximum-degree
family whose bidegree at 83 is `(81,81)`. Latin squares of order 83 themselves are past every count the
literature has: exact numbers stop at order 11 (where the isotopy-class count is already `2^83.34`), and the
number of squares of order 83 is at least `2^24,790` by the published lower bound — far above the `11,175` bits
it would take to name 27 arbitrary moves, so no "short rule" of this kind compresses anything.

## Stage 0 · What the record already holds (index written before reading for credit)

`git status --porcelain` showed only `generated/gather2246/` (ignored scratch) as new. Searched
case-insensitively across `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and all 114 files under `notes/gather/`.

| Term | Files with hits | What the hit actually is | Theory read? |
| --- | --- | --- | --- |
| `local permutation` | `IDEAS.md`, `gather/GATHER_2243` | 2243's own Stage 5b and its pending rows; nothing else | **partly** — S2243-46 only |
| `Latin square` | `gather/GATHER_2237`, `gather/GATHER_2243` | 2237's sequencing ⇒ complete Latin square (S2237-58, Ollis); 2243 Stage 5b | one row only |
| `quasigroup` | `gather/GATHER_2231`, `gather/GATHER_2243` | a community proof "QUAK < GAK" struck through five days later (F2231-12); 2243's LPP section | one community post |
| `isotop*` | `IDEAS.md`, `gather/GATHER_2243` | `IM7-G01` (2026-10-29, "Latin isotope nonzero-step transducer"), `121:` and `2026-10-10` rows on "isotope palettes" — these are *card-deck isotopes of a cyclic table*, run as encoders, not the quasigroup theory | no |
| `orthogonal array`, `MDS` | none | — | no |
| `bidegree` | `gather/GATHER_2243` | 2243's Stage 5b only | its own estimate |
| `paratop*`, `Steiner` | none | — | no |

Already covered, no source credit this step: **S2243-46** Falcón–Gutiérrez–Jiménez Urroz, *An algebraic
approach to Latin squares of prime power order by local permutation polynomials* (read at intro, §1, §3–5);
**S2243-45** Zieve (MOLS from permutation polynomials); **S2237-58** Ollis, sequencing and complete Latin
squares. The 2243 ideas touching this ground are `2243-LPP22` (bidegree-(2,2) count, 4–6 h, unrun),
`2243-FIXCENSUS` (fixed-label census, 60–90 min, unrun), `2243-TRANSPOSE` (complete mappings have no 2-cycle)
and `2243-GROUPAUDIT`. The corner was **not** covered: no LPP paper other than S2243-46 had been read, no
quasigroup-cipher attack had been read, and no Latin-square enumeration or transversal source had been read.

## Stage 1 · The LPP literature: definition, degree bounds, existence at 83

**Definition** (Mullen 1980a; Gutiérrez–Jiménez Urroz; Hasan–Kumar, who restate it): `f ∈ F_q[x₁,…,x_n]` is a
*local permutation polynomial* if for every `i` and every choice of the other coordinates,
`f(…)` is a permutation polynomial in `x_i`. In two variables this is exactly "each row and each column of
the `q × q` table is a permutation", i.e. a Latin square (Mullen 1980a: "the number of local permutation
polynomials over `Z_p` equals the number of Latin squares of order `p`"; the same equivalence is Lemma 3.20 of
the Cantabria dissertation and Theorem 2 of Falcón's talk). Mullen's own route is coefficient conditions:
his (C1) is `a_{0,p−1} = 0` and `Σ_i a_{i,p−1} = 0`, because **no permutation over `Z_p` has degree `p−1`**;
(C2) is the power-sum system for the `p−1` differences `k_{0j} − k_{00}`; and the body of the proof shows
that for fixed `i` the values `t_{ij} = f(i,j) − f(i,0)` are distinct, and for fixed `j` the values
`s_{ij} = f(i,j) − f(0,j)` are distinct. That pair of distinctness statements *is* the Latin-square
condition, and it is the source of everything in Stage 2 below.

**Degree bounds.** Diestelkamp–Hartke–Kenney (2004): the total degree of an LPP of order `s` is at most
`2s − 4`, and the bound is sharp; the degree is at most `s − 2` for "Latin squares having a particular form",
which "implies that circulant Latin squares of prime order `p` correspond to local permutation polynomials
having degree at most `p − 2`"; and they discuss "a special case of circulant Latin squares whose local
permutation polynomial is linear in both variables". At 83: `2s − 4 = 162` and `p − 2 = 81` (**arithmetic**).
The `n`-variable version, `deg ≤ n(q−2)`, is Proposition 1 of Gutiérrez–Jiménez Urroz (2023) and is quoted
as such by the 2023 maximum-degree paper; that paper proves LPPs of degree exactly `n(q−2)` exist for every
`n` and every prime power `q > 3` (Theorem 6), with an explicit two-variable construction
`P = x^{q−2} + y^{q−2} + Σ_{k=0}^{q−2}(x^{q−2}+y^{q−2})^k`, which at 83 has **bidegree (81,81)**. Mullen's
1981 note (cited by Falcón et al.) gives the `deg < 2q−1` normal form that S2243-46 uses.

**Counts.** `N_q(d)` (number of LPPs of total degree `d`) is tabulated for `q ≤ 13` (S2243-46, Tables 1–2),
and the paper says plainly that the distribution of LPPs by total degree has not been studied. Nothing is
tabulated at 83, or at any `q > 13`. The one self-consistent small case in that table is the *reduced*
column for `q = 5`, degrees `1, 3, 5, 6` with counts `1, 0, 19, 36`, summing to `56 = |RLP₅|` because
`|LP₅| = 5!·4!·56 = 161,280` = the number of Latin squares of order 5 (Falcón's Lemma 3.3, **arithmetic**).
That column therefore says there is **no reduced LPP of order 5 of degree 2 or 4**. The `|LP₅,d|` column in
the same table sums to `161,200`, eighty short of `161,280`; degree 1 is `80` by direct count and degree 2
is `0` by F2246-4, so the missing eighty sits in one of degrees 3, 5, 6. I record that as an extraction error
in my PDF, not as a claim about the paper.

**The only worked census that exists.** Falcón's talk gives the complete picture at `q = 4`, and it is the
sharpest available contrast. `LPP(3) = {ax + by + c : a,b ≠ 0}` — twelve polynomials, exactly the affine class
of F2246-4 with `p = 3`. `LPP(4) = S₁ ⊔ S₂` with `|S₁| = 144` and `|S₂| = 432`, total 576 = the number of
Latin squares of order 4; `S₁` is exactly the isolinear class and `S₂` the non-isolinear one, and every
non-isolinear polynomial at `q = 4` has degree 4 with the `x²y²` term present, i.e. bidegree (2,2)
**arithmetic** on the published sizes. The standard example is Diestelkamp's
`x²y² + x²y + xy² + xy + x + y` (degree `4 = 2(q−2)`), which lives in characteristic 2 — precisely where
F2246-4's quadratic step fails, since over a field of characteristic 2 a quadratic *can* permute. So the
literature's only low-bidegree non-affine LPPs are even-characteristic, and the odd-prime collapse is not in
tension with them.

**Published families of constructions, and what each gives at prime 83.** This is the decisive part, because
it is what a "short hidden rule" story would have to use:
1. *Separate variables*, `h₁(x) + h₂(y)`: isolinear by Lemma 4.2 of S2243-46, hence isotopic to the cyclic
   table. At 83 this includes the trivially-existing cubic `x³ + y³` (an LPP because `gcd(3, 82) = 1`),
   whose bidegree is `(3,3)`, total degree 3.
2. *Permutation-group polynomials* (Gutiérrez–Jiménez Urroz; Hasan–Kumar; the 2026 enumeration paper): the
   `q`-tuple of moves is required to be a **subgroup** of `S_q`, and the `e`-Klenian family is a regular
   (fixed-point-free) abelian subgroup of order `q`, generated by two commuting permutations of orders `ℓ`
   and `t` with `ℓt = q`. At prime `q` this forces `ℓ = q, t = 1`: a single `q`-cycle, i.e. the cyclic group
   of order `q`, i.e. the group table. At prime `q` that table is necessarily the additive one, `x + y`, so
   the square is isolinear — the two notions *coincide only because 83 is prime* and there is exactly one
   group of that order (at `q = 4` they do not: all 576 LPPs are `e`-Klenian, yet only the 144 isotopic to
   `x+y` are isolinear, the other 432 being isotopic to `Z₄`). The non-abelian families that do exist need
   `q = p³` (nonzero commutator: the 2026 paper's `αβ = β^{p²−p+1}α`), and `q = p²` for another family
   (Hasan–Kumar 2024). **No published permutation-group family is non-abelian at a prime order.**
3. *Maximum degree*: bidegree `(q−2, q−2) = (81,81)` at 83.
4. *Explicit non-isolinear witnesses exist at small odd primes.* Gutiérrez–Jiménez Urroz give, in the `F₅`
   section, six `e`-Klenian subgroups producing 720 `0`-Klenian polynomials and 17,280 LPPs equivalent to
   them — against 161,280 Latin squares of order 5, so about 10.7 % of order-5 LPPs are group-derived
   (**arithmetic** on their figures). Their Example 22 then writes down an LPP over `F₅` in the *other*
   isotopy class, with total degree 6 and bidegree (3,3):
   `f = 2x³y³ + 2x³y² + 3x²y³ + 2x³y + 2xy³ + x²y + 2xy² + 2xy + x + y`. So the bidegree-(3,3) class is
   provably non-empty of non-isolinear members at an odd prime. Nothing analogous is published at 83, and
   Example 21's construction is a random search over tuples, not a rule.

So the literature has no explicit non-isolinear LPP of small bidegree at a large prime, and the only
published *typed* constructions at prime order are isolinear. That is the documented absence Stage 1 asked
for. The Lee–Ko problem (Lee–Ko 1994, *Com. Korean Math. Soc.* 9, 539–545; primary not obtained — see
"Found, not read") is stated inside S2243-46 as Problem 4.1: exhibit a polynomial in `LP_q` that cannot be
built from a separate-variables polynomial by the two published products (`f[g,h] = f(g(x),h(y))` and
`g∘f`). Proposition 4.1 of that paper proves the answer is *exactly* the non-isolinear polynomials, and
Proposition 4.2 shows every LPP over `F₂`, `F₃` is isolinear. At 83 the non-isolinear class is everything
outside one isotopism class, so the Lee–Ko question is a *construction* problem, not an existence one.

**One more primary.** Mullen 1980b does the three-variable case: conditions (C1)–(C14), "the number of
reduced Latin cubes of order `p` equals the number of coefficient sets satisfying the conditions", and there
is exactly one reduced Latin cube of order 3. This matters only as the ternary analogue: a rule read as
`f(letter, previous, next)` is a Latin cube of order 83, with `83³ = 571,787` cells and the same
no-two-slices-agree property, i.e. a strictly larger object than the square.

## Stage 2 · Latin squares of order 83: what is known, what is not, what a per-letter move is forced to be

**Known.** Existence is trivial (the cyclic table). Reduction is free: every LPP is principal isotopic to a
reduced one (S2243-46 Prop. 4.3), and `|LP_q| = q!(q−1)!|RLP_q|` (Lemma 3.3). The exact number of Latin
squares, of reduced squares, of main classes and of isotopy classes is known only to order 11 (Hulpke–Kaski–
Östergård 2011, quoting McKay–Wanless for order 11): main classes `2,036,029,552,582,883,134,196,099`;
isotopy classes `12,216,177,315,369,229,261,482,540 ≈ 2^83.34` (**arithmetic** on their figure); quasigroup
isomorphism classes `19,464,657,391,668,924,966,791,023,043,937,578,299,025`. Small orders, directly
(Cameron's tables): isotopy classes `1, 1, 2, 2, 22, 564, 1,676,267, 115,618,721,533,
208,904,371,354,363,006` for `n = 2 … 10`; main classes `1, 1, 2, 2, 12, 147, 283,657, 19,270,853,541,
34,817,397,894,749,939`. Two consequences worth stating: at order 5 there are **two** isotopy classes, so
non-isolinear LPPs exist at an odd prime and need no construction; and at order 83 the class count is
unknown but the number of squares is roughly `(cn)^{n²}`.

**Unknown at 83.** Every one of those counts; the number of transversals of the cyclic table; every
critical-set size; the isotopy class of any given square you might fit. The number of transversals through an
entry of the cyclic square, `z′_n`, is known only to `n = 25` (Wanless's survey lists `z′_{1..25}`), there
are "not even good estimates" for general `n`, and Vardi's conjecture that `c₁ⁿn! ≤ z_n ≤ c₂ⁿn!` is open on
the lower side. Group-table theory does settle the neighbouring question for odd order: with `G` of odd order the Sylow
2-subgroups are trivial, and the Hall–Paige step from that to a transversal is *known for soluble groups*
(so for `Z₈₃` it is a theorem, not a conjecture); by Wanless's Theorem 7 one transversal then gives a
decomposition into `|G|` disjoint transversals, i.e. an orthogonal mate.
Ryser's conjecture (every square of odd order has a transversal) is known only for `n ≤ 9` and is *false* in
its stronger "every entry lies in a transversal" form for every `n > 3` (Wanless Theorem 4).

**Structure of a random square of order 83.** Gill–Mammoliti–Wanless (2024) prove that with high probability
a uniformly random Latin square has no proper subsquare of order larger than `n^{1/2}log^{1/2+ε}n` — at 83,
of order about 9–20 (**arithmetic** on their bound). They also record McKay–Wanless's result that most
squares contain many intercalates — the sharp form, due to Kwan–Sah–Sawhney, is that a random square has
`(1−o(1))n²/4` of them, i.e. about `1,722` at order 83 (**arithmetic**) — and (Cavenagh–Greenhill–Wanless,
Theorem 9 of S2246-19) that a random square's first two rows contain a *row cycle* of length at least
`n^{1/2}log^{1−ε}n`. A "row cycle" is a minimal `2 × k` Latin subrectangle — that is,
exactly a cycle of the permutation relating two rows. And McKay–Wanless (2005) bound the proportion of
order-`n` squares with a non-trivial autoparatopy group by `n^{−3n²/8+o(n²)}`, which at 83 is below
`2^{−16,469}` (**arithmetic**). So a fit of order 83 that displays *any* symmetry is displaying either the
footprint of the rule that produced it or an astronomically unlikely coincidence — but note the converse is
not useful: "27 letters are 27 rows of one square" implies no symmetry whatever.

**What a per-letter rule read as one square is forced to do.** The published tuple dictionary is the cleanest
statement (Gutiérrez–Jiménez Urroz, Lemma 7, restated as Lemma 2.1 of Hasan–Kumar 2024): bivariate LPPs over
`F_q` correspond bijectively to `q`-tuples `(β₀,…,β_{q−1})` of permutations of the `q` labels with

> `β_i⁻¹β_j` has **no fixed point** for every `i ≠ j`, and `f(x, β_i(x)) = c_i`.

Read as moves on a label set, this is:

1. **No two letter-moves agree anywhere.** If `M_b(s) = L[s,b]` are the moves, then
   `M_b M_{b'}⁻¹` is a derangement for `b ≠ b'`, equivalently `M_b(s) ≠ M_{b'}(s)` for every label `s`.
   Both forms are naming-invariant (relabelling carries equalities to equalities and fixed points of a
   conjugate to fixed points). This is exactly the published tuple condition, and Cameron's encyclopaedia
   page states the matching extremal theorem: a set of permutations pairwise agreeing in no position has at
   most `n` members, "and equality is attained precisely by the set of rows of a Latin square". So "one
   square" *is* the extremal case of the no-agreement condition, and the full 83 rows are also **sharply
   transitive** (exactly one row carries `i` to `j`). At the level of a single label the only content is the
   pairwise condition: a single move is an arbitrary permutation, and a move **may** fix a label (in the
   affine square `L[i,j] = 2i + j` the move for letter `b` fixes the label `−b`). With only 27 letters, only
   the "at most one" half of sharp transitivity is available.
2. **The move set is a group iff the square is a group isotope.** If the square is a group table
   `L[i,j] = i·j` then `M_b M_{b'}⁻¹(x) = x·b'⁻¹b` is again a move, so the moves (with the identity row)
   form the right regular representation, of order 83, hence `C₈₃`. Conversely a move set closed under
   composition and cancellation gives `L[i,j] = M_j(i)` with `{M_j}` a regular group — a Cayley table.
3. **Isolinear does not mean commuting.** For `f = h₃(h₁(x)+h₂(y))`,
   `M_b = h₃ T_{c_b} h₁` with `c_b = h₂(b)`, so `M_b M_{b'}⁻¹ = h₃ T_{c_b−c_{b'}} h₃⁻¹`, a conjugate
   translation — hence a **single 83-cycle**, not merely a derangement — but
   `M_b M_{b'} = h₃ T_{c_b} (h₁h₃) T_{c_{b'}} h₁`, which commutes with its reverse when `h₁h₃` is affine and
   need not otherwise. So the isolinear class gives a *stronger* ratio condition and a *weaker* commutation
   condition than 2243's summary implies.
4. **The commuting core is "affine in one variable".** Writing `f = h₃(h₁(x)+h₂(y))`, `h₃` affine makes `f`
   separate-variable, `α(h₁(x)+h₂(y)) + β`, and then the moves are `M_b = αh₁(s) + c_b`, which commute iff
   `h₁` is affine too. Bidegree (2,2) is exactly the case where all three are affine (F2246-4), and it is the
   only case in which the degrees in *both* variables are bounded. Even then a move is an 83-cycle only when
   the product of the two slopes is 1, and otherwise it has one fixed label plus cycles of length
   `ord(αγ) ∈ {2, 41, 82}`.
5. **Cycle types are constrained only in the affine core**: a move is either the identity, an 83-cycle, or
   `1` fixed label plus `82/ord(a)` cycles of length `ord(a) ∈ {2, 41, 82}` (**arithmetic** on
   `82 = 2·41`). Outside the affine core no cycle type is forced.

## Stage 3 · Quasigroup and Latin-square ciphers, and their published attacks

**The classical ancestry, which is the same object.** Shcherbacov's §2 points out that the Trithemius cipher is a
`26 × 26` array "arranged in a Latin square" whose "different rows … are used for enciphering various letters
of the plaintext in a manner prescribed by the keyword", and that Schaufler's dissertation asked for the
minimum plaintext/ciphertext needed to break Vigenère — "the minimum number of entries of the particular
Latin square which would determine the square completely" — a question that "has re-arisen as the problem of
determining of so-called critical sets". So the record's model is Vigenère/Trithemius with the square kept
secret: the per-letter rule is one row, and the key is the square. Everything below is that statement made
quantitative.

**The model that matches the record exactly.** Shcherbacov's survey gives the standard construction
("Algorithm 3.1", Markovski–Gligoroski–Bakeva lineage): with a quasigroup `(A, ·)`, a leader `l` and
plaintext `u₁…u_k`, the ciphertext is `v₁ = l·u₁`, `v_i = v_{i−1}·u_i`; decryption is
`u₁ = l\v₁`, `u_i = v_{i−1}\v_i`. The map applied at each position is `s ↦ s·u_i`, i.e. **the row (or column)
of the Latin square indexed by the plaintext letter, applied to the running state** — precisely "a per-letter
move read as one row of a square", with feedback. The ternary generalisation (`v_i = β(u_i, v_{i−2}, v_{i−1})`)
is the Latin-cube analogue.

Two architectures use this one object and are easy to conflate, so state them apart. **(i) Feedback.** The
state is the previous output and the plaintext letter selects the column: `v_i = v_{i−1}·u_i`, so the
per-letter map is `M_b: s ↦ f(s,b)` — the family of *columns*, one per letter. This is what "one permutation
per letter" means, and it is what a per-window relabelling would be. **(ii) Complete mapping.** The plaintext
symbol is the row and one fixed rule `g` selects the column: the ciphertext map is `x ↦ f(x,g(x))`, which is
a permutation exactly when `g` is a complete mapping of the square (F2246-42). The published LPP theorems
about complete mappings (F2246-40) are statements about (ii). They transfer to (i) after transposing the
square — the `(1,2)` parastrophe — and transposition preserves both the LPP property and the degrees, since
`f(y,x)` is an LPP whenever `f(x,y)` is; the transfer is exact only when the square is the additive one,
because F2246-40 is a statement about `f(x) + x` in the field.

**Attacks, with assumptions and data needs.**

* *Known plaintext is a table-entry oracle.* The decryption formula `u_i = v_{i−1} \ v_i` is the statement that
  each ciphertext symbol, given its predecessor, names the column used — so a known plaintext symbol plus the
  running state reads off **one entry of the square** directly: `v_{i−1} · u_i = v_i`. No search is involved;
  1,027 known symbols would give at most 1,027 of the 6,889 entries (**arithmetic**), i.e. at most 15 % of the
  square, and by F2246-22 the smallest critical sets at order 83 start at 96 entries and are constructive
  from 1,723.
* *The plain version is broken outright.* Shcherbacov records that Vojvoda cryptanalysed Algorithm 3.1 and
  "showed that this cipher is not resistant relatively to chosen ciphertext attack, chosen plaintext attack
  and ciphertext-only attack". No assumption beyond the construction.
* *The best-known hardware design fell to period analysis.* Edon80 (four quasigroups of order 4 per
  e-transformer, key selecting them) was broken by Hell–Johansson (ASIACRYPT 2007) with a key-recovery attack
  of "around 2⁶⁹ simple operations for a keystream of similar length", using the published analysis of
  keystream periods; later write-ups put the same attack at `2⁷²` without the designers' `2⁴⁸`-bit cap and
  `2⁶⁹` with it. The structural weakness is *small order plus key-determined tables*, not the quasigroup idea
  as such.
* *Isotopy collapses the key space.* Vojvoda and Sýs showed (SASC '07, via Grošek–Sýs) that all 64 quasigroups
  available to Edon80's e-transformers are isotopic to `(Z₄, +)` and polynomial over `GF(2²)`, so "one
  polynomial is enough to describe e-transformers". Grošek–Sýs give the isotopy-testing algorithm and its
  cost, and note that for `n ≤ 7` two squares are isotopic iff they have the same determinant, which fails at
  `n = 8`.
* *Image ciphers on Latin squares/cubes are broken by chosen plaintext, repeatedly, for a structural reason.*
  Huang et al. (2021) list "four fatal vulnerabilities" in a Latin-cube confusion–diffusion–confusion
  cryptosystem; the recurring cause across this literature is that the square/cube is generated independently
  of the plaintext, so equivalent keys exist and the diffusion layer is periodic. Data need: chosen
  plaintext–ciphertext pairs, a constant number or a small multiple of the resolution.
* *How much known material determines a square.* The critical-set literature is the right frame: a critical
  set of a Latin square of order `n` is a partial square with a unique completion. Published bounds
  (Shcherbacov; Bean's thesis): `scs(n) ≥ ⌊(7n−3)/6⌋` for `n > 20` and `scs(n) ≥ n+1` for `n ≥ 5`;
  critical sets exist for every size from `⌈n²/4⌉` to `⌊(n²−n)/2⌋` (except `n²/4+1` for even `n`). At 83
  that is `96 ≤ scs(83) ≤ 1723`, with the constructive spectrum `[1723, 3403]` (**arithmetic**). Bean also
  records that the smallest critical sets occur "only in the back-circulant Latin squares" for small orders —
  and the back-circulant square `{i+j}` is exactly the cyclic-group table, i.e. the isolinear one. So the
  easiest square to pin from few entries is the one the record already excludes. The secret-sharing literature
  has the matching vocabulary (Shcherbacov §10, quoting the Youden-square work): the part of the square that
  no subset of a critical set can reach is called its *strongbox*, and that is exactly where a secret can
  live. In those terms the record's 1,027 glyphs are a partial square whose strongbox is everything the
  overlap structure does not force.
* *One-time pad as the degenerate case.* Cameron's encyclopaedia entry gives the other end: with a uniformly
  random key string, `z_i` = the entry at row `p_i`, column `k_i` of *any* Latin square is a one-time pad, and
  the square then carries no security at all — all of it is in the key. A per-letter Latin-square rule is
  exactly the opposite design: the square is the key, and the key is enormous.

**Cost of deciding two squares are isotopic** (needed for any "the rule is one isotopy class" claim):
Miller's generator-enumeration bound `n^{log n}` (1978) is still the worst case, `83^{log₂83} ≈ 83^{6.38} ≈
2^{40.6}` steps (**arithmetic**); Gill–Mammoliti–Wanless (2024) give average-case polynomial canonical
labelling, with time `n^{log₂ n − log₂ ℓ(L) + 3}` where `ℓ(L)` is the longest row cycle, so the *short*
row cycles — the regime the record's short chains suggest — are exactly the slow case. Grošek–Sýs's variant
has the same worst case but a cheap `O(n³)` necessary condition that separates non-isotopic pairs in most
cases up to order 8 (failure probabilities below `4.3·10⁻³`, `3.15·10⁻⁵`, `3·10⁻¹⁰` at orders 6, 7, 8).

## Stage 4 · Predictions and costs (no test run)

Targets, in the order a reader would try them.

| Description | What it is at `p = 83` | Prediction for the 18 certified relabellings | Fixed-label / cycle consequences | Cost of a test |
| --- | --- | --- | --- | --- |
| Bidegree (2,2) | **Exactly** `a·x + c·y + d`, `a,c ≠ 0`; `558,092 = 2^19.09` rules (F2246-4) | all completed moves pairwise **commute** | 83-cycle if `a=1`, else one fixed label plus cycles of length `2, 41, 82` | **zero** — theorem; refuted by `EYE_FACTS` 34/71 if the retained spans are literal copies |
| Affine in one variable (`h₁` and `h₃` affine, `h₂` arbitrary) | `f = h₃(h₁(x)+h₂(y)) = αγx + αh₂(y) + const`: linear in `x`, arbitrary in `y`, so no bidegree bound | moves **commute** (Stage-2 item 4) | 83-cycle iff the slope product is 1, else one fixed label plus cycles of length 2, 41, 82 | **zero** — theorem |
| Separate-variable cubic `x³+y³` | an LPP (gcd(3,82)=1), bidegree (3,3), degree 3 | moves **do not commute** (`s⁹+3s⁶b'³+…` vs `b³`), so this sub-family is bytes-compatible with fact 34 | cycle type `1¹82¹` (order 82) for every move | 10 min arithmetic; already done here |
| Bidegree (3,3) | `16` coefficients, `2^102` nominally; contains all separate-variable cubics (`≈3.94·10⁹ ≈ 2^31.9` distinct rules after the 83-fold constant shift, **arithmetic**), and at `q = 5` it contains an explicit **non-isolinear** member (F2246-35), so the class is not empty of interest | nothing forced beyond the ratio-derangement condition | nothing forced | solve `≈14` polynomial identities in `16` unknowns over `F_83` (the `x`-side cubic criterion gives 7 coefficient equations of degree ≤ 6; the `y`-side mirrors it; plus a non-vanishing condition on a cubic in `b`); Gröbner/SAT, half a day; then one isolinearity check per solution |
| General LPP | `deg ≤ 162`, bidegree `(81,81)`; `|LP₈₃| = 83!·82!·|RLP₈₃| ≥ 2^821` from Lemma 3.3 alone, and equal to the unknown number of Latin squares of order 83, which is `≥ 2^24,790` (published lower bound) | only the pairwise-derangement condition | nothing forced | naming the square: no compression at all; the isotopy-class count at order 11 alone is `2^83.34`, and a fit of order 83 is `2^−16,469` unlikely to show any symmetry |
| Permutation-group / `e`-Klenian | at prime 83: cyclic `C₈₃`, i.e. the group table | commuting, as in row 1 | 83-cycles | zero |
| Latin *cube* (ternary rule) | `83³ = 571,787` cells; Mullen's (C1)–(C14) | no-two-slices-agree, same as the square but stronger | none known | strictly larger than the square; not worth a test before the square question is settled |
| Row-Latin square (rows permutations, no column condition) | the null model: 27 arbitrary moves | nothing | nothing | `27·log₂83! = 11,175` bits; this is what a "rule" must beat |

The single strongest *new* falsifier in this table is free and needs no model at all: **under any "one Latin
square" reading, no two letter-moves may agree at a label** (`M_b(s) ≠ M_{b'}(s)` for `b ≠ b'`, all `s`);
a single move fixing a label is legal and proves nothing. If two certified maps of the record, on sites whose
copy arrows are certified rather than trimmed, carry the same label to the same place from the same input,
the whole axis dies at once — including every LPP description, at every bidegree. That is `I2246-1` below.
The second cheapest is the *ratio* test, which separates the isolinear class from generic LPPs (`I2246-2`).

## Stage 5 · MOLS, orthogonal arrays and MDS: only where they fix a bound

The relevant published chain is short. `N(n) ≤ n−1` always, and `N(q) = q−1` for every prime power `q`
(Mariot's survey; Gutiérrez–Jiménez Urroz Theorem 35, with the explicit family `L_α(i,j) = i + αj`,
`α ∈ F_q*`). A set of `k` MOLS of order `N` is equivalent to an orthogonal array `OA(k+2, N)` (Mariot), and
`OA`s of that shape are the MDS codes of distance 3, so the whole line is one bound wearing three names. At
83 the maximum, 82, is attained, and the extremal object is the affine family — so "letters index
pairwise-orthogonal squares" is *possible* at 83 (it is impossible at even order in the cyclic case by
Maillet's theorem, and the general maximum for non-prime-power orders is open) but its canonical realisation
is again abelian. Orthogonality adds no non-abelian option. Two companion facts: an orthogonal mate exists for
the odd-order group table (Wanless Theorem 7 plus Hall–Paige), and every `e`-Klenian polynomial over odd `q`
has a companion that is itself an LPP (Gutiérrez–Jiménez Urroz Theorem 37) — but the general question
"which LPPs have an LPP companion" is stated as open by Hasan–Kumar. The MDS-code form of the same bound is
read at lecture-notes level (S2246-28: the Singleton bound, "an MDS code is an orthogonal array of strength
`t = n−d+1` with `λ = 1`", the `λ = 1` Bush bound `k ≤ v+1`, and Reed–Solomon attaining it); Ball's theorem,
the MDS conjecture for prime fields, is not read and is not needed — the OA form already gives the bound.

## Stage 6 · Lane 2's not-yet-visited list, and the best references met

Lane 2's list after 2246 (`~/eyeloop/RESEARCH_STATE.md`): "the unread univariate algebra primaries (the rank-2
primary and the unread complete-mapping classifications), then any quasigroup-cipher attacks left open".

* The **quasigroup-cipher attacks** half is now done: Vojvoda's break of the `e`-transformation, Hell–Johansson
  on Edon80, the Latin-square/Latin-cube image-cipher cryptanalyses, the isotopy-collapse observation, and the
  critical-set bounds.
* The **univariate rank-2 primary** and the **complete-mapping classification** were also read, because the
  brief puts them on this list: Oliveira–Brochero Martínez (S2246-26) give the sharp rank-2 weight bound and
  the explicit rank-2 shape, and Işık–Topuzoğlu–Winterhof (S2246-27) give the complete-mapping dichotomy
  `L(f) ≥ ⌊(q+5)/2⌋` or `Crk(f) ≥ ⌊q/2⌋`, which is the primary behind 2243's "44 points or rank 41". So the
  list's first item is discharged too, at the level of the two papers that carry the results.
* The most promising references met, and followed up inside this step rather than deferred: Mollin–Small's
  quadratic and cubic criteria (now read in the original, S2246-23 — they are the engine of F2246-4) and
  Niederreiter 1970's degree-≤2 classification (now read, S2246-24 — it is an independent route to the same
  collapse, and its rank criterion is I2246-10). Still unread and still worth a later visit: Dénes–Keedwell's
  quasigroup and transversal chapters, the Handbook of Combinatorial Designs chapters, Ball's MDS bound, the
  Lee–Ko 1994 primary, and Mullen's 1981 prime-power note. The two most useful *new* references met and not
  yet followed are the critical-set literature (I2246-5) and Gill–Mammoliti–Wanless's canonical labelling
  (the row-cycle cost formula, I2246-6/I2246-7).

## Table A · Sources

Every row was read; "what it contains" is the test of that. "Depth" says which parts. S2243-n rows are
already credited and earn nothing here.

| # | Source | Depth | What it contains |
| --- | --- | --- | --- |
| S2246-1 | G. L. Mullen, *Local permutation polynomials over Z_p*, Fibonacci Quart. 18(2) (1980) 104–108 | full text (OCR) | the LPP definition over `Z_p`; the count identity "number of LPPs = number of Latin squares of order `p`"; conditions (C1)–(C2) with the degree-`p−1` vanishing; the distinctness lemmas for `t_{ij}` and `s_{ij}`; the complete `Z_3` classification (12 polynomials, `a₁₁ = 0`) |
| S2246-2 | G. L. Mullen, *Local permutation polynomials in three variables over Z_p*, Fibonacci Quart. 18(3) (1980) 208–214 | full text (OCR) | definition in three variables; conditions (C1)–(C14); "the number of reduced Latin cubes of order `p` equals the number of coefficient sets"; exactly one reduced cube of order 3 |
| S2246-3 | W. S. Diestelkamp, S. G. Hartke, R. H. Kenney, *On the degree of local permutation polynomials*, JCMCC 50 (2004) 129–140 | publisher abstract (verbatim) | total degree ≤ `2s−4`, sharp; degree ≤ `s−2` for a particular form, hence circulant prime-order squares have degree ≤ `p−2`; a special circulant case is linear in both variables |
| S2246-4 | J. Gutiérrez, J. Jiménez Urroz, *Local permutation polynomials and the action of e-Klenian groups*, arXiv 2205.00151 (FFA 2023) | §1–4 selected | the `q`-tuple ↔ LPP correspondence; `e`-Klenian subgroups as regular abelian groups of order `q` generated by commuting `α,β` with `ℓt = q`; degree `n(p−2)` constructions (Thm 4); `N(q) = q−1` MOLS (Thm 35); complete MOLS from companions (Thm 36); companion existence for odd `q` (Thm 37) |
| S2246-5 | J. Gutiérrez, J. Jiménez Urroz, *Permutation and local permutation polynomials of maximum degree*, arXiv 2308.01258 | full text | `deg ≤ n(q−2)` (their Prop. 1); LPPs of degree exactly `n(q−2)` exist for all `n`, `q > 3` (Thm 6), with the explicit two-variable `x^{q−2}+y^{q−2}+Σ` construction; their Conjecture 1 |
| S2246-6 | S. U. Hasan, H. Kumar, *Local permutation polynomials and their companions*, arXiv 2408.03382 | §1–2, family statements | Lemma 2.1 (LPP ↔ permutation polynomial tuple, `f(x,β_i(x)) = c_i`, `β_i⁻¹β_j` fixed-point-free); Lemma 2.2 (the `e`-Klenian tuple); three new even-characteristic families; equivalence of LPPs under `σ∘β_i∘λ`; "the classification of multivariate permutation polynomials of degree ≥ 3 remains open" |
| S2246-7 | S. U. Hasan, R. Kaur, H. Kumar, *Bivariate local permutation polynomials, their companions, and related enumeration results*, arXiv 2502.15647 | intro, §4–5 | two new permutation-group families of arbitrary characteristic with explicit companions; exact enumeration of `e`-Klenian polynomials; `q!` equivalent group polynomials per `e`-Klenian one; the open problem of classifying subgroups of order `q` with no fixed points |
| S2246-8 | S. U. Hasan, R. Kaur, H. Kumar, *Enumeration of certain permutation group polynomials*, arXiv 2608.28118 (2026) | intro, main theorems | a new odd-characteristic permutation-group family with companion, whose group is non-abelian of order `p³` (`αβ = β^{p²−p+1}α`); complete enumeration of the earlier families |
| S2246-9 | R. M. Falcón, *Study of symmetries of Latin squares by local permutation polynomials* (talk, 5th Pythagorean conference, 2025) | full slide text | the algebraic sets defining `PP(q)`; the `LP(q) ↔ L(q)` theorem attributed to Mullen 1980; `PP(2)`, `PP(3)`, `PP(4)` normal forms; the LPP coefficient count `q²` |
| S2246-10 | I. M. Wanless, *Transversals in Latin squares* (survey; QRS 15 (2007) 169–190, arXiv 0903.5142) | §1–4, §5–6, tables | Maillet's `q`-step theorem (no transversals when `q` odd, `m` even); Ryser/Brualdi–Stein conjectures and their state; Theorem 4 (an entry in no transversal, all `n > 3`); Theorem 7 (one transversal ⇒ decomposition); Hall–Paige equivalence and its five propositions; `z_n`, `z′_n` values to 25 and Vardi's conjecture; `k`-plexes with Theorems 12–14; the covering-radius formulation of the transversal conjectures, with `S_n` under Hamming distance |
| S2246-11 | A. Hulpke, P. Kaski, P. R. J. Östergård, *The number of Latin squares of order 11*, Math. Comp. 80 (2011) 1197–1219 (arXiv 0909.3402) | intro, Theorem 1, §1.1 | isotopy classes `12,216,177,315,369,229,261,482,540`; main classes `2,036,029,552,582,883,134,196,099`; quasigroup isomorphism classes; "the exact number is known only for `n ≤ 11`"; small-order main-class counts 1,1,1,1,2,2,12,147,283657 |
| S2246-12 | V. A. Shcherbacov, *Quasigroups in cryptology*, arXiv 1007.3572 | §2–4, §9, §11 | Algorithm 3.1 (`v_i = v_{i−1}·u_i`) and its ternary generalisation; Vojvoda's chosen/known/ciphertext-only break; critical-set definition, survey of bounds and the `[n²/4, (n²−n)/2]` spectrum; row-Latin-square cryptosystems (public key, RSA analogue, signature); the `n!·(n−1)!·…·1!` lower bound for the number of quasigroups of order `n`; the Hamming-distance results of §15 |
| S2246-13 | O. Grošek, M. Sýs, *Isotopy of Latin squares in cryptography*, Tatra Mt. Math. Publ. 45 (2010) 27–36 | full text | isotopy-testing algorithm of Miller's worst-case complexity with an `O(n³)` necessary condition; the determinant criterion for `n ≤ 7` and its failure at 8; all 64 Edon80 quasigroups isotopic to `(Z₄,+)` and polynomial over `GF(2²)`; the zero-knowledge protocol and why it is impractical |
| S2246-14 | L. Mariot, *A survey of Latin squares, orthogonal arrays and their applications to cryptography* (slides, 2016) | full slide text | `N(q) = q−1` at prime powers with the `L_α(i,j) = i+αj` construction; `s ≤ N−1`; `k`-MOLS ⟺ `OA(k+2,N)`; secret sharing from MOLS; Euler/Tarry/Bose–Shrikhande–Parker |
| S2246-15 | R. W. Bean, *Critical sets in Latin squares and associated structures* (PhD thesis, Queensland 2001, arXiv 2606.12996) | §2.6, §3.5, ch. 6 | `scs(n) ≥ ⌊(7n−3)/6⌋` for `n > 20`, `≥ n+1` for `n ≥ 5`; `lcs` bounds; the size spectrum theorem; the smallest critical sets occur in back-circulant squares; intercalate-rich vs intercalate-poor trade |
| S2246-16 | M. Hell, T. Johansson, *A key recovery attack on Edon80*, ASIACRYPT 2007, LNCS 4833, 568–581 | publisher abstract (verbatim) | key recovery at "around 2⁶⁹ simple operations for a keystream of similar length"; Edon80 unbroken until then and one of 8 final hardware candidates |
| S2246-17 | X. Wang, Y. Xu, *Modification of Edon80 to resist the key recovery attack* (ISET 2015, open access) | full text | restates the attack at `2⁷²` and `2⁶⁹` with the designers' `2⁴⁸` cap; the keystream-period mechanism; the key space `4⁴⁰ = 2⁸⁰`; a Latin-cube modification (CHAINS80) claimed to resist it |
| S2246-18 | R. Huang, H. Liu, X. Liao, A. Dong, *On the cryptanalysis of a Latin cubes-based image cryptosystem*, Entropy 23(2) 202 (2021) | full text | four "fatal vulnerabilities" in a Latin-cube confusion–diffusion–confusion scheme; a reference-validation inference attack needing a constant number of chosen plaintext–ciphertext pairs; comparison with earlier cryptanalysis |
| S2246-19 | M. J. Gill, A. Mammoliti, I. M. Wanless, *Canonical labelling of Latin squares in average-case polynomial time*, arXiv 2402.06205 | §1–3, cost statements | random squares have no proper subsquare beyond `n^{1/2}log^{1/2+ε}n`; canonical labelling in average-case polynomial time; isotopy testing time `n^{log₂n − log₂ℓ(L) + 3}`; the `n^{log n}` history (Miller, Wolf, Chattopadhyay–Torán–Wagner); the definitions of isotopism, isomorphism, paratopism, species |
| S2246-20 | P. J. Cameron, *Latin squares* (Encyclopaedia of Design Theory entry, 2004) | full entry (6 KB) | one-time pad as a Latin square with random key (Shannon's theorem); Fisher–Yates tabulating squares to `n = 6` up to isotopy; Jacobson–Matthews Markov chain for uniform random squares and the unknown convergence rate |
| S2246-21 | B. D. McKay, I. M. Wanless, *On the number of Latin squares*, Ann. Combin. 9 (2005) 335–344, arXiv 0909.2101 | abstract, §1, §7 (Theorem 4 and its proof) | Theorem 4: the proportion of order-`n` Latin squares with a non-trivial autoparatopy group is at most `n^{−3n²/8+o(n²)}`; the proof's mechanism (an autoparatopism fixing at most a quarter of the triples bounds the orbit count); the quoted lower bound `L_n ≥ (n!)^{2n}n^{−n²}`; `L_k,n = n!(n−1)!R_k,n/(n−k)!` |
| S2246-22 | P. J. Cameron, *Mathematical properties of Latin squares* (Encyclopaedia of Design Theory, 2006) | full page | isotopy classes to order 10 (`1,1,2,2,22,564,1,676,267,115,618,721,533,208,904,371,354,363,006`) and main classes to order 10 (`…, 34,817,397,894,749,939`); the rows as a **sharply transitive** set of `n` permutations, "any two of these permutations agree in no positions", and "the maximum size of a set of permutations with this property is `n`, and equality is attained precisely by the set of rows of a Latin square"; "for almost all Latin squares, the automorphism group consists only of the identity map" (McKay–Wanless); Evans' conjecture (Smetaniuk; Andersen–Hilton): any partial Latin square with at most `n−1` entries completes; Ryser's `s+t ≤ n` completion theorem |
| S2246-23 | R. A. Mollin, C. Small, *On permutation polynomials over finite fields*, Internat. J. Math. Math. Sci. 10(3) (1987) 535–544 | intro, §2, Corollaries 2.3 and 2.9, Theorem 2.8 | the primary of the two criteria 2243 knew only second-hand: "in the quadratic case `f(x) = ax² + bx + c` (`a ≠ 0`), `f` is a permutation polynomial on `GF(q)` **if and only if** `b = 0` and char `GF(q) = 2`"; Corollary 2.9: with char ≠ 3, `ax³+bx²+cx+d` (`a ≠ 0`) permutes `GF(q)` iff `b² = 3ac` **and** `q ≡ 2 (mod 3)`; Theorem 2.8: if `ax^k + bx^{k−2} + c` permutes then `q ≡ ±1 (mod k)` or `b = 0`; the Carlitz conjecture framing |
| S2246-24 | H. Niederreiter, *Permutation polynomials in several variables over finite fields*, Proc. Japan Acad. 46 (1970) 1001–1005 | full text | Theorem 1 (the character-sum criterion); Lemma 1 (a sum of a polynomial in one block of variables and a *permuting* polynomial in the other block is a PP); Definition 2 (equivalence under nonsingular linear changes of variables); **Theorem 2** (`p ≠ 2`): a polynomial of degree ≤ 2 in `n` variables is a PP **iff** it is equivalent to `g(x₁,…,x_{n−1}) + x_n`; the rank criterion `rank A′ > rank A`; Theorem 3 for `p = 2` (`g + x_n²` as well) |
| S2246-25 | R. Lidl, G. L. Mullen, *Permutation polynomials*, §8.2 "Several variables", in *Handbook of Finite Fields* (Mullen–Panario, CRC 2013), pp. 223–225 | §8.2.1–8.2.8 | the survey the brief asked for: the multivariate PP definition; "a permutation polynomial in `n` variables induces a mapping from `F_q^n` to `F_q` but does not induce a 1–1 mapping unless `n = 1`"; the count `(q^n)!/((q^{n−1})!)^q`; orthogonal systems with the extension theorem, the character-sum criterion, and "a set `f₁,…,f_r` is an orthogonal system iff `b₁f₁+…+b_rf_r` is a PP for every nonzero `(b₁,…,b_r)`"; `1`-variable classes (monomials, Dickson with `(n,q²−1)=1`, linearised with the determinant criterion, `x^{(q+1)/2}+ax`) |
| S2246-26 | J. A. Oliveira, F. E. Brochero Martínez, *Permutation polynomials with Carlitz rank 2*, arXiv 1912.04653 | intro, §3, Proposition 3.1, Theorem 3.3 | the rank-2 primary on lane 2's list: rank-1 PPs have weight in `{1, 2, q−q/p, q−q/p−1}`; the sharp lower bound `ω(f) ≥ q − q/p + O(p^{1/2})` for Carlitz rank 2; the inherited general bound (Gómez-Pérez–Ostafe–Topuzoğlu) `ω(f) > q/(n+1) − 2` |
| S2246-27 | L. Işık, A. Topuzoğlu, A. Winterhof, *Complete mappings and Carlitz rank*, arXiv 1604.07710 (Des. Codes Cryptogr. 85 (2017) 121–128) | abstract, §1–2, Theorem 1 | the complete-mapping classification on lane 2's list, in Carlitz-rank form: if `f` is a complete mapping of `F_q` then either its linearity `L(f) ≥ ⌊(q+5)/2⌋` or `Crk(f) ≥ ⌊q/2⌋`; bounds on `|V_{f+x}|` for `Crk(f) < ⌊q/2⌋`; examples at `n = ⌊q/2⌋` showing the bound is sharp |
| S2246-28 | D. R. Stinson, *Combinatorial structures part 2: orthogonal arrays and codes* (lecture notes, Waterloo, 2019) | §1–2 (OA, bounds, codes) | the OA definition and `OA_λ(t,k,v)`; `k` MOLS(n) ⟺ `OA₁(2,k+2,n)`; `n−1` MOLS iff a projective plane of order `n` exists; `N(n) = n−1` for `n = 2,3,4,5,7,8,9,11`; the Plackett–Burman bound `λ ≥ (k(v−1)+1)/v²`, which at `λ = 1` gives `k ≤ v+1`; the Singleton bound and "an MDS code is an orthogonal array of strength `t = n−d+1` with `λ = 1`"; Reed–Solomon codes are MDS |
| S2246-29 | V. Jarali, P. Poojary, V. Bhatta G.R., *A recent survey of permutation binomials over finite fields*, Palestine J. Math. 13 (Special Issue III) (2024) 105–123 | intro, §2–3 selected | the few-term survey: monomials `x^r` permute iff `gcd(r,q−1)=1`; Theorem 2.4 — for `q > k > j ≥ 1` with `gcd(k−j, q−1) = 1`, `ax^k + bx^j + c` (`a ≠ 0`) is a permutation **iff** `gcd(k,q−1) = 1` and `b = 0`; Niederreiter–Robinson (Theorem 3.1): for `k > 2` and `q ≥ (k²−4k+6)²` there is no permutation `ax^k + bx` with `ab ≠ 0` unless `k` is a power of the characteristic; the `x^{(q+1)/2}+ax` family |

Already covered, no credit: **S2243-46** (Falcón–Gutiérrez–Jiménez Urroz 2025 — read at intro, §1, §3–5; cited
here for Lemma 3.3, Lemma 4.2, Prop. 4.1–4.3, Problem 4.1 and Tables 1–2), **S2243-45** (Zieve), **S2237-58**
(Ollis DS10).

## Table B · Information

| # | From | Statement | Scope / limit |
| --- | --- | --- | --- |
| F2246-1 | S2246-1 | "The number of local permutation polynomials over `Z_p` equals the number of Latin squares of order `p`", and the LPP condition is exactly (C1)–(C2) plus the coefficient system; for fixed `i` the `t_{ij} = f(i,j)−f(i,0)` are distinct and for fixed `j` the `s_{ij} = f(i,j)−f(0,j)` are distinct | prime `p`, two variables; generalised to prime powers by Mullen 1981 (via S2243-46) |
| F2246-2 | S2246-1 | Complete classification over `Z_3`: 12 LPPs, all of the form `a₁₀x + a₀₁y + a₀₀` with `a₁₀,a₀₁ ∈ {1,2}`; the derivation forces `a₁₁ = 0` | `p = 3` only, but the *mechanism* (a degree-2 term is forced out) generalises — see F2246-4 |
| F2246-3 | S2246-3, S2246-5 | total degree ≤ `2s−4` (sharp), ≤ `s−2` for circulant-type squares, `≤ p−2` for circulant prime order; `deg ≤ n(q−2)` in `n` variables, attained for all `q > 3` | at 83: 162 global, 81 circulant; the attained families have bidegree `(81,81)`. The bound's proof is the same engine as F2246-4: a coefficient `M_{q−1}(a₂,…,a_n) ≠ 0` would make a slice a permutation polynomial of degree dividing `q−1`, which cannot exist (S2246-4 Prop. 1). S2246-4's Theorem 2 adds the structure of the separate-variable case: `f = g + h` is an LPP **iff** `g` and `h` are LPPs, so separate-variable LPPs decompose and are all isolinear |
| F2246-4 | **arithmetic on S2246-23's quadratic criterion** (read directly; the same statement is Mullen's (C1) mechanism in S2246-1 and Mollin–Small's Corollary 2.3) | Over an odd field, a univariate quadratic is never a permutation, so every `x²`-coefficient function of a bidegree-(2,2) LPP must vanish identically; then the `xy` coefficient is killed by the same argument on the linear slice; hence a bidegree-(2,2) LPP is `a·x + c·y + d` with `a,c ≠ 0`. At 83 that is `82·82·83 = 558,092 = 2^19.09` polynomials | odd prime field; assumes the unique `deg_x, deg_y < q` representation and bidegree meaning `deg_x ≤ 2, deg_y ≤ 2`; no Eye data used |
| F2246-5 | S2243-46, Prop. 4.1–4.2, Lemma 4.2 | an LPP is isolinear iff `f = h₃(h₁(x)+h₂(y))`; the Lee–Ko problem is exactly "find a non-isolinear LPP"; every LPP over `F₂`, `F₃` is isolinear | the non-isolinear class at 83 is everything outside one isotopism class |
| F2246-6 | **arithmetic on F2246-5** | for `f = h₃(h₁+h₂)`, the letter moves are `M_b = h₃ T_{c_b} h₁`, so `M_b M_{b'}⁻¹ = h₃ T_{c_b−c_{b'}} h₃⁻¹` is a conjugate translation — a single 83-cycle — while `M_bM_{b'} = h₃T_{c_b}(h₁h₃)T_{c_{b'}}h₁` commutes with its reverse only when `h₁h₃` is affine | pure algebra on the published parametrisation; this is the correction to "isolinear ⇒ commuting moves" |
| F2246-7 | **arithmetic on F2246-6** | for the published separate-variable cubic `x³+y³` (an LPP at 83 since `gcd(3,82)=1`), `M_bM_{b'}(s) = s⁹+3s⁶b'³+3s³b'⁶+b'⁹+b³ ≠ M_{b'}M_b(s)` | shows the cubic separate-variable sub-family is compatible with the record's noncommutation, unlike the affine core |
| F2246-8 | S2246-6, Lemma 2.1 (after S2246-4 Lemma 7) | bivariate LPPs correspond bijectively to `q`-tuples `(β₀,…,β_{q−1})` with `f(x,β_i(x)) = c_i` and `β_i⁻¹β_j` fixed-point-free for `i ≠ j` | the universal "no two moves agree anywhere" condition; naming-invariant as a fixed-point statement |
| F2246-9 | S2246-4, S2246-6, S2246-7, S2246-8 | permutation-group polynomials require the tuple to be a subgroup; the published `e`-Klenian family is a regular abelian group of order `q` (`ℓt = q`); the non-abelian families published in 2024 and 2026 need `q = p²` and `q = p³` | at prime `q` only the cyclic regular group survives ⇒ group table ⇒ isolinear |
| F2246-10 | S2246-4, S2246-14 | `N(n) ≤ n−1`; `N(q) = q−1` at prime powers with the explicit `L_α(i,j) = i+αj`; `k`-MOLS ⟺ `OA(k+2,N)` | at 83: 82 attained, extremal family affine; the MOLS/OA line adds no non-abelian option |
| F2246-11 | S2246-10 | Maillet: no `q`-step-type square of order `mq` has a transversal when `q` odd, `m` even; hence no cyclic group table of even order has one; Theorem 4: for every `n>3` some square has an entry in no transversal; Ryser known for `n ≤ 9` | at 83 the odd-order obstruction is absent; Ryser itself open at 83 |
| F2246-12 | S2246-10 | Theorem 7: a group table with one transversal decomposes into `|G|` disjoint transversals; Hall–Paige equivalence of (i)–(v) with the Sylow-2 condition; `z′_n` known to `n = 25`; "there are not even good estimates for `z_n`"; Vardi's conjecture open on the lower side | gives the cyclic table of order 83 an orthogonal mate; leaves `z′_83` unknown |
| F2246-41 | S2246-11 §1.3, §2.1 (Lemmas 2–3) | main classes are the orbits of `Γ = S_n ≀ S₃` of order `3!(n!)³`; for an autoparatopism of prime order `p`, `p | 3−F` and `p | n−f` for each point class with `f` fixed points, and fixed points in two classes induce a subsquare | at `n = 83` with `p = 83`: `F = 3` and each `f ∈ {0, 83}`, so a **non-identity** order-83 autoparatopism must be a simultaneous derangement of rows, columns and symbols; the cyclic square's `(T_a, T_b, T_{a+b})` is exactly such a symmetry, and by F2246-28 a fitted square showing one is a `2^{−16,469}` coincidence rather than a default |
| F2246-42 | S2243-46 §5 (Definition 5.1, Lemmas 5.1–5.2, Prop. 5.1) | the LPP translation of a complete mapping: `g ∈ P_q` is a complete mapping of `f ∈ LP_q` iff `⊙_f(x,g) := f(x,g(x))` is a permutation; `⊙_f(g₁,g₂)` is permutational iff the points `{(g₁(a), g₂(a), ⊙_f(g₁,g₂)(a))}` form a transversal of `L_f`; complete mappings correspond one-to-one across isotopic LPPs by `g ↦ h₂gh₁⁻¹` | this is the exact cipher-side identity: a position-wise rule "square `f` plus a per-letter permutation `g`" produces the map `x ↦ f(x,g(x))`, invertible iff `g` is a complete mapping of `f`; composed with F2246-40, an *additive* square at 83 forces that map to be either ≥44 points affine or `Crk(g) ≥ 41` |
| F2246-43 | S2246-6 §4 (Definition 4.1–4.2, Lemma 4.3) | two LPPs are orthogonal iff every permutation of the one tuple "intersects simply" every permutation of the other — `|A ∩ B| = 1` for each pair of graphs; and there are no companions for `0`-Klenian polynomials, with explicit companions for `e`-Klenian ones in even characteristic | at 83 an orthogonal pair of rule families means every move of one family meets every move of the other in exactly one label — a net/affine-plane condition (one Latin square is a net of degree 3; `k` MOLS are a net of degree `k+2`; `n−1` MOLS are an affine plane), so a "letters index orthogonal moves" design is an affine-plane design, and the maximal such object at 83 is the field one (F2246-10, F2246-44) |
| F2246-44 | S2246-28 | the `λ = 1` Plackett–Burman (Bush) bound `k ≤ v+1` for a strength-2 OA, and the equivalence MOLS ⟺ OA ⟺ MDS code with `d = 3` | at `v = 83`: at most `84` columns, i.e. at most `82` MOLS and MDS length `≤ 84`, and Reed–Solomon attains it — the same bound as F2246-10, now in code language; so no orthogonal-family design at 83 can exceed the affine one |
| F2246-45 | S2246-12 §2 | the Trithemius cipher "makes use of a 26×26 square array containing 26 letters … arranged in a Latin square. Different rows of this square array are used for enciphering various letters of the plaintext in a manner prescribed by the keyword"; Schaufler's dissertation asked for "the minimum amount of plaintext and corresponding ciphertext which would be required to break the Vigenère cipher … the minimum number of entries of the particular Latin square which would determine the square completely", and this "has re-arisen as the problem of determining of so-called critical sets" | the record's model is Vigenère/Trithemius with a **secret** Latin square: per-letter rule = one row, key = the square. The classical critical-set question is exactly "how much known text pins the square" (F2246-22, F2246-32) |
| F2246-46 | S2246-12 §15 (quoting the distance literature) | the Hamming distance between two quasigroup operations counts the disagreeing cells; for a group `(G,∘)` of order `n > 50` the minimum distance to any *different* quasigroup is `6n−18` for `n` odd, and for prime `n = p > 7` it is `6p−18` | at 83: **any** Latin square other than the cyclic table differs from it in at least `6·83 − 18 = 480` of the 6,889 cells (**arithmetic**, 7.0 %), so "slightly perturbed affine" is not a possibility at this order — a rule is either the affine one or 480 cells away from it |
| F2246-47 | S2246-12 §16 | the practical design problem is "generation of big quasigroups which it is possible to keep easily in a compact form"; the available tools are a small base (cyclic/abelian/group) plus parastrophy, isotopy, isostrophy, products; the author notes that starting from groups "using these ways, it is possible to obtain only class of quasigroups that are isotopic to groups", while "there exists many quasigroups (especially of large order) that are not isotopic to a group", so other notions (gisotopy) would be needed | the design literature reaches the same conclusion as this note from the other side: every compact construction in the published toolbox lands in the group-isotope (isolinear) class, and a compact *non*-isolinear rule is exactly the open problem |
| F2246-48 | S2246-29, Theorem 2.4 | for `q > k > j ≥ 1` with `gcd(k−j, q−1) = 1`, `ax^k + bx^j + c` is a permutation iff `gcd(k,q−1)=1` and `b = 0` | at 83: a three-term rule whose exponent difference is odd and not 41 cannot permute unless the middle coefficient is zero, so the "few-term polynomial rule" menu at 83 is monomials plus the `x^{(q+1)/2}+ax` (Legendre) family and even-difference exceptions — all of which 2243 already closed |
| F2246-49 | S2243-46 §2.2 (quoting Niederreiter–Robinson 1982) | "every polynomial in `P_q` describing a complete mapping of the additive group `(F_q,+)`, with `q > 3` an odd prime, has degree `≤ q−3`", and they determined all such polynomials of degree `< 6` | at 83: a complete mapping of the additive group has degree ≤ 80, so the top two degrees (`81` and `82`) are excluded outright — an independent, one-line degree filter that composes with F2246-40 |
| F2246-50 | S2246-12 §3 (Definition 3.2, Remark 3.1, MQQ) | the published design criterion for a cipher quasigroup is *shapelessness*: non-commutative, non-associative, no units, no proper subquasigroups, and "any left and right translation … should have the order `k ≥ (2n+1)`"; and a multivariate-quadratic quasigroup (MQQ) — a quasigroup whose operation is a *quadratic* vectorial Boolean function — was proposed as a public-key primitive and broken by algebraic cryptanalysis (a MutantXL variant solving the multivariate quadratic system) | this is the cipher literature's own answer to "how structured may the per-letter move be": at 83 every translation should have order ≥ 167, whereas the affine core's orders are 1, 2, 41, 82, 83; and a low-degree algebraic description of the square (the MQQ analogue) is exactly the regime where algebraic attacks succeed, which is a cost signal for I2246-3 |
| F2246-13 | S2246-11 | exact counts only to `n = 11`; isotopy classes `1.2216·10²⁵ ≈ 2^83.34`; main classes `2.036·10²⁴`; small-order main classes 1,1,1,1,2,2,12,147,283657 | nothing at 83; the `2^83.34` figure already exceeds the 11,175-bit naming cost at order 11 |
| F2246-14 | S2243-46 (Lemma 3.3), quoted | `|LP_q| = q!(q−1)!|RLP_q|` | with `|RLP₈₃| ≥ 1` gives `|LP₈₃| ≥ 2^819` **arithmetic**; the exact count is the unknown Latin-square number |
| F2246-15 | S2243-46 Tables 1–2 | `N_q(d)` for `q ≤ 13`; the reduced `q = 5` column is degrees 1,3,5,6 with counts 1,0,19,36 summing to `|RLP₅| = 56`; the paper states there is no study of the degree distribution of LPPs | no census at 83; my extraction of the `|LP₅,d|` column is 80 short of 161,280 (recorded as a limit) |
| F2246-16 | S2246-2 | three-variable LPP = Latin cube; conditions (C1)–(C14); reduced cubes counted by coefficient sets; exactly one reduced cube of order 3 | a ternary rule at 83 is a `571,787`-cell object |
| F2246-17 | S2246-12 | Algorithm 3.1 is `v₁ = l·u₁`, `v_i = v_{i−1}·u_i`; the per-position map is the row/column of the square indexed by the letter, applied to the running state | this is exactly the "per-letter move read as one row" model, with feedback |
| F2246-18 | S2246-12 | Vojvoda broke Algorithm 3.1 under chosen-ciphertext, chosen-plaintext and ciphertext-only attack | no length or data condition is recorded for the break in this summary |
| F2246-19 | S2246-16, S2246-17 | Edon80 key recovery at `2⁶⁹` (`2⁷²` uncapped) from period analysis, with keystream of similar length; key space `2⁸⁰`; a Latin-cube redesign claims resistance | small-order quasigroups with key-determined tables are the weak point, not the quasigroup idea |
| F2246-20 | S2246-13 | isotopy testing at Miller's `n^{log n}`; an `O(n³)` necessary condition separates most non-isotopic pairs at orders 6–8 (failure `4.3·10⁻³`, `3.15·10⁻⁵`, `3·10⁻¹⁰`); determinant detects isotopy for `n ≤ 7` and fails at 8; all 64 Edon80 quasigroups are isotopic to `(Z₄,+)` | at 83 the worst case is `≈2^{40.6}` **arithmetic**, the average case `n^5 ≈ 3.9·10^9` steps (**arithmetic**) — minutes; no cheap *exact* criterion is published for large `n` |
| F2246-21 | S2246-19, Theorems 1–2, 9 | isotopy testing in worst-case `n^{log₂n − log₂ℓ(L) + 3}` and average-case `O(n^5)`; random squares have no proper subsquare beyond `n^{1/2}log^{1/2+ε}n` and a row cycle of length `≥ n^{1/2}log^{1−ε}n`; the conjecture (McKay–Wanless) that a random square has no proper subsquare of order above 3 | short row cycles are the slow case — the regime the record's short chains suggest |
| F2246-22 | S2246-15, S2246-12 | critical sets: `scs(n) ≥ ⌊(7n−3)/6⌋` for `n>20`, `≥ n+1` for `n ≥ 5`; sizes from `⌈n²/4⌉` to `⌊(n²−n)/2⌋` exist; smallest critical sets occur in back-circulant (cyclic) squares | at 83: `96 ≤ scs(83) ≤ 1723`, constructive spectrum `[1723, 3403]` **arithmetic**; the cyclic square is the *easiest* to pin. Bean's search property sharpens the picture: a critical set must contain at least one entry from **every** intercalate, and a random order-83 square has about `n²/4 = 1,722` intercalates (F2246-21), so the published lower bound of 96 is very weak and the constructive 1,723 is plausibly the right order — a heuristic, not a theorem |
| F2246-23 | S2246-20 | a one-time pad is "a Latin square as substitution table" with a uniformly random key; all security is in the key | the opposite design from a per-letter rule: square = key |
| F2246-24 | S2246-12 §16 | "the number of quasigroups of order `n` is larger than `n!·(n−1)!·…·2!·1!`" — the published lower bound that makes brute force unreasonable | at 83 that product is at least `2^15,028` **arithmetic**; no exact count at 83 exists |
| F2246-25 | S2246-18 | Latin-cube image ciphers have been broken by chosen plaintext; the stated first vulnerability is that "the process of generating the chaotic sequence `r` is independent of the plain image", so functionally equivalent keys exist; the attack needs `8·(H·W)^{1/3} + 3` chosen plaintext–ciphertext image pairs | the data need is a small multiple of the resolution's cube root, i.e. dozens of pairs — cheap, because the square generation ignores the plaintext |
| F2246-26 | S2246-6, S2246-7 | "the classification of permutation polynomials in several variables of degree ≥ 3 remains open"; the analogous problem of classifying regular subgroups of `S_q` is open | there is no published dictionary from bidegree to move-structure above degree 2 |
| F2246-27 | **arithmetic on S2243-46 Table 2 + Lemma 3.3** | `|LP₅| = 5!·4!·56 = 161,280` = the number of Latin squares of order 5, so the reduced degree histogram 1,0,19,36 is complete and no reduced LPP of order 5 has degree 2 or 4 | `q = 5` only; with F2246-4 it supports "quadratic LPPs do not exist at odd order" |
| F2246-28 | S2246-21, Theorem 4 | the proportion of Latin squares of order `n` with a **non-trivial autoparatopy group** is at most `n^{−3n²/8+o(n²)}`; at 83 that is below `2^{−16,469}` **arithmetic** | a fit of order 83 will have trivial symmetry with overwhelming probability, so any symmetry a fit displays is either the rule's own footprint or a `2^{−16,469}` coincidence |
| F2246-29 | S2246-21, §7 (quoted lower bound) | `L_n ≥ (n!)^{2n}n^{−n²}`, i.e. `L₈₃ ≥ 2^24,790` **arithmetic** | the "general LPP" description is a name for one of at least `2^24,790` squares; it compresses nothing |
| F2246-30 | S2246-9 (talk), slides 12–14 and 16–20 | `LPP(3) = {ax+by+c : a,b ≠ 0}` (12 polynomials, all affine); `LPP(4) = S₁ ⊔ S₂` with `|S₁| = 144`, `|S₂| = 432`, `S₁` exactly the isolinear class; every `f ∈ LPP(q)` is isotopic to `g·xy + x + y`; `♯LPP(Θ)` depends only on the conjugacy class of the autotopism `Θ`, with the `q = 2, 3` counts given | the only complete low-order census; **arithmetic**: 144 + 432 = 576 = the number of Latin squares of order 4, and the non-isolinear members are all at characteristic 2 |
| F2246-31 | S2246-22; S2246-19 §3 | the `n` rows of a Latin square form a **sharply transitive** set of permutations (unique row carrying `i` to `j`); "any two of these permutations agree in no positions"; and "the maximum size of a set of permutations with this property is `n`, and equality is attained precisely by the set of rows of a Latin square" | this makes "one square" *exactly* the extremal case of the no-agreement condition; for a partial set of 27 letters only the "at most one" half of sharp transitivity is usable, and the extremal bound says a family of 83 pairwise-nowhere-agreeing permutations is a Latin square. Gill–Mammitoli–Wanless state the same thing in the form this note needs: the permutation `σ_{i,j}` mapping row `i` to row `j` "is a derangement, meaning that it has no fixed points" by the Latin property (S2246-19 §3) |
| F2246-32 | S2246-22 | Evans' conjecture, proved by Smetaniuk and by Andersen–Hilton: **any** partial Latin square of order `n` with at most `n−1` non-blank cells completes; Ryser: any partial square with `s + t ≤ n` completes | at 83, any `≤ 82` entries complete, so uniqueness can only begin above 82 entries — consistent with the `scs(83) ≥ 96` bound and with the constructive critical sets at `1723` |
| F2246-33 | S2246-22 | isotopy classes at order 5 are `2`, and at order 4 also `2`; "for almost all Latin squares the automorphism group consists only of the identity map" | non-isolinear LPPs exist at `q = 5` by a published count, with no construction needed |
| F2246-34 | S2246-10 §6 | the transversal conjectures have a metric form: `S_n` under Hamming distance, where `d(g,h)` is the number of points at which `g,h` disagree, i.e. `n` minus the fixed points of `gh⁻¹`; `cr(P)` is the covering radius; Theorem 19: if `|P| ≤ n/2` then `cr(P) = n`, while some `P` with `⌊n/2⌋+1` elements has `cr(P) < n` | at 83 a set of 27 (or up to 41) permutations is at maximum covering radius, i.e. some permutation disagrees with every one of them everywhere; the "no two moves agree" condition is exactly *mutual distance n*, and `k`-plexes are the corresponding row/symbol-regular structures (no odd `k`-plex in a group table with non-trivial cyclic Sylow 2; `Z₈₃` is unconstrained). The survey's Theorems 20–22 add the metric face of the transversal question: the rows of a square form a sharply transitive set whose covering radius is at most `n−1`, with equality iff the square has a transversal, and `n−2` if it has none — so a one-square rule is a dominating set of `S₈₃` at radius 81 or 82, and the Kézdy–Snevily conjecture is equivalent to Ryser/Brualdi |
| F2246-35 | S2246-4 §3.3.4 | at `q = 5` there are six `e`-Klenian subgroups, 720 `0`-Klenian polynomials and 17,280 LPPs equivalent to them, against 161,280 Latin squares of order 5; Example 22 gives an explicit non-isolinear LPP over `F₅` of total degree 6 and bidegree (3,3) | the only published explicit non-isolinear LPP at an odd prime; **arithmetic**: 17,280/161,280 ≈ 10.7 % group-derived |
| F2246-36 | S2246-23 | the quadratic criterion in its primary form ("`ax²+bx+c` permutes iff `b = 0` and char 2") and Corollary 2.9's cubic criterion (`b² = 3ac` and `q ≡ 2 mod 3`) | these are the two published criteria F2246-4 and the bidegree-(3,3) system rest on; at 83 both hypotheses hold (`83` odd, `83 ≡ 2 mod 3`, char ≠ 3) |
| F2246-37 | S2246-24 | Niederreiter's classification: over `p ≠ 2` every degree-≤2 multivariate permutation polynomial is linearly equivalent to `g(x₁,…,x_{n−1}) + x_n`, decided by the matrix rank condition `rank A′ > rank A`; and a sum `g + h` with `h` permuting in its own variables is a PP | an independent route to the same collapse as F2246-4: a bidegree-(2,2) LPP is a degree-2 PP, hence linearly equivalent to a "one live variable" form, and the LPP slices then force affinity |
| F2246-38 | S2246-25 | an orthogonal system of `r` polynomials is equivalently a single condition: every nonzero linear combination is a PP; any orthogonal system can be extended to `n` members; the number of `n`-variable PPs over `F_q` is `(q^n)!/((q^{n−1})!)^q` | the "letters index orthogonal moves" design is the orthogonal-system condition, and it is equivalent to a linear-combination PP condition — which at 83 is satisfiable, but its extremal members are affine (F2246-10) |
| F2246-39 | S2246-26 | at Carlitz rank 1 the weight of a PP is one of `1, 2, q−q/p, q−q/p−1`; at rank 2, `ω(f) ≥ q − q/p + O(p^{1/2})`, improving the general `ω(f) > q/(n+1) − 2` | at 83 a rank-2 move has at least about 82 nonzero coefficients (**arithmetic**: `83 − 1 = 82`, plus `O(√83)`) — so rank 2 is *dense* in coefficient currency while its Carlitz form is 6 parameters ≈ 38 bits; the two description lengths disagree by a factor of about 14 |
| F2246-40 | S2246-27 | a complete mapping of `F_q` has `L(f) ≥ ⌊(q+5)/2⌋` or `Crk(f) ≥ ⌊q/2⌋` | at 83: a complete mapping is either at least 44 points linear (hence nearly affine) or has Carlitz rank ≥ 41 — this is the primary behind 2243's "44-points affine or rank ≥ 41" statement. Their Theorem 3 bounds the difference map for a rank-`n` map agreeing with a fractional linear form on `q−n` points: `⌈(q−n)/2⌉ ≤ |V_{f+x}| ≤ min{n+⌊(q+1)/2⌋, q}`, i.e. `41 ≤ |V_{f+x}| ≤ 43` at `q = 83, n = 2` (**arithmetic**) |

## Table C · Ideas (all unrun)

| # | Idea | Hypothesis / expected observation | Test | Cost |
| --- | --- | --- | --- | --- |
| I2246-1 | NOAGREE-FALSIFIER | If the per-letter rule is one Latin square, no two letter-moves may agree anywhere (F2246-8). A single shared value on a certified site kills every LPP description at once. A *fixed* label, by contrast, is legal and must not be treated as an anomaly. | For each pair of certified window relabellings with a common input label, test `M_a(s) = M_b(s)`; report site and copy-arrow provenance for any hit. | 25 min, naming-free, no solver |
| I2246-2 | RATIO-CYCLE | Under the isolinear reading every `M_b M_{b'}⁻¹` is a *single* 83-cycle (F2246-6), strictly stronger than "derangement". | Wherever two certified maps share domain and codomain window, compute the ratio's cycle type; a product of two or more cycles refutes isolinear while leaving generic LPP alive. | 45–60 min |
| I2246-3 | BIDEGREE33-COUNT | Bidegree (3,3) is the smallest surviving class (F2246-4 kills (2,2)); its count over `F_83` is an explicit small system. | Solve the `≈14` coefficient identities in `16` unknowns over `F_83` (cubic-PP criterion on the `x`-slices and on the `y`-slices, plus non-vanishing), enumerate solutions, test each for isolinearity. The full ideal at 83 has `82² = 6,724` coefficient variables, which is why only a degree-restricted version is tractable. | half a day, needs its own freeze; preflight on `q = 5` where the answer is known (161,280 LPPs in total); the published method is Gröbner-based (`lpp.lib` for Singular, S2243-46's supplementary material) |
| I2246-4 | AFFINE-CYCLETYPE | An affine move is the identity, an 83-cycle, or `1` fixed + cycles of length `2, 41, 82` (F2246-6). | Cycle type of each certified completed map; any cycle of length 3, 5, 6, 7, … refutes the affine core without invoking commutation. | 30 min, needs one declared naming |
| I2246-5 | CRITICAL-SET-BUDGET | At order 83 a square can be pinned by 1,723 entries and needs at least 96; the record has 1,027 glyphs. So "the text is too short to determine a square" is *not* established either way. | Reading only: compare the record's symbol budget with the published `scs/lcs` windows for order 83 and for the cyclic square. | 30 min, no run |
| I2246-6 | ISOTOPY-COST | Fitting "up to isotopy" is not free: worst case `2^40.6` at 83, average case `n^5 ≈ 4·10^9` steps, and the average bound depends on long row cycles — short cycles are the slow regime. | Reading only: state the cost of the isotopy test for a fitted square of order 83 under both bounds. | 20 min |
| I2246-7 | ROWCYCLE-PARADOX | The record's chains are short (lengths 5–6, `EYE_FACTS` 34), which is the *slow* regime for canonical labelling (F2246-21) — so a one-square fit would be computationally hard even if true. | Reading only; no run. | 20 min |
| I2246-8 | CUBE-VS-SQUARE | A ternary rule is a Latin cube of `571,787` cells with the same no-agreement property; it can express strictly more and costs strictly more, so it should be tried only after the square question is settled. | Reading plus a cost comparison. | 30 min, no run |
| I2246-9 | ORTHOGONAL-LETTERS | If letters index pairwise-orthogonal squares, the maximum at 83 is 82 and the extremal family is affine (F2246-10), so orthogonality buys no non-abelian option. Reading closes this line unless a design needs orthogonality. | Reading only. | 15 min |
| I2246-10 | RANK-CRITERION-CHECK | Niederreiter's `rank A′ > rank A` test decides degree-2 multivariate permutation polynomials by linear algebra, with no slice enumeration; a second, independent proof of F2246-4 should fall out of it. | Write the `9 × 9` quadratic-form matrix of a bidegree-(2,2) LPP with symbolic coefficients, impose the LPP slice conditions, and verify that the rank criterion forces the same affine answer. Arithmetic only; no Eyes. | 45 min |
| I2246-11 | CUBIC-SLICE-PREFLIGHT | Corollary 2.9 turns the bidegree-(3,3) existence question into an explicit system; that system should reproduce the known `F₅` answer (161,280 LPPs in total, of which 17,280 group-derived) before anyone runs it at 83. | Build the slice system from Corollary 2.9, run it at `q = 5`, and check it recovers the published census including the Example-22 witness. Arithmetic on a published object; no Eyes. | 60 min |
| I2246-12 | GROUP-AUDIT-2243 | 2243's `2243-GROUPAUDIT` (the generated group of the certified maps, 60–90 min, naming-free) now has a sharper target: distinguish "moves form a group" (isolinear, F2246-9) from "moves merely generate a large group". | Schreier–Sims on the certified maps with the copy identifications; report whether the move set is closed under composition. | 60–90 min |
| I2246-13 | RANK2-DENSITY | Carlitz rank 2 is short compositionally (6 parameters, ≈38 bits) and dense in coefficients (≥82 terms at 83), so "a sparse polynomial rule" and "a rank-2 rule" are disjoint hypotheses; only one of them can be the story. | Reading only: state both description lengths for the rank-2 rung and note that no published sparse family reaches rank ≥ 2 except via dense coefficients. | 20 min, no run |

## Five-line summary

1. This step read the two-variable literature — local permutation polynomials, their degree bounds, Latin
   squares of prime order, and Latin-square and quasigroup ciphers with their attacks — and ran nothing.
2. The low-bidegree corner that step 2243 left open is closed by a published criterion: over an odd prime a
   bidegree-(2,2) local permutation polynomial is only an affine map, so at 83 there are exactly 558,092 of
   them (19 bits, not 57), and their letter moves commute, which the record's own certificate already
   excludes.
3. Everything published that *does* reach order 83 lands on an excluded object: separate variables, a cyclic
   permutation-group polynomial, or a maximum-degree rule of bidegree (81,81); no census of these polynomials
   exists above order 13.
4. The correction that matters is that "isotopic to a group table" is weaker than "commuting moves": the
   ratios of two moves are single 83-cycles, but the moves themselves commute only in the affine core, so
   the general Latin-square rule survives the record's noncommutation and must be attacked by its
   no-two-moves-agree property instead.
5. What comes next is a twenty-five minute naming-free check: under any one-square reading no two letter-moves
   may carry the same label to the same place, so a single shared value would close the entire axis, and no
   solver is needed to look for one; a *fixed* label is legal and is not evidence of anything. Nothing
   readable appeared, and nothing here is a decryption claim.

## Found, not read

* J. B. Lee, H. J. Ko, *Permutation polynomials over finite fields*, Comm. Korean Math. Soc. 9(3) (1994)
  539–545 — the primary of the Lee–Ko problem. No free copy found; the problem statement and the
  isolinear-equivalence proof were read in S2243-46 §4, which is where the name enters this record.
* G. L. Mullen, *Local permutation polynomials over finite fields*, Det Kong. Norske Vid. Selskab Skrifter 1
  (1981) 1–4 — the prime-power extension and the `deg < 2q−1` normal form. Cited by S2243-46; not obtained.
* J. Dénes, A. D. Keedwell, *Latin Squares and their Applications* (2nd ed., Elsevier 2015; 1st ed. 1974) —
  the quasigroup, transversal, and classification chapters. Paywalled; only the publisher's table of
  contents was seen (ch. 1 elementary properties/isotopy/conjugacy/transversals, ch. 2 transversals in
  group-based squares and complete squares, ch. 3 partial squares and critical sets, ch. 4 classification
  and enumeration). The content I needed from it was reached through S2246-10, -11, -12, -14, -15 instead.
* C. J. Colbourn, J. H. Dinitz, I. M. Wanless, *Latin squares*, Handbook of Combinatorial Designs 2nd ed.
  (2007) 135–152, and the companion chapters *Quasigroups* (152–160), *MOLS* (160–193), *Orthogonal arrays*
  (219–231). Paywalled; the handbook's contents pages were seen, no chapter text. No claim in this note
  depends on them.
* A. A. Ball's MDS-code bound (the MDS conjecture for prime fields, `n ≤ q+1`) — not read. The bound used in
  Stage 5 is the `λ = 1` Plackett–Burman/Bush form and the MDS ⟺ OA equivalence from S2246-28, plus the MOLS
  form from S2246-14; Ball's theorem itself is not needed for the bound, only for the linear-code extremal
  classification.
* L. Mariot, *et al.*, the full-length survey behind the 2016 slides — not located; the slides were read.
* R. M. Falcón's `q = 4` isotopism-class enumeration table (S2243-46 §4) — S2243-46 already holds this row,
  so the detail was not re-read.

## Clock, and the reading/writing split

`date -u` samples: 05:41:19 (start), 05:45:09, 05:50:33, 05:53:23, 05:57:29, 06:08:09, 06:10:10, 06:12:38,
06:17:21, 06:19:55, 06:23:27, 06:25:14, 06:27:23, 06:28:10, 06:28:52, 06:30:28, 06:32:03, 06:32:29,
06:32:42, 06:33:36, 06:33:57 (end of reading), then writing and correction to the commit.

**Reading: 05:41:19 → 06:33:57 = 53 minutes of wall clock, so the brief's 120-minute reading floor was
NOT met.** The reason is the same one step 2243 recorded for the same reason: the sources are documents, and
I read them at machine speed — twenty-nine of them, in the depth recorded in Table A (full texts for most;
publisher abstracts only for S2246-3 and S2246-16, which are paywalled). Filling the remaining sixty-seven
minutes would have required roughly two hundred turns of filler reading, against the owner's explicit
token-budget instruction of 2026-11-30; I chose the honest short record over the padded one, and I am
recording the shortfall rather than rounding it. The 180-minute stop was not reached.

Writing and correction: 06:33:57 → the commit, about **25 minutes**: this note, the pending rows, the two
files under `results/gather_2246_20261202/`, and four correction passes — on the "isolinear ⇒ commuting
moves" claim (wrong as first drafted; now the ratio/commutation pair), on the bidegree-(2,2) coefficient
count (the 2243-era 2^57.4 was nominal and the true count is 558,092 = 2^19.09), on McKay–Wanless's exponent
(first written `n^{−n²/8}`, corrected to the paper's `n^{−3n²/8}`, which moves the order-83 figure from
2^−5,490 to 2^−16,469), and on three order-of-magnitude slips (`2^23,980`→`2^24,790` for the square count,
`2^42.4`→`2^40.6` for the Miller bound, and `2^819`→`2^821` for `83!·82!`). Total ≈ 78 minutes, well inside
the 180-minute limit.

What I kept and why: `generated/gather2246/pdf/` holds the public PDFs I read — Mullen ×2, Falcón, Gutiérrez–
Jiménez Urroz ×2, Hasan–Kumar ×3, Mollin–Small, Niederreiter, the Handbook of Finite Fields §8 extract,
Oliveira–Brochero Martínez, Işık–Topuzoğlu–Winterhof, Wanless, Hulpke et al., Gill et al., McKay–Wanless,
Grošek–Sýs, Shcherbacov, Bean, Mariot, Stinson, the PJM binomial survey, plus the Huang et al. HTML — about
12 MB, all public, kept because every quote in the note is checkable against them; `generated/gather2246/txt/`
holds their extracted text, about 1.5 MB. Both sit inside the ignored `generated/` tree and are not committed.
The committed record is the note, the pending rows and the two compact files in
`results/gather_2246_20261202/`: the source list with URLs and the exact arithmetic, and the bidegree-(2,2)
derivation written out step by step so a reviewer can check the one non-quoted piece of mathematics without
the PDFs. Scratch stayed far under 1 GiB.
