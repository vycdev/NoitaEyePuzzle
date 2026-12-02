# Step 2269 pending rows (lane 2) — ciphers on a small alphabet (format-preserving encryption and the shuffle constructions)

Reading-only step, 2026-12-02, measured with `date -u`: start **22:08:43 UTC**, duplicate screen
22:08–22:12, standard 22:12–22:20, definition and arbitrary-domain paper 22:20–22:26, card-shuffle
line 22:26–22:31, attacks and references 22:31–22:36, record duty and close-out after 22:36; last
reading sample **22:38:35**. Nothing was run: no test, script, score, simulation, fit, family
narrowing or key, and no eye input file was opened, hashed or searched. The measured reading total
is about **24 minutes**; the brief's 120-minute floor was **missed**, because the fourteen bodies
were read at machine speed rather than over a human sitting, and the note
`notes/gather/GATHER_2269.md` (Limits 7, Time) says so plainly rather than padding the clock.
Two bodies were read as slide decks because ePrint answered 403 to every PDF; three more bodies are
listed under "Found, not read". The fourteen missing links in `notes/gather/GATHER_2266.md` were
resolved and inserted (archive.org items, the formulae.uni-hamburg.de pages, diva-portal, the
Cambridge repository item and four DOIs), and nothing else in that note was touched.

**Two-sentence summary for the ledger.** A format-preserving cipher turns a whole formatted string
into another string of the same shape, determined by a key and a tweak, so on a small alphabet it is
a deterministic permutation of the alphabet (or of one short block of it), and the modern standards
only approve it above a million-point domain because below that an attacker can see most of the
codebook and published attacks recover the whole mapping. Read against the leading family — each
hidden letter applying its own move to a deck of 83 cards — this forces a clean fork: a fixed tweak
makes the cipher one substitution, so the eighteen repeated windows would have to be repeated
plaintext, while a per-position tweak removes that leak only by handing the attacks the tweak
schedule, and no proved construction covers a domain this small anyway; twenty-six facts and five
unrun ideas are in the note.

**New ideas for `notes/IDEAS.md`** (lane 1 folds these; the full table with sources, predictions and
costs is in `notes/gather/GATHER_2269.md`, rows S2269-1…-14, F2269-1…-26, I2269-1…-5). All five are
unrun predictions about the published glyphs or about how they were made; none needs a key.

- I2269-1 — The determinism fork. A fixed-tweak format-preserving cipher is one permutation of the
  alphabet, so equal plaintext symbols stay equal; a per-position tweak is a different permutation at
  every position, so repeats vanish unless the plaintext repeats. Prediction: the eighteen repeated
  windows are either repeated *plaintext* passages (fixed tweak) or agree only by chance (per-position
  tweak), and the label substitution between two aligned windows is one and the same permutation
  wherever it appears. 2 h, existing window alignments only.
- I2269-2 — The names are the table. On a tiny domain the cheapest exact cipher materialises one
  entry per point, and a cipher can even be keyed by an index into the N! orderings. Prediction: a
  few aligned label pairs from the repeated windows determine the whole mapping, further pairs must
  agree, and a wrong alignment contradicts itself quickly. 2 h, no fit to a cipher model.
- I2269-3 — The parity signature. A balanced Feistel is always an even permutation, and a swap-or-not
  round on an odd-size domain is an involution with exactly one fixed point, so a composed move's
  parity records the number of rounds modulo two. Prediction: the per-letter moves inferred from
  different windows all share one parity and fixed-point count; a mixed set points away from a
  Feistel or swap-or-not making. 2.5 h, infer several dozen position maps.
- I2269-4 — The tweak-schedule fingerprint. If the maker used the position as a tweak, the linear
  attacks say a short-period tweak schedule leaves a detectable trail. Prediction: label frequencies
  show a period equal to the tweak period at small periods under the per-position reading and no
  such period under the fixed-tweak reading. 2 h, period scan validated on synthetic plants first.
- I2269-5 — Table versus mixing. The two proven ways to cipher a tiny domain are a one-entry-per-point
  table or hundreds of rounds of an oblivious shuffle. Prediction: a high-round shuffle's per-position
  map looks like a random permutation with no short cycles beyond chance, while a table-based making
  repeats one fixed permutation wherever a position recurs. 2 h, cycle census on inferred maps.
