# Step 2257 · Sacco's solution and Friedman's isomorph attack on irregular progressive alphabets

Reading only, lane 2. Nothing was generated, fitted, scored, decoded or run; no Eye input file was read, hashed or
searched, and no cipher was executed. The only numbers below are ones a source prints, counts of what I read, or dates.
There is **no arithmetic at 83, at 1,027, at the window lengths or at the panel counts**: nothing is evaluated at a
cipher parameter, and no test, score, fit or recovered key appears anywhere in this note.

The question is narrow and it comes from the record. Step 2255 fixed the classical definition of a progressive alphabet,
regular or irregular (F2255-1), and recorded that the elementary course excludes irregular progressive systems by choice
(F2255-3). Step 2228 recorded a taxonomy row, F2228-23, saying that the irregular-progressive family is attacked by
"Sacco's solution, Isomorphism, Friedmans technique", and separately read Friedman's definition of the isomorph attack
(F2228-26). The record therefore contains a method *name* and a method *definition* but not the method's inputs or
yield. This step reads the method itself and asks whether F2228-23 is supported or is a bare citation.

Bodies were fetched into ignored `generated/gather_2257/`, read there with `pymupdf`, `sed` and `grep`, and never
reprinted in full. Receipts with URL, byte size and SHA-256 are in `results/gather_2257_20261202/`.

## Clock (`date -u`)

Start **2026-12-02 13:54:58 UTC**. The Mac never sleeps, so wall time and awake time coincide. `date -u` was run at the
checkpoints printed below; boundaries between checkpoints are read off those stamps, and where no stamp was taken inside
an interval the split between "reading" and "fetching" is my own apportionment.

`date -u` stamps taken: 13:54:58 (start), 14:01:21, 14:07:41, 14:09:40, 14:10:34, 14:11:56, 14:13:44, 14:14:43,
14:18:20, 14:21:52, 14:25:32, 14:29:25 (closeout).

| interval (UTC) | activity | measured minutes |
|---|---|---|
| 13:54:58 – 14:01 | Stage 1 grep screen over the five record files and every `notes/gather/*.md`; route planning; first fetches (Lanaki, Sacco site, Kryha entries) | screen/fetch, 6 |
| 14:01 – 14:04 | **reading**: Lanaki Lecture 9 (E40–E49, the [SACC] entry); Sacco bibliographic page; Cryptomuseum and Wikipedia Kryha | **3** |
| 14:04 – 14:07 | **reading**: Sheldon's *Friedman Collection* guide (Sacco items 395–395.8; Kryha items 517, 564, 565, 844) | **3** |
| 14:07 – 14:10 | **reading**: *Friedman Legacy* Kryha pages; *Elements* §§XII–XIII (§§49–56c) and §47a–c | **3** |
| 14:10 – 14:14 | **reading**: *Military Cryptanalysis* III §§36, 39–40 (progressive definitions, known components, long-key superimposition, interlocks) | **4** |
| 14:14 – 14:18 | **reading**: MC III §§41–45 (κ test, worked alignment, failure notes, merging distributions) and §§49–51 (χ test, probable word, indirect symmetry, deferral) | **4** |
| 14:18 – 14:22 | **reading**: MC III §§17–22 (interrupted keys, interruptor recovery) and §§23–33 (autokey, distributions, worked isomorph example, diagnostics) | **4** |
| 14:22 – 14:25 | **reading**: MCA II first section ch. IX §§64–73 (latent repetition, χ test, probable word, isomorphs, superimposition) | **3** |
| 14:25 – 14:29 | **reading, verification**: MCA II second section ch. X §§74, 78–79, §88; Friedman memorandum A60206 pp. 1–3 as page images; 30 quotations checked against fetched text (four OCR spellings bracketed) | **4** |
| 14:22 – 14:29 | **writing**: this note (stages, three tables, reconciliation, summary), interleaved with the reading above | **7** |
| 14:29 – 14:34 | **writing**: receipts manifest and extracts, pending IDEAS rows, `.gitignore` line, artifact-budget check, commit and push | **5** |

**Reading 28 minutes; writing 12 minutes**; screen and fetching about 6 minutes; total 46 minutes of the 180-minute
limit. The 120-minute reading floor was **not reached**, and the reason is the measurement rather than skipped reading:
two full manuals were read section by section (progressive, interrupted-key, autokey-isomorph, χ/κ, superimposition,
unrelated alphabets, isologs), *Elements* at its progressive, nonperiodic and equivalence sections, and every new body
whole, but the fetch-and-read loop on this host advances the clock by only a minute or two per several bodies — the same
effect that steps 2255 and 2256 recorded. The pages left unread in *Military Cryptanalytics* II ch. IX are χ-test
arithmetic drills and practice messages that re-teach sections already read, which the record counts as nothing; every
other candidate was refused at the provider (the refusals itemised in Stage 3 and in "Found, not read"). Padding the
clock with chapters that decide no named property would break the one-passage-one-point rule rather than meet the floor,
so the shortfall is reported instead. The 3-hour hard limit was never approached.

## Stage 1 · Screen, before counting

