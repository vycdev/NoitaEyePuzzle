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

The note was written in four sessions, and the second one changed the answer. The first session (13:54–14:29) read the
manual series and Sacco's routes and concluded that the classical methods recover the component or the relative offsets
but never an irregular step list. The second (14:32 onward) found five worked attacks on an irregular progressive
*machine* that do recover the step sequence, and they are written up as Stages 3b, 4b, 4c and 5b; Stage 5b states the
amendment in words and keeps the original answer's core, which is that F2228-23 itself is a bare taxonomy entry. The
third (15:00–15:26) read the keyed-schedule chapter, the unrelated-alphabet worked case and the Italian secondary
(Stages 7, 4d, 3c, 6b, 5d). The fourth (15:27–15:46) read the one classical device the manuals call *text*-dependent
rather than key-dependent — Wheatstone's dial — and found no method for it anywhere in that course (Stage 8). The fifth
and sixth ran to a closeout: the fifth exhausted the modern isomorph-statistics routes, the sixth read the 1944 training
edition of *Advanced Military Cryptography*, the one residual body on the line, and corrected this note's clock.

Bodies were fetched into ignored `generated/gather_2257/`, read there with `pymupdf`, `sed` and `grep`, and never
reprinted in full. Receipts with URL, byte size and SHA-256 are in `results/gather_2257_20261202/`.

## Clock (`date -u`)

Start **2026-12-02 13:54:58 UTC**. The Mac never sleeps, so wall time and awake time coincide. `date -u` was run at the
checkpoints printed below; boundaries between checkpoints are read off those stamps, and where no stamp was taken inside
an interval the split between "reading" and "fetching" is my own apportionment.

`date -u` stamps taken: 13:54:58 (start), 14:01:21, 14:07:41, 14:09:40, 14:10:34, 14:11:56, 14:13:44, 14:14:43,
14:18:20, 14:21:52, 14:25:32, 14:29:25 (first-session closeout); **session 2**: 14:32:12 (resume), 14:40:28, 14:42:54,
14:56:07, 14:58:06, 15:0x (closeout).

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
| 14:32 – 14:40 | session 2 begins: `git log`, re-read of this note, grep screen of the record, archive.org metadata queries (nsa-friedman collection), first fetches — and **reading** of the three Friedman documents and Hitt's recap page began inside this interval | screen/fetch 5, **reading 3** |
| 14:40 – 14:43 | **reading**: Hitt 1929 pp. 3–13 (pooling, increments, verification); NR2417 pp. 1–3 (the 1941 changes and the isomorphic openings) | **3** |
| 14:43 – 14:56 | **reading**: NR2417 pp. 4–12 (chains, decimation, plain component, screws, jumps); Hitt 1930 memorandum; MCA III §§52–53, the expected-I.C. table and §55a; QED appendix and working sheets; Sacco 1958 extract; Carlson 2021 §III. **Writing** began inside the same interval | **reading 7**, writing 6 |
| 14:56 – 15:0x | **writing**: Stages 3b/4b/4c/5b, the three tables, summary, found-not-read, receipts manifest and extracts, pending rows | **11** |
| 15:0x – 15:1x | checks: link audit, table-shape audit, 21 quotation matches, artifact budget, commit and push | 5 |

**Reading 41 minutes; writing 29 minutes**; screen, fetching and checks about 12 minutes; total about 82 minutes of the
180-minute limit. The reading splits 28 minutes in the first session and 13 in the second. Neither the 120-minute reading
floor nor the continuation's 110-minute wall-clock mark (15:44 UTC) was reached: the step closed at about 15:17 UTC, and
the reason is the measurement rather than skipped reading. Two full manuals were read section by section (progressive,
interrupted-key, autokey-isomorph, χ/κ, superimposition, unrelated alphabets, isologs, the Kryha), *Elements* at its
progressive, nonperiodic and equivalence sections, five worked Kryha attack documents whole, and the isomorph-machinery
correspondence, but this host's fetch-and-read loop advances the clock by only a minute or two per several bodies — the
same effect that steps 2255 and 2256 recorded, and this session's own stamps show it: nine bodies were read inside a
sixteen-minute interval. Every remaining candidate was refused at the provider (the refusals itemised in Stage 3, Stage 3b
and "Found, not read"): the Italian and English Saccos, Konheim, Marks, Schmeh, Deavours, the redacted pages of *Military
Cryptanalytics* III, the 1943 extension text whose OCR lacks the chapter, and the one open-access modern paper, which
served a Cloudflare page. Padding the clock with chapters that decide no named property would break the one-passage-one-
point rule rather than meet the floor, so the shortfall is reported instead. The 3-hour hard limit was never approached.
*(Written at the close of session 2. Sessions 3–5 continued in this same note; the continuation's 110-minute wall-clock
mark was then reached at 15:44 UTC, while the 120-minute reading floor was not — see the Session 5 closeout at the end.)*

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
converted into a comparison.** *(Item 5 above is qualified in Stage 5b, after the second session's reading: worked attacks
on a cyclic irregular machine do recover the step sequence, given a known or few-valued cycle and one shared component.)*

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

## Session 2 · continuation reading, 14:32–15:17 UTC

The earlier session ended at 14:29 with the five stages above complete and the reading floor short. This session did not
re-read any body listed above. It went first to the places the earlier session named but could not reach (Sacco routes,
the Friedman archive), then to lane 2's not-yet-visited corner (isomorph and chaining attacks on progressive systems), and
found there the one thing the first session lacked: **worked attacks on an irregular progressive system, with their
inputs, their yield and their failure modes**. All fetching, reading and note-taking used `generated/gather_2257/`; no
body was reprinted.

### Stage 3b · Sacco, further routes: all refused; the one readable Sacco text

Five more routes were tried and refused, all on 2026-12-02, none bypassed. (1) HathiTrust's Bib API for OCLC 3013889
(the 1977 Aegean reprint) returns `{"records":[],"items":[]}` — the title is not in HathiTrust at all. (2) OpenLibrary
holds three records for the English book (the 1977 Aegean reprint with the same restricted archive.org scan, a 1996
record and a 2020 record naming Gaines) and **no** record for any Italian or French edition. (3) archive.org title
searches for "manuale di crittografia" and "manuel de cryptographie" return no edition of the manual. (4) A 2019 Italian
reprint exists as a commercial ebook (Apogeo, ISBN 9788850317066) — not read, no bypass attempted. (5) Bonavoglia's
Sacco site has a publications page that renders as an empty table, and its site map offers only the bibliography page
already read at the first session.

