# Step 2272, third sitting — receipts (2026-12-07, 08:55–09:36 UTC)

Read-only continuation. No test, script, score, simulation, fit, family narrowing or key was run;
no eye input file was opened, hashed, searched or measured; no shared file was edited. All fetched
pages and derived text live under ignored `generated/gather_2272/` and are not tracked.

## Clock samples (`date -u` on this Mac)

| UTC | Event |
| --- | --- |
| 08:55:10 | sitting start; earlier note and receipts re-read; no credited source re-opened |
| 08:56–09:01 | `schluessel_m.pdf` rendered at 3× and OCR'd by a local Swift/Vision script (`generated/gather_2272/ocr.swift`); 17 pages, 42,191 chars |
| 09:02–09:06 | TICOM SSA history (JAS section) read from the saved text |
| 09:06–09:12 | 1946 Australian survey (FUJI/HINOKI/NE/SOSOS/10101/JAO/50505/BA/GEAM/LA/CA/YO) read |
| 09:12–09:16 | JMA article (New Twists on Old Tales), JMA sections |
| 09:16–09:20 | B-Dienst article; TICOM I-12 Tranow transcript |
| 09:20–09:28 | Tranow transcript continued; Purple indicator-reuse passage |
| 09:28–09:36 | quote checks against saved files; fill-in reads (FUJI breaking, German paras. 44–45/68/80–89, p. 9 example) |
| 09:36:30 | reading closed; nothing read after this point |
| ~09:55 | note, pending rows, this receipt, budget check |

Reading this sitting: about 41 minutes (08:55:10–09:36:30). Whole step: 26 + 18 + 41 ≈ 85 minutes.
Writing this sitting: about 20 minutes (including the OCR run). The continuation's 110-minute mark
(09:43) was missed by about six minutes; recorded, not padded.

## Files fetched this sitting (one request per URL, plain research client)

| File | Bytes | SHA-256 (first 64) | URL | Role |
| --- | --- | --- | --- | --- |
| `schluessel_m.pdf` (from sitting 1) + `schluessel_ocr_de.txt` | 3,416,176 / 43,498 | `93b2f6db…` / `bf56b04a4559ffaa77c1c919b89e03a0d8c7a18665aa0891bd5088c32aab7831` | https://www.cryptomuseum.com/crypto/enigma/files/schluessel_m.pdf | S2272-32 (OCR; Fraktur, partial quality) |
| `ticom_srh361.txt` | 1,032,764 | `7af9eeb573381eb9cee4933077dad4d13157b2e5a5ed043eb89db850111ba408` | https://archive.org/stream/ticom/SRH-361HistoryOfTheSignalSecurityAgencyVolumeTwoTheGeneralCryptanalyticProblems_djvu.txt | S2272-33 |
| `japan_diplo_survey_ch3.pdf` / `.txt` | 1,775,040 / 99,599 | `2262d1d535a74358c25bb9aac19d1b72560c2a18ae11c44ec6ac46b0e7ac28fc` / `f194116d4a804a1958a2c6a89bc8693ecaa25fe22423bd34d6193a9207159fb7` | https://press-files.anu.edu.au/downloads/press/p255071/pdf/ch034.pdf | S2272-34 |
| `newtwists_japanese.pdf` / `.txt` | 817,206 / 79,711 | `405364ee990562c4bfd4f4ecb5733727391f526428ff4328d37462c1d12f96d2` / `a4a2abd61e014a1a5571901f9ef764521408a44becde17af22429008f85dd078` | https://userpages.umbc.edu/~burke/newtwistsonoldtales.pdf | S2272-35 |
| `bdienst.wiki` | 144,441 | `336ffe6b236080360d8b298c8d302cdfb2f23c7c06842d0df3c8a3e0eb3a8ef3` | https://en.wikipedia.org/w/index.php?title=B-Dienst&action=raw | S2272-36 |
| `ticom_i12_tranow.txt` | 45,024 | `1a830d1588ea4607e17ecb9c92713adf2ed326c6ec7eecd5c6faee257b08f16e` | https://archive.org/download/ticom/TicomI-12Tranow_djvu.txt | S2272-37 |
| `kurzsignale_rij.htm` / `.txt` | 49,045 / 14,932 | `2418dc3ecae1fccad2b8a419dd9322840135f8c6320c4e602c2096898c3b8f02` / `28d57b2605647c548c2e706f2f4392833ef355b7b074c713708e2299b92477ac` | https://www.ciphermachinesandcryptology.com/en/kurzsignale.htm | S2272-38 |
| `ocr.swift` | — | — | local script (Swift 6, PDFKit + Vision), kept for a later transparent re-OCR | tool |

## Found, not read / refused this sitting

- `archive.org` text routes for Yardley, *The American Black Chamber* (`americanblackcha00yard`,
  `americanblackcha0000herb`): HTTP 401 again. Two attempts, no body.
- `https://en.wikipedia.org/wiki/Naval_Cypher` and `Recyphering_table` raw routes: HTTP 404.
- `https://en.wikipedia.org/wiki/BAMS_Code` raw route: HTTP 404.
- `Wikipedia Kurzsignale` raw page: fetched (5,406 bytes) and skimmed; nothing beyond S2272-38 —
  listed as skimmed, not counted.
- `TICOM I-12` was found through the archive.org `ticom` item file list (4,593 files); the request was
  one metadata call plus one text download.

## Disk

`generated/gather_2272/` holds 25 MB (PDFs, extracted text, OCR output). Nothing was deleted: the
German OCR text and the two TICOM texts are the ones a later step (primary wording / German naval
indicators) would read, and they are cheap. No single file is over 6.1 MB. No caches elsewhere.
