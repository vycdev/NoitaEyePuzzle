# Step 2277 pending rows (lane 2) — a head-only field: what a procedure checks, and what traffic analysis got

Reading-only step, five sittings, 2026-12-07. Start `date -u` **12:33:06 UTC**; first sitting closed
13:05:49 UTC; resumed 13:06:48 UTC; third sitting 13:43:20 UTC to 14:05 UTC; fourth sitting 14:04:37 UTC
to 14:20 UTC; fifth sitting 14:15 UTC to 14:22 UTC, when the continuation's stop rule (110 minutes after
12:32 UTC) fell due (no measured account of a tail-position check group was found, so the time went into
the one remaining head-field procedure, a deeper pass, and the registry that such a head is allocated
from). Close time and the reading total are in the note's reading record
and in `results/gather_2277_20261207/RECEIPT.json`, both taken from `date -u`. Nothing was run: no
test, script, score, simulation, fit, family narrowing or key; no eye input file was opened, hashed,
searched or measured; no arithmetic at 83, 1,027, the window lengths or the panel counts. No shared
file was edited — `notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md`, `README.md`, `AGENTS.md`,
`data/research-map.json` and `research-map.html` are untouched, other lanes' pending files are left
in place, and no other lane's note was touched.

Stage 0 screened the nine required terms over `notes/IDEAS.md`, `notes/EYE_FACTS.md`,
`notes/GATHER_SHORTLIST.md` and all `notes/gather/*.md`, and re-ran the screen on this sitting's
candidates. Prior coverage found and **not counted**: 2275's S2275-27 (TICOM Vol. 9, the constant
signature group beside the last group), S2275-29/30 (the two German radio-intelligence histories),
S2275-8/9/37 (1931, 1939 and 1991 field manuals), 2191's Burke *It Wasn't All Magic* pp. 49–53,
2160's 1948 *Fundamentals of Traffic Analysis*, 2272's indicator-group bodies, and 2275's own
"found, not read" note on *Radioman 3 & 2* (1950 edition, lending-restricted, HTTP 401 — this step
reads the body for the first time from the 1964 edition, and says so).

Counts for the journal line: **21 sources read / 25 information rows / 14 ideas**. The information
table is at the 25-item cap, so earlier rows were merged:
F2277-4 into -3, -5 into -1, -7 into -6, -10 into -8, -15 into -13, -16 into -12, -22 into -21, 
F2277-2 into -28, F2277-13 into -30, in the fourth sitting F2277-27 into F2277-18 (to make room for
F2277-35, the amateur radiogram check), and the fifth sitting added no new row — it extended F2277-33 with
the WMO-No. 9 Volume C1 registry (S2277-21), so the count stays at 25. Row IDs are not consecutive by
design; the earlier numbering and wording are in git and in
`results/gather_2277_20261207/session1_note_backup.md`.

Dated refusals: nsa.gov *Net Reconstruction* **403** (12:39, read from Wayback); Admiralty Handbook
1938 djvu.txt **401** (12:48); three guessed navy-radio paths **404** (12:40); commsmuseum
publications directory **403** (13:14); navy-radio manuals index **403** (13:16); HyperWar JM-118
index **404** (13:31). One body discarded as unreadable: Japanese Monograph 118 (image-only,
1,145,415,409 B, over the scratch cap, no text layer). Third sitting: the guessed ARRL radiogram-form
URL returned **HTTP 200 with a 9,771-byte GIF**; the fourth sitting reached the same field through the
NTS manual itself (S2277-20), so it is no longer an unread lead;
WMO-No. 386 Volume II (monitoring statistics) was met as a reference and not opened; WMO-No. 9 Volume C1
was first met as a reference, then its Annex I (the location-indicator registry) was read in the fifth
sitting and is counted (S2277-21), while its Parts A and B (the per-centre bulletin lists) were not opened.

**Two-sentence summary for the ledger.** I read twenty-one public documents on where a real message
service puts a check, what subset it covers, and what a head-only label actually bought when traffic
analysts measured it — the ACP 12x/131 procedure family and the ships' call-sign book, the 1929 US
Navy communication instructions, a 1943 US Navy communication-security pamphlet, a 1964 US Navy
training manual, a British Air Ministry signal book, a 1970 US Army cryptanalytics manual, a 1950s Navy training pamphlet, NSA's traffic-analysis history and its *Net
Reconstruction* article, and a 1947 covername study with a 1958 foreign sign list, the WMO manual on the global meteorological
telecommunication system, a 2015 US weather-service white paper on its headings, and the amateur traffic
service's message-format and voice chapters. The authenticator
turns out not to be arithmetic at all but "usually two randomly selected letters" from a held list,
obligatory only on suspicion or challenge and waivable, so it proves a station was heard and never
that the words are right; every message-based service puts it at the tail, the only body-derived head
field is a group count that can itself be sent as "unknown" and is only ever proved by exposing the
body, and the 1929 form brackets the text with a second, identically shaped reference group at the
close — while a constant opening is exactly what 1943 padding doctrine would hide and what a codress
heading deliberately empties; and the third sitting's meteorological bulletin network, whose head is a
fixed-width class designator that "shall be used only once" with a compulsory three-letter tail modifier
for any repeat while the receiving centre checks only that the head is character-perfect, that the
numbering is continuous and that absences were declared as NIL, gives the sharpest statement met anywhere
in this step — no message network allows one head over nine bodies without a tail, a serial slot or a
declared gap. The amateur radiogram is the one head field read here that a body really does prove: its
check is a count of text groups under one declared convention, prefixed by a class letter (`ARL`),
repaired only by appending the corrected value (`13/12`), verified by a challenge and the first initials
of each group, and admitted to run "open loop" with "seldom direct feedback" — a copy check, not a
proof of who sent anything. The registry that such a head value is drawn from turned out to hold entries
that are ships' call signs and one that is kept as "Former MIKE" after its referent changed, and the whole
allocation scheme was retired at the end of 2024 rather than repaired — so a constant head value is a
filing entry that need not be true of anything present.

