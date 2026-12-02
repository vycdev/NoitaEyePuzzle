# Step 2260 pending rows (lane 2) — ciphers outside Europe: Arabic, Ottoman, Indian, Chinese and Japanese records

Reading-only step, 2026-12-02 (seven sessions: 16:04–16:45, 16:46–17:13, 17:13–17:20, 17:28–17:36, 17:38–17:48,
17:45–17:53 and a close-out session from 17:53:10 UTC that opened no new source because the 110-minute reading mark had
arrived).
Nothing was run. These are the **14**
unrun rows from `notes/gather/GATHER_2260.md` (section *Ideas*), in the ledger's Tier 1 shape; lane 1 owns
`notes/IDEAS.md` and should fold or strike them there. The step's answer is not an idea and is not tabled here; it is a
finding about what the bodies state, recorded in the note under "Answer to the question". The note counts **37 source
bodies read (three post-1868 — two of them Chinese — and one popular essay, all flagged), 38 information items and 14 ideas**.

**Two-sentence summary for the ledger.** I read the Arabic cryptology manuals of al-Kindi, Ibn al-Durayhim, Ibn ʿAdlān
and Ibn Dunaynir in English translation, four archive- and encyclopaedia-based studies of Ottoman ciphers, codebooks and
divan numerals plus a dated essay on the working key booklet, the Indian *Arthaśāstra* and *Kāmasūtra* with the later commentary's methods, the Song *Wǔjīng Zǒngyào*'s
own cipher chapters and other Chinese material, a Japanese lecture abstract that names the 1656 manual printing that cipher's key, ciphertext and plaintext together, and two Japanese pre-modern sign inventories, and found that large
inventories, several substitutes per letter, nulls and even key information in the first symbol are all documented, but
in different traditions and combinations; an Ottoman working booklet codes stems and affixes separately and adds
day-specific codes, while the central register varies a word's number by page-type, and a Chinese 1916 code condenser was
solved by enumerating a family of nineteen-thousand-two-hundred tables and choosing the one that scores best against
character frequency, its opening word naming the table. No pre-modern body read forbids adjacent repeats — the Arabic manuals state an upper bound of about five repeats per
word and use repeats as a solver's aid, the only other adjacency ban is that a null must not be a vowel, and the one rule
found that does forbid them is a Japanese telegraph-office instruction of 1901 that swaps the second of two equal kana
for the filler ヰ (post-1868, and a filler substitution rather than a plaintext rule); the one rule about constant
openings is the Japanese instruction to change passwords every night — so
nothing readable was produced (nothing was decrypted) and the next step is a record check on synthetic plants of the
inventory-excess and first-symbol-indicator predictions.

