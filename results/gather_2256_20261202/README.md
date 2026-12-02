# Receipts · step 2256 (gather), 2026-12-02

Reading only. No test, script on the eye data, count, comparison or decode was run. Bodies were fetched with `curl`
(generic Safari 17 user-agent, no cookies, no login), saved under the ignored `generated/gather_2256/`, and read there
with `curl`/`grep`/`sed -n` and `pymupdf` for PDFs.

- `fetches.tsv` — one row per saved body: `name`, `url`, `format`, `status`, `bytes`, `sha256`. 52 rows. Status is the
  HTTP code the fetch returned (or `000` for a DNS failure). Rows with 403/404/000 are kept deliberately: they are the
  refusals listed under "Found, not read" in the note, and their saved bodies are the provider's error page.
- The fetched bodies themselves are **not** committed (ignored `generated/`). Re-fetch with e.g.
  `curl -sSL -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15" -o out.html URL`
  and compare the SHA-256 in the TSV.

Environment: Python 3.12 (`~/eyeloop/venv`), `beautifulsoup4` 4.15.0 and `lxml` installed into that venv for HTML text
extraction, `pymupdf` for PDF text, macOS on Apple Silicon. No package was installed globally.

Largest bodies: `dahl_bomarken_aland.pdf` 18.2 MB, `museovirasto_hist.pdf` 7.7 MB, `sarmela_atlas.pdf` 38.6 MB,
`skanberg_gudstecken.pdf` 5.4 MB, `oja_aikakirja2013.pdf` 5.0 MB. Total ignored directory after receipting: 84 MB,
which is **kept** (the owner's rule deletes scratch only above about 1 GiB, and this is far below it) so that later
steps can re-read a body without re-fetching; the SHA-256 column makes any of it checkable, and the directory is
ignored, so nothing of it enters the commit.

What was read from each PDF, page by page, is recorded in the note's Sources table; no PDF was reprinted into the
conversation, and no look exceeded about 8 KB.

## Continuation (same day, 13:41–14:24Z)

- `fetches_cont.tsv` — the continuation's fetches, 67 rows, same columns as `fetches.tsv`: `name`, `url`, `format`,
  `status`, `bytes`, `sha256`. Refusals (403/401/404) are kept with their error-page body, as before.
- Bodies read in the continuation: the 2023 Finnish church-marks article (Savolainen et al.), the Finnish Wikipedia
  articles on brickmarks, the hannunvaakuna and the pentagram, the National Trust apotropaic-marks page, the SLS
  administrative dictionary, the Norwegian and Danish encyclopedias, the tally-stick article, the Konnevesi karsikko
  page, the heraldry and Finland-Swedish society pages, the DigitaltMuseum record, the reindeer-earmark pages, the
  Katsomukset essay, Sirelius 1921 (Wayback copy), *Nordisk familjebok* 1905, the Westphalian museum blog and the
  Ammerland audio guide, the Liechtenstein lexicon, the *Mittelalter-Lexikon* merchant-mark entry, the German
  `Hofzeichen` article, the floating-heritage pages, the ULapland record, the Norwegian reindeer-mark registry pages,
  Rantapohja, *Suomen Luonto*, the Erkkilä family page, the Finnish swastika article, Zolotarev 1924 and Konkka 2022.
- New packages: none. Same Python 3.12, `pymupdf`, `beautifulsoup4`, `lxml`; `curl` only for fetching.
- Ignored directory `generated/gather_2256/` grew from 84 MB to about 130 MB (the continuation added two PDFs and about
  fifty HTML bodies). It is kept: far below the ~1 GiB scratch limit, and the SHA-256 column makes it checkable.

## Continuation 2 (same day, 14:25–14:52Z)

- `fetches_cont2.tsv` — seven rows, same columns: the two *SKAS* PDFs (Keminmaa roof marks 2018; Aboa Vetus brick marks
  2014), the Store norske leksikon `primstav` entry, the Swedish `Runstav` article, the SAOB `bomärke` entry, the
  Deutsches Rechtswörterbuch `Hausmarke` entry and the Taivaannaula book *Esivanhempien puu* (188 pp.).
- The Kielitoimiston sanakirja and Kotus dialect-dictionary routes were retried; both remain gated (401 / DNS / 403) and
  are recorded in the note's "Found, not read" table with the date and route.
- New packages: none. `pymupdf` was already installed; `curl` only for fetching. Bodies were read with `grep` and
  `sed -n` from saved text extractions, at most about 8 KB per look.
- `generated/gather_2256/` is about 145 MB after this sitting. It is kept: well below the ~1 GiB scratch limit, and every
  saved body is hashed in the TSV so the note can be re-checked without re-fetching.

## Continuation 3 (same day, 14:52–14:55Z)

- `fetches_cont3.tsv` — two rows, same columns: the fi.wikipedia `Karsikko` page summary and its raw wikitext.
- Both are a **route check, not a body**: `Karsikko` is a disambiguation page whose only article link is
  `Karsikko (mytologia)`, already read as S2256-10. It is listed under "Found, not read" with the date.
- No new source, information item or idea was added; the counts in the note are unchanged (87 / 35 / 17).
- New packages: none. `generated/gather_2256/` is unchanged apart from these two small files (about 145 MB total).
