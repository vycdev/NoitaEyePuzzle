# Step 2266 pending rows (lane 2) — the fixed opening and its slots

Reading-only step, 2026-12-02, measured with `date -u` from 20:05:36 UTC. Nothing was run: no test,
script, score, simulation, fit, family narrowing or key, and no eye input file was opened, hashed or
searched. The measured reading span was about 19 minutes and the brief's 120-minute reading floor was
**not** reached; `notes/gather/GATHER_2266.md` says so plainly and names what further reading would
have bought.

**Two-sentence summary for the ledger.** I read fifteen works — a 1911 encyclopaedia account of
diplomatics, Giry's 1894 manual (its formulary chapter, its division of a document into protocol and
text, and its chapters on the invocation, the issuer's name, the address, the greeting and the dates),
the Hamburg *Formulae – Litterae – Chartae* project's pages and its two signed notes on placeholders
and on a love-letter formula, Marculf's *Formulae* in the 1665 Bignon edition, Alice Rio's Cambridge
introduction, a modern article on the Austrasian letter collection, a chapter on the medieval art of
letter writing, a chapter quoting the *Rationes dictandi* on speech genres, a chapter of
*Reassembling the Republic of Letters*, a machine-segmentation paper on Lombard charters, a Graz
thesis measuring formulaicity in seven thousand German charters, and two papers on early medieval
Italian charters — and found that a formal document is twelve named parts in a *variable* order whose
opening block (invocation, issuer's name and titles, address, greeting) is the part that belongs to
one chancery and changes with each reign, that slots are marked inside continuous prose by placeholder
words (*ille*, *N.*, *T.*, *tantus*, conventional names) rather than by separators, that the letter
doctrine made the salutation its main object with three rank-keyed types and the order of the two
names as the only free variable, and that the modern measurements disagree about how much of a
charter is formula while agreeing that the frame is where the fixed material sits. Nothing readable
was produced because nothing was decrypted; the single best next agent-only task is a reading-only
continuation into the three measured corpora's own method papers (the CDLM annotation guide, the
Monasterium.net charter model and the *Vocabulaire international de la diplomatique*), to fix exactly
which parts a modern edition treats as separate slots before any test is designed.

**New ideas for `notes/IDEAS.md`** (lane 1 folds these; the full tables with sources, predictions and
costs are in `notes/gather/GATHER_2266.md`, rows S2266-1…-17, F2266-1…-25, I2266-1…-8). All eight are
unrun predictions about the published glyphs or about how they were made; none needs a key.

- I2266-1 — Name-slot first divergence. If the nine are a chancery series, the shared opening is the
  issuer formula and the first divergence should be the first position of a *name-like* run, drawn
  from a small glyph subset that recurs wherever a participant is named later in the branch. 2 h,
  published glyph types only.
- I2266-2 — Placeholder reuse at divergence. If the set is formulary-derived, the divergent positions
  should repeat the *same few* glyph sequences across branches (one placeholder word filling different
  slots) rather than differ freely. 2 h, positions and types.
- I2266-3 — Family grouping after the opening. Under "one chancery, one protocol", the first clause
  after the shared run should group the nine into files rather than sort them into nine independent
  documents. 2.5 h, positions only.
- I2266-4 — Marker versus word. If a form's label is separate from its text, the one glyph shared by
  all branches may be a marker; it should never recur in the same role inside the bodies. 1.5 h,
  positions only.
- I2266-5 — Placeholder as high-frequency token. A placeholder word is itself a frequent token, so a
  short repeated run should appear both in the fixed opening and at the divergence sites — a "same
  word, different meaning" signature a substitution alphabet cannot produce. 2 h, published sequences.
- I2266-6 — Two-party symmetry. If the opening is rank-indexed it should carry two interchangeable
  blocks (writer and addressee) with order as the only difference; a one-slot opening would instead
  fit a chancery issuer formula. 2 h, published sequences.
- I2266-7 — Interior copying. If the set arose from a petition–draft–copy pipeline, repeated
  multi-glyph runs should occur at interior positions, unevenly across branches, not only at head and
  tail. 2.5 h, positions only.
- I2266-8 — Ends more uniform than middles. Since the closing clauses are the most stereotyped part,
  cross-branch equality should rise toward the end of each body relative to its middle; the arithmetic
  (positions × branches) is written down unevaluated. 3 h, positions only.

**Method notes (not ideas).** (a) A proposed reading of a formulary-derived document should differ
from the encoded text mainly in slots (names, titles, dates), because that is where the documented
variability sits. (b) A reading that recovers a frame while leaving the slots arbitrary is not yet a
reading of the slots: the record shows slots filled from closed lists (titles, sees, districts).

**Housekeeping.** Nothing in `notes/IDEAS.md`, `README.md`, `AGENTS.md`, `data/research-map.json` or
`research-map.html` was touched; `notes/pending/step2263_IDEAS_ROWS.md` was aligned to its twenty
accepted rows as instructed and left in place; no other pending file was edited and nothing was
folded. Receipts: `results/gather_2266_20261202/README.md`, `FETCH_MANIFEST.json`, `TIMES.json`.