| ID | Idea | Predicted glyph observation | Cost | Status |
|---|---|---|---|---|
| I2277-1 | Class marker, not content: the shared opening run is a message-class label of the `- Z` / first-group / SIC kind. | Run short and constant over the nine, length not scaling with 1,027; glyphs immediately after it vary among copies; run length uncorrelated with body length. | One pass over nine copies: run length, distinct values in the following k glyphs (k=1..4), run length vs body length. | unrun |
| I2277-2 | Indefinite label: the run is an "any call sign" or collective block, whose purpose is to hide the originator. | No position inside the run varies across the nine; nothing in it depends on c0 or on a body statistic; no serial-like element. | Count distinct values at each run position across nine copies. | unrun |
| I2277-3 | Address, not originator: in the diplomatic form the addressee sits at the head and the originator signs at the tail, so the nine may be one recipient with different senders. | Head shows no serial-like progression; per-copy distinguishing data concentrate in the closing region as a name-like run of varying length. | Per copy, locate the last run differing from all others; compare its length distribution with the head run's. | unrun |
| I2277-4 | A count in the head: the only body-derived head field is the group count, which is public arithmetic and may legally be sent as "unknown". | Value consistent with body length modulo alphabet size; equal-length bodies make this indistinguishable from a label, so the discriminator is a differing-length copy, or a repeated closing count as in the broadcast form. | One modular comparison per copy, b mod N unevaluated; search for a differing-length copy and for a closing repeat. | unrun |
| I2277-5 | No confirmation form: the nine omit both the tail check and the conditional tail confirmation, so they should also lack filing time, station serial and corrections. | No constant or repeated run at the close; no low-entropy numeric tail field; last positions as variable as the interior. | Compare variance of the last m positions with interior positions for m=1..8. | unrun |
| I2277-6 | Private abbreviation: the run is an abbreviated or circuit-local designation whose full form never appears. | No longer form of the run recurs anywhere in the nine; run shorter than body runs that could be names; narrow alphabet. | Length comparison between head run and longest interior runs; alphabet-size count. | unrun |
| I2277-7 | Padding at both ends: the shared opening was padded in the 1943 manner — dummies at beginning and end, unlinked in meaning and varied in length. | Rare-label density elevated in the few positions after the shared run and in the last few positions, against the interior; the two elevated stretches share no label with each other. | Counts of the least-used labels in three windows (after the run, last m positions, interior), m a parameter; unevaluated. | unrun |
| I2277-8 | Class constant of the `00` kind: the shared glyph is a fixed class value of the sort every code dispatch carries. | Its total occurrences over the nine are accounted for by one appearance per copy, with no second appearance inside any body; a word-like label would instead recur inside bodies. | One count of the shared glyph over the nine bodies; unevaluated. | unrun |
| I2277-9 | Designator, not sentence: the opening is a bulletin-style designator, a table read off a published allocation. | Within the opening region the per-position variety rises in steps at slot boundaries; the first slot is identical in all nine; no slot's label set coincides with a body label set. | For each early position, the count of distinct values across the nine; find the largest jumps; one pass, unevaluated. | unrun |
| I2277-10 | The discriminator slot is the one a copier drops: a real series varies exactly one head slot per member (`ii`, `nnn` or a tail `BBB`), so a shape copied without it should show a recurring grouping value at the first varying position. | Immediately after the all-shared run the number of distinct values is fewer than nine and at least one value is carried by two or more copies; a serial would give nine distinct values. | Multiplicity count at the first non-shared position; unevaluated. | unrun |
| I2277-11 | No tail twin, so no declared family: because a real network forces a tail modifier before one head serves two bodies, nine bodies under one head are not additions or corrections of one another. | No pair of bodies is a near-duplicate after relabelling, and the shared opening is the only run common to all nine; an amended single text would leave several long pairwise copies. | Pairwise longest shared relabelled run over all pairs; unevaluated. | unrun |
| I2277-12 | Count behind a class letter: if the shared run is a check by count of the documented kind (F2277-35, F2277-18), the constant is the class part and the varying part is the count, as `ARL 12` splits. | The shared run occupies the class slot and the next position takes several distinct values across the nine; those values track each copy's body length under one declared counting convention; no copy carries two values joined there. If the run and the next slot are both shared, the reading is a pure label. | Distinct-value count at the first non-shared position, then one length comparison per copy under one convention; formula unevaluated. | unrun |
| I2277-13 | Repair leaves the old value visible: a field repaired in the amateur manner keeps its original and appends the correction, so a repaired head shows two numbers at one slot (F2277-35). | At the shared head boundary the run is extended by at most one or two glyphs in at most one copy, never in all nine; no copy replaces a glyph inside the run, and the distinct-value count inside the run stays one. | One position-by-position distinct-value count over the run and its two following positions; formula unevaluated. | unrun |
| I2277-14 | The entry outlives its referent: a registry allocation of the CCCC kind can name a mobile unit, keep a superseded name, and be withdrawn wholesale without the traffic changing (F2277-33's annex), so the shared opening would be a filing value carrying nothing about the copy it fronts. | The shared run's value independent of every copy-level quantity — body length, the copy's label-frequency profile, how much its interior differs from the other eight — while the first differing position does track the copy; and the shared value not recoverable from any body's own material. | For each copy one distribution distance between its interior labels and the other eight, compared with the head value; formula with nine terms, unevaluated. | unrun |
