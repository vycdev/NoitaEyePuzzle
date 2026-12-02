# Step 2236 — continuation receipts (2026-12-02, 00:54–01:12 UTC)

Continuation run of step 2236. Reading only. No Eye statistic, no shuffle simulation,
no fit, no test. Everything below is either a pin of a fetched public body, a short
quotation from it, or arithmetic on the source's own formula (labelled).

## Clock

- `date -u` at resume: **2026-12-02 00:54:43 UTC** (previous session closed 00:54; step start
  2026-12-01 23:04:40 UTC). This continuation reads 00:56–01:11 and closes ~01:12 UTC (measured wall
  total for the whole step ≈ 127 minutes).
- Tree at resume: `git status --porcelain` → `?? generated/oa1347/` (another step's ignored
  directory; not opened). `git log -3` → `a5b274471`, `a725baa7a`, `87e31bac9`.

## Fetched bodies (pins)

| source | URL | bytes | sha256 |
| --- | --- | ---: | --- |
| S2236-43 Clay, *On the statistics of random-to-top shuffles*, arXiv:2603.09008v2 (8 Apr 2026) | `https://arxiv.org/pdf/2603.09008` | 1,822,755 | `fcaa36f6b93d74861611ee0f564c122f70082d4ada3a26357b987262a224b6cf` |
| S2236-44 Mironov, *Mixing Time of the Random-Pair Monte Shuffle*, arXiv:2611.03959v1 (2 Nov 2026) | `https://arxiv.org/pdf/2611.03959` | 436,933 | `6dc3c3c3bb9f8c4653b3c02e026608ad0a975e42b2ae3d40c6145a16207c84de` |
| S2236-45 Nestoridi & Yan, *Cutoff for the Biased Random Transposition Shuffle*, arXiv:2409.16387v1 (24 Sep 2024) | `https://arxiv.org/pdf/2409.16387` | 586,720 | `66041804e8cbf22e938640e29bb4bdf74faaa645a057d9c3dfde3efd67c2b432` |

Text extraction: `pypdf` 6.21.4 (venv), `extract_text()` per page; page counts 26 / 17 / 57.
Bulk PDFs and extracted text were deleted after this file was written.

## Quotations (verbatim, short)

1. Clay, abstract: "We prove that the number of fixed points, descents, and inversions mix in
   r = ω(n), r = (n log n)/2, and r = (n log n)/4 iterated random-to-top shuffles, respectively.
   Notably, these thresholds differ from the mixing time of random-to-top shuffling in the total
   variation metric, which is of order r = n log n."
2. Clay, §1.1: "it reveals that the mixed regime happens when the number of shuffles is
   asymptotically larger than the size of the deck" (for the fixed-point statistic).
3. Clay, Theorem 1.1 (fixed points, from the identity, r = cn): "F_{cn,n} ⇒ X + Y where
   X ~ Poisson(1 − e^{−c}) and Y is geometric with parameter 1 − e^{−c} and P(Y = k) =
   (1 − e^{−c})(e^{−ck}) for all k ≥ 0 … If r = ω(n), then F_{r,n} ⇒ Poisson(1)."
4. Clay, Theorem 1.2 (descents): (D_{cn,n} − n(1 − e^{−c})/2)/√n ⇒ N(0, (1 + 2e^{−c} −
   3(1 + c)e^{−2c})/12); if r ≳ (n log n)/2 + c_n n with c_n → ∞ then (D_{r,n} − n/2)/√n ⇒
   N(0, 1/12).
5. Clay, Theorem 1.3 (inversions): (I_{cn,n} − n²(1 − e^{−2c})/4)/n^{3/2} ⇒ N(0, (1 + 8e^{−3c} −
   9(1 + c)e^{−4c})/36); mixed at (n log n)/4 + c_n n, limit N(0, 1/36) around n²/4.
6. Clay, after Theorem 1.3: "The (group-theoretic) inverse of random-to-top shuffling is
   top-to-random shuffling. Therefore, Theorem 1.1 and Theorem 1.3 also apply to the fixed points
   and inversions of top-to-random shuffles, respectively" (descents do not transfer).
7. Mironov, abstract: "In the random-pair Monte shuffle … each step chooses two positions
   independently and uniformly and exchanges their cards with probability 1/2. The chosen
   positions are public; the decisions to exchange cards remain hidden. We prove that the mixing
   time in expected conditional total variation distance is 2n log n + O(n) … with an O(n)
   cutoff window."
8. Mironov, §1: "Revealing the schedule therefore doubles the leading term relative to the
   ordinary ½-lazy random-transposition shuffle, whose mixing time is n log n + O_ε(n). Together
   with the factor of two due to laziness, this gives a factor of four relative to classical
   random transpositions." (Lazy-walk constant stated as n log n, i.e. 2 × the classical ½ n log n.)
9. Mironov, Theorem 1.1: for n ≥ 10 and m = 2n log n + cn ≥ 0, c < 0 ⇒ d_n(m) ≥ 1 − 8e^{c/2};
   c > 0 ⇒ d_n(m) ≤ 8e^{−c/2}.
