# Step 2272 pending rows (lane 2) — fixed openings and indicators in cipher practice

Reading-only step, 2026-12-07, measured with `date -u` in four sittings: start **07:53:49 UTC**,
first reading closed 08:21:47, second sitting 08:28:36–08:47, third sitting 08:55:10–09:36:30,
fourth sitting 09:39:40–09:52:19, note closed ~10:15. Nothing was run: no test, script, score,
simulation, fit, family narrowing or key, and no eye input file was opened, hashed or searched.
Measured reading is about **97 minutes** in all (26 + 18 + 41 + 12); the brief's 120-minute floor was
**missed** by about 23 minutes and the note says so rather than padding the clock. The fourth sitting
read seven new bodies in the one corner the first three had left alone — heads that are *not* key
material: a live station-format catalogue, the numbers-station prelude, SOE's security checks, the
Japanese "winds" phrase, the M-209's transmitted setting, pad reuse, and the 1946 U.S. Army synopsis
volume with per-system read status. No shared file was edited: `notes/IDEAS.md`,
`notes/GATHER_SHORTLIST.md`, `README.md`, `AGENTS.md`, `data/research-map.json` and `research-map.html`
are untouched, and steps 2266, 2267 and 2269's pending rows are left in place.

Counts for the journal line: **45 sources / 25 information items / 12 ideas.**

**Two-sentence summary for the ledger.** I read forty-five public accounts of the fixed thing that
cipher services put at the head of every message — German Enigma and Kriegsmarine indicators, FUJI,
HINOKI, NE, SOSOS and JBC head fields, JN-25's doubled state pointer, JAS's start and end indicators,
Venona's clear key groups, the Dutch break of the Japanese Blue Code, plus the practitioners' own 1944
definitions of *discriminant*, *indicator* and *preamble*, a 1940 German instruction that puts
enciphered key groups at both ends and bans cillies, Tranow's account of breaking British indicators
40–50%, and a monitor's catalogue of live head grammar. A fixed opening bought a state, an
identification, a depth, a crib or an authenticity check; every documented head that carried a value
was a field of at least three characters with an internal check, a tail twin, a repeat, or a literal
tag followed by a varying pointer, and the one case where changing the head alone ended reading is
recorded as "NOT READ AFTER 1942 BECAUSE OF INDICATOR CHANGE" — so the eyes' one constant glyph with
no relation, no repetition and no shared closing is closest to a *preamble in fixed form* and unlike
any full indicator.

**New ideas for `notes/IDEAS.md`** (lane 1 folds these; the full table with sources, predictions and
costs is in `notes/gather/GATHER_2272.md`, rows S2272-1…-45, F2272-1…-110, I2272-1…-12). All twelve
are unrun predictions about the published glyphs or about how they were made; none needs a key and
none was tested.

- I2272-1 — Routine text versus key field. If the shared opening is routine text rather than a key
  field, the nine bodies' agreement is ordinary equal plaintext, so later windows should show routine
  prose with variants: near-agreement at scattered cells, differences that look like abbreviations or
  a substituted word, and no relation between the agreeing cells inside one window. If it is a key
  field instead, agreement should be confined to the head and the remaining positions should look
  like unrelated ciphertext. 2–3 h on synthetic packets only, two prespecified generators
  (signature-with-substitutions versus fixed head with independent bodies), compared on within-window
  relation structure and the positions of near-misses.
- I2272-2 — The clear table-index head. In the U-boat short weather signal every message began with
  one unenciphered letter that pointed through a table at the machine's start setting. Prediction: if
  the eyes' single leading glyph is that kind of index, it is not plaintext at all, the shared first
  glyph means a shared start state, and the label inventory of the head cells should be smaller and
  more regular than the body's — an indicator-like fingerprint. 2–3 h, a census of distinct labels by
  position against synthetic systems with and without a table-index head, matched marginals.
- I2272-3 — The ritual sentence from outside. A routine report's content was recoverable from an
  independent channel (the broken met broadcast), which is what made the weather crib free. If the
  bodies carry a ritual sentence or a fixed-order list, its text should be recoverable from the game's
  own published text or lore, and encoding that candidate under any proposed simple substitution
  should reproduce the agreement cells of the nine bodies far better than a length- and
  letter-frequency-matched random sentence. 3–4 h, candidate list frozen before comparison.
