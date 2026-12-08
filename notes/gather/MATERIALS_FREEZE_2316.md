# Materials freeze, step 2316: hashes, the 1,027 stream, and the unbuilt pairs

Lane 2, step 2316, 2026-12-08. Start read with `date -u` at 14:58 and work begun
15:00:42 UTC; the two-hour limit gives a deadline of 17:00:42 UTC, and every stage
below finished well inside it (first session's note and receipts committed by 15:07
UTC, the continuation re-check below closed by 15:12 UTC). Record only: nothing
fitted, nothing tested, no count taken on the eyes, no statistic recomputed, no
formula evaluated, no arithmetic at 83, the window lengths or the panel counts,
no image read, no network request. Read exactly: the three step-2314 pack files
(`materials.tsv`, `protocols.tsv`, `gaps.tsv`), `data/derived/trigrams.csv`,
`results/gather_2311_20261208/readiness.tsv`, the two `STAGE0.json` receipts, and
the one docket paragraph edited in stage 4. Receipts: `results/gather_2316_20261208/`.

This step adds no source, no fact and no idea. It freezes the materials a sitting
reads, transcribes the stream sitting 1 would otherwise build, and writes (but does
not run) the recipe for the one sitting input that may not be built in this mode:
the 246 pair table.

## The three pre-declared controls

| control | expected | observed | verdict |
|---|---|---|---|
| (a) `data/derived/trigrams.csv` | 1,036 data rows over nine messages at 99/103/118/102/137/124/119/120/114 | 1,036 rows; `east1` 99, `west1` 103, `east2` 118, `west2` 102, `east3` 137, `west3` 124, `east4` 119, `west4` 120, `east5` 114 | PASS |
| (b) `results/fixsize_2041_20261128/STAGE0.json` | `windows` of length 18, `unique_pairs` 246 | `windows` length 18; `unique_pairs` 246; `status` `STOP_NO_EQUAL_CLOCK_WINDOWS`, `gate_p` `NOT_RUN` | PASS |
| (c) `held_at_verbatim` vs `readiness.tsv` `held_at` | 0 mismatches over 21 ids | 21 protocol ids, 0 mismatches | PASS |

No control failed, so the manifest was built on the stated base.

## Stage 1 — Manifest and drift

`manifest.tsv`: one row per distinct file the pack names, 23 rows. Nineteen are the
sitting materials the pack's index certifies (`kind=file`), one is the pseudo-file
"published panel images" (no committed bytes), and three are files quoted only in
`gaps.tsv` and used by no sitting (`GATHER_2247.md`, `GATHER_2248.md`, the 2307
`docket.tsv`), pinned as a precaution. Each row records the key a sitter opens
(`key`), the exact cell or column (`cell_or_key_opened`), the rows that need it
(`used_by`), the blob hash at the pack commit `00eb5d9f9`, the blob hash at this
step's start commit `4d8b1e07204a843bd7908603b4a7feda04bf2377`, the size at the
start commit, presence at both commits, and the drift flag.

| path | blob at `00eb5d9f9` = at start | size (B) |
|---|---|---|
| `data/derived/messages.json` | `f3f0b29eea5d4b306ac47277de5cbb07b4607813` | 834,847 |
| `data/derived/trigrams.csv` | `1692167dbf64cd33fdd2ecff856624df33f04e6e` | 22,756 |
| `data/raw/ngraham_trigrams.csv` | `be416cbdbbb67979930a78492bac25fbe2903cab` | 3,714 |
| `data/reference_texts/kalevala_english_pg5186.txt` | `001d1c32fd59c92ee95fdfb7d474a4dff804638c` | 870,311 |
| `data/reference_texts/kalevala_finnish_pg7000.txt` | `67f14d93fb0540efd5dd0b67d6f94c978066ed54` | 658,382 |
| `notes/EYE_FACTS.md` | `30dafa5a18d304dae6a3d768d799661b14c447d8` | 225,349 |
| `notes/gather/GATHER_2229.md` | `fa6f02bd285178c7de22b336e04ef6221d07fe2e` | 75,633 |
| `notes/gather/GATHER_2240.md` | `8794b54d5afd4147a0576773c2a58c148a43cabc` | 192,054 |
| `notes/gather/GATHER_2242.md` | `484c5a42808f9fcc32a85213be2458e39a5601e3` | 153,080 |
| `notes/gather/GATHER_2251.md` | `21d0d6f8526ece84389f0612665339ece3f05f4d` | 154,442 |
| `notes/gather/GATHER_2258.md` | `6789e1aba0817e2c35d564eb27a6f566d86d2f38` | 40,647 |
| `notes/gather/GATHER_2288.md` | `18b91882e9a5ca5bb04e18913a1f5fb20872d64b` | 89,520 |
| `notes/gather/GATHER_2294.md` | `c092085f5e32d618b120c6487f4e03ebfabb4e01` | 75,920 |
| `notes/gather/GATHER_2298.md` | `9d6080b67fbc9bb430c2ef85f2d8725761891bf0` | 135,660 |
| `notes/gather/SYNTHESIS_opening.md` | `2705d9827d809c4a251fbb3b352f4eb5689afe76` | 76,506 |
| `results/fixsize_2041_20261128/STAGE0.json` | `1597835cf11a871529c051a2a0312296f3e5f140` | 5,472 |
| `results/retspec_1248_20261110/GAPS.csv` | `3ca24b37e6db0e8f39c06910d09f829e43927267` | 7,231 |
| `results/windowimply_2013_20261128/STAGE0.json` | `a522dcd9e9dcb27edc3b27e5998dc03c4b69a235` | 108,961 |
| `scripts/lag83_and_progressive_form_20261027.py` | `f5444aa1dbbc09ae68f80334c2682800d3a18917` | 43,609 |

