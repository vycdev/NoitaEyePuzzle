# gather 2275 receipts (lane 2) — authenticators and labels

Reading-only step in two sittings on 2026-12-07. `RECEIPT.json` holds the counts, both measured
clocks, the Stage-0 and continuation screens, the source list with URLs, the demotion, correction and
quote-check records, and a size/SHA-256 manifest of every fetched body under `generated/gather_2275/`.

- Note: `notes/gather/GATHER_2275.md`. **36 sources read, 35 information rows printed, 25 counted,
  10 ideas, 21 further facts noted but not counted.**
- Pending rows for lane 1: `notes/pending/step2275_IDEAS_ROWS.md`.
- Nothing was run: no test, script, score, simulation, fit, family narrowing or key; no eye input
  file was opened, hashed, searched or measured; nothing was fitted to the eyes.
- Measured `date -u`: part 1 start 10:22:13, reading to 10:41, note to 10:45. Part 2 start 10:46,
  reading to 11:30, note and receipts to the close minute recorded in the JSON.
  Reading ≈ 49 min (19 + about 30, interleaved), writing ≈ 19 min, 68 min wall in total. The
  brief's 120-minute floor and the continuation's 12:12 target were both missed; the note says so
  and gives the no-padding reason rather than stretching the clock.
- Part 2 opened sixteen new bodies — the Kenngruppenbuch article, Kormoran, Anderson ch. 5 and ch. 10,
  Telex, Radio Londres, Shibboleth, *European Axis Signal Intelligence* Vol. 9, Letter beacon,
  FMS P-038, the German naval RI history, the 1915 High Sea Fleet order on enemy recognition signals,
  Recognition signal, Password, the Crypto Museum's Enigma M4 page and IFF Mark X — searched Volume 2
  and D-41 without a find, skimmed the *Atlantis* article, and fetched 2272's own S2272-1 by mistake
  (disclosed, not counted).
- A quote check re-tested 27 quoted spans against the fetched files: 24 matched verbatim, three are
  explained in the record (one crosses a wiki link, two are OCR-damaged and bracketed in the items).
- Bodies were fetched politely, a few requests at a time with short pauses, into the ignored
  `generated/gather_2275/` (88 files, ~11 MB including two PDFs and three OCR texts). Nothing was
  deleted: the total is far below the 1 GiB scratch threshold, and the files a later sitting would
  want without refetching are `sp800-107r1.pdf`, `panic2.pdf`, `bfm1931.txt`, `pueblo.txt`,
  `axisv9.txt`, `fmsp038.txt`, `navalri.txt`, `gnto.html` and the two Anderson chapter PDFs.
- Kept and why: `axisv9.txt`, `fmsp038.txt`, `navalri.txt` and `gnto.html` are the period accounts of
  what a clear constant bought an enemy analyst and how the check was attacked; the two Anderson
  chapters give the subset-tag and SWIFT descriptions; `kormoran.wiki` holds the split-call-sign
  challenge. Search-result HTML files are kept only because they are tiny and record how each URL
  was found.
