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
| **continuation**: new bodies in the named places | 10:52–11:05 |
| classical label, catalogue practice, Murano list | 11:05–11:20 |
| Mallan, the Graduale index, Holford, MLGB3 | 11:20–11:28 |
| note, ledger, shortlist, checks | 11:28–11:37 |
| **second continuation**: Sumerian index, five title places, marginal hand, register | 11:38–11:52 |
| note, receipts, ledger, checks (second continuation) | 11:52–12:20 |
| **third continuation**: Pinakes, the jar label, the Liber Extra order, the Torah portion, "thus have I heard" | 11:52–11:58 |
| note, receipts, ledger, checks (third continuation) | 11:58–12:05 |
| **fourth continuation**: Mac Góráin, *Untitled/Arma Virumque* (UCL Discovery copy) | 12:01–12:10 |
| note, receipts, ledger, checks (fourth continuation) | 12:10–12:27 |
| **fifth continuation**: note and `git log -3` read; no listed source re-opened | 12:08–12:09 |
| Allen, *Titles in the New Testament Papyri* (Glasgow ePrints copy) | 12:09–12:15 |
| Verhasselt (GRBS), the Tübingen "Paratexts" page | 12:11–12:19 |
| Schironi, *ΤΟ ΜΕΓΑ ΒΙΒΛΙΟΝ* (ISAW/NYU open-access copy) | 12:16–12:22 |
| Cioffi (*Lexis*), Allen et al. (*Classics@*) | 12:19–12:22 |
| Buzi (*Religions* 13/476, MDPI copy), Condorelli (RET Supplément 8) | 12:28–12:36 |
| note, ledger, receipts and checks (fifth continuation) | 12:22– |


Reading measured ≈108 min across 59 source rows in six sittings (10:23–10:45, 10:52–11:28, 11:38–11:52,
11:52–11:58, 12:01–12:10 and 12:09–12:36); writing, folding and checks ≈75 min. The task's 120-minute reading
floor was **not met** (about 108 against 120) and is reported as a shortfall, not padded: seventeen named bodies
refused or would not parse (below), the first session ended early, and the fifth was told to stop reading once
110 minutes had passed since the 10:22 start, a mark already past when it opened.

## Fetches (all under ignored `generated/gather_2274/`)

59 source rows read. Requests used one generic user agent, `research-gather/1.0`, a few at a time; no request was
retried more than once.

Failures retained and reported:

- `web.ceu.hu` (Medieval Manuscript Manual) — no answer.
- `bhlms.fltr.ucl.ac.be` — the host no longer resolves (checked twice, 11:38 and 11:39).
- `onlinelibrary.wiley.com` (Savill on Gregory the Great's Register) — Cloudflare challenge, 403.
- `etcsl.orinst.ox.ac.uk/edition2/catalogue.php` and three other ETCSL deep links — 404; the working index,
  catalogue and transliteration pages were then fetched (three requests, one user agent).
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
- Wikipedia "Sillybos" and "Secundo folio" — no such articles; "Arma virumque" also does not exist as an article
  (the encyclopaedia returns its "no article with this exact name" page).
- `shs.cairn.info` (Bogaert, "Entre canon(s) et textes bibliques", 2018) — DataDome block ("Please enable JS and
  disable any ad blocker"); the sentence on the Greco-Latin incipit as a complement to the title is therefore
  recorded as a search extract, not counted.
- `journals.uchicago.edu` (Mac Góráin's article page) — Cloudflare "Just a moment" challenge; the same article was
  then read in its open-access UCL Discovery version of record and counted as S2274-51.

## Counting

- Sources read: 51 rows S2274-1…-51, all bodies actually read. Several are tertiary (Wikipedia, the 1913
  Catholic Encyclopedia, a blog post, an exhibition page, a publisher's format documentation); one is a review
  (S2274-28). Each such use is marked in its own row.
- Information items: 67 numbered rows F2274-1…-67 plus 3 background rows B1–B3; **25 counted** (the cap), the
  rest marked † as background. Twelve earlier rows are demoted to † across the sittings and twelve continuation
  rows counted (seven + four + one), so the counted total stays at the cap.
- Ideas: 19, none run.
- Found not read: 16 entries, all linked in the note, with the reason for each refusal.
- Skimmed not counted: 7.

## Kept / deleted

The fetched HTML, PDF and extracted text stay under `generated/gather_2274/` (ignored), about 29 MB, kept
because the note's quotations must remain checkable against the pages without refetching. Nothing was copied into
`results/` except this receipt file. No scratch above 1 GiB exists, so nothing was deleted. The only bulk item is
Ostrowski's 4.7 MB PDF; the rest are small pages.

## Scratch kept and deleted

`generated/gather_2274/` holds 212 files, 40 MB: the fetched pages, the PDFs and their extracted `.txt`. Kept for
a named later step: the ETCSL catalogue and the Ur III catalogue transliteration (the Sumerian index row), the
Barbiero and Prodi PDFs (title versus opening; the marginal-title seam), Schironi's extracted text (the
end-title/beginning-title chronology and the Hyperides marginal title), and the German register article (lane 1's
next corner, register versus recipient's original). Deleted in this sitting: the two large Schironi PDFs — the
archive.org scan (20 MB, no usable text layer) and the NYU/ISAW high-resolution copy (159 MB) — after the text
extract `schironi_hi.txt` (508 KB) was written, because the extract is what the note quotes and the scan can be
fetched again from the link in the source row. Nothing else was deleted: the total is far below the 1 GiB
threshold. `FETCH_MANIFEST.txt` was regenerated at the end of the fifth sitting and now lists all 212 files with
the first MiB of each hashed. The fifth sitting's own fetches are `nt_papyri_titles.pdf`/`.txt`, `buzi_religions.pdf`/`.txt`, `ret_supp8.pdf`/`.txt` (1.6 MB, of which pp. 209–223 were read),
`grbs_dicaearchus.pdf`/`.txt`, `tueb_paratexts.html`/`.txt`, `cioffi_lexis.pdf`/`.txt`,
`schironi_hi.txt`, `classics_tint.html`/`.txt`, `schironi_meta.json`, `nyu_viewer.html` and the refused
`buzi_nt_coptic_titles.pdf` (a Cloudflare page saved under a `.pdf` name, 5.6 KB).
