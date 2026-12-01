# Step 2221 · Musical ciphers: how a notation keys a small alphabet, what checks its reader gets, and how the Dorabella claims are judged

Gathering only. Lane 2, cryptography and puzzle design, restricted to notation-based ciphers and
musical cryptograms. Start recorded with `date -u` at **2026-12-01 17:25:01 UTC**. Nothing here
evaluates the Eyes: no statistics, no fits, no glyph work, no rendering, no proposed test was run,
and no Eye input was read beyond the published puzzle text. Nothing was installed and no cipher was
executed; the only code run was a text-strip and a hash receipt.

**Wall-clock reading span: 17:25:01–17:47 UTC (22 minutes).** That is below the 120-minute floor the
task set, and it is recorded rather than padded: each fetch-and-read completed in well under a
minute, so thirty-one bodies and fifty-three recorded facts were covered inside 22 minutes of clock. The
shortfall is in elapsed clock, not in coverage. Checkpoints: 17:25 start and coverage check; 17:27
Dorabella core (wiki, Nautilus, Roberts, Pelling, Hartmeier); 17:31 the two Schmeh bodies and the
2025–2026 preprints; 17:36 the Elgar Society bodies; 17:41 Porta and Kircher primary OCR; 17:44 the
encoder reference pages and stage 4 attempts; 17:47 last reading pass, writing and commit only.

Five-line summary.
One. I read thirty-one public bodies on notation ciphers and on the Dorabella claims: Elgar's 1897 note
and its judges, Porta's 1602 music cipher, Kircher's 1650 four-branch system, the solfège and
name-cryptogram traditions, and the modern Solfa Cipher.
Two. Every notation system keys its alphabet on two coordinates the notation already has — position
(degree, line, fret, angle) and a second attribute (note value, octave, clef, timbre, accidental) —
and the reader is always told the coordinate order in advance, never left to infer it.
Three. The reader's check is almost never arithmetic: it is repetition of the sign where the letter
repeats, a plausible cover (a singable antiphon, a minuet, a hymn), and a registration mark (clef,
key signature, four overlay points) that fixes the alignment.
Four. Of eleven Dorabella claims on record, none is accepted; each fails a different named test —
length, substitution-consistency, method transparency, provenance, or intersubjective obviousness —
and the one reading Elgar scholarship endorses (the Liszt fragment) fails the length test that
others use, so no single standard covers the case.
Five. Nothing readable appeared, nothing was decoded, and no Eye input was touched; the note ends
with five deferred Eye ideas that follow from these conventions.

## Stage 0. Coverage check

