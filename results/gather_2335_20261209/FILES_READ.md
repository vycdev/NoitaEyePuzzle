# Step 2335 — files fetched and read

All times are `date -u`. Downloads live under
`results/gather_2335_20261209/generated/raw/` (ignored) and were deleted after this note was committed; the
sizes and truncated SHA-256 prefixes below are the record of what was read. Text layers were extracted with
`pypdf` only as a reading aid; no program touched the cipher or the eyes.

| File | URL | Fetched | Bytes | SHA-256 (16) | Used for |
| --- | --- | --- | --- | --- | --- |
| tables1750.pdf | https://arcsi.fr/doc/Tant/Tables1750.pdf | 2026-12-09 02:14 UTC | 35786 | f97e4f1166b5abc6 | S2335-1; F2335-8, -9 |
| tables1750.txt | (pypdf text of the above) | 2026-12-09 02:14 UTC | 9553 | 40a5a806511fa45a | quote checks |
| pasini1873.txt | https://archive.org/download/ilrarchiviogene00venegoog/ilrarchiviogene00venegoog_djvu.txt | 2026-12-09 02:19 UTC | 932285 | 8c778edf0214b923 | S2335-2; F2335-1..-7 |
| catfr.pdf | https://archive.org/download/cataloguegnrald01manugoog/cataloguegnrald01manugoog_text.pdf | 2026-12-09 02:12 UTC | 29065885 | 931e67c4f51b7a28 | S2335-3 |
| catfr_p139.txt | (pypdf page 139 of the above) | 2026-12-09 02:45 UTC | 1902 | c7c384219b631b9e | the fr.17538 entry |
| somogyi.pdf | https://ojs.ppke.hu/verbum/en/article/download/405/410/609 | 2026-12-09 02:18 UTC | 17107387 | b18ddde02f805180 | held S2329-4 |
| somogyi.txt | (pypdf text of the above) | 2026-12-09 02:18 UTC | 46573 | e256c3d271ade443 | F2335-10..-12 |
| sacco.txt | https://archive.org/download/il-primato-italiano-di-crittografia-testo/il-primato-italiano-di-crittografia-testo_djvu.txt | 2026-12-09 02:17 UTC | 108025 | 1c0013a94b0d1160 | held S2329-16 |
| 16cles.pdf | https://www.arcsi.fr/doc/Tant/16clesdechiffrement.pdf | 2026-12-09 02:15 UTC | 3683985 | 350d8922b7dcf8ed | held S2329-11 |
| 16cles.txt | (pypdf text of the above) | 2026-12-09 02:15 UTC | 44960 | 6886c4a1dbaa5544 | key headings |
| vito2025.pdf | https://www.nam-sism.org/Articoli/Articoli%202025/NAM%20N.%2021.%207.%20VITO%20La%20crittografia%20diplomatica%20e%20militare%20nell%27Italia%20del%20Quattrocento.pdf | 2026-12-09 02:13 UTC | 2008784 | b38ed10a537fc5e6 | held S2329-6 (re-read, no new item) |
| vito2025.txt | (pypdf text of the above) | 2026-12-09 02:13 UTC | 61089 | 63ac0be31d00de92 | re-read of the doubles passage |
| parisi.pdf | https://press.uniurb.it/index.php/incontriepercorsi/catalog/download/35/90/254?inline=1 | 2026-12-09 02:18 UTC | 1073658 | 70d8e55a8f0c91ec | held S2329-5 |
| parisi.txt | (pypdf text of the above) | 2026-12-09 02:18 UTC | 55558 | 64db42c200f18d36 | Urbino rules page |
| naissance2019.pdf | https://arcsi.fr/doc/BulletinARCSI2019_Naissance_cryptographie_France.pdf | 2026-12-09 02:12 UTC | 440286 | 49a9f8d3a4bd164b | route/background only |
| naissance2019.txt | (pypdf text of the above) | 2026-12-09 02:12 UTC | 10271 | c9d6806d9f45a58f | Desenclos 2019 summary |
| wd.json | https://www.wikidata.org/wiki/Special:EntityData/Q124869121.json | 2026-12-09 02:25 UTC | 5655 | 18d262d5ac6e4f30 | fr.17538 digitization record |