- I2272-4 — A derived symbol in every group. The Japanese Blue Code's four-symbol groups ended in a
  check symbol computed from the other three, so one position in each group was not free. Prediction:
  for a prespecified group length of 3–6 and a single-modulus rule, one residue class among the
  published aligned windows should be reproducible from the rest of its group far more often than in
  synthetic frames without a check symbol, and the windows should start on group boundaries more
  often than chance. 3–4 h, synthetic first, published counts only.
- I2272-5 — The doubled pointer. JN-25 sent its indicator group at a fixed early place *and* repeated
  it near the end, with an ending indicator as the third-from-last group. Prediction: if the eyes'
  leading glyph is a disguised pointer, a second field with the same value should sit at a fixed tail
  offset, and the nine heads alone should determine the pointer's disguise table (the smallest table
  in the system). 2 h: check tail constancy against position 1 on published counts, then fit a small
  disguise table from heads alone on synthetic corpora.
- I2272-6 — The garble-check head. In JN-25 a sum check on the head's number and date groups "proved
  to be a major weakness once it was recognised" and was the standard first step into a new version.
  Prediction: the first glyph should be a deterministic function of the next few under some
  relabelling, recoverable from nine heads with no body broken, far more often than in matched random
  heads. 3 h, synthetic families first, sealed synthetic pass before any eye read.
- I2272-7 — Tag or field. `LA`-code telegrams could be named from their first two letters, and
  discriminants were fixed labels in front of the text. Prediction: if glyph 66 is a tag it should
  occur only at the heads and never in the bodies, and bear no relation to the following symbols; if
  it is an indicator or a check it should be related to its neighbours or repeated at the tail.
  1 h, published position counts only; decides nothing until a sealed check exists.
- I2272-8 — The crib the maker certainly used. Gardening shows the cheapest crib is one the analyst
  causes or can infer from the world, not one guessed from the ciphertext. Prediction: one candidate
  sentence from the game's public localisation or lore, encoded under a simple substitution, should
  reproduce more agreement cells across the nine bodies than length- and letter-frequency-matched
  controls. 3–4 h, frozen candidate list, synthetic encoders first.

- I2272-9 — A field, not a cell. Every documented head that carries a value is a fixed-length field:
  three letters (Kenngruppe), five letters (FUJI/HINOKI/NE), five digits (JN-25, JAS page-row-column),
  or a pair of fields; the only one-character head is the weather signal's clear letter, which varies
  and indexes a table. Prediction: if the eyes' first cell is an indicator, its field boundary should
  be visible as a fork at a fixed position and the field should be several cells long with an internal
  relation; a one-cell field is unattested. 1 h to tabulate documented field lengths and fork
  positions, 2 h on synthetic 3- and 5-cell heads; no eye file.
- I2272-10 — The buried pointer. Tranow describes a Soviet book cipher whose indicator was "buried in
  the text", not at the head, while the head field only named the book. Prediction: if the eyes'
  opening is text rather than a field, a buried state pointer at a fixed offset from a group boundary
  should be predicted by the head value across the nine bodies, whereas the "head is the pointer"
  reading predicts no such later dependence. 2–3 h on synthetic systems with a buried versus a head
  pointer, nine-message corpora; published counts only thereafter, no eye file.
- I2272-11 — Authenticator, not key. SOE agents inserted two deliberate errors as a security check;
  presence meant free, absence was the duress code. If the shared opening is an authenticator in that
  sense, the informative thing is the defined variation, so the eyes' nine bodies should fall into a
  small inventory of opening variants whose forks at 2, 5, 9, 20 and 24 repeat *per variant* rather
  than scatter. Prediction: bodies sharing a fork pattern share it exactly at those positions and
  differ elsewhere, which is what a fixed form with a few substituted words looks like and is not what
  independent key material looks like. 2 h on three synthetic nine-body corpora (authenticator with
  three variants, random repeated opening, fixed head with independent bodies), comparing fork-pattern
  clustering under a prespecified statistic; published counts read once afterwards.
- I2272-12 — Label from a small inventory. Literal head tags (`LA`, `IP`, `KO`, and one entry's
  alternative set `IJ/IG/AN/PA/KA`) came from a small named inventory, so a corpus larger than nine
  would show a few values in that cell while the bodies stay independent; an address, by contrast, is
  constant for a whole net and changes only when the net does. Prediction: the two readings differ in
  whether position 1's value ever changes within one corpus. 1 h to tabulate the documented literal-tag
  systems from the catalogue, 1 h on synthetic nine- and thirty-message corpora; no eye file.