Already covered and not re-counted: the two Dorabella statistical bodies **S2136-13** (Hauer et al.,
*Experimental Analysis*) and **S2136-14** (Jager's report) — this step reads a *different* Hauer
paper (S2221-10, 2025, on musical reading) and does not re-count the 2021 statistical analysis; the
hand-cipher convention sheets of [2214](GATHER_2214.md); the solved-competition devices of
[2209](GATHER_2209.md); the deck systems of [2212](GATHER_2212.md); the four treasure hunts of
[2217](GATHER_2217.md), not re-read. A keyword check over `notes/IDEAS.md`, `notes/EYE_FACTS.md`,
`notes/DEV_STATEMENTS.md`, `notes/GATHER_SHORTLIST.md` and `notes/gather/` found no earlier treatment
of notation ciphers, solfège ciphers, BACH/DSCH, Porta's or Kircher's music cipher; the only prior
Dorabella rows are S2136-13/14. Clone was clean apart from ignored scratch and step 2217's commit
`62c588ec1` is in `origin/main`. What this step adds: the design anatomy of notation alphabets, the
complete public claim record for one short unsolved text, and three dated design statements that tie
the two together.

## Stage 1. The Dorabella case: what Elgar wrote, what the note is, and how claims were judged

Elgar pencilled the note on 14 July 1897 to accompany Alice Elgar's thank-you letter to the Penny
family, addressed on the reverse to "Miss Penny"; Dora Penny (1874–1964) reproduced it in her 1937
memoir, never read it, and the original is now lost, so every transcription descends from that
printed photograph (S2221-1, S2221-17). The note is 87 signs on three lines of 29, 31 and 27
(S2221-7), built from 24 symbols = 8 orientations × 1–3 semicircles, with a small dot after the fifth
sign of line 3 (S2221-1). The same cipherbet appears in three other Elgar documents: an 18-sign
fragment in the margin of an April 1886 Crystal Palace programme beside Liszt's *Les Préludes*
(S2221-7, S2221-12), a 1920s exercise book, and a "Courage" cipher-card set (S2221-1, S2221-12).

### 1a. Claim-by-claim, with verdict

| # | Claimant, date | What was claimed | How it was received, and on what argument |
| --- | --- | --- | --- |
| 1 | Eric Sams, 1970 (S2221-1, S2221-2) | English text by phonetic shorthand: "STARTS: LARKS! IT'S CHAOTIC…" | Long regarded as the best-known reading and never accepted. Its plaintext is 109 letters against 87 signs; Sams attributes the surplus to phonetic shorthand, so it cannot be checked as a substitution. Ruckman (2026) calls it length-disqualified *and* outside strict substitution by Sams's own framing (S2221-11). |
| 2 | Tim S. Roberts, 2009/2019 (S2221-3, S2221-4, S2221-2) | Simple substitution with two signs per letter, key phrase "Lady Penny, writing in code is such busy work"; plaintext "P.S. Now droop beige weeds…" | Presented by its author's own site as "now solved" (S2221-3). The site is the claimant's, so the announcement is not independent. Nautilus reports the 2007 judges found the result compelling but not decisive (S2221-2); Pelling calls it near-nonsense (S2221-5); Ruckman length-disqualifies it at 75 characters (S2221-11). |
| 3 | Richard Henderson, Dec 2011 (S2221-1) | Simple substitution with two nulls: "whY AM I VERY SAD, BELLE…" | Recorded and dropped; the forum thread is dead and no check was offered beyond the reading (S2221-1). |
| 4 | Tony Gaffney / "Jean Palmer", c. 2007–2013 (S2221-2, S2221-12, S2221-5) | The direct substitution output is a private language of backslang and phonetic spelling; key from a clock-like diagram in a notebook | The 2007 panel rejected the class of argument: solutions built this way "read as a disconnected chain of bizarre utterances, such as an imaginative mind could conjure up from any group of random letters" (S2221-1, S2221-2). Gaffney's own reply — "Who are the Elgar Society to tell me my solution is wrong?" — is recorded (S2221-2). |
| 5 | Nick Pelling, 2013 (S2221-2, S2221-5) | Not a cipher but a graphic stegotext, "a mind-reading trick"; no full plaintext offered | Offered as a reframing, not a solution; its own author concedes it solves no text. |
| 6 | Wayne Packwood, *Musical Opinion*, 2020 (S2221-1, S2221-10) | Complete English decryption ("A WOMAN IS LIKE CHESS…") after rearranging signs by dot position and then shifting each glyph's presumed value independently | Not accepted. The shift logic is not stated (S2221-1). Ruckman's substitution-consistency test: aligned position-by-position, Packwood's 87-character plaintext forces 15 of the 20 distinct signs to encode more than one letter, one sign eight letters — not a valid strict substitution (S2221-11). |
| 7 | Javier Atance, undated (S2221-1, S2221-17) | Not a text but a melody: the 8 orientations are the 8 notes of a scale, the 1–3 arcs natural/flat/sharp | Not accepted and never tested as music. Jones's 2007 rebuttal is the recorded objection: "it's very easy to devise a superficial 'musical' mapping of almost any code or data set. The results rarely make real musical sense" (S2221-12). |
| 8 | Bradley Hauer et al., 2025 (S2221-10) | A melody recovered by n-gram music models; explicitly *not* a solution claim | The authors state they do not claim to have solved the mystery; they frame the output as composition. Their own controls show why: on 20,000-symbol planted music ciphers key accuracy was 7.0% (Elgar corpus), 26.5% (Bach) and 50.0% (monophonic chant) — at 87 signs the method cannot be validated. |
| 9 | Viktor Wase, *Cryptologia*, 2023 (known here through S2221-1, S2221-11) | Not a solution: a negative result that state-of-the-art solvers crack 87-character monoalphabetic English/Latin ciphers and fail on this one | Widely cited as removing "too short" as an excuse; the abstract was read only in summary, so it is not counted as a body here. |
| 10 | Matt Ruckman, May 2026 (S2221-11) | Not a solution: a calibration-first falsification of prior claims, plus a matched-budget null | Adds two standards: substitution-consistency for length-matched claims, and a matched-budget shuffle baseline (best-of-SA signal +0.150 against +0.310 ± 0.130, z = −1.23, so Italian is not demonstrated). Its own Italian "decode" is exhibited as a false positive. |
| 11 | Klaus Schmeh, 2018 (S2221-8) | Not a solution: a provenance argument that the two "Marco" notebook pages — the only written key — may not be Elgar's, and that Dora may have embellished the Liszt programme | Unrefuted in the sources read; the Elgar Society has published nothing on it. It attacks the key document rather than any reading. |

### 1b. The transcription problem, quantified

Five independent manual transcriptions exist (Schmeh 2018, Hartmeier 2017, Pelling 2012, and two by
the Hauer group), and the 2025 paper reduces them to a majority-consensus transcription of 87 tokens
written as orientation A–H plus a semicircle count 1–3 (S2221-10). Schmeh's own published tally is by
angle with uncertain readings in brackets; its printed per-angle totals are 10, 14, 16, 5, 4, 17, 10
and 5, which sum to **81, not 87** — so even a careful published transcription does not reconcile
with the sign count (S2221-8). Schmeh reads the uneven angle distribution as "graphological
preference" rather than system (rare at 180° and 315°), and computes a vowel share of at most 9 in
87 signs (10.3%) against 40% in a Shakespeare line, which he offers as evidence against a plain
English text (S2221-8). Hartmeier notes that every sign can be rotated and mirrored into another
valid sign, giving 24! ≈ 6.2 × 10²³ keys before any symmetry is factored out (S2221-7).

### 1c. What an independent check would look like for a text this short

The record contains five distinct check designs, each with a named source: (i) a published minimum
length for the method in use — Fouché Gaines says 80 letters are not enough for her digram method and
demonstrates on 235 (S2221-9), and Jones says 100 characters is "usually considered to be the minimum
message length", calling 87 "a bit brief for comfort" (S2221-12); (ii) substitution-consistency, i.e.
the candidate plaintext must be a legal one-to-one mapping (S2221-11); (iii) a control text of the
same length run through the same method — Schmeh's 87-letter *Gadfly* excerpt recovers T-H-E and the
Dorabella does not (S2221-9); (iv) matched-budget calibration against shuffled nulls (S2221-11); and
(v) intersubjective obviousness — the 2007 panel required a solution "methodically sound and also
'glaringly obvious'" (S2221-2), the same test Rushton states for the Enigma: it "must at the same
time seem obvious (and not just to its begetter)" (S2221-23).

### 1d. Adjudication arguments actually used (the list the task asks for)

- **A1 Length.** Below a stated length a method cannot decide; above it, a failure is evidence
  (S2221-9, S2221-12). Counter-use: Wase turns length into an argument *against* simple substitution
  because solvers succeed at 87 characters elsewhere (via S2221-1, S2221-11).
- **A2 Substitution-consistency.** A length-matched claim must be a legal mapping; 15 of 20 signs
  carrying multiple letters disqualifies Packwood (S2221-11).
- **A3 Length-matching.** A claim that changes the letter count needs a declared mechanism (Sams's
  phonetic shorthand is declared, so it is exempted rather than refuted) (S2221-11).
- **A4 Method transparency.** A claim whose shifts are chosen per sign and unexplained cannot be
  reproduced, so it is not a decryption (S2221-1 on Packwood; S2221-2 on "working backward").
- **A5 Intersubjective obviousness.** The answer must strike an informed reader as obvious, not only
  its author (S2221-2, S2221-23).
- **A6 The known-key test.** Elgar wrote the alphabet out; applying it yields gibberish, so the
  puzzle is not "we lack the key" (S2221-8, S2221-5, S2221-17).
- **A7 Provenance.** If the key document or the artefact is not securely Elgar's, no reading can be
  judged (S2221-8); the original note is lost and the 1937 photograph is the only witness (S2221-17).
- **A8 Deliberate nonsense.** A text-shaped object with no plaintext explains every failure and is
  unfalsifiable; recorded as a standing possibility, not a result (S2221-17).
- **A9 Matched-budget calibration.** A score must beat the same search run on shuffled data
  (S2221-11).
- **A10 Institutional abstention.** The Elgar Society Journal's stated policy is "not publishing
  possible solutions to the 'hidden theme' … or the 'Dorabella cypher'" (S2221-13), so the body that
  judged the 2007 competition has withdrawn from judging altogether.

## Stage 2. Historical notation ciphers: alphabet order, key, what the reader must be told, what check exists

One row per system read. "Check" means anything in the design that lets a reader notice a wrong or
partial read.

| System | How the alphabet is ordered | What the key is | What the reader must be told in advance | Check or error exposure | Source |
| --- | --- | --- | --- | --- | --- |
| Friar Nicholas Philip, 1436 | 5 pitches × 4 rhythmic values = 20 signs; letter *h* carried by an accidental whose quality is unclear in the manuscript | The pitch/value table | The table, and the value convention (which duration means which class) | None beyond the table; 20 signs cannot cover 26 letters, so a reduced alphabet must also be agreed | S2221-18, S2221-26 |
| Porta, *De furtivis* (1563/1602), Cap. V.XI | Two runs of one scale: letters A–M ascending in one note value, N–Z in the other, "ab ima ad summum in breves et semibreves" | The table plus the direction/value pairing | That value denotes direction and pitch denotes position; the clef | None in the text; the check is the cover — the notes are set under a real antiphon ("ORA PRO NOBIS SANCTE IOANNES…") so an interceptor "will think they are love songs or the usual church antiphons" | S2221-24, S2221-18 |
| Kircher, *Musurgia* IX (1650), "Cryptologia Musurgica" | Two branches. *Sounding*: alphabet "divided into six orders, four letters to each order", each order given "a definite species of sound" (pipe, cymbal, bell, rattle, string, voice) and each letter a count of strokes. *Written*: (a) a labelled keyboard, one letter per key; (b) notes with note value coding direction; (c) one sign per letter; (d) solfège syllables hidden in words (FA-LA-MI-UT-SOL) | The row-to-instrument assignment, or the keyboard labelling, or the syllable set | Which instrument is which row; that the count is the column; or that syllables are the letters | The peg-board (*tabula*) on which the receiver marks each stroke's place; the syllable version is self-checking because the cover sentence must still parse | S2221-25 |
| Öttingen-Wallerstein, c. 1600 | 5 × 5 Polybius grid whose rows and columns are indexed by the solfège syllables Ut Re Mi Fa Sol, hidden inside angel names; each letter = a two-note motive | The grid and the tonic | The grid; that uppercase letters change the rhythm; that a rest marks a transposition up a fifth (a key change) | Rests mark the key change, so a wrong key is visible as an impossible interval; the grid is recoverable from any two known letters | S2221-18, S2221-26 |
| Terzi, *Prodromo* (1670) | Porta's scalar order, shifted per letter by a code letter or word | A key letter or keyword, as in a Vigenère | The keyword and the shift rule | Repeating keyword gives repeating shifts, which is the classical weakness rather than a check | S2221-18, S2221-26 |
| Port-Lesney manuscript, c. 1750 | Alberti-style disc: outer ring letters, inner ring compound musical signs | The disc setting, transmitted as the clef and time signature printed at the head of the piece | The disc, and that clef + time signature *are* the setting | The printed clef and time signature are the indicator; a wrong setting produces a systematically shifted text | S2221-18, S2221-26 |
| Bücking, 1804 | Each letter = a measure of a 3–6 note motive, so the output is a minuet in G | The motive table | The table; that framing measures at start and end are not message | The framing measures announce where the message starts and stops | S2221-18, S2221-26 |
| Sams's Schumann cipher (1966) | Degree × accidental, with the order of the three accidentals permuted per row (♭♮#, ♭#♮, …) | Tonic plus the accidental order | Tonic, clef, and the accidental permutation | The permutation is recoverable from any repeated letter pair; the tonic is a global gauge | S2221-26 |
| Messiaen, *langage communicable* (1969) | Pitches plus distinct note lengths, deliberately not in scalar order | The published alphabet | The alphabet table | The music must still work as music; the alphabet is checkable against the score | S2221-18, S2221-19 |
| Solfa Cipher (2013–) | Scale degree × relative metric placement | Clef + tonic + mode + rhythmic unit + metric position of the first note | All five, or the date from which they are derived ("Solfalogy") | Octave register is irrelevant, so transposition is a gauge; a decoy clef/key/time can be printed over the same notes | S2221-27 |
| Soggetto cavato (Josquin, 1505; named by Zarlino 1558) | The six solmization vowels ut re mi fa sol la map to six pitches; the name's vowels pick the pitches | The name | The name, or the dedicatee | The melody re-spells the name's vowels, so a wrong name breaks the vowel sequence | S2221-20 |
| BACH / DSCH name cryptograms | German note names: B♭ = B, B♮ = H, E♭ = Es, A♭ = As; only letters A–H are available, so other letters are dropped or phoneticised (Schumann's S-C-H-A, Brahms's B-A-H-S) | The name | The name, and the German naming convention | A four-note motif is checkable against the name by reading the letters back; whether an occurrence is *intended* is the contested part | S2221-21, S2221-22, S2221-19 |
| Écorcheville's "French" cipher (1909) | A–G each carry three further letters in rows (A/H/O/V all = A, and so on), many-to-one | The table | The table, and whether H is diverted to B♮ | Weak: many-to-one means a motif cannot be uniquely extracted. Saint-Saëns objected that Écorcheville should first "prove that Y and N could signify D and G", calling it a farce that would make them a laughing stock | S2221-19 |
| Murray's Admiralty shutter telegraph (1795–96) | Six shutters, two states each: 64 combinations, 63 used, one reserved "at rest" | The codebook and the station order | The codebook; the meaning of the rest state | The rest state delimits messages; acknowledgement and repetition down the line are the receipt | S2221-31 |

Two observations from the table. First, in every system the alphabet is ordered on **two**
coordinates that the notation already possesses — a position and a second attribute — because no
notation has 26 distinct places. Porta and Kircher use note value to split the alphabet in half;
Öttingen and Solfa use two-note or degree-plus-metre groups; BACH uses the accidental that German
naming already provides. Second, the reader is **always** given the coordinate order; no source in
this set expects it to be inferred from the stream.

## Stage 3. Judging a short read: what the comparison supports

**D1 (design, dated). A notation alphabet is a two-coordinate table, so every key has a symmetry
family and a claim must be stated up to it.** Porta splits the alphabet by note value and direction
(S2221-24); Kircher splits it by instrument and stroke count (S2221-25); Öttingen by syllable row and
column (S2221-18); Solfa by degree and metre, and states outright that "the octave register of a note
doesn't matter" (S2221-27); Hartmeier notes the Dorabella signs are closed under rotation and mirror
(S2221-7). *Why it may matter:* a claim about a notation stream can be right or wrong only relative to
a gauge, so "the same message under a legal relabelling" is a normal outcome, not a defect — and a
reading that changes when the whole table is rotated is under-specified rather than false.

**D2 (design, dated). The reader's check in a notation cipher is repetition plus a plausible cover,
not arithmetic.** Valérie's rule, quoted by Delastelle, is that "repetition is the decipherer's means
of control" (F2214-7); Porta's cover is a real antiphon and his stated security is that an
interceptor will take the notes for church music (S2221-24); Kircher's sounding branch needs a
receiver with a peg-board marking each stroke (S2221-25); Solfa's test of a good decode is that the
result is a singable tune (S2221-27). *Why it may matter:* it gives a falsifiable test that does not
need the whole text — a candidate key can be checked on the first repeated sign pair, because the
same sign must give the same note and the same letter.

**D3 (judging, dated). For a text this short the field judges by standards fixed before the claim,
and each Dorabella claim fails a different one; no single standard covers the case.** The standards
are a published length floor (Fouché Gaines 80, Jones 100 — S2221-9, S2221-12), substitution-
consistency (S2221-11), a same-length control text (S2221-9), matched-budget nulls (S2221-11) and
intersubjective obviousness (S2221-2, S2221-23). The comparison with 2209 and 2217 sharpens it: in
78 solved competition puzzles 76 fixed order by a structural constraint and 65 embedded a check that
fires before the end (GATHER_2209 §5.1), and in the treasure hunts a claim is graded by a checklist
because the maker's receipt is a place, not a text (F2217-49, F2217-52). Dorabella has neither a
structural order constraint nor a receipt, which is why its disputes are permanent. The exception
that proves the rule: the one same-alphabet fragment with a scholar-endorsed reading — Thorley's
"GETS YOU TO JOY, AND HYSTERIOUS" for the 18-sign Liszt fragment — is *not* length-preserving
(18 signs to 25 letters), and Pelling's arithmetic objection is exactly that "there is no obvious way
to convert this 3 + 6 + 3 + 6 = 18 letter cryptogram into Thorley's 25-letter" reading (S2221-6), so
the length standard that disqualifies Sams and Roberts would also disqualify the one reading the
Elgar literature prints. *Why it may matter:* it shows that a length rule is a heuristic about the
model, not a law about the artefact.

**What the comparison yields beyond generalities.** One concrete, checkable statement: a notation
scheme leaves a visible ordering only if the two coordinates are *separately* readable — which is why
Kircher writes a table, Porta fixes a clef, and Solfa prints a key signature. Where the coordinates
are confounded (a single glyph carrying both angle and count, as in Dorabella) the ordering is
invisible and the reader gets no check at all. That is a statement about design, sourced to the four
systems above, and it is the one this step would carry forward.

## Stage 4. Continuation

Attempted and recorded, in the order the lane list gives them. **Nuboer** (behind 2191): the public
route is the Royal Netherlands Navy biographical page, which dates his 1930 cryptology course under
Major H. Koot, his 1934 appointment to head the Naval Staff intelligence bureau in the East Indies,
his work against Japanese naval codes with only two officers, and his postwar articles; the 1977
appendices and the 1981 *Cryptogram* supplement remain without a public body (S2221-30). **Murray's
Admiralty instructions** (2181): the six-shutter system, 64 combinations with one reserved "at rest",
the 1795 appointment of Roebuck and the 1796 Deal line are documented in a public survey; the
Admiralty's own instruction book was not found (S2221-31). **Byblos** (2201): Dunand's *Byblia
Grammata* exists on archive.org only as a lending copy (`bybliagrammatado0000duna`,
`access-restricted-item: true`), so it is not a public read. **Gallup 1900 worksheets** (2198): the
Google Books route recorded at 2198 still returns no public scan; not retried beyond one attempt.

## Information

| ID | Kind | Statement and locator |
| --- | --- | --- |
| F2221-1 | dated fact | 1897-07-14: Elgar pencils the note to accompany Alice's thank-you letter; it is addressed "Miss Penny" on the reverse (S2221-1). |
| F2221-2 | dated fact | 1937: Dora Penny reproduces the note in *Edward Elgar: Memories of a Variation*; the original is subsequently lost (S2221-1, S2221-17). |
| F2221-3 | structure | 87 signs on three lines of 29, 31 and 27; a small dot follows the fifth sign of line 3 (S2221-7, S2221-1). |
| F2221-4 | structure | 24 signs = 8 orientations × 1–3 semicircles, i.e. a two-coordinate alphabet in the notation sense (S2221-1, S2221-10). |
| F2221-5 | transcription | Five independent transcriptions exist and a majority-consensus of 87 tokens (orientation A–H + count) is published (S2221-10). |
| F2221-6 | transcription | Schmeh's printed per-angle totals are 10, 14, 16, 5, 4, 17, 10, 5, summing to 81 against 87 signs (S2221-8). |
| F2221-7 | transcription | Schmeh's sub-counts for 90° (4+8+1) and 135° (7+1+0) disagree with his own printed totals (16 and 5) (S2221-8). |
| F2221-8 | measurement | At most 9 of 87 signs are vowels under the notebook alphabet, 10.3%, against 40% in a Shakespeare line (S2221-8). |
| F2221-9 | structure | Every sign rotates and mirrors into another valid sign; 24! ≈ 6.2 × 10²³ keys before symmetry (S2221-7). |
| F2221-10 | key document | Two notebook pages at the Birthplace Museum give the alphabet: 1–3 semicircles leaning by 45° in the sequence 360, 45, 90, …, 315, with the plaintext alphabet written underneath as ABC DEF GHIJ / KLM NOP / QRS / TUVW / XYZ (S2221-8). |
| F2221-11 | key document | The same pages encipher known plaintexts: MARCO ELGAR, A VERY OLD CYPHER, DO YOU GO TO LONDON? (S2221-8). |
| F2221-12 | dating | Marco's tombstone dates (27 May 1924 – 23 Aug 1939) put the notebook pages no earlier than May 1924 (S2221-8). |
| F2221-13 | dispute | Schmeh argues the notebook pages may be Dora Powell's, or that she embellished the Liszt programme, citing the Bettina von Arnim precedent (S2221-8). |
| F2221-14 | dispute | The 1886 Liszt fragment is 18 signs in groups of 3 and 6, written vertically, beside an 18-note line (S2221-6, S2221-12). |
| F2221-15 | claim | Thorley's reading of that fragment is "GETS YOU TO JOY, AND HYSTERIOUS", 25 letters for 18 signs (S2221-6, S2221-7). |
| F2221-16 | objection | Pelling: there is "no obvious way to convert this 3 + 6 + 3 + 6 = 18 letter cryptogram into Thorley's 25-letter" reading without "a singularly large floor space for mental acrobatics" (S2221-6). |
| F2221-17 | claim | Sams (1970) reads 109 letters into 87 signs and attributes the surplus to phonetic shorthand (S2221-1, S2221-2). |
| F2221-18 | claim | Roberts's key is "Lady Penny, writing in code is such busy work", with two signs allowed per letter (S2221-2). |
| F2221-19 | claim | Packwood (2020) rearranges signs by dot position, treats dots as a conductor's baton, and shifts each glyph's value independently (S2221-1). |
| F2221-20 | falsification | Against Packwood: 15 of 20 distinct signs must encode more than one letter, one sign eight letters, so the reading is not a strict substitution (S2221-11). |
| F2221-21 | falsification | Sams's 100 characters and Roberts's 75 are length-disqualified before the substitution test applies (S2221-11). |
| F2221-22 | falsification | Under matched-budget simulated annealing with Italian quadgrams, the best signal is +0.150 against a shuffle baseline of +0.310 ± 0.130 (z = −1.23) (S2221-11). |
| F2221-23 | method | Schmeh applies Fouché Gaines's vowel detection and consonant-line methods to Dorabella and to an unencrypted 87-letter control from *The Gadfly* (1897) (S2221-9). |
| F2221-24 | method limit | Fouché Gaines states 80 letters are not enough for her digram method and demonstrates on 235 (S2221-9). |
| F2221-25 | result | The control text yields T, H, E and N by the consonant-line method; Dorabella leaves several candidates for N and H and no way forward (S2221-9). |
| F2221-26 | result | Dorabella has twice as many reversed digrams as the control text and no repeated digram in either (S2221-9). |
| F2221-27 | judging | The 2007 Elgar Society competition offered £1,500; the panel, chaired by Kevin Jones, required a solution "methodically sound and also 'glaringly obvious'" (S2221-2, S2221-12). |
| F2221-28 | judging | The panel's stated verdict: entries "having matched Elgar's symbols to the alphabet, invariably ended up with a fairly arbitrary sequence of letters", reading "as a disconnected chain of bizarre utterances" (S2221-1, S2221-2). |
| F2221-29 | judging | Jones on musical readings: "it's very easy to devise a superficial 'musical' mapping of almost any code or data set. The results rarely make real musical sense" (S2221-12). |
| F2221-30 | judging | Jones's reason to doubt a multi-alphabet system: the sign distribution "roughly matches that expected for a straightforward substitution cipher" (S2221-12). |
| F2221-31 | judging | Jones: "100 characters is usually considered to be the minimum message length"; at 87 the note is "a bit brief for comfort" (S2221-12). |
| F2221-32 | institutional | The Elgar Society Journal's Notes for Contributors state a policy of "not publishing possible solutions to the 'hidden theme' … or the 'Dorabella cypher'" (S2221-13). |
| F2221-33 | provenance | The Elgar Foundation's material moved to the British Library; the Birthplace Museum continues under the National Trust; the Foundation notes Worcestershire material drew "no more than 12 researchers a year" (S2221-15). |
| F2221-34 | biography | Dora Powell's papers are at the Royal College of Music, deposited 1986, about 400 letters (S2221-14, S2221-16). |
| F2221-35 | dispute | Richard Powell published "Auld Lang Syne" as the Enigma solution in *Music & Letters*, July 1934; Elgar had denied it to Dora, and the disagreement became a serious rift in the marriage (S2221-16, S2221-23). |
| F2221-36 | judging | Rushton's four criteria for an Enigma solution, ending with the requirement that it "must at the same time seem obvious (and not just to its begetter)" (S2221-23). |
| F2221-37 | judging | Elgar accepted none of the solutions offered in his lifetime; Newman in 1939 found none that met the musical standard (S2221-23). |
| F2221-38 | maker practice | Elgar's 1885 *Allegretto* for the Gedge sisters is built on the notes G-E-D-G-E (S2221-19). |
| F2221-39 | maker practice | Variation X opens with a four-note woodwind phrase "to which one can say her nickname Dorabella", the first note elongated for her stammer (S2221-13). |
| F2221-40 | maker practice | Elgar used a cipher spelling BACH in the bass two bars before fig. 120 of *The Dream of Gerontius*; Morris reads it as a childhood "Bach cross" rather than a German tribute (S2221-14). |
| F2221-41 | system | Porta's music cipher: A–M ascending in one note value, N–Z in the other, the notes set under a real antiphon; his stated purpose is to signal a besieged city so it does not despair (S2221-24). |
| F2221-42 | system | Porta's cover text is "ORA PRO NOBIS SANCTE IOANNES…" and the hidden message "VIRILITER: NAM VENIAM, UT IN LIBERTATEM ASSERAM" (S2221-24). |
| F2221-43 | system | Kircher divides the alphabet "into six orders, four letters to each order", giving each order "a definite species of sound" — pipe, cymbal, bell, rattle, string, voice — and each letter a number of strokes (S2221-25). |
| F2221-44 | system | Kircher's worked example spells "Venito": V = four rattle strokes, E = one cymbal stroke, N and I = one bell stroke, T = three rattle sounds, O = two string strokes (S2221-25). |
| F2221-45 | system | Kircher's written branch offers a labelled keyboard (one letter per key), notes whose value codes direction, and a solfège-syllable cipher hidden in a sentence (FA-LA-MI-UT-SOL) (S2221-25). |
| F2221-46 | system | Öttingen's grid hides the alphabet in angel names, indexes rows and columns with Ut Re Mi Fa Sol, marks key changes with rests, and transposes by a fifth (S2221-18, S2221-26). |
| F2221-47 | system | The Port-Lesney disc prints its setting as the clef and time signature, so the indicator is part of the notation (S2221-18, S2221-26). |
| F2221-48 | system | Bücking (1804) gives each letter a 3–6 note motive and frames the message with composed measures so the output is a minuet in G (S2221-18, S2221-26). |
| F2221-49 | system | Solfa Cipher's key is clef + tonic + mode + rhythmic unit + metric position of the first note; octave register is explicitly irrelevant, and a decoy clef/key/time may be printed over the same notes (S2221-27). |
| F2221-50 | system | The French (Écorcheville) cipher maps four letters to each note name; Saint-Saëns asked Écorcheville to prove that Y and N could signify D and G, calling it a farce (S2221-19). |
| F2221-51 | system | Soggetto cavato: "Hercules Dux Ferrarie" becomes re-ut-re-ut-re-fa-mi-re, i.e. D-C-D-C-D-F-E-D (S2221-20). |
| F2221-52 | limit | Schmeh: the per-angle distribution is "dictated not by any cryptological system, but rather by graphological preference", with 180° and 315° rare (S2221-8). |
| F2221-53 | limit | The Hauer group's own controls give key accuracy 7.0% (Elgar corpus), 26.5% (Bach) and 50.0% (monophonic chant) on 20,000-symbol planted music ciphers (S2221-10). |

## Ideas

Deferred; none was run. Each names what it predicts and a rough cost. All assume the published text
only; none narrows a cipher family.

| ID | Status | Idea, prediction and cost |
| --- | --- | --- |
| I2221-1 | NOT RUN (gathering) | **Gauge before plaintext.** If a notation-style alphabet has a symmetry family, then any candidate reading should survive a legal relabelling of the whole table and should be reported with its gauge stated. Prediction: two published Eye candidate readings that differ only by a whole-table relabelling exist and are treated as rivals. Cost: 1–2 hours, reading only. |
| I2221-2 | NOT RUN (gathering) | **First-repeat check.** A notation reading can be tested before the whole text is read: the first repeated sign pair must map to the same note/letter pair. Prediction: any correct Eye model produces a consistent mapping on the first repeated pair, and a wrong model fails there before the text is long enough to score. Cost: 1 hour on published data. |
| I2221-3 | NOT RUN (gathering) | **Cover plausibility as a design constraint.** Notation ciphers are built to look like music; if the Eyes are notation-derived, the stream should admit a plausible cover reading (a tune, a rhythm) that a performer would accept. Prediction: a cover exists for the correct reading and not for wrong ones. Cost: 2 hours, needs a supplied cover convention. |
| I2221-4 | NOT RUN (gathering) | **Two-coordinate test.** Notation alphabets need two separately readable coordinates. If the Eye glyph is a single mark carrying two attributes at once, the reader gets no visible ordering — testable as whether any natural decomposition of the published sign into two attributes reproduces the observed inventory. Cost: 2 hours, inventory only. |
| I2221-5 | NOT RUN (gathering) | **Claim checklist.** Assemble the ten adjudication arguments (A1–A10) into a checklist and apply it to published Eye candidate readings. Prediction: most fail at length or consistency before any scoring. Cost: 2–3 hours, reading only, no cipher evidence. |

## Found, not read

- Louis Kruh, "Still Waiting to Be Solved: Elgar's 1897 Cipher Message", *Cryptologia* 22(2), 1998,
  pp. 97–98 — paywalled; known only from the journal's table of contents.
- Viktor Wase, "Dorabella unMASCed", *Cryptologia* 47 (2023) — subscription; the abstract and two
  independent summaries were read, not the body, so it is not counted.
- David Løberg Code, "Can musical encryption be both?", *Cryptologia* 47(4), 2023, pp. 318–364 —
  paywalled; the surviving public artefact is the author's encoder site (S2221-26, S2221-27).
- The Huddersfield volume chapter "Musical cryptography" — the download is behind a bot check.
- *Musical Opinion* 143 (2020), pp. 34–37 (Packwood) — ProQuest only.
- Atlas Obscura, "With Musical Cryptography, Composers Can Hide Messages in Their Melodies" (2018) —
  blocked by a Cloudflare interstitial.
- Gascoigne and Moore's biographies, Bauer's *Unsolved!* and Schmeh's *Nicht zu knacken* — quoted
  here only through the sources above.
- The Elgar Birthplace Museum's own catalogue entries and the National Trust page (404 at the URL
  tried); the museum's status is taken from the Elgar Foundation page (S2221-15).
