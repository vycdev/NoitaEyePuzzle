# Step 2240 · receipts, sixth sitting (2026-12-02)

Reading only. No test, solver, simulation, glyph count, statistic on the eyes, fit, render, decoder or
actual-input read. Every timestamp below is from `date -u`, seconds included. Fetched files live under
the ignored `results/gather_2240_20261202/generated/` and the large ones were deleted at the end (list at
the bottom).

## 1. Clock samples and stage order

| Time (UTC) | Event |
| --- | --- |
| 03:14:54 | sitting opened; `date -u`, `git status --porcelain` (clean), `git log -3` (`ecc42712d`, `e2488698a`, `654c60cec`) |
| 03:15:39 | arXiv API query, first 403 (empty body) |
| 03:15:55 | arXiv API query retried with a browser user agent, 403 again |
| 03:16:01 | OpenAlex `search=parameterized matching` (full-text sense, too noisy to use) |
| 03:16:10 | OpenAlex `title.search:parameterized string`, 43 results listed |
| 03:16:18 | S2240-59 PDF fetched and text-extracted (homonym check) |
| 03:16:28 | S2240-60 LIPIcs PDF fetched and text-extracted (homonym check) |
| 03:16:45 | weighted approximate parameterized matching: `/pdfft` returned HTML, abandoned |
| 03:16:53 | four `title.search` probes (border/period/Lyndon/suffix) filtered to OA |
| 03:17:02 | S2240-58 CEUR PDF fetched and text-extracted |
| 03:17:19 | 2-D parameterized matching: both versions confirmed `closed` |
| 03:17:27 | pLPF title search (two works, both `/pdf`-only) |
| 03:17:32 | pLPF *Variations* `/pdf` returned a 1,209,867-byte HTML document, not a PDF |
| 03:17:46 | SSRN reconstruction paper: shell, 5,771 bytes, no article text (see §2) |
| 03:18:01 | `date -u` before the write-up edits began |
| 03:19:43 | S2240-61 MDPI PDF fetched and text-extracted |
| 03:21:14 / 03:21:21 / 03:21:28 / 03:21:34 | clock; 2024-onward title sweep (one work only); Semantic Scholar JCSS record; JCSS `/pdf` HTML shell |
| 03:22:26 / 03:23:04 / 03:23:17 / 03:23:41 / 03:23:45 | clock samples taken while checking `sort`-criterion, sub-permuted remark and the `k`-re-encoding definition |
| 03:24:38 | file inventory of the fetched set |
| 03:31:20 | closing sample (see the note's last paragraph) |

Reading clock: this sitting read from 03:14:54 to 03:31:20 UTC, i.e. **~16.5 minutes**, which brings
the whole step to `23.7 + 16.1 + 19.0 + ~19 + ~8 + ~16 ≈ 102` minutes of reading against the task's
120-minute floor. The continuation's 110-minute wall marker (03:31 UTC from the 01:41:20 start) was
met. The 18-minute reading shortfall is recorded as a defect in the note, not hidden.

## 2. Fetched files (byte counts as written; kept copies live in the ignored
`results/gather_2240_20261202/generated/`, because the repository's `.gitignore` lists
`/results/**/generated/` but not a top-level `generated/` subdirectory)

| File | Bytes | What it is | Kept? |
| --- | --- | --- | --- |
| `arxiv_param_matching.xml` | 0 | first arXiv API attempt, 403 with empty body | deleted |
| `ax.xml` | 134 | second arXiv API attempt, `403 Forbidden` HTML | deleted |
| `oa1.json` | 71,728 | OpenAlex full-text search (discarded as too noisy) | deleted |
| `oa2.json` | 13,868 | OpenAlex `title.search:parameterized string` listing used for the sweep | kept |
| `eq.pdf` | 563,168 | S2240-59 arXiv:2104.14171 | deleted |
| `eq.txt` | 38,393 | its text, abstract + framing read only | kept |
| `dyn.pdf` | 1,049,087 | S2240-60 LIPIcs 254:50 | deleted |
| `dyn.txt` | 74,727 | its text, abstract + §1 opening read only | kept |
| `pst.pdf` | 1,322,850 | S2240-58 CEUR Vol-2568 paper 9 | deleted |
| `pst.txt` | 38,802 | its text, the body read | kept |
| `perm.pdf` | 2,032,030 | S2240-61 Algorithms 12(4):73 | deleted |
| `perm.txt` | 55,425 | its text, §1–§3.1 read | kept |
| `plpf.pdf` | 1,209,867 | ScienceDirect `/pdf` for the pLPF *Variations*: **HTML shell**, not a PDF | deleted |
| `jcss.pdf` | 1,209,781 | ScienceDirect `/pdf` for Baker's JCSS 1996: **HTML shell**, not a PDF | deleted |
| `wt.pdf` | 832,980 | weighted approximate parameterized matching `/pdfft`: HTML shell | deleted |
| `rec.html` | 5,771 | SSRN `10.2139/ssrn.4543219` landing shell, no text | deleted |

