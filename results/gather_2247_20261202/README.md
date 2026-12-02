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
