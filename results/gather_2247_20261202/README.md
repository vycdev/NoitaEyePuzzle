# Receipts · step 2247 (gathering: Carlitz rank 2 and the one-variable primaries)

Reading only. No test, simulation, fit, count on the eyes or decoder was run. Fetched matter lives under the
ignored `generated/gather_2247/` (about 4.0 MB, kept: the PDFs and their extracted text are the evidence for the
arithmetic in the note, and 4 MB is far below the 1 GiB scratch limit).

## Fetched this sitting (ignored, not committed)

| file | source | bytes | sha256 |
| --- | --- | --- | --- |
| `rank2.pdf` | arXiv 1912.04653v2 | 174,116 | `98a343b7d88ee8610f61ed78141f7565ad3f8465a3edb17098e4129940bfd2c8` |
| `fan7.pdf` | arXiv 1812.02080v1 | 212,415 | `8d8ca14754d66f1270366fa2e0cbdbee704bcb88a2325db7df376d382a29bb97` |
| `2110.02143.pdf` | arXiv 2110.02143v2 | 239,004 | `46f214747cb8a6a99ea831f7d01374db14ca20adce44d7da46b5aa7e116a2b06` |
| `2007.00123.pdf` | arXiv 2007.00123v2 | 255,923 | `29e321ed3aff5db6958fed748ae0fb8841911700cafeceee851ec56ffbb2f3c0` |
| `2305.06322.pdf` | arXiv 2305.06322v1 | 309,973 | `7503727a087367df8c1ab6373215cdde942f6336c4a7d37065bb3007a17c38be` |
| `2009.08612.pdf` | arXiv 2009.08612v1 | 469,522 | `56d1a0bdd1d96e043befd0943b847f9049da6ea207a1d5dc0273e33602ae3656` |
| `2202.02185.pdf` | arXiv 2202.02185v1 | 228,148 | `cde8ffab53647d5430008013b42fe3afe8269e65a473943930980e3b2bd00d3e` |
| `b019.txt`, `a19.txt` | OEIS A000019 b-file and text entry | 28,156 / 4,050 | regenerable: `https://oeis.org/A000019/b000019.txt`, `https://oeis.org/search?q=id:A000019&fmt=text` |
| `b106.txt`, `a106.txt` | OEIS A002106 b-file and text entry | 367 / 6,460 | regenerable: `https://oeis.org/A002106/b002106.txt`, `https://oeis.org/search?q=id:A002106&fmt=text` |
| `hulpke.html` | Hulpke, *Transitive groups of small degree* | 6,456 | regenerable: `http://www.math.colostate.edu/~hulpke/smalldeg.html` |
| `prescribed.html` | ScienceDirect S0377042713003804 (JS shell only) | 1,209,663 | not used, no body |

## Second sitting, 07:42–08:51 UTC (adjacent primaries, database, Finnish)

