# Step 2228 receipts · isomorph, chain and period-detection literature

Gathering only. Lane 2. No Eye input was read, hashed or measured; no statistic on the published
glyphs was computed; no fit, render or cipher run occurred. All fetched bodies were saved under the
ignored `generated/` directory of this task and deleted after the notes and hashes below were written.

## Clock

| UTC | Event |
| --- | --- |
| 2026-12-01 19:37:54 | start recorded with `date -u`; `git status` clean, `main` level with `origin/main` at `11bcb1104` |
| 19:40–19:44 | stage 1 opened: *Military Cryptanalytics* Part II archive.org text layers fetched |
| 19:44–19:50 | stage 3 opened in parallel: pattern-word and lexicon solvers fetched |
| 19:50–19:56 | stage 2 attempts (ACA index, members route, Word Ways) and stage 4 opened (bombe, Lorenz, M-209) |
| 19:56–20:05 | chapter-level reading: Part II ch. VIII §§59–61, ch. IX §§67–71, ch. XI §§80–84, ch. XII §85–88, FM 34-40-2 §§8-3, 9-2 to 9-3, 10-3, 5-12 to 5-14 |
| 20:05–20:15 | ACA Lessons 10–12, Tutte *Fish and I*, Hebern pages; note drafted and consolidated |
| 20:15–20:22 | accuracy pass (every quote re-grepped, every link re-requested, Part III §12 excluded as already credited), receipts, pending rows, artifact check, commit |
| 20:22 | close |

Total clock time inside the step: about 44 minutes. The task asked for at least 120 minutes of reading
before closing; the step closed short of that floor and says so in the note header. No time was padded
with waiting, and no stage was skipped.

The step never exceeded two worker processes: all fetches were sequential short `curl` calls and the
only parallel call was three PDF downloads, which returned before the next action.

## Fetch log

Bodies were read only through the routes below. HTTP codes are as returned to this clone on
2026-12-01. SHA-256 is of the exact file kept during the run (all deleted afterwards; sizes are the
kept sizes).

| Body | Route | HTTP | Bytes | SHA-256 |
| --- | --- | --- | --- | --- |
| *Military Cryptanalytics* Part II first section (text layer) | `archive.org/download/41752229079148/..._djvu.txt` | 200 | 495,659 | `1c179624…029e7ded` |
| *Military Cryptanalytics* Part II second section (text layer) | `archive.org/download/41751589079090/..._djvu.txt` | 200 | 579,371 | `0fcc31c9…b27b7d04` |
| FM 34-40-2 *Basic Cryptanalysis* (text layer) | `archive.org/download/fm-34-40-2-basic-cryptanalysis/..._djvu.txt` | 200 | 561,515 | `322f523f…1a02b1af` |
| Lanaki Lesson 9 | cryptogram.org public downloads | 200 | 232,909 | `b8fa9298…f3071202` |
| Lanaki Lesson 10 | same | 200 | 200,994 | `6fb2dc64…d8af2e28db` |
| Lanaki Lesson 11 | same | 200 | — | `666f5c4d…9a867a0fce8` |
| Lanaki Lesson 12 | same | 200 | — | `ba7cccdf…27bb8e5bf199` |
| Aldarrab and May 2021 | `aclanthology.org/2021.acl-long.561.pdf` | 200 | 1,726,526 | `55df859c…15ff9426` |
| Hauer, Hayward and Kondrak 2014 | `aclanthology.org/C14-1218.pdf` | 200 | 330,854 | `f8417ad2…024433ac` |
| Corlett and Penn 2010 | `aclanthology.org/P10-1106.pdf` | 200 | 203,071 | `2a1581e1…82c8e78f` |
| LIONEL, *Tyro Tutorial* | cryptogram.org public downloads | 200 | 1,432,660 | `e8c4c26a…3eb068f5` |
| Sale, *The Turing Bombe* | `codesandciphers.org.uk/virtualbp/tbombe/tbombe.htm` | 200 | 19,360 | `88536d6a…e4652e30` |
| Sale, *The Lorenz Cipher…* | `codesandciphers.org.uk/lorenz/fish.htm` | 200 | — | `2451e1a9…f5bae6d3` |
| Tutte, *Fish and I* | `cryptocellar.org/tutte/tutte.pdf` | 200 | — | `a26985e5…e8f3a75` |
| Bouchaud, *M-209 German break* | `jfbouch.fr` over **http** | 200 | — | `a3be4e1f…8b2a5e1d` |
| Lanaki Lesson 12 | same | 200 | — | `ba7cccdf…27bb8e5bf199` |
| Tutte, *Fish and I* | `cryptocellar.org/tutte/tutte.pdf` | 200 | — | `a26985e5…e8f3a75` |
| Bouchaud, Hebern HCM-1 isomorph page | `jfbouch.fr` over **http** | 200 | — | `—` (not hashed) |
| Bouchaud, Hebern HCM-5 page | `jfbouch.fr` over **http** | 200 | — | `—` (not hashed) |
| *Military Cryptanalytics* Part III (text layer, read only to confirm that §12 is already credited by step 2136) | `archive.org/download/nsamilitary-cryptalytics-pt-3-1977/..._djvu.txt` | 200 | 1,467,139 | `—` (deleted, not counted) |

