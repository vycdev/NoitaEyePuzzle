# Step 2277 pending rows (lane 2) — a head-only field: procedure position and a measured case

Reading-only step, 2026-12-07. Start `date -u` **12:33:06 UTC**, close **13:05 UTC**. Measured wall
clock about 33 minutes, of which about **27 minutes were reading** — short of the brief's 120-minute
floor, and the note states that rather than padding the clock. Nothing was run: no test, script,
score, simulation, fit, family narrowing or key; no eye input file was opened, hashed, searched or
measured; no arithmetic at 83, 1,027, the window lengths or the panel counts was performed. No shared
file was edited: `notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md`, `README.md`, `AGENTS.md`,
`data/research-map.json` and `research-map.html` are untouched, other lanes' pending rows are left in
place, and no other lane's note was touched.

Stage 0 screened the nine required terms over `notes/IDEAS.md`, `notes/EYE_FACTS.md`,
`notes/GATHER_SHORTLIST.md` and all 145 `notes/gather/*.md`. Prior coverage found and **not counted**:
2275's S2275-27 (TICOM Vol. 9, the constant signature group beside the last group), S2275-29/30 (the
two German radio-intelligence histories), S2275-8/9/37 (1931, 1939 and 1991 field manuals), 2191's
Burke *It Wasn't All Magic* pp. 49–53, 2160's 1948 *Fundamentals of Traffic Analysis*, and 2272's
indicator-group bodies. Nothing anywhere covered ACP 121, ACP 131, NSA's traffic-analysis history,
Net Reconstruction, the ACP 12x message-structure publications, a call-sign book, a covername study or
a foreign procedure-sign list. All four bodies the brief named were unread, so the stage passed.

Counts for the journal line: **11 sources read / 25 information rows / 6 ideas**. One dated refusal
is recorded (nsa.gov Net Reconstruction **403**, 12:39 UTC; read from the Wayback copy) plus two
dated failures that cost the optional national-service read (Admiralty Handbook djvu.txt **401**,
12:48 UTC; three guessed navy-radio paths **404**, 12:40 UTC).

**Two-sentence summary for the ledger.** I read eleven public documents on where a real message
service puts a check, what it covers, and what a head-only label bought when traffic analysts measured
it — four combined radio-procedure publications (ACP 121 general, 124 radiotelegraph, 125
radiotelephone, 126 teletypewriter), the operating-signal book ACP 131, the tape-relay book ACP 127,
the ships' call-sign book ACP 113, NSA's history of traffic analysis and its *Net Reconstruction*
article, and a 1947 covername study with a 1958 foreign sign list. The check is always at the tail and
tied to the station and time rather than to the words, the only body-derived head field is a public
group count, and traffic analysis got recognition, continuity and order of battle from head labels but
was twice deceived by a constant that stayed behind — so the eyes' shared opening sits in the position
of a label, not of a check.

| ID | Idea | Predicted glyph observation | Cost | Status |
|---|---|---|---|---|
| I2277-1 | Class marker, not content: the shared opening run is a message-class label of the `- Z` / first-group kind. | Run short and constant over the nine, length not scaling with 1,027; glyphs immediately after it vary among copies; run length uncorrelated with body length. | One pass over nine copies: run length, distinct values in the following k glyphs (k=1..4), run length vs body length. | unrun |
| I2277-2 | Indefinite label: the run is an "any call sign" or collective block, whose purpose is to hide the originator. | No position inside the run varies across the nine; nothing in it depends on c0 or on a body statistic; no serial-like element. | Count distinct values at each run position across nine copies. | unrun |
| I2277-3 | Address, not originator: in the diplomatic form the addressee sits at the head and the originator signs at the tail, so the nine may be one recipient with different senders. | Head shows no serial-like progression; per-copy distinguishing data concentrate in the closing region as a name-like run of varying length. | Per copy, locate the last run differing from all others; compare its length distribution with the head run's. | unrun |
| I2277-4 | A count in the head: the only body-derived head field is the group count, which is public arithmetic. | Value consistent with body length modulo alphabet size; equal-length bodies make this indistinguishable from a label, so the discriminator is a differing-length copy, or a repeated closing count as in the broadcast form. | One modular comparison per copy, b mod N unevaluated; search for a differing-length copy and for a closing repeat. | unrun |
| I2277-5 | No confirmation form: the nine omit both the tail check and the conditional tail confirmation, so they should also lack filing time, station serial and corrections. | No constant or repeated run at the close; no low-entropy numeric tail field; last positions as variable as the interior. | Compare variance of the last m positions with interior positions for m=1..8. | unrun |
| I2277-6 | Private abbreviation: the run is an abbreviated or circuit-local designation whose full form never appears. | No longer form of the run recurs anywhere in the nine; run shorter than body runs that could be names; narrow alphabet. | Length comparison between head run and longest interior runs; alphabet-size count. | unrun |
