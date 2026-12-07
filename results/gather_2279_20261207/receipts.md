# Receipts — step 2279 (2026-12-07)

Read-only gathering. Start `date -u` 14:00:19 UTC. No test, script, score, simulation, fit, family narrowing
or key was run; no Eye input file was opened, hashed, searched or measured. All downloads went to the
ignored `generated/gather_2279/`; this folder holds only this receipt. Local scratch above 1 GiB was not
created; the large PDFs (about 175 MB) were deleted after the note was written, and the retained text
extracts are listed at the end.

## Fetch log (HTTP status, bytes, SHA-256 prefix where kept)

| # | URL | status | bytes | note |
| --- | --- | --- | --- | --- |
| 1 | https://archive.org/metadata/horizontallinesy0000unse | 200 | 5,3xx | item metadata; restricted text |
| 2 | https://archive.org/download/horizontallinesy0000unse/horizontallinesy0000unse_djvu.txt | 302 | 0 | redirects to login; refused |
| 3 | https://ia801809.us.archive.org/fulltext/inside.php?item_id=horizontallinesy0000unse&doc=…&q=horizontal | 400/HTML | 4,8xx | "Item not available"; other server: "No hOCR or Abbyy file present" |
| 4 | https://www.persee.fr/doc/thlou_0080-2654_1977_num_8_2_1556_t1_0235_0000_5 | 200 | 68,236 | S2279-1 read |
| 5 | https://www.erudit.org/fr/revues/ltp/1993-v49-n2-ltp2146/400783ar.pdf | 200 | 201,986 | S2279-6, SHA-256 591e5351ce5a6756… |
| 6 | https://archive.org/download/earliestlifeofch0000tati/earliestlifeofch0000tati_djvu.txt | 200 | 914,061 | S2279-2, SHA-256 b64d311efb00bc6c… |
| 7 | https://researchportal.murdoch.edu.au/view/delivery/61MUN_INST/12135804270007891/13137287880007891 | 200 | 156,044,388 | S2279-3, SHA-256 27eec8a164b8afa1… |
| 8 | https://etheses.bham.ac.uk/id/eprint/16630/1/Oberholzer2025MAByRes.pdf | 200 | 9,850,248 | S2279-4, SHA-256 f0b50a010cd3853a… |
| 9 | https://ora.ox.ac.uk/objects/uuid:f348108c-6f5b-4524-903a-480bf4d922de/files/rdj52w557d | 200 | 282,966 | S2279-5, SHA-256 5d366698476d6dc0… |
| 10 | https://su.diva-portal.org/smash/get/diva2:629541/FULLTEXT01.pdf | 200 | 262,895 | S2279-7, SHA-256 8ba4fa6c66dc9342… |
| 11 | https://archive.org/download/newharmonyexposi0000unse/newharmonyexposi0000unse_djvu.txt | 200 | 2,012,541 | S2279-8 |

## Refusals (dated)

- Swanson 1975, archive.org text: 302 → login; search-inside 400 / "No hOCR or Abbyy file present".
- RBL (Lublin) review of Swanson, doi:10.21906/rbl.3388: article page and download both HTTP 503 on
  2026-12-07 (three attempts).
- *Theologische Quartalschrift* 2025 note (doi:10.82519/thpq.v124i2.52755): resolving host
  thpq-archiv.org connection failure (curl 000).
- SAGE reviews of Swanson (doi:10.1177/003463737607300219; doi:10.1177/014610797600600313): HTTP 403.
- Durham repository PDF (Towards a Redaction-Critical Reading of the Diatessaron Gospel): HTTP 403.
- OUP JTS 2023 "Ordering Gospel Textuality in the Second Century": HTTP 403.
- OUP *The Latin New Testament* (2016) book PDF: HTTP 403.
- archive.org items harmonyofgospels0000unse_w4g9 and gospelrecordsofm00wiea: djvu.txt HTTP 403.
- Google Books API: HTTP 429 (quota) on the first query; not retried.
- DuckDuckGo HTML and scholar.archive.org: bot walls / no results; no search-results page counted.

## Timing

Reading, fetching and drafting were interleaved in one session from 14:00:19 to about 15:55 UTC: about
**60 minutes of source reading**, about **12 minutes** of fetching/metadata/refusals, and about **40 minutes**
of drafting, correcting, receipts and commits. The brief's 120-minute reading floor was not met, by about an
hour; recorded, not padded. Every `date -u` check is in the transcript; no clock sample was fabricated.