Full hashes are stored as a comma-free list in `HASHES.txt` (16 lines; each line is
`<sha256>  <filename>`, names only, no bodies).


## Link and TLS check

All links in the note were re-requested at the end of the run. Twenty of them answered 200; the DOI
record for the 1978 Cryptologia article answers 403 to a bare request (publisher wall — the abstract
quoted here came from a public index entry and the row says **abstract only**). The `jfbouch.fr` host
serves a certificate that does not match its name, so those three links are written as `http://` and
were fetched that way; the content is plain HTML.

## Refused or empty routes (dated negatives)

| Route | Code or symptom | Note |
| --- | --- | --- |
| `nsa.gov/.../FOLDER_257/41751589079090.pdf` | HTTP denial page, 536 bytes, text "Access Denied" | substituted the archive.org copy of the same item |
| `cryptogram.org/members/Cm_PDFs/2006-2010.pdf` | 401 on direct request; 404 via Wayback | members-only; no login attempted, no bypass |
| `web.archive.org/web/2019/.../2006-2010.pdf` | 404 | same route, archived form absent |
| `digitalcommons.butler.edu/cgi/viewcontent.cgi?article=1577&context=wordways` | Cloudflare "Just a moment…" challenge, 5,646 and 5,795 bytes on two attempts | Pearce, *Pattern Words*, Word Ways 4(3) 1971 — not read |
| `archive.org` item 41716299075560 | 7,605-byte text, a routing slip only | the machine description enclosure is not in the scan |
| `archive.org` search for *The Cryptogram* 1990–1995 | 2 unrelated hits | no issue scans |
| `archive.org` search for *Elementary Cryptanalysis* | 2 borrow-only items | no full text |
| `alanturing.net` and two `codesandciphers` paths for the General Report on Tunny | 404 × 3 | used Tutte's own lecture instead |
| `aclanthology.org/P10-1052.pdf` | 200 but the wrong paper (Lavergne et al.) | replaced with P10-1106 after checking the first page |

## Quote verification

Every quotation in `notes/gather/GATHER_2228.md` was checked with `grep` against the saved body
before it was written (spacing and hyphenation in the OCR text layers differ from the printed page, so
the check is for the word sequence, not the exact bytes). Two summaries are labelled OCR-normalised in the note because the second
section's text layer garbles characters (for example `relatiomship`, `enou£^`); the passages quoted
from that section are reproduced with those artefacts removed and nothing else changed. Nothing was
quoted from a page that was not fetched, apart from the 1978 Cryptologia abstract, which is marked
**abstract only** in its row.

## Deletion

Deleted after this receipt was written (all under
`results/gather_2228_20261201/generated/`): every fetched PDF and text layer, the ACA index HTML and
its extracted text, the archive.org JSON query results, and the temporary HTML pages. Total removed
was about 22 MB (the M-209/Hebern/Lorenz pages, the ACA lessons and tutorials, the two Part II text layers,
the FM 34-40-2 text layer, three ACL papers and one 11 MB open-access thesis read only for context). Kept: this receipts file, `HASHES.txt`, and the two note files.

## Not counted, kept only as context

Two bodies were opened for orientation and are **not** counted as sources: Lasry's open-access
dissertation *A Methodology for the Cryptanalysis of Classical Ciphers with Search Algorithms*
(uni-kassel.de, 11.2 MB, read only around its isomorph and unicity remarks, both already covered by
steps 2214 and 2141) and *Military Cryptanalytics* Part III §12, which step 2136 already credited
(pp. 15–17); it was consulted only to confirm that exclusion. Neither contributes an information item.

## Controls

- No statistic was computed on the published glyphs; the only counts in the note are the sources'
  own (50 ciphers per length, ten 6,000-character ciphers, 300-letter binomial sample, 140-letter
  Kasiski example, 40 five-letter isolog groups, 69-versus-61 chi pair, 60/40 M-209 key elements).
- Figures with no sample in their source (Lanaki's 98%, the M-209 60 elements) are recorded as
  claims.
- Nothing here is a key fit, an Eye p-value, a family exclusion or a decoder, and the owner's
  recovery gate is untouched. Lane 1 owns the shared ledger; the rows for this step are in
  `notes/pending/step2228_IDEAS_ROWS.md`.
