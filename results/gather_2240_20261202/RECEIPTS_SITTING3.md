# Step 2240 receipts · third sitting (2026-12-02)

Appendage to `RECEIPTS.md` (first sitting) and `RECEIPTS_CONTINUATION.md` (second sitting). This
sitting resumed the same step, read only documents the first two had not, and added them to
`notes/gather/GATHER_2240.md` as S2240-28..41, F2240-40..59 and I2240-13..18.

## Clock samples (`date -u`, seconds included, all real)

| Sample | What it marks |
| --- | --- |
| 2026-12-02 02:25:24 UTC | resumed the step; `git status --porcelain` empty, `git log -3` = 76d472136, e5f8aaca6, 4ecc0f43b |
| 2026-12-02 02:31:08 UTC | after the SCER covers paper, the order-preserving periods paper and the Cartesian-tree paper |
| 2026-12-02 02:34:37 UTC | after the Tohoku thesis chapter and the SCER dictionary table |
| 2026-12-02 02:37:28 UTC | after the position heap, the 2026 bitwise paper and the palindrome paper |
| 2026-12-02 02:40:30 UTC | after the random-word palindrome-richness paper and the mimuw author-copy listing |
| 2026-12-02 02:42:26 UTC | after the repetitions survey, the jumbled-index paper and the Abelian-periods note |
| 2026-12-02 02:44:21 UTC | after the consecutive-permutation paper and the final index re-check |
| closing sample | see the closing paragraph of the note (recorded with `date -u`) |

## Documents fetched and read in this sitting

All under the ignored `generated/gather_2240/`; bytes are the downloaded file and the extracted text.

| File | Bytes (pdf → txt) | Route | Source |
| --- | --- | --- | --- |
| `covers_scer_2020.pdf` | 252,804 → 45,680 | arXiv 2002.06764 | S2240-28 |
| `op_periods_2019.pdf` | 757,568 → 61,160 | arXiv 1801.01404 | S2240-29 |
| `cpm2019_cartesian.pdf` | 859,771 → 39,325 | LIPIcs CPM 2019.16 | S2240-30 |
| `cpm2017_posheap.pdf` | 687,564 → 55,768 | LIPIcs CPM 2017.8 | S2240-31 |
| `tohoku_scer_thesis.pdf` | 1,205,923 → 172,767 | Tohoku repository record 138462 | S2240-32 (§2.2, §3.3 only) |
| `scer_dict_2019.pdf` | 365,204 → 32,245 | arXiv 1909.07538 | S2240-33 |
| `cpm2026_scer.pdf` | 927,250 → 57,273 | LIPIcs CPM 2026.21 | S2240-34 |
| `arxiv1908_fastct.pdf` | 430,188 → 32,870 | arXiv 1908.04937 | S2240-36 |
| `palindromes_2022.pdf` | 927,803 → 59,546 | arXiv 2210.02067 | S2240-35 |
| `subpalin_random.pdf` | 168,362 → 31,845 | arXiv 1505.08043 | S2240-37 |
| `ry_TCS_repet_2009.pdf` | 1,108,489 → (txt) | mimuw.edu.pl/~rytter/MYPAPERS | S2240-38 |
| `ry_algorithmica2-17_jumbled.pdf` | 974,657 → (txt) | same | S2240-39 |
| `ry_IPL2013.pdf` | 309,134 → (txt) | same | S2240-40 |
| `permpatterns_2013.pdf` | 276,288 → (txt) | same | S2240-41 |

Fetched but **not used** (recorded so the reading list is complete and honest): `ry_JDA2012_lpf.pdf`
(257,283 — "two extensions of LPF table", reverse factors, not the parameterized LPF);
`ry_periods_order.pdf` (10,659,188 — an Elsevier-reader print of the order-preserving periods journal
version, a duplicate of S2240-29); `ry_JDA418_2012.pdf` (385,376 — maximal sum of exponents of runs);
`ry_JDA352.pdf` (847,338 — compacted subword graphs of Thue–Morse words). None of the four yielded a
fact used in the note.

## Lookups (metadata/availability only)

- OpenAlex `api.openalex.org/works?search=…` for: two-dimensional parameterized matching; parameterized
  longest previous factor; parameterized Lempel-Ziv; Cartesian tree matching; parameterized matching
  strings (2022+); abelian squares random word; runs parameterized strings; maximal repetitions
  parameterized strings; parameterized matching don't cares; runs substring consistent equivalence
  relations; Lyndon words parameterized; parameterized palindromes; generalized pattern matching SCER
  border; maximal palindromes non-standard models; compressed parameterized pattern matching;
  parameterized grammar compression; expected number of squares random word; number of repetitions
  random string expected; distribution of runs random word.
- `arxiv.org/search/?query=…` for: string periods order-preserving; Cartesian tree matching; maximal
  palindromes non-standard matching; distinct subpalindromes random words; parameterized Lempel-Ziv;
  compressed parameterized pattern matching; parameterized matching compressed.
- `mimuw.edu.pl/~rytter/MYPAPERS/` directory listing (Rytter's author copies) — this is where the
  Kubica et al. body and the Abelian-periods note were found.
- DOI landing `10.1016/j.dam.2018.07.017` (Mendivelso–Thankachan–Pinzón brief history): 2,665-byte
  consent shell, no body.
- `cris.iucc.ac.il` record for the 2-D parameterized paper: DOI only, no PDF.

## Refusals recorded as dated negatives (all 2026-12-02)

- ScienceDirect `/pdf` 403 for `S1570866712001013` (Variations of pLPF), `S1570866716300551`
  (prefix array for parameterized strings), `S0304397516001390` (SCER periodicity), `S0304397512002381`
  (parameterized searching with mismatches, RLE) and `S0304397520002381` family routes.
- `content.iospress.com` download for the palindrome-richness paper: 403 (the arXiv version was used).
- `researchrepository.wvu.edu` `viewcontent` for the parameterized-strings dissertation: 403, second
  attempt, at 02:39 UTC.
- `link.springer.com/content/pdf/10.1007/978-3-642-25011-8_3` (pLPF chapter): 200 with an HTML shell.
- `www.cs.bgu.ac.il/~dtsur/` (2-D paper author page): no publication PDFs listed.
- `www.cs.ucr.edu/~baker/baker.html`: 404, so Baker's JCSS 1996 body stays unreachable.
- `api.semanticscholar.org` graph API: HTTP 429 on four of five queries.
- `api.archives-ouvertes.fr` query for pLPF: empty response body (no record).

## Stage-0 index re-checked for the new terms

`grep -ril` over `notes/*.md` and `notes/gather/*.md` (excluding this note) at 02:44 UTC:
`substring consistent` — no hits; `SCER` — hits only in `IDEAS.md`, `GATHER_2203/2205/2209`, and every
one is the substring inside "di**scer**n"; `prev-encoding` — no hits; `parameterized border` — no
hits; `op-period` — no hits; `parameterized palindrome` — no hits; `Cartesian-tree` / `cartesian tree`
— `IDEAS.md` and `MARATHON79_20261105.md`, both the arithmetic "Cartesian product", not the matching
model. So none of the third sitting's objects was already in the record.

## Counts after this sitting

- Sources 41 (27 from sittings 1–2, 14 new here), each a document actually read.
- Information items 59 (39 before, 20 new), three of them corrections/sharpenings of earlier items.
- Ideas 18 (12 before, 6 new), 3 candidates marked already covered, none run.
- Arithmetic on published formulas: only in Stage 3's null paragraphs, I2240-3, I2240-12, I2240-18
  and the "at the eyes' scale" paragraph; labelled; no count taken on the corpus.
