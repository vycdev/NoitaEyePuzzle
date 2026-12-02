# Step 2245 receipts — the committed community export as a record with dates

Read 2026-12-02 06:05–06:35 UTC: `lamia-zamia/Noita_eyes` at `6dfd9022`, its
`corpus/manifest.md` (18,172 B) and `README.md` (10,154 B); commit list through the
GitHub API.

## Version history

- The repository has exactly **one commit**: "handover", **2026-10-14T14:02:46Z**. There is
  therefore **no version history** inside the export: the committed corpus is a single
  snapshot, and any claim of "an earlier version of the export" is a dated negative.
- File layout at that commit: `corpus/`, `docs/`, `checkpoints/`, nine solver scripts
  (`gak.py`, `gak_attack.py`, `gak_power_attack.py`, `gak_repeat_attack.py`,
  `divergence_signature.py`, `construction_fingerprints.py`, `geometry_base_scan.py`,
  `base_family_scan.py`, `base_family_scan_gpu.py`), `trigrams.json`, `isomorphs_out.json`.

## Manifest as record

- Header: "96 threads, **59,704 messages, 3,138 attachments (url-only)**"; per-thread text
  in `threads/`, attachment catalogue in `attachments.tsv`.
- Two groups only: `Palapeli Huoneet` (4 threads) and `silmä-secrets-storehouse` (92).
- Per-thread date ranges: 56 rows carry a range; the earliest start is **2025-01-01**, the
  latest end is **2026-07-11**. Rows are per-thread counts and dates, not a version log.
- Two largest threads: `silmä-cryptography` 31,606 messages 2025-01-01..2026-07-11;
  `silmä-novel` 21,045 messages 2025-01-05..2026-07-11. `silmä-introduction` is 1 message
  (2025-12-23). Counts reconcile with step 2231 (52,651 + 7,053 = 59,704).

## README as record (dates stated in its own headings)

- "**Established facts (session 2026-07-08, verified statistically)**": alphabet "exactly
  83 symbols (0–82), all used, near-uniform after dedup (IoC×83 ≈ 1.03)"; "No repeated
  n-gram anywhere except same position, different message"; additive, multiplicative and
  affine per-position keying "**ruled out**"; "the autokey family is the solvable one".
- "**Ruled out — don't reinvestigate**" (same session): digram/Polybius/Playfair readings,
  Vigenère-type additive keystream mod 83, "single-table models A–E"; and "**Community
  algebra (Discord eye-research, relayed 2026-07-08)** … isomorph-chaining conflicts prove
  the state updates are NON-commutative … AGL (affine, x→ax+b) is **near-dead**".
- Session headings give the working dates: GAK attack 2026-07-10, divergence signature
  2026-07-11b, construction search 2026-07-11, geometry construction search 2026-07-12.

## What changed after the export was frozen

The export's own 2026-07-08 "AGL near-dead" line is the state that the community later
split on: step 2229 records a 2026-10-02 audit narrowing the affine exclusion, a
2026-10-17 program claiming to rule out AGL(1,83) and C83:C41, and a tournament round that
withdrew the "deck cannot resync" premise. None of that is inside the export; the export
cannot be cited for anything after 2026-07-12.
