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
