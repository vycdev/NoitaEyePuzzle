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