Extraction used the existing `scripts/gather2240_pdftotext.py` (text dump only, no analysis). No new
script was written; no file outside this repository and `~/eyeloop/venv` was touched; nothing was
installed.

## 3. Commands of record (abridged)

- `date -u` before every stage and before each edit batch (samples in §1).
- `git status --porcelain`, `git log -3` at 03:14:54 — clean tree, three lane-2 gather commits on top.
- `curl` for metadata: two arXiv API calls, eleven OpenAlex `select=` queries, one Semantic Scholar
  `graph/v1/paper/DOI:` lookup. All are availability lookups, not analysis.
- `curl` for bodies: six PDF attempts (four became PDFs, two returned HTML shells) and one landing page.
- `grep`/`sed` on the extracted `.txt` files for the definition, the `sort` criterion, the sub-permuted
  remark, Lemma/Theorem statements and the `k`-re-encoding definition, at most ~40 lines per look.

## 4. Dated negatives (bodies not obtained)

| Candidate | Route tried | Time (UTC) | Result |
| --- | --- | --- | --- |
| arXiv API listing | `export.arxiv.org`, with and without UA | 03:15:39, 03:15:55 | HTTP 403 |
| *Reconstructing parameterized strings from pSA/pLCP* (SSRN 2023) | `doi.org/10.2139/ssrn.4543219` | 03:19:24 | 5,771-byte HTML shell, no article text |
| *Two Dimensional Parameterized Matching* (CPM 2005, TALG 2014) | OpenAlex title check | 03:17:19 | both `closed`, no OA location |
| *Variations of the parameterized longest previous factor* (JDA) | ScienceDirect `/pdf` | 03:17:32 | 1,209,867-byte HTML, not a PDF |
| B. S. Baker, JCSS 52:28–42 (1996) | Semantic Scholar record → ScienceDirect `/pdf` | 03:21:28, 03:21:34 | 1,209,781-byte HTML shell; journal version still abstract-only |
| Weighted approximate parameterized string matching (AKCE 2017) | ScienceDirect `/pdfft` | 03:16:45 | HTML, not a PDF |

## 5. What was counted, and how

- Sources: 4 added (S2240-58, -59, -60, -61); step total 61. Two were read as bodies (the CEUR index
  paper and the MDPI permuted-matching paper); two were opened only to establish that their sense of
  "parameterized" is fixed-parameter complexity, and they are marked as abstract-only in the table.
- Information items: 5 added (F2240-83 … F2240-87); step total 87. The item already implicit in
  EYE_FACTS fact 34 (noncommuting composition) was **not** re-counted.
- Ideas: 2 added (I2240-31, I2240-32); step total 32, of which four candidates are marked already
  covered in whole or part. None was run, and no Eye data was opened.
- Deduplication: I2240-31 and I2240-32 were checked against the Stage-0 index, against the 30 earlier
  ideas and against `notes/EYE_FACTS.md`. I2240-31 is the only idea in the step that uses a *published
  implementation statistic*; I2240-32 is the only one that needs a declared layout. Neither repeats
  I2240-26 (gapped matching), I2240-14 (covers) or I2237-18 (abelian census).

## 6. Deleted scratch

Deleted after the note was compiled: the four PDFs already summarised, the three HTML shells, the two
arXiv API responses and the discarded OpenAlex full-text response — 5,868,977 bytes in total across
`eq.pdf`, `dyn.pdf`, `pst.pdf`, `perm.pdf`, `plpf.pdf`, `jcss.pdf`, `wt.pdf`, `rec.html`, `ax.xml`,
`arxiv_param_matching.xml`, `oa1.json` — and the whole `generated/gather2240/` directory was then
removed so nothing untracked is left outside an ignored path. Kept: the four extracted `.txt` files
(207,347 bytes total) and `oa2.json` (13,868 bytes), all under the ignored
`results/gather_2240_20261202/generated/`, because they are the only record of what was actually read.