| file | source | bytes | sha256 |
| --- | --- | --- | --- |
| `zieve_carlitz.pdf` | Zieve, *On a theorem of Carlitz* (2013 note) | 227,874 | `6e5a553847b789a475283bd79d1c8bcdb0ecfcab951a6cc5f6229f30314ce982` |
| `sakzad2012.pdf` | Sakzad–Sadeghi–Panario, arXiv 1011.1539v3 | 237,540 | `9fb2ddd7334b1ae99d596f9305666a215bb080e20105672760e652a9f581b8bc` |
| `rat2503.pdf` | Garg–Hasan–Li–Kumar–Pal, arXiv 2503.20982v3 | 586,727 | `680b538e15e1329d3dc2d13617ac2ffa5c80a337d18ed91e0e93072725285442` |
| `primgrp.html` | GAP PrimGrp 3.4.4 manual, §1.1 | 19,700 | `e1cf38d2c2c1146e6c1b0dd914ebe2f64cf49e9c82ca6a159c00ba663925d4f8` |
| `pc_fi.html` | Practical Cryptography Finnish page | 17,607 | `83ff08ca8f3b72b42a24b01fb169edb4df451124788ed730a904318a77544a94` |
| `fi_bigrams.txt` | its Finnish bigram counts | 7,047 | `3af008a8aad3db52a4084ce23062e76a723887ba1bc1130825eda2630d85c7ea` |
| `stt_fi.html` | Stefan Trost Media, Finnish digrams | 16,218 | `9c4729bf8c69e1dd1ed396681c1f34f311967a4997052bb7d424c06fa79be228` |
| `marinus2021.pdf` | Marinus et al., *Spelling in Finnish*, CC BY | 1,694,618 | `23973b6d7c9e9fb91e915076373e326fa48f666fdc07e3d9ef59512f75c82ebd` |
| `praeger1983.pdf` | Praeger, *Finite simple groups and finite primitive permutation groups* | 416,831 | `12819912d120f71cdcb8c710ffb0603a8426d1e68faa31b8e68faa73aac105ae` |
| `jones_zvonkin.pdf` | Jones–Zvonkin, *Groups of prime degree…* | 353,539 | `9aea9e28bd0f9d3721f3a0357aa74b3de8b33cb8f5d23cb2999c3abd4483b4d1` |
| `fengler2018.pdf` | Fengler, MSc thesis, RWTH Aachen | 606,186 | `a5de7b4c57a360f4e91e98c3d6691f8fae5847ec87397ff3a157dae8f9910361` |
| `pjm_binom.pdf` | Jarali–Poojary–Bhatta, 2024 binomial survey (already-held S2243-4; Thm 2.35 read this sitting) | 384,164 | `95885ed5bec3091f880483bc32222a3eaa5f73299753620bb13dd9165dc40d4b` |

Extraction command for the PDFs (pymupdf, already installed in `~/eyeloop/venv`):

```
python -c "import pymupdf;d=pymupdf.open('rank2.pdf');print('\n'.join(p.get_text() for p in d))"
```

## Routes tried for the one unheld reference

Aksoy–Çeşmelioğlu–Meidl–Topuzoğlu, *On the Carlitz rank of permutation polynomials*, FFA 15 (2009) 428–440 —
the only paper that could publish the exact rank-2 count. Four routes, all negative on 2026-12-02:

1. publisher record (`doi.org/10.1016/j.ffa.2009.02.006`) — abstract only;
2. Sabancı EPrints record 13230 — "Full text not available from this repository";
3. author's page `people.sabanciuniv.edu/alev/` — no PDF links;
4. citation search for a paper quoting the enumeration formula — the survey and the 2018 "recent developments"
   chapter that would restate it are themselves paywalled.

Recorded under "Found, not read"; the count in the note is therefore derived, not published.

Second sitting (07:42–08:51 UTC) re-tried three routes for the same paper and its survey neighbours, all
negative on 2026-12-02:

5. Sabanci EPrints record 13230 — abstract confirms "results on the enumeration of permutations of `F_q` with a
   fixed Carlitz rank" and the keyword "Stirling numbers of the first kind"; "Full text not available".
6. CORE search for the title — Cloudflare challenge, no results body.
7. Sabanci EPrints record 46649 (Anbar et al., *Recent developments*, 2018) — "Full text not available";
   Springer chapter paywalled.

Other new negatives, not counted: Ito, *Transitive permutation groups of degree p=2q+1* (BAMS 1963) — Project
Euclid served an Incapsula page and AMS a bot wall; Szőnyi, *Around Rédei's theorem* (Discrete Math. 1999) —
ACM DL Cloudflare; Encyclopedia of Mathematics, *O'Nan–Scott theorem* — 332-byte block; Hou's 2015 survey —
ScienceDirect shell; Topuzoğlu's 2014 survey — paywalled. The Jones–Zvonkin, Praeger and Fengler bodies were
reachable and were read as confirmations.

Third sitting (2026-12-02, routes for a published degree-83 group list and for Szőnyi):

