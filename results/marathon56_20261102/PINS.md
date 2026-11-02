# Step 913 pins, frozen before control

Start: 2026-11-02 15:01:57 UTC. The 3.5-hour deadline is 18:31:57 UTC;
stage 0 must finish by 15:21:57 UTC. All wall time is charged awake. The
numerical budget is 3,600 seconds, charged conservatively as serial stage wall
time, including compilation and validation. One Python worker; numerical thread
pools are fixed to one. No Node worker is needed for I_ARC.

The 16 scientific files copied from step 907 are byte-identical. PINS.json
records their hashes and the exact 903/907 references. The runtime adapter changes
only the output directory (through the copied common module), start time and
fresh seed namespace. No old step is written. Only the frozen primitive files
are imported; legacy experiment entry points are not executed.

## Source and null

Use source901.build(book, 'HDR_I', tag), exactly as run907.control did:
RW_HEADER_W9_H32, Newton English Tablet, alphabet A-Z plus space, nine lengths
and opening tree unchanged. Newton SHA256 is
c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19.
This is a site-free synthetic source law, not natural unedited documents.
Use source901.null unchanged: preserve every maximal nonzero-offset literal
window of length >=24 and its borders, openings/first divergences and appendix
objects; independently redraw mutable common positions from the same book.
The parent and null use the identical fresh key. No packet is selected by a card.
Source/null/key tags are 913|control|source|i, 913|control|null|i and
913|control|key|i, for i=0..1023. The inherited key RNG prefix is redirected to
913 before RNG use, as in the 907 adapter.

## Which side supplies each component

* MAPW: **plaintext**. Maximal literal shifted runs of length >=24 define its
  M, R, J, largest-class, unused-body and confinement clauses. The source depth
  bins are plaintext diagnostics too. MAPW does not establish ciphertext maps.
* LATE5: **ciphertext**. S2, post-divergence lag bins and the first-failure clause.
* JOINT51, no adjacent doubles, gap counts: **ciphertext** (report-only here).
* CMm5: **ciphertext**. Frozen discovery requires length >=24, at least three
  repeated symbols, at most one-quarter literal label matches and opening cuts.
  The unchanged predicate additionally requires >=12 merged passages, >=7 merged
  closures, >=25 triangle agreements with zero failures, >=119 noncommuting
  relations, 327<=R<=399, 100<=J<=122, largest class<=5, no doubles, 45<=S2<=95,
  bin 1<=6 and bin 2>=8. No plaintext values enter CMm5.
* Historical joint in 903/907: plaintext MAPW AND ciphertext LATE5. CMm5 was
  report-only; the historical joint is retained solely as a diagnostic.

## Mandatory ciphertext addition and stopping rule

Before running the positive control, add ciphertext CMm5 to the graded joint for
**every** machine, I_ARC included. Also check every counted source map passage
at its exact pair of offsets: its whole interval must be covered by a qualifying
ciphertext isomorph from the frozen discovery procedure at that same displacement.
This prevents a different accidental ciphertext map from being credited as
transport of the source map. Raw interval bijectivity is recorded separately.

Graded joint = MAPW AND LATE5 AND CMm5 AND all_source_passages_transported.
For transparency, also publish MAPW AND LATE5 AND CMm5 without the passagewise
condition; failure of that weaker necessary condition already fails the control.
No threshold or source is changed after observing outputs.

The owner specifies 1,024 fresh positive-control packets. The **recomputed**
joint rate must lie inside 903 Newton's published exact 95% interval
[0.02254914907981826, 0.0295514366520679] and paired null joint must be <=2/1024.
Thus 24..30 joint successes are required. Otherwise the final label is
FAILED_CONTROL and stages 1..4 do not run. Validation and closeout remain allowed.
The 903 floor function stays max(.02, .5 * plaintext_MAPW_rate * 168/512) for
I_ARC; the ciphertext addition cannot lower it. No recovery gate is attempted.

## Read and write scope

Read only the exact 894/903/907 notes and named harness/reference/dependency files,
AGENTS.md and the artifact checker. No Eye data, messages.json, private fixture,
historical unknown answer, scratch search, game data or steps 911/912 results.
Writes are limited to results/marathon56_20261102/, notes/MARATHON56_20261102.md
and notes/pending/step913_IDEAS_ROWS.md. Bulk, temporary files, caches and compiled
libraries stay in this step's ignored generated/. No shared ledgers are edited.
