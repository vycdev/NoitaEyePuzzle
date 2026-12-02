# Step 2240, fifth sitting — receipts

Gathering only: reading, `curl`, `grep`, `sed`, `head`. No test, solver, simulation, glyph count,
statistic on the eyes, fit, render, decoder or actual-input read in this sitting.

## Clock samples (`date -u`, seconds included)

| UTC | Event |
| --- | --- |
| 2026-12-02 03:08:05 | resumed; `git status --porcelain` empty, `git log -3` = 654c60cec / 2daba1a33 / 29f8187aa |
| 2026-12-02 03:08:41 | first fetch attempts (Purdue BRICS 404, CiteSeerX 404) |
| 2026-12-02 03:08:59 | ENDM DOI 200 but 2,667-byte consent shell; ScienceDirect `/pdf` 403, 832,980-byte HTML |
| 2026-12-02 03:09:09 / 03:09:13 / 03:09:17 | arXiv API queries (empty; `https` route 403, 134 bytes) |
| 2026-12-02 03:09:31 | Palermo `fitforthem` record, 200 but 133,770 bytes and no attached PDF |
| 2026-12-02 03:09:47 | EYE_FACTS duplicate check (`commut`, `period set`, `border`) |
| 2026-12-02 03:10:51 | Stage 5 count table re-read before editing |
| closing sample | in the note's closing paragraph |

## What was read (byte counts of the fetched or consulted file)

| Document | Route | Bytes | Read |
| --- | --- | --- | --- |
| Apostolico–Giancarlo 2008 abstract (DAM 156:1389–1398) | publisher abstract via the search tool, four mirror records (ScienceDirect landing, Padua `11577/2268854`, `fitforthem` record, researchr, DBLP volume 156) | abstract ≈ 2.4 KB of text across the records; `fitforthem` page 133,770 bytes | the full abstract, clauses (a)–(c), the repetition paragraph, the binary corollary |
| *Periods and borders of random words*, STACS 2016 | abstract via the search tool | abstract ≈ 0.6 KB | the abstract only |
| *An inequality for the number of periods in a word* (context only) | search snippet showing its Theorem 3 and the `E[B_i] = k^{-i}` derivation | ≈ 1.5 KB | the snippet only — **not counted as a source**; listed in "Found, not read" |
| Hamai et al. `σn` p-squares abstract, Kociumaka et al. DLT 2014 note | search tool | ≈ 3 KB | used only to confirm F2240-19/F2240-20, which were already read as bodies |
| ESA 2025 `k`-runs/p-squares PDF snippet | search tool | ≈ 2 KB | used only to confirm F2240-21; already read as a body |

## Routes refused in this sitting (all dated above)

- `cs.purdue.edu/homes/ayg/.../AG-08-1.pdf` — 404.
- `citeseerx.ist.psu.edu/document?doi=10.1.1.150.9133` — Wayback 404, 4,636 bytes.
- `doi.org/10.1016/j.endm.2005.07.030` — 200 but a consent shell, no article text.
- `sciencedirect.com/.../S1570866712001013/pdf` — 403.
- `export.arxiv.org/api/query` — 403 (134 bytes) over `https`; the `http` route returned nothing.
- `fitforthem.unipa.it/rep:6533b833fe1ef96bd129b710` — 200, no file attached (repository metadata only).
- OpenAlex lookups: two DOIs guessed from memory resolved to unrelated papers (star graphs, grid
  recognition); the title search then supplied the correct DOIs, which is recorded so the guessed-DOI
  error is not mistaken for a closed route.

## Duplicate checks

- `grep -i 'parameterized' notes/EYE_FACTS.md` → 0 hits: the facts file does not use the word, so no
  information item here duplicates a recorded Eye fact by name.
- `grep -i 'commut\|period set\|border' notes/EYE_FACTS.md` → 8 lines; facts 11, 13, 14, 23 and 34
  carry the noncommutation results, which is why I2240-27 is marked *partly already covered* and the
  F2240-76 note cross-references fact 34 instead of claiming a new test.
- The stage-0 index for this step was written in the first sitting and is unchanged.

## Scratch

`generated/g2240/` held `t.bin` (196 B), `endm.pdf` (2,667 B), `plpfvar.pdf` (832,980 B), `ax.xml`
(134 B) and `fit.html` (133,770 B). All were deleted at the end of the sitting; only this receipt, the
note and the pending rows are kept.

## Addendum: the two bodies reached after the first receipt draft

| Document | Route | Bytes | Read |
| --- | --- | --- | --- |
| Š. Holub, J. Shallit, *Periods and Borders of Random Words*, STACS 2016 | `drops.dagstuhl.de/storage/00lipics/lipics-vol047-stacs2016/.../LIPIcs.STACS.2016.44.pdf` (note the zero-padded `vol047`; `vol47` 404s) | 616,512 B PDF | §1–§5: Theorem 3, Lemma 4, Theorem 5's recurrence, Lemma 6, Theorem 8, the `α_ℓ` and `ν_ℓ(r)` tables |
| E. M. Osterkamp, D. Köppl, *Extending the Parameterized Burrows–Wheeler Transform*, DCC 2024/25 slides | `koeppl.github.io/bin/paper/dcc24epbwt.s.pdf` | 312,796 B, 26 pp. | the slides on `prev`, rotation instability, the Hashimoto encoding, the extended order; read as rendered slide text, the PDF text layer being glyph-index noise |

Both are counted as S2240-56 and S2240-57. The STACS body is CC-BY and its numbers are quoted as
published (`α_2 = 1.6411649…`, `α_5 = 0.302017…`, `ν_2(0) = 0.2677868`); no arithmetic on them was
performed for the eyes.

Closing samples: `2026-12-02T03:14:29Z` (commit and push of e2488698a), `date -u` each time. Scratch `generated/g2240/` deleted before the commit; nothing else removed.