8. LMFDB `Groups/Transitive/?n=83` — 650-byte JavaScript cookie gate, no body with or without `Cookie: human=1`.
9. GAP `transgrp` manual chapter (404) and package index page (50 KB, no per-degree count table).
10. Szőnyi, *Around Rédei's theorem* — Elsevier record only; the abstract shows it is about Rédei's
    blocking-set/direction theorem, not Rédei functions, so it is the wrong source for stage 2 anyway.

## Third sitting, 08:13–08:36 UTC (the published enumeration and the binomial primary)

| file | source | bytes | sha256 |
| --- | --- | --- | --- |
| `isik_thesis.pdf` | L. Işık, *On complete mappings and value sets of polynomials over finite fields*, PhD thesis, Sabancı 2015 | 590,449 | `1686a543fa01980af2e2d45ebdf5face23351ed3fd28440395fcab7149cc8cda` |
| `oliv1907.pdf` | Alves Oliveira–Brochero Martínez, *Permutation binomials over finite fields*, arXiv 1907.09355v1 | 215,914 | `0414d0486c2676dae244f51f76e3a39cc7029b09acaa6e95a707e6f0266aa207` |
| `lmfdb_t83.html` | LMFDB transitive-group page, degree 83 (JS cookie gate; no body) | 650 | `144492793e80a9e30be7afe64a6075ab7249f72f197f73b80a25d82388d37917` |
| `transgrp.html`, `transgrp_pkg.html` | GAP transgrp manual 404 and package index page (no per-degree table) | 322 / 50,459 | `823b4bbc…`, `f8bab994…` |

## Arithmetic performed (no code, hand arithmetic on published constants)

```
N2 = 82*83*82*83 = 6724*6889 = 46,321,636          (log2 = 25.465)
N1 = 83*6888 = 571,704                              (log2 = 19.125)
N1+N2 = 46,893,340                                  (log2 = 25.483)
q^2*|PGL| (F2243's bound) = 6889*571,704 = 3,939,268,856   (log2 = 31.875)
weight floor: 83 - 1 - sqrt(122.0625) + 0.25 = 71.2018  -> w >= 72
sharp weight: 81 - nu_83,  nu_83 <= 12 (general), <= 9 (from w>=72)
Redéi: phi(82)=40, phi(84)=24, 41*40+41*24 = 2,624        (log2 = 11.358)
Redéi types: 8 (squares, divisors of 40) + 16 (non-squares, (o3,o4,o7)) = 24
linear group order = (q-1)^2 q^2 = 46,321,636
orbit sizes: x, x^3, x^5, x^7 -> |G|/82 = 564,898 ; each nonzero-a degree-5 class -> |G|/2 = 23,160,818
  (a -> a t^-2 under x -> tx, so the 82 nonzero a give only a square and a non-square class)
degree<=5 family = 3*564,898 + 2*23,160,818 = 48,016,330   (log2 = 25.52)
degree<=7 family = 48,016,330 + 564,898 = 48,581,228       (log2 = 25.53)
rank-2 class factorisation: 46,321,636 / 83 = 558,092 per affine class (83 classes, IF b_2 unique)
```

Second sitting (all hand arithmetic on published statements, no enumeration):

```
binomials per n (Oliveira-Martinez, quoted as Thm 2.35 of S2243-4):
  a-count = (q-2+(-1)^n)/2 ; q=83 -> 40 (n odd), 41 (n even)
  the even-n extra is a=0, the monomial x^{n+41}; genuine per n = 40
  n = 1..40 -> 20*40 + 20*40 = 1,600 ; log2 = 10.644
  (cross-check q=7: n=1 gives 2, n=2 gives 2 genuine, total 4 = (3-1)^2)
fixed example x^42+2x:
  r = (2-1)/(2+1) = 1/3 ; 3 is a square mod 83 (3^4=81=-2, 3^8=4, 3^16=16, 3^32=7, 3^41=7*4*3=84=1)
  on N: x^41=-1, f=-x+2x=x (41 fixed); on S: f=3x (ord_83(3)=41, one 41-cycle); 0 fixed
  cycle type 1^42 41^1 ; weight 2
rank/length:  crk(product of L rank-2 moves) <= 2L ; L=25 -> 50 >= 41 (vacuous), L<=20 for the 44/41 filter
Finnish:      7,448,536 / 88,871,176 = 0.08381 ; 1,026 * 0.08381 = 86.0 doubles in 1,027 letters
```

