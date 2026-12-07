# gather 2275 receipts (lane 2) — authenticators and labels

Reading-only step in three sittings on 2026-12-07. `RECEIPT.json` holds the counts, all three measured
clocks, the Stage-0 and both continuation screens, the source list with URLs, the demotion, correction
and quote-check records, and a size/SHA-256 manifest of every fetched body under
`generated/gather_2275/`.

- Note: `notes/gather/GATHER_2275.md`. **43 sources read, 46 information rows printed, 25 counted,
  14 ideas, 21 further facts noted but not counted, 2 bodies skimmed and not counted.**
- Pending rows for lane 1: `notes/pending/step2275_IDEAS_ROWS.md`.
- Nothing was run: no test, script, score, simulation, fit, family narrowing or key; no eye input
  file was opened, hashed, searched or measured; nothing was fitted to the eyes.
- Measured `date -u`: part 1 start 10:22:13, reading to 10:41, note to 10:45. Part 2 start 10:46,
  reading to 11:30. Part 3 start 11:33:26, reading to 11:44, note and receipts to the close minute in
  the JSON. Reading ≈ 60 min, writing ≈ 25 min, ≈ 88 min wall in total. The brief's 120-minute floor
  was not reached; the note says so and gives the no-padding reason rather than stretching the clock.
- Part 3 (this session) opened nine bodies, seven of them new and counted: FM 24-19 (the 1991 radio
  operator's handbook, which supplied the authentication *procedure* the first two sittings had left
  unread), German Navy Tactical Orders Nos. 3 and 5, the Grand Fleet 1916 recognition instruction,
  Wikipedia *Selective calling*, *SELCAL* and *Lillibullero*. The 1913 RN examination standards and
  the RN signal-flag page were skimmed and gave nothing.
- Quote check (part 3): 13 quoted spans re-tested against the fetched files; all 13 matched, with two
  OCR repairs bracketed in the items (`boa[ts]`, `[be]`) and the OCR readings stated alongside.
- Bodies were fetched politely, a few requests at a time with short pauses, into the ignored
  `generated/gather_2275/` (~27 MB, well under the 1 GiB threshold). Nothing was deleted.
- Kept and why: `fm2419.txt` is the only body in the whole step that gives a service's authentication
  *procedure* — the table, the prowords and the field position — and a later sitting will want it
  without refetching; `rmgf1916.html` and `gnto0300.html`/`gnto0500.html` are the 1915–16 visual
  recognition series; `axisv9.txt`, `fmsp038.txt`, `navalri.txt`, `bfm1931.txt` from the earlier
  sittings are the period accounts of what a clear constant bought an enemy analyst; the two Anderson
  chapters give the subset-tag and SWIFT descriptions. Search-result HTML is kept only because it is
  tiny and records how each URL was found.
