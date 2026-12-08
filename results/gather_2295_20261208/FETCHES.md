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

## Second session (2026-12-08 02:29–02:50 UTC)

| file | URL | bytes | date | result |
|---|---|---|---|---|
| `kopal2019.pdf` / `.txt` | `https://ep.liu.se/ecp/158/012/ecp19158012.pdf` | 7,900,122 | 2019-06-12 | 200, PDF, text extracted (40,192 chars) |
| — | `https://ep.liu.se/en/conference-issue.aspx?series=ecp&issue=158` | 22,983 | 2019 issue | 200; article 12 found by title |
| — | `https://dspace.ut.ee/server/api/core/bitstreams/31718ebb-…/content` (retry) | — | — | connection timeout again (02:36) |
| — | `http://export.arxiv.org/api/query?search_query=all:"alphabet identification" AND all:cipher` | — | 2026-12-08 | 200, `totalResults` 0 |
| — | `https://api.semanticscholar.org/graph/v1/paper/search?query=…` | — | 2026-12-08 | **429** rate-limited |
| — | `https://ecp.ep.liu.se/index.php/histocrypt/issue/archive` | 15,710 | 2026-12-08 | six issues, stops at 2023 → no 2026 volume |
| — | `https://decrypt-project.eu/results/` and `/deliverables/` | — | 2026-12-08 | 200 / 404; no deliverable PDFs listed |

No paywall or login was bypassed. The Poor Clares paper (S2295-27) and the four volumes were read from the
already-cached mirror text; nothing was re-fetched for them.

Kept: `kopal2019.pdf`/`.txt` (7.9 MB) because F2295-26/-27 quote it and a later step may re-check; the four
proceedings PDFs as before. Total footprint under `generated/gather_2295/` is about 295 MB, below the 1 GiB
cleanup threshold, so nothing was deleted.

| `prey1649.pdf` / `.txt` | `https://ecp.ep.liu.se/index.php/histocrypt/article/download/392/350` | 1.4 MB | 2022-06 | 200, PDF (22 pp. incl. appendices), text extracted (61,101 chars) |
| — | `https://ecp.ep.liu.se/index.php/histocrypt/issue/view/49` (2022) and `/view/77` (2023) | — | 2026-12-08 | 200; 2022 titles listed and screened against the record; 2023 issue confirms the volume already read |
| — | `https://api.openalex.org/works?search=Efficient Cryptanalysis of Homophonic Substitution Ciphers` | — | 2026-12-08 | 200; Dhavare et al. 2013 has **no OA location** (`oa_url` null) → not read, dated refusal |
| — | two SJSU master's projects surfaced by the same query (`scholarworks.sjsu.edu/cgi/viewcontent.cgi?article=1505`, `article=1359`) | — | 2026-12-08 | HTTP 200 but an **HTML interstitial** to this client, not the PDF; one attempt each, not retried |

The Dhavare et al. 2013 numbers in F2295-26 are quoted as Kopal 2019 quotes them (2nd-hand inside a 1st-hand body),
which the row says; the Cryptologia original stays unread.

| `dnn2022.pdf` / `.txt` | `https://ecp.ep.liu.se/index.php/histocrypt/article/download/394/352` | 0.4 MB | 2022-06 | 200, PDF (9 pp.), text extracted |
| `zodiac340.pdf` / `.txt` | `https://arxiv.org/pdf/2403.17350v1` | 4.5 MB | 2024-03-26 | 200, PDF (62 pp.), text extracted (155,738 chars) |
| `viette2022.pdf` / `.txt` | `https://ecp.ep.liu.se/index.php/histocrypt/article/download/402/360` | 0.2 MB | 2022-06 | 200, PDF (6 pp.), text extracted (10,348 chars) |
| — | `https://decode.es/` and `/lander` | — | 2026-12-08 | 200 → redirect; **parked domain for sale, 403** — the DECODE database is not at that address this step; no key entry could be read |
| — | `https://ecp.ep.liu.se/index.php/histocrypt/issue/view/18` (2020) | 10,195 | 2026-12-08 | 200 but **no article list** (cover/preface only); no 2020 bodies reachable there |

Quotation audit (2026-12-08): every quoted fragment of S2295-26, -27, -28, -29 and -30 was tested against the
extracted text with a normalised-whitespace search; the only mismatches were the two flattened superscripts
(2^285/2^232) and one percent sign, all corrected in the note. The Z340 correction (408 vs the 340-letter
65-homophone *test* cipher) was made after the first draft mis-merged the two.

Kept: the five PDFs of this session (Kopal 2019, 1649 pair, DNN study, Z340, plus the earlier volumes) under
`generated/gather_2295/`, total about 305 MB, below the 1 GiB cleanup threshold; nothing deleted.

## Third session (02:47–03:13 UTC)

| target | URL | result |
|---|---|---|
| Dhavare, Low & Stamp 2013, author copy | https://www.cs.sjsu.edu/faculty/stamp/RUA/homophonic.pdf | 200, 1,971,703 B, 45 pp., text extracted with pypdf (80,530 chars) |
| DECODE (old address) | http://decode.mozgan.me/ , https://decode.mozgan.me/index.php | expired/self-signed certificate; 302 to ww17.mozgan.me (parked) |
| DECODE portal | https://de-crypt.org/decrypt-web/RecordsSearch | 200 (173,565 B), form posting to /decrypt-web/RecordsList |
| DECODE record detail | https://de-crypt.org/decrypt-web/Record?id=1120 | 404 |
| other DECODE hosts | decode.ut.ee, decode.histocrypt.eu, decode.histocrypt.org | do not resolve |