One Sacco text **is** readable, and it is not the manual: *Un primato italiano: la crittografia nei secoli XV e XVI*
(Rome, Istituto Storico e di Cultura dell'Arma del Genio, 1958), an extract from the Institute's bulletin by Sacco,
108,025 bytes of text. It is a history of fifteenth- and sixteenth-century cryptography — Alberti's disk, keyed
alphabets, the practice of putting the key letter in the cryptogram — and the word "progressivo" does not occur in it
at all. So the only downloadable Sacco body contains no progressive-alphabet method: the refusal of Stage 3 stands, now
with a positive negative behind it rather than only a list of refusals.

### Stage 4b · The isomorph attack as a machine operation (1937–1950)

Three documents from the Friedman collection, none previously in the record, fix what the isomorph attack *is* as a
procedure and how early it was mechanised.

**(a) Friedman, "Description of the General Principles of an Investigation of a Machine for Locating Idiomorphs and
Isomorphs in Cryptanalysis"** (REF ID A4146524, nsa-friedman item 41787859082686). An idiomorph is a word's equality
formula (BATTALIONS is "1233245678"); an isomorph is "two formulae which are identical". The text states the three-way
ambiguity in one sentence: on finding isomorphs the analyst "would not know whether the isomorphs he finds in the message
represent three occurrences of the same word, or two occurrences of one word plus a different word with the same
formula, or a single occurrence of three different words" — resolved only "later, by further analysis". The hand methods
are "very tedious, slow, and subject to human error". The machine prepares the text as perforated Baudot tapes, one per
offset, and compares them through the coincidence counter's circuits, encoding the formula in the positions of ten
indicator wheels; "machines for locating 6, 7, 8, ... letter sequences may be constructed", this description covering
"sequences up to the length of ten letters". A worked formula build is shown for BATTALIONS against a sample text.

**(b) Cover note and 1937 memorandum** (item 41716299075560). Friedman's 16 April 1937 memorandum to the Chief Signal
Officer encloses "a sketch and brief description of an invention of a machine which I have called 'A Cryptanalytic
Coincidence Counter'" and "a description of an invention of a machine which I have called 'A Cryptanalytic Idiomorph and
Isomorph Locator'", recommends both to the Signal Patent Board, and advises that "both inventions should be placed in
the secret category". Six Western Electric 1-B Multiplex transmitters were wanted at $25 each. Friedman's 1948 routing
note to Kullback asks "if any machine for these latter purposes was ever built — aside from any modifications in IBM to
do the same kind of job": the inventor did not know, sixteen years later, whether his isomorph locator had been built.

**(c) Kullback to Friedman, 18 September 1950** (item 41715609075491). "The NCS searches for isomorphs by patternizing
according to one of several rules and then matches by sorting. AFSA-351 has built one stage of a continuous isomorphic
patternizer which patternizes by measuring the distance to a recurrence"; the existing coincidence systems use "identity
after translation, plugging into a matrix, blackout, or baud identity"; and "Your paper is the earliest seen on the
subject."

### Stage 4c · Worked attacks on an irregular progressive machine: the missing method

This is the material the first session's Stages 3–5 did not have. Five bodies, three of them full worked cases.

**(a) Hitt, "Notes on Decipherment of Kryha Ciphers", 2–3 December 1929** (handwritten; transcribed by Philip Marks,
2009; `cryptocellar.org/kryha/hitt2.pdf`). Nineteen intercepted messages, **first 26 letters only**, on the assumption
that they came from one station. The ten numbered steps of the attack are: lay the nineteen openings out as 26 columns;
build a frequency table per column; scan for repetitions (the openings HW, HWJ, HWJG recur and are read as TH, THE,
THE-); enter assumed letters; then note that **columns 2 and 12, 3, 13 and 24, 5 and 15, 6, 16 and 26, 9 and 19, 10 and
20 are identical**, which "added letters to all these columns which did not appear in them" — a pooling step that
cross-fills the tables; plot the plain-alphabet order; place the cipher alphabets against the plain letters; and "after
six of these cipher alphabets had been so superimposed, the whole cipher alphabet was indicated and also the first five
increments of shift". A sliding plaintext–cipher pair then gives "the whole series of ds": **3, 2, 3, 1, 2, 3, 2, 4, 2,
6, 1, 2, 1, 3, 2, 1, 5, "making a total of 43 teeth in 17 blocks"**. Verification is the decipherment of message 1, whose
plaintext begins FOR TEST PURPOSES THE WELL KNOWN SENTENCE QUOTE THE QUICK BROWN FOX. So the method recovers the
**component, the step sequence and the plaintext** — the thing the first session concluded no published method did.

**(b) Hitt, inter-office memorandum, 11 January 1930** (`hitt3.pdf`). After a demonstration of the machines on 7 January,
test messages were obtained; "before noon I had deciphered ten of them", and "a long message in a different key was
deciphered by the following morning". The recovered key is printed as "KEY A TO O, SHIFT 6-9-8-10-6-9-7-8-10-7-9-8-10-
6-7-9-10-5-7-6-5-7-10" — a 23-value shift sequence — with the plaintext (REFERENCE CONTRACT GHOST RIVER PROJECT ...)
beside it. This is the practical cost of the attack on short messages in the same phase.

**(c) Levine and Lewis, "Recovery of Plain and Cipher Components in New-Type Kryha Using Word Spacer", August 1942**
(NR2417, Historic Cryptographic Collection, transcribed at `cryptocellar.org/kryha/nr2417.pdf`). The 1941 procedure
changes are listed, including the one that matters here: messages under identical screw settings "now use different
initial settings of the plain and cipher components", indicated by the first letter and authenticated by the last, "thus
it is evident that identical plain text beginnings will no longer produce identical cipher-texts, but rather isomorphic
texts. This property will be used later in recovering the cipher component." Nine messages of a day's traffic are then
solved: the isomorphic beginnings are chained by indirect symmetry, a decimation at interval 3 yields the keyword
component PORTUGALMIXJKSZFWVEDQCNYHB, all messages are normalized to one setting, the serial-number crib fixes plain
equivalents, and the plain component comes out as VOGELSTRAUZIBQFJNDHKXMCYPW with the 27 depressed screws
48-49-51-52-2-5-7-8-10-12-15-17-20-22-24-29-30-32-33-37-38-40-41-44-45-47. The documented ambiguity is explicit: two
messages share an indicator letter, so the digits 0 and 1 cannot be assigned between them. The step pattern is recovered
by matching the "jump sequence" implied by the known format (ZZ, serial, ZZ) against the basic screw sequence — a
format crib, not a language crib.

**(d) Callimahos, "Q.E.D. — 2 Hours, 41 Minutes", NSA Technical Journal XVIII(4), Fall 1973** (22 pp., read from the
public FOIA mirror at documents.theblackvault.com). The 1933 challenge message of 1,135 letters, received 24 February,
solved the same day: 3 hours 31 minutes less 50 minutes for lunch. The reply to the sender returns both sequences and
states "the initial position of the toothed cipher wheel was 15". The appendix is a condensed statement of the machine
and the key diagram, and the working sheets show the attack as executed: the cipher written in 17-letter rows, a grille
cut at the positions of one arbitrary key letter and its cyclically offset continuation, and the grille slid from
position to position with the index of coincidence computed at each — 1.18, 0.95, 0.97 at the first three, then the
correct placement.

**(e) Callimahos, *Military Cryptanalytics* Part III (1977), §§52–53 and §55** (later sections of the credited body
S2136-3, which read pp. 15–17 only). This is the general statement. §52a: the selector wheel has 17 toothed sectors of
one to six teeth and "an additional displacement of four positions is added at each operation", the effective
displacements being 7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9; their sum is 111 ≡ −7 (mod 26) and 7 is prime
to 26, "making the period of the machine 17×26=442". §52b builds the key diagram in which "the elements in each
succeeding row of 17 letters are 7 more than the corresponding elements in the preceding row" — the isomorphism of the
key, stated as such. §53b: because of that progression "the 1st, 9th, 33d, 41st, and 57th letters, for example, would be
enciphered in the key of A", and this holds "even if a different initial alphabet were used ... as long as the selector
wheel was set at position 1"; therefore "a total of 17 sets of distributions might have to be made, and the correct
initial position of the selector wheel would be that in which all 26 distributions of one of the 17 sets revealed a
close approximation to the expected I.C.". §53c–g give the transcription into rows of 17, the allocation of each
column's letters into 26 distributions following the +7 progression, and the grille test: after the correct setting is
found, dropping the grille one position exposes "an alphabet +7 away", with an I.C. of 1.92, and the 26 distributions
average 1.88. §53h: "since we know both the cipher component and its motion, we are now able to reduce the cipher text to
monoalphabetic terms". §53l is a known-plaintext variant: with a compromised plaintext the analyst records "the cipher
equivalents of identical plaintext letters in the columns, at intervals of 1 row, 2 rows, ... 9 rows which correspond to
intervals of 1, 2, ... 9 multiples of 7 on the cipher component". §55a is the diagnosis: "the expected monographic I.C.
is 1.00 since every key letter has an equal chance of occurring", the expected digraphic I.C. is "1.034 for the original
machine", and "cryptograms enciphered by the Kryha machine could manifest isomorphs only at intervals of multiples of 17"
(or of the number of active screws in the improved model), with causal isomorphs rare at intervals of 442; the Wheatstone
device is the contrast, with isomorphs "at no consistent factorable interval" and no depth, so "the kappa test would be
inapplicable". The same page warns that on small samples a wrong grille position can beat the expected I.C., with the
bulge relation β_c = β_k·β_p. Pages 202–221 of the printed text are withheld under FOIA exemptions (b)(1) and (b)(3), so
the improved model's own worked analysis could not be read.

The quantitative separation is printed on the same page: with English plaintext (β_p = .73) the correct grille setting has
an expected index of 1.73, while the wrong settings run about 1.15–1.16 — worked through for selector position 2, whose
distribution (4, 6, 4, 1, 1, 1) gives a key index of 6.40, a key bulge of 5.40, a cipher bulge of 0.16 and therefore "the
expected I.C. of the cipher text is 1.00+.16=1.16". The caution is explicit: with too few letters in a distribution "a
wrong grille position might yield an I.C. even in excess of the expected 1.73", which is why §53f reserves judgment until
further distributions confirm the assumed setting.

### Stage 5b · Amendment to the reconciliation

The first session's answer needs one qualification and keeps its core.

**Unchanged:** F2228-23 is a bare taxonomy entry. Lanaki's E45 line is three words and a bibliography pointer; the Sacco
third of it is a citation to a manual that no reachable copy allows one to read, and the one readable Sacco text (1958)
has no progressive-alphabet content at all. Nothing found in either session turns "Sacco's solution" into a described
method.

**Qualified:** the first session's conclusion that the classical methods recover only "the component or the relative
offsets, never an arbitrary irregular step list" is too strong, and the new bodies correct it. Three worked cases
recover the step list itself. Hitt reads the increments off a sliding alphabet pair and prints 43 teeth in 17 blocks; the
1942 Kryha paper recovers 27 depressed screws from a format crib; *Military Cryptanalytics* III §52 states the whole key
as a 17×26 diagram and §53 gives the procedure that finds the selector position and then the motion. What all of them
require is the same short list, and it is a list about the *machine*, not about the language: the successive alphabets
must be shifted copies of **one** component (that is what makes the +7 progression and the column pooling valid); the
cycle length and its values must be known, enumerable or few (17 sets of distributions is the stated cost); the messages
must share a phase or be normalisable by an indicator; and, for the step values themselves, either the cycle is known or
a format crib fixes the jumps. None of the worked cases recovers an aperiodic step sequence over unrelated alphabets —
that remains the boundary the manuals themselves draw (MCA II ch. X §74b, read at the first session).

**What that would need on the eyes' eighteen windows and 246 aligned pairs — in words, unevaluated.** A relabelled match
*is* an isomorph in the technical sense: two passages with the same equality pattern. So the eyes meet the classical
isomorph requirement of "two or three copies of a passage of fair length and proper composition" several times over.
What the classical method then needs, and what the record does not have, is the *cycle*: a number of secondary alphabets
to transcribe to, or a repeating step pattern, or a declared restart anchor, and the assumption that the alphabets are
shifted copies of one component rather than unrelated. Without a cycle there is no width for the IC allocation and no
+7-style progression to pool columns by; with unrelated alphabets the chain closes inside the relabelling class. The
probable-word and format-crib routes would additionally need an assumed word whose interval pattern matches a window, or
a known message format; the IC and grille route needs no plaintext but does need the cycle. **All of that is stated as a
requirement and left unevaluated: no test, script, score or fit was made, and nothing here is compared at 83, at 1,027,
at the window lengths or at the panel counts.**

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
| S2257-15 | [Friedman, "Description of the General Principles of an Investigation of a Machine for Locating Idiomorphs and Isomorphs in Cryptanalysis", REF ID A4146524](https://archive.org/details/41787859082686) | Typescript patent-style description, 5 pp., worked formula build | **new** |
| S2257-16 | [Friedman, cover note and 1937 memorandum to the Chief Signal Officer (coincidence counter and isomorph locator), REF ID A105026](https://archive.org/details/41716299075560) | Two memoranda and a 1948 routing note to Kullback | **new** |
| S2257-17 | [Kullback to Friedman, "Continuous Isomorphic Patternizer", 18 September 1950](https://archive.org/details/41715609075491) | One-page office memorandum | **new** |
| S2257-18 | [Hitt, "Notes on Decipherment of Kryha Ciphers", 2–3 December 1929, transcribed by P. Marks](https://cryptocellar.org/kryha/hitt2.pdf) | Fourteen pages of working sheets; the ten-step attack and its recap | **new** |
| S2257-19 | [Hitt, inter-office memorandum "Demonstration of Kryha Ciphering Machine", 11 January 1930](https://cryptocellar.org/kryha/hitt3.pdf) | Ten pages; test-message decipherments and recovered key | **new** |
| S2257-20 | [Levine and Lewis, "Recovery of Plain and Cipher Components in New-Type Kryha Using Word Spacer", August 1942 (NR2417)](https://cryptocellar.org/kryha/nr2417.pdf) | Fifteen pages; nine-message worked solution | **new** |
| S2257-21 | [Callimahos, "Q.E.D. — 2 Hours, 41 Minutes", *NSA Technical Journal* XVIII(4), Fall 1973](https://documents.theblackvault.com/documents/nsa/qed.pdf) | 22 pp. article, appendix and working sheets | **new** |
| S2257-22 | [Callimahos, *Military Cryptanalytics* Part III (1977), §§52–53, 55](https://www.governmentattic.org/39docs/NSAmilitaryCryptalyticsPt3_1977.pdf) | Printed pp. 184–221 and 227; the general Kryha analysis and diagnosis | later sections of credited **S2136-3** (pp. 15–17); facts only |
| S2257-23 | [Sacco, *Un primato italiano: la crittografia nei secoli XV e XVI* (Rome, 1958)](https://archive.org/details/il-primato-italiano-di-crittografia-testo) | 108,025-byte text of a 1958 institute extract | **new**; the only readable Sacco body, and it has no progressive content |
| S2257-24 | [Carlson, Ghosh, Dutta, Khare and Totaro, "Key Space Reduction Using Isomorphs", IEEE IEMCON 2021](https://fbcoverup.com/docs/library/2021-10-27-Key-Space-Reduction-Using-Isomorphs-by-Albert-Carlson-et-al-2021-IEEE-12th-Annual-Info-Tech-Elects-and-Mobile-Comm-Conf-(IEMCON)-Oct-27-30-2021.pdf) | Six-page conference paper; theorem and complexity comparison | **new** |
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
| F2257-26 | S2257-23 | The only publicly downloadable Sacco text is a 1958 institute extract on fifteenth- and sixteenth-century cryptography (Alberti's disk, keyed alphabets, the key letter carried in the cryptogram); the word "progressivo" does not occur in it. | The Sacco third of F2228-23 cannot be closed from Sacco's own readable text: even the one accessible body is historical and contains no progressive-alphabet method. |
| F2257-27 | S2257-18, steps 6, 8–10 and p. 10 | After the column pooling ("columns 2 and 12, 3, 13 and 24, 5 and 15, 6, 16 and 26, 9 and 19, 10 and 20 are identical") and the superimposition of six alphabets, "the whole cipher alphabet was indicated and also the first five increments of shift"; a sliding pair then gives "the whole series of ds": 3, 2, 3, 1, 2, 3, 2, 4, 2, 6, 1, 2, 1, 3, 2, 1, 5, "a total of 43 teeth in 17 blocks", verified by deciphering message 1. | A published worked method **does** recover an irregular per-position step sequence, together with the component and the plaintext, from nineteen 26-letter openings — but only because the successive alphabets are one component shifted, and because the messages share a phase. |
| F2257-28 | S2257-19 | Ten test messages "deciphered ... before noon" on the day after receipt, and "a long message in a different key" the next morning; the recovered key is printed as "KEY A TO O, SHIFT 6-9-8-10-6-9-7-8-10-7-9-8-10-6-7-9-10-5-7-6-5-7-10". | Fixes the practical cost of the attack when many short messages share a phase: hours, not days, and a 23-value shift sequence recovered outright. |
| F2257-29 | S2257-20, pp. 1, 2, 4–9 | The 1941 procedure gave messages under one screw setting "different initial settings of the plain and cipher components", so "identical plain text beginnings will no longer produce identical cipher-texts, but rather isomorphic texts"; nine messages are then chained to PORTUGALMIXJKSZFWVEDQCNYHB, normalised to one setting, and the plain component VOGELSTRAUZIBQFJNDHKXMCYPW and 27 depressed screws are recovered; two messages sharing an indicator letter leave the digits 0 and 1 unresolved. | States the mechanism by which isomorphs arise (different initial settings of one component) and shows the step pattern recovered from a **format** crib rather than a language crib, with its ambiguity documented. |
| F2257-30 | S2257-21, pp. 1, 5, 9–22 | The 1933 challenge: 1,135 letters, "Solved. W.F.F." the same afternoon, 3 h 31 min less 50 min for lunch; the reply returns both sequences and "the initial position of the toothed cipher wheel was 15"; the working sheets show 17-letter rows, a grille cut at one key letter's positions and its cyclic continuation, and I.C.s of 1.18, 0.95 and 0.97 at the first three grille placements. | A single message suffices when the machine is known, and the position search is short and cheap — the classical attack on an irregular progressive machine is a bounded search over cycle positions, not a key search. |
| F2257-31 | S2257-22, §52a–b | The 17 effective displacements are 7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9; they sum to 111 ≡ −7 (mod 26) and 7 is prime to 26, "making the period of the machine 17×26=442"; the key diagram's successive rows differ by 7, which the text calls the isomorphism of the key. | The classical object is a **cyclic** irregular progression whose cycle length and values are known from the machine; the isomorph property is a consequence of the +7 relation between rows, not an independent assumption. |
| F2257-32 | S2257-22, §53b–h | Because of the progression "the 1st, 9th, 33d, 41st, and 57th letters ... would be enciphered in the key of A" even "if a different initial alphabet were used"; "a total of 17 sets of distributions might have to be made"; the correct position is the one whose 26 distributions approach the expected I.C.; the grille slide exposes "an alphabet +7 away" at I.C. 1.92 and the 26 distributions average 1.88; then "we are now able to reduce the cipher text to monoalphabetic terms". | The method's yield is the component **and** the selector position, at a stated cost (17 candidate positions, 26 distributions each) and with a stated success statistic. |
| F2257-33 | S2257-22, §53l, §55a, and the expected-I.C. table on printed p. 196 | Known-plaintext variant: "record the cipher equivalents of identical plaintext letters in the columns, at intervals of 1 row, 2 rows, ... 9 rows which correspond to intervals of 1, 2, ... 9 multiples of 7 on the cipher component". Diagnosis: "the expected monographic I.C. is 1.00 since every key letter has an equal chance of occurring", the digraphic figure is "1.034 for the original machine", "cryptograms enciphered by the Kryha machine could manifest isomorphs only at intervals of multiples of 17" (or of the number of active screws), while the Wheatstone device shows isomorphs "at no consistent factorable interval" and admits no depth, so "the kappa test would be inapplicable". The wrong-setting index is derived, not assumed: β_c = β_k·β_p gives 1.73 at the correct setting against about 1.15–1.16 at the wrong ones, with the warning that on small samples "a wrong grille position might yield an I.C. even in excess of the expected 1.73". | Gives the one diagnostic that separates a cyclic irregular progression from an aperiodic device — where the isomorphs sit — plus a derived success threshold and the false-positive caveat that make it a statistic rather than a certificate. |
| F2257-34 | S2257-15, §§3–9 | An idiomorph is a word's equality formula and an isomorph is "two formulae which are identical"; on finding them the analyst "would not know whether the isomorphs ... represent three occurrences of the same word, or two occurrences of one word plus a different word with the same formula, or a single occurrence of three different words"; the machine prepares Baudot tapes per offset and compares them, encoding the formula in ten indicator wheels, with "machines for locating 6, 7, 8, ... letter sequences", this design covering "sequences up to the length of ten letters". | The isomorph attack is a pattern-encoding and match search over all substrings, bounded in the published design to ten letters, and its output is a set of candidate alignments needing later disambiguation. |
| F2257-35 | S2257-16, S2257-17 | The locator was submitted to the Signal Patent Board in April 1937 with a recommendation that it be kept secret; six transmitters were wanted at $25 each; Friedman in 1948 asked "if any machine for these latter purposes was ever built — aside from any modifications in IBM"; Kullback replied that the NCS searches isomorphs "by patternizing according to one of several rules and then matches by sorting", that AFSA-351 had built one stage of a "continuous isomorphic patternizer ... patternizing by measuring the distance to a recurrence", and that Friedman's paper was "the earliest seen on the subject". | The isomorph attack was mechanised as a sorting problem a decade before the manuals, and its own inventor did not know whether the machine was built — the method's published form is a procedure, not an instrument. |
| F2257-36 | S2257-24, §III *(supporting, not counted)* | For a substitution cipher applied to a message M, "there are (\|A\| − \|T\|)! equivalent keys", where T is the set of distinct symbols used; isomorph reduction replaces the brute-force cost O(C·2^\|K\|) with O(C·2^\|s\|), the ratio being \|s\|/\|K\| with 1 ≤ \|s\| ≤ \|K\|. | Names the relabelling class in closed form — the permutations of the symbols the message never uses — which is the same boundary the classical chaining stops at, stated for substitution rather than progressive systems. |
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
| I2257-10 | If the progression is cyclic with L steps, the isomorphs of the text can occur only at offsets that are multiples of L (MCA III §55a, stated for 17 and for the number of active screws). | The pairwise offsets of the eighteen windows share a common factor; failure if they are pairwise coprime or scattered without a common divisor. | 1 h, bookkeeping only, no cipher work |
| I2257-11 | If two passages were enciphered at relative shifts that coincide, their column distributions can be pooled to cross-fill each other's gaps (Hitt's step 6). | A set of column pairs whose pooled distributions are markedly more monoalphabetic than random pairs of columns. | 2 h with matched shuffles |
| I2257-12 | If the alphabets are shifted copies of one component, letters can be allocated to distributions by their **cumulative shift** rather than by their position, and the right cycle length is the one where that allocation is monoalphabetic (MCA III §53c). | Exactly one width-and-phase gives an average index of coincidence above the shuffled controls; every neighbouring width sits at the random value. | 2 h with declared width menu and nulls; distinct from I2257-3, which pools by position, not by shift |
| I2257-13 | If the step sequence is machine-like, the successive shifts read off a hypothesised component are small integers with few repeats, not uniform draws. | A recovered shift series concentrated on small values and repeated blocks; a uniform spread over the whole range refutes the machine reading. | 1 h, structural, on synthetic plants first |

## Summary (five lines)

I read the classical progressive-alphabet and isomorph literature to find the method that the record's taxonomy row
names, and found that the row itself is a lecturer's three-word annotation with a bibliography pointer, not a summary of
a published technique; Sacco's 1947 manual could not be read anywhere, and the only downloadable Sacco text is a 1958
historical extract with no progressive-alphabet content, so that third of the claim stays a citation. The other two thirds
turned out to be real methods, and they were read in full: Friedman's 1937 isomorph-locator description and Kullback's
1950 memorandum show the isomorph attack as a pattern-encoding and match search mechanised before the manuals, and five
documents — Hitt's 1929 notes and 1930 memorandum, a 1942 Kryha working paper, Callimahos's 1973 account of the 1933
challenge and his 1977 *Military Cryptanalytics* III §§52–53 — give worked attacks on an irregular progressive machine
that recover the component, the selector position and the step sequence itself. What every one of them needs is the
machine: one component shifted, a cycle length that is known or few, messages in one phase or normalisable by an
indicator, and for the step values either the known cycle or a format crib; none of them recovers an aperiodic step
sequence over unrelated alphabets, which is the boundary the manuals draw for themselves. No readable text or key
appeared, nothing here was tested or scored, and no count was compared at 83, at 1,027, at the window lengths or at the
panel counts; the amendment to the reconciliation is stated in words in Stage 5b. The next useful step is to read the
Kryha cryptanalysis literature still behind paywalls — Konheim's Eurocrypt 82 chapter and Marks's 2011 *Cryptologia*
article — since those are the only bodies that would say whether a modern computational attack handles the improved
machine's unknown screw pattern.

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
- **Sacco, *Manuale di crittografia*** — further routes refused 2026-12-02: HathiTrust Bib API for OCLC 3013889 returns no
  records; OpenLibrary has no Italian or French edition; archive.org title searches for the Italian and French titles
  return nothing; the 2019 Italian reprint (Apogeo, ISBN 9788850317066) is a commercial ebook; Bonavoglia's publications
  page renders as an empty table. Not bypassed.
- **Callimahos, "Q.E.D."** — the NSA portal copy at `nsa.gov/.../tech-journals/qed.pdf` returns HTTP 403; the Black Vault
  FOIA mirror was used instead.
- **Konheim, "Cryptanalysis of a Kryha Machine", Eurocrypt 82 (LNCS 149, pp. 49–64)** — paywalled at Springer; the IBM
  Research record's abstract was read (two rings, a 52-slot inner ring carrying the permutation, a pin wheel of κ stops
  controlling the rotation, "an example of the cryptanalysis of a Kryha machine is presented"), no method. Not bypassed.
- **Marks, "Operational Use and Cryptanalysis of the Kryha Cipher Machine", *Cryptologia* 35(2) 2011** — paywalled; the
  abstract and the publisher's footnote text were read, including "the variable Kryha control wheel has 26 segments,
  resulting in a total period of 676 steps" and the note that Konheim's sample problem was produced by simulation rather
  than on a machine.
- **Lasry, "Analysis of a late 19th century French cipher created by Major Josse", *Cryptologia* 47(1) 2023** — open
  access in principle, but the publisher served a Cloudflare interstitial. The abstract and §3.3 were read from the search
  result's excerpt only: the isomorph definition ("X and Y are isomorphic ... provided that, for any Y_i = Y_j if-and-only-if
  X_i = X_j"), the statement that "working with isomorphs was historically the primary codebreaking technique against
  auto-key cipher systems", and a simulated-annealing attack recovering key and plaintext from 75 letters. Not counted as
  a full read; not bypassed.
- **Deavours, "Analysis of the Hebern Cryptograph Using Isomorphs", *Cryptologia* 1(3) 1977**; **Deavours and Kruh,
  *Machine Cryptography and Modern Cryptanalysis* (1985), ch. IV "2 Hours, 41 Minutes"**; **Kruh, "The Kryha Liliput",
  *Cryptologia* 9 (1985)**; **Schmeh, "Alexander von Kryha and His Encryption Machines", *Cryptologia* 34(4) 2010** —
  titles and citation contexts only; none reachable.
- ***Military Cryptanalytics* III, printed pp. 202–221** — withheld in the released PDF under FOIA exemptions (b)(1) and
  (b)(3); the improved model's own worked analysis is in that gap.
- **Friedman, *Advanced Military Cryptography*, 2nd (1943) edition, progressive-alphabet chapter** — the archive.org OCR
  copy (item 41760779079990, 52,818 bytes) contains no occurrence of "progressive", "isomorph" or "Kryha"; the OCR is
  partial and the chapter is not in it. Not counted.

## Session 3 · continuation reading, 15:00–15:4x UTC

This session re-read nothing already in the note. It went back to the three places the earlier sessions named but had
not settled — the progressive chapter of the Army course text, the unrelated-alphabet chapter of *Military
Cryptanalytics* II, and the Sacco routes — and it added one Italian contemporary. `date -u` stamps: 14:59:39, 15:00:28,
15:05:21, 15:07:11 (screen and fetch, `archive.org` metadata queries, dblp/IACR/HAL/Semantic Scholar/OpenAlex queries),
then reading from about 15:05 to 15:20, writing from about 15:20 to close.

| interval (UTC) | activity | measured minutes |
|---|---|---|
| 14:59:39 – 15:05:21 | resume: `git log`, re-read of this note, `RESEARCH_STATE.md`, grep screen, archive.org metadata queries, first fetches | screen/fetch 5 |
| 15:05:21 – 15:12:07 | **reading**: *Advanced Military Cryptography* §§41–45; keyword screens of the 1935 edition, TM 11-485, MC Part 4, ST 165; *Military Cryptanalytics* II §§75–79 | **reading 6**, screen 1 |
| 15:12:07 – 15:16:16 | **reading**: Zanotti 1928 (the "complicazioni" chapter and the decryption chapter that credits Sacco); Bonavoglia's 1935–1946 chronology page | **4** |
| 15:16:16 – 15:26 | **reading**: Lanaki Lectures 10, 11, 12 and 15 (classification, Kasiski worked case, decimation and the coprime interval, unknown-alphabet caveat) | **8** |
| 15:26 – close | **writing**: this section, three tables, Stage 5d, summary, found-not-read, receipts and pending rows | **6** |

Session 3 therefore contributes about **18 reading minutes and 6 writing minutes**; cumulatively the step is about
**59 reading minutes and 35 writing minutes**, with screen, fetch and checks making up the rest of the wall clock from
13:54 to close. A fourth session (15:27–15:35, below) added about **4 reading minutes and 4 writing minutes**. The
whole step is therefore about **63 reading minutes and 39 writing minutes** of measured time inside a wall clock of
about 100 minutes from 13:54:58 to close, well under the 180-minute hard limit. **The 120-minute reading floor was not
reached**; the continuation's own binding mark was 15:44 UTC, and the shortfall is reported rather than padded: the
remaining candidate bodies were refused at the provider (Sacco's manual in every edition and language, Konheim, Marks,
Schmeh, Deavours, Candela 1946) or keyword-screened and found to contain nothing on this line (TM 11-485, MC Part 4,
ST 165, the 1935 *Advanced Military Cryptography*'s cryptanalysis sections, Lanaki Lectures 12, 14, 16–18), and every
modern isomorph-statistics route tried in session 4 (arXiv API twice, OpenAlex, Semantic Scholar, dblp, IACR eprint,
archive.org creator/title/full-text queries for Candela) answered empty, HTTP 429 or a challenge page.

### Stage 7 · The aperiodic step is a *keyed schedule*: Friedman, *Advanced Military Cryptography* (1943), §§41–45

This body is **already credited** (S2134-60 read §§61–64 of the same edition; S2244-29 read §§46, 60–67; S2160-38 read
the 1935 edition's §V), so its progressive chapter is a **later section of a credited body**: facts may count, **no new
source row and no counted item**. The earlier session's copy of this edition (item `41760779079990`, 52,818 bytes of OCR)
lacked the chapter; a second copy of the same edition (item `41760679079981`, 265,860 bytes) has it, and the chapter is
read here for the first time.

What it contains. §41a–b: the alphabets are used "one after the other in progression"; the displacement "may occur after
every 2, 3, 4 . . . letters, as prearranged"; and "the displacement may, however, be more complicated than this, and may
occur after a constantly varying number of letters has been enciphered, whereupon periodicity is suppressed." §41d gives
the fully keyed form: "a set of 100 random-mixed cipher alphabets, each accompanied by a designating number from 00 to
99, and a set of numerical keys composed of randomized sequences of numbers from 00 to 99", with indicators "inserted in
the text of the cryptogram". §§43–44 name the two suppression schemes — variable-length groupings of the plaintext, and
an interrupted key — and §44e adds a construction the other manuals do not print: the interruption schedule may be "the
sequence of numbers given by reducing an incommensurate fraction to decimals", 1/7 giving 142857 142857…, with an
indicator letter naming the fraction. §45 repeats the sentence already quoted at S2244-29 ("mechanical cryptographs, by
their very nature, can hardly avoid being cyclic in operation") and adds nothing.

Why it matters. In this course the *arbitrary* step sequence is never something to be recovered; it is the key. The
classical aperiodic constructions are schedules — a numeric key sequence, an interruption rule, a decimal expansion —
chosen by the encipherer and carried by an indicator. That is the precise sense in which "the step list" is a key
quantity and not a ciphertext property, and it is what the Hitt/Kryha cases read past only because the machine fixed the
schedule in advance.

### Stage 4d · A worked attack on *unrelated random* alphabets: *Military Cryptanalytics* II, ch. X §§75–79

Later sections of credited **S2136-2** (§74, §78 and §88 were read at 2136/2228), so **supporting, not counted**.

§75 lists the four ways N unrelated alphabets may be used: one sequence from one starting point; one sequence with
different starting points; "all of the alphabets are used, but in a different order"; or "only a selection ... the number
and order of which are determined or controlled by a specific key." The last two are the aperiodic cases, and again the
order is key material.

§77 is a full worked case, and it complicates the boundary stated at Stage 5. The machine ("ZEN-40" in the exercise) has
25 **reciprocal, nonrelated, Porta-type** alphabets plus a plugboard that (1) fixes two 13-letter families, (2) "changes
the identity of the letters in the internally-wired matrix into isomorphic equivalents of the rows of the matrix", and
(3) permutes the rows. Solution starts "with a small volume of traffic ... as a polyalphabetic substitution cipher with 25
nonrelated alphabets"; the analyst builds a "sequence reconstruction matrix" from indicators, then uses reciprocity and
the family partition. Across cryptoperiods §77e states that the new rows show "a simple substitution of the letters in a
row (i.e., preserving the idiosyncratic pattern and thus isomorphic to the original row)" plus a permutation of rows — so
the isomorph relation survives a change of *every letter identity*. §77h then runs a crib: a message suspected of opening
REFERENCE YOUR MESSAGE is cross-equated between two key periods, the recovered families reject a wrong guess outright
("the next word of the crib is not 'HUMBER', since the 22d letter ... cannot represent Up because D and U are in the same
family"), and the method's author is credited in a footnote to William E. May.

The documented limits are §77h's own: the matrix "has been only partially reconstructed, so ... none is found" when a
required value lies in a gap, and §79a–b: with an *unknown* plain component the tables "would have to be compiled for 600
different distributions", solution "would be greatly complicated", "even in a cryptosystem employing random cipher
alphabets, maximum security is attained when the plain component is also a random sequence", and machine methods risk
"too many acceptable 'good answers'". §77b also names a "progressive alphabet digraphic system with a period of 26
digraphs" produced by advancing two coordinate strips one step at a time — a progressive system whose unit is a digraph.

What this changes. Stage 5's boundary ("unrelated alphabets stop the chain inside the relabelling class") holds for
alphabets with no shared structure, but the manuals' own worked example shows the isomorph/symmetry route reviving
whenever *some* invariant survives the relabelling — here reciprocity, a fixed family partition, and row isomorphism
imposed by a plugboard. The requirement is therefore not "shifted copies of one component" but "one preserved relation
between the alphabets, plus a cycle/indicator, plus a crib or format".

### Stage 3c · Sacco, third pass: the routes are exhausted, and one Italian contemporary

Negative route rows, all 2026-12-02: `archive.org` creator search `creator:("Sacco, Luigi")` returns 14 items, of which
13 are the eighteenth-century vaccination physician Luigi Sacco (1769–1836) and the fourteenth is the lending-restricted
1977 *Manual of Cryptography*; title searches for *Nozioni di crittografia* and *Rivista di crittografia* return nothing;
HAL returns 0 records for the Josse material; dblp and the IACR eprint search return only lattice isomorphism, which is
unrelated; OpenAlex and Semantic Scholar answered HTTP 429 to every query. The `nsa-friedman` metadata index holds only
four hits for Sacco/progressive/Kryha, three of them already in this note.

The one new readable body is **Zanotti, *Crittografia: le scritture segrete* (Milan, 1928)**, an Italian encipherment
handbook of Sacco's generation, and it is the closest thing to a published account of Sacco's decryption work that any
public route offered. Two passages matter.

**(a) The attribution.** In the decryption chapter Zanotti writes: "Nel campo della decrittazione il Sacco ha compiuto
studi di una sorprendente acutezza e ha trovato ed esposto metodi che nessun crittologo aveva mai intuito", and then,
after naming the classical authors of polyalphabetic solution — "i crittologi Kasiski, Kerckhoffs, Valerio e Bazeries"
— he says of the principles he is about to set out: "sono in massima parte frutto degli studi del Sacco". A contemporary
Italian handbook therefore credits Sacco with published decryption methods and presents its own summary of them as
largely his.

**(b) The method, as the secondary source states it.** The principles given are the classical periodic ones: "(a) in
qualsiasi testo cifrato poligrammi ... sono derivati da gruppi simili di lettere, cifrati con lo stesso alfabeto; (b) il
numero delle lettere cifrate, contenuto nell'intervallo tra due poligrammi simili, è un multiplo del numero delle lettere
della chiave", so that the common divisor of those intervals gives the key length; with several cryptograms under the
same key the texts are aligned and each column is read as a monoalphabetic distribution. The limits are stated in the
same breath: if the alphabets are all derived from the regular one "la decrittazione diviene molto facile"; if they are
"trasposti" and the keys carefully complicated "la decrittazione si presenta più ardua ed occorre un forte numero di
crittogrammi"; and the full reconstruction of key and alphabets is declined as beyond the manual's scope.

**(c) The design doctrine.** The encipherment chapter "Complicazioni dei sistemi polialfabetici" adds that as soon as
the deciphering methods were published two remedies were adopted: "l'uso di alfabeti più complicati e non derivati l'uno
dall'altro" and "l'impiego di chiavi di ciframento molto lunghe", with long keys built from a mnemonic via a numeric
series or from a transposition of repeated alphabets.

So the Sacco third of F2228-23 is not quite empty after all: an Italian contemporary credits him with decryption methods
for polyalphabetic systems, and the summary of those methods that the contemporary prints is the Kasiski-type key-length
and column method, with the explicit proviso that underived alphabets make it much harder and demand much more traffic.
That is a **secondary** account, not the manual, and it describes periodic polyalphabetic systems, not an irregular
per-position step list.

One more biographical detail is worth recording because it bears on the family, not on a method: Bonavoglia's
chronology page for 1935–1946 states that Sacco, "con la guerra ... riprese anche le sue ricerche in campo crittografico.
Era ormai l'epoca delle macchine crittografiche ... e Luigi Sacco ne progettò una basata su un sistema di catene piuttosto
che di ingranaggi", patented in 1941, of which one example was built by the Nistri works and then lost. A machine of
"chains rather than gears" is a progressive-alphabet device by construction, which fits the Zanotti attribution: Sacco's
cryptologic reputation in the 1920s–1940s rested on decryption methods and on a chain-driven cipher machine, not on a
published attack specific to irregular stepping.

### Stage 6b · The taxonomy's own course: Lanaki, Lectures 10 and 15

The course that supplied F2228-23 was keyword-screened across its other lessons (10–12, 14–18 fetched and searched for
"Sacco", "Kryha", "isomorph"). Three lessons add facts on this line.

**Lecture 10** prints the course's own classification, and it settles what "irregular" means there: polyalphabetic
systems are either periodic or non-periodic, and under the periodic head come "(1) Multiple Alphabet Ciphers ... (2)
Progressive Alphabet Ciphers in which a primary cipher alphabet and its 25 secondary alphabets are used either in regular
succession, sliding the components one letter at a time, or in irregular order according to a prearranged shift." The
course therefore files the irregular progressive cipher under **periodic**: its irregularity is a prearranged shift
pattern, not an absence of a cycle. That is the class F2228-23's row belongs to, and it is narrower than "any progressive
cipher with arbitrary steps".

**Lecture 15**, "Statistical Attacks", is a caveat the taxonomy row omits: for an unknown cipher alphabet, "Data for
solution by indirect symmetry by detection of isomorphs cannot be expected, for isomorphs may not be produced by the
system." Solution is then reached "only if there is sufficient text to permit analysis of columns for superimposition
diagram", with a stated volume — "Each column requires 15 - 20 letters minimum" — after which indirect symmetry comes
into play and similar columns may be merged by the cross-product test. The same lecture states the uniqueness condition
for a never-repeating key: "No method of attack will solve this because the system is not uniquely solvable", and notes
that the problem becomes defined when the running key is intelligible text, is reused across messages, or is the product
of shorter cyclic keys. Lecture 15 also cites Rosario Candela's *Isomorphism and Its Application in Cryptanalytics*
(Cardanus Press, 1946), the one monograph devoted to the method; it is not on archive.org and was not reachable.

**Lecture 11**, "Cryptanalysis of Viggy's Family", shows the mechanics of the method Zanotti attributes to Sacco, and the
ambiguity that goes with them. The three steps are: determine the period, consolidate the multiple-alphabet distributions
into monoalphabetic ones, then solve those. Period-finding is Kasiski's: tabulate ciphertext repetitions with their
deltas and factor them — a worked 140-letter example gives BG 29, RM 45, KA 53, MR 77, QA 39, VQ 17, AZ 40, AT 26,
UV 31, EK 9, KES 10, SQ 4, pointing to "either 5 or 10", and the lecture resolves it by a stated practice: "Practice
dictates that the larger number is the proper." Where no patent repetition exists, the lecture substitutes a
position tally and a possibilities matrix, factoring every combination for the highest probable common factor. So the
classical method's output is a *period* — and a heuristic choice among divisors — from which columns follow; it does not
read off a per-position step value, and its ambiguity is resolved by convention rather than by evidence.

**Lecture 12**, "Cryptanalysis of Viggy's Extended Family", states what the isomorph/indirect-symmetry route can and
cannot deliver once the chains are closed. Decimation — "a process of selection and derivation of a sequence of
equivalent components according to some fixed interval" — turns an equivalent primary component into the latent original,
but only conditionally: "any displacement interval which has a factor in common with the number of letters in the primary
sequence will yield a secondary alphabet from which no complete chain of 26 equivalents can be derived"; even intervals
give "half chains or 13 letter chains"; components sliding in opposite directions act like the 13 interval; and "only
12 /26 alphabets will yield a complete equivalent primary component". The original keyword sequence is then recovered
only by guessing three letters that look sequent and chaining at the matching interval. So the classical yield is an
*equivalent* component plus a decimation analysis, and the naming of the original is a keyword-recognition step, not part
of the cipher-text attack.

### Stage 5d · Reconciliation, final

**F2228-23 is not supported as a worked method, but it is not entirely empty either, and it is narrower than it looks.**
The *Manuale* has no readable copy on any public route and the 1958 extract has no progressive content, so the primary
stays unread. What does exist is a **secondary** attribution: Zanotti (1928) says Sacco "ha trovato ed esposto metodi che
nessun crittologo aveva mai intuito", presents his own summary of the polyalphabetic solution principles as "in massima
parte frutto degli studi del Sacco", and states those principles as the Kasiski-type key-length and column method with the
proviso that underived alphabets make decryption much harder and demand much more traffic. That is a method for *periodic
polyalphabetic* systems, not for an irregular per-position step sequence, and it is a summary, not the manual. The course
that supplied the row also files "irregular order according to a prearranged shift" under its **periodic** head, so the
family the row names is a cyclic irregular progression, not an aperiodic one. So the Sacco third points at a real body of
decryption work, but nothing reachable describes a Sacco method for irregular progressive alphabets specifically; the row
remains a bare citation for that family.

The other two thirds name real methods, and their requirements are now read from worked cases rather than inferred: a
preserved relation among the alphabets, a cycle or indicator or known start, and either a crib/format or enough traffic
per alphabet.

**On the eyes' eighteen windows and 246 aligned pairs — in words, unevaluated.** A relabelled match is an isomorph, so
the windows already satisfy the classical supply condition. What the methods then need, and what the record does not
have, is (i) a preserved relation between the alphabets beyond the window pattern itself — a reciprocity, a family
partition, a fixed row-isomorphism, or shifted copies of one component; (ii) a cycle length, step pattern, indicator or
restart anchor; and (iii) for the naming step, either volume per alphabet or a probable word whose interval pattern fits
a window. Nothing here is compared at 83, at 1,027, at the window lengths or at the panel counts; no test, script, score
or fit was made.

## Sources (session 3 additions)

| # | Source | What it is | Fresh or already credited |
|---|---|---|---|
| S2257-25 | [Friedman, *Advanced Military Cryptography*, Special Text No. 166, 1943 edition](https://archive.org/details/41760679079981) | Complete OCR of the edition whose other copy lacked the progressive chapter; §§41–45 read | later sections of credited **S2134-60** / **S2244-29**; no new row |
| S2257-26 | [Callimahos and Friedman, *Military Cryptanalytics* II, second section, ch. X §§75–79](https://archive.org/details/41751589079090) | Unrelated-alphabet systems, the ZEN-40 worked case, and the limits of §79 | later sections of credited **S2136-2**; no new row |
| S2257-27 | [Zanotti, *Crittografia: le scritture segrete* (Milan, 1928)](https://archive.org/details/8-comunicazioni-militari-military-communications) | Italian encipherment handbook; chapter on complicating polyalphabetic systems, and the decryption chapter that credits Sacco | **new** |
| S2257-28 | [Kryha traffic correspondence from London, REF ID A72600](https://archive.org/details/41781389082044) | Routing slip and garbled cable on Spanish Kryha traffic | **new**, negative: no method |
| S2257-29 | [Bonavoglia, "1935–1946 tra radar e macchine cifranti"](http://luigi.sacco.crittologia.eu/1935_generale.html) | Chronology page on Sacco's later career, including his 1941 chain-based cipher machine | **new**, background |
| S2257-30 | [Lanaki, ACA Classical Cryptography Course, Lecture 15, "Statistical Attacks"](https://www.cryptogram.org/downloads/LANAKI%20Crypto%20Lessons/LESSON15.pdf) | The lecture that states the volume requirement and the isomorph caveat for unknown alphabets; cites Candela 1946 | **new** |
| S2257-31 | [Lanaki, ACA Classical Cryptography Course, Lecture 10, "Polyalphabetic Substitution Systems I"](https://www.cryptogram.org/downloads/LANAKI%20Crypto%20Lessons/LESSON10.pdf) | The course's own classification, which files irregular progressive ciphers under the periodic head | **new** |
| S2257-32 | [Lanaki, ACA Classical Cryptography Course, Lecture 11, "Cryptanalysis of Viggy's Family"](https://www.cryptogram.org/downloads/LANAKI%20Crypto%20Lessons/LESSON11.pdf) | Worked Kasiski period-finding with deltas, factors and the divisor ambiguity | **new** |
| S2257-33 | [Lanaki, ACA Classical Cryptography Course, Lecture 12, "Cryptanalysis of Viggy's Extended Family"](https://www.cryptogram.org/downloads/LANAKI%20Crypto%20Lessons/LESSON12.pdf) | Decimation, half chains, and Friedman's coprime-interval rule for complete equivalent components | **new** |
| — | Lanaki Lectures 10–12, 14, 16–18 | Keyword-screened only: "Sacco" occurs in the shared bibliography, no Kryha material, no additional isomorph statement | not counted |
| — | Friedman, *Advanced Military Cryptography*, 1935 edition (item `41760719079986`) | Checked for an isomorph section: 6 occurrences of "progressi…", 0 of "isomorph" | not counted; no isomorph material |
| — | *Elementary Military Cryptography*, Special Text No. 165 (1935) | Keyword-screened: 0 occurrences of "progressive", "isomorph", "idiomorph" | not counted |

## Information (session 3 additions)

| # | Source | Fact | Why it matters |
|---|---|---|---|
| F2257-37 | S2257-25, §41a–d *(supporting, not counted)* | "The displacement may ... occur after a constantly varying number of letters ... whereupon periodicity is suppressed"; the fully keyed form is 100 numbered random alphabets with a randomised numeric key sequence from 00–99 and indicators inside the cryptogram. | The classical aperiodic step sequence is key material carried by an indicator, not a property recoverable from the text. |
| F2257-38 | S2257-25, §43–44e *(supporting)* | Periodicity is suppressed either by variable-length plaintext groupings or by interrupting the key; the interruption schedule can be "the sequence of numbers given by reducing an incommensurate fraction to decimals", 1/7 → 142857…, named by an indicator letter. | A reproducible, low-complexity generator for an aperiodic schedule — the construction a keyed-step hypothesis would have to imitate. |
| F2257-39 | S2257-26, §77b–e *(supporting)* | 25 reciprocal nonrelated Porta-type alphabets with a plugboard that makes rows "isomorphic equivalents"; across cryptoperiods rows show "a simple substitution of the letters in a row (i.e., preserving the idiosyncratic pattern and thus isomorphic to the original row)" plus a row permutation. | Shows the isomorph relation surviving a total change of letter identity, provided one structural invariant is preserved. |
| F2257-40 | S2257-26, §77d–h *(supporting)* | Solution builds a "sequence reconstruction matrix" from indicators; a crib cross-equated between two key periods yields letter families that reject a wrong word outright ("the 22d letter ... cannot represent Up because D and U are in the same family"); where the matrix is partial, "none is found". | A worked crib attack on unrelated random alphabets, with its rejection rule and its failure mode. |
| F2257-41 | S2257-26, §79a–b *(supporting)* | With an unknown plain component 600 distributions would have to be compiled, solution "would be greatly complicated", maximum security needs "the plain component ... also a random sequence", and machine search risks "too many acceptable 'good answers'". | The manuals' own statement of the cost of unrelated alphabets and of the false-positive risk in machine attack. |
| F2257-42 | S2257-26, §77b *(supporting)* | Advancing two coordinate strips of a 26×26 table one step at a time yields "a progressive alphabet digraphic system with a period of 26 digraphs". | A classical progressive construction whose unit is a digraph, relevant to the dinome reading of the eyes' labels. |
| F2257-43 | S2257-27 | In 1928 Italian practice, once the deciphering methods were published, the two remedies adopted were "l'uso di alfabeti più complicati e non derivati l'uno dall'altro" and "l'impiego di chiavi di ciframento molto lunghe", the long keys generated from a mnemonic by a numeric series or by transposing repeated alphabets. | Background, not counted: a contemporary Italian statement of the same doctrine — underived alphabets plus a long keyed schedule are the countermeasure to a known solution method. |
| F2257-44 | S2257-28 | A London routing slip and cable about Spanish Kryha traffic; the readable fragments concern British and American exploitation of Spanish diplomatic traffic; no method is described. | Background, not counted: the operational correspondence adds no technique beyond the working papers already read. |
| F2257-45 | route rows, Stage 3c | `archive.org` `creator:("Sacco, Luigi")` returns 13 items by the physician (1769–1836) and the restricted 1977 *Manual*; no Italian edition of the cryptographer's manual is digitised there. | Route negative, not counted: explains why the "Sacco's solution" citation cannot be closed from the author's own works on any public route. |
| F2257-46 | S2257-27 | "Nel campo della decrittazione il Sacco ha compiuto studi di una sorprendente acutezza e ha trovato ed esposto metodi che nessun crittologo aveva mai intuito"; of the principles that follow, "sono in massima parte frutto degli studi del Sacco". | The only public secondary attribution of a *method* to Sacco: a 1928 Italian handbook credits him with decryption methods and presents its summary as largely his. |
| F2257-47 | S2257-27 | The stated principles are periodic ones: repeated polygrams come from the same alphabet, and the letter intervals between them are multiples of the key length, whose common divisor gives that length; several cryptograms under one key are aligned and columns read monoalphabetically. Limits: derived alphabets decrypt "molto facile", underived alphabets "più ardua" and need "un forte numero di crittogrammi"; full key and alphabet reconstruction is declined as beyond the manual. | This is what the reachable secondary literature calls Sacco's decryption method, and it recovers key length and alphabet order, not an irregular per-position step sequence. |
| F2257-48 | S2257-29 | Sacco "progettò una basata su un sistema di catene piuttosto che di ingranaggi", patented 1941, one example built by the Nistri works and lost. | Background, not counted: Sacco did design a chain-driven (progressive) cipher machine, so his cryptologic work touches the family even though no attack of his on irregular stepping survives in reach. |
| F2257-49 | S2257-30 | For an unknown cipher alphabet, "Data for solution by indirect symmetry by detection of isomorphs cannot be expected, for isomorphs may not be produced by the system"; solution needs "sufficient text to permit analysis of columns for superimposition diagram"; "Each column requires 15 - 20 letters minimum"; then indirect symmetry and cross-product column merging apply. | A worked course's own volume requirement for the unknown-alphabet case, and its caveat that the isomorph supply is not guaranteed — both absent from the taxonomy row that sent the record here. |
| F2257-50 | S2257-30 | Of a never-repeating random key: "No method of attack will solve this because the system is not uniquely solvable"; the problem "is better defined when the running key constitutes intelligent text, or if it is used to encipher more than one message, or if it is the secondary result of the interaction of two or more short primary keys which go thru cycles". | Merged with F2257-49 (same lecture, same point): states the uniqueness condition under which any attack on a keyed schedule can succeed — reuse, intelligibility, or a cyclic generator — which is exactly the structure the worked Kryha cases exploit. |
| F2257-51 | S2257-31 | "Polyalphabetic substitution systems consists of two general types; periodic and non-periodic"; under the periodic head, "Progressive Alphabet Ciphers in which a primary cipher alphabet and its 25 secondary alphabets are used either in regular succession, sliding the components one letter at a time, or in irregular order according to a prearranged shift". | The row F2228-23 belongs to a class the course itself files as periodic, with irregularity meaning a prearranged shift pattern — narrower than a progressive cipher with arbitrary, aperiodic steps. |
| F2257-53 | S2257-33 | Decimation derives "a sequence of equivalent components according to some fixed interval"; "any displacement interval which has a factor in common with the number of letters in the primary sequence will yield a secondary alphabet from which no complete chain of 26 equivalents can be derived"; even intervals give "half chains or 13 letter chains"; opposite-direction sliding acts like 13; the original keyword is then found by guessing three sequent letters and chaining. | Fixes the isomorph family's actual yield: an equivalent component plus a decimation analysis, with the original recovered only by keyword recognition — the same relabelling boundary the record already met, now with the arithmetic condition attached. |
| F2257-52 | S2257-32 | The three-step periodic solution: find the period, consolidate distributions, solve monoalphabetically; in the worked 140-letter example the repetition deltas (29, 45, 53, 77, 39, 17, 40, 26, 31, 9, 10, 4) point to "either 5 or 10", resolved by "Practice dictates that the larger number is the proper"; with no patent repeats, a position tally and possibilities matrix replace factoring. | Merged with F2257-47 (same method's mechanics, different body): shows the method's actual yield (a period, plus a heuristic among its divisors) and that its ambiguities are settled by convention, not evidence. |

**Counting.** The table has 52 rows, but the counted total is **25**, the cap for the step: 17 rows are marked
*supporting* (later sections of bodies credited at 2132/2136/2214/2228/2244/2254), 4 are marked *background* or
*route negative* (F2257-43, -44, -45, -48), and seven rows are absorbed as restatements — F2257-6 and -8 into F2257-5 (the
Sacco bibliography), -12 and -14 into F2257-10 (the machine's stepping and its reputation), -30 into F2257-13 (the cost
of the 1933/1930 attacks), -50 into F2257-49 (the uniqueness point), and -52 into F2257-47 (the method's mechanics). No row was deleted; the
count is a counting decision, not an edit of the evidence.

## Ideas (session 3 additions, unrun)

| # | Idea | Prediction | Cost |
|---|---|---|---|
| I2257-14 | If the eyes' alphabets preserve an invariant across windows beyond the window's own equality pattern (a reciprocity, a fixed family partition, or a fixed relabelling between windows), then the implication sets built from different window pairs must intersect non-trivially. | A non-empty common implication set surviving all window pairs; a matched shuffle gives none. | 2 h, bookkeeping with matched nulls |
| I2257-15 | If the step schedule is a keyed generator of the AMC §41d/§44e kind (numeric key sequence, interruption rule, or decimal expansion), the window offsets should reproduce one declared generator's output better than chance. | One generator in a declared menu matches the offset multiset; a uniform random schedule is the null. | 1–2 h, bookkeeping only |
| I2257-16 | If a plugboard-style relabelling (MCA §77e) holds between two cryptoperiods, then the composed alignment map between two windows is an involution on the used glyphs. | At least one window pair yields an involutive alignment; a non-involutive map under the declared convention refutes it. | 1 h, bookkeeping |

## Session 3 summary (whole step, five lines)

Three sessions of reading tested the record's taxonomy row and found the row itself to be a lecturer's three-word
annotation with a bibliography pointer: Sacco's 1947 manual has no readable copy on any public route, and the only
downloadable Sacco text is a 1958 historical extract with no progressive content, so the primary stays unread. The
closest reachable secondary, an Italian handbook of 1928, credits Sacco with decryption methods and states them as the
Kasiski-type key-length and column method, explicitly harder on underived alphabets and needing much more traffic — a
method for periodic polyalphabetic systems, not for an irregular per-position step sequence; the course that supplied
the taxonomy row files "irregular order according to a prearranged shift" under its periodic head and warns that
isomorphs "may not be produced by the system". The other two thirds are
real methods, read from worked cases: isomorph chaining recovers an equivalent component from two or three copies of a
passage of fair length, and the machine attacks (Hitt 1929/1930, a 1942 Kryha paper, Callimahos 1973 and 1977) recover
the component, the selector position and the step sequence itself, while a worked unrelated-alphabet case (MCA §77) shows
the isomorph relation surviving a total change of letter identity when a structural invariant remains. What all of them
need is a preserved relation among the alphabets, a cycle or indicator or known start, and a crib, format or enough
traffic per alphabet; the aperiodic case with underived alphabets is treated by the manuals as a keyed schedule (100
numbered alphabets, a numeric key sequence, an interruption rule, a decimal expansion) rather than as something recovered
from the text. No readable text or key appeared, nothing was tested or scored, and no comparison was made at 83, at
1,027, at the window lengths or at the panel counts; the next useful reading is the 1935 course text's own cryptanalysis
sections, which the 1943 OCR lacks.

## Found, not read (session 3 additions)

- **Kryha traffic correspondence from London (REF ID A72600)** — read as a routing slip; the cable text is too garbled
  to quote beyond its subject.
- **Zanotti, *Crittografia* (1928)** — read only the chapter on complicating polyalphabetic systems and the surrounding
  encipherment material; the decipherment chapters were not read.
- **TM 11-485, *Advanced Military Cryptography* (1944)** — fetched (254,266 bytes) and keyword-screened: one occurrence
  of "progressive", none of "isomorph"; not read as a body.
- **Military Cryptanalysis, Part 4 (1941)** — fetched (550,516 bytes) and keyword-screened: two occurrences of
  "progressive", none of "isomorph"; not read as a body.
- **Special Text No. 165, *Elementary Military Cryptography* (1935)** — fetched (211,609 bytes) and keyword-screened:
  no occurrence of "progressive", "isomorph" or "idiomorph"; not read as a body.
- **Sacco, *Manuale di crittografia*, 4th Italian edition, ed. Bonavoglia (Apogeo, 2014)** — named in the archive item's
  description as a recommended work deliberately not included for copyright; not read, no bypass attempted.

- **Candela, *Isomorphism and Its Application in Cryptanalytics* (Cardanus Press, 1946)** — cited by Lanaki Lecture 15;
  archive.org creator and title searches return nothing. The one monograph on the method; not read.
- **Lanaki Lectures 10–12, 14, 16–18** — fetched and keyword-screened only; no Kryha material and no further isomorph
  statement beyond the shared bibliography.

**Session 6 additions to this list.**

- ***Military Cryptanalysis*, Part IV (1941)** — screened at its two "progression" passages only (its §§23 and 39,
  transposition identical beginnings/endings and ADFGVX); zero occurrences of "isomorph" in the volume. Not read as a
  body, no row.
- **TM 11-485 (1944), §41 and Section XII** — §41 "Progressive-alphabet systems" exists in the text layer only as a
  table-of-contents line, and Section XII is absent from the OCR (headings X, XI, XVI recoverable). The chapter's
  content is nevertheless not unread: the 1935 copy of the same work prints Section XII (§§59–61) and those paragraphs
  were read in session 4.

## Session 4 · continuation reading, 15:27–15:46 UTC

Fourth session; nothing already listed above was re-read. `date -u` stamps: 15:27:17 (resume), 15:28:37, 15:29:06,
15:30:14, 15:30:41, 15:31:24, 15:33:45, 15:33:57 (push). Route work (archive.org creator and full-text queries for
Candela, the arXiv API twice) and the reading occupied 15:27–15:31; writing, checks, commit and push ran 15:31–15:35.

| interval (UTC) | activity | measured minutes |
|---|---|---|
| 15:27:17 – 15:29 | resume: `git log -3`, re-read of this note; `RESEARCH_STATE.md` lane-2 corner; archive.org query for Candela; arXiv API query | screen/fetch 2 |
| 15:29 – 15:31 | **reading**: *Advanced Military Cryptography* (1935) §§41, 44e, 45 — the keyed 100-alphabet schedule, the 1/7 decimal interruption with its indicator letter, and the Wheatstone exception — and Section XII §§59–60, the Wheatstone dial described and worked (SEND AMMUNITION FORWARD), its variables and its strip equivalent | **4** |
| 15:31 – 15:35 | **writing**: this section, the two tables, Stage 8, the summary and the clock paragraph; checks, commit and push | 4 |

### Stage 8 · The one classical device whose progression is *text*-dependent: Wheatstone's dial (1935 course, §60)

Already-credited body: *Advanced Military Cryptography*, 1935 edition, item `41760719079986`, of which S2160-38 read
§V. Section XII §60 is a later section, so this is **supporting, not counted**.

§60a–f describes a four-inch dial with two concentric hands and two letter circles: an **outer circle of 27 characters**
("an extra character between the Z and the A") carrying the plain sequence, and an **inner circle of 26** in mixed order,
the keyword example being FRANCE → FBKSYRDLTZAGMUNHOVCIPWEJQX. The long hand is set on the plaintext letter each time
and the short hand advances with it, one space more per revolution because 27 ≠ 26, so the inner alphabet in force is a
function of how many revolutions have been made. Four variables are named: the outer sequence, the inner sequence, the
initial juxtaposition, and — the sentence that matters —

> "The exact composition of the text to be enciphered, since this will determine the number of revolutions of the long
> hand required to encipher a given number of letters of the message."

So the step here is not a key schedule at all: it is derived from where each plaintext letter sits on the dial, i.e.
from the plaintext itself. §60c also states the operating rule for doubles — "when a double letter occurs in the plain
text ... some infrequently used letter, such as Q, must be substituted for the second occurrence" — and §60f gives the
paper equivalent: two sliding strips, where "every time a [plaintext letter] is situated to the left of the preceding
one, he must displace the cipher component one interval to the left".

Why it matters for the record. This is the one classical irregular progressive system in the manuals read here whose
motion is *plaintext-driven* rather than key-driven, and the record's heaviest family is letter-dependent permutation.
It is also the device *Military Cryptanalytics* III §55a names as the contrast to the Kryha: isomorphs "at no consistent
factorable interval", no depth, "the kappa test would be inapplicable" (F2257-33). The 1935 course prints the device,
its variables and its strip equivalent, and offers **no attack at all** — §59 says only that "the principles upon which
certain of the more simple mechanical cryptographs have been based will be described". So the literature read here has a
worked attack for the *key-driven* irregular progression and none for the *text-driven* one.

### Session 4 route negatives (2026-12-02, nothing bypassed)

- **Candela, *Isomorphism and Its Application in Cryptanalytics* (1946)** — `archive.org` advancedsearch
  `title:(isomorphism) AND creator:(Candela)` returns 0; `"isomorphism" AND "cryptanalytics"` full-text returns 0. The
  one monograph on the method remains unread and unlocated on any public route.
- **Modern isomorph-statistics tools** — `export.arxiv.org` API returned an empty body on two queries
  (`all:"isomorph" AND all:"cryptanalysis"`, `abs:isomorph AND abs:cipher`); OpenAlex, Semantic Scholar, dblp and the
  IACR eprint search had already answered 429 or lattice-only material in session 3. One ACL Anthology id was tried and
  served an unrelated paper; the file was discarded, not counted. The modern corner therefore stays at the one paper
  already read (Carlson et al. 2021, S2257-24) plus the Lasry excerpt in "Found, not read".
- **The 1935 edition's cryptanalysis sections** — the keyword screen found 6 hits for "progressi…" and none for
  "isomorph"; §§41–45 and §60 are the only passages on this line, and both are now read.

## Sources (session 4 additions)

| # | Source | What it is | Fresh or already credited |
|---|---|---|---|
| S2257-34 | [Friedman, *Advanced Military Cryptography*, Special Text No. 166, 1935 edition](https://archive.org/details/41760719079986) | Complete OCR; §§41, 44e, 45 read in session 4 and Section XII §§59–60 (Wheatstone dial) | later sections of credited **S2160-38** (§V); facts only, no new row |

## Information (session 4 additions)

| # | Source | Fact | Why it matters |
|---|---|---|---|
| F2257-54 | S2257-34, §60a–f *(supporting, not counted)* | The Wheatstone dial: 27 outer characters, 26 inner in mixed order (FRANCE → FBKSYRDLTZAGMUNHOVCIPWEJQX), long hand set on each plaintext letter, short hand advancing one extra space per revolution; the four variables are the two sequences, the initial juxtaposition and "the exact composition of the text to be enciphered ... [which] will determine the number of revolutions"; doubles handled by substituting "some infrequently used letter, such as Q ... for the second occurrence"; the strip equivalent shifts the cipher component one interval whenever a plaintext letter lies left of the preceding one. | The one classical irregular progression whose step is derived from the plaintext rather than from a key, described and worked in full — and the family the record weights heaviest. |
| F2257-55 | S2257-34, §44e *(supporting, not counted)* | "The sequence of numbers given by reducing an incommensurate fraction to decimals ... the fraction [1/7] yields the sequence 142857142857 ... This fraction may be represented by the indicator letter H given as the initial letter of the cryptogram." The 1935 text is verbatim the 1943 §44e already quoted at F2257-38, so the keyed-schedule doctrine with indicator-initial convention predates 1943. | Dates the indicator-as-first-letter convention to at least 1935 — the convention that makes a shared opening glyph a schedule label rather than text. |
| F2257-56 | S2257-34, §59–60; S2257-22 §55a *(supporting, not counted)* | The 1935 course prints the Wheatstone device with its variables and offers no attack; §59 promises only that "the principles upon which certain of the more simple mechanical cryptographs have been based will be described". The 1977 diagnosis (F2257-33) explains why: its isomorphs sit "at no consistent factorable interval", so the κ and grille machinery does not apply. | The gap in the literature is now explicit: worked attacks exist for key-driven irregular progression, none for text-driven progression, and the manuals say why. |

## Ideas (session 4 additions, unrun)

| # | Idea | Prediction | Cost |
|---|---|---|---|
| I2257-17 | If the shared opening glyph is an *indicator* in the §44e convention ("the indicator letter ... given as the initial letter of the cryptogram"), then the nine bodies should decode under one declared schedule with that glyph treated as a label rather than text, and the schedule should be one a contemporaneous manual prints. | One declared schedule decodes all bodies with the opening glyph excluded; failure if no schedule in a declared menu yields coherent text, or if the bodies need different schedules despite the shared indicator. | 2 h, bookkeeping on a declared menu, no fitting |
| I2257-18 | If the encipherer used a device of the Wheatstone kind, where the step depends on the plaintext letter's position and doubles are replaced by an infrequent letter, then the plaintext behind a successful decode should contain *no* double letters while ciphertext doubles may occur, and the window-to-window alignment maps should be powers of one displacement. | Zero plaintext doubles in any recovered text, and every alignment map a power of a single generator; a non-involutive map outside that cyclic group refutes the device reading. | 2 h on synthetic plants first, then bookkeeping |

## Session 4 summary (whole step, five lines)

Across four sessions this step tested the record's taxonomy row and found it to be a lecturer's three-word annotation
with a bibliography pointer: Sacco's 1947 manual has no readable copy on any public route, and the only reachable
secondary attribution (Zanotti, 1928) describes the Kasiski-type periodic method, not a treatment of irregular
stepping. The other two thirds are real, read from worked cases: isomorph chaining recovers an equivalent component from
two or three copies of a passage, and the Kryha working papers (Hitt 1929/1930, a 1942 Navy paper, Callimahos 1973 and
1977) recover component, selector position and the step sequence itself — but always with a known or few-valued cycle,
one shared component and messages in one phase, and the aperiodic case is treated by the manuals as key material with an
indicator. The fourth session added the one classical device whose progression is derived from the plaintext rather than
from a key, Wheatstone's dial, described and worked in the 1935 course with its doubles rule and strip equivalent but
with no attack; the modern isomorph-statistics corner stayed closed (Candela unlocated, arXiv empty, one ACL id wrong and
discarded). Nothing was generated, fitted, scored or run, no readable text or key appeared, and nothing was compared at
83, at 1,027, at the window lengths or at the panel counts. The next useful reading is the Kryha cryptanalysis still
behind paywalls (Konheim, Eurocrypt 82; Marks, *Cryptologia* 2011), which is the only place that would say whether a
modern computational attack handles an unknown screw pattern.

## Session 5 · closeout, 15:34–15:39 UTC

Fifth session, resumed after a session that ended early. Nothing above was re-read. `date -u` stamps: 15:34:53 (resume),
15:36:41, 15:37:14, 15:37:38, 15:38 (writing close; commit `a7244c868`, 15:38:59 UTC). *(Correction, session 6: the
first version of this heading said the session ran to 15:44 and that the continuation's mark was reached here. It had
not been — the session's last stamp was 15:38:59 with `date -u` reading 15:39:35 at the next resume — and the heading
and the Clock paragraph below are corrected here rather than left standing; the mark was actually crossed in session 6
at 15:44:57.)* The session's work was confined to the one
corner lane 2's state file still names — modern isomorph-statistics tools — and every route tried answered empty, an
error, or only material already in the note. No new body was served, so **no source row and no counted information item
was added**; the step's counted tables stand as they are.

Routes tried, 2026-12-02, none bypassed:

- **HAL open archive, API** — `title_t:"Josse"` returned 31 records, all about the printer Josse Bade and none about
  Major Josse's cipher; `authFullName_t:"Lasry"` returned ten unrelated theses and papers. The open-access copy of Lasry
  2023 that the publisher's Cloudflare page hid is not deposited there.
- **arXiv API** — `abs:"isomorph" AND abs:"cipher"` returned an HTML 403 stub rather than an Atom feed, the second
  consecutive failure on this endpoint, so no listing was read.
- **OpenAlex works search** for "isomorphs cryptanalysis" returned no usable JSON body.
- **Semantic Scholar graph API** returned HTTP 429 ("Too Many Requests") at the shared address.
- **Cryptocellar's Kryha index** (the mirror that served Hitt's and the 1942 Navy paper) links only those documents,
  the Q.E.D. article, the patents and the photographs — all already read here — so the promised 1931 Navy *Initial
  Solution* brochure is not on that route either.
- **A residual file already in `generated/gather_2257/`** (`advmil.txt`, an Army extension-course text running past
  printed p. 691) was checked for a progressive chapter: one occurrence of the word, in an unrelated sentence about
  "progressing through more complex types". Not a body on this line; not counted.

**Clock, whole step.** The step began at **13:54:58 UTC**; session 5 closed at **15:38:59**, and session 6 carried the
clock to **15:45** (last reading stamp 15:44:57), so the continuation's **110-minute wall-clock mark (15:44:58) was
crossed in session 6**, not in session 5 as the first version of this paragraph claimed. The Mac never sleeps and no
interval was idle by intent. Measured totals across the six sessions are **about 66 minutes reading and about 40 minutes
writing**, with roughly 16 minutes of screen, fetch, route queries and checks — about 122 minutes of the 180-minute hard
limit. *(Bookkeeping correction, session 6: the per-session splits printed above were apportioned between checkpoints,
and the session-5 totals — 63 reading + 46 writing — summed to more than the 104 minutes elapsed at its close. The
whole-step figures here are the consistent set; the session-by-session splits remain approximate.)* **The 120-minute
reading floor was still not reached**, and the reason is now fully itemised: every unread body on the line was either
refused at the provider (Sacco's manual in all
editions and languages; Konheim; Marks; Schmeh; Deavours; Candela 1946; the 1931 Navy brochure; the withheld printed
pp. 202–221 of *Military Cryptanalytics* III) or answered empty/429 (arXiv, OpenAlex, Semantic Scholar, HAL), while the
bodies that were reachable on this line had already been read by sessions 1–4. Recording further chapters that decide no
named property would not meet the floor honestly, so the shortfall is reported.

**Session 5 summary (whole step, five lines).** The record's F2228-23 is a lecturer's three-word annotation of a borrowed
taxonomy with a bibliography pointer, not a method: Lanaki gives no inputs, no yield and no page reference, and the Sacco
third points at a 1947 manual whose only English form is lending-restricted and whose one downloadable text is a 1958
historical extract with no progressive content. The other two thirds are real and were read from worked cases: the
isomorph attack was mechanised in 1937 as a pattern-encoding and match search, and isomorph chaining returns an
*equivalent* cipher component from two or three copies of a passage, while the Kryha working papers recover component,
selector position and the irregular step sequence itself. Every worked step-sequence recovery needs a machine-type
invariant — one component shifted, a known or few-valued cycle, messages in one phase, and either the cycle or a format
crib — and the manuals treat the aperiodic, underived case as key material carried by an indicator. The one classical
device whose progression is plaintext-driven, Wheatstone's dial, is printed in full with a doubles rule and a strip
equivalent and with no attack at all, and no modern computational isomorph method was reachable on any open route. No
readable text or key appeared, nothing was generated, fitted, scored or run, and no count was compared at 83, at 1,027,
at the window lengths or at the panel counts.

## Session 6 · continuation reading, 15:39–15:45 UTC (the mark, measured this time)

Sixth session, resumed at **15:39:35** after a session that ended early; nothing already in this note was re-read. The
one residual body on the line was **TM 11-485, *Advanced Military Cryptography* (1944)** — the Second World War training
edition of the same title whose 1935 issue is S2257-34. Session 3 had fetched it and keyword-screened it but never read
it, so it is read here. It is a **later edition of a body already read in this step**, so it is recorded as a source row
and earns **no counted information item**; the 25-item count is unchanged. The comparison is the interesting part: the
1944 edition reprints the same passages with the same numbering, so the question is whether it *adds* an attack on the
text-driven device. It does not.

**Facts read** (paragraph numbers are the 1944 text's own):

- **§45, "Mechanical cryptographs in which periodicity is avoided":** "There are certain cryptographs which operate in
  such a manner that periodicity is avoided or suppressed. Some of them will be discussed in Section XII. Among them one
  of the most interesting is that invented by Sir Charles Wheatstone in 1867. As a rule, however, mechanical
  cryptographs, by their very nature, can hardly avoid being cyclic in operation, thus causing periodicity to be
  exhibited in the cryptograms." **This sentence is in all three printings** — 1935 (`amc1935.txt` l. 6126), 1943
  (`amc1943b.txt` l. 18558) and 1944 (`tm11485.txt` l. 9077) — so it is the course's standing general theorem on the
  line and not a new fact; it is the same diagnosis the 1977 volume gives from the other side (F2257-33).
- **§60, the Wheatstone cipher**, reprinted in the same terms as 1935 (27 outer characters with "an extra character
  between the Z and the A", 26 inner, FRANCE → FBKSYRDLTZAGMUNHOVCIPWEJQX, the two pivoted hands gaining a place per
  revolution, the doubles rule naming Q, the four variables including "(4) The exact composition of the text to be
  enciphered", and the strip equivalent). **No attack is printed here either**: §60 ends and §61 turns to the
  Jefferson/Bazeries device, exactly as in 1935.
- **§44e, the indicator convention, third dated printing:** "the fraction [1/7] yields the sequence 142857142857 ...
  This fraction may be represented by the indicator letter H given as the initial letter of the cryptogram" — verbatim
  with 1935 (S2257-34) and 1943 (S2257-25), which strengthens F2257-38/-55 from two printings to three. This is the one
  addition the 1944 edition makes to the note, and it is a reprinting rather than a new fact.
- **§61–62 and Section XIII, the Jefferson/Bazeries–M-94 line.** The M-94's 25 disks each carry "a completely
  disarranged alphabet", engaged by lugs and slots "in any desired relative positions"; §65b "The sequence in which the
  alphabet disks are assembled upon the shaft constitutes the key in this cipher system"; §66a derives that sequence from
  "a keyword or keyphrase ... following a simple, standardized procedure", worked through the phrase LAUNDRY and the
  numbered cross-section squares. §65a (broken OCR, read as): messages "cryptographed by the same sequence of alphabet
  disks [cannot] remain secure against solution by a well-organized cryptanalytic section for only a relatively short
  time", the maximum stated as "two or three days". Section XIII prints description, key setting, enciphering and
  deciphering **only** — no cryptanalysis paragraph.

**Route negatives this session, none bypassed:**

- **TM 11-485, Section XII** is absent from this file's text layer: only the headings X, XI and XVI are recoverable. The
  chapter is *not* a lost opportunity, though — the 1935 copy has SECTION XII at l. 7002 with its table of contents
  ("Preliminary remarks 59 / Wheatstone Cipher 60 / Jefferson Cipher 61"), and session 4 read exactly those two
  paragraphs (S2257-34, F2257-54/-56). The 1944 promise therefore points at a chapter already read, in an edition that
  reprints it unchanged.
- **TM 11-485, §41 "Progressive-alphabet systems"** is a table-of-contents line only: the word "progressive" occurs at
  that TOC line and in one unrelated sentence about "progressing through more complex types". The 1944 edition adds
  nothing to the 1943 §41–45 already read.
- ***Military Cryptanalysis*, Part IV (1941)** (fetched in session 3, keyword-screened only) was checked for its
  "progression" passages at its §§23 and 39: both concern identical beginnings and endings of **transposition**
  rectangles and ADFGVX, the ground 2255 already read. Zero occurrences of "isomorph" in either volume. It stays
  "Found, not read" as a body and takes no row.

**What this closes.** The manual series is now read across four printings on this line (1935, 1943, 1944, and the 1939
*Military Cryptanalysis* III), and the answer does not vary: the key-driven progression is attacked by superimposition,
κ/χ and isomorph chaining; the text-driven progression is *printed* and never *attacked*; the per-position alphabet set
of the disk devices is key material derived from a keyphrase and replaced every few days. No edition on this line
supplies a method for recovering an arbitrary per-position step list from repeated passages alone.

## Sources (session 6 additions)

| # | Source | What it is | Fresh or already credited |
|---|---|---|---|
| S2257-35 | [TM 11-485, *Advanced Military Cryptography* (War Department, 1944)](https://archive.org/details/8-comunicazioni-militari-military-communications) | Complete OCR (`TM 11-485 Advanced Military Cryptography - 1944_djvu.txt`, 254,266 bytes, SHA-256 in the manifest); §§41, 44e, 45, 60–62, 65–66 and Section XIII read | **Second dated edition of a body read here** (S2257-34, the 1935 issue; lineage credited at S2160-38). Recorded, **not counted** |

## Information (session 6 additions)

| # | Source | Fact | Why it matters |
|---|---|---|---|
| F2257-57 | S2257-35, §45, §60, compared with S2257-34 §45 *(supporting, not counted)* | The "cannot avoid being cyclic in operation" theorem is verbatim in the 1935, 1943 and 1944 printings; §60 reprints the dial and its four variables with no attack in 1944 as in 1935; the Section XII that §45 defers to is the same chapter read in the 1935 copy. | Establishes that the absence of an attack on the text-driven progression is a property of the doctrine across four printings, not a gap in one edition. |
| F2257-58 | S2257-35, §44e, §65–66, Section XIII *(supporting, not counted)* | Third dated printing of "the indicator letter H given as the initial letter of the cryptogram"; the M-94's disk **sequence** "constitutes the key", is keyphrase-derived by a standard procedure, and one sequence lasts at most "two or three days" — and Section XIII prints no cryptanalysis. | The classical answer to a per-position alphabet set is again key material carried by an indicator with a short cryptoperiod, not a recovery method. |

**Counting, unchanged.** No counted item was added; the step's counted total remains **25**, the cap. Session 6 adds one
source row (a duplicate edition, not counted) and two supporting rows.

## Session 6 summary (whole step, five lines)

The record's F2228-23 is a lecturer's three-word annotation with a bibliography pointer, not a method, and its Sacco third
points at a 1947 manual that no public route serves in readable form; the isomorph and chaining thirds are real methods,
read from worked cases, and they recover an equivalent component rather than an irregular step list. The Kryha working
papers do recover the step sequence itself, but only with a machine-type invariant plus a known or few-valued cycle, one
shared component and messages in one phase, and the aperiodic case is handled by the manuals as key material carried by an
indicator. The one classical device whose progression is derived from the plaintext, Wheatstone's dial, is printed in full
in 1935 and again in the 1944 training edition with its four variables and its doubles rule, and neither printing gives an
attack, nor does any of the four printings read here. Nothing was generated, fitted, scored, decoded or run, no readable
text or key appeared, and nothing was compared at 83, at 1,027, at the window lengths or at the panel counts.
