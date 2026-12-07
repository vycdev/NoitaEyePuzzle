# gather 2275 receipts (lane 2) — authenticators and labels

Reading-only step in four sittings on 2026-12-07. `RECEIPT.json` holds the counts, all four measured
clocks, the Stage-0 and continuation screens, the source list with URLs, the demotion, correction and
quote-check records, and a size/SHA-256 manifest of every fetched body under `generated/gather_2275/`.

- Note: `notes/gather/GATHER_2275.md`. **49 sources read, 48 information rows printed, 25 counted,
  15 ideas, 25 further facts noted but not counted, six bodies skimmed and not counted.**
- Pending rows for lane 1: `notes/pending/step2275_IDEAS_ROWS.md`.
- Nothing was run: no test, script, score, simulation, fit, family narrowing or key; no eye input
  file was opened, hashed, searched or measured; nothing was fitted to the eyes.
- Measured `date -u`: part 1 10:22:13 start, reading to 10:41, note to 10:45. Part 2 10:46–11:31.
  Part 3 11:33–11:45 (committed 11:45:44). Part 4 11:46–12:05 (reading 11:48–12:04, the rest writing).
  Reading ≈ 86 min, writing ≈ 17 min, ≈ 103 min wall in total. The brief's 120-minute reading floor was
  not reached; the note says so and gives the no-padding reason rather than stretching the clock.
- Part 4 (this session) opened eight bodies. Counted: the Salesforce JA3 client-fingerprint post and
  Cloudflare's ECH post — the first shows a head-only identifier that separates *classes* and only in
  one operator's environment, the second a head field that must be in clear because the key does not
  yet exist. Not counted: *European Axis Signal Intelligence* Volumes 8 and 5 and TICOM D-79 (no
  identifier material), Wikipedia *Identification friend or foe* and *Radio silence* (each point
  already counted; both kept in the note's "noted, not counted" list).
- **Correction (twice):** the part-3 commit carried an inflated clock (a "11:35–12:07" sitting, and a
  claim that the 12:12 target was met), and the first pass of part 4 wrote a close before the clock
  had reached it. The note's header, clock line and counts are corrected against
  `date -u` and the commit timestamp; `RECEIPT.json` records it under `corrections`.
- Quote check: 12 quoted spans from this session re-tested against the fetched files, all matched;
  two wiki quotes render `[[bit]]s` and a piped link as plain words, stated in Stage 8.
- Bodies were fetched politely, a few requests at a time with a generic client name, into the ignored
  `generated/gather_2275/` (~28 MB, well under the 1 GiB threshold). Nothing was deleted.
- Kept and why: `fm2419.txt` (the only body giving a service's authentication *procedure*),
  `rmgf1916.html`, `gnto0300.html`, `gnto0500.html` (the 1915–16 visual-recognition series),
  `axisv9.txt`, `fmsp038.txt`, `navalri.txt`, `bfm1931.txt` (period accounts of what a clear constant
  bought an enemy analyst), the two Anderson chapters (subset tag and SWIFT), and now `ja3.html` and
  `ech.html` (the head-only identifier and the head that precedes the key). Small search/listing
  HTML is kept only because it records how each URL was found.
