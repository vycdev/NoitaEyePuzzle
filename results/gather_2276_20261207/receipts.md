# Receipts — step 2276 (lane 3), 2026-12-07

Read-only gathering. No test, script, score, simulation, fit, family narrowing or key was run; no Eye input
file was opened, hashed, searched or measured. Note: `notes/gather/GATHER_2276.md`. Pending rows:
`notes/pending/step2276_IDEAS_ROWS.md`.

## Clock (all `date -u`)

| reading | UTC |
| --- | --- |
| start | 2026-12-07 12:00:40 |
| duplicate screen closed | 12:04 |
| stage 1 (Rushbrooke) | 12:04–12:20 |
| stage 2 (Wright) | 12:20–12:36 |
| stage 3 (canon tables) | 12:36–12:50 |
| stage 4 (what a gap means) | 12:50–13:10 |
| stage 5 (marginal apparatus) | 13:10–13:30 |
| stage 6 (references) | 13:30–13:45 |
| writing | 13:45–14:10 |

Reading ≈ 101 min by the clock, of which seventeen printed pages were examined image by image; the brief's 120-minute reading floor was not met (about 19 minutes short) and that is recorded, not padded. Writing ≈ 25 min.

## Requests made (polite, generic client `research-reader/1.0`, a few at a time)

- `archive.org/advancedsearch.php` and `archive.org/metadata/<id>` for item discovery and file lists.
- `archive.org/download/<id>/<id>_djvu.txt` for the OCR texts of S2276-1, -2, -3, -4, -5, -10, -11, -12, -13.
- `archive.org/download/<id>/page/n<leaf>_w800.jpg` for page images (Rushbrooke n30, n32, n160, n220, n247;
  Wright n77–n81; Tischendorf n69, n112; Huck n40, n43; Stevens n221, n228; Throckmorton n40, n41).
- `thedigitalwalters.org/Data/WaltersManuscripts/html/W538|W529|W532/description.html`.
- `commons.wikimedia.org/w/api.php` and `upload.wikimedia.org` for the two W.538 canon-table images (CC0).
- `en.wikisource.org/w/api.php?action=parse` for the 1913 *Catholic Encyclopedia* "Ammonian Sections".
- Refused or empty: `horizontallinesy0000unse` (HTTP 401), `degruyterbrill.com` DOI 10.1515/9783110625844-003
  (HTTP 202, empty), `codexsinaiticus.org` (no response), `newadvent.org/cathen/07145a.htm` (404),
  `cora.ucc.ie` PDF (200 but image-only).

## Files kept under ignored `generated/gather_2276/` (SHA-256, first 16 hex)

| file | bytes | sha256[:16] |
| --- | --- | --- |
| rb_djvu.txt (Rushbrooke OCR) | 963103 | a997deffe528ea27 |
| wr.txt (Wright OCR) | 1627704 | 5d7ff3c7aa964100 |
| tis.txt (Tischendorf OCR) | 1627428 | ed907df17626d04c |
| huck.txt (Huck OCR) | 473183 | 0bdc2d15250f293f |
| stevens.txt (Stevens & Burton OCR) | 718558 | 06c3dbb06add2b58 |
| gp.txt (Gospel Parallels OCR) | 766113 | 15ceced93c94052c |
| west.txt (Westwood OCR) | 1077096 | 94231277a3836bc7 |
| sullivan.txt (Sullivan OCR) | 158897 | e3c8e09baf358b64 |
| thompson.txt (Thompson OCR) | 584757 | 2988ce59b62bf5e7 |
| canon2v.jpg (W.538 fol. 2v) | 819045 | d4007d515268712f |
| canon6v.jpg (W.538 fol. 6v) | 790954 | dca795eb7d89cf6f |
| p30.jpg (Rushbrooke p. 5) | 340545 | 66bd5b625794ce29 |
| p32.jpg (Rushbrooke p. 6) | 324088 | 9dbf8662081e90fd |
| w77–w81.jpg (Wright pp. 2–6) | 256585–303044 | 2c1f6100…, 6c5b6a80…, 670a00cb…, 3cc2db83…, 910674bd… |
| t69.jpg, t112.jpg (Tischendorf pp. 2, 45) | 543121, 432501 | 478417bfda8c2da1, 719b2278f88ca9ab |
| h40.jpg, h43.jpg (Huck pp. 34, 37) | 476472, 589240 | a1a38fc4d8b30f94, (see `shasum` log) |
| s221.jpg, s228.jpg (Stevens pp. 206, 213) | 112253, 95559 | 7864452d97506a9e, 8cc9043de143a445 |
| gp40.jpg, gp41.jpg (Throckmorton pp. 9, 10) | 211828, 182653 | (see `shasum` log) |
| h43.jpg (Huck p. 37) | 589240 | (see `shasum` log) |
| rb_127.jpg (Rushbrooke p. 114A) | 257007 | (see `shasum` log) |
| rb_t3.jpg (Rushbrooke p. 100) | 268177 | 8c04081009a982a4 |
| rb_127.jpg (Rushbrooke p. 114A) | 257007 | (see `shasum` log) |
| W529.html, W532.html | 16504, 16346 | 2ce4f43cd44755e5, 5b3aa042051219cc |

Total kept: about 16 MB. Deleted this run: `mullins1.pdf` (52 MB, no text layer), `hast3.txt` (7 MB, wrong
volume), `tis2.txt` (1884 Tischendorf OCR, broken mapping), `westcott.txt` (canon history, not used), the
Gospel Parallels catalogue HTML set, the blank-page image, and the error pages. Nothing above 1 GiB; no bulk
copy of any book retained.

## Verification performed

- Every quotation in the note was re-checked against the saved OCR text or against the page image it came
  from; the two index quotations (Table I legend, and its row for p. 5) were read from the table pages
  themselves.
- `python scripts/check_artifact_budget.py` run on the staged changes (see commit message for its result).
- No edit to `notes/IDEAS.md`, `README.md`, `AGENTS.md`, `data/research-map.json` or `research-map.html`; the
  research-map build was not run; `notes/pending/step2273_IDEAS_ROWS.md` left untouched.
