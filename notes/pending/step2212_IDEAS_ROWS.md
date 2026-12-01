# Step 2212 — rows for lane 1 to fold into notes/IDEAS.md

**Two-sentence summary.** This step read 31 public bodies on how card and deck ciphers carry a key, an order and a check: Solitaire and its three cryptanalyses, the memorised-deck and stack tradition, the shuffle mathematics, grille practice, a survey repository of eight playing-card ciphers, and Gallup's 1901 bi-literal book. The recurring design fact is that the deck order itself is the key, that three independent ciphers ship their per-message keying as a 26- or 27-letter prefix at the front of the ciphertext, and that every published cipher of this kind is checked by trajectory rather than by an in-text token; no readable Eye text appeared and every test was deferred.

## Tier 1 rows (GATHERED — no test run)

| # | Idea | Hypothesis | Test (deferred) | Cost |
| --- | --- | --- | --- | --- |
| 1 | Prefix keying | If the Eyes come from a deck cipher, the shared c1…c24 openings are keying material, not text: three published ciphers put a 26/27-glyph keying prefix at the front of the ciphertext. | On fresh synthetic plants from a prefix-keyed cipher, cut bodies at the shared prefix and test whether a second body with the same prefix and a different continuation reproduces the observed fork at 5, 9, 20 and 24. | 4 h |
| 2 | One order, no second table | A single deck order can replace a checkerboard, two transposition keywords and two generator seeds, so a card account of the Eyes needs no hidden substitution table. | Hold the order fixed, vary only the read rule on synthetic plants, and see whether any read rule gives near-flat 83-value counts with no adjacent equals. | 5 h |
| 3 | Two encodings per letter | With 52 cards for 26 letters every letter has two encodings, so a body with no adjacent equal glyphs may reflect encoder choice rather than the cipher's natural law. | Run a published two-encoding cipher on synthetic English with and without the free choice and count the adjacent repeats removed by choice alone. | 3 h |
| 4 | Reachable-order check | One free deal-and-riffle reaches exactly 2^(n−1) orders, characterised by "first j distinct modulo j" and by decomposition into two monotone chains. | Apply the property to the positions implied by a candidate decoding of one body, before any language scoring. | 2 h |
| 5 | Check by trajectory | Published checks print the intermediate deck state after every step, so a correct Eye model should predict per-glyph states, not just a final string. | Require any candidate model to emit per-step deck states and check them against a held-out body's opening. | 3 h |
| 6 | Pre-image count decides collapse | The damage from an irreversible card update depends on pre-images per state: 27 pre-images collapse to 1-cycles, 0–3 behave like a bijection. | On synthetic plants, find how many pre-images per state are compatible with zero adjacent repeats over 1,027 glyphs. | 3 h |

## Sources for lane 1

Full detail, exact quotations and per-body notes: `notes/gather/GATHER_2212.md`. Compact receipts: `results/gather_2212_20261201/`.