`drift.tsv`: **0 of 22 present files drifted** between `00eb5d9f9` and
`4d8b1e072`; every blob is identical at both commits. No path is missing at
either commit. No protocol cell and no receipt cell was edited: this step records
drift, and would have recorded it, never repaired it. The 21 `held_at_verbatim`
cells remain byte-equal to `readiness.tsv`.

Quoted rows: `quoted_rows.tsv` indexes the 8 rows the materials table quotes
(`F2258-9`, `F2240-29`, `F2242-14`, `F2294-8`, `F2251-19`, `F2251-20`, `F2298-34`,
`F2288-25`) plus the 10 rows `gaps.tsv` quotes; the three gap-only files above are
their only distinct extra paths.

## Stage 2 — The canonical 1,027-glyph stream

`canonical_stream_1027.tsv`, columns `message`, `position`, `label`: built from
`data/derived/trigrams.csv` by dropping the first symbol of each body, the
normalisation `GATHER_2258.md` row F2258-9 records. Each body is re-numbered from
position 1 after the drop. No value was changed and nothing was repaired.

| body | source rows | canonical length |
|---|---|---|
| east1 | 99 | 98 |
| west1 | 103 | 102 |
| east2 | 118 | 117 |
| west2 | 102 | 101 |
| east3 | 137 | 136 |
| west3 | 124 | 123 |
| east4 | 119 | 118 |
| west4 | 120 | 119 |
| east5 | 114 | 113 |
| **total** | **1,036** | **1,027** |

The nine lengths are exactly the printed 98/102/117/101/136/123/118/119/113 and
the total is exactly 1,027, so the build was accepted. `stream_manifest.json` pins
the file's sha256 (`3699d498c38469f597fe7c413b5bc9e7e3a1a36286ef3e1b7fa3892a1891dc58`),
the source blob's sha256, the per-body counts, the rule, and the statement that
nothing was counted from it. Nothing was done with the stream: no repeat,
adjacency, trigram, distance, frequency, panel or comparison count, and no
cross-read with any other file. It is a transcription for a later authorised
sitting.

## Stage 3 — The 246 pairs: specification only, nothing built

`pairs_build_spec.md` states the bar and the recipe. Why not built: the pair
table is the window-implied pairs that survive injectivity, and rebuilding it
means re-running the 18-window alignment on the nine eye bodies — a measurement,
which gathering mode bars. The spec names the frozen inputs (the 18 `windows`
entries of `results/fixsize_2041_20261128/STAGE0.json`, the 30 `extra_removals`
entries of `results/windowimply_2013_20261128/STAGE0.json` with their two kinds
`same-alignment injectivity` and `composed chart injectivity`, and the Pos rows of
`data/raw/ngraham_trigrams.csv`) and what an authorised later step must do: replay
the alignment and removals in the recorded order, then check the surviving count
against the record's printed 246 twice, at `unique_pairs` and at
`unique_aligned_pairs`. No match, no relabelling, no pair count was computed here.
**Pairs built: 0.**

## Stage 4 — One docket sentence

