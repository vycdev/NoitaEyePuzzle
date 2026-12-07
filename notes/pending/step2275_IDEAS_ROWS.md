# Step 2275 pending rows (lane 2) — authenticators and labels

Reading-only step, 2026-12-07, three sittings. Start `date -u` **10:22:13 UTC**; part 1 reading closed
**10:41**; part 2 ran **10:46–11:30**; part 3 (this session) ran **11:33:26–11:44**. Measured reading
is about 60 minutes and the whole step about 88 minutes of wall clock, short of the brief's 120-minute
floor; the note states the shortfall rather than padding the clock.
Nothing was run: no test, script, score, simulation, fit, family narrowing or key, and no eye input
file was opened, hashed or searched. No shared file was edited: `notes/IDEAS.md`,
`notes/GATHER_SHORTLIST.md`, `README.md`, `AGENTS.md`, `data/research-map.json` and
`research-map.html` are untouched, step 2272's pending rows are left in place, and no other lane's
note was touched.

Stage 0 screened the twelve required terms; the only prior coverage was 2272's SOE authenticator
(F2272-103), 2214's poem-code duress and 2272's call-sign traffic analysis, with no body anywhere on
identification friend-or-foe, challenge–reply, message authentication codes, signature tunes or test
phrases. The first continuation screened ten further terms: `Kenngruppe` and `numbers station` are
already 2272's, `test key` appears only in an unrelated work note, the rest were new. One disclosure:
the first continuation fetched 2272's own body S2272-1 by mistake, did not count it, and says so in the
note.

Counts for the journal line: **43 sources / 46 information rows printed / 25 counted / 14 ideas**
(plus 21 further facts noted but not counted and two bodies skimmed without an item).
Ten of the first sitting's counted rows and eleven more from the continuations are demoted (marked `*`
and `†`) to hold the guidance's 25 after nineteen new counted facts; the demotions and the one
corrected idea title are recorded in the note and in `results/gather_2275_20261207/RECEIPT.json`.

**Two-sentence summary for the ledger.** I read forty-three public documents on what a fixed element
can prove when it carries authenticity rather than a key — IFF interrogation and its day codes, NIST's
MAC definition, the Victorian banking test key, the SWIFT MAC, the 1931 field manual whose signature
field is the sender's call sign and whose heading carries a group count, the Kenngruppenbuch, telex
answerback, radio fingerprinting, duress PINs, the Pueblo gesture, the panic-password literature, Radio
Londres, the shibboleth, the Kormoran split call sign, three German and Russian signals-intelligence
surveys, the 1991 US Army radio operator's handbook with its authentication table and prowords, three
1915–16 German and British visual-recognition orders, and three modern selective-calling and
broadcast-identifier cases.
The invariant is that a constant element is a label, a net password, a list entry, a capability mark, a
tag over a constant subset of fields, or the reply half of a lookup — it proves membership of the set
that holds it and something about origin, never the truth of a body; and the third sitting added the
one shape the first two missed, a value that changes on every message and still carries no content
because it is a function of a freely chosen challenge alone.

**New and corrected ideas for `notes/IDEAS.md`** (lane 1 folds these; full table with sources,
predictions and costs is in `notes/gather/GATHER_2275.md`, rows S2275-1…-43, F2275-1…-46,
I2275-1…-14). None was tested; each is a prediction about the published glyphs or about how they were
made, and none needs a key.

- I2275-1 — The opening is a net call, not a signature. If glyph 66 is the address of the net rather
  than the sender's mark, it should occur at one position only — first in every body — and never
  inside a body; a recurrence inside bodies would make it behave like an ordinary letter and favour
  the alphabet reading. 15 min, positions only, published sequences.
- I2275-2 — A day code that was checked, not a password that was copied. If the constant is a Mark
  V-style day code, it should be exactly shared by all nine bodies and absent from comparable in-game
  panels of a different "net"; one deviating instance refutes it. 30–40 min, in-game panel text only.