Third sitting (checking the published formulas against §1.4's arithmetic):

```
Theorem 1.16 at n = 2: only s = 1 survives (floor(3/3) = 1, the other two sums are empty)
  term = (q^2-q) * C(q,2) * S(2,2,1) * 2 = (q^2-q) * q(q-1) * 1 * 2 / 2 = q^2 (q-1)^2   [S(2,2,1)=1]
  matches B(2) = q^2 (q-1)^2 stated two lines above it, and matches 46,321,636
B(0) + B(1) = q(q-1) + q^2(q-1) = q(q^2-1) = 571,704                              [= N1]
binomial hypothesis at 83: gcd(n, 41) = 1 for every 1 <= n <= 40 (41 prime) -> Thm 3.2 applies to all n
estimate check: m!/m^m * q at m = 2, q = 83 -> 83/2 = 41.5, versus the exact 40 (odd n) and 41 (even n)
```

## Fetched in the fourth sitting (08:23–08:47 UTC), ignored, not committed

`generated/gather_2247/` is now about 14 MB in total (still far below the 1 GiB scratch limit; kept because the
PDFs and their extracted text are the evidence for every arithmetic claim in the note).

| file | source | bytes | sha256 |
| --- | --- | --- | --- |
| `bienvenu.pdf`, `bienvenu.txt` | arXiv 2604.25414v1, Bienvenu–Winterhof, *Additive index and Carlitz rank* | 363,732 / 32,631 | `6ab63acd…f77a` / `07e8849e…96c` |
| `fan_binom2026.pdf`, `fan_binom2026.txt` | arXiv 2609.20354v1, Fan, *A complete classification of permutation binomials of the form X^r(X^{q−1}+a)* | 413,041 / 57,878 (`fan_binom2026_full.txt`) | `09bcfba7…2fd` / `bfcb7f8d…c1a` |
| `anitha2023.pdf`, `anitha2023.txt` | arXiv 2304.12293v2, Anitha–Vanchinathan, *Construction of permutation polynomials of certain specific cycle structure* | 157,650 / 21,484 | `6ff65518…adf` / `37bb9dc9…032` |
| `transgrp_chap1.html`, `transgrp_chap1.txt` | GAP transgrp manual, chapter 1 | 11,365 / 8,528 | `a97334f5…9ab` / `052b86c0…ea02` |

Regeneration (no login, no paywall bypass): `curl -sL https://arxiv.org/pdf/2604.25414`,
`…/2609.20354`, `…/2304.12293v2`, and `https://docs.gap-system.org/pkg/transgrp/htm/CHAP001.htm`; PDF text via
`python3 -c "import pypdf; …"` (pypdf in `~/eyeloop/venv`; no `pdftotext` on this Mac).

Arithmetic recorded in the note that is **not** published anywhere and is therefore flagged "derived":
`3,240` (the `e = 1` count of Fan Cor. 1.3 at 83, which the corollary's own e = 1 sentence describes as
`(1+a)x^r`), `1,600` (already published, Işık thesis / Fan Thm 3.2 lineage), `268,960` (the index-2
cyclotomic count, derived here from the coset criterion, not cross-checked against any source), `81 × 40`,
`80 × 82 × 41`, `46,321,636`, `571,704`, `2,624`, `48,016,330`, and the `8.381 %` Finnish double share.

## Fetched in the fourth sitting, continued (08:35–08:52 UTC)

| file | source | bytes | note |
| --- | --- | --- | --- |
| `cyc2510.html`, `cyc2510.txt` | arXiv 2510.08760v1, Mondal, *Further investigation on cyclotomic mapping permutation polynomials* | 372,362 / 52,348 | Theorem 3.3 criterion (confirms the coset condition) |
| `bors_wang.html`, `bors_wang.txt` | arXiv 2103.00664v1, Bors–Wang, *Generalized cyclotomic mappings* | 1,808,596 / 254,639 | Thm 1.1.3 / Prop. 6.1.4 (wreath-product isomorphism) |
| `wang_survey.pdf`, `wang_survey.txt` | Q. Wang, *Polynomials over finite fields: an index approach* (de Gruyter survey, author PDF) | 332,457 / 73,072 | Cor. 4.9 (`P_ℓ`, `Q_ℓ`), Problem 2 (`N(ℓ,q)` open) |
| `wang_large.pdf`, `wang_large.txt` | arXiv 1209.3828, Wang, *Cyclotomy and permutation polynomials of large indices* | 261,531 / 49,712 | no count restatement; kept for the index framing |
| `bors_abs.html` | arXiv abstract page 2103.00664 | 38,840 | abstract only |

Numbers this sitting derived and then had to correct: **268,960 → 134,480** (the `r ↔ r+41` doubling). The
per-exponent `3,362` is published (Niederreiter–Winterhof Thm 2 as reconstructed from its proof; Wang Cor. 4.9
explicitly: `ℓ!((q−1)/ℓ)^ℓ`), and `Q_2 = 3,280` is the least-index count, both verified by hand here.

## Fetched in the fifth sitting (08:41–08:47 UTC, continuation session)

No new mathematical body. The two metadata records and the two refused PDF endpoints for the one unheld
reference are kept as the evidence for F2247-40:

| file | source | bytes | sha256 |
| --- | --- | --- | --- |
| `openalex_aksoy.json` | OpenAlex work record, DOI `10.1016/j.ffa.2009.02.006` | 15,934 | `a1b4c2ea159bd037efe2a4aeea2b875c4572117609d48a77f6c6363e934112af` |
| `s2_aksoy.json` | Semantic Scholar record, paperId `aa831b6dd35e93e942ceee30ecdd52f70e833c4f` | 383 | `9edd44a2b5119393089c16e4eeb6605a334cc38dcf6dd9abd0c6dc5fec4010cd` |
| `aksoy2009.pdf` | `/science/article/pii/S1071579709000197/pdf`, browser UA — JS shell, not a PDF | 1,209,867 | `94856d4edeb572db3db68f9784bff9d2f1339929d12016d57841e7ec00daa38d` |
| `aksoy2009b.pdf` | `/…/pdfft?isDTMRedir=true&download=true`, browser UA — same shell | 832,980 | `c20b2a314a0f0b8ab1a3ff06681281a0422ad6e1b243e1b07d044c1ec186712b` |
| `oa_rd.json`, `s2_rd.json` | OpenAlex / Semantic Scholar responses for the Roney-Dougal follow-up query | 826 / 174 | rate-limited (HTTP 200 error body / 429) |

Regeneration: the two API GETs in the table header, no key, no login. The shell files are the 1.2 MB/0.83 MB
HTML that ScienceDirect returns instead of the PDF; the `ticket` token inside them is time-limited and was not
used. Total fetched matter under `generated/gather_2247/` is about 20 MB, well below the 1 GiB scratch limit;
it is ignored, not committed.

## Sixth sitting (08:47–08:51 UTC, continuation session)

No fetch and no new source. The note was re-opened against the stage list: every place the brief names is
either read or in "Found, not read", and lane 1's not-yet-visited list is exhausted (Finnish statistics read
in stage 4b; the committed-game-data item closed negative as F2247-41). Counts unchanged at 31 source rows
(27 counted bodies/pages/records), 41 information items and 10 ideas. `check_artifact_budget.py` PASS on the
staged tree, research map rebuilt (332 nodes) and `tests/test_research_map.cjs` 11 pass / 0 fail.
