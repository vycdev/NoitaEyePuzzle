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

## Third sitting (06:07–06:36)

### S2244-37 (Crypto Museum, Enigma Uhr)
- "The non-reciprocal nature of the Uhr prevented the use of Welchman's diagonal board in Bletchley's
  Bombes. It didn't however prevent the use of the Bombes themselves, provided long cribs and strong
  enough menus were available."
- 40-position scrambler replaces the patch cables; "10 positions produce a reciprocal substitution
  (every 4th position, starting at 00). The remaining 30 positions produced a non-reciprocal
  substitution."
- Break: "some Enigma operators were not aware of the new procedure and messages were re-sent using the
  basic Enigma key (i.e. a re-encodement)"; "they were able to predict the effect of all 40 settings,
  once a single setting was broken".

### S2244-38 (Crypto Museum, UKW-D)
- "the wiring was changed only once every 10 days"; "they mixed messages with and without the devices,
  using the same daily key. This provided long cribs".

### S2244-39 (Kelly, Typex)
- Cycles "continue to hold true if the stator settings are incorrect" but the output "still looks like
  ciphertext", so a hillclimb recovers the stators (2^15.7 settings, 2^23.3 operations on 200 letters);
  "about nine or ten cycles" for the rotors, 2^28.8 in all, against 2^41.2 for the whole key.
- Unknown wiring: 0.771 (2,905 trials, "within 5 wirings"), two rotors 0.611 per rotor and 0.359 for
  both; "approximately 2^88.4 per rotor".
- Success versus data, 2,000 trials per point: 1,000 chars 1; 2,000 15; 5,000 260; 10,000 506; 25,000
  918; 50,000 1,472; 75,000 1,559; 100,000 1,770.
- Rejewski on Typex needs "the operators repeat the message key and the middle and left rotors do not
  step", "a much rarer occurence" with nine notches.

### S2244-40 (Lee, SIGABA thesis)
- Savard–Pekelney: "10 or more messages encrypted with the same key"; wiring read only where "only C1 or
  C5 moves", matching transformation alphabets that "differ by a cyclic shift"; "only provide an
  outline … not clear if it can be pursued to a full compromise"; "unlikely that an operator will be so
  careless".
- "even if the crib used is very long, there might be some ambiguities"; "the number of rotorstreams does
  not have to drop to one in order for a substitution to be found".
- "defeating it not only defeats the SIGABA, but also defeats any cryptosystem where the rotors move
  according to any pseudorandom source".
- Interval rotors: "only possible when there are an odd number of contacts"; at 26 "at least one
  displacement must be used twice and at least once displacement will not be used".

### S2244-41 (Lasry, SIGABA MITM)
- Full keyspace 2^95.6; prior known-plaintext 2^86.7; MITM 2^60.2, "<100 GB RAM"; "a minimum of 8
  known-plaintext symbols"; "To date, no ciphertext-only attack has been proposed, except for an attack
  that requires multiple messages in depth".
- The hash key is the cipher-rotor "stepping sequence" over the 8 symbols (7·5 = 35 bits), plus the
  rotor setting.

### S2244-42 (quadibloc)
- Depth-of-two works "because the machine produces successive shifts of a known alphabet"; "For a
  machine like the Sigaba, which produces a different alphabet for each letter, an attack at a 'depth of
  two' is probably impossible without much additional information."
- Almost overlap: five of six wheels matching means "half the time, the displacement would match".

### S2244-43 / S2244-44 (M-138)
- 100 strips, ≤25 in the frame, one offset per message, blocks of 25 reuse the key; "using the same key
  for two blocks considerably weakens the cipher"; the one-block challenge had "no unique solution".
- Ciphertext-only at "75 or more" characters using 25 strips out of 100 (prior result 100 characters).

### S2244-17 / S2244-35 new pages (Friedman Part II; Kullback §§14–17)
- Schneider cipher: "there is a cycle in the system, composed of a constant number of groups of
  irregular lengths"; cycle lengths 3, 6, 10, 15, 21, 28 depend only on key length; the first 26 letters
  are discarded because the indicator group "do[es] not form a part of any cycle".
- Kullback: repetitions "which are present are causal or are accidental"; his 300-letter, 50/49/48/47
  alphabet example gives mean phi 1.13, 1.57, 1.33, 0.85 against 1.98 (monoalphabetic) and 1.14 (random)
  at six letters per column, decided as "1 percent … 52 percent" normal-table statements.

## S2244-45 (Weierud, *Sturgeon*)

- "the periodicity of at least 73 ˇ 71 ˇ 69 ˇ 67 = 23 961 009" (OCR shows the multiplication signs as
  a caron; read as 73·71·69·67).
- "The first Sturgeon message to be read was at a depth of 40".
- "With a depth of four one has only a 20% probability of finding a unique permutation. With a depth of
  seven or eight the probabilities are such that a workable key extraction can take place."
