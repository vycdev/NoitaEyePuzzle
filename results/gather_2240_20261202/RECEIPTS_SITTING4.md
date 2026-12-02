# Step 2240 · fourth sitting receipts (2026-12-02, lane 2)

Reading only. No test, solver, simulation, glyph count, statistic, fit or render. Files were fetched
into `generated/gather2240_s4/` (ignored) and read with `sed -n`/`grep`; the ignored folder is deleted
before the commit, so the byte counts below are the receipt of record.

## Clock (all from `date -u`, seconds included)

| UTC | What had just happened |
| --- | --- |
| 2026-12-02 02:46:34 | start of the fourth sitting; `git status --porcelain` clean, `git log -3` read |
| 02:52:31 | after Fredriksson–Mozgovoy body and the approximate/2-D paper |
| 02:53:59 | directed search for a random-string parameterized count (none found) |
| 02:55:23 | order-preserving-squares and partition bodies read |
| 02:56:24 | pLPF Wayback 404; WVU dissertation 403 |
| 02:57:12 | pLPF host `par.cse.nsysu.edu.tw` timed out (exit 28, 60 s) |
| 02:57:40 | Abelian-periods body read |
| 02:59:44 | necklace averages and binary p-suffix bodies read |
| 03:03:47 / 03:04:10 | gapped-pattern paper read; `PSC 2018` index scanned |
| 03:04:33 / 03:05:44 | interrupted-period paper read; note compilation begins |
| 03:07:23 | note compiled, budget check passed, commit 2daba1a33 pushed to origin main |

Reading clock for this sitting: 02:46:34 → ~03:05 = about 19 minutes. Whole step: about 78 minutes
against the 120-minute floor; recorded as a defect in the note's Limits section.

## Files fetched (bytes)

Bodies converted to text with `scripts/gather2240_pdftotext.py` (pypdf; no analysis):

| File | bytes | Used as |
| --- | --- | --- |
| `fm.pdf` / `fm.txt` | 193,663 / 26,448 | S2240-42 Fredriksson–Mozgovoy (Joensuu A-2006-2) |
| `aprx.pdf` / `aprx.txt` | 225,410 / 44,843 | S2240-43 Hazay–Lewenstein–Sokol, approximate + 2-D |
| `opsq.pdf` / `opsq.txt` | 2,242,508 / 63,082 | S2240-44 order-preserving squares (CPM 2023) |
| `opmis.pdf` / `opmis.txt` | 353,218 / 40,086 | S2240-45 order-preserving `k` mismatches (arXiv 1309.6453) |
| `part.pdf` / `part.txt` | 999,009 / 41,344 | S2240-46 partition variant (Mathematics 2024) |
| `pbin.pdf` / `pbin.txt` | 179,782 / 29,711 | S2240-47 binary parameterized suffix arrays (PSC 2008) |
| `jum.pdf` / `jum.txt` | 730,676 / 38,361 | S2240-48 jumbled search (PSC 2009) |
| `abp.pdf` / `abp.txt` | 184,023 / 20,201 | S2240-49 Abelian periods (PSC 2012) |
| `neck.pdf` / `neck.txt` | 175,048 / 25,130 | S2240-50 average runs/squares in necklaces (PSC 2010) |
| `abcov.pdf` / `abcov.txt` | 268,789 / 28,636 | S2240-51 Abelian covers and runs (PSC 2014) |
| `runs.pdf` / `runs.txt` | 179,285 / 28,380 | S2240-52 "parameterized" runs formulation (PSC 2011) |
| `gap.pdf` / `gap.txt` | 235,292 / 47,582 | S2240-53 parameterized dictionary matching with one gap (PSC 2018) |
| `intr.pdf` / `intr.txt` | 118,055 / 12,254 | S2240-54 interrupted period (PSC 2015) |

Index pages used only to find the above: `e08.html` 9,368 · `e09.html` 9,408 · `e10.html` 7,966 ·
`e11.html` 8,671 · `e12.html` 6,765 · `e14.html` 8,534 · `e15.html` 6,522 · `e18.html` 6,759 ·
`p07.html` 4,868.

Metadata lookups only (no body): `oa1.json` 41,118 · `oa2.json` 29,710 · `oa3.json` 47,372 ·
`s.json` 174 (HTTP 429 body) · `wb1.json` 92 (no snapshot).

## Refusals and dead ends (all in the note's "Found, not read")

| Route | Result |
| --- | --- |
| `www.mimuw.edu.pl/~rytter/MYPAPERS/` (index) | 403, 306-byte HTML |
| `www.mimuw.edu.pl/~kubica/publications/` | 403, 306-byte HTML |
| `mimuw.edu.pl/~kubica/publications/2011-tcs-paramlpf.pdf` (Wayback availability API) | no snapshot |
| `web.archive.org/.../par.cse.nsysu.edu.tw/.../Parameterized longest previous factor.pdf` | 404 |
| `par.cse.nsysu.edu.tw/resource/paper/2022/220104/...pdf` | timeout at 02:57:12, and again earlier |
| `researchrepository.wvu.edu/...article=5727` | 403, 5,632-byte HTML |
| `researchportal.murdoch.edu.au/.../A-prefix-array-for-parameterized-strings` | 200, 710,605 bytes, no full text |
| `scholar.archive.org/search?q="parameterized longest previous factor"` | 4,428-byte JS shell |
| `cs.uef.fi/~fredriks/publications.html` | 403, 261 bytes |
| `api.semanticscholar.org` | HTTP 429 |
| `export.arxiv.org` API (with and without UA) | 403, 134-byte bodies |
| `citeseerx.ist.psu.edu/search` | 404 |
| `html.duckduckgo.com` | 15,154-byte page with no result links |

`ftp://www.cs.uku.fi/pub/Reports/A-2006-2.pdf` and `https://cs.uef.fi/pub/Reports/A-2006-2.pdf` did
work — that is the Fredriksson–Mozgovoy body (S2240-42).

## Greps run (Stage 0 index and counts)

- `grep -rn -i -E "parameteri[sz]ed|prev.encoding|p-string|isomorphic string|order-preserving|jumbled match" notes/IDEAS.md notes/EYE_FACTS.md notes/GATHER_SHORTLIST.md notes/gather/*.md` → 6 hits
  outside `GATHER_2240.md`, in `notes/IDEAS.md` and `notes/gather/GATHER_2219.md`; the same grep with
  `abelian` added was already indexed in the earlier sittings. No new repository fact duplicates this
  sitting's items; the overlap check for each idea is in the note's Stage 4.
- Row counts after this sitting: `grep -c '^| S2240-'` = 54, `'^| F2240-'` = 75, `'^| I2240-'` = 26.
- The note is 1,308 lines. Sources added: S2240-42..54 (13). Items added: F2240-60..75 (16). Ideas
  added: I2240-19..26 (8).

## Counts for the whole step

54 sources · 75 information items · 26 ideas · 0 tests run · 0 glyph counts · 0 fits · 0 renders.

The step's information-item count is far above the guideline of about 25 because it spans four
sittings; the note's Stage 5 records that as a defect rather than dropping material. Items the
repository already held are marked "already covered" in Stage 4 and are not counted.