- I2275-3 — The opening is a heading with a count. A JANP-style heading would carry a length field, a
  date and a key indicator; if a count field exists, one opening field should be monotone with body
  length across the nine bodies, and a heading with no such field is decoration. 45 min, positions
  only, reported as a rank pattern with no fitted formula.
- I2275-4 — A fingerprint, so one hand. If the constant is the scribal equivalent of a rise-time
  signature, shared accidents should appear across bodies; different hands kill the fingerprint
  reading and leave only the label readings. 30–45 min, needs the glyph-shape authorisation flagged
  in I2263-1; description only.
- I2275-5 — **Corrected after F2275-29.** Do not score the head as a check unless the model names the
  fields it is computed over, because a subset tag is legitimately constant when those fields are.
  On synthetic nine-body corpora a reset-marker decoder should match or beat a whole-body check
  decoder, and a subset-tag decoder should be no better than a reset unless the subset is constant.
  2 h, synthetic only, freeze before running.
- I2275-6 — The head may be nulls. A concealment reading makes the shared head non-cipher material
  and puts text later; if so, the first body-only position should behave like a text start and the
  no-adjacent-repeat property should survive removing the head. 30 min, published counts only.
- I2275-7 — A tag over a fixed subset, so look for the subset not the tag. If the opening is computed
  at all, the computation must run over fields that do not vary across the nine messages, so the
  constant should extend over the whole covered field and the splits at 2, 5, 9, 20 and 24 should
  fall on boundaries of the covered set. 45 min, in-game panel text and published positions.
- I2275-8 — Ask for the other half. A split secret in the Kormoran sense predicts one complementary
  constant elsewhere in the corpus, shared by the same messages and never inside bodies; because only
  two halves exist, at most one such stretch should be found, and its absence refutes the split
  reading. 30 min, positions only.
- I2275-9 — The padded constant. A short identifier padded into a fixed field decomposes into filler
  and name; glyph 66 would then be the filler (so it should also appear as filler at a tail) and the
  identifier proper would be at most the next few positions up to the split at 2 or 5, all constant.
  20 min, published sequences only.
- I2275-10 — A null prefix, repeated before each field. In Russian strength reports a constant
  two-digit null prefixed every group so fields had uniform width, and stripping it was the first
  step of reading; if the eyes' constant is such a filler, the same glyph should recur at the field
  boundaries near the splits at 2, 5, 9, 20 and 24, and removing those occurrences should leave a
  body that still satisfies the published no-adjacent-repeat property. 20 min, published glyph
  sequences only.
- I2275-11 — **A check needs a reply, so a one-way corpus can only hold the label.** The 1991
  procedure authenticates by challenge and reply, named to a message or "last transmission"; if glyph
  66 were one leg of an exchange, some other message should carry the complementary value at a paired
  position, and if none does, the exchange reading dies and only the label readings remain. 20 min,
  positions only.
- I2275-12 — **The constant may have been drawn, not encoded.** Submarines were marked by black paint,
  a flag and a metal circle, and the mark classified without naming until a list was consulted; then
  the shared element should be expected in the panel and altar artwork common to all nine bodies
  rather than in the glyph stream, and its presence there would make the glyph stream text and
  nothing else. 30 min, needs the glyph-shape authorisation flagged in I2263-1; description only.
- I2275-13 — **A reply is a function of the challenge, so nothing else in the head may track it.**
  KTC-1400D's reply depends only on the two challenge letters; if the opening is such a reply, no
  other head position should co-vary with glyph 66, and if exactly one other always does, that pair
  is a challenge and its answer rather than a label. 25 min, positions only.
- I2275-14 — **The first slot may be fixed in kind rather than in value.** The Grand Fleet rule made
  the first group "always a coloured group" while leaving its lights free, so a first slot can be
  constrained by class alone; the constraint on position 0 should then be a class constraint, with
  glyph 66 drawn from a small set that also occurs elsewhere, while a glyph confined to position 0 and
  appearing nowhere else would be a constant identity instead. 20 min, published frequencies only.