`notes/gather/TEST_DOCKET_20261208.md`, whose sitting section is headed "top 20
only" and whose paragraph says tests 1–20, in fact lists 21 tests and puts
`I2234-1` (docket test 31) in sitting 1. One sentence was appended after that
paragraph — the sitting section lists 21 tests, names `I2234-1`, and points at
`notes/gather/SITTING_PACK_2314.md`. No table cell, id or cost was touched. The
edit is in commit `121b373b8` (the pre-rebase id `f13b16c6d` was rewritten when this
branch rebased onto lane 1's 2315 commit; the sentence itself is unchanged).

## Stage 5 — Per-sitting materials sheet

`sittings_materials.tsv`, one row per sitting: ordered tests, hash-pinned files
(12-hex prefixes of the stage-1 blobs), quote-only rows, blocked or image rows,
the rows' own printed costs, and a materialised-build note.

| sitting | tests | quote-only | blocked/image | printed cost |
|---|---|---|---|---|
| 1 | 6 (`I2237-9`, `I2237-11`, `I2295-4`, `I2237-10`, `I2298-6`, `I2234-1`) | — | — | about 4.5 h |
| 2 | 5 (`I2240-12`, `I2242-7`, `I2237-4`, `I2281-1`, `I2251-2`) | `I2240-12`, `I2251-2` | — | about 2.8 h |
| 3 | 6 (`I2294-2`, `I2278-5`, `I2251-4`, `I2278-1`, `I2288-7`, `I2277-10`) | `I2251-4` | `I2288-7` | about 2.6 h |
| 4 | 1 (`I2258-1`) | `I2258-1` | — | 15 min |
| 5 | 2 (`I2274-20`, `I2290-10`) | — | `I2274-20`; `I2290-10` base held, strong form image-blocked | about 1.4 h |
| 6 | 1 (`F2229-17`) | — | — | 2–3 h |

The 1,027 stream is now materialised, so sittings 1–4 no longer hide that build.
The printed costs still omit the 246-pair build, which remains unbuilt; sitting 2
reads the pair table and cannot start until it exists. Quote-only rows run on the
quote, labelled as a quote. No cost was added beyond the rows' printed ones.

## Stage 6 — Audit

`audit.tsv`: 23 manifest rows (19 sitting files, 3 gap-only files, 1 photo
pseudo-file); 22 files present and hashed at the pack commit; **0 drift**; 21
protocol ids each appearing once and unchanged; sitting test counts 6/5/6/1/2/1;
stream 1,027 rows over the nine printed body lengths; every pinned hash recomputed
from the working tree with `git hash-object`, 22/22 match and 0 differ; **0
statistics computed, 0 tests run, 0 network requests, 0 image reads, 0 pairs
built**. Nothing was edited outside this step's outputs except the one docket
sentence disclosed above. The note, receipts and that sentence are committed and
pushed; the run then stops.

## Five-line summary

1. **What was done:** pinned the blob hash of every one of the 19 sitting files
   the step-2314 pack names (plus three gap-only files and the photograph
   pseudo-file), compared each against the pack commit, and found no drift.
2. **The stream:** transcribed the canonical 1,027-glyph stream from the committed
   trigrams by dropping one leading symbol per body; the nine lengths came out at
   exactly 98/102/117/101/136/123/118/119/113 and the total at exactly 1,027.
3. **The pairs:** wrote — and deliberately did not run — the specification for
   rebuilding the 246 pair table, because rebuilding it measures the eyes and this
   step is record-only; a later authorised step must reproduce 246 in both receipts.
4. **The docket:** appended one sentence noting the sitting section lists 21 tests
   with `I2234-1` in sitting 1, and pointing at the 2314 pack; no table was changed.
5. **Nothing readable appeared, and nothing was looked for:** zero tests, zero
   statistics, zero network requests, zero images; the work is a manifest, a
   transcription and a check, costing 0 sources, 0 information items and 0 ideas.

## Continuation session — independent re-check of the same freeze

The first session of this step stopped after committing and pushing the note and
receipts above. A second session picked the step up at 15:08 UTC on the same day,
read what was already written and added no research work: it re-ran the stage-6
audit from scratch with a separate checker (`verify_continuation.py`) rather than
trusting the earlier receipt, and confirmed the pack's gap ledger against this
note's per-sitting sheet. Clock at the re-check: 15:10 UTC, i.e. ten minutes into
the two-hour limit; the step closes at 15:12 UTC, long before 17:00:42.

`verify_continuation.tsv` (written by that checker) reports every row of stage 6
again, independently of the original build script:

| check | value |
|---|---|
| manifest rows | 23 |
| files present at pack commit `00eb5d9f9` | 22 (the 23rd row, "published panel images", declares itself absent: photographs, no committed bytes) |
| manifest rows whose recomputed hash disagrees with the row | 0 |
| drift between `00eb5d9f9` and start `4d8b1e072` | 0 |
| paths named by `materials.tsv`/`protocols.tsv` that the manifest omits | 0 |
| protocol ids, and distinct ids | 21 / 21 |
| `held_at_verbatim` mismatches against `readiness.tsv` | 0 |
| stream rows | 1,027 |
| stream body lengths | 98/102/117/101/136/123/118/119/113 (match the printed set) |
| positions numbered 1..n within each body | yes |
| stream sha256 equals `stream_manifest.json` | yes |
| pairs built | 0 |

Two defects were found in the *checker*, not in the record, and both were fixed
before the verdict: `git rev-parse <rev>:<path>` echoes its own argument on a
missing path, so an object-id shape test is required; and the step-4 photograph
row is legitimately byte-less, so "absent" is a pass only when the manifest itself
says `present_pack=no`. Neither correction touched a manifest cell, a hash, a
protocol, the stream or the docket.

Three structural facts about the pair spec were re-read from the receipts without
running any alignment: `results/fixsize_2041_20261128/STAGE0.json` carries 18
window entries and prints `unique_pairs` 246; `results/windowimply_2013_20261128/STAGE0.json`
carries 18 layout windows, 30 `extra_removals` (3 `same-alignment injectivity`,
27 `composed chart injectivity`) and prints `unique_aligned_pairs` 246. So the
spec's frozen inputs and its two check targets are exactly what the receipts hold.
No pair was matched, relabelled or counted.

Gap reconciliation: `results/gather_2314_20261208/gaps.tsv` has 9 rows — 7
`quote only` (`I2240-12`, `I2251-2`, `I2251-4`, `I2258-1`, `I2288-9`, `I2248-1`,
`I2247-8`) and 3 `eye/image` (`I2288-7`, `I2274-20`, `I2270-4`), which is the
pack's own 7 + 3. Of these, 6 attach to a sitting (2 in sitting 2, 2 in sitting 3,
1 in sitting 4, 1 in sitting 5) and sit in the stage-5 sheet; the three gap-only
quote rows belong to no sitting. The sheet's extra claim that `I2290-10`'s base
form is held while its strong form needs images is verbatim in `protocols.tsv`
(`readiness_status` `held`; `open_this` … "the strong form needs published
images"). The sitting checklists' ordered test lists agree, sitting by sitting,
with the sheet's ordered tests.

Explicit zeros for this step, both sessions: **0 sources added, 0 information
items, 0 ideas, 0 tests run, 0 statistics computed, 0 pair matches, 0 network
requests, 0 image reads, 0 files edited outside this step's outputs except the one
docket sentence.** Files read across the step: the three 2314 pack files
`materials.tsv`, `protocols.tsv`, `gaps.tsv`; `sitting_checklists.tsv`;
`readiness.tsv`; `data/derived/trigrams.csv`; the two `STAGE0.json` receipts;
`data/raw/ngraham_trigrams.csv` shape only; the docket paragraph edited; and this
step's own receipts. No pending rows are owed. Nothing readable appeared because
nothing was read for meaning.

## Continuation 2 — transcription fidelity and quoted-row locators

A third session of the same step opened at 15:13 UTC (`date -u`), read the note and
every receipt above, and added no research work: two checks the earlier sessions
had not made, plus one wording correction. Clock at close, 15:1x UTC; the step is
record work with no reading floor, and its own bar (`0 sources, 0 information
items, 0 ideas`) bars adding any.

**Check one — the stream is a transcription, not a reconstruction.** The earlier
checks confirmed the stream's *shape*. `verify_fidelity.py` (written by this
session) checks the *values* in the other direction: it re-derives the canonical
sequence from `data/derived/trigrams.csv` by dropping the first row of each body,
then compares every recorded row against the derived row, label for label and
position for position. `verify_fidelity.tsv`: 1,036 source rows, 1,027 built rows,
1,027 recorded rows, length delta 0, **row mismatches 0**, lengths
98/102/117/101/136/123/118/119/113, sha256 equal to `stream_manifest.json`,
verdict PASS. The checker prints no label value and computes no count over labels,
so the "do nothing with the stream" bar is intact: it counts rows and compares
strings, nothing more.

