# Gather 2295 — fetches (2026-12-08 UTC)

All pages and volumes are under the ignored `generated/gather_2295/` directory. Nothing here is committed;
no long text was copied into the repository. Client string used for every request: `research-reader/1.0`.

## Volumes (one public teaching mirror, not the publisher)

| file | URL | bytes | volume date | DOI |
|---|---|---|---|---|
| `hc2021.pdf` | `https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/HistoCrypt2021.pdf` | 71,511,077 | HistoCrypt 2021 | (proceedings of the 4th conference) |
| `hc2023.pdf` | `.../PDF/Proceedings_HistoCrypt_2023.pdf` | 99,377,126 | HistoCrypt 2023 | (6th conference) |
| `hc2024.pdf` | `.../PDF/Proceedings_HistoCrypt_2024.pdf` | 81,623,318 | 25–27 June 2024 | `10.58009/aere-perennius0084` (NEALT 53) |
| `hc2025.pdf` | `.../PDF/HistoCrypt_2025_proceedings.pdf` | 45,067,382 | 16–18 June 2025 | `10.58009/aere-perennius0158` (NEALT 58) |

Text layers were extracted once per volume with `pypdf` into `hc20xx_all.txt` (508–942 kB each) so that
pages could be read with `sed -n` and `awk` by page marker rather than printed whole. Printed page = PDF page
minus 11 (2021, 2023), minus 9 (2024), minus 14 (2025); the per-paper `#page=` anchors in the note use the PDF
page number.

## Contents pages read (pdf page)

- 2024: pdf 8–9 (printed viii–x), 31 items.
- 2025: pdf 12–13 (printed x–xi), 19 items, second page carries the remainder.
- 2023: pdf 10 (printed ix–x), 20 items.
- 2021: pdf 10 (printed ix–x), 18 items.

## Mirror listing (route R2295-4)

`https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/` → HTTP 200, four HistoCrypt files
(2021, 2023, 2024, 2025). **No 2026 volume.**

## 2026 routes tried (Stage 5), all dated 2026-12-08

| request | result |
|---|---|
| `https://api.core.ac.uk/v3/works/420076848` | 200, metadata (authors, output id) |
| `https://api.core.ac.uk/v3/outputs/758311610` | 200, `sourceFulltextUrls` = DiVA URN + Tartu bitstream |
| `https://urn.kb.se/resolve?urn=urn:nbn:se:su:diva-257061` | 200 → `su.diva-portal.org/smash/record.jsf?pid=diva2:2075854`, **Anubis proof-of-work page** |
| `https://su.diva-portal.org/smash/get/diva2:2075854/FULLTEXT01.pdf` | **404** |
| `https://su.diva-portal.org/dice/oai?verb=GetRecord&identifier=oai:DiVA.org:su-2075854` | **noRecordsMatch** |
| `https://dspace.ut.ee/server/api/core/bitstreams/31718ebb-…/content` | **connection timeout, 45 s** |
| `https://api.openalex.org/works?search=automatic alphabet identification …` | 200; `pdf_url` = the same dspace bitstream |
| `https://api.unpaywall.org/v2/10.58009/aere-perennius0158?email=…` | **404** (no record; used as a control) |
| `https://api.base-search.net/…` | **access denied for this IP/user agent** |
| `https://api.core.ac.uk/v3/outputs/758311610/download` | 302 to a **Cloudflare CDN interstitial** |

No paywall or login was bypassed; the Anubis challenge and the Cloudflare interstitial were left unsolved.

## ecp.ep.liu.se (checked for the 2019 annealing paper, Stage 6)

`https://ecp.ep.liu.se/index.php/histocrypt/issue/archive` → 200, six issues; issue 17 is HistoCrypt 2019 but
serves a cover page only, so the 2019 paper was used second-hand through the 2023 and 2024 papers' descriptions
(recorded in the note, not counted).

## Kept, and why

The four proceedings PDFs (287 MB total) are kept under the ignored `generated/` area because the note's page
anchors point into them and a later step may need to re-check a quotation; they are reproducible from the URLs
above and are not needed for the argument. Nothing was deleted: the whole footprint is 287 MB, well under the
1 GiB cleanup threshold in the task.
