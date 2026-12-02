# GATHER 2239 receipts — greps, counts, clock

Read-only step. Every command below is a text search; none ran a solver, test, statistic or render.

## Clock (all from `date -u` on this Mac)

- 2026-12-02T01:18:42Z — start; `git status --porcelain` showed only `?? generated/oa1347/` (another lane, untouched); `git log -3` head `edc02ac4d`.
- 01:20:03Z — after stage 0 index greps.
- 01:21:09Z — stage 2/3 sizes.
- 01:22:35Z — stage 4 candidate enumeration.
- 01:28:28Z — byte counts of stage 1–4 files.
- 01:29:14Z — pointer verification greps.
- 01:32:24Z — ledger coverage greps for ideas.
- 01:36:58Z — receipts LIST.tsv written.

Reading floor for the step is 120 minutes after 01:18:42Z, i.e. 03:18:42Z; finish after that and before 04:18:42Z.

## Ledger searches and results

`grep -c "^NEXT:" notes/IDEAS.md` → 539.
`grep -l "^NEXT:" notes/*.md | wc -l` → 1,527.
`grep -l -i "untested\|never tried" notes/*.md | wc -l` → 156.
Union of those two → 1,564 files.
Dated notes 20261012–20261129 carrying `NEXT:`/`untested` → 1,564; of these 96 are not cited by filename in `notes/IDEAS.md`.
`grep -c "^| I2" notes/IDEAS.md` → 124 (folded recent idea rows only; the ledger's older ideas are prose/table rows).
`grep -h "^NEXT:" notes/gather/*.md | wc -l` → 1 (`gather/GATHER_2167.md`); the other gather notes carry `## Ideas` sections instead.

Per-candidate coverage terms (ledger hits / note hits, `grep -c -i` on IDEAS and `grep -rli` on notes minus IDEAS):

| term | IDEAS | notes | verdict |
| --- | ---: | ---: | --- |
| last-disturbance | 1 (NEXT) | 1 | covered |
| bidirectional card-path | 1 (NEXT) | 1 | covered |
| guard-aware | 1 (NEXT) | 2 | covered |
| Eye-derived equality sites | 1 (NEXT) | — | covered |
| finite-field affine-compatib | 1 (NEXT) | 1 | covered |
| few swaps | 3 | 2 | covered |
| first space | 6 | 11 | covered (run at 2017) |
| boundary-aware | 3 (other meanings) | 3 | not the 2017 generator |
| A2 negative-only | 1 (NEXT) | 1 | covered |
| reader-site assignments | 0 | 1 | **unqueued** |
| disjoint separator | 0 | 1 | **unqueued** |
| alternate framing | 0 | 2 | **unqueued** |
| suffix member | 0 | 1 | **unqueued** |
| Predict R/J/M | 0 | 1 | **unqueued** |
| predict folding | 0 | — | **unqueued** |
| anonymous reader | 0 | 1 | **unqueued** |
| reset coordinates | 0 | — | **unqueued** |
| forced reset | 0 | — | **unqueued** |
| minimum expected advice | 0 | 1 | **unqueued** |
| joint slot | 0 | 1 | covered in practice by T1 at 2028 |
| 3≤B≤19 / source and target charts | 0 | 1 | **unqueued** |
| leading space / consecutive spaces | 0 | 3 / 1 | **unqueued** |
| description code | 0 | 3 | **unqueued** |
| 36.489 / 40.436 (W price, 886) | 0 / 0 | 1 | ledger has only 882's 34.445/36.947 |
| verified four-cell / clean detected segment | 0 | 1 | **unqueued** |
| through 6 | 2 (unrelated) | 3 | not queued as a menu extension |
| length 7 | 0 (certificates) | 3 (other families) | not queued for the certificate menu |

Terms that produced a false lead and were checked by hand: `boundary-aware` (3 ledger hits are passage filters),
`chart count` (2 ledger hits are other chart families), `R/J/M` (118 ledger hits, none a folding prediction),
`247`/`245` (no variants of the 246-tie count), `28 and 35` (already recorded at `EYE_FACTS.md:40`).

Selection rule (text search only, run once): for every `notes/*.md` whose name contains an 8-digit date in
20261012–20261129, keep it if the file text contains `NEXT:` or matches `untested|never tried` (case-insensitive);
then drop any file whose name appears anywhere in `notes/IDEAS.md`; sort by date string then name. This yields 96 files, whose first 15 are the stage-4 reads; after three more were read in full, 77 remain in `UNREAD_CANDIDATES.txt`. The same
script counted the 1,564 total.

## Counts

- Sources (S2239-n) read and summarisable: 51; total bytes read 470,564.
- Information items (F2239-n): 10; of these 1 is an unresolved conflict, 1 is history reconciled by a later note, 8 are stale/overloaded/unreplicated or uncrosswalked record facts.
- Ideas (I2239-n): 14; every row names its defining term and the ledger result (ten had 0 hits; three had unrelated hits, recorded in the row), a prediction and a cost.
- Found-not-read / uncited-unread: `UNREAD_CANDIDATES.txt` (77 files).