**Check two — quoted-row coverage.** All 8 quoted rows in `materials.tsv` appear
once each in `quoted_rows.tsv`, and its 10 gap rows match `gaps.tsv` one for one;
no quoted row is unindexed and no quoted file is missing from `manifest.tsv`. Two
of the eighteen `quoting_row` cells are not plain paths, because they are copied
verbatim from the step-2314 pack rather than repaired: `notes/gather — docket row
15` for `I2274-20`, and `notes/gather/GATHER_2258.md background (b)` for `I2258-1`.
`locator_gaps.tsv` resolves both without editing the pack. For `I2274-20` either
docket — `notes/gather/TEST_DOCKET_20261208.md` or
`results/gather_2307_20261208/docket.tsv` — carries that row id at row 15, so both
candidate readings land on the same row; the row is image-blocked, so no sitting
run is affected either way. For `I2258-1` the path resolves and `background (b)`
is a section label, not a row id.

**One wording correction in this note.** Stage 1 says "nineteen are the sitting
materials the pack's index certifies (`kind=file`), one is the pseudo-file …".
`materials.tsv` actually carries **20** rows with `kind=file`: 19 `committed` plus
the `published panel images` row, whose state is `not in clone`. The counts 19
committed + 1 photo + 3 gap-only = 23 manifest rows are unchanged; only the
sentence that implied the pseudo-file sat outside `kind=file` was loose. No
manifest row, hash, drift flag, protocol, receipt cell or docket cell was touched.

**On further reading.** The continuation template asks for new sources until 110
minutes past 15:00 UTC. This step's own instructions set its counts at 0/0/0, bar
a reading floor and bar every network request, and everything the note names as
"read" is a fixed, already-recorded set of pack files and receipts; nothing new in
that set exists to open. `~/eyeloop/RESEARCH_STATE.md` confirms it from the other
side — "every territory is read out and no outside corner remains on a named
property", the lane's not-yet-visited list is empty, and the next delta sweeps are
not before 11 December. The step therefore closes early, as its instructions allow,
rather than opening sources it has been told not to add.

## Continuation 3 — the pins held through every later commit

A fourth session of this step opened at 15:17 UTC (`date -u`), read the note and all
seven receipts, and ran one new checker, `verify_head_2316.py`, writing
`verify_head_2316.tsv`. It added no research work and no counts over glyphs; every
check below is a comparison of file bytes, object ids or the presence of a sentence.
Clock at close, 15:20 UTC — one hundred minutes inside the 17:00:42 deadline.

**The freeze at HEAD, not only at the start pin.** Stage 1 compared each file at this
step's start commit `4d8b1e072`. Three of this step's own commits and lane 1's step
2315 have since landed, so the comparison was run again at HEAD `25775c948`: all 22
present files still hash to their `sha_start` blob, **0 drifted, 0 missing**. The
freeze therefore survives the later commits, which is the property a sitter actually
needs; a pin that held only at the commit it was taken would have been worthless.

**Every pin re-derived from the pack commit object.** `git rev-parse 00eb5d9f9:<path>`
was re-run for all 23 rows: 22 resolve and equal `sha_pack`, the 23rd is the photograph
pseudo-file, which the manifest itself declares absent, and there are **0 mismatches**.
So both ends of the drift column are real object ids, not copied text.