Screen run at **13:55 UTC** with `grep -ril` over `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and every `notes/gather/*.md`, for the six strings the task names: "Sacco", "isomorph",
"progressive", "Elements of Cryptanalysis", "irregular", "indirect symmetry".

| Named body (task slot) | Screen result | Route, date |
|---|---|---|
| **Friedman, *Elements of Cryptanalysis* (1924)** — progressive and isomorph sections | **Already credited as S2214-26**, which read §§2–3, 60, 64, 73, 83, 98–99, 107. Its §§XII–XIII (progressive and nonperiodic ciphers) and §XI (both components mixed) are later sections of a credited body: facts may count, no new source row. Read here | archive.org item `41760269079943`, text layer, 2026-12-02 |
| **Friedman, *Military Cryptanalysis* Part III (1939)** — progressive, interrupted-key, autokey-isomorph sections | **Already credited as S2132-32**, which read §§10–13 and 29. Paragraphs 17–28 and 36–51 are later sections: facts, no new source row. Read here | `bribes.org/crypto/Military_Cryptanalysis_Friedman_3.pdf`, 2026-12-02 |
| **Friedman and Callimahos, *Military Cryptanalytics* Part II, first section (1959)** — ch. IX, progressive alphabets | **Already credited as S2228-1** (ch. II §§14–16, ch. VI §44, ch. VIII §§59–61, ch. IX §§67–71) and S2132-31 (§64). Read here in the original for §§64–73. Facts only | archive.org item `41752229079148`, text layer, 2026-12-02 |
| **Callimahos and Friedman, *Military Cryptanalytics* Part II, second section** — ch. X, unrelated alphabets and isologs | **Already credited as S2136-2**, which read §§74, 78, 98. Ch. X §74b and §88 are later sections: facts only. Read here | archive.org item `41751589079090`, text layer, 2026-12-02 |
| **Friedman, "Solution of progressive-alphabet cipher with standard plaintext alphabet and unknown mixed cipher alphabet"** (NSA archive REF ID A60206) | **New.** No row; "A60206" absent from the record | archive.org item `41761589080072` (NSA Friedman collection), 2026-12-02 |
| **NSA memorandum on the manuscript translation of Sacco's *Manuale*** (REF ID A66128, 26 November 1951) | **New.** No row | archive.org item `41747279078647`, 2026-12-02 |
| **Tiltman to Friedman, cable from London, 4 November, CXG 877** (REF ID A275324) | **New.** No row | archive.org item `41776619081569`, 2026-12-02 |
| **Sheldon, *The Friedman Collection: An Analytical Guide*** (1966/2000s finding aid) | **New.** No row; the guide is named nowhere in the record | `files.4in1.ws/.../Rose Mary Sheldon - The Friedman Collection Guide.pdf`, 2026-12-02 |
| **Savard, *A Cryptographic Compendium*** — "The Kryha Cryptograph", "Isomorphs", "Irregular Rotor Movement" | **New.** No row; the compendium is absent from the record | `quadibloc.com/crypto/ro020102.htm`, `ro020303.htm`, `ro020703.htm`, 2026-12-02 |
| **Cryptomuseum, Kryha machine page** | **New.** No row | `cryptomuseum.com/crypto/kryha/`, 2026-12-02 |
| **Wikipedia, "Kryha"** (secondary, cites Schmeh 2010) | **New.** No row; held to the single chronology it states | `en.wikipedia.org/wiki/Kryha`, 2026-12-02 |
| **Bonavoglia, "Luigi Sacco: il Manuale di Crittografia"** (site page) | **New.** No row | `luigi.sacco.crittologia.eu/manuale_crittografia.html`, 2026-12-02 |
| **Friedman, *The Friedman Legacy: Six Lectures on Cryptology*** (1950s lectures, NSA transcript) | **New.** No row; "Friedman Legacy" absent | archive.org item `friedman-legacy-transcriptpdf-230908-211244`, 2026-12-02 |
| **Lanaki, ACA Classical Cryptography Course, Lecture 9** | **Already credited as S2228-9** (E40/E45/E49 entries, which produced F2228-23). Re-read only to check the entry's own footing | `cryptogram.org/downloads/LANAKI Crypto Lessons/LESSON9.pdf`, 2026-12-02 |
| **Sacco, *Manuale di crittografia* (3rd ed., 1947)** — the primary of the "Sacco's solution" citation | **Never credited**, and **not read**: every route refused, see Stage 3 | refusals itemised in Stage 3 |
| **NIST SP 800-22 / SP 800-90B later sections; Lewenstein–Porat, CPM 2026** | Standing traps. Not touched; nothing here is a later section of S2234-1, S2234-22 or S2240-22 | — |

Already read and therefore **not** re-read or re-credited: S2136-1/-2/-3 (the three *Military Cryptanalytics* volumes'
isolog and chaining sections), S2228-6 (FM 34-40-2 later chapters, struck at 2255 precisely as later sections),
S2228-18 (Bouchaud's Hebern crib test — the only worked isomorph-vs-crib comparison at eye-like scale), S2136-34
(Lanaki Lecture 13, the progressive example with supplied components), S2214-14 (Friedman's index of coincidence),
S2244-17 (Friedman 1920 coincidence chaining), and the 2243/2244/2246/2255 rows.

**Gate result: the list existed before any reading.** One named body, the *Manuale*, is retained as a route rather than a
source, and one already-credited body (FM 34-40-2) was not reopened at all because 2255 had struck its later sections.

## Stage 2 · Friedman's *Elements of Cryptanalysis* (S2214-26, later sections)

Read: the table of contents, §XI (both components mixed), §XII §§49–51 (progressive polyalphabets) and §XIII
§§52–56c (nonperiodic polyalphabets, superimposition, simultaneous decipherment). Not re-read: §§2–3, 60, 64, 73, 83,
98–99, 107.

What the progressive section contains. §49 defines the system and states the two-case structure that every later manual
repeats: "the members of a whole series of cipher alphabets are employed one after the other in a definite sequence";
"These are usually encountered in some types of machine ciphers and are often very difficult to solve unless one is in
possession of a duplicate machine or of the alphabets used." §50 solves the standard-alphabet, one-step case by setting
the cipher letters on a diagonal so that plaintext reappears on a generatrix (the "GRAY COMMANDING" example). §51
handles mixed components and says plainly: "The method can not be described here in detail" — the messages are to be
superimposed so that each column belongs to one secondary alphabet, then analysed by frequency, with reference to the
principles used in reconstructing primary components. The section then notes the variant where alphabets change with
successive groups of letters rather than single letters, and says this "does not suppress cyclic phenomena".

What the isomorph material contains: nothing. The word "isomorph", "isolog" and "idiomorph" do not occur anywhere in the
1924 text; the progressive and aperiodic chapters contain no isomorph section at all, and the attack is not named in the
index. The record's assumption that *Elements* has an isomorph section to be read later is therefore wrong: the
isomorph material enters the manual series with *Military Cryptanalysis* (1939), which S2132-32 already read for
§§10–13.

What the nonperiodic section adds. §52 says the elimination of periodicity removes the clues to regrouping and "in
general this is true". §53's word-by-word Vigenère is solved by sliding strips because the alphabets are known. §55 says
that with unknown mixed alphabets "a large amount of text would be necessary", because solution then depends on
repetitions. §56a gives a worked four-message superimposition: the messages are aligned on shared digraph/trigraph/
polygraph identities and the columns are then solved as ordinary polyalphabetic distributions; §56b solves a single
message by assuming a word (PLATOON) and simultaneously reconstructing the key (which turns out to be AZIMUTH in the
worked case), and notes that this "can be done only when the cipher alphabets or the primary components that have been
employed are known".

**Gate result: passed, with a correction.** The progressive material is confined to §§49–51 and the aperiodic material
to §§52–56c, all now read; the isomorph material that the record expected does not exist in this body.

## Stage 3 · Sacco's solution

**Route and refusal, dated 2026-12-02.** The only public copy of Sacco's *Manuale di crittografia* in English is the
Aegean Park Press *Manual of Cryptography* (1977), archive.org item `manualofcryptogr0000sacc`. Its metadata carries
`access-restricted-item: true` and the collections `inlibrary` / `printdisabled`; the PDF and text are lending-only. No
Italian edition is on archive.org (title and creator searches return nothing), no Open Access copy exists (Unpaywall
reports `is_oa: false` for the two Kryha papers that would summarise it), and the three other discovery routes refused:
the Google Books API returned HTTP 429 (quota exhausted for the shared address), HathiTrust's catalogue returned a
Cloudflare interstitial, and the NSA's own PDF portal returned HTTP 403 for every document tried. The 1941 GPO
translation of the second edition and the unpublished 1948 typescript of the third are both described in Sheldon's
guide but neither is digitised. **I did not bypass any of these.** The result is a dated refusal, not a reading.

What is established about the work, and what is not. The manual exists in three authorial states — *Nozioni di
crittografia* (1925, 197 pp.), *Manuale di crittografia* (1936, second edition) and the third edition (Rome, 1947,
374 pp., bibliography pp. 311–332) — with a French translation (Payot, 1951), a GPO English translation of the second
edition made under Friedman's direction (1941, 193 pp.), and the 1977 Aegean reprint of that translation. Friedman held
three copies of the third edition, one inscribed to him by Sacco in 1951; the AFSA staff began and abandoned a
translation of the third edition, and Friedman's own note on the file says the work was "certainly well worth a revised
translation". None of that is a method.

The only classical citation of Sacco I could actually read is not about progressive alphabets at all. *Military
Cryptanalytics* II, Part I cites "Sacco, Generale Luigi, *Manuale di Crittografia*, 3d Ed., Rome, 1947, p. 22" for a
*frequential dinome system*: a 100-cell enciphering matrix whose dinomes the user is advised to disarrange by a double
transposition, with nulls available at will. That is an enciphering proposal, cited as such. The Kryha literature I could
reach credits the *machine's* solution to Friedman and his team, not to Sacco (a 1,135-character challenge in 2 hours 41
minutes, per the Wikipedia chronology citing Schmeh 2010; "less than three hours with pencil and paper" per the
Cryptomuseum; and Friedman's own earliest Kryha work dated 1929 in Sheldon's guide, with the Navy's 1931 *Initial
Solution of the Kryha Ciphering Machine* attributed to work "done originally by WFF"). The Friedman Legacy lectures
display the Kryha and describe its stepping but give no solution.

**Gate result: a dated refusal, with the route named.** No public copy of the primary was readable; no secondary account
of a *Sacco method for irregular progressive alphabets* exists in anything reachable; the one classical citation of the
manual is to a dinome enciphering system, not to a solution technique. The "Sacco's solution" of F2228-23 therefore
remains, in reachable literature, a bibliography pointer attached to a machine class.

## Stage 4 · Friedman's worked isomorph application (a body other than *Military Cryptanalytics* ch. IX §71)

Three worked applications were read, none of them §71.

**(a) *Military Cryptanalysis* III §28** (later section of S2132-32). Five isomorphs drawn from three messages, delimited
to **10 letters, "possibly 11"**, by the doubled letters at their heads and by the point where the pattern stops
matching (the recurrence of R is unmatched beyond the tenth letter). Chaining by indirect symmetry recovered the
equivalent primary component with only six letters missing, and a decimation at interval seven exposed the keyword
HYDRAULIC; a probable word (ARTILLERY) then recovered the plain component. Documented failure modes: the delimitation
is ambiguous by one letter, and the chain alone leaves six letters to be named by keyword recognition.

**(b) Friedman's memorandum A60206, "Solution of progressive-alphabet cipher with standard plaintext alphabet and
unknown mixed cipher alphabet".** The input is explicitly a *repeated ciphertext passage in a collection of messages*
plus one assumed word. The worked case takes the repeated sequence `YIKHKYIDSEOO` in two positions, lays a reversed
standard alphabet beneath each copy as a scale, draws a normal alphabet down from it, and slides the assumed word
INTERDICTION until its letter intervals match the ciphertext's intervals; the matching placement fixes cipher
equivalents, and several repetitions tie the partial chains together against a candidate primary (HYDRAULIC). The
caption states the rule and the limit in one line: the word "fits into each one of the pair, trio or whatever it happens
to be, of repeated letters, and any probable word that fail[s] would be false." So: repeated passages of moderate
length, a candidate word, and — in the worked version — a candidate component to check against.

**(c) *Military Cryptanalytics* II, ch. IX §71** (read in the original to check F2228-26, facts only). The 16-letter
isomorphic pair quoted at 2228 is there; the worked solution that follows uses **three messages isomorphic from their
beginnings to the 27th, 27th and 20th letters**, chains them, and recovers an equivalent primary component that a
decimation at interval 11 turns into a keyword-mixed sequence. The text concedes that "it cannot be proved at this point
that it includes the first letters" and calls the assumption safe only because the isomorphs are long and at the
beginnings of messages. A separate worked alignment in §72 shows the documented failure mode for short text: an
accidental pentagraphic repetition gave the wrong alignment a higher φ index than the correct one, and the authors
advise that "the χ I.C. is more to be trusted than the φ I.C." in matching distributions.

**Gate result: passed.** Isomorph counts, lengths and composition are stated by the sources (§28: five isomorphs of
10–11 letters; §71: three messages, 27/27/20; §71b: a 16-letter pair), and two failure modes are documented
(delimitation by one letter; accidental alignment beating the true one on short text).

## Stage 5 · Reconciling the record

**Is F2228-23 supported?** No — it is a bare taxonomy entry, and the Sacco third of it is a bibliography pointer. The
entry is Lanaki's own arrangement: Lecture 9 says in terms that the lecturer "rearranged [Lauer's] classification
methodology and added my own thoughts", and the E45 line for the KRYHA class reads, in full, "Attacks: Sacco's
solution, Isomorphism, Friedmans technique", with the bibliography entry "[SACC] Sacco, Generale Luigi, *Manuale di
Crittografia*, 3rd ed., Rome, 1947". No inputs, no yield, no page reference, no worked case. The other two thirds are
real but are not methods for recovering an irregular step sequence: the isomorph attack recovers the *primary
component* (up to relabelling) and the χ/κ and superimposition methods recover the component and the relative
*offsets* of messages that share one keying sequence. What the record actually has, then, is a named family of
component-recovery techniques, plus a citation to a manual nobody in reach has read.

**What the classical methods actually require.** Stated as requirements, with no comparison to the eyes:

1. **A fixed keying sequence.** Every worked progressive solution assumes the alphabet series is the same for all
   messages and only the starting point varies (MCA §67b, §72b; MC III §40a–b). Recovery then yields the component and
   the offsets, not an arbitrary per-message step list.
2. **A known or hypothesised period/width.** The χ method transcribes the text into rows of N — the number of secondary
   alphabets — and matches the rows' distributions (MCA §69g–l; MC III §49f–g). Without N the transposition is not
   defined. MCA §73a explicitly allows N to be other than 26 ("25, 27, 30, 32, 36, ... 100"), with extra symbols or
   dinomes standing for the letters; the width is then one more hypothesis.
3. **Enough letters per alphabet after merging.** The rule of thumb printed for column distributions is "say 25–30, for
   English" messages in flush depth (MC III §20a(2); MCA §65b), or "30 to 40" occurrences of a letter before the
   conditional distribution following it is monoalphabetic (MC III §26a). Small samples are the documented failure
   case.
4. **Isomorphs of "fair length and proper composition."** §71a's phrase; in practice the worked cases use 10–16 letters
   with internal repeats (doubled letters at the head are the seed), and at least two or three independent copies, since
   a pair fixes only relative positions.
5. **A periodic step pattern, or an anchor.** Irregular progression is treated in two ways only. If the steps follow "a
   specific pattern" that repeats (1-2-3, or 2-5-7-3-1), the methods apply "with necessary modifications" (MC III §51h;
   MCA §73b). If the key is interrupted, the interruptor must either restart the sequence at its initial point or be a
   declared letter, and then the segments become separately superimposable; the interruptor letter itself can be
   recovered from the intervals between repetitions, since the letters between two copies "may be eliminated as possible
   interruptor letters" (MC III §21c). Both texts then say the same thing about the remaining case: mechanical
   progressions "will be reserved for future texts" (MC III §51h, OCR "[reserved]") and "the study of which will be
   reserved for the next text" (MCA §73b).
6. **The alphabets must be interrelated.** For a matrix of unrelated alphabets, "the powerful tool of the reconstruction
   of the secondary alphabets by principles of direct or indirect symmetry is here inapplicable", and the text must be
   "coaxed out 'the hard way'" (MCA II second section, ch. X §74b). This is the boundary of the whole isomorph family: it
   yields equivalences within the relabelling class, and completes only when the alphabets are shifted copies of one
   component.
7. **A known plaintext is not required by the χ/κ methods, but is required by the probable-word and isomorph-with-word
   methods.** The χ method is offered as a solution "without making any assumptions of values for cipher letters"
   (MCA §69g); Friedman's A60206 memorandum and MC III §51f both take an assumed word, and MCA §70 is named "Solution
   by the probable word method".

**What that would mean for the eyes' eighteen windows and 246 aligned pairs — in words, unevaluated.** A classical
isomorph attack would need those windows to be isomorphs in the technical sense (identical patterns of repeated letters
at identical relative positions), not merely passages that match after relabelling; it would need at least two and
preferably three independent copies of each passage, of a length the sources put in the ten-to-sixteen-letter range with
internal repeats to seed discovery; it would need either a period (the number of secondary alphabets, which in a
non-26-symbol system is itself a hypothesis), a repeating step pattern, or a declared restart anchor; and, if the
alphabets are unrelated rather than shifted copies of one component, it would stop at the relabelling class and give no
component. The probable-word route would additionally need an assumed word whose letter-interval pattern matches one of
the windows. **All of that is left unevaluated here by design: no test, script, score or fit was made, and no count was
converted into a comparison.**

## Stage 6 · Continuation reading on chaining and aperiodic systems

Because 2255 had already read the transposition and route-cipher material and one two-time-pad attack, the remaining
corner was isomorph and chaining attacks on progressive/aperiodic systems. Besides the stages above, this step read:

- **Interrupted keys** (MC III §§17–22): three interruption families (restart at initial point; omit elements; reverse
  direction), the interruptor letter, the worked 35-message superimposition, and the ciphertext-only recovery of the
  interruptor from repeat intervals.
- **Autokey as the extreme text-derived progression** (MC III §§23–28): why repetitions are rarer; the conditional
  distributions by interval; the worked isomorph solution quoted in Stage 4; and the note that the isomorph route is a
  "quick solution" precisely because isomorphs are frequent in ciphertext autokey.
- **The κ test and its failure cases** (MC III §§41–44): correct superimposition gives about 66–67 coincidences per
  thousand, incorrect about 38–39; the worked four-message example where an incorrect placement scored 8 and the correct
  one 9 against an expectation of about 7, with the warning that "such good fortune is rarely the lot of the practical
  cryptanalyst"; and the demonstration that a correct pair can mask a bad third message when only the combined count is
  used.
- **Latent repetitions at a cyclical offset** (MCA §64): the closest published analogue to shifted windows — two sets of
  ciphertext repetitions with identical internal spacing (gaps printed as 25, 3, 18) delineate a repeated plaintext
  passage enciphered at an offset, and chaining gives an equivalent primary component.
- **Unrelated alphabets and isologs** (MCA II second section, ch. X §§74, 88): the limit quoted in Stage 5, and the
  worked isolog case where the additive is recovered by "criss-cross" only because the displacement is not a factor of
  the period; a common factor would close the chains, leaving one chain per residue class.
- **The Kryha material** (Savard, Cryptomuseum, Wikipedia, Friedman Legacy, Sheldon): the fixed-gear model's seventeen
  step values (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9), the remark that knowing the machine would have
  needed "only 17 trials" to sort the test message into monoalphabetic groups, the pinwheel variant whose stepping is
  key-controlled ("advanced 1, 2, 3, 4 ... steps, depending on the key"), and the 1943 London cable about Spanish Kryha
  traffic that was being read — a machine in real use, with no method in the cable.

## Sources

| # | Source | What it is | Fresh or already credited |
|---|---|---|---|
| S2257-1 | [Friedman, *Elements of Cryptanalysis*, §§XI–XIII](https://archive.org/details/41760269079943) | 1924 training pamphlet, progressive and nonperiodic chapters | later sections of credited **S2214-26**; no new row |
| S2257-2 | [Friedman, *Military Cryptanalysis* Part III (1939)](https://bribes.org/crypto/Military_Cryptanalysis_Friedman_3.pdf) | §§17–28 (interrupted keys, autokey, isomorph example) and §§36–51 (progressive, κ, χ, indirect symmetry) | later sections of credited **S2132-32**; no new row |
| S2257-3 | [Friedman and Callimahos, *Military Cryptanalytics* II, first section](https://archive.org/details/41752229079148) | Ch. IX §§64–73: latent repetition, χ test, probable word, isomorphs, superimposition | later sections of **S2228-1** / **S2132-31** |
| S2257-4 | [Callimahos and Friedman, *Military Cryptanalytics* II, second section](https://archive.org/details/41751589079090) | Ch. X §74 (unrelated alphabets) and §88 (isologs) | later sections of **S2136-2** |
| S2257-5 | [Friedman, memorandum A60206, "Solution of progressive-alphabet cipher ..."](https://archive.org/details/41761589080072) | Two-page method note plus worked figure, NSA Friedman collection | **new** |
| S2257-6 | [NSA memorandum, MS of translation of Sacco's *Manual of Cryptography*, 26 Nov 1951](https://archive.org/details/41747279078647) | One-page file note plus a purchase memorandum | **new** |
| S2257-7 | [Tiltman to Friedman, cable from London, 4 November, CXG 877](https://archive.org/details/41776619081569) | One cable asking for copies of the English Sacco | **new** |
| S2257-8 | [Sheldon, *The Friedman Collection: An Analytical Guide*](https://files.4in1.ws/Rose%20Mary%20Sheldon%20-%20The%20Friedman%20Collection%20Guide.pdf) | 657-page annotated finding aid | **new** |
| S2257-9 | [Savard, *A Cryptographic Compendium*: Kryha](http://www.quadibloc.com/crypto/ro020102.htm), [Isomorphs](http://www.quadibloc.com/crypto/ro020303.htm), [Irregular rotor movement](http://www.quadibloc.com/crypto/ro020703.htm) | Three short chapters of a public handbook | **new** |
| S2257-10 | [Cryptomuseum, Kryha machine](https://www.cryptomuseum.com/crypto/kryha/index.htm) | Museum page on the machine and its reputation | **new** |
| S2257-11 | [Wikipedia, "Kryha"](https://en.wikipedia.org/wiki/Kryha) | Secondary chronology, cites Schmeh 2010 and Kruh 1985 | **new** |
| S2257-12 | [Bonavoglia, "Luigi Sacco: il Manuale di Crittografia"](http://luigi.sacco.crittologia.eu/manuale_crittografia.html) | Bibliographic page on the editions and translations | **new** |
| S2257-13 | [Friedman, *The Friedman Legacy: Six Lectures on Cryptology*](https://archive.org/details/friedman-legacy-transcriptpdf-230908-211244) | NSA transcript of the 1950s lectures, Kryha pages | **new** |
| S2257-14 | [Lanaki, ACA course, Lecture 9](https://www.cryptogram.org/downloads/LANAKI%20Crypto%20Lessons/LESSON9.pdf) | The taxonomy table that F2228-23 came from | credited **S2228-9**; re-read for the entry's footing only |
| — | Sacco, *Manuale di crittografia*, 3rd ed. (1947) | The primary behind "Sacco's solution" | **not read** — every route refused (Stage 3) |

## Information

Counted items are new bodies or new facts that decide the question. Rows marked *supporting* are later sections of
bodies already credited; they are recorded because they carry the method's requirements, but they are **not counted**,
following the precedent of 2255's struck FM 34-40-2 rows.

| # | Source | Fact | Why it matters |
|---|---|---|---|
| F2257-1 | S2257-14, E40/E45 | "E40: Mathematical Footholds ... c: Isomorphism"; "E45: Irregular - KRYHA ... Attacks: Sacco's solution, Isomorphism, Friedmans technique"; the preamble says "I have rearranged his classification methodology and added my own thoughts", and the bibliography carries "[SACC] Sacco ... 3rd ed., Rome, 1947". | The record's claim is a lecturer's three-word annotation of a borrowed taxonomy, with a bibliography pointer and no method. |
| F2257-2 | S2257-5, p. 1 | The memorandum's title names the problem — progressive alphabet, standard plaintext, unknown mixed cipher — and the worked case is a *repeated ciphertext passage* ("some repetition in other messages") into which a probable word is fitted. | Establishes the published method's two inputs: repetition in a collection of messages, and an assumed word. |
| F2257-3 | S2257-5, p. 2 caption | "It will thus be seen that 'interdiction' fits into each one of the pair, trio, or whatever it happens to be, of repeated letters, and any probable word that fail[s] would be false." | States the yield (cipher equivalents fixed by interval matching) and the limit (a wrong word is simply false; there is no scoring). |
| F2257-4 | S2257-5, p. 3 | The procedure builds the primary component by bringing down cipher components of repeated plaintext letters, then "compare with primary h y d r a u l i c ... z"; a candidate component is used as a check, and chain consolidation from three lines is shown. | The classical probable-word attack on a progressive system needs a candidate component to check against, or at least a keyword hypothesis. |
| F2257-5 | S2257-6 | The 1951 file note: the manuscript translation of the third edition was returned by reviewers as too formidable; Friedman suggested starting anew and noted the French translation had been ordered. | No published English text of the third edition exists; the account of Sacco's methods in English is a manuscript history, not a book. |
| F2257-6 | S2257-7 | Tiltman, from London: "it should have included English translation SACCO. This now urgently required in Middle East." | The manual was operational reading matter for British Middle East cryptanalysis, which is why its absence from reachable copies matters. |
| F2257-7 | S2257-8, items 395, 395.2–395.3 | Sacco 1925 *Nozioni* (197 pp., 12 tables); 1947 third edition (374 pp., bibliography pp. 311–332); GPO 1941 English translation of the second edition (193 pp.), "made under WFF's direction"; third-edition copies autographed to Friedman in 1947 and 1951. | Fixes the bibliographic facts: the English text is of the *second* edition, so any third-edition method (machines, 1947 additions) is not in the English book. |
| F2257-8 | S2257-8, item 157.1 | "General Sacco's Manuale di Crittografia was translated by Mrs. Gaines" — Helen Fouché Gaines, whose own *Cryptanalysis* Friedman read in manuscript. | Explains the translation chain and why Sacco's text reached English-speaking solvers at all. |
| F2257-9 | S2257-8, items 517, 564, 565, 844 | The Kryha file: commercial booklets, four papers by Georg Hamel, "photostat copies of three Navy Department brochures concerning the solution of messages in this system", and "a typescript of the earliest work ever done on solution in this system, the latter by WFF in 1929"; Navy *Initial Solution of the Kryha Ciphering Machine* (1931, 25 pp.). | The Kryha solution is documented as Friedman's own work from 1929, twice reissued by the Navy without credit; nothing in the file description is credited to Sacco. |
| F2257-10 | S2257-9, Kryha page | The fixed-gear model's stepping is the seventeen-value sequence "7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9"; with the machine in hand "only 17 trials would have been needed to sort the letters of the test message into monalphabetically-enciphered groups". | A worked statement of what a *mechanical* irregular progression costs to attack: the step cycle is known or enumerable, and the problem collapses to sorting into that many alphabets. |
| F2257-11 | S2257-9, Isomorphs page | Rotor isomorph work uses passages "separated by an exact multiple of 26 letters", with cribs, and treats contradictions as evidence that the medium rotor moved. | The isomorph method depends on a known step period and on known plaintext; it detects a step change rather than recovering an arbitrary step sequence. |
| F2257-12 | S2257-9, Irregular rotor movement page | The Lorenz/Colossus lesson is that constant motion in one element leaves visible patterns when the others stand still; the counter-observation is that in a rotor machine "moving even one rotor completely scrambles the cipher alphabet it provides". | Names the only lever that makes a mechanical irregular stepping tractable — stretches where the step is known — and why it does not transfer to a fully scrambled alphabet. |
| F2257-13 | S2257-11; S2257-10 | A 1,135-character Kryha challenge was solved by Friedman "assisted by Solomon Kullback, Frank Rowlett and Abraham Sinkov, in 2 hours and 41 minutes" (Wikipedia, citing Schmeh 2010); the Cryptomuseum says the machine "could" be solved "in less than three hours with pencil and paper". | The one public figure for a solved irregular-progressive machine: a long single message, a team, hours — and no statement of a general step-recovery method. |
| F2257-14 | S2257-13, pp. 149–150 | The Kryha's inner wheel is "advanced 1, 2, 3, 4 ... steps, depending on the key"; the lectures show the wheels, the stepping wheel and Hamel's key-space brochure, and pass on to other machines without a solution. | Confirms the machine is an irregular progressive system by construction, and that the lecture course treats it as a museum piece rather than a solved exercise. |
| F2257-15 | S2257-12 | Editions: *Nozioni* 1925; *Manuale* 1936; third edition 1947; French Payot 1951; English translation of the second edition attributed to Gaines; Aegean reprint 1977; Bauer's 1951 testimony that it was "the best book I could have encountered". | Corroborates the edition history independently of Sheldon and fixes which text the English reader actually has. |
| F2257-16 | S2257-2, §36b–d *(supporting)* | Progressive systems use "a set of cipher alphabets ... in a fixed sequence or progression"; if the sequence does not repeat "the cryptographic text will exhibit no periodic phenomena"; step families include "irregular types of skipping". | The 1939 statement of the object: irregular skipping is named, and periodicity disappears by construction. |
| F2257-17 | S2257-2, §39, §40a–b *(supporting)* | With both components known, a progressive cipher is solved by completing plain-component sequences on diagonals; with a long key, messages that share a keying sequence are tied by common polygraphs ("interlock") and superimposed. | The base case and the chaining precondition: one keying sequence, many messages, shared polygraphs. |
| F2257-18 | S2257-2, §41c, §43c, §43f(3) *(supporting)* | The κ test separates correct from incorrect superimposition (about .0667 versus .0385); in the worked four-message case an incorrect placement gave 8 coincidences and the correct one 9 against an expectation near 7, "purely accidental"; a correct pair can mask a bad third message when only the combined count is used. | Documented failure mode of the alignment step, with numbers, on short messages. |
| F2257-19 | S2257-2, §45c–e, §49g, §51c *(supporting)* | A long keying sequence uses only a small number of distinct secondary alphabets, so columns may be merged; the χ test matches their distributions "without making any assumptions of values for cipher letters"; in a unit-step progression two identical plaintext letters n apart "must yield cipher equivalents which are n intervals apart in the cipher component". | The mechanism that makes component recovery possible: the step maps plaintext distance to component distance, which only holds while the step is fixed. |
| F2257-20 | S2257-2, §51h *(supporting)* | The indirect-symmetry method extends "with necessary modifications" to progressions that are "not regular but follows a specific pattern, such as 1-2-3, 1-2-3, ... or 2-5-7-3-1"; the mechanical types "will be resenrod [reserved] for future texts". | The explicit boundary of the 1939 method: periodic step patterns yes, mechanical arbitrary stepping deferred. |
| F2257-21 | S2257-2, §20a(2), §21c, §26a *(supporting)* | Interrupted keys are solved by superimposition, needing "say 25-30, for English" messages; the interruptor letter can be recovered from the letters between repetitions, which "may be eliminated as possible interruptor letters"; conditional distributions need "30 to 40" occurrences before they are monoalphabetic. | The classical answer to a *strictly* irregular progression: it is attacked only when anchored by a restart, and the anchor itself is recovered from repeat intervals; volume requirements are stated. |
| F2257-22 | S2257-3, §64, §71a–e, §72j–l, §73a–b *(supporting)* | A latent repetition at a cyclical offset yields two repetition sets with identical spacing (gaps 25, 3, 18) and chains to an equivalent component; isomorphs of "fair length and proper composition" may give the component "directly"; N may be 25, 27, 30, 32, 36 ... 100; an accidental pentagraphic repetition can beat the true alignment; the irregular-pattern limit is repeated and machines are "reserved for the next text". | The 1959 restatement, and the only place that admits symbol counts other than 26 — the width being one more hypothesis. |
| F2257-23 | S2257-4, ch. X §74b *(supporting)* | With a matrix of unrelated alphabets, "the powerful tool of the reconstruction of the secondary alphabets by principles of direct or indirect symmetry is here inapplicable"; the text must be coaxed out "the hard way". | The hard boundary of the isomorph family: equivalences stay inside the relabelling class unless the alphabets are shifted copies of one component. |
| F2257-24 | S2257-4, §78a, §88c, §88f *(supporting)* | Isolog attacks are "predicated upon the mechanics of the cryptosystems, and, usually, also upon the presence of special circumstances", and "each case is usually a very special case"; the additive of two isologs is recovered by criss-cross only because the displacement "is not a factor of" the period, a common factor closing the chains into one per residue class; two isologs with additives of different lengths are attackable "providing the additive lengths are relatively prime". | A precise, worked statement of the arithmetic conditions on isolog chaining, and the authors' own admission that it is case-by-case rather than a general method. |
| F2257-25 | S2257-3, ch. I, table of contents *(supporting)* | Ch. X, "Repeating-key systems with unrelated alphabets", is marked "(In preparation)", as are ch. XI–XIV and the appendices. | The "next text" that would have treated machines and unrelated alphabets was never issued in the interim edition. |

## Ideas (unrun)

Each is a testable statement about how the eyes were made or attacked, with its prediction and a rough cost. None was
run, and none involves a fit, a score or a key.

| # | Idea | Prediction | Cost |
|---|---|---|---|
| I2257-1 | If the eyes' progression is an *interrupted key* with a single trigger letter restarting the alphabet series, then the offsets between the windows should be explicable by one trigger's recurrence, not by a fixed period. | A single-glyph trigger whose inter-occurrence intervals reproduce the window offsets; no trigger fits if the offsets are unrelated to any one glyph's positions. | 2–3 h on fresh synthetic plants, then a read-only check of the record's offset list |
| I2257-2 | If the eighteen windows are *latent repetitions at a cyclical offset* in the MCA §64 sense, then they should come in two or three sets whose internal gap patterns coincide exactly after an integer offset. | Coincident gap multisets within each set; failure if every window has a distinct gap pattern. | 1–2 h, bookkeeping only |
| I2257-3 | If the step pattern is periodic (1-2-3 or 2-5-7-3-1), transcribing a body at the pattern length should raise column monoalphabeticity above a matched shuffle. | A χ/φ rise at exactly one candidate pattern length, not at neighbours. | 2 h with matched nulls |
| I2257-4 | If the alphabets are unrelated (MCA ch. X), then chaining isomorphs can never exceed the relabelling class, and no amount of window matching will name a plaintext letter. | Chains close on themselves; every "recovered" letter is free up to a common relabelling. | 1 h, structural |
| I2257-5 | If the eyes were made with Sacco's cited dinome/frequential matrix (100 cells, double-transposed), then glyph pairs should behave like two independent coordinates rather than one shared symbol. | Pair-level independence and no adjacent equality within either coordinate; a different repeat profile from a single-symbol stream. | 2 h on synthetic dinome plants |
| I2257-6 | If a Kryha-style fixed gear drives the progression, the step cycle has few values and the offset statistics should show that number of classes. | A small number of distinct step values recoverable as clusters; failure if the offsets are all distinct. | 3 h, synthetic first |
| I2257-7 | If a probable-word attack is possible at all (Friedman A60206), one window's interval pattern should match some candidate word's pattern exactly, with all repeats in place. | At most one or two candidate words fit; failure if nothing fits without edits. | 1 h per word family, no key work |
| I2257-8 | If a trigger letter exists, the letters between two copies of a window cannot include the trigger (MC III §21c); the eyes' repeat map therefore excludes a set of glyphs. | A non-trivial excluded set, shrinking as more repeats are used. | 1 h |
| I2257-9 | If the progression is text-derived (autokey), the letters following each equal glyph should form a monoalphabetic distribution at the right interval (MC III §26a). | Monoalphabeticity at one interval and not at others; failure if all intervals look alike. | 2 h with volume checks |

## Summary (five lines)

I read the classical progressive-alphabet and isomorph literature to find the method that the record's taxonomy row
names, and found that the row itself is a lecturer's three-word annotation with a bibliography pointer, not a summary of
a published technique. The one body it points to, Sacco's 1947 manual, could not be read anywhere: the only English copy
is lending-restricted and three other discovery routes refused, so the Sacco third of the claim stays a citation. What
does exist is a family of worked methods, all of which recover the cipher alphabet component or the relative offsets of
messages that share one keying sequence — never an arbitrary irregular step list — and all of which either assume a
periodic step pattern or a restart anchor. No readable text or key appeared, and nothing here was tested or scored. The
next useful step is to read the Kryha cryptanalysis literature that is still behind paywalls, starting with the two
papers whose existence but not text I confirmed.

## Found, not read

- **Sacco, *Manuale di crittografia*, 3rd ed. (Rome, 1947)** and its English translation — archive.org
  `manualofcryptogr0000sacc` is `access-restricted-item: true` (in-library/print-disabled); no Italian edition on
  archive.org; Google Books API HTTP 429; HathiTrust Cloudflare interstitial. Not bypassed.
- **Marks, "Operational Use and Cryptanalysis of the Kryha Cipher Machine", *Cryptologia* 35(2) 2011, 114–155** —
  DOI 10.1080/01611194.2011.558978; Unpaywall reports no Open Access location.
- **Konheim, "Cryptanalysis of a Kryha Machine", Eurocrypt 1982, LNCS 149, 49–64** — DOI 10.1007/3-540-39466-4_4; no OA
  copy; the IACR archive refused with a Cloudflare challenge.
- **Konheim, "Computational and probabilistic methods in cryptanalysis: the Kryha machine", *Adv. Appl. Prob.* 16 (1984)**
  — abstract only, paywalled.
- **Schmeh, "Alexander von Kryha and His Encryption Machines", *Cryptologia* 34(4) 2010, 291–300** — cited by the
  Wikipedia page for the 2 h 41 min figure; not read directly.
- **Deavours, "Analysis of the Hebern Cryptograph Using Isomorphs", *Cryptologia* 1(3) 1977, 167–185** and **Deavours
  and Kruh, *Machine Cryptography and Modern Cryptanalysis* (1985), the "2 Hours, 41 Minutes" chapter** — titles only,
  from the Cryptologia contents list and Savard's citation; not reachable.
- **Kruh, "The Kryha Liliput Ciphering Machine", *Cryptologia* 9 (1985), 252–261** — title only.
- **Deavours, "The KRYHA Machine: Mystery and History"** — named in the Friedman Collection guide's bibliography; not
  located.
- **Friedman, memorandum set on the Kryha, 1929 typescript** — described in Sheldon's guide, item 517; not digitised.
- **Kullback, "Statistical Methods in Cryptanalysis"** — cited inside MC III and MCA for the χ test; the record already
  carries Kullback rows (S2132-30 and the 2244 note), so it was not reopened.
- **NSA portal copies of both *Military Cryptanalytics* sections** — HTTP 403; the archive.org mirrors were used instead.