**Fetched and refused (route negatives).**
`hal_desenclos.pdf`, `desenclos2021.pdf` (HAL Anubis "Making sure you're not a bot", HTTP 200 text/html);
`academia.html` (403); `gallica_sru.xml` (403); `manifest.json` (403); `halapi.json` (metadata only, file endpoint
blocked); `aem_brulart.html`, `aem17538.html` (JavaScript result shells); `bellaso1564.txt` (HTTP 503, item not
served); `ddg1.html` (bot challenge); `tmp.html` (catalogue search shell). None supplied a quote.

**Catalogues queried (not bodies).** `archive.org/advancedsearch.php` title queries for "cifra", "scritture in
cifra", "traict des chiffres", "recueil instructions ambassadeurs"; `api.archives-ouvertes.fr` for
hal-04071043; `googleapis.com/books/v1` (quota 429).

## Continuation, 2026-12-09 02:39:35 UTC onward

All times are `date -u` readings; downloads live under `generated/raw/` (ignored) and are deleted after the
note is committed. Hash prefixes are SHA-256, 16 hex characters.

| File | URL | Fetched (UTC reading) | Bytes | SHA-256 (16) | Used for |
| --- | --- | --- | --- | --- | --- |
| palatino1556.txt | https://archive.org/download/bub_gb_4kbx4WdMLTEC/bub_gb_4kbx4WdMLTEC_djvu.txt | between 02:40:03 and 02:45:52 | 58,293 | c753b92ded255ff3 | S2335-4; F2335-13..F2335-16 |
| palatino.txt | https://archive.org/download/bub_gb_TM7Y4eNQfcMC/bub_gb_TM7Y4eNQfcMC_djvu.txt | between 02:40:03 and 02:45:52 | 52,865 | 006e6e5ac08ddf6c | 1548 copy, corroboration of the same rule |
| vigenere.txt | https://archive.org/download/TraictDesChiffresOuSecretes...VigenreBlaiseBpt6k94009991/…_djvu.txt | between 02:40:03 and 02:45:52 | 1,131,447 | 2c6d448bd28f39df | held Vigenère; F2335-17 |
| somogyi.txt | (re-extract of the held S2329-4 PDF) | between 02:40:03 and 02:45:52 | 46,595 | 1126ab3b196f1444 | held Somogyi; F2335-18 |
| vito.txt | https://www.nam-sism.org/…/VITO%20La%20crittografia…pdf | between 02:49:54 and 02:51:08 | 61,118 | 46e915ca6ae7b2cb | held Vito; F2335-19 |
| sacco.txt | https://archive.org/download/il-primato-italiano-di-crittografia-testo/…_djvu.txt | between 02:57:09 and 02:57:54 | 108,025 | 1c0013a94b0d1160 | held Sacco, re-read for Alberti's homophone rule (already F2329-23/-24) |
| parisi.txt | https://press.uniurb.it/…/254?inline=1 | between 02:57:09 and 02:57:54 | 55,570 | c01bea42833d2ab1 | held Parisi, re-read; no repeat rule beyond F2329-9 |
| aem471153.html | https://archivesetmanuscrits.bnf.fr/ark:/12148/cc471153 | between 02:40:03 and 02:45:52 | 17,633 | 30868eadbac5b7ec | BnF Archives et manuscrits record for fr.17538; exact contents note and physical description |

**Refused (continuation route negatives).** `hal04071043.pdf` and `desenclos.pdf` from
`enc.hal.science`, `hal.science/hal-04071043/document`, and the direct file URL all returned the Anubis
"Making sure you're not a bot" shell (HTTP 200, text/html, 12,504 or 12,506 bytes); `halshs.archives-ouvertes.fr`
returned HTTP 500. `api.semanticscholar.org` returned HTTP 429. `heritages.cyu.fr` served a 1-page PDF
(549,109 bytes), not the chapter. Gallica's `.texteBrut` and `/f1.texteBrut` returned 403; the IIIF manifests
were already 403 in the first session. None supplied a quote.

**Record, not body.** `catalogue.bnf.fr` SRU returned 872 hits for "Brulart" and 0 for the combined query; the
Archives et manuscrits record above is the only fr.17538 description reached. Persée's Brûlart hits were a
1588–1590 league journal and an 1884 parliamentary report, both unrelated.
