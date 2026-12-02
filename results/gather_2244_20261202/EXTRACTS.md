# Step 2244 — named extracts

Short quotations only, kept because a later step would otherwise have to re-fetch the bodies.
Bodies were deleted after reading; the hashes are in `SOURCES.csv`.

## S2244-1 (Sale, Virtual Bletchley Park)

- "This would only work for an unsteckered Enigma or for a Steckered Enigma in which C and R were
  unsteckered."
- "The test for a loop of possible Steckers at a particular drum order and rotor position is to see
  if either only one or 25 of the lamps are lit. If all 26 lamps light then this position can be
  rejected."
- "If B is Steckered to G then G is also Steckered to B" (the diagonal board).

## S2244-3 (Ostwald & Weierud 2017)

- "It now comprises 'only' 60×26³ or 1,054,560 cases, which exactly matches the number of cases the
  Bombes at BP treated."
- "He used a text length of 647 letters, which is far beyond all observed authentic messages."
- "We do not know it exactly for Enigma, but it is probably around 20 letters" (unicity distance).
- 60×26⁴ = 27,418,560 "locations"; 26×25×26 = 16,900 relevant wheel positions.

## S2244-12 (Wilcox, NSA CCH, Appendix I)

- "The Bombe required two such closures in order to disprove thousands of possible settings. It also
  required a total of thirteen or fourteen links."
- Rate: "20,280 [tries] per second"; "50 seconds per short 3-wheel run"; "16 Enigma equivalents".
- "Since the Enigma cannot encipher a letter to itself" — the crib-alignment check.

## S2244-11 (Lasry dissertation, new pages)

- "the displacement sequence will not repeat itself until 26·25·23·21·19·17 = 101,405,850 ≈ 2²⁷
  steps."
- "the system does not generate isomorphs."
- Known plaintext: "as few as 50-55 contiguous matching ciphertext and plaintext characters.
  Usually, about 80 to 100 matching characters are needed."
- In-depth: "the best balance … is to process the first n = 8 characters of each message. With n < 5,
  a much higher number of in-depth messages were required. With n > 12 … the algorithm could not
  converge."
- The read-side gauge: with the left alphabet fixed, changing the right alphabet yields a putative
  plaintext related by a simple substitution.
- Rejewski: the middle-rotor assumption holds "with (26−6)/26 = 77% probability"; 3!·26³ = 105,456.
- M-209 challenges: 50-letter known plaintext solved; 40 letters "took about 10 hours on a 4-core
  3.4 GHz PC"; 60 letters with 50 given "in about 20 minutes".

## S2244-8 / S2244-9 (Chaocipher hit distance)

- "Hits never occur at a distance less than 7"; the transition table has 26 juxtaposition states and
  the proof is a shortest cycle from node 0 back to itself.
- Observed hits by step: 0 for steps 1–8, then 4, 6, 20, 57, 46, 81, 38 for steps 9–15; "two
  distinct peaks at steps 13 and 26".
- Exhibit 1: 13,615 characters, 100 repetitions of one 55-letter sentence, "no readily discernible
  cyclic repetition".

## S2244-4 (Shiu, Analysis of Solitaire)

- State space "over 237-bits"; the update is not injective, so "if an internal state is recovered
  then earlier states cannot necessarily be uniquely recovered".
- Consecutive keystream equality "roughly 0.0444 ≈ 1/22.5" against 1/26; bias detectable to distance
  26; a 10,000-character comparison gives "about 444 repeats … and the non-causal around 385".

## S2244-17 (Friedman 1920)

- The five-disk device: "with a key of 21 numbers, the length of the cycle is 21 groups, and the
  length of the period is 105 letters."
- "the ratio of the number of actual coincidences to the total number of possible coincidences is
  .038 for an incorrect case and .066 for a correct one."

## S2244-13 (Friedman 1924 Hebern memo)

- Ten test messages, plaintext unknown, one wheel wiring unknown; the first dispatch was solved
  "after approximately one week's intensive study of the data based on all ten messages".
- "it might be done with three [or] five hundred messages" for the ciphertext-only case.