- "messages in depth were the only viable attack on these machines in 1944".
- German studies: T52a/b "could be broken with about 100 letters of cipher text without a crib";
  T52c "broken on a text of 1000 letters"; T52d/e "at a depth of ten messages could be read without a
  crib".
- Depth algebra and class: "phi(P + Q) = C + D"; the permutor "only reorders the Baudot code elements:
  it does not change the elements themselves", leaving "from 1 to 10, of choices for Q".

## S2244-46 (Sullivan & Weierud, *The Swiss NEMA Cipher Machine*)

- The design chose "a much more irregular motion of the wheels where the fast moving and slow moving
  wheels are interlaced such as to prevent the isolation of the fast wheel as was done with Enigma."
- "cyclic non-stepping occurs for 16666 out of a possible total of 17576 settings".
- "the in-depth sequences are relatively short (3–8 letters). However, they have a tendency to reoccur
  at intervals which are sometimes multiples of 26."
- The procedure repeats the two five-letter clear indicator groups at the end of the ciphertext and
  changes the message key per message.

## S2244-47 (Lasry, *Codebreaking T52* slides)

- Ciphertext-only: "Reduces search from 10^27 to 10^18 options"; "Solution in minutes for T52a/b".
- Known plaintext: "10 letter crib"; "Solution in minutes for T52a/b"; "In days for T52c/ca, using
  longer crib"; "Does not apply to T52d – Stepping depends on other wheels".
- T52d: guess the first two wheels' stepping, "testing 2(10-1)*2(10-1) = about 250,000 options";
  "thousands of computers x days"; T52e "100 times more processing time".

## S2244-48 (Lasry, *T52 Sturgeon Challenge*, Parts 4–5)

- Part 4: model and wheel settings supplied, ciphertext about 700 symbols.
- Part 5: "ten, in-depth ciphertexts are provided ... (each one has 100 symbols)", settings unknown.

## S2244-49 (Rehwald, *Implementierung und Kryptoanalyse der M-138*, Kassel 2015)

- Key space: "100!/75! · 25 ≈ 3,76 · 10^14 · 25 ≈ 2^161,3 · 25 ≈ 2^166"; unicity "U = H(k)/D =
  166/3,2 ≈ 52,2" characters, computed from a 3.2 bits/letter English redundancy.
- Weakness 1, periodicity: "jeder 25. Buchstabe mit demselben Streifen verschlüsselt … ergibt sich
  alle 25 Stellen eine monoalphabetische Verschlüsselung".
- Weakness 2, no self-map: offset 0 excluded, so a letter "nicht auf sich selbst abbilden" — the same
  limitation as Enigma, reached by a different route.
- Known plaintext is set intersection, not scoring: for each of 25 offsets, keep the strips that map
  each plaintext letter to the ciphertext letter at that offset, then intersect the sets at positions
  25 apart. The candidate count "fällt ab ca. 90 Zeichen auf 1"; a 25-character pair leaves "über 300
  Millionen" keys; a 48-character crib left exactly one undecided site with four candidates
  (9/59/63/87), settled by reading the four outputs.
- Ciphertext-only: hillclimb over the 25 strip positions, cost quoted per offset ("der Aufwand mit 25
  zu Multiplizieren"); success "erst ab einer Textlänge von ca. 180 Zeichen mit 50% Wahrscheinlichkeit";
  measured over 125–320 characters in steps of 5, 100 trials per length, 10/25/50 restarts, a key
  counted right at 90% plaintext agreement.
- Challenges: a 25-character block non-unique by unicity (a key was constructed for a chosen plaintext);
  100-character ciphertext with a 48-character crib solved in seconds; the 125-character ciphertext-only
  challenge failed with trigram/quadgram scoring and only fell after unigram frequencies were added and
  1,000 restarts were run at the offset the first pass suggested; the 75-character challenge was not
  solved.

## Sitting 6 — Lasry, Kopal and Wacker, M-209 pins and lugs (S2244-50)

- "messages as short as 750 letters, compared to 2 000− 2 500 letters with prior methods"; four-stage
  hillclimb, stages 1–2 Sullivan's divide-and-conquer; solved several M-209 challenges and the final
  exercises in Barker's 1977 book.
- Security split: "using messages shorter than 750 letters, and at least 6 lug overlaps, significantly
  increases the security"; at 1,250 letters 12 overlaps give 49% against 59% for 2 overlaps. Work
  factor: pin changes dominate stages 1–2; lug changes are "less than 10% of the key" changes.
- The framing datum: two longer Barker cryptograms, program run for "two days, without success" under
  the 1944 operating rules; "changing the settings of the program to instead apply the rules from the
  1942 version, a solution was produced in two hours, for the first message (with 1035 letters)", which
  had six lug overlaps; the remaining three then fell from known lug settings.
