# Receipts — step 2274, texts known by their opening words (lane 1)

Read-only gathering, 2026-12-07. Wall clock from `date -u`. No test, score, simulation, fit or key was run; no
eye input file was opened, hashed, searched or measured.

## Clock

| mark | UTC |
| --- | --- |
| start | 10:22:12 |
| duplicate screen closed | ~10:26 |
| stage 1 (TEI, NDL) | ~10:26–10:30 |
| stage 2 (DIMEV, In Principio) | ~10:30–10:35 |
| stage 3 (Cantus, AH, Urban VIII) | ~10:35–10:39 |
| stage 4 (decretals) | ~10:39–10:42 |
| stage 5 (title/opening/references) | ~10:42–10:45 |
| first note and fold | ~10:45–10:52 |
| **continuation**: new bodies in the named places | 10:52–11:10 |
| classical label, catalogue practice, Murano list | 11:10–11:25 |
| Mallan, the Graduale index, Holford, MLGB3 | 11:25–11:36 |
| note, ledger, shortlist, checks | 11:36–12:30 |

Reading measured ≈50 min across 39 source rows in two sittings (10:23–10:45 and 10:52–11:20); writing, folding
and checks ≈50 min. The first receipt carried estimated stage times; this one records the continuation separately.
The task's 110-minute reading target was **not met** (50 against 110) and is reported as a shortfall, not padded;
part of the cause is the fetch failures below, and part is that the run moved to writing once the useful bodies
in the named places had been read.

## Fetches (all under ignored `generated/gather_2274/`)

39 source rows read. Requests used one generic user agent, `research-gather/1.0`, a few at a time; no request was
retried more than once.

Failures retained and reported:

- `web.ceu.hu` (Medieval Manuscript Manual) — no answer.
- `bhlms.fltr.ucl.ac.be` — no answer.
- National Diet Library glossary deep link — 404 (index reached).
- British Library glossary URL — redirected to a generic page.
- ORCA PDF of Gibbons on titles — 403.
- `newadvent.org/cathen/05010a.htm` — requested as "Diplomatics", returned "St. Dionysius"; not read as a body.
- `persee.fr` (M. R. James on cataloguing) — first page only; the PDF is behind an altcha challenge.
- `corsanoandwilliman.org` "Probatoria" — Cloudflare challenge; the Sorbonne lending rule is therefore not counted.
- `loc.gov` name-title manual and MARC 130/240 — 403 to the fetch; the OCLC 240 page was read instead.
- `home.uni-leipzig.de` — host did not answer; Murano's *Initia* was read from the Wayback Machine.
- `dialnet.unirioja.es` Oviedo article — PDF downloaded but structurally corrupt (pypdf: invalid /Pages).
- `theleme.enc.sorbonne.fr` — no answer.
- Wikipedia "Sillybos" and "Secundo folio" — no such articles.

## Counting

- Sources read: 35 rows S2274-1…-35, all bodies actually read. Several are tertiary (Wikipedia, the 1913
  Catholic Encyclopedia, a blog post, an exhibition page, a publisher's format documentation); one is a review
  (S2274-28). Each such use is marked in its own row.
- Information items: 53 numbered rows F2274-1…-53 plus 3 background rows B1–B3; **25 counted** (the cap), the
  rest marked † as background. Seven earlier rows were demoted to † and seven continuation rows counted, so the
  counted total stays at the cap.
- Ideas: 14, none run.
- Found not read: 16 entries, all linked in the note, with the reason for each refusal.
- Skimmed not counted: 6.

## Kept / deleted

The fetched HTML, PDF and extracted text stay under `generated/gather_2274/` (ignored), about 13 MB, kept
because the note's quotations must remain checkable against the pages without refetching. Nothing was copied into
`results/` except this receipt file. No scratch above 1 GiB exists, so nothing was deleted. The only bulk item is
Ostrowski's 4.7 MB PDF; the rest are small pages.
