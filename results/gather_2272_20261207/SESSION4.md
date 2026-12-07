# Step 2272, fourth sitting — receipts (2026-12-07, 09:39–09:52 UTC)

Read-only continuation after the third sitting's commit `e6a7f768d`. No test, script, score,
simulation, fit, family narrowing or key was run; no eye input file was opened, hashed, searched or
measured; no shared file was edited. All fetched pages and derived text live under ignored
`generated/gather_2272/` and are not tracked.

## Clock samples (`date -u` on this Mac)

| UTC | Event |
| --- | --- |
| 09:39:40 | sitting start; `GATHER_2272.md`, the pending rows and the three earlier receipts re-read; no credited source re-opened |
| 09:42:28 | numbers-station article fetched and read (formats, identification) |
| 09:42–09:45 | ENIGMA 2000 *Active Station List* v1.3 fetched (45 pp.) and text-extracted; format conventions and E06/E07/E11/E17/M03/M08a entries read |
| 09:45 | Englandspiel article fetched and read (security checks, "HH", garbled-message test) |
| 09:45 | Winds Code article fetched and read |
| 09:45–09:46 | M-209 article fetched and read (basic operation, security); Rijmenants *One-Time Pad* page fetched and read (distribution, reuse, Venona) |
| 09:46–09:52 | U.S. Army *European Axis Signal Intelligence*, Vol. I *Synopsis* (147 pp.) fetched via Wayback and text-extracted; summary chapters and the system-by-system chart read in sections (UK 71, Japanese literal tags, assault-code indicators, Italy 5, France 129/133, read percentages, "completely secure" list) |
| **09:52:19** | reading closed (`date -u`); nothing read after this point |
| ~10:15 | note, pending rows, this receipt, budget check, commit, push |

Reading this sitting: about 12 minutes (09:40–09:52). Whole step: 26 + 18 + 41 + 12 ≈ **97 minutes**;
the 120-minute floor is short by about 23 and the note says so. Writing this sitting: about 20 minutes.

## Files fetched this sitting (one request per URL, plain research client)

| File | Bytes | SHA-256 | URL | Role |
| --- | --- | --- | --- | --- |
| `numbers_station.txt` | 42,758 | `a708cad889f469a3aa672c39c793f098d782aa45bc97b0a09aae7910bb4d93b5` | https://en.wikipedia.org/w/index.php?title=Numbers_station&action=raw | S2272-39 |
| `e2k_list.pdf` / `e2k.txt` | 764,766 / 110,301 | `7dd15fe9f96d368ac899ec35b18f02a12566fefbf053131256117a1b58690ad5` / `0803658da2be222dc151128572a5c4377ca10869cdce77c4575a8b37f0315edc` | http://www.signalshed.com/docs/ENIGMA%202000%20Active%20Stations%20List%20V1.3.pdf | S2272-40 |
| `englandspiel.txt` | 24,918 | `df19c75f56f00dfb20c316b57ac0abb9cd79c2a47c9a4136f4ffee09fb1754e9` | https://en.wikipedia.org/w/index.php?title=Englandspiel&action=raw | S2272-41 |
| `winds_code.txt` | 8,053 | `41899440228d01461cbde0cb64153d02b7aa65e64843530e4947f574c1d09ee7` | https://en.wikipedia.org/w/index.php?title=Winds_Code&action=raw&redirect=yes | S2272-42 |
| `m209.txt` | 19,587 | `31cb481a2dc3d91f5008e8b83101f214449af1b163f642ef8ffc78346b4bf281` | https://en.wikipedia.org/w/index.php?title=M-209&action=raw | S2272-43 |
| `otp_rij.html` / `otp_rij.txt` | 172,418 / 86,206 | `9dffbab358edfd1db6f686edca64e5c4ced37fa63d45183eaca14fb220a81c01` / `5e45033d7cc6a171df8ff6b8f02d422a752ae4ac91c3ff24423d9632e3709724` | https://www.ciphermachinesandcryptology.com/en/onetimepad.htm | S2272-44 |
| `axis_vol1.pdf` / `axis_vol1.txt` | 7,078,255 / 317,098 | `14bb70f56f3f9974a461db8b032f62ea14f2710d387cacd438ba33684ee87018` / `1a1f96e06d9f1979af44cadd5bb94fc49c76f052d7278bbff501f189ee8a3293` | https://web.archive.org/web/20170209211310if_/http://m.nsa.gov/news-features/declassified-documents/european-axis-sigint/assets/files/volume_1_synopsis.pdf | S2272-45 |

Text extraction: `pypdf` (already in the loop venv), joined page text with a `=== page N` marker per
page; the OCR of the source typescript is noisy and quotations in the note were checked against the
page images where a figure or spelling mattered.

## Found, not read / refused this sitting

- **Hanyok, *West Wind Clear* (NSA, 2008)**: Wayback availability API, two queries (`nsa.gov`, `www.nsa.gov`) — no snapshot; NSA host 403.
- **USNI, "Pearl Harbor Warning that Never Was" (April 2009)**: HTTP 403.
- **`cryptocellar.org/pubs/`**: HTTP 403 on the directory index (individual PDFs there were fetched in the first sitting).
- **HyperWar, *The Defeat of the Enemy Attack on Shipping***: every path tried returned 404; the UK index lists the title but no working route was found.
- **`Winds_code` (lower case) / `East_wind_rain`**: 404; only `Winds_Code` exists.
- **M-209 Wikipedia "Basic operation"** was read for the transmitted-setting sentence only; the Ritchie account (`bell-labs.com/usr/dmr/www/crypt.html`) was not opened, so the 2,000–2,500-letter figure is recorded at the strength of the encyclopedia's citation.

## Disk

`generated/gather_2272/` now holds 34 MB (this sitting added about 9 MB, of which the 147-page Army
volume is 7.1 MB). Nothing deleted: the volume's OCR text is the one a later step (per-system head
designs, read status) would re-read, and the station list is the only live-format catalogue in the
record. No single file is over 7.1 MB and the whole directory is far below the 1 GiB scratch limit.
No caches were written outside the repository.