**The pack prose names nothing a protocol needs that is unpinned.** The prose of
`SITTING_PACK_2314.md` was read this session for the first time (the earlier sessions
had read only its three tables), because the stage-1 rule is "every file the pack
names". It contains 14 distinct path-like tokens; 10 are manifest rows. The four that
are not are a lane-duty sentence saying what the pack did **not** touch
(`notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md` — mutable files lane 1 owns, which must
not be pinned to a step's commit), the pending file it deleted in 2314
(`notes/pending/step2311_IDEAS_ROWS.md`, absent, as the task also states), and the
directory `results/gather_2314_20261208/`. No protocol opens any of them, so the
manifest's coverage is complete without them.

**The rule, against the quoted row that records it.** `F2258-9` in `GATHER_2258.md`
states that the two published conventions differ by one character on some panels and
names which bodies were already canonical; the note's rule (drop the first symbol of
each body) plus the per-body length check is what lands the build on the printed
98/102/117/101/136/123/118/119/113. The row and the rule agree; no value was touched.
The stream at HEAD still has the header `message|position|label`, 1,027 data rows, and
a sha256 equal to `stream_manifest.json`.

**The docket sentence and the edits around it.** The sentence appears exactly once in
`TEST_DOCKET_20261208.md` (lines 140–141) and cites `SITTING_PACK_2314.md`; the commit
it names, `121b373b8`, and the id-correction `09b9d5e24` are both ancestors of HEAD, so
the citation survives the rebase that rewrote the earlier id. All five 2316 commits
were checked file by file: **0 files outside this step's own outputs** other than the
one docket paragraph (2 insertions, 1 deletion). No pending rows are owed and
`notes/pending/step2316_IDEAS_ROWS.md` does not exist, as the task requires.

