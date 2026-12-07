# Step 2272 pending rows (lane 2) — fixed openings and indicators in cipher practice

Reading-only step, 2026-12-07, measured with `date -u` in two sittings: start **07:53:49 UTC**, first
reading closed 08:21:47, second sitting 08:28:36–09:00:00, note closed 09:10. Nothing was run: no
test, script, score, simulation, fit, family narrowing or key, and no eye input file was opened,
hashed or searched. Measured reading is about **57 minutes** in all (26 + 31); the brief's 120-minute
floor was **missed** and the note says so rather than padding the clock: the bodies were read at
machine speed, and the continuation's 09:43 target was not reached because every named place and the
lane's next unread corner had been read by 09:00. No shared file was edited: `notes/IDEAS.md`,
`notes/GATHER_SHORTLIST.md`, `README.md`, `AGENTS.md`, `data/research-map.json` and `research-map.html`
are untouched, and steps 2266, 2267 and 2269's pending rows are left in place.

Counts for the journal line: **31 sources / 25 information items / 8 ideas.**

**Two-sentence summary for the ledger.** I read thirty-one public accounts of the fixed thing that
cipher services put at the head of every message — German Enigma indicators, French and Japanese code
headers, a five-digit Japanese naval state pointer sent twice, Venona's clear key groups, and the Dutch
break of the Japanese Blue Code — plus the practitioners' own 1944 definitions of *discriminant*,
*indicator* and *preamble* and the countermeasures that hid such heads. A fixed opening bought a
state, an identification, a depth or a crib, the cheapest documented break needed only one routine
sentence repeated in two messages, and the strongest reason not to read the eyes' shared opening as an
indicator is that every real head of that kind was doubled or mirrored at the tail and carried a known
internal relation, while the eyes' agreement is a single constant glyph and no shared closing.

**New ideas for `notes/IDEAS.md`** (lane 1 folds these; the full table with sources, predictions and
costs is in `notes/gather/GATHER_2272.md`, rows S2272-1…-31, F2272-1…-56, I2272-1…-8). All eight are
unrun predictions about the published glyphs or about how they were made; none needs a key and none
was tested.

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