10. Nestoridi–Yan, §1: cards split into halves A, B of size n = N/2; positions drawn with
    probability a/N on A and b/N on B, a + b = 2; "we prove that … this Markov chain exhibits
    total variation distance cutoff at (1/(2b)) N log N", window N (their Theorem 1.1: TV ≤ C e^{−c}
    at t = (N/(2b))(log N + c), and a matching lower bound at (N/(2b))(log N − c)).
11. Nestoridi–Yan, Theorem 1.2: eigenvalues
    (a²|A| + b²|B|)/(2N) + (2(a² − ab)/N²)·Diag(µ) + (2(b² − ab)/N²)·Diag(ν) + (2ab/N²)·Diag(λ),
    multiplicity f_λ f_µ f_ν c^λ_{µν}.
12. Nestoridi–Yan, Theorem 1.3 (b < 1): with Fix_c the number of fixed cards after (N/(2b))(log N − c)
    moves, "Fix_c ⇒ Poiss(1 + 1/(2e^c))", and TV(Fix_c, Fix) → TV(Poiss(1), Poiss(1 + 1/(2e^c))).
    **Recorded as printed.** At b = 1 the printed mean (1.5 at c = 0) does not reduce to
    Teyssier/DS's mean fixed cards at ½N log N (2), so the c-convention of this display is
    ambiguous; the cutoff location in Theorem 1.1 is unambiguous and is what the note uses.

## Arithmetic (n = 83, log 83 = 4.4188406)

- n log n = 366.76; 2 n log n = 733.53; ½ n log n = 183.38; ¼ n log n = 91.69.
- Biased walk (1/(2b)) n log n: b = 1 → 183.38; b = 0.75 → 244.51; b = 0.5 → 366.76.
- Clay fixed-point mean in the critical regime, m(c) = 1 − e^{−c} + e^{−c}/(1 − e^{−c}):
  c = 1 (r = n = 83 moves) → 1.2141; c = 2 (166 moves) → 1.0212; c = 3 (249 moves) → 1.0026;
  limit Poisson(1) mean 1.
- All values computed once with `python3 -c` (see ARITHMETIC_S6.txt).

## Dated negatives this sitting

- `https://api.openalex.org/works?search=Analysis of top to random shuffles` (00:57 UTC): HTTP 200 but
  `open_access.oa_url = None`, i.e. no open-access copy of Diaconis–Fill–Pitman 1992 — consistent with
  the five earlier dated negatives; the body stays unread.
- `https://www.stat.berkeley.edu/~pitman/paperlist.html` HTTP 404 (00:55 UTC); the site index
  (`~pitman/`) returned 200 (11,080 B) but carries no shuffle-paper PDF, so no new route.
- `https://api.openalex.org/works?search=random transpositions starting from a fixed permutation cutoff`
  (00:58 UTC) returned no paper on the *started-from-a-fixed-permutation* transposition walk; the
  nearest hits were the biased shuffle (now S2236-45), the one-sided-restriction walk (1202.4797, not
  read) and the phase-transition paper (already known). Recorded as: that specific result was not
  located on this route; no claim is made that it does not exist.
- arXiv full-text search for "random transpositions cutoff starting permutation" produced no results
  (00:56 UTC); a second query "cutoff transposition walk point mass" returned HTTP 200 with no hits.
- `pdftotext` is not installed on this Mac; `pypdf` used instead (venv), no package installed.

## Later sitting pins (same session)

| source | URL | bytes | sha256 |
| --- | --- | ---: | --- |
| S2236-46 Blumberg, arXiv:1202.4797v1 (2012) | `https://arxiv.org/pdf/1202.4797` | 462,623 | (deleted after reading; size recorded) |
| S2236-47 Avena–van der Hofstad–den Hollander–Nagy, arXiv:2403.00094 (2024) | `https://arxiv.org/pdf/2403.00094` | 2,686,182 | — |
| S2236-48 Arfaee–Wong, arXiv:2609.13570v2 (2026) | `https://arxiv.org/pdf/2609.13570` | 638,004 | — |
| S2236-49 Grinberg–Parlett, arXiv:2508.06740v2 (2026) | `https://arxiv.org/pdf/2508.06740` | 555,817 | — |
| S2236-50 Saloff-Coste–Zúñiga, arXiv:0809.0688v1 (2008) | `https://arxiv.org/pdf/0809.0688` | 388,552 | — |
| S2236-51 Matheau-Raven, arXiv:2012.05118v1 (2020) | `https://arxiv.org/pdf/2012.05118` | 1,788,546 | — |

Quotations kept short in the note (§11–§14). Sources for S2236-46..51 were found through the arXiv
full-text search and OpenAlex (S2236-51 came from an OpenAlex search for Uyemura-Reyes, whose own thesis
still has no open copy). Bulk PDFs and extracted text deleted after the note was written.