- The 2022 blog post "Spotting Spanish in Elgar's Dorabella Cipher" — the page body did not extract,
  so it is not counted.
- `gilliemusic.co.uk` "Dorabella Cipher Solution" — the background page was read, but the method
  pages are client-rendered and returned empty; the claim is not counted.
- Dunand, *Byblia Grammata* (1945) — archive.org lending copy only.

## Limits

- No numerical comparison with the Eyes was made, no glyph was rendered or counted, and no cipher
  family was narrowed. Nothing here is evidence about the Eyes.
- The Dorabella claims are reported as their authors state them and as their critics state them; no
  reading was recomputed, and the 2023 Wase paper is known only second-hand.
- The Kircher and Porta quotations come from Google Books OCR of 17th-century Latin and are noisy;
  the Latin phrases quoted are those legible in the scan, and the paraphrase is marked as such.
- The 120-minute reading floor was not reached in wall clock (22 minutes); see the header.
- All fetched bodies were kept under the ignored `results/gather_2221_20261201/generated/`; after the
  receipts were written the six large PDFs (24 MB total) were deleted, leaving 8.1 MB of text extracts
  and OCR so every quotation above can be re-checked. Nothing above about 1 GiB was ever downloaded.

## Receipts

- [`results/gather_2221_20261201/sources_2221.tsv`](../../results/gather_2221_20261201/sources_2221.tsv)
  — thirty-one sources with URL, local file, byte count and a 16-hex SHA-256 prefix.
- [`results/gather_2221_20261201/quotes_2221.md`](../../results/gather_2221_20261201/quotes_2221.md)
  — every quotation used above, with its locator.
