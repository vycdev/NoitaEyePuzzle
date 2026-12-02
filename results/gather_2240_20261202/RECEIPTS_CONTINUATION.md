# Step 2240 receipts · continuation sitting (2026-12-02)

Appendage to `RECEIPTS.md`. The first sitting's receipts (stage-0 grep census, the eighteen
documents and their byte counts) are unchanged in that file. Everything below is the second
sitting: clock samples, the documents it fetched, the lookups it made, and the counts it reached.

## Clock samples (`date -u`, seconds included)

| Sample | What it marks |
| --- | --- |
| 2026-12-02 02:08:06 UTC | continuation start (first sitting had closed at 02:05:00) |
| 2026-12-02 02:10:41 UTC | after Baker STOC body and the Wayback retrievals |
| 2026-12-02 02:14:01 UTC | after the survey chapter and the SWAT 2016 fetch |
| 2026-12-02 02:14:59 UTC | after the CPM 2026 read and the LATA Proposition 1 check |
| 2026-12-02 02:18:40 UTC | after the order-preserving/jumbled searches |
| 2026-12-02 02:21:33 UTC | after the CPM 2010 border lemmas |
| 2026-12-02 02:23:21 UTC | after the jumbled/abelian additions |
| 2026-12-02 02:24:12 UTC | closing sample; the note was compiled immediately after |

## Documents fetched and read in this sitting

All under ignored `generated/gather_2240/`; PDF bytes and extracted text bytes.

- `baker_stoc93.pdf` 1,320,712 → `baker_stoc93.txt` 63,437 (via the Internet Archive snapshot
  20240705222750 of `dl.acm.org/doi/pdf/10.1145/167088.167115`; the live ACM route was 403)
- `baker_jcss96.pdf` 57,361 — **not a PDF**: the Wayback snapshot of the ScienceDirect PDF returned
  an HTML shell, so the JCSS journal version stays unread
- `mendivelso_thesis.pdf` 2,317,386 → 284,469 (UNAL repository, §2.3)
- `swat2016_dynparam.pdf` 522,924 → 51,862 (LIPIcs SWAT 2016.10)
- `setparam_cpm2026.pdf` 927,781 → 47,324 (LIPIcs CPM 2026.36)
- `iwoca2009_psa.pdf` 120,511 → 30,829 (Inenaga's papers page)
- `arxiv1906.00563.pdf` 385,355 → 23,704 (pSA/pLCP linear time)
- `arxiv2012.10092.pdf` 569,854 → 29,372 (parameterized suffix tray)
- `jumbled_index.pdf` 121,706 → 21,119 (arXiv:1304.5560)
- `abelian_thesis.pdf` 1,190,348 → 372,164 (TU Dortmund, Ejaz 2010)
- `mdpi_orderpartition.pdf` 415 — fetch refused (403), no content

## Lookups (metadata only, no analysis)

- `api.openalex.org/works?search=…` for: parameterized duplication in strings; parameterized pattern
  matching algorithms and applications; alphabet dependence in parameterized matching; efficient
  parameterized string matching; consecutive permutation pattern matching linear time; approximate
  parameterized matching; parameterized border array; two-dimensional parameterized matching;
  parameterized runs string; average case analysis parameterized matching; parameterized matching
  random text expected; parameterized Lempel-Ziv; parameterized string matching survey; jumbled
  pattern matching survey; order-preserving pattern matching mismatches linear; parameterized
  matching trees; parameterized dictionary matching dynamic; two dimensional parameterized matching;
  order preserving matching structural properties; parameterized repetitions p-strings runs;
  parameterized matching parameterized suffix array PLCP; jumbled pattern matching strings Burcsi;
  abelian pattern matching Parikh vector algorithms. Purpose: locate an open body, and search for a
  random-string count. **No probabilistic count of relabelled or jumbled repeats was found.**
- `archive.org/wayback/available` for five DOI/PDF URLs (two hits, three misses).
- `doi.org/10.1016/j.ipl.2013.03.015` via OpenAlex: open-access status "closed" (Kubica et al.).
- `api.semanticscholar.org`: HTTP 429 at 02:09 UTC, abandoned.
- `export.arxiv.org/api/query`: HTTP 403, abandoned (the `/pdf/` route worked).

## Refusals recorded as dated negatives (all 2026-12-02)

- ScienceDirect `/pdf` for `S0022000096900033`, `0304397594002703`, `S0304397511007742`,
  `S0166218X18304049`: 403 at 02:09–02:11 UTC.
- `researchrepository.wvu.edu` `viewcontent` route: 403 at 02:10 UTC.
- `citeseerx.ist.psu.edu` for `10.1.1.130.6293`: redirected to a Wayback 404 at 02:09 UTC.
- `iris.unipa.it/handle/10447/46417`: 403 at 02:09 UTC.
- `scholar.archive.org` search pages: 4,428-byte shells with no links at 02:24 UTC.
- `shunsuke-inenaga.github.io/papers/{tcs2011,TCS2011,pba2011,border2011,psa2009,spire2011}.pdf`:
  404 (only `IWOCA2009.pdf` and the two already-known files exist).

## Counts reached

- Sources: 27 (18 first sitting + 9 this sitting: S2240-19..27).
- Information items: 39 (F2240-1..39; 25 + 14). Above the step guideline; the overrun is stated in
  the note with the reason (three later items correct or sharpen earlier ones).
- Ideas: 12 (I2240-1..12; 4 new this sitting), 3 marked already covered. None run.
- Measurements on the eyes: zero. Glyph counts: zero. Solvers or fits: zero. Arithmetic is limited
  to the two labelled null/density passages and uses only numbers already recorded in the repository
  or published in the sources.

## Face-value check on the new numbers (all quoted from the sources read)

- `pdup` at `t = 150`: 6,620 matches on 1,931,508 symbols; at `t = 30`: 537,928 — S2240-19 §7.
- `O(nπ)` pSA/pLCP, `π` = distinct parameters — S2240-24 abstract and Theorem 1.
- Tray query `O(m + log(σ+π) + occ)`, `O(n)` space — S2240-25 abstract.
- Dynamic dictionary: `O(n log n)` bits, `O(|T| log² n + occ)` search — S2240-21 abstract.

## Artifact budget

Nothing large is committed: the PDFs and extracted text live under ignored `generated/gather_2240/`;
this directory holds only text receipts. `python scripts/check_artifact_budget.py` was run on the
staged changes (see the note's closing paragraph for the result).
