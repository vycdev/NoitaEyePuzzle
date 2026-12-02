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

## Continuation sitting (05:30–06:05)

### S2244-19 (Derks 2025, reading the 1943–45 SSA document)
- "It turns out to be possible to do this reconstruction for rather short messages, of the order of 75
  characters or so. Partial or incomplete solutions are generally possible with as few as 50
  characters." (Morris's abstract, quoted in the thesis)
- The historical attacks "require either some operational vulnerability to exploit, such as two
  messages that are in depth or that have identical plain text, or otherwise make use of unreliable
  methods that do not guarantee decryption."

### S2244-20 (Reeds–Ritchie–Morris 1978)
- "It is this subtle regularity that Morris was able to exploit" — each wheel returns to the same
  position every n letters even though the total period is 101,405,850.
- Results table: 1,500 chars 97% gibberish; 1,750 77%; 2,000 53%; 2,250 23%; 2,500 17%; 2,750 0%.
- "2048 characters divided by 64 subscripts gives only 32 letters per alphabet".

### S2244-21 (Bouchaud)
- "we cut the key sequence with a period equal to the size of the wheel in question … In each column,
  the same Pin is used".
- "at least 75 displacements (then 75 characters), possibly only 50".

### S2244-22 (Erskine 2008)
- "Ideally, 400 messages were required on a given day … With only 300 messages, Banburismus was still
  feasible".
- M4: "about 7800 (26² × 300) messages would have been required in a day's traffic, and no traffic in
  an M4 cipher ever approached that figure".
- "500 signals with an average length of 150 letters therefore needed about 75,000 cards".
- "The first Banburismus menu produced 256 stops, none of which was correct."

### S2244-23/24 (Turing)
- "I will assume here that the period of the cipher has already been determined … but that is not so
  elementary."
- Fit: "the series of substitutions for one message being those for another with some at the beginning
  omitted".
- "we score a factor of 26β for an X and a factor of (26/25)(1−β) for an O".
- Letter subtractor: "a slide of 25 can only be the sum of slides of 9, 8, and 8 … whilst a slide of 15
  can be any of [many]".

### S2244-26/28/29 (cylinder)
- "one and the same displacement" for a 20-letter block (Friedman §61b).
- M-94 under one disk sequence: "six hours" to "two or three days" (Friedman §65a).
- "not very safe if more than one line of text is encoded with the same order of the wheels" (museum).
- "Mechanical cryptographs, by their very nature, can hardly avoid being cyclic in operation."
- Wheatstone: the key depends on "the exact composition of the text to be enciphered".

### S2244-31 (Antuori et al. 2021)
- "This model assumes that the rotors and their order are known."
- Acyclic 12-letter menu: 128.4 stops, 17,912 solutions; two-cycle menu: 1–2 stops.
- "only 40% of the rotor positions had a composition fixed point"; "usually, a dozen messages".

### S2244-33 (Shannon 1949)
- "it is only the existence of redundancy in the original messages that makes a solution possible".
- "If the material is of the same order or shorter than the unicity distance the solution is highly
  suspicious."
- Strongly ideal iff "for any two keys, [the transformation] is a measure preserving transformation of
  the message space into itself".

### S2244-34 (Rejewski 1980)
- "for 13 transpositions there are 2¹³·13! = 51011754393600 solutions".
- The set of six equations with S, N, Q "is not known to the author whether … solvable without further
  data", but two days of the same drum setting would do, and "in several hundred days a pair of days
  with the same drum setting can be expected".
- Cyclometer: "Their number, always even, is equal to the doubled number of letters in one of the
  cycles".

### S2244-35 (Kullback 1938)
- "the probability of monographic coincidence in random text of a 26-element alphabet is 0.0385 …
  K_r = 1/n"; for English telegraphic plain text "0.066".
- "it is possible to determine the period of a polyalphabetic cipher, where the number of alphabets is
  large and the number of letters per distribution is small, even though there are no long repetitions".
- Charts: a 20-letter vs 30-letter match at χ = 33 gives 8% false-positive and 21% false-negative.
- "A cryptographic system which has no invariant characteristics would be secure against unauthorized
  decipherment."

### S2244-36 (SIGABA paper)
- Friedman on Hebern: "the keying mechanism is a part of the device itself. Periodical recurrence of
  movements is a natural characteristic of all such mechanisms and the predictable factor thus
  introduced defeats the essential purpose."
- SIGABA: aperiodic stepping, "5,855 stepping actions … dependent solely on the key", which "precluded
  all known analytical solutions".