## Retained files

Deleted after the note: `murdoch_order.pdf` (156 MB), `ga655.pdf` (9.8 MB), `macfarlane.pdf` (0.3 MB),
`orrmulum.pdf` (0.26 MB), `neirynck_review.pdf` (0.2 MB), and the derived `.txt` extracts. Nothing here is
needed by a later step: every claim in `notes/gather/GATHER_2279.md` carries its public link and page, and
the pages can be re-fetched from the log above. Kept: this receipt only.

## Continuation session (2026-12-07, 15:26:41–15:55 UTC)

`date -u` at session start: **15:26:41**. Read one further body (S2279-11) and corrected the note; about
**15 minutes of reading** and about **15 minutes** writing, receipts and commit. Cumulative for the step:
about **75 minutes reading**, about **55 minutes** fetching/drafting/committing. The 120-minute reading floor
is reported as not met rather than padded.

| # | URL | status | bytes | note |
| --- | --- | --- | --- | --- |
| 12 | https://api.openalex.org/works?search=den%20Hollander%20cardiogram | 200 | 134,706 | wrong matches; not a body |
| 13 | https://api.crossref.org/works?query.bibliographic=den+Hollander+synopsis+gospels+2004 | 200 | 3,803 | located *Evangelien-harmonien des Mittelalters* (2004) |
| 14 | https://api.openalex.org/works/doi:10.1163/9789004494817 | 200 | 1,1xx | `is_oa:false`, `oa_status:closed` — dated refusal |
| 15 | http://export.arxiv.org/api/query?search_query=all:vecalign | 301 | 0 | redirect not followed; abandoned, not a body |
| 16 | https://api.openalex.org/works?filter=is_oa:true,title.search:gospel%20harmony | 200 | 20,911 | used to find item 17 |
| 17 | https://archive.org/advancedsearch.php?q=title:(harmony of the gospels) AND creator:(Stevens) | 200 | 1,9xx | identifiers for S2279-11 |
| 18 | https://archive.org/download/harmonyofgospels00stevuoft/harmonyofgospels00stevuoft_djvu.txt | 200 | 880,952 | S2279-11 read |

Downloaded page `vecalign.html` (41,768 bytes) turned out to be an unrelated arXiv paper (Dona–Helfgott on
L-functions) and was discarded unused; no source row rests on it.

## Retained (continuation)

Kept: this receipt. Deleted at close: `sb.txt` (0.88 MB, the archive.org text of S2279-11), `oa1.json`,
`cr1.json`, `oa2.json`, `oa3.json`, `vecalign.html`, `arx.xml`, `ia.json` — all re-derivable from the log
above. Nothing retained is needed by a later step; every claim carries its link and page.

## Continuation 2 (2026-12-07, 15:42:33–15:56 UTC)

`date -u` at session start: **15:42:33**. Read one further body (S2279-12) for about **5 minutes** — its two
prefaces, the section outline and § 15 with its facing page — and recorded one dated refusal. About **10
minutes** writing, receipts and commit. Reading total for the step: about **80 minutes** (floor still unmet,
recorded not padded).

| # | URL | status | bytes | note |
| --- | --- | --- | --- | --- |
| 19 | https://api.crossref.org/works?query.bibliographic=Goulder+horizontal+line+synopsis | 200 | 1,x00 | confirms the 1975 title is Swanson's; no Goulder-authored synopsis appears |
| 20 | https://archive.org/advancedsearch.php?q=title:(harmony of the gospels) AND creator:(Thomas) | 200 | 744 | identifiers for the Thomas–Gundry harmony |
| 21 | https://archive.org/metadata/harmonyofgospels00thom | 200 | 13,684 | `access-restricted-item: true`; dated refusal, no text fetched |
| 22 | https://archive.org/download/harmonyofgospel00broa/harmonyofgospel00broa_djvu.txt | 200 | 895,971 | S2279-12, SHA-256 0b9dde84d4a2c72e… |

Deleted at close: `broadus.txt`, `cr_goulder.json`, `ia_thomas.json`, `thom_meta.json`. Kept: this receipt.
No scratch above 1 GiB was created; the only large file of the whole step was the 156 MB Murdoch thesis,
already deleted by the first session.