## Third session (02:47–03:00 UTC)

| target | URL | result |
|---|---|---|
| Dhavare, Low & Stamp 2013 (authors' copy) | https://www.cs.sjsu.edu/faculty/stamp/RUA/homophonic.pdf | 200, 1,971,703 B, 45 pp.; text via pypdf, 80,530 chars |
| Sanguino, SSC Part 2 (challenge statement) | https://mysterytwister.org/media/challenges/pdf/mtc3-sanguino-02-SSC-02-en.pdf | 200, 315,889 B, 10 pp. (text 4,421 chars) |
| Sanguino, SSC Part 1 | https://mysterytwister.org/media/challenges/pdf/mtc3-sanguino-01-SSC-01-en.pdf | 200, 315,604 B, 10 pp.; same explanatory text, different ciphertext — checked, not counted |
| DECODE (old address) | http://decode.mozgan.me/ , https://decode.mozgan.me/index.php | expired/self-signed certificate; 302 to ww17.mozgan.me (parked) |
| DECODE portal | https://de-crypt.org/decrypt-web/RecordsSearch | 200 (173,565 B); form posting to /decrypt-web/RecordsList |
| DECODE record detail | https://de-crypt.org/decrypt-web/Record?id=1120 | 404 |
| other DECODE hosts | decode.ut.ee, decode.histocrypt.eu, decode.histocrypt.org | do not resolve |

No paywall or login was approached; the two 404/expired results are recorded as routes, not sources.

## Late probes on the DECODE portal (03:00–03:04 UTC), all refused

| path | result |
|---|---|
| `/decrypt-web/RecordsList` | 200, 154,934 B; PHPMaker-style list, 506 pages, sort parameters only, no record-id link in the markup |
| `/decrypt-web/api/records?year=1547` | 401 (no anonymous API) |
| `/decrypt-web/RecordDetails?id=1120`, `/RecordView?id=1120` | 404 |

## Fourth session (03:00–03:13 UTC)

| target | URL | result |
|---|---|---|
| Timm, *How the Voynich Manuscript was created* (arXiv:1407.6639v3) | https://arxiv.org/pdf/1407.6639v3 | 200, 1,536,594 B, 96 pp. (with addendum); text via pypdf, 206,912 chars |

One request, generic user agent, no paywall or login approached; the paper is an arXiv preprint, recorded as such in
S2295-34. Kept under `generated/gather_2295_s4/`.

## Fifth session (2018, 2020, 2022 volume years)

Client string `research-reader/1.0` throughout; polite, a few requests at a time. All files under the ignored
`generated/gather_2295_s5/`; nothing committed but this list.

| file | URL | bytes | date | note |
|---|---|---|---|---|
| `ecp149.html` | `https://ep.liu.se/en/conference-issue.aspx?series=ecp&issue=149` | 41,000 | 2018 | 2018 contents, 27 items |
| `ecp171.html` | `.../conference-issue.aspx?series=ecp&issue=171` | 41,000 | 2020-05-19 | 2020 contents, 19 items, DOI `10.3384/ecp2020171` |
| `issue49.html` | `https://ecp.ep.liu.se/index.php/histocrypt/issue/view/49` | 26,649 | 2022-06-09 | 2022 contents, 23 items, ECP 188 / NEALT 49, DOI `10.3384/ecp188` |
| `bean2020.pdf/.txt` | `https://ep.liu.se/ecp/171/005/ecp2020_171_005.pdf` | 5 pp., 18 KB text | 2020 | S2295-35 |
| `art395_353.pdf/.txt` | `https://ecp.ep.liu.se/index.php/histocrypt/article/download/395/353` | 10 pp. | 2022 | unicity paper, held at S2151-12 (○) |
| `art400` → `frank.pdf/.txt` | `.../article/download/400/358` | 5 pp. | 2022 | S2295-37 |
| `art404_362.pdf/.txt` | `.../article/download/404/362` | 9 pp. | 2022 | S2295-38, skimmed |
| `entropy.pdf/.txt` | `http://vonzurgathen.online/wp-content/uploads/2018/11/2017GathenLoebenbergerEnglishEntropy.pdf` | 30 pp., 66 KB text | 2017/2018 | S2295-36, author copy |

Routes tried and refused (dated 2026-12-08):

| route | target | result |
|---|---|---|
| `R2295-9` | `https://decrypt.ponens.org/decrypt-web/RecordsView/1910` (HTTP 200), `/RecordsList` (200), `/RecordsSearch` (200), `/RecordsList?c_author=Nevers` (200, byte-identical to the unfiltered list) | metadata for a Type: Key record (Homophonic substitution, Nomenclatures; 26 images); image gallery says "Access mode: Authentication required"; GET search params ignored; **no transcription**, images not attempted |
| `R2295-10` | `https://core.ac.uk/works/420076848` | **403**, Cloudflare "Just a moment…" challenge |

The 2022 unicity paper's author copy is also on the author's own site
(`http://vonzurgathen.online/wp-content/uploads/2023/03/2022GathenZodiacUnicityHistoCrypt.pdf`, listed on
`https://vonzurgathen.online/list-of-publications/`), checked 03:12 and not needed, since the ECP copy served.