**On further reading, again.** The continuation template asks for new sources until
110 minutes past 15:00 UTC. This step's bar is `0 sources, 0 information items,
0 ideas`; it bars a reading floor, bars network requests, and its own note has already
read the fixed set of pack files and receipts it needs. The lane's "not yet visited"
list in `~/eyeloop/RESEARCH_STATE.md` is empty in so many words ("every territory is
read out and no outside corner remains on a named property"), the next lane-2 sweep is
not due before 2026-12-11 05:30 UTC, and the state file's own plan for the interval
says no lane has anything to do until 11 December. There is therefore no new source in
this lane's remit to open, and opening one would break the counts this step must
report. The step closes early, as its instructions permit, rather than manufacturing
reading to fill the clock.

## What the owner's sitting decision now rests on

It rests on frozen bytes rather than a promise: any sitting 1–4 run now begins
from a stream whose sha256 and per-body shape are pinned, against 19 files that are
byte-identical to the pack commit. It also rests on one visible gap: sitting 2's
246-pair table does not exist yet, and building it needs an authorised measurement
step; sittings 1, 3, 4, 5 and 6 have their inputs on the record, with sitting 3's
`I2288-7`, sitting 5's `I2274-20` and `I2290-10` strong form still blocked by the
image rule and four rows running on quotes labelled as such. No test was run, so
the owner's choice of sitting remains exactly where step 2314 left it, now safer
to execute. The pins were re-checked a third time at the step's close, after three
later commits, and still compare equal: the owner is choosing between sittings on
bytes that are the same bytes today as at the pack commit `00eb5d9f9`.

## Continuation 4 — close check at the commit that closes the step

A fifth session opened at 15:21 UTC (`date -u`), read the note and all eight
receipts, and added one checker, `verify_close_2316.py`, writing
`verify_close_2316.tsv`. It adds no research work and no count over glyphs; every
line compares bytes, object ids or a sentence.

At HEAD `13dd4543c`: 23 manifest rows, 22 present and hashed, **22 equal to
their `sha_start` blob, 0 drifted, 0 missing**, 22 resolved at the pack commit and
equal to `sha_pack`, **0 mismatches**. Stream header `message|position|label`,
**1,027 data rows**, sha256 equal to `stream_manifest.json`. The docket sentence
occurs **once** and cites `SITTING_PACK_2314.md`. `pair rows written: 0`. All
verdicts PASS; 0 statistics, 0 tests, 0 network requests, 0 image reads.

The checker itself needed two corrections before it could report, neither of them
touching a receipt: a UTF-8 byte-order mark on the manifest header, and a
tab-delimited file parsed with the comma default. Both were fixed in the checker's
first run, before any verdict was recorded, so no earlier receipt was re-read or
altered.

Lane state, read from `~/eyeloop/RESEARCH_STATE.md` (line 57): the not-yet-visited
list is empty in so many words — "every territory is read out and no outside
corner remains on a named property" — and lane 2's next delta sweep is not before
**2026-12-11 05:30 UTC**. This step's counts are fixed at **0 sources, 0
information items, 0 ideas** and it bars network requests, so there is no new
source in this lane's remit to open and opening one would break the counts it must
report. The step closes here, well inside the 17:00:42 deadline, as its
instructions permit.

## Continuation 5 — do the pack's pointers actually land?

A sixth session opened at 15:24 UTC (`date -u`), read this note and every
receipt already under `results/gather_2316_20261208/`, and added one checker,
`verify_pointers_2316.py`, writing `verify_pointers_2316.tsv` (65 rows, **0
failures**). It adds no research work and no count over glyphs: every row below
compares bytes, object ids, header names or identifier presence. Clock at close 15:29 UTC (`date -u` read immediately before the commit that
carries this section) — ninety-one minutes inside the 17:00:42 deadline.

The earlier sessions certified that each file is the same file. That is only half
of what a sitter needs: the pack also says *which cell* to open, and a pin is
worthless if the cell it points at is not in the pinned bytes. So each manifest
row's `cell_or_key_opened` was resolved against the bytes at the pack commit
`00eb5d9f9` (not the working tree): **35 pointer tokens over 22 files, 0 that do
not land.** Concretely, the quoted row ids `F2229-17`, `F2240-29`, `F2242-14`,
`F2251-19`, `F2251-20`, `F2258-9`, `F2288-25`, `F2294-8`, `F2298-34` are each
present in their note; facts 2, 3, 7, 28 and 38 are each present as numbered
items in `EYE_FACTS.md`; the JSON keys `orientation_labels`, `windows`,
`unique_pairs`, `unique_aligned_pairs`, `extra_removals` and `layout` are present;
the `GAPS.csv` header carries `first_return_count` and `first_return_risk`;
`trigrams.csv` carries `message` and `value`; `ngraham_trigrams.csv` carries `Pos`,
`East 1` and `West 1`; `def plant_clean` is in the lag-83 script; and docket row
`I2274-20` is in `results/gather_2307_20261208/docket.tsv`. The 23rd row,
"published panel images", correctly has no token to resolve.

Four more record facts, all new to this step:

- **Deliverables.** The seven files the task names are all present, with the
  header columns it asks for: `manifest.tsv` 11 columns (no missing),
  `drift.tsv` 5, `canonical_stream_1027.tsv` `message|position|label`, plus
  `stream_manifest.json` (701 B), `pairs_build_spec.md` (3,150 B),
  `sittings_materials.tsv` (2,695 B) and `audit.tsv` (596 B).
- **Pins at HEAD.** Re-hashed at `3eda7f4f9`: **22 equal, 0 differ, 0 missing**,
  with the one byte-less photograph row skipped under the same convention
  continuation 4 used (a row may be absent only when the manifest itself says
  `present_start=no`).
  Lane 1's sitting-7 commit `25775e4a9` arrived on this branch while this
  section was being pushed; the checker was re-run after the rebase and the
  receipt on disk (`verify_pointers_2316.tsv`) now cites HEAD `4ac92c62a` with
  the same result, 22 equal and 0 differ. A receipt cannot cite the commit that
  carries it, so its `pins_at_HEAD` row is always one commit behind its own —
  read it that way.
- **Every protocol has a pinned file.** All 21 ids in `protocols.tsv` appear
  once, and each carries at least one manifest row: **21 of 21 covered, 0 with
  none.** The `used_by` column holds one annotated token,
  `I2237-9 (F2258-9 drop)`, whose base id `I2237-9` is carried by four files
  including `GATHER_2258.md` itself; the three `-` cells are the gap-only files
  no sitting uses.
- **The sheet's numbers are the docket's numbers.** `sittings_materials.tsv`
  lists 6 sittings and 21 tests; every one of its 21 `position:test` pairs equals
  the `no` column of `results/gather_2307_20261208/docket.tsv` for that
  `canonical_id` (**0 mismatches**), and its 21 ids are exactly the 21 protocol
  ids.

Two defects were found in the *checker*, not in the record, and both were fixed
before any verdict was recorded: the photograph row was first counted as a
missing file, and the docket's id column is `canonical_id`, not `id`, so a first
pass reported 21 false "absent from docket" mismatches. Neither correction
touched a manifest cell, a hash, a protocol, the sheet, the stream or the docket.

Bars held, for the sixth session as for the first five: **0 pairs built, 0
statistics computed, 0 tests run, 0 network requests, 0 image reads**, nothing
edited outside this step's own outputs except the one docket sentence disclosed
in stage 4. Files opened this session: this note, the step's own receipts
(`manifest.tsv`, `drift.tsv`, `sittings_materials.tsv`, `canonical_stream_1027.tsv`,
`stream_manifest.json`, `audit.tsv`, the four `verify_*` receipts and their
scripts), `results/gather_2314_20261208/protocols.tsv`, and the `no` /
`canonical_id` columns of the already-pinned `docket.tsv`. No new source, no
reading for meaning.

**On further reading.** The continuation template asks for new sources until 110
minutes past 15:00 UTC. This step's counts are fixed at **0 sources, 0 information
items, 0 ideas**, it bars every network request, and its own note already covers
the fixed set of pack files and receipts; the lane's not-yet-visited list in
`~/eyeloop/RESEARCH_STATE.md` is empty in so many words and lane 2's next delta
sweep is not before 2026-12-11 05:30 UTC. Opening a new source would break the
counts this step must report, so the step closes early, as its instructions
permit.

The owner's sitting decision therefore rests on slightly more than frozen bytes:
on bytes whose every named cell has been shown to resolve inside them, on a
stream whose row count and hash are pinned, and on one visible gap — sitting 2's
246-pair table, which still needs an authorised measurement step to build.

## Continuation 6 — close check at the current HEAD, then stop

A seventh session opened at 15:32 UTC (`date -u`), read this note, every receipt
under `results/gather_2316_20261208/` and the three-commit log, and ran one
inline check rather than writing another verifier: re-hash all 22 present
manifest rows at HEAD with `git hash-object`, re-read the stream's rows and
lengths, and compare its sha256 with `stream_manifest.json`. Results: **22 of 22
pins equal their `sha_start` blob, 0 differ, 1 row (the photograph pseudo-file)
correctly absent**; stream **1,027 data rows**, sha256
`3699d498c38469f597fe7c413b5bc9e7e3a1a36286ef3e1b7fa3892a1891dc58` equal to the
manifest, and the nine lengths again **98/102/117/101/136/123/118/119/113**.
No manifest cell, hash, protocol, receipt, stream row or docket cell was touched.

The lane's not-yet-visited list in `~/eyeloop/RESEARCH_STATE.md` is empty in so
many words ("every territory is read out and no outside corner remains on a
named property"), lane 2's next delta sweep is not before **2026-12-11 05:30
UTC**, and the state file says no lane has anything to do until 11 December.
Every file this step's protocols name is already read and pinned; there is no new
source in this lane's remit to open, and opening one would break the counts this
step must report. With the deliverables, the audit and the one docket sentence
already committed and pushed, the step closes here, inside the 17:00:42
deadline, as its instructions permit.

## Continuation 7 — the recorded cells agree with each other

An eighth session opened at 15:44 UTC (`date -u`), read this note, every receipt
under `results/gather_2316_20261208/` and the six-commit log, and found the tree
clean at HEAD `85cc4e69f` — no later lane had moved the pins. It wrote one
checker, `verify_record_2316.py`, and its receipt `verify_record_2316.tsv`
(**42 rows, 0 failures**). Four comparisons here are new to the step; the sixth
session had proved that a pin's named cell lands inside the pinned bytes, but no
session had yet compared the pins, sizes, drift rows and cost cells *against each
other*. Clock at close 15:47 UTC, two hours inside the deadline; the step is
record work with no reading floor.

1. **The stream's recorded source hash is the source's real hash.**
   `stream_manifest.json` records `source_sha256`
   `5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466` for
   `data/derived/trigrams.csv`; the file on disk hashes to that value, and its
   git blob `1692167db…` is still the `sha_start` the manifest pins. So the
   transcription's provenance chain (stream → source bytes → source blob) closes
   with no unexplained link.
2. **Every recorded size is still the file's size.** All 22 present rows were
   measured again: **0 differ** from `size_start`. Sizes are a weaker check than
   the hashes, but they are the column a reader can verify without git, and it
   had never been checked.
3. **`drift.tsv` says what `manifest.tsv` says.** 23 rows in the same path order;
   every present row satisfies `sha_pack` = `sha_start` = the manifest's
   `sha_start`; the only distinct flag values are `none` (22) and `not in clone`
   (1, the photograph pseudo-file). No drift row claims a comparison it did not
   make.
4. **The sheet's order and costs are the pack's own cells.** For each of the six
   sittings the sheet's `position:test` list equals the `docket_no:id` sequence in
   `protocols.tsv` (**0 of 6 differ**) and its `printed_cost_rows` equals that
   sitting's `printed_cost` cells in order (**0 of 21 tests differ**). No cost was
   invented, rounded or totalled; the sheet quotes the pack and nothing else.
   The pair spec still names both frozen `STAGE0.json` receipts, both check
   targets (`unique_pairs`, `unique_aligned_pairs`) and `extra_removals`, and
   **0 pair rows were built**.

No cell of any earlier receipt was edited. The checker itself failed once on its
first run — it looked for a `present_pack` column in `drift.tsv`, which carries
`path|sha_pack|sha_start|drift|evidence` and no presence column — and was fixed
before any verdict was recorded. Bars held for the eighth session as for the
first seven: **0 pairs built, 0 statistics computed, 0 tests run, 0 network
requests, 0 image reads**; nothing edited outside this step's own outputs except
the one docket sentence disclosed in stage 4.

**On further reading.** The continuation template asks for new sources until 110
minutes past 15:00 UTC. This step's counts are fixed at **0 sources, 0
information items, 0 ideas**, it bars every network request, and the lane's
not-yet-visited list in `~/eyeloop/RESEARCH_STATE.md` is empty in so many words,
with lane 2's next sweep not before 2026-12-11 05:30 UTC. There is no new source
in this lane's remit to open; manufacturing one would break the counts the step
must report. The deliverables, the audit and the one docket sentence are
committed and pushed, so the step closes here.

Closing re-hash: this commit was pushed behind two later landings — lane 3's
`e09bd8583` (sitting 7, second pass) and lane 1's `3e90f9560` (step 2318, the
ledger fold). Neither touched any of the 22 pinned files, and a re-hash at the
new HEAD `719c2e6f8` gives **22 equal, 0 differ**. Neither changed any cell this
note records: the sheet's order and cost cells come from the already-frozen
`results/gather_2314_20261208/protocols.tsv`, and lane 1's 2318 cost inventory is
its own file, which this step does not open. The pins a sitter needs therefore
still hold on the commit that closes the step.

## Continuation 8 — the whole step's footprint, and the docket edit line by line

A ninth session opened at 15:48 UTC (`date -u`). HEAD was still `f3a993fa0` and
the tree was clean, so no later lane had moved a pin since the seventh session's
close. It wrote one checker, `verify_scope_2316.py`, and its receipt
`verify_scope_2316.tsv` (**21 checks, 0 failures**). Two of the three questions
here are new to the step; the third re-runs the pin and stream checks as a
control on the checker itself.

1. **Nothing was edited outside this step's own outputs.** Eight earlier sessions
   each committed separately, and each said what it had touched, but no session
   had listed the union. Across the **13** commits whose subject begins "Step
   2316" there are **25** distinct paths. Twenty-three are files under
   `results/gather_2316_20261208/`. The remaining two are this note and
   `notes/gather/TEST_DOCKET_20261208.md`. No protocol, receipt, ledger,
   synthesis or lane file appears anywhere in the history of this step, which is
   what the brief's "nothing edited outside this step's own outputs except the
   one docket sentence" requires, and now it is checked rather than asserted.
2. **The docket edit is one sentence and moves no table cell.** At line
   granularity the stage-4 commit adds **2** lines and removes **1**, because the
   sentence was appended inside the paragraph that already ends with "inputs."
   rather than on a fresh line; a raw line diff therefore reads as a rewrite of
   one line. **0** added or removed lines begin with `|`, so no table row, id,
   sitting number or cost cell moved. The added text names "21 tests", names
   `I2234-1`, and points at `SITTING_PACK_2314.md`; it occurs **once** in the
   docket at HEAD. Stage 4's disclosure said "append one sentence", which is what
   happened, but a reader who diffs by line should know to expect 2 added and 1
   removed rather than a single pure addition.
3. **Control on the checker.** The same run re-read `manifest.tsv` and re-hashed
   every present row at HEAD: **22 equal, 0 differ, 1 absent** (the photograph
   pseudo-file), **23** manifest rows. The stream re-read as **1,027** data rows
   under the header `message|position|label`, **9** bodies, **0** of them off the
   printed lengths 98/102/117/101/136/123/118/119/113, and its sha256 still
   `3699d498c38469f597fe7c413b5bc9e7e3a1a36286ef3e1b7fa3892a1891dc58`, equal to
   `stream_manifest.json`. A checker that cannot reproduce the earlier numbers is
   not evidence about the new ones.

Bars held as in the first eight sessions: **0 pairs built, 0 statistics computed,
0 tests run, 0 network requests, 0 image reads**, no cell of any earlier receipt
edited, and nothing written outside this step's own output directory and this
note. Clock at close of the ninth session 15:51 UTC, inside the 17:00:42
deadline. No new source was opened; see the paragraph above for why the 0/0/0
count of this step forbids inventing one.

## Continuation 9 — the reading question, and a pin check at the closing HEAD

A tenth session opened at 15:52 UTC (`date -u`). HEAD was `4baae200e`, the tree
was clean, and no commit by any lane had landed since the ninth session closed,
so nothing had moved a pin. The session asked the continuation's three reading
questions in order and answered each from what is already recorded, because this
step's counts are fixed at 0 sources, 0 information items and 0 ideas.

1. **Paths the brief names that the note had not yet covered.** None. The four
   pack files (`materials.tsv`, `protocols.tsv`, `gaps.tsv`, `sitting_checklists.tsv`),
   `readiness.tsv`, the two `STAGE0.json` receipts, `data/derived/trigrams.csv`,
   `data/raw/ngraham_trigrams.csv` (shape only), the quoted rows, the docket
   paragraph and this step's own receipts are all pinned, quoted or cited above.
2. **This lane's not-yet-visited list.** `~/eyeloop/RESEARCH_STATE.md` (state
   line of 15:17 UTC) records that all three territories are read out, that no
   outside corner remains on a named eye property, and that lane 2's next delta
   sweep is not due before **2026-12-11 05:30 UTC**. The list is empty, so there
   is no new source this lane may open today.
3. **The most promising references met so far.** Every one of them is a file in
   the manifest above, already frozen by hash; re-reading them would add no field
   to the record and would risk treating a second look as a new fact.

So the session's work is a close check, not a reading pass, and it adds no
research content: `verify_close9_2316.py` wrote `verify_close9_2316.tsv`
(**22 checks, 0 failures**). It re-derived all 23 manifest pins from the working
tree at HEAD and from the pack commit object (`22/23` equal on both, the 23rd
being the byte-less photograph row), re-read `drift.tsv` (**22 hashed rows, all
`none`; 1 row declaring no committed bytes**), re-read the stream (**1,027 rows,
9 bodies, lengths 98/102/117/101/136/123/118/119/113, positions 1..n, sha256
still `3699d498…91dc58`**), and re-read the docket sentence (**1 occurrence;
docket blob unchanged since `121b373b8`**) and the pack's protocols (**21 rows,
21 distinct ids, blob unchanged since `00eb5d9f9`**). One defect was found in
the *checker*, not the record: its first run flagged the photograph row's
`not in clone` as drift, which the manifest itself declares is the correct value
for a file with no committed bytes; the verdict test now excludes that row and
the receipt above is the corrected run. No manifest cell, hash, protocol, stream
row or docket cell was touched.

Bars unchanged: **0 pairs built, 0 statistics computed, 0 tests run, 0 network
requests, 0 image reads**, no earlier receipt edited, nothing written outside this
step's outputs. Clock at close of the tenth session 15:55 UTC, inside the
17:00:42 deadline and well inside the reading window the continuation named; the
step's counts stay **0 / 0 / 0** and testing still waits for the owner.

After the tenth session's commit (`d995bb90b`) the same checker was run once more
at the new HEAD, so the receipt's first line names a commit a sitter can check out
rather than a parent: **22/23 pins equal, 0 drift, 1,027 rows, 0 pairs built**.
The commit that carries this sentence touches only this note and that receipt;
no pinned path is in it.
