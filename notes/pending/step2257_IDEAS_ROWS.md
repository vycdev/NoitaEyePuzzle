# Step 2257 pending rows (lane 2) — Sacco's solution and Friedman's isomorph attack on irregular progressive alphabets

Reading-only step, 13:54–15:2x UTC, 2026-12-02. Nothing was run. These are the **9** unrun rows from
`notes/gather/GATHER_2257.md` (section *Ideas*), in the ledger's Tier 1 shape; lane 1 owns `notes/IDEAS.md` and should
fold or strike them there. The step's reconciliation is not an idea and is not tabled here; it is a proposed **wording
correction to F2228-23**, recorded at the foot of this file.

| # | Idea | Hypothesis (one line) | Prediction about the published glyphs | Test | Result |
|---|---|---|---|---|---|
| 1 | I2257-1 | An interrupted-key progression is anchored by a single trigger letter that restarts the alphabet series. | One glyph's occurrence pattern explains the offsets between the windows; if the offsets match no single glyph's positions, the reset reading fails. | Synthetic interrupted-key plants, then a read-only comparison against the record's offset list. | unrun |
| 2 | I2257-2 | The windows are latent repetitions enciphered at a cyclical offset (the MCA §64 situation). | Windows come in two or three sets whose internal gap patterns coincide exactly after an integer offset; every window having a distinct gap pattern refutes it. | Bookkeeping over the published window alignments. | unrun |
| 3 | I2257-3 | A periodic step pattern (1-2-3 or 2-5-7-3-1) is present, so transcription at the pattern length should raise column monoalphabeticity. | A χ/φ rise at exactly one candidate pattern length and not at its neighbours. | Declared transposition widths with matched shuffles. | unrun |
| 4 | I2257-4 | The alphabets are unrelated rather than shifted copies of one component, so chaining cannot leave the relabelling class. | Every chained "value" is free up to a common relabelling; no naming of a plaintext letter survives a relabelling. | Structural check of the chained equivalences; no fit. | unrun |
| 5 | I2257-5 | The maker used a dinome/frequential matrix of the kind Sacco's manual is cited for (100 cells, double-transposed). | Glyph pairs behave like two independent coordinates, not one shared symbol: no adjacent equality within a coordinate, different repeat profile. | Synthetic dinome plants at the eyes' length and alphabet. | unrun |
| 6 | I2257-6 | A Kryha-style fixed gear drives the progression, so the step cycle has few distinct values. | Offset statistics cluster into a small number of step classes; all-distinct offsets refute it. | Synthetic fixed-gear plants, then a read-only offset tally. | unrun |
| 7 | I2257-7 | A probable-word attack of the A60206 kind is defined only if one window's equality pattern matches a candidate word exactly. | At most one or two words fit a window without edits; no fit at all kills the route for that window. | Interval-pattern matching against a declared word list; no key work. | unrun |
| 8 | I2257-8 | If a trigger letter exists, it cannot lie between two copies of a repeat (MC III §21c), so the repeat map excludes glyphs. | A non-trivial excluded set that shrinks as more repeats are used. | Set arithmetic over the published repeat map. | unrun |
| 9 | I2257-9 | A text-derived (autokey) progression leaves monoalphabetic conditional distributions at exactly one interval. | Monoalphabeticity at one interval and not at others; all intervals looking alike refutes it. | Conditional distributions with volume checks, matched nulls. | unrun |

**Two-sentence summary.** The step read the classical progressive-alphabet and isomorph literature, including Friedman's
worked isomorph solutions and a 1950s method memorandum, and found that these methods recover the cipher *alphabet
component* or the relative *offsets* of messages that share one keying sequence, never an arbitrary irregular step list,
and that they need either a repeating step pattern, a restart anchor, or a known period. The record's F2228-23,
"Sacco's solution, Isomorphism, Friedmans technique", turns out to be a lecturer's three-word annotation of a borrowed
taxonomy with a bibliography pointer to Sacco's 1947 manual, which no reachable library copy allows one to read, so no
readable text and no key appeared and nothing was tested.

**Proposed wording correction for F2228-23 (lane 1 decision).** The row should be marked as a *bare taxonomy entry*
rather than as evidence that a method exists: Lanaki's Lecture 9 says the classification is his own rearrangement of
Lauer's, the entry gives no inputs, yield or page reference, and the Sacco third of it is a bibliography line for the
1947 *Manuale*, which is lending-restricted in its only English form. The two methods that do exist in the classical
record should be described in their own rows: isomorph chaining to an *equivalent* primary component (MCA II ch. IX
§§64, 71; MC III §28, five isomorphs of 10–11 letters in three messages), and χ/κ distribution matching to the
component and the relative offsets of messages in one keying sequence (MCA §§69, 72; MC III §§41–51), neither of which
recovers an arbitrary irregular step sequence, and both of which defer mechanical progression to a "next text" that the
interim edition never issued.
