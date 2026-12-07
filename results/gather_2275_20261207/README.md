# gather 2275 receipts (lane 2)

`RECEIPT.json` holds the counts, the measured clock, the Stage-0 screen result, the source list with
URLs, and a size/SHA-256 manifest of every fetched body.

- Note: `notes/gather/GATHER_2275.md` (19 sources, 26 information items, 6 ideas).
- Pending rows for lane 1: `notes/pending/step2275_IDEAS_ROWS.md`.
- Nothing was run: no test, script, score, simulation, fit, family narrowing or key, and no eye input
  file was opened, hashed, searched or measured.
- Measured `date -u`: start 2026-12-07 10:22:13; reading and source location closed 11:02; note closed
  11:18. The 120-minute reading floor was not reached (40 minutes); the reason and the non-padding
  decision are stated in the note's header.
- Bodies were fetched politely (one request at a time, 2–6 s apart, generic client string) into the
  ignored `generated/gather_2275/` directory. That directory holds 38 files and about 2.5 MB; nothing
  was deleted because the total is far below the 1 GiB scratch threshold and the two PDFs (NIST
  SP 800-107r1, Clark & Hengartner) plus the two archive.org manual OCRs are the only sources a later
  sitting would want to re-read without refetching.
- Kept for a later step: `sp800-107r1.pdf` (MAC wording), `panic2.pdf` (duress threat model),
  `bfm1931.txt` (the group-count "check" procedure), `pueblo.txt` (the constant gesture).
- Deleted: nothing; no file above 10 MB was downloaded.