| # | Idea | Hypothesis (one line) | Prediction about the published glyphs | Test | Result |
|---|---|---|---|---|---|
| 1 | I2260-1 | The eye labels are a *unit inventory* with a designed excess (digraph signs or nulls) or a designed deficit (merged shapes), not a free per-occurrence choice. | Distinct-label count equals alphabet size ± a small designed excess; a free-choice plant does not show that equality. | Tiny synthetic plants with declared alphabet, digraph and merge rules. | unrun |
| 2 | I2260-2 | A filler class is drawn to resemble letters, so filler removal leaves the remainder at least as flat. | Removing the planted filler set leaves a flat remainder and shows no positional pattern; a position-based detector fails. | Synthetic ciphers with letter-like fillers. | unrun |
| 3 | I2260-3 | The shared opening's first glyph is a key indicator, not text, so bodies sharing it share a reading rule. | Grouping bodies by first glyph predicts where openings branch better than chance on indicator-carrying plants. | Synthetic plants with and without an indicator at position 1. | unrun |
| 4 | I2260-4 | The no-double observation is a cipher property, not a language one, since Arabic allows up to five repeats and forbids none. | A matched language null has a nonzero double rate; a zero-double generator is not modelling the language. | Matched synthetic text nulls only. | unrun |
| 5 | I2260-5 | A codebook can encode one word several ways (the Ottoman 14 page-types), so exact word repeats are suppressed. | A variable-code plant shows fewer exact word repeats than a fixed-code plant of the same inventory. | Synthetic codebook plants. | unrun |
| 6 | I2260-6 | The labels are a syllabary whose values are permuted per message, so cross-body label equality does not imply plaintext equality. | Within-body isomorph recovery succeeds; cross-body recovery fails at the same budget. | Synthetic permuted-syllabary plants. | unrun |
| 7 | I2260-7 | A pre-scripted 40-item code can carry only forty meanings, so message-level repetition would be high. | A 40-item plant shows heavy message-level reuse; a free-text plant does not. | Synthetic 40-item code plants; eye side is a record question only. | unrun |
| 8 | I2260-8 | A wide sign set can be *derived* from a small base plus modifiers (divan numerals; letter-plus-diacritic key), so the inventory has internal structure. | A derived plant clusters into sign families at a rate arbitrary-label plants do not, with no plaintext needed. | Tiny synthetic plants built from a declared derivation, against arbitrary-label plants. | unrun |
| 9 | I2260-9 | The labels may be a *coordinate table* exactly short of a grid (the Japanese 48-in-49 case), so a wide inventory can be one cell short of a rectangle. | Plants on an r×c table with k reserved cells give r·c − k labels and one never-used coordinate; free-label plants of the same size do not. | Tiny synthetic plants built with a declared table, against arbitrary-label plants. | unrun |
| 10 | I2260-10 | Rules quoted from a tradition may constrain the *key* or the *carrier* rather than the output symbols (the no-repeat poem key; 陰書 naming the note). | Every rule quoted as an output constraint should be attached to a worked example; rules without one stay unverified. | Desk check of this note's own rule table, no eye data. | unrun |
| 11 | I2260-11 | A mechanism that suppresses adjacent equal ciphertext symbols by substituting a fixed filler leaves a detectable trace: the filler's rate equals the language's double rate and its neighbours are constrained. | A plant with the 1901-style rule shows a filler class tracking the planted double rate, and removing it restores the histogram and the lost doubles; a free-cipher plant does not. | Tiny synthetic plants with a declared double rate. | unrun |
| 12 | I2260-12 | An Ottoman working booklet codes stems and affixes separately, so a ciphertext word is two code groups, not one. | A stem-and-affix plant shows a word-final group class an order of magnitude smaller than its stem class; a word-code plant's final groups are as diverse as its words. | Tiny synthetic codebook plants with declared stem and affix lists. | unrun |
| 13 | I2260-13 | Symbols drawn from a keyed *family* of tables of moderate size (the Chinese condenser family) are identifiable without a crib. | The planted table ranks first with a margin several times the spread of the rest; the same procedure on shuffled text yields no unique winner. | Tiny synthetic plants from a declared family and scoring model. | unrun |
| 14 | I2260-14 | If symbols are *computed* from a smaller index by a formula with a cyclic component, the sign set carries order information usable with no plaintext. | The formula plant's labels fall into constant-step cycles of the declared length; arbitrary-label plants show none beyond chance. | Tiny synthetic plants only. | unrun |

## What this step says is already covered (for lane 1's duplicate screen)

- **S2253-26** already carries al-Kindi and frequency analysis as a name in a Finnish-language history; this step does
  not count the frequency-analysis point and reads al-Kindi's treatise only for cipher classes, inventories, nulls and
  substitutes.
- **S2132-37** already carries Copiale's 83 letter-code glyphs with fixed homophones and nulls; no Copiale row here.
- **2132, 2136, 2151, 2158, 2244** carry modern homophonic statistics; this step adds historical non-European *designs*,
  not statistics.
- **S2160-2–4, S2191-1–2, S2163-27** carry 20th-century Japanese naval codes; this step stays before ~1868 for its
  Japanese rows and treats the modern sections as background only.
- **S2212-33, F2212-46/47, S2132-10–12** carry generic null ciphers and padding; this step adds dated non-European
  bodies that *prescribe* nulls, not the concept.
- **2212, 2246, 2247, 2255, 2257** close the European decks, rotors, Latin squares, periods and progressive alphabets;
  no re-read.
