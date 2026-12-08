# Gather 2295 — the unread volumes: repeated passages, 80–100-label statistics, and how adjacent repeats are suppressed

Lane 2, step 2295, 2026-12-08 01:23 → 02:27 UTC, resumed 02:28 → 02:46 UTC, resumed again 02:47 → 03:00 UTC,
resumed a fourth time 03:00 → 03:07 UTC for one reference, and a fifth time 03:08 → 03:26 UTC for the three volume
years 2292 never counted (2018, 2020, 2022) and a stage-6 reference
(clock checkpoints in `results/gather_2295_20261208/CHECKPOINTS.txt`). Mode: **gathering only**. No test, count, formula, fit or
arithmetic was run at the cipher's own scale; no synthetic packet was generated; nothing was fitted to the
eyes. Every number below is quoted from its source and used only as the source uses it. Nothing readable
appeared, and nothing here claims a reading.

**Answer in the first lines.** The unread 2021–2025 HistoCrypt papers are mostly *not* about the three
handles. (a) No paper in these volumes aligns two ciphertext passages under an unknown alphabet: "alignment"
in this literature means text-to-image alignment and needs a ground-truth transcription (F2295-7). The two
ciphertext-only tools the volumes do contain are near-repetition homophone identification — which sits in a
body the record already held — and the frequency-multiset test of Wase, read here without an item; every
successful reading among the new sources leaned on a plaintext witness, a related key or a guessed crib, not
on passage alignment. The fourth session adds the one positive on this handle: an unread corpus (the Voynich)
documents near-repeated passages that were *generated* by copying, with the difference between two such passages
one-sided, and holds that matched sequences longer than five words are missing for exactly that reason — so the
length and direction of a matched passage discriminate origin without any plaintext (F2295-34, -35, I2295-5).
(b) The volumes carry real 80–100-label numbers — 85 letter homophones in one 1637 letter,
101–219 symbol types in ten syllabic ciphers, 1–5 homophones per letter in three Dutch keys — but **no
treatment of a pool whose label counts are near-uniform**, which is the eyes' one statistical handle; the
reference those volumes cite for it, read in the second session, shows why — a flat pool is the *definition* of
a perfect homophonic cipher, so the field works entirely on n-grams of order two and above (F2295-26); and the
field's own attack, read first-hand in the third session, states its ceiling as a *count* rather than a length —
at 100 or more symbols "our results are likely to be poor, regardless of … length" — while at 65 symbols it
succeeds only when the model is the maker's own prose (F2295-30, -31). The one real 81–100-label family is
described from the maker's side as uniform 3–4 codes per letter "regardless of the letters frequency"
(F2295-32), so its counts are compressed tiers, not a flat pool. (c) Adjacent-repeat suppression is documented several times over, and in opposite directions:
three 16th-century cipher keys give doubled letters a *dedicated single code*, one 1629 key hides them behind
mutes, and one authenticated 1689 ciphertext/plaintext pair writes a doubled letter as a *doubled* code. So
the eyes' no-adjacent-repeat property is a convention marker, not a property of homophonic ciphers as such, and
a 1969 ciphertext shows the same kind of maker suppressing repeats across a whole window rather than at the pair,
and a 2014 challenge sheet for the one real 81–100-label family records the simplest cause of all: codes can be
chosen *sequentially* within a letter's column, which suppresses every adjacent repeat without any device.

**What the fifth session changes.** It closes the three volume years (2018, 2020, 2022) that 2292's count of
"about sixty unopened papers" included but this note had not yet visited, and the answer is a clean negative:
every paper in those three years that bears on the three handles was **already in the record** from earlier
steps (2018's hierarchical-clustering study of homophonic ciphers at S2151-13/S2132-36, 2020's automatic key
structure extraction at S2136-26, 2022's unicity paper at S2151-12), so the remaining unopened papers of those
years are, like the rest, off the three handles — machine history, philology, modern codebooks. Two bodies read
fresh (2020's Gutenberg/hexagram paper, 2022's Colonel Frank paper) supply two items between them: the shortest
*statistically scored* solve in this literature and what it needed (F2295-36), and a published proof that a
corpus cannot measure the quantity the unicity arithmetic above it assumes (F2295-37). Nothing in the fifth
session contradicts the three handle answers; the two new items sharpen (a) and (b) at the short-text end
without changing them.

---

## Stage 0/1 — the screen (gate)

`grep -ril` over `notes/`, `notes/gather/*.md`, `notes/IDEAS.md` and `notes/EYE_FACTS.md` for `HistoCrypt`,
`alignment`, `isomorph`, `repeated passage`, `homophonic`, `no adjacent`, `doubled`, `label set` and
`alphabet identification`: `notes/` holds 21 files mentioning HistoCrypt, 456 mentioning alignment, 512
isomorph, 28 "repeated passage", 115 homophonic, 402 "no adjacent", 259 doubled, 73 "label set" and 2
"alphabet identification". Titles were screened, not only links: `grep -o '\*[^*]\{10,140\}\* (HistoCrypt …)'`
over `notes/` returns the HistoCrypt works already cited, and the held set was then completed from the source
tables of `GATHER_2289.md` (S2289-59, -60, -61, -62, -66), `GATHER_2292.md` (S2292-2, -3, -4, -12, -17, -18,
-20, -22, -23, -24, -25, -26, -27), and the re-read bodies S2136-27, S2136-28 and S2132-38 (= S2292-17, -18,
-19).

**Held HistoCrypt works, by title** (dropped from the reading list, whatever volume or step they came from):
Key Design in the Early Modern Era in Europe; A Typology for Cipher Key Instructions in Early Modern Times;
Wrong Design of Cipher Keys; The DECODE Database of Historical Ciphers and Keys: Version 2; Deciphering
Charles Quint (a diplomatic letter from 1547); Two Encrypted Diplomatic Letters Sent by Jan Chodkiewicz;
Ottavian Medici and the decline of Venetian cryptography; Armand de Bourbon's Poly-Homophonic Cipher;
A "Mirror for All Traitors" (Portuguese spy in Dutch Brazil); Antonio Elio "Cipher" and his
Polyphonic-Syllabic Cipher; From Statistics to Neural Networks (automatic key extraction / alignment);
Cryptanalytic and historical challenges with unidentified encrypted documents; What Encryption Errors Can
Reveal (cross-cipher errors, Mary Stuart); Lost in Transcription of Graphic Signs in Ciphers; Unsupervised
Alphabet Matching in Historical Encrypted Manuscript Images; Solving a Mystery From the Thirty Years' War;
Decipherment of an Encrypted Letter from 1724 (Brougham Archive); Encrypted Documents and Cipher Keys …
Aristocratic Families in Slovakia (skimmed at 2292); The Cipher of Emperor Rudolf II's "Alchemical Hand
Bell"; International Conference on the Voynich Manuscript 2022. Two titles that a naive title screen would
have dropped are **not** held and are read at Stage 4 by their subject: *Historical Language Models in
Cryptanalysis* (S2295-8) and *Cryptodiagnosis of "Kryptos K4"* (S2295-17) appear in neither source table. Also
held by title and not re-read: What is the Code for the Code? (terminology), A Typology of Pseudo-Cryptology,
A new attack on … Santa Maria La Nova (2025), Dutch Cryptanalysis of Four American Diplomatic Codes in WWI,
Overview of Ciphers Used by the Czechoslovak "Maffie", Practical and Organisational Factors … Typex,
Scherbius and the Enigma, Runic cryptography in early epigraphic period, The Making of Fritz Menzer, The
TICOM DF-114 device, The American Army Bombe, Modern Cryptanalysis of Schlüsselgerät 41.

**Gate passed.** The list of unread papers on the named subjects, after titles were checked against the
volume contents pages, is longer than six:

| # | paper (volume, printed pages) | which handle |
|---|---|---|
| 1 | Lasry, *Deciphering Historical Syllabic Ciphers* (2024, 174–182) | (b) label inventories; (a) decomposition |
| 2 | Desenclos & Lasry, *An early French digit cipher…Nevers (1592)* (2024, 46–56) | (c) doubled letters; head option |
| 3 | Waldispühl & Kopal, *…Heusner von Wandersleben…1637* (2024, 249–253) | (b) 85 homophones |
| 4 | Dinnissen & Kopal, *Send someone to finish Fredenburgh's works* (2024, 57–67) | (b) used codes; (a) twin |
| 5 | Garcia, Torras, Fornés & Megyesi, *Exploring the Alignment of Transcriptions…* (2024, 103–107) | (a) what "alignment" means |
| 6 | Rous, *The Keys of Diplomacy* (2024, 215–219) | (b) key fingerprint; short-snippet skew |
| 7 | Bonavoglia, *The enigma of Lorenzo Ventura's cipher* (2024, 27–36) | (a) position-keyed schemes |
| 8 | Megyesi et al., *Historical Language Models in Cryptanalysis* (2023, 120–129) | (b) length and n-gram |
| 9 | Palma, *Encrypted epigraphy…Santa Maria La Nova* (2023, 139–147) | (a)/(b) scores, false positives |
| 10 | Hauer et al., *Experimental Analysis of the Dorabella Cipher* (2021, 70–79) | (c) adjacency nulls; (b) short-text ID |
| 11 | Dinnissen & Kopal, *Island Ramanacoil a Bridge too Far* (2021, 48–57) | (b) label-set inflation |
| 12 | Lasry, *Deciphering a Letter to Louis XIV…d'Avaux 1684* (2021, 94–100) | (a) ordered codes |
| 13 | Vito, *A Florentine "polyalphabetic" cipher in the 15th century* (2025, 141–148) | (a)/(c) rolling alphabet |
| 14 | Ekhall, *Playfair crib validation as a constraint satisfaction problem* (2025, 52–59) | (a) crib logic |
| 15 | Bean, *Cryptodiagnosis of "Kryptos K4"* (2021, 25–33) | (a) permutation testing |
| 16 | Dunin, Van Eycke, Helm & Schmeh, *Solving a 750-Letter General Bigram Substitution Challenge* (2025, 133–140) | (b) length vs label count |

Skipped by rule, not overlooked: the 2025 volume's modern-codebook (van Kampen; Krajčovič & Antal), the
pseudo-cryptology typology and the 2025 Santa Maria La Nova title, all screened as outside this lane's closed
lines at 2292; the machine-cipher and education papers (Typex, Menzer, T-310, M-209, Bombe, Cadix, IKA,
Schlüsselgerät, LAMBDA1, postcards, board game) which are modern-machine history; the philological and
provenance papers (volvelles, La Buse, alchemical secrecy, scribal intent, metal book, Dee notebook, redaction,
SIGINT, newspaper advertisements, secret ink). One decision is stated rather than hidden: I read the **2023**
Santa Maria La Nova paper (S2295-9) although 2292 had screened its **2025** namesake, because Stage 4's rule
names "repeated passages" and this 2023 paper is a repetition study; nothing in it concerns a pool, a head or a
label inventory, so it earns one item only, on scoring false positives.

---

## Stage 2 — the 2024 volume (read in full where on the list)

Volume: NEALT Proceedings Series 53, eds. Waldispühl & Megyesi, DOI `10.58009/aere-perennius0084`, Oxford/
Bletchley Park 25–27 June 2024. Contents page read (printed viii–x, pdf 8–9): 31 items. Read: S2295-1, -2,
-3, -4, -5, -6, -7. Held and not re-read: the cross-cipher-error paper (S2292-27) and the key-instruction
typology (S2292-18). Not on the list and not opened: anagram/AI, volvelles, Lorenzo Ventura read for its
mechanism only, La Buse, French digit cipher (read — S2295-2), Dutch 1689 (read — S2295-4), newspaper ads,
TICOM DF-114, hoax ANN, women and machines, Delastelle, secrecy philosophy, "other" SIGINT, Decrypt pipeline,
Dutch WWI codebreaking, translated intelligence, metal book, 1724 Brougham (held), alchemical cryptography,
syllabic (read — S2295-1), Hagelin ANN, classroom, musician cryptologists, Saxon-Polish keys (read — S2295-6),
Voynich scribal intent (abstract and §1 only — a positional-distribution study of an unsolved script, no pool,
no item), LAMBDA1, redaction, board game, 1637 letter (read — S2295-3).

**What 2024 gives on the three handles.**

**Syllabic ciphers multiply the inventory, and the count is the binding constraint (S2295-1).** Ten historical
syllabic ciphers solved or evaluated here carry **101, 109, 113, 123, 134, 148, 156, 156, 178 and 219 distinct
ciphertext symbols** (the paper's own table, Fig. 2). With the analysed text cut to 1,000 symbols, decrypted-
text accuracy fell below **5 %** in four of the five ciphers carrying 148 or more symbol types (the fifth reached
35 %), against **35–96 %** text and 18–68 % key accuracy at full length; accuracy is always higher than key
accuracy "as lower frequency symbol types are often ignored". The solver is a 64-core simulated annealer whose only move is a swap, so
"the number of symbols allocated to each vocabulary element is constant", and it must be told the maximum
homophones per vowel and per consonant and the decomposition scheme, because "a wrong selection would often
prevent the algorithm from converging". n-gram statistics must be built on vocabulary elements, not letters,
and "4-grams were empirically found to be the most effective". Inventory growth is by diacritic: 17 consonants
× 5 vowels = **85 further symbols** for CV syllables, marked on a base code, with "irregular syllabic symbols"
in which "36: means TA, but 46' means CA". So a large label set in this tradition is *not* a set of letter
homophones, and its size is what defeats the published solvers.

**Doubled letters get their own code in the 1590s French chancery style (S2295-2).** The 1592 Henri IV–Nevers
digit cipher recovered here has, in the original table of BnF fr. 3995 fol. 141, "10 homophones for each vowel
(A, E, I/J, O, U/V). There are three homophones per consonant, except for X, Y, and Z which have only two. The
original table also lists additional groups for nulls and for doubled consonants." The working recovery makes
the mechanism explicit: the reconstructed key was built from 742 groups by an automatic homophonic solver plus
manual work, and the assumption used to segment — that three-digit groups starting with 1 were nomenclature
and nulls — "turned out to be mostly wrong" (121, 124 and 130 were nulls, but 100, 101, 102 were P's
homophones). The doubled-consonant mechanism is stated as found: "The symbols with a 'o' on top were found to
represent doubled consonants, e.g. LL or SS." Assignment is by class, not by measurement (ten per vowel, three
per consonant), and the writer used "only two homophones for O" although the table held ten. The sibling
1591 cipher of the same archive "consists mostly of graphical symbols, except for double letters and common
words which employ groups of digits", and it "proposes encryption options for common words (here entitled
'monosylabes'), for double letters and for the intitulatios" — and of the **68 cipher tables in that BnF
volume, only two give intitulatio (heading) options, and on attached guidelines rather than on the table**.

**A real 85-code homophonic letter alphabet (S2295-3).** The 1637 Heusner von Wandersleben letter, deciphered
here without its key, "using digits as ciphertext code elements", has "**85 homophones for the plaintext
alphabet letters**", "a maximum of eight homophones for the letter 'e' and a minimum of one code element for the
letters 'k' and 'p'", digits running "between 4 and 202", with "each code element … separated using dots" and a
separate three-digit nomenclature. Two observations matter. First, the frequency route still works despite the
homophony: "the two most frequent represent the letter 'e' (despite the high amount of homophones) and code
elements occurring only once are candidates for nomenclature elements". Second, the difficulty is stated as a
ratio: "The ciphertext contained a high number of homophones relative to its length, complicating the
cryptanalysis … Some homophones occurred only once or twice in the whole text, which was problematic for
automatic decryption", and the 4,067-token corpus of the writer's other letters "was too limited" for a
writer-specific dictionary. A pattern in the allocation was noticed but not understood — "12-A, 11-C, 10-B,
9-D" — so the codes per letter cluster in a narrow band while usage does not.

**A ciphertext and its own plaintext, matched by word shape (S2295-4).** The 1689 Suriname letter U3 was
broken when the authors found that the page after it in the archive folder holds about the same amount of text,
and "on both pages the first word has two characters, the second word ten **with double '6' and double 's' on
position 7 and 8**". They then pinned the second ciphertext word to *fortressen* in CrypTool 2 —
"The breakthrough!" — and the first five words came out as 17th-century Dutch. What this cipher does with a
doubled letter is the opposite of the 1590s convention: the ciphertext carries a **doubled code** where the
plaintext carries a doubled letter. In the same document only **45 unique codes were used** ("twenty-one Latin
letters, eight numbers (from 2 to 9), seven Greek letters, one astrological symbol (sun), and eight other
symbols", plus four punctuation codes) although each letter had 1–5 homophones; of seven nomenclature elements
only two appear; and the near-copy key of 1739 shares **71 %** of its assignments with this 1689 key, its
successor **54 %**. The automatic analyzer's first attempt failed, and the paper states why: it needs the right
transcription mode, the right **initial homophone multiplicity** ("e.g. to 2 for a simple homophonic
substitution cipher"), and the right language.

**"Alignment" in this literature is text-to-image (S2295-5).** The 2024 alignment paper's whole problem is
finding "the bounding boxes of the transcribed symbols in the image, a process referred to as alignment", given
transcriptions "provided at line or page level". Its methods are CTC variants in which "the alignment is found by forcing the known ground truth sequence when
decoding the output of the model". Nothing in the paper aligns two ciphertext passages to
each other, and its input is a known transcription of the same document. Its measured ceiling is the number
that matters for any label count: with 253,747 training line fragments from 648 lines of the Copiale cipher,
average IoU of the predicted symbol boxes is **0.807** (Hits@50 0.952) on Copiale and **0.545–0.654** (Hits@50
0.678–0.797) on the harder Borg cipher, and the regularized variants that reduce overconfidence *lower* those
figures (0.763 and 0.559). So even with the transcription in hand, a seventh to a third of symbol boxes are
misplaced at the 50 % overlap level in the harder hand.

**A key's "fingerprint", and short-snippet frequency skew (S2295-6).** Over "more than 130 letters with twenty
cipher documents" the Saxon-Polish chancery changed cipher every few years; one 1700 passage was readable only
with computer help because "the few snippets of text did not contain the most common letters of the German
alphabet. O, C, H, G, and B often appear, while K is only included once". The paper's own method statement is
the useful part: "Each cipher has a specific structural image, comparable to a fingerprint. This 'fingerprint'
consists of the representation, the rule system, the scope, and the specific non-values. In particular, the
number of digits, the lowest and highest assigned number, and the exact specification of the non-values provide
important clues" — which is how an unlabelled nomenclator was matched to its owner among tens of thousands.

**A cardan-grid and Trithemius hybrid (S2295-7).** Ventura's 1569 "no keyword" scheme turns out to be a
three-stage construction: a reverse Ave Maria to compress a word to a letter, a Bellaso-style polyalphabetic
step keyed by "the first and second letter of one's own name", and an Ave Maria in Latin to expand each letter
to a word; the first example hides the secret words among the words of a manifest text. Read for mechanisms
only; nothing here concerns a sign pool, and it earns no item.

---

## Stage 3 — the 2025 volume

Volume: NEALT Proceedings Series 58, Poznań 16–18 June 2025, DOI `10.58009/aere-perennius0158`. Contents read
(printed x–xi, pdf 12–13): 19 papers. Held: the key-extraction/alignment paper (S2292-23); the Elio polyphonic-
syllabic paper and the unidentified-documents paper (S2292-22, -24, read at 2292 from this same volume).
Skipped by the task's rule: the modern codebooks (Dutch WWI codes; Maffie), the pseudo-cryptology typology and
the 2025 Santa Maria La Nova title. Read: S2295-13, -14 (skim), -16 (bigram challenge), -20 (anagramming), -22 (text
classification), and the Florence paper in full for its mechanism.

**A rolling alphabet, documented at first hand (S2295-13).** The 1486 Florentine cipher of Piero Capponi is
published here with its key (App. A–B): a single cipher row that is a fixed permutation of the alphabet, and a
rule that re-anchors it after every letter. "Once the single letter is ciphered, the next cipher symbol becomes
the equivalent of the letter 'a'" — so 'papa' is written **t4li**, and the writer's own example is given
in the 15th-century Italian. Nulls are inserted by rule and are excluded from the count; in the paper's own
footnote translation: "To hide the number of letters, I put fake letters between the real letters … The fake
letters are not counted and do not follow the rule, as if they did not exist." This corrects the record's second-hand gloss (F2292-32), which had the same
cipher as a set of "four different signs … as if they were homophones": in the primary source it is not
homophony at all but a position-dependent shift of a fixed substitution row, with uncounted mutes.

**Crib logic is one-sided, and the paper says so (S2295-15).** Crib validation for Playfair works because
the cipher's rules impose hard constraints — "a plaintext letter can only be enciphered to five different
cipher text letters" — and the method enumerates consistent keys. Its
stated conclusion is the asymmetry: an empty key set "proves the crib incorrect", while a non-empty set "shows
that it is possible … but there is no guarantee that the crib corresponds to the original plaintext". The
paper also fixes where such methods fail: hill-climbing "works most reliably with long messages".

**Length versus label count, measured at the far end (S2295-16).** A general bigram substitution has 676
symbols; the solved 750-character challenge is, "to our knowledge, … the shortest bigram substitution
ciphertext ever successfully decrypted", and it needed a hill-climber with an **8-gram** model built from "2
terabytes of text". A 600-character follow-up "has remained unbroken for four years", and the paper draws the
comparison with Playfair, "a special case of the general bigram substitution", where "a Playfair ciphertext
with only 26 letters of ciphertext can be solved" — the general form being "by two orders of magnitude more
secure". This is the only quantitative label-count/length trade-off in the volumes, and it is at 676 labels,
not 80–100.

**Anagramming is the field's word for aligning a shuffled text (S2295-20).** The ILP paper states the general
method and its precondition: the **multiple-anagramming** method is "considered as a general solution for all
transposition ciphers", and it needs "two or more cipher texts of the same length (encrypted with the same
transposition using the same key)". Its experiments quantify the ambiguity: with a 10,000-word dictionary, one
input has many valid anagrams (the paper's own example yields six from a 14-letter input), and "the probability
of finding the original sentence was approximately 81 %"; runtime grows exponentially with length, and ILP is
slower than dictionary search at short lengths.

**2025's DESCRYPT overview (S2295-not-counted).** A project announcement (transcription, recognition,
interpretation of rare/unknown scripts); no inventory statistics, no repeats, no pool. Read, not counted.

---

## Stage 4 — the 2023 and 2021 volumes

2023: NEALT Proceedings Series, contents printed ix–x (pdf 10), 20 papers. Held: the Portuguese-spy paper
(S2292-25), Venetian Medici (S2292-3), Armand de Bourbon (S2292-20), Charles Quint (S2292-4), the Slovak key
inventory (skimmed 2292). Read: S2295-8 (2023 language models), S2295-9 (Santa Maria La Nova 2023). Opened but earning no item (recorded so
the omission is a decision): the Rudolf II bell (24 signs, per-letter counts, digraphic IC 0.0269, a
polyphonic or digraphic reading argued from a text too short to identify its language), the steganography
survey (its "null cipher" means an acrostic/telestich, not an in-cipher null), and the early runic-typology
paper (substitution, permutation and visual systems, used to prompt names rather than to conceal text).
Not opened at all, with reasons: Menzer, M-209 and Cadix and T-310 (machine history), the Voynich
conference report, terminology (read — S2295-23), Scherbius, Swedish SIGINT women.

2021: contents printed ix (pdf 10), 18 papers. Held: Key Design (S2292-17), Chodkiewicz (S2292-26), the
Thirty Years' War Rabenhaupt letter, Unsupervised Alphabet Matching (S2289-66). Read: S2295-10 (Dorabella),
S2295-11 (Ramanacoil), S2295-12 (d'Avaux), S2295-15 (Kryptos K4). Not opened: IKA, CT scanning, Polish-Soviet
codebreaking (read only far enough to see its dummy-digit convention, which is a fixed-position mute inside a
five-digit group, not an adjacency rule), Dorabella's music half (read), Dee notebook, Schlüsselgerät, ML cipher
type detection, postcards, Bombe, Upplandic rune stones (read, see below), HCPortal.

**What these give.**

**Historical language models: length and n-gram order (S2295-8).** The experiment fixes ciphertexts at **200
and 500 characters**, chosen because "generating shorter ciphers would significantly increase the level of
decipherment difficulty", and uses keys with "a mixture of 1, 2, 3, 4, and 5 code elements". Findings: a
century-matched model beats a modern Gutenberg model for 17th-century-or-earlier English (and 19th-century-or-
earlier German); longer ciphertexts score better; and "shorter texts require higher order n-grams; the 5-gram
models performed better compared to the 3-gram and 4-gram models on the 200 character long text", while 4-grams
lead "for older ones". Accuracy is counted only above an **80 %** threshold, so the reported scores are counts
of near-perfect decipherments, not partial ones.

**Several languages can each look right on one short unknown-script text (S2295-9).** The Santa Maria La Nova
study runs AZdecrypt in "Substitution", "Substitution + Nulls & Skips", "Substitution + simple transposition"
and "Substitution + sparse polyalphabetism" over corpora in Latin, Hungarian, Czech, Romanian, Albanian and
Church Slavonic, and reports that "Feeding Google Translate with some of the outputs' snippets from Latin or
Hungarian, we are faced with fascinating translations of outstanding coherence. In spite of this, they cannot
be correct at the same time". Its own statistical screen is blunt: replacing the eight commonest glyphs with V
"plenty of all-consonants 3-, 4 and 5-grams are to be found. Usually, three consonants in sequence are already
pretty seldom, five almost impossible", which it reads as evidence for transposition or randomness.

Three numbers from the same paper set a scale for a pool of this size. Its normalized index of coincidence is
**1.72** against **1.03** for random text and 1.30–1.95 across thirteen candidate languages (Latin 1.94, Old
German 1.95, Old Czech 1.30); its Shannon entropy is **≈4.1 bits** against **≈4.7** for random text; and the
paper states the general expectation explicitly — "homophonic ciphers usually display more than twenty-four
letters, while polyalphabetism evens out characters frequency towards distributions typical of random texts".
It also records, in passing, the orthographic fact that matters for adjacent repeats: in epigraphic writing
"the suppression of all doubles, as well as the use of abbreviations, automatically result in a lower IC".

**Adjacency nulls, measured at 87 symbols (S2295-10).** For the Dorabella cipher the authors test a claimed
"long series of symbols … with no repeat of a symbol with the same number of semicircles" by enciphering
100,000 length-matched English samples with random Dorabella keys: the mean longest such run is **10.23**, and
**27,472 of 100,000** samples (27.4 %) contained a run of **12 or more**, which is what Dorabella shows — "the
sequences observed in Dorabella are surprising, but they are not sufficiently improbable to dismiss the
cipher". The companion test gives 13 mirrored adjacent pairs against a mean of 3.64 (123/100,000 at ≥13), and
the authors suggest the mirrored pairs "could have been used by Elgar to represent double letters". The same
paper measures ciphertext language identification on **87-character, space-free** ciphers: TRIAL's mean MRR is
**0.13** with the correct language at average rank 52.6 (unigram 0.02, rank 120), while a separate five-language
test on 87-character ciphers averages MRR **0.73** and top-1 **56 %**; applied to Dorabella it ranks Latin
first, Aceh second and **English third** — so a raw score is not a verdict.

**A 36-sign key with unused codes, and allographs that inflate the label set (S2295-11).** The 1674 Ramanacoil
manuscript carries its own key: "The key consists of 36 graphical signs", with seven nomenclature elements "of
which only two … appear in the ciphertext"; the word CEYLON "occurs 42 times in Letter One and 23 times in
Letter Two … as separate alphabetic letters instead of using the corresponding nomenclature element". Two
transcription lessons are stated: "The transcription team did identify two symbols in the ciphertext, which in
retrospect were differently written variants of existing symbols. If in doubt, one should create a new symbol
and don't smuggle them away."

**Ordering, not statistics, was the foothold (S2295-12).** On the 1684 d'Avaux letter the automated homophonic
attack failed outright: "The main challenge was that there were too many distinct codes, and the automated
algorithms did not produce any valid solution", and once the two-digit/three-digit split was assumed, "since
there are only short continuous subsequences that contain only two-digit codes, the computerized algorithm
could not produce anything useful". The break came from a recovered 1688 key of the same office plus a guess
about **order**: the two-digit letter codes run alphabetically (1688: A = 20, B = 22, C = 24; 1684: A = 10,
B = 12, C = 14) and the syllabary is column-ordered (TA, TE, TI, TO = 322, 332, 342, 352). "This pattern must
have been useful to Wallis, when he broke the code." Accents on digits "could be identified only after
deciphering most parts of the ciphertext".

**Permutation testing on a 97-letter cipher with 24 known letters (S2295-15).** Kryptos K4 is 97 letters with
24 released plaintext letters; the paper tests structural statistics by Monte Carlo permutation of the
ciphertext and reports, for example, that the observed repeated bigrams at width 21 arise in "approximately one
in 6,750" permutations, that the "minor differences" of the known-plaintext letters arise in "about one in
5,520", and that the 13 repeated-plaintext-letter distances arise in "about one in 240" and "one in 310". It
also shows the refutation side: two bigram collisions make a seriated-Playfair reading "impossible". The paper
quotes Good's warning about choosing the test from the data.

**And the crib becomes arithmetic (S2295-17).** Assuming an additive cipher (`p + k = c`), each repeated
plaintext letter at two positions with the *same* ciphertext letter forces an equality of two key digits —
`p(R) + k27 = p(R) + k65 = c(P)` gives `k27 = k65` — while two different ciphertext outcomes force
inequalities; the paper lists 21 inequalities and one equality at base 10, drives 99,999 candidate primers down
to **1,040**, adds a Gröbner basis for another 14 inequalities and one equality, and ends with **39** primers
for the 24 known letters, two of which are provably the same key with the two alphabets exchanged (26717 and
84393).

**Read, not counted.** Wase's Upplandic rune study (2021, 143–147) compares the frequency distribution of 12
non-lexical stones with 100 lexical ones: the non-lexical distribution "is not simply a reordered version of
the baseline", which is the frequency-multiset test for substitution, and its graph clustering labels the
non-lexical stones as outliers. The test is the record's own starting point, so it earns nothing here.

---

## Stage 4b — the three volume years 2292 never counted: 2018, 2020, 2022 (fifth session, 03:08 → 03:30 UTC)

The task counts "about sixty papers 2292 did not open" across 2021–2025. 2292's own tables cover 2021, 2023,
2024 and 2025, and this note's Stages 2–4 cleared them. Two volume years sit inside that count and had no stage:
**2018** (1st conference, ECP 149, 27 items) and **2020** (3rd conference, ECP 171, DOI
`10.3384/ecp2020171`, 19 items, Budapest cancelled), plus **2022** (5th conference, ECP 188 / NEALT 49, DOI
`10.3384/ecp188`, 23 items, Amsterdam 20–22 June 2022, published 2022-06-09), which 2292 screened by title only.
Contents pages were read first: 2018 at <https://ep.liu.se/en/conference-issue.aspx?series=ecp&issue=149>,
2020 at the same address `issue=171`, 2022 at <https://ecp.ep.liu.se/index.php/histocrypt/issue/view/49>. All
three lists were screened by subject, and every candidate was then checked **by title** against the record
before a body was opened.

**Result: the three years hold nothing unread on the three handles.** Each candidate came back already held:

| paper | volume | where the record already has it |
|---|---|---|
| Lehofer, *The Application of Hierarchical Clustering to Homophonic Ciphers* | 2018, ECP 149:24 | S2151-13 (35-letter alphabet, 2 homophones per letter, 65 types in 3,504 characters, vowel/consonant split at 3,504 but not at 700) and S2132-36 (neighbour-vector cosine similarity; length limits) |
| Tudor, Megyesi & Láng, *Automatic Key Structure Extraction* | 2020, ECP 171:18 | S2136-26 (mapping multiplicity, code length, nulls versus blanks; needs the key) |
| von zur Gathen, *Unicity Distance of the Zodiac-340 Cipher* | 2022, ECP 188:9 | S2151-12 (the 80–152 interval, the 132.2/183.4 alternatives, "no recovery trial or lower limit for an unknown cipher") |
| Schmeh, *Examining the Dorabella Cipher with Three Lesser-Known Cryptanalysis Methods* | 2018, ECP 149:26 | the Dorabella line at S2136-13, S2136-14 and step 2221's two Schmeh bodies |
| Megyesi & Tudor et al., *What Was Encoded in Historical Cipher Keys in the Early Modern Era?* | 2022, ECP 188:18 | read here and dropped: a nomenclature-content census (persons, places, syllables; 96 % of keys carry a nomenclature), no pool, no adjacency rule, no label-count statistic (skimmed, no item) |
| Láng, *Colonnele Frank's Indecipherable Chiffre* | 2022, ECP 188:14 | read here, off-handle: a late-18th-century polyalphabetic method with a circular instrument, whole words as units; its value was the DECODE record number, which opened a new route (R2295-9) |

The 2022 volume's other items are modern-machine, WWI-administrative, crypTool, terminology, anagram and
sign-language papers, all off the handles by the same screen Stage 0/1 applied; the 2018 volume's are invited
talks, Enigma history, Playfair/Vigenère solvers and a Fleissner grille; the 2020 volume's are harem and
steganographic ciphers, a WW2 attaché set, OKW/Chi devices, Beale, plus the two papers above.

**Two bodies read fresh, each feeding one item.** Bean's 2020 Gutenberg/hexagram paper (ECP 171:5) is the only
place found in this whole reading where a *statistically scored* solve is reported on a text of a few dozen
characters, and its account of what that took is item F2295-36. The entropy paper the 2022 unicity argument
leans on (von zur Gathen & Loebenberger 2017, read from the authors' own copy at
<http://vonzurgathen.online/wp-content/uploads/2018/11/2017GathenLoebenbergerEnglishEntropy.pdf>) is the
published statement that the quantity the unicity arithmetic divides by cannot be measured from a corpus at
all — item F2295-37.

**One new route, dated.** The 2022 Frank paper cites a DECODE record as `decrypt.ponens.org/decrypt-web/...`.
That host serves (HTTP 200, 2026-12-08 03:13 UTC) and exposes record metadata — record 1910 is
"Homophonic substitution, Nomenclatures", 26 images — but the key images carry "Access mode: Authentication
required", and the list page's search ignores a GET query (`?c_author=…` returns the unfiltered list, 154,365
bytes, same as `/RecordsList`), so no key transcription was reachable. Recorded as route R2295-9, refused; the
doubled-letter question the note's NEXT names therefore stays open, and no attempt was made at the images.

---

## Stage 5 — the 2026 bodies

The 2026 volume is not on the mirror that supplied 2021, 2023, 2024 and 2025 (directory listing checked
2026-12-08: exactly four HistoCrypt files). Routes tried this step, none a paywall or login bypass, all dated
2026-12-08:

| route | target | result |
|---|---|---|
| CORE v3 **outputs** API (`/v3/outputs/758311610`) — a new route (2292 used `/v3/search/works`) | 2026 alphabet identification | **metadata + two OA locations** (DiVA URN and a Tartu bitstream); no fulltext |
| `urn.kb.se/resolve?urn=urn:nbn:se:su:diva-257061` (Stockholm University DiVA) | same | 200 to `su.diva-portal.org/smash/record.jsf?pid=diva2:2075854`, but the page is an **Anubis proof-of-work challenge**; not solved |
| `su.diva-portal.org/smash/get/diva2:2075854/FULLTEXT01.pdf` | same | **404** |
| DiVA OAI-PMH `GetRecord oai:DiVA.org:su-2075854` | same | **noRecordsMatch** |
| `dspace.ut.ee/server/api/core/bitstreams/31718ebb…/content` (the `/content` form, not the `/download` form 2292 tried) | same | **connection timeout, 45 s** |
| OpenAlex `locations` for the work | same | `pdf_url` = the same unreachable dspace bitstream |
| Unpaywall by DOI | volume 2025 DOI, as a control | **404** (no OA record) |
| BASE search API | same | **access denied for this IP/user agent** (registration required) |
| `api.core.ac.uk/v3/outputs/758311610/download` | same | 302 to a **Cloudflare-interstitial CDN**; not passed |

**Verdict.** The 2026 alphabet-identification body remains unread: metadata and abstract only (already skimmed
at 2292, abstract read again here and unchanged), and every route above is a dated refusal. No other 2026
HistoCrypt title on alignment or labels is known to exist: the record's 2026 contents list (F2289-54) carries
four identification-side titles, of which the alphabet-identification paper is the only record-absent one, and
the other three are held or off this lane's lines.

---

## Stage 6 — references met

Read for a named property, from the reference lists of Stages 2–5:

- **Kopal's annealing short-paper (2019)** — reached only as the object of citation: the 2024 syllabic paper
  and the 2023 language-model paper both describe its move set and its parameters, and I used their
  descriptions rather than the 2019 text (the LiU issue for 2019 is a cover page only). Recorded as read
  second-hand, not counted.
- **Kryptos K4 (S2295-15)** and **the 750-character bigram challenge (S2295-16)** were themselves met as
  references from the 2025 volume's contents and read in full; they are counted above.
- **The 1625 papal decipherment (held, S2292-14)** and **the Charles Quint paper (○, S2295-18)** were re-read
  only where a 2024/2025 sentence pointed at them; no new item is claimed from a held body.

Not pursued: the 2024 volume's Decrypt-pipeline tooling and the 2025 DECODE2LOD paper (both data-model papers,
no property), and the 2026 layout-baseline deposit (a model deposit with no body, already recorded at 2292).

### Stage 6, continued in the second session (02:28 → 03:0x UTC)

The first session stopped at 02:3x; this session read three more bodies and retried the 2026 route three times.
The four volumes were **not** re-read, and no source already in the tables above was opened again.

**S2295-26 — Kopal, *Cryptanalysis of Homophonic Substitution Ciphers Using Simulated Annealing with Fixed
Temperature* (HistoCrypt 2019, ECP 158:12, pp. 107–116), read in full.** This is the paper the 2023 language-model
study and the 2024 syllabic study both describe, and it says in the field's own words the one thing the four
volumes never do about a flat pool: a homophonic substitution "flattens the frequencies of single letters, thus,
**in the perfect case, the ciphertext letters are uniformly distributed**", and because "the homophonic
substitution only flattens the 1-grams", "all mentioned papers make use of n-gram statistics wit[h] n > 1". It
also carries the only real 80–100-label field cipher in this whole line of reading: the **Spanish Strip Cipher**,
"27 · 3 = 81 … and 100" homophones (27 letters × 3–5 each, written as the digit pairs 00–99). The measured record
around it: Sanguino et al. decrypt 201-letter strips at "a success rate of ~ 90 %" in about two minutes, but their
attack begins with "homophones-table analysis" — the 3–5-per-letter structure is given; Dhavare et al. at 1,000
letters reach "about 100 %" at 28 homophones, "about 78 %" at 35 and at 45, "about 40 %" at 55 and "about 45 %" at
65; Kopal's own analyzer breaks Zodiac-408 fully automatically and two solved Spanish strips, but "even difficult
(e.g. 81 homophones, 500 letters ciphertext)" texts needed the analyst to lock correctly decrypted parts by hand,
and ZKDecrypto failed a 340-letter, 65-homophone test text. Bookkeeping from the same introduction: the DECODE
database "contains about 600 encrypted documents of which 22 also have an uploaded solution", of which "about 480"
are *assumed* homophonic because they carry more than 26 symbol types.

**S2295-27 — Antal & Zajac, *Can Artificial Intelligence Solve the Mysterious Anagram From the Church of the Poor
Clares in Bratislava?* (HistoCrypt 2024, pp. 1–10), read in full; no item.** Cited in F2295-23 for its ordered
anagram, the paper is worth its twelve minutes for three statements: the plate's 81 symbols are "split into 9 rows
and 9 columns" and, unlike other anagrams of the age, "the symbols are not ordered alphabetically"; if the order
*is* significant the search space falls from "≈ 2^285" to "C1 ≈ 2^232" (superscripts as printed; the text layer shows "≈ 2285" and "≈ 2232") and is still "too large to be efficiently
enumerated"; and "the number of symbols is too low to determine the plaintext language with statistical
significance". Its beam search "can successfully identify ordered anagrams … within a few minutes", but "the
textual quality of the found ordered anagrams is not good" — the printed examples are Latin-word salad ending in
Agy/Bagy/Frigy, exactly the alphagram trap of F2295-23 in a second cipher. Read, not counted: it repeats a point
the record already holds. What it adds to no item is a caution worth writing down — an 81-symbol, 9×9 arrangement
is small enough that a "solution" can be built from any of several corpora (Vulgate, Agricola, a papal bull, a
name list) and still mean nothing.

**S2295-31 — Lasry, *Deciphering a Letter from the French Wars of Religion* (HistoCrypt 2022), read in full.**
858 symbols, 86 distinct, homophonic: the standard DECRYPT tool failed on trigrams, 5-grams gave partial results,
and a Gutenberg corpus of historical French plus manual work made "the majority… mostly readable"; the run
specifies "a certain maximum number of homophones per regular element". Recorded as F2295-29.

**S2295-28 — Dinnissen & Araújo, *Prey to a Privateer. Two Portuguese Ciphertexts from 1649* (HistoCrypt 2022),
read §1 and §5–6.** Found by checking the **2022** volume's contents against the record, which the first
session had not done: of its 22 papers only two touch label arithmetic, and both are already in the record at
step 2151 (von zur Gathen's Zodiac-340 unicity paper, S2151-12; Lehofer's hierarchical clustering, S2151-13).
This one was absent, and it turns out to carry the one documented allocation style missing from the volumes: a
homophonic cipher whose codes are **dealt out evenly across the letters on purpose**. Cipher 168 replaces "every
plaintext letter … with the same two to ten symbols", uses 21 of 26 letters, and "The number-codes (in
different colors) of cipher 168 are evenly distributed over the letters to make cryptanalysis harder", with the
encrypter "probably us[ing] a separate piece of paper on which he kept track of how often he used codes". Its
sibling cipher 167, six days earlier, is plain monoalphabetic with 20 letters. The same section lists practices
outside the key — spaces deliberately omitted, accents dropped, variant spellings and abbreviations, capitals as
"bigger written numbers" — and 15 codes unaccounted in the key, five of them encrypter mistakes ("215 instead
of 205 for letter E") that repeat nowhere.

**A 2022 volume note.** Re-checked because the task's held list is built from the 2289 and 2292 tables: the 2022
volume (issue 49) is otherwise either held or off the handles. Nothing else there is a pool, a repeat or a
doubling study; one more 2022 paper was read for a crib-size scale (S2295-29) and earns no item.

**2026 routes, retried (dated 2026-12-08, second session).** `dspace.ut.ee/server/api/core/bitstreams/…/content`
timed out a second time (02:36); the arXiv API query `all:"alphabet identification" AND all:cipher` returned
`totalResults 0` (02:30); Semantic Scholar's paper search answered **429 rate-limited** (02:36) and was not
retried. Two other routes that a reader might expect were not open either: the HistoCrypt publisher archive
`ecp.ep.liu.se` lists six issues and stops at 2023 (re-checked 02:29), and the mirror that supplied the four
volumes still carries no 2026 file. Every one of these is a refusal, not a body.

---

### Stage 6, continued again in the third session (02:47 → 03:00 UTC)

The continuation order was: the places named but not opened, then this lane's not-yet-visited list, then the
references. `RESEARCH_STATE.md` says lane 2's territory is read out after this step, so the only named place left
was the one the note's own last line proposed — the field's homophonic-cryptanalysis literature at 80–100 labels,
and the DECODE key entries. The DECODE route first: `decode.mozgan.me` now serves an expired certificate and
redirects to a parked domain (02:49); the public search at `de-crypt.org/decrypt-web/RecordsSearch` returns 200
but is a form that posts to `/decrypt-web/RecordsList`, and no record-detail URL pattern is discoverable from
it (`/decrypt-web/Record?id=1120` → 404, 02:53; the list endpoint itself answers at 506 pages but carries no
record-id link, its `/api/records` answers 401, and the guessed `/RecordDetails`, `/RecordView` paths 404 at
03:04; `decode.ut.ee`, `decode.histocrypt.eu` and `decode.histocrypt.org` do not resolve). So the key entries
stay unread and are a dated refusal, not a
body: the 1547/1591/1592 doubling-code question is still open on the originals.

**S2295-32 — Dhavare, Low & Stamp, *Efficient Cryptanalysis of Homophonic Substitution Ciphers*, Cryptologia
37(3):250–281 (2013), author copy in full.** This is the paper whose 1,000-letter success curve Kopal 2019
quoted second-hand; read first-hand it says three things the four HistoCrypt volumes do not, and all three bear
on handle (b). First, the attacker's *worst-case prior* is an explicit flattener: "We begin by, in a sense,
assuming the worst case. Specifically, we assume that the mapping of letters to ciphertext symbols was chosen to
flatten the ciphertext statistics as much as possible. That is, we assume that about 12 % of the symbols
correspond to E, while the letter T corresponds to about 9 % of the symbols, and so on. In addition, we assume
that at least one symbol corresponds to each letter of the alphabet." Table 7 prints that starting allocation for
n = 26 … 95 — at 85 symbols E 11, T 8, A 7, O 7, I 6, N 6, S 5, H 5, R 5, D 3, L 3, then 2s, then 1s for the
rare letters; at 95, E 12, T 9, A 8, O 7, I 7, N 7. Second, the outer hill climb recovers that allocation well
enough that giving it the true one changes little ("Including the outer hill climb layer gives similar results to
Case 2 … in effect, Case 2 assumes the optimal output from the outer hill climb layer"), so for this attack the
allocation is not the binding ingredient — the label count is. Third, the count statement is blunt and is the
sentence this reading was looking for: "for homophonic substitutions with 100 or more cipher symbols, our results
are likely to be poor, regardless of the size of the length of the ciphertext message."

Its measured envelope: "more than 1000 homophonic substitution test cases", ciphertext lengths "from 300 to 10,000 characters", "cipher alphabet sizes … from 27 to 100", 1–100 initial starts, with 80 % recovery called the point where "it is easy to manually recover the correct plaintext and key". The solved Zodiac-408 and the failed Z340 are both re-run here, and the failure at 63 symbols / 340 characters is explicit (the putative plaintexts printed are word salad with a few real fragments). The keyspace arithmetic in §2.2 is the label-set count: the key space is bounded by 26^n, so n = 100 symbols needs some 9.2×10^127 years exhaustive at a million keys a second, while a 62-symbol cipher needs 1.59×10^74.

**S2295-33, from the same body, is the one case in this whole reading where a salad became a solution by changing the corpus and nothing else.** §6.3 applies the attack to the MysteryTwister Zodiac challenge, "340 character[s], with 65 distinct symbols … designed to mimic the Zodiac 340 cipher". With English digrams in the target matrix the output is salad ("orevcochinnoasabe xdeteoghetrytieje …"); with the E matrix replaced by "the digram statistics of the Zodiac 408 plaintext … since the Zodiac 408 is known to be the Zodiac's writing, this might better model the underlying plaintext", the very same search prints text that is nearly readable and "we can complete the solution manually". So at the eyes' scale of label count the attack is not hopeless — it is corpus-bound, and the corpus that works is the maker's own prose, not the language at large.

**S2295-33 — Sanguino, *Spanish Strip Cipher – Part 2* (MysteryTwister C3 challenge statement,
MTC3-SSC-02, March 2014), read in full (10 pp.); Part 1 is the same explanatory text with a different
ciphertext.** This is the challenge sheet written by the author of the Spanish Strip solver line, and it
documents the one real cipher family in the eyes' label band from the *maker's* side rather than the attacker's.
Three facts, none of them in the HistoCrypt volumes. (i) **Its allocation is deliberately uniform, not
proportional**: the sheet first states the textbook expectation — "Normally, the number of homophones in a column
is related with the frequency of a plaintext letter … the column assigned to the letter E should contain more
homophones than the column assigned to the letter N" — and then the fact that matters: "Contradictorily, in the
original variant of SSC a column contains 3 or 4 homophones, regardless of the letters frequency." (ii) **The
codes are a scrambled pool**: "The homophones table contains 99 numbers in the range of 01-99 that have been
randomly entered in the table", so the numeric order of the labels carries no letter order at all — the opposite
of the d'Avaux alphabetical codes (F2295-14) and of the 1637 house band (F2295-5). (iii) **Choice within a column
is free**: "The selection of one of these homophones can be performed either sequentially or randomly", and in the
challenge itself "the homophones were selected randomly during the encryption". The family also carries a random
alphabet, a keyword and an "initial position that is used to shift the random alphabet", so the same plaintext
letter can sit in different columns as the stream advances.

The consequence for the record is a qualification of I2295-1, not a new idea. A 3–4-per-column uniform allocation
is a *third* documented route beside proportional allocation (1637, and Dhavare's assumed worst case) and even
allocation with a usage tally (1649): under it the per-label expected count is the letter's frequency divided by
3 or 4, so the label histogram is *tiered by letter frequency but compressed*, not flat and not proportional to
the text. So the eyes' near-flat counts are not explained by the Spanish Strip style, and the two mechanisms that
do produce flatness remain the proportional allocation (I2295-1's first route) and the 1649 even-allocation plus
tally (its second).

**And the same sheet documents the third mechanism for handle (c).** "The selection of one of these homophones can
be performed either sequentially or randomly" — and the sequential option is a complete explanation of an absent
adjacent repeat needing no mute, no repetition sign and no orthographic double-dropping: a writer who cycles
through a column's 3–4 codes never writes the same code twice in a row, so a doubled plaintext letter is written
as two *different* labels, and a ciphertext with every column holding two or more codes can have no adjacent
equal labels anywhere. Recorded as F2295-33, because it is a different claim from the allocation fact and it is
the only mechanism in this whole reading that produces the eyes' property from *selection order* alone.

---

### Stage 6, continued a fourth time (03:00 → 03:13 UTC)

The named places were read out by the third session, and this lane's `RESEARCH_STATE.md` entry says 2295 takes its
last unread bodies, so the only thing left in the continuation order was a reference bearing on a named handle. The
one picked is the study the record's own Voynich line does **not** hold: `I2137-3` covers authored line edges, and
nothing in `notes/` holds the Voynich repetition or adjacency measurements. Read: Timm, *How the Voynich Manuscript
was created*, arXiv:1407.6639v3 (96 pp. with addendum), §2–§6 and the Discussion. Kept under
`generated/gather_2295_s4/` (`timm.pdf`, `timm.txt`). This is a preprint, not a HistoCrypt paper, and it is read
because it is a maker-side account of exactly the two properties the eyes share with an unread corpus: many
near-repeated passages, and a law about which signs may stand next to each other.

**The repetition profile is measured against real languages, and it is anomalous in one specific way.** Over a
twenty-line window the rate of repeated words falls monotonically with distance *except* for a peak over the three
consecutive lines: "if a word appears in one line there is an increased chance that this word will also appear
within one of the next three lines", and "the increase in repeated words for consecutive lines is a feature which
cannot be found in a Latin or an English text" — the English comparison rises slightly and then stays flat, while
the manuscript's "permanently decreases". The same holds for one-edit variants. The paper's reading is a
self-copying generator, and the *order asymmetry* is its evidence: the second word of a line is a substring of the
first about twice as often (**2.6 %**) as at any other position (**1.3 %**), the reverse is half as frequent, and
"there are 17 cases in which a group with a prefix qok/qot is followed by a similar group with the prefix removed.
But a group without a prefix is never followed by a similar group to which a prefix qok/qot was added" — so the
second group is derived from the first, not the other way round. A *sequence*-level case is recorded too: two
similar five-word sequences on one page, `sal shedy qokal chedy qokedy` and `sal chedy qokedy qokal shed`, both
read as the same source with a modification rule applied and then *inverted*.

**The generation mechanism is a small closed rule set, and it has a length law.** Rules I–IX are: copy a group and
replace glyphs with similarly shaped ones; copy and add glyphs; copy and delete glyphs; combine two groups; split a
combined group; duplicate a group or subgroup; occasionally copy unchanged; add a gallow glyph to a paragraph's
first word. The law that matters for a repeated passage is stated as a prediction of the mechanism and then used as
a refutation of a rival: the method "explains … why repeated sequences with more than five words are missing in the
VMS", and, arguing against a stroke-count encoding, "even for such a method, numerous repetitive phrases, standing
for repeated plain text words, could be expected. Thus, the fact that longer repetitive phrases are missing speaks
against such a method". The adjacency observation is separate and weaker: glyphs fall into two behavioural groups
(vowel-like `o a e i y`; consonant-like the rest), and "glyphs from group II are rarely consecutive", with `e` as
the stated exception — an adjacency law over *classes*, not a rule about repeats.

---

## What the unread volumes establish, handle by handle

### (a) Aligning repeated passages when the alphabet or key is unknown

1. **The word "alignment" is taken.** In this literature it means mapping a transcription onto symbol bounding
   boxes in an image, and every method needs a known transcription of the same document (F2295-7). No paper in
   the four volumes aligns two ciphertext passages to each other.
2. **What actually worked was a twin, a key or a crib.** The commonest route in the corpus is a plaintext twin
   written into the document by its own period reader — interlinear decipherments are the norm in the Nevers and
   Saxon-Polish files (F2295-20) — and where the twin is absent, one was found next door: the 1689 Suriname
   letter was read because the next page in the archive folder held the Dutch text (most likely its period
   decipherment) and the two could be matched by word shape, two characters then ten with the double at
   positions 7–8, after which a single guessed word (*fortressen*) unlocked it (F2295-6). The 1637 German letter was read from a partial solver output plus manual
   close reading, with the period key never found (F2295-5); the 1684 d'Avaux letter from an earlier key of the
   same office plus an ordering guess (F2295-14).
3. **Ciphertext-only statistics failed where the code count was large.** d'Avaux: "too many distinct codes",
   and no continuous two-digit runs for the solver to work on (F2295-14). Santa Maria La Nova: frequency-set
   matching, vowel/consonant partitioning and repetition matching all dead-ended, with several languages
   producing plausible translations at once (F2295-10).
4. **A repeated passage has two uses, and only one of them is a reading.** An exact repeat in a homophonic
   ciphertext is improbable enough to be a *puzzle* (the ○ Charles Quint paper's "how could we see repetitions
   of 11 symbols when the writer surely had two or more choices for each letter"), and a **near** repeat — equal
   except at one inner position — identifies two labels as the same letter. Both are constraints on the pool,
   not text.
5. **A crib can refute and cannot confirm**, by the structure of crib validation itself: an empty key set
   proves the crib wrong, a non-empty one proves only consistency (F2295-16). And a crib-based statistical
   verdict needs both a crib and a structural statistic: 24 known letters in 97 gave odds of thousands to one
   for a *one-to-one* relation (F2295-17).
6. **A position-keyed scheme makes literal repeats impossible by construction.** In the 1486 Florentine cipher
   the row re-anchors after each letter, so the same word at two positions is written with a constant shift of
   the row, and mutes do not advance the anchor (F2295-15); a nomenclator inserted beside the stream breaks the
   alignment wherever a code word appears (F2295-24).
7. **Where the field does align passages, it needs equal-length twins.** Multiple anagramming, "a general
   solution for all transposition ciphers", requires two or more ciphertexts of the *same length* under the same
   transposition, and even then a 14-letter input has six or more valid readings and the original sentence is
   recovered 81 % of the time (F2295-23). The eyes' nine bodies differ in length.
8. **A crib converts repeats into key arithmetic.** In an additive cipher a repeated plaintext letter with the
   same ciphertext letter forces an equality of key digits, and 21 inequalities plus one equality take 99,999
   primers to 1,040, then to 39 (F2295-22). This is the *inverse* of the eyes' handle — there the repeat is in
   the ciphertext and the unknown is the plaintext — and it works only because the plaintext is partly known.

9. **And a repeated passage can be the maker's own copy rather than repeated text (fourth session).** In the
   Voynich the rate of repeated and one-edit words spikes over the next three lines and then decays, "a feature
   which cannot be found in a Latin or an English text", and the difference between two similar groups is
   *directional* — the second is a substring of the first twice as often at line position two, and a prefixed group
   is followed by its prefixless twin 17 times while the reverse never happens (F2295-34). So a near-repeated
   passage in an unread corpus has a second documented cause beside repeated plaintext, and that cause is
   detectable from the text alone by the *ordering* of the difference. The mechanism comes with a length law that
   cuts the other way: the same account holds that "repeated sequences with more than five words are missing"
   precisely because the text was generated by copying, and uses that absence as a refutation of a rival encoding
   (F2295-35). A long matched passage therefore argues *against* a copy-generator and for a text with content.

**What these methods require of a nine-message corpus**, stated as the sources state it:

1. **A plaintext witness.** Either an interlinear or archival twin — in practice a period decipherment
   written beside the ciphertext (F2295-20) — a second page with the reading in the same folder (F2295-6),
   or a crib of tens of letters (F2295-17, where 24 letters of 97 were enough to cut a key
   space from 99,999 to 39). Nothing in these volumes reads a homophonic ciphertext of any length from
   ciphertext alone without either a key, a twin or a crib. The one place the volumes put a scale on the crib
   is a known-plaintext attack on columnar transposition: with pairs "of five times the key length" the
   published success is ≥96 % across keys of 2–20 characters, while a single pair of one key length collapses
   to "2%" at a 20-character key (S2295-29, read, no item) — so a crib is sized in multiples of the key, and
   a key as large as a deck has no crib of that scale anywhere in the eyes' material.
2. **A declared pool structure with hard constraints.** Crib validation is only decisive where the cipher's
   rules forbid most keys (F2295-16); where the only structure is one code per letter, the constraints are so
   weak that most cribs will be found consistent.
3. **A length, not a count.** Language-model decipherment is reported at 200 and 500 characters, with shorter
   texts "significantly" harder (F2295-9); language identification is 56 % at 87 symbols (F2295-12); the
   general bigram substitution needed 750 and resists 600 (F2295-18). A nine-body corpus is therefore strong
   only if the bodies are *pooled*, and pooling is exactly what destroys positional statistics such as the
   repeat at a distance.
4. **Equal lengths, and word boundaries, for the alignment methods that exist.** Multiple anagramming needs two
   or more ciphertexts of the same length under the same transposition (F2295-23), and the automated anagram
   decoder works at 500 characters with the word boundaries kept (F2295-23); the eyes' bodies differ in length
   and carry no spaces, so both preconditions fail.
5. **A homophone-allocation prior.** Every solver here must be told the maximum homophones per letter class or
   the initial multiplicity (F2295-1, F2295-6), and a wrong prior "would often prevent the algorithm from
   converging"; an unknown pool supplies no such prior.
6. **A matched null for any adjacency statistic** (F2295-11), and a matched corpus and century for any
   language model (F2295-9).
7. **And, above all, the system or a sibling of it.** Quantity is not the constraint: a series of at least 147
   short advertisements by one hand stayed unread because the system was unknown, while 2,300 of 3,700
   advertisements were solved where the system was one of about 90 already known (F2295-25). Nine messages
   help only if their system is identified, and identifying it is what the volumes do not provide a
   ciphertext-only method for.
8. **At the short end, the score is not the verdict, and the corpus is the instrument** (fifth session). The
   smallest statistically scored solve in this whole reading is 52 characters, and there a 6-gram table built
   from 10 billion letters *preferred a wrong period*; the solve needed a guessed word, and the companion
   74-character book cipher found its alignment by scanning 31,000 key texts with a readable fragment as the
   verdict (F2295-36). So any method offered for an unknown-alphabet passage alignment either brings a corpus
   larger than the cipher it is aligning or brings a guessed word — the eyes' windows bring neither, which is
   why the only criterion left for them is the structural one in I2295-5.

### (b) Statistics of homophonic ciphertexts with 80–100 labels

1. **Real letter-homophone alphabets of this size exist and are documented**: 85 codes for the letters, 1–8 per
   letter, digits 4–202 (F2295-5); 45 codes *in use* in a single document out of a larger key, 1–5 per letter
   (F2295-6); 10 per vowel and 3 per consonant in 1592 (F2295-3); and at the small end a 36-sign key of which
   only 2 of 7 nomenclature entries are ever used (F2295-13). Two cautions attach to the count itself: the
   observed set is a transcription decision (two "symbols" in the Ramanacoil text were later found to be
   variants of existing ones), and it is a *used* set, not the key's inventory.
2. **Allocation and usage are different quantities.** Allocation is by class (ten per vowel, three per
   consonant) or by measured scale (A 12, C 11, B 10, D 9 in the 1637 key, noted but not understood), while use
   follows the plaintext: the two busiest codes
   are still 'e' in the 85-code letter, and a 1592 clerk simply never used eight of O's ten homophones. The 1637 count pattern covers only A–D.
3. **Size is the binding constraint** for automated attack: at 148 or more symbol types and only 1,000 symbols
   of text, four of five ciphers fell below 5 % decrypted-text accuracy (F2295-1); 200-character ciphers are
   near the floor for language-model decipherment and need higher-order n-grams (F2295-9); at the other end,
   676 labels needed 750 characters, an 8-gram model and a week (F2295-18).
4. **Short passages have skewed counts.** A 1700 snippet "did not contain the most common letters of the German
   alphabet" (F2295-8); at 87 symbols, language identification reaches 56 % top-1 and can rank Latin above
   English (F2295-12).
5. **The whole-distribution statistics that exist are reported as ratios, not as a verdict.** For a ~600-glyph
   inscription the IC is 1.72 against 1.03 for random text and 1.30–1.95 for candidate languages, entropy ≈4.1
   against ≈4.7, and the paper warns that "the IC may vary even significantly" with sample length, so the figure
   is "an indication, more than a prediction" (F2295-21).
6. **The negative that matters: no paper in these volumes treats a pool whose label counts are near-uniform.**
   The full text of all four volumes was searched for `uniform frequenc`, `flat frequenc`, `equal frequenc`,
   `nearly uniform`, `close to uniform`, `almost uniform`, `uniform distribution of symbols`, `evenly
   distributed`, `equally often`, `same number of times`, `flatten`, `flat distribution`, `obscur…frequenc`
   and `hide…frequenc`; the only hits are two generic statements that homophones "obscur[e] frequency
   differences" and that graphic signs "were evenly distributed", neither of which is a model of a flat pool.
   The whole statistics literature here assumes counts that track the plaintext; a flat profile is outside
   what the field models. One clarification the volumes do supply: when this literature calls a ciphertext
   "flat" it means an index of coincidence near the alphabet's reciprocal — K4 is called flat at IC 0.03608
   "close to the value 1/26 = 0.03846", produced by a running key — not counts equal at the reciprocal of the
   *label* count. Those are different quantities, and only the second is what the eyes' histogram shows
   (F2295-17).
7. **The flat case is not an absence in the literature — it is the definition (second session).** Kopal's
   HistoCrypt 2019 paper states the design goal plainly: homophonic substitution "flattens the frequencies of
   single letters, thus, in the perfect case, the ciphertext letters are uniformly distributed", and because
   "the homophonic substitution only flattens the 1-grams", every attack in the field "make[s] use of n-gram
   statistics wit[h] n > 1" (F2295-26). So the eyes' near-flat histogram is the textbook *perfect* homophone
   case, which means (i) no 1-gram statistic can be evidence for or against a reading, and (ii) the pool's
   information sits entirely in n > 1 structure and in the allocation, not in the counts. The volumes' silence
   is therefore not ignorance of a strange object; it is that a perfect pool leaves nothing in the 1-grams to
   write about. A third allocation style, found in the 2022 volume in the second session, shows how a flat pool
   could arise *without* proportional allocation: codes "evenly distributed over the letters to make cryptanalysis
   harder", with the encrypter tallying code use on a separate sheet (F2295-27). Under that style the counts are
   flat because the *allocation* is even and the *usage* is tallied, not because the allocation copies the text's
   frequencies — so I2295-1's "allocated from this text's own frequencies" is one of two flat-count mechanisms
   and must be stated as such.
8. **The one real 81–100-label field cipher is issued with a per-letter multiplicity, and every published success
   on it depends on that prior (F2295-27).** The Spanish Strip Cipher has 27 × 3–5 = 81–100 homophones as digit
   pairs 00–99; at 201 letters it was read at ~90 % *given* a 3–5-per-letter table structure, and at 1,000 letters
   the published success rate falls from ~100 % at 28 homophones to ~40–45 % at 55–65. That is the closest
   published measurement to the eyes' label count, and its precondition — a known multiplicity per letter — is
   exactly what an unknown pool does not supply.
9. **The ceiling that matters is the label count, and above about a hundred labels the field's best algorithm is
   expected to fail at any length (F2295-30).** The published attack's measured envelope is 300–10,000 characters
   at 27–100 symbols over more than a thousand synthetic cases, and its own verdict is that at 100 or more symbols
   "our results are likely to be poor, regardless of the size of the length". Its worst-case prior is a flattener
   (about 12 % of the symbols to E), and its outer hill climb recovers that allocation well enough that being given
   the true one changes little — so at a fixed label count, neither length nor allocation is the blocker. For a
   pool of the eyes' size this is the one number in the whole reading that is neither a length rule nor a corpus
   rule: the attack is inside its operable band, and the band's failure edge is only ~17 labels away.
10. **At the eyes' label count the published attack is not hopeless but *corpus-bound* (F2295-31).** The same
    search on a 340-character, 65-symbol challenge prints salad under English digrams and near-readable text under
    the digrams of the maker's own 408-character message, enough to "complete the solution manually"; the Z340
    attempt beside it fails and prints salad. So the published envelope at 83 labels is: unsolvable on a general
    corpus, solvable when the model is the writer's own prose. That is a requirement a nine-message corpus cannot
    meet from inside itself — it needs the makers' other writing, which is document-side and was not part of this
    step's reading.
11. **The eyes' 81–100-label band has a real member described from the maker's side, and its allocation is uniform
    by design, not proportional (F2295-32).** The Spanish Strip's original variant gives "3 or 4 homophones,
    regardless of the letters frequency", with 99 codes "randomly entered in the table", free choice inside a
    column, and a full key of keyword + random alphabet + initial shift. That is a third allocation style beside
    proportional (1637, Dhavare's worst case) and even-plus-tally (1649). Its counts are compressed-frequency
    tiers, not flat, so this family does not produce a pool like the eyes'; and because its codes are a scrambled
    pool, nothing about the label's numeric order carries letter information — which is the exact opposite of the
    ordered-code footholds that read the Nevers, d'Avaux and 1637 documents.
12. **The entropy figure behind every unicity argument is not measurable, and the published proof is generic**
    (fifth session). N-gram counting is reliable only "up to n = 4", acquires "increasing statistical noise" to
    "up to 14", and beyond that is "statistical noise only", with the thresholds set by corpus size; even a
    450-million-word corpus leaves about 2^31 letter n-grams, so past order 30 every n-gram occurs once
    (F2295-37). So the plaintext-entropy term that decides whether a 1,000-character reading is unique cannot be
    estimated from text — it must be assumed — and the assumed value moves the published unicity interval by
    tens of characters. This is the honest limit on "the messages are long enough": length is necessary
    (F2295-30) and, in a well-specified system, sufficient (S2151-12); what is not available is an independent
    measurement of the redundancy term that both rest on.

### (c) How adjacent repeats are suppressed

1. **A dedicated single code for doubled letters** — the field's own term is a **repetition sign**, "an
   operational code element which indicates that the preceding letter in the revealed plaintext has to be
   repeated" — is documented three times in the 16th century: the 1592 French digit cipher's dotted codes
   for LL/SS (F2295-3), the same archive's 1591 cipher with a "double letters" option, and the 1547 Imperial
   key's numeric codes for `cc`, `ll`, `mm`, `nn`, `rr`, `ss` (○ held). Because the sign does the doubling,
   the ciphertext shows the letter once and has no adjacent repeat at that place.
2. **A mute between the doubled pair** is the second documented mechanism (1629 imperial order, held F2292-22:
   eleven of sixteen nulls sit between two identical letters).
3. **Syllabic and ligature signs swallow the pair**: a double-letter ligature is one vocabulary element, and
   syllabic ciphers must be told whether "repeated letters (e.g. LL, SS, TT) are represented by dedicated
   symbols" (F2295-1).
4. **Not every maker suppressed them.** The 1689 Suriname ciphertext writes a doubled letter as a doubled code,
   and that doubled position is exactly what identified the plaintext twin (F2295-6).
5. **An adjacency property needs a length-matched null** before it is evidence: a 12-symbol run with no two
   adjacent symbols sharing a property occurs in 27.4 % of length-matched random-key encipherments (F2295-11).
6. **And doubles can be removed before the cipher starts.** The epigraphic and chancery convention omits one of
   a doubled pair, which the Santa Maria La Nova paper notes "automatically result[s] in a lower IC" (F2295-21),
   and the Vatican study records the same practice. So a text with no adjacent repeats need not have a mute
   class, a doubling code or any cipher rule at all — the orthography can have removed the doubles.

7. **And it can be a matter of *selection order* with no device at all (third session).** A writer with 3–4
   codes per letter who takes them "sequentially" (F2295-33), cycling through the column, never writes the same
   code twice in a row; with every column holding two or more codes, no adjacent equal labels can appear
   anywhere. So the property can be produced by choosing among codes the maker already had, which is why it
   carries no information about pool size, allocation or orthography.

8. **Suppression can be *windowed*, not only adjacent (second session).** Z340 shows "an unusual absence of
   repetitions of symbols appearing within the same horizontal window of length 17", with nine rows holding no
   repeated symbol at all, a departure the solvers found "statistically significant compared to random
   scrambles" and read as a "purposeful process" implying normal horizontal assignment order (F2295-28). So the
   eyes' property has a closer documented cousin than adjacency alone: a maker can enforce a minimum separation
   between equal signs across a window, which is a stronger and more visible design choice than suppressing only
   the doubled pair, and it is a choice a reader can detect from the gap profile (I2295-4).

9. **An adjacency law can sit at the class level, and one maker both suppresses and creates repeats (fourth
   session).** In the Voynich the observed law is over classes, not labels: glyphs behave as vowel-like (`o a e i y`)
   and consonant-like (the rest), and "glyphs from group II are rarely consecutive", with `e` as the stated
   exception (F2295-35). So an unread script can show a strict adjacency structure whose units are *behavioural
   classes* rather than signs, and that structure is detectable and is read by its students as encoding or
   orthographic design. The same maker's rules also "duplicate a group or subgroup" (`oeoe`, `chechey`), i.e.
   adjacent identical *subgroups* are produced on purpose — so suppression at one level and creation of adjacency at
   another coexist in one system, and a no-adjacent-repeat property in the eyes cannot be read upward into any claim
   about the maker's treatment of repeated words.

**What this means for I2289-1.** The absence of adjacent repeats in the eyes selects *a convention*, not a
cipher family: it is what a doubling code or a mute class produces, and it is not what a doubled-code cipher
produces. The record's own no-double null calibration (0.087 % Finnish, 11.58 % English, quoted in `IDEAS`)
already says the property is weak evidence; the volumes add the mechanism list that makes it weak, and the
counter-case that shows a maker may simply write the double twice.

---

## Sources

▲ = read this step and counted; ○ = held body re-read for a new angle (earns nothing).

| id | source | read | date | ▲/○ |
|---|---|---|---|---|
| S2295-1 | Lasry, *Deciphering Historical Syllabic Ciphers*, HistoCrypt 2024, pp. 174–182, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/Proceedings_HistoCrypt_2024.pdf#page=183> (volume DOI <https://doi.org/10.58009/aere-perennius0084>) | abstract, §1–3, §4 (all parameters), §5.1–5.5, §6 and Fig. 2's table, §7 | 2024-06-25/27; read 2026-12-08 | ▲ |
| S2295-2 | Desenclos & Lasry, *An early French digit cipher: deciphering a letter from the King of France to the Duke of Nevers (1592)*, HistoCrypt 2024, pp. 46–56, same PDF `#page=55` | §2–4, transcription, key notes, App. 2–4 discussed | 2024-06; read 2026-12-08 | ▲ |
| S2295-3 | Waldispühl & Kopal, *Decipherment of a German encrypted letter sent from Sigismund Heusner von Wandersleben to Axel Oxenstierna in 1637*, HistoCrypt 2024, pp. 249–253, same PDF `#page=258` | §3 (the cipher), §4, §5–5.3, §6 (plaintext) | 2024-06; read 2026-12-08 | ▲ |
| S2295-4 | Dinnissen & Kopal, *Send someone to finish Fredenburgh's works. A Dutch ciphertext (1689) from Suriname*, HistoCrypt 2024, pp. 57–67, same PDF `#page=66` | §1–2.3 (all four attempts), §3.1–3.2, §4.2 | 2024-06; read 2026-12-08 | ▲ |
| S2295-5 | Garcia, Torras, Fornés & Megyesi, *Exploring the Alignment of Transcriptions to Images of Encrypted Manuscripts*, HistoCrypt 2024, pp. 103–107, same PDF `#page=112` | abstract, §1–4 | 2024-06; read 2026-12-08 | ▲ |
| S2295-6 | Rous, *The Keys of Diplomacy. The encrypted correspondence of Saxon-Polish Ministers Wackerbarth and Flemming 1700–1720*, HistoCrypt 2024, pp. 215–219, same PDF `#page=224` | §4–7 | 2024-06; read 2026-12-08 | ▲ |
| S2295-7 | Bonavoglia, *The enigma of Lorenzo Ventura's cipher*, HistoCrypt 2024, pp. 27–36, same PDF `#page=36` | §1–6 | 2024-06; read 2026-12-08 | ▲ (read; no item) |
| S2295-8 | Megyesi, Sikora, Fornmark, Waldispühl, Kopal & Mikhalev, *Historical Language Models in Cryptanalysis: Case Studies on English and German*, HistoCrypt 2023, pp. 120–129, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/Proceedings_HistoCrypt_2023.pdf#page=131> | §1, §4.2, §4.2.2, §5–§7 | 2023-06; read 2026-12-08 | ▲ |
| S2295-9 | Palma, *Encrypted epigraphy — the case of a mysterious inscription in the Neapolitan church of Santa Maria La Nova*, HistoCrypt 2023, pp. 139–147, same PDF `#page=150` | §1–2, §6–8 | 2023-06; read 2026-12-08 | ▲ |
| S2295-10 | Hauer, Choi, Sundar, Hindle, Smallwood & Kondrak, *Experimental Analysis of the Dorabella Cipher with Statistical Language Models*, HistoCrypt 2021, pp. 70–79, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/HistoCrypt2021.pdf#page=81> | §1–2, §4 (methods), §6.1–6.4, §7 | 2021-06; read 2026-12-08 | ▲ |
| S2295-11 | Dinnissen & Kopal, *Island Ramanacoil a Bridge too Far. A Dutch Ciphertext from 1674*, HistoCrypt 2021, pp. 48–57, same PDF `#page=59` | §1, §6.1–6.3 | 2021-06; read 2026-12-08 | ▲ |
| S2295-12 | Lasry, *Deciphering a Letter to Louis XIV from his Ambassador to the Dutch Republic, le Comte d'Avaux, 1684*, HistoCrypt 2021, pp. 94–100, same PDF `#page=105` | §1–3 | 2021-06; read 2026-12-08 | ▲ |
| S2295-13 | Vito, *A Florentine "polyalphabetic" cipher in the 15th century*, HistoCrypt 2025, pp. 141–148, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/HistoCrypt_2025_proceedings.pdf#page=155> (volume DOI <https://doi.org/10.58009/aere-perennius0158>) | §1, §3, App. A–B | 2025-06-16/18; read 2026-12-08 | ▲ |
| S2295-14 | Megyesi, Fornés, Héder, Heil, Kopal, Láng, Rattenborg & Waldispühl, *Decipherment of Historical Manuscripts with Unknown or Rare Writings: The DESCRYPT Project*, HistoCrypt 2025, pp. 101–105, same PDF `#page=115` | abstract, §1 | 2025-06; read 2026-12-08 | skim |
| S2295-15 | Ekhall, *Playfair crib validation as a constraint satisfaction problem*, HistoCrypt 2025, pp. 52–59, same PDF `#page=66` | §1–4 (constraints, CSP, the two-sided verdict) | 2025-06; read 2026-12-08 | ▲ |
| S2295-16 | Dunin, Van Eycke, Helm & Schmeh, *Solving a 750-Letter General Bigram Substitution Challenge*, HistoCrypt 2025, pp. 133–140, same PDF `#page=147` | abstract, §1 | 2025-06; read 2026-12-08 | ▲ |
| S2295-17 | Bean, *Cryptodiagnosis of "Kryptos K4"*, HistoCrypt 2021, pp. 25–33, `HistoCrypt2021.pdf#page=36` | §1–2.4 | 2021-06; read 2026-12-08 | ▲ |
| S2295-18 | Pierrot, Desenclos, Gaudry & Zimmermann, *Deciphering Charles Quint (a diplomatic letter from 1547)*, HistoCrypt 2023, pp. 148–159, `Proceedings_HistoCrypt_2023.pdf#page=159` | §3.2–3.4 only | 2023-06; re-read 2026-12-08 | ○ held (S2292-4) |
| S2295-19 | Wase, *The Upplandic Non-Lexical Rune Stones: Ciphers or Nonsense?*, HistoCrypt 2021, pp. 143–147, `HistoCrypt2021.pdf#page=154` | §2–4 | 2021-06; read 2026-12-08 | read, not counted |
| S2295-20 | Zajac, Selep & Antal, *Solving Anagrams with Integer Linear Programming*, HistoCrypt 2025, pp. 149–154, same PDF `#page=163` | abstract, §1, §4–6 | 2025-06; read 2026-12-08 | ▲ |
| S2295-21 | Dunin, Müller & Schmeh, *French encrypted newspaper advertisements in the 19th century*, HistoCrypt 2024, pp. 68–75, same PDF `#page=77` | abstract, §1–6 | 2024-06; read 2026-12-08 | ▲ |
| S2295-22 | Foxon, *Machine learning for text classification in classical cryptography*, HistoCrypt 2025, pp. 60–64, same PDF `#page=74` | abstract, §1, §3–4 | 2025-06; read 2026-12-08 | ▲ (read; feeds F2295-10) |
| S2295-23 | Mikhalev, Kopal, Esslinger, Waldispühl, Láng & Megyesi, *What is the Code for the Code? Historical Cryptology Terminology*, HistoCrypt 2023, pp. 130–138, same PDF `#page=141` | §3, §5 (the definition list) | 2023-06; read 2026-12-08 | ▲ (read; feeds F2295-3) |
| S2295-24 | Lang & Piorko, *An alchemical cipher in a shared notebook of John and Arthur Dee (Sloane MS 1902)*, HistoCrypt 2021, pp. 90–93, same PDF `#page=101` | §2–3 | 2021-06; read 2026-12-08 | ▲ (read; feeds F2295-8) |
| S2295-25 | Hauer & Kondrak, *Decoding Anagrammed Texts Written in an Unknown Language and Script*, TACL 4 (2016) 75–86, <https://aclanthology.org/Q16-1006.pdf> | abstract, §1, §5 (the anagram task), Table 2 | 2016; read 2026-12-08 | ▲ Stage 6 reference (feeds F2295-23) |
| S2295-26 | Kopal, *Cryptanalysis of Homophonic Substitution Ciphers Using Simulated Annealing with Fixed Temperature*, HistoCrypt 2019, pp. 107–116, ECP 158:12, <https://ep.liu.se/ecp/158/012/ecp19158012.pdf> | §1, §2, §3.1–3.2, §5.4, §6 | 2019-06-12 (Mons); read 2026-12-08 | ▲ Stage 6 reference, first-hand (feeds F2295-26, -27) |
| S2295-27 | Antal & Zajac, *Can Artificial Intelligence Solve the Mysterious Anagram From the Church of the Poor Clares in Bratislava?*, HistoCrypt 2024, pp. 1–10, `Proceedings_HistoCrypt_2024.pdf#page=10` | abstract, §2.1–§7 | 2024-06; read 2026-12-08 | read; no item of its own (feeds F2295-26's counter-case) |
| S2295-28 | Dinnissen & Araújo, *Prey to a Privateer. Two Portuguese Ciphertexts from 1649*, HistoCrypt 2022, <https://ecp.ep.liu.se/index.php/histocrypt/article/view/392> (22-page PDF incl. appendices) | abstract, §1 (the two ciphertexts), §5.1–5.4, §6 | 2022-06; read 2026-12-08 | ▲ (feeds F2295-27) |
| S2295-29 | Leierzopf, *Evaluating Deep Learning Techniques for Known-Plaintext Attacks on the Complete Columnar Transposition Cipher*, HistoCrypt 2022, <https://ecp.ep.liu.se/index.php/histocrypt/article/view/394> (9 pp.) | abstract, §4 (the five length settings), Tables 1–2 | 2022-06; read 2026-12-08 | read; no item (one sentence added to the (a) requirements) |
| S2295-30 | Oranchak, Blake & Van Eycke, *The Solution of the Zodiac Killer's 340-Character Cipher*, arXiv:2403.17350v1, <https://arxiv.org/abs/2403.17350> | abstract, §1.4, §5.2–5.5 (multiplicity, the period-19 statistic, the crib) | 2024-03-26; read 2026-12-08 | ▲ (feeds F2295-28, I2295-4) |
| S2295-31 | Lasry, *Deciphering a Letter from the French Wars of Religion*, HistoCrypt 2022, <https://ecp.ep.liu.se/index.php/histocrypt/article/view/402> (6 pp.) | §1–2 in full | 2022-06; read 2026-12-08 | ▲ (feeds F2295-29) |
| S2295-32 | Dhavare, Low & Stamp, *Efficient Cryptanalysis of Homophonic Substitution Ciphers*, Cryptologia 37(3):250–281, author copy <https://www.cs.sjsu.edu/faculty/stamp/RUA/homophonic.pdf> (DOI of record <https://doi.org/10.1080/01611194.2013.797041>) | §2.2–2.4, §4.2–4.3, §5.1–5.4, §6.1–6.3, §7 | 2013-07-08 (preprint 2012-01-24); read 2026-12-08 | ▲ (feeds F2295-30, -31) |
| S2295-33 | Sanguino, *Spanish Strip Cipher – Part 2* (MysteryTwister C3 challenge statement, MTC3-SSC-02), <https://mysterytwister.org/media/challenges/pdf/mtc3-sanguino-02-SSC-02-en.pdf> (Part 1: `mtc3-sanguino-01-SSC-01-en.pdf`, same text) | all 10 pp. (encryption, the six hints) | 2014-03-10; read 2026-12-08 | ▲ (feeds F2295-32) |
| S2295-34 | Timm, *How the Voynich Manuscript was created*, arXiv:1407.6639v3, <https://arxiv.org/abs/1407.6639> (96 pp. incl. addendum) | §2 (glyph groups I/II, the adjacency observation), §3 (repetition over 20 lines, Latin and English controls), §4 (rules I–IX), §5 (order asymmetry, 2.6 % vs 1.3 %, the 17-vs-0 prefix cases), §6 (the two five-word sequences), Discussion | 2014-07-24 (v3 2015-12-09); read 2026-12-08 | ▲ Stage 6 reference, fourth session (feeds F2295-34, -35) |
| S2295-35 | Bean, *The Use of Project Gutenberg and Hexagram Statistics to Help Solve Famous Unsolved Ciphers*, HistoCrypt 2020 (ECP 171:5), pp. 31–35, <https://ep.liu.se/ecp/171/005/ecp2020_171_005.pdf> | §1 (n-gram tables and scoring), §2 (the table sizes of the field), §3 (the 52-letter IRA cipher: period local minimum, the forced word, the key phrase), §4 (the 74-letter Thouless book cipher: 31,000 books, five days, the readable phrase as verdict), §5 | 2020-05-19 (conference cancelled); read 2026-12-08 | ▲ fifth session (feeds F2295-36) |
| S2295-36 | von zur Gathen & Loebenberger, *Why One Cannot Estimate the Entropy of English by Sampling*, J. Quantitative Linguistics 25 (2017) 77–106, author copy <http://vonzurgathen.online/wp-content/uploads/2018/11/2017GathenLoebenbergerEnglishEntropy.pdf> (DOI of record <https://doi.org/10.1080/09296174.2017.1341724>) | abstract, §1, the COCA letter/polygram computation, the trichotomy statement and proof sketch, §8 and Notes 1–2 | 2017 (print 2018); read 2026-12-08 | ▲ fifth session (feeds F2295-37) |
| S2295-37 | Láng, *Colonnele Frank's Indecipherable Chiffre*, HistoCrypt 2022 (ECP 188:14), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/400/358> | abstract, §1 (the collection, the DECODE record) | 2022-06-09; read 2026-12-08 | read; no item (off-handle; its citation opened R2295-9) |
| S2295-38 | Megyesi, Tudor, Láng, Lehofer, Kopal & Waldispühl, *What Was Encoded in Historical Cipher Keys in the Early Modern Era?*, HistoCrypt 2022 (ECP 188:18), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/404/362> | abstract, §1, the nomenclature-type census | 2022-06-09; read 2026-12-08 | skim; no item (nomenclature contents, no pool or adjacency) |
| R2295-7 | `decode.mozgan.me` (and `www.mozgan.me/decode/`), the DECODE database's former address | — | 2026-12-08 02:49 | route; **expired certificate**, 302 to a parked domain |
| R2295-8 | `de-crypt.org/decrypt-web/RecordsSearch`, `/RecordsList` (200, 506 pages, sort params only), `/api/records` (**401**), `/Record?id=1120`, `/RecordDetails?id=1120`, `/RecordView?id=1120` (all **404**); `decode.ut.ee`, `decode.histocrypt.eu`, `decode.histocrypt.org` (no DNS) | — | 2026-12-08 02:49–03:04 | route; a PHPMaker-style list with no record-id link in the markup and no anonymous API; every guessed detail path refused |
| R2295-1 | CORE v3 outputs API, `/v3/outputs/758311610` | — | 2026-12-08 | route; metadata + two OA locations |
| R2295-2 | `urn.kb.se` → `su.diva-portal.org` record; `FULLTEXT01.pdf`; DiVA OAI-PMH | — | 2026-12-08 | route; Anubis challenge / 404 / noRecordsMatch |
| R2295-3 | `dspace.ut.ee/server/api/core/bitstreams/…/content`; OpenAlex `locations`; Unpaywall; BASE search API; CORE `/download` | — | 2026-12-08 | route; timeout / same URL / 404 / IP-denied / Cloudflare |
| R2295-4 | `apprendre-en-ligne.net` PDF directory listing | — | 2026-12-08 | route; four HistoCrypt files, **no 2026 volume** |
| R2295-5 | `dspace.ut.ee/.../bitstreams/31718ebb-…/content` (retry), `export.arxiv.org/api/query?search_query=all:"alphabet identification" AND all:cipher`, `api.semanticscholar.org/graph/v1/paper/search` | — | 2026-12-08 02:30–02:36 | route; timeout again / `totalResults 0` / 429 rate-limited |
| R2295-6 | `ecp.ep.liu.se` issue archive (re-checked); mirror listing (re-checked) | — | 2026-12-08 02:29 | route; six issues, stops at 2023; still four HistoCrypt files, no 2026 |
| R2295-9 | `decrypt.ponens.org/decrypt-web/RecordsView/1910`, `/RecordsList`, `/RecordsSearch` (cited by S2295-37) | — | 2026-12-08 03:13–03:16 | route; host answers (200), metadata visible for record 1910 (Type: Key; Homophonic substitution, Nomenclatures; 26 images), but **images are "Authentication required"** and the list's GET search param is ignored, so no key transcription; not attempted beyond that |
| R2295-10 | `core.ac.uk/works/420076848` (2026 alphabet-identification body, new address) | — | 2026-12-08 03:14 | route; **403**, Cloudflare challenge page |

Every row carries a link and a date; the four R rows are routes and earn nothing. Provenance: all HistoCrypt
bodies were read from one public teaching mirror, not from the publisher; each volume's DOI is recorded so the
text can be re-checked. The mirror's PDFs are typeset proceedings; the OCR text layer mangles accents (e.g.
"Mart´ın", "d'Avaux") and the collapse of the `ﬁ`/`ﬂ` ligatures; quotations above were taken from the extracted text and
re-checked against the page markers. S2295-7, -19, -21, -22 and -23 are read but earn no item of their own:
S2295-23 (terminology) and S2295-21 (advertisement corpus) feed F2295-3 and F2295-25, S2295-22 feeds
F2295-10, and S2295-7 (Ventura) and S2295-19 (Wase) feed nothing here. S2295-14 is a skimmed project
announcement. Provenance note 2:
S2295-20 is a methods paper on anagram ILP and is cited here only for the multiple-anagramming precondition and
the ambiguity numbers, which are the paper's own reported results.

---

## Information

| id | source | information |
|---|---|---|
| F2295-1 | S2295-1 | **A real syllabic inventory runs 101–219 symbol types, and the count, not the key space, is what defeats the solver.** Ten solved or evaluated ciphers carry 101, 109, 113, 123, 134, 148, 156, 156, 178 and 219 distinct symbols. With the text cut to 1,000 symbols, four of the five ciphers with 148 or more symbol types fell below 5 % decrypted-text accuracy (the fifth, at 178 types, to 35 %), while at full length the ten cases reach **35–96 %** text accuracy and **18–68 %** key accuracy; key accuracy is always lower because rare symbols are dropped. [Corrected in this step's second pass: an earlier draft of this row compressed that table to "every cipher above 150 types" and "27–86 %", which the table does not say.] The solver's move is a swap, so the number of symbols per vocabulary element is held constant, and it must be given the maximum homophones per vowel and consonant plus the decomposition scheme, since "a wrong selection would often prevent the algorithm from converging". 4-grams are the most effective order and n-grams must be built on vocabulary elements. |
| F2295-2 | S2295-1 | **Diacritics multiply the inventory, and irregular marking destroys the algebra.** 17 consonants × 5 vowels needs 85 further CV symbols; the usual construction marks a base code ("if the numerical symbol 36 represents the letter T, 36: … could represent the syllable TA"), and two marks may give CCV or CVC. Regular sets are exploitable ("if we know that 36: represents TA, and that 46. represents CI, then 36. is likely to represent TI"), but in irregular sets "36: means TA, but 46' means CA", or the mark sits on an unrelated code; the authors deliberately did not exploit regularity so as to cover the general case. |
| F2295-3 | S2295-2, S2295-23 | **The 1592 French digit cipher allocates by class and gives doubled consonants their own codes.** The original table (BnF fr. 3995 fol. 141) has "10 homophones for each vowel … three homophones per consonant, except for X, Y, and Z which have only two", plus "additional groups for nulls and for doubled consonants"; the reconstructed key had already shown "the symbols with a 'o' on top were found to represent doubled consonants, e.g. LL or SS". The writer used only two of O's ten signs. The mechanism has a standard name in the field's own terminology: a **repetition sign** is "an operational code element which indicates that the preceding letter in the revealed plaintext has to be repeated" — so the doubled letter is written once and the sign does the doubling, which is why such a ciphertext has no adjacent repeats; it is a different class from a null, which is "a fake code element that encodes an empty string in the plaintext" (S2295-23). |
| F2295-4 | S2295-2 | **A plaintext twin and a wrong decomposition prior: how the 1592 letter was actually read.** 742 groups were segmented on the assumption that three-digit groups starting with 1 were nomenclature or nulls; "This assumption … turned out to be only partially correct" — 121, 124, 130 were nulls but 100, 101, 102 were P's homophones — yet it sufficed for Kopal's ciphertext-only solver to give Middle French fragments. The letter is a *duplicata* of one already sent, and its plaintext is transcribed in the paper; the recovered key is "essentially correct, but incomplete" because a short letter only exercises part of a table. |
| F2295-5 | S2295-3 | **An 85-code letter-homophone alphabet, with a frequency profile that still tracks the plaintext.** The 1637 cipher has "85 homophones for the plaintext alphabet letters", digits 4–202, dots separating codes, a separate three-digit nomenclature, "a maximum of eight homophones for the letter 'e' and a minimum of one … for the letters 'k' and 'p'". Despite that, "the two most frequent represent the letter 'e' (despite the high amount of homophones)" and singletons are nomenclature candidates; the difficulty is the homophone-to-length ratio, since "some homophones occurred only once or twice in the whole text". A pattern in the counts ("12-A, 11-C, 10-B, 9-D") was noticed but not exploited, and 4,067 tokens of the same writer were "too limited" for a writer-specific dictionary. |
| F2295-6 | S2295-4 | **A ciphertext with a plaintext twin, doubled letters written as doubled codes, and 45 codes in use.** In the 1689 Suriname letter "both pages the first word has two characters, the second word ten with double '6' and double 's' on position 7 and 8"; pinning that word to *fortressen* in CrypTool 2 was "the breakthrough". Only 45 unique codes appear in the document (21 Latin letters, 8 numbers, 7 Greek letters, 1 astrological symbol, 8 other symbols, 4 punctuation codes) although each letter holds 1–5 homophones; 2 of 7 nomenclature elements are used; the word CEYLON is spelled out 65 times rather than coded. The near-copy keys of 1739 share **71 %** of assignments (73 % of code elements) and their successor **78 %**; the paper's own rule of thumb is that "with a shared assignment of 50 % onwards a plaintext is sufficiently readable to be able to reconstruct the original key". The second page proves, by its missing words and an inserted '^ schip', to be "most likely … the decrypted plaintext from the ciphertext" — the twin is a *period decipherment* written beside the cipher, not an independent original. The encryptor himself made nine wrong code assignments. CT2's analyzer needs the transcription mode, the initial homophone multiplicity ("e.g. to 2 for a simple homophonic substitution cipher") and the language, and failed on its first attempt. |
| F2295-7 | S2295-5 | **"Alignment" in this literature is text-to-image, needs the transcription as ground truth, and is measurably imperfect.** The task is "to find the bounding boxes of the transcribed symbols in the image", because most transcriptions "are provided at line or page level"; the CTC-based methods work by "forc[ing] the known ground truth sequence when decoding". No method here aligns two ciphertext passages, and none works without a transcription of the same document. The measured ceiling bounds any label count taken from images: average IoU of the predicted symbol boxes is **0.807** on Copiale (253,747 training line fragments from 648 lines; Hits@50 0.952, Hits@75 0.763) and **0.545–0.654** on the harder Borg cipher (Hits@50 0.678–0.797, Hits@75 0.284–0.429), and the regularized variants that reduce overconfidence score *lower* on the clean cipher (0.763). |
| F2295-8 | S2295-6 | **A key has a "fingerprint", and a short passage can lack the language's commonest letters.** "Each cipher has a specific structural image, comparable to a fingerprint. This 'fingerprint' consists of the representation, the rule system, the scope, and the specific non-values. In particular, the number of digits, the lowest and highest assigned number, and the exact specification of the non-values provide important clues" — used to identify an unlabelled nomenclator among tens of thousands. One 1700 passage was hard "because the few snippets of text did not contain the most common letters of the German alphabet. O, C, H, G, and B often appear, while K is only included once". Ciphers were renewed every few years across "more than 130 letters with twenty cipher documents". The negative that makes the fingerprint necessary: a cipher table found beside a ciphertext need not be its key — in the Dee notebook an unsolved ciphertext sits next to a Bellaso/Della Porta-style table of thirteen reversible alphabets, and the authors note the table "could have been used to encode the ciphertext but it could just the same have been a (possibly unsuccessful) attempt at solving the ciphertext" (S2295-24). So possession of a table is not identification, and only the fingerprint (or the reading) settles it. |
| F2295-9 | S2295-8 | **Historical language models: 200 and 500 characters, and the n-gram order that goes with length.** Ciphertext lengths were fixed at 200 and 500 because "generating shorter ciphers would significantly increase the level of decipherment difficulty"; keys mixed "1, 2, 3, 4, and 5 code elements". A century-matched model beats a Gutenberg model for 17th-century-or-earlier English (19th-century-or-earlier German); longer ciphertexts score better; "shorter texts require higher order n-grams; the 5-gram models performed better … on the 200 character long text", while 4-grams lead for older texts. A model earns a point only at ≥80 % accuracy. |
| F2295-10 | S2295-9 | **Several languages can each produce a plausible translation of one short unknown-script text.** AZdecrypt was run over Latin, Hungarian, Czech, Romanian, Albanian and Church Slavonic: "Feeding Google Translate with some of the outputs' snippets from Latin or Hungarian, we are faced with fascinating translations of outstanding coherence. In spite of this, they cannot be correct at the same time". The same trap is measured elsewhere in the volume: a four-class classifier separates meaningful English from three kinds of gibberish at about **94 %** nested-cross-validated accuracy, yet the hardest class is "English-Like Random", whose unigram distribution is "identical … by design" to real English, and a real ciphertext (Dorabella) is placed "on the boundary between the clusters of English Corpus and English-Like Random text". The statistical screen is structural: substituting the eight commonest glyphs with V leaves "plenty of all-consonants 3-, 4 and 5-grams … Usually, three consonants in sequence are already pretty seldom, five almost impossible", which is read as evidence for transposition or randomness. |
| F2295-11 | S2295-10 | **An adjacency statistic calibrated at the same length.** For the Dorabella cipher's "long series of symbols … with no repeat of a symbol with the same number of semicircles", 100,000 length-87 English samples enciphered with random Dorabella keys give a mean longest such run of **10.23**, and **27,472 of 100,000** samples contain a run of 12 or more — so the observed 12 "are not sufficiently improbable to dismiss the cipher". The companion count is 13 mirrored adjacent pairs against a mean of 3.64 (123/100,000 at ≥13), and the authors suggest mirrored pairs "could have been used by Elgar to represent double letters". |
| F2295-12 | S2295-10 | **Short-cipher language identification, measured, with a ranking that shows a score is not a verdict.** On 87-character space-free ciphers the TRIAL method reaches mean MRR **0.13** with the correct language at average rank 52.6 (unigram 0.02, rank 120), and in a separate five-language test on 87-character ciphers the averages are MRR **0.73** and top-1 accuracy **56 %**; applied to Dorabella it ranks Latin first, Aceh second and English third, which the authors interpret with the context rather than the score. Its solvers also "fail to produce any readable decipherment" on an 87-symbol MASC, and both text solvers are "very low" on short samples, so the music test had to use ~20,000-note samples. |
| F2295-13 | S2295-11 | **A 36-sign key with unused codes, and transcription allographs that inflate the observed label set.** "The key consists of 36 graphical signs"; only 2 of 7 nomenclature elements occur; CEYLON "occurs 42 times in Letter One and 23 times in Letter Two … as separate alphabetic letters instead of using the corresponding nomenclature element". The transcription team "did identify two symbols in the ciphertext, which in retrospect were differently written variants of existing symbols", and the paper's advice is to create a new symbol when in doubt rather than merge — so the count of distinct signs is a transcription decision. |
| F2295-14 | S2295-12 | **Order, not statistics, was the foothold on a large-code cipher, and the statistics failed for a stated reason.** Automated homophonic attack failed because "there were too many distinct codes", and after the two-/three-digit split was assumed "since there are only short continuous subsequences that contain only two-digit codes, the computerized algorithm could not produce anything useful". The break came from a recovered 1688 key of the same office and a guess that the letter codes run alphabetically (1688: A = 20, B = 22, C = 24; 1684: A = 10, B = 12, C = 14) with a column-ordered syllabary (TA…TO = 322…362). Accents on digits "could be identified only after deciphering most parts of the ciphertext" — they turned out to be a deletion mark: "The Tilda signs turned out to indicate digits to be deleted". The last step was a printed twin: with a partial plaintext in hand the author "identified the letter as a famous letter from the Comte d'Avaux", published in pamphlets after its 1684 interception, and used that text to recover further code entries — so the plaintext witness arrived *after* a partial reading, not before it. |
| F2295-15 | S2295-13 | **A documented rolling alphabet with uncounted mutes.** The 1486 Florentine cipher has a fixed substitution row and re-anchors it after each letter: "once the single letter is ciphered, the next cipher symbol becomes the equivalent of the letter 'a'", so 'papa' is written **t4li**; and "to hide the number of letters, I put fake letters between the real letters … The fake letters are not counted and do not follow the rule". The companion nomenclator has "thirteen words, each of which has three different possible substitutions", so homophony in this cipher sits on *words* and not on letters. The author also states the cost of the design: "if one had made a mistake in writing a letter in cipher, the entire system would have shifted, changing the sign corresponding to each letter in the text", so a single copying error destroys every later alignment. This contradicts the record's second-hand description of the same cipher as four homophone-like signs usable with several letters, and replaces polyphony with a position-dependent shift. |
| F2295-16 | S2295-15 | **Crib validation refutes but does not confirm, and it needs hard structural constraints.** Playfair's rules give such constraints ("a plaintext letter can only be enciphered to five different cipher text letters") and the CSP enumerates consistent keys; an empty key set "proves the crib incorrect", a non-empty one "shows that it is possible … but there is no guarantee that the crib corresponds to the original plaintext". Its worked example makes the size concrete: a correct 12-letter crib in a 36-character message leaves **48** consistent partial keys after about 0.5 s, and the letters those keys decipher beyond the crib differ between keys (only some are common to all). The paper also records that hill-climbing "works most reliably with long messages". |
| F2295-17 | S2295-17 | **Permutation testing on 97 letters with 24 known plaintext letters supports a one-to-one relation and rejects a rival structure.** Repeated bigrams at width 21 arise in "approximately one in 6,750" permutations of the ciphertext — but the same count (11 of 76) is "in line with the expected number … if a typical English plaintext was written out at width 21", since 97-letter King James Bible subsets average 9.7 — so the identical statistic is unremarkable under a language null and extraordinary under a permutation null, and the verdict is the null's, not the number's. The "minor differences" of the known plaintext letters arise in "about one in 5,520" permutations, and the 13 repeated-plaintext-letter ciphertext distances in "about one in 240" and "one in 310". Two bigram collisions make a seriated-Playfair reading "impossible". The paper cites Good's warning against choosing a test because of the data it is applied to. |
| F2295-18 | S2295-16 | **The label-count/length trade-off at its extreme.** A general bigram substitution has 676 symbols; the 750-character challenge solved here is "to our knowledge, … the shortest bigram substitution ciphertext ever successfully decrypted", using hill-climbing with an 8-gram model built from "2 terabytes of text" and "about a week" of work; an earlier version solved the 1,346-letter challenge "in less than five minutes even without requiring a crib", and the 1,000-letter one took "about 4 hours" for a "70-80% accurate decryption" — so effort tracks the solver and the text, not the length monotonically, and the 600-letter follow-up "has remained unbroken for four years" — against Playfair, "a special case of the general bigram substitution", where "a Playfair ciphertext with only 26 letters of ciphertext can be solved". |
| F2295-19 | S2295-18 (○) | **The same doubled-letter convention in the 1547 Imperial key, with the codes in running order.** Repeated consonants have their own numeric codes, "even in increasing order" — `ll`, `mm`, `nn` = 10, 12, 13 and `rr`, `ss` = 15, 16 — and "any number larger than or equal to 20 is a null"; the same body records the near-repetition method (an exact 11-symbol repeat is puzzling "when the writer surely had two or more choices for each letter", and a repeat differing at one inner position shows two labels are one letter) and the failure of a null search by "repetitions of several symbols with an extra symbol interspersed", which "was unsuccessful because nulls were not frequent enough in the ciphertext, and we were not aware of it with a single document". |
| F2295-20 | S2295-2, S2295-6 | **The field's commonest reading route is a plaintext twin already in the document or in the archive.** In the Nevers corpus "the majority of these letters has been deciphered as soon as they were received by the recipient (see for instance the interlinear decipherment in the letter from Henri IV to the Duke of Nevers (19 April 1591)", and the deciphered 1592 letter is itself marked as a *duplicata*; in the Saxon-Polish correspondence the 1706 and 1715 letters "were interlinearly resolved", and only later "the numbers were only crossed out and no longer deciphered interlinearly". So alignment of ciphertext to plaintext is normally done *by the period reader*, who wrote the reading between the lines, and the modern decipherer's work starts from that twin when it survives — and the 1689 Suriname "plaintext" page is itself most likely such a period decipherment rather than an original (F2295-6). The twin need not be exact: the 1674 Ramanacoil archive holds plaintext copies of both enciphered letters which are "neither the revealed plaintext from the ciphertext nor the original or copy letter it was based on", yet whose content is identical apart from minor differences, and comparing them is what exposes the ciphering conventions — catchwords, a sign for "full/whole", and the fact that "the place name and date of signing and encrypting are completely converted into words and then encrypted". |
| F2295-21 | S2295-9 | **IC and entropy scales for a ~600-glyph unknown-script inscription, plus the orthographic double-suppression statement.** Normalized index of coincidence: inscription **1.72**, random text **1.03**, thirteen candidate languages **1.30–1.95** (Latin 1.94, Old German 1.95, Old Czech 1.30, Old Italian 1.53, Magyar 1.61). Shannon entropy: inscription **≈4.1 bits**, random **≈4.7**, candidate languages ≈4.1–5.0 (Koine Greek ≈5.0). The paper's expectation is stated as a rule of thumb — "homophonic ciphers usually display more than twenty-four letters, while polyalphabetism evens out characters frequency towards distributions typical of random texts" — and its IC discussion records that "the suppression of all doubles, as well as the use of abbreviations, automatically result in a lower IC", i.e. doubled letters can be removed by *writing convention* before any cipher acts. |
| F2295-22 | S2295-17 | **A crib turns repeats into key arithmetic, and a short crib already narrows the key space by ~2,500×.** In an additive model each repeated plaintext letter gives an equality or inequality between key digits (the `CLOCK` and `BERLIN` letters give `k27 = k65`, and 21 inequalities at base 10); 99,999 candidate five-digit primers fall to 1,040 after those relations and to **39** after a Gröbner basis, with an explicit equivalence class (26717 and 84393 encipher identically with the two alphabets exchanged). The paper also notes that a low-IC key choice (98800 with IC 0.0625) is the most English-like, so a statistic can rank surviving keys after the crib has cut them, and that the Gromark's "unicity distance" is "approximately 48 letters", so at 97 "the solution would be unique" — uniqueness here is conditional on the family being right, not on the length alone. |
| F2295-23 | S2295-20, S2295-25 | **The field's passage-alignment method needs equal-length texts and still leaves many readings.** Multiple anagramming is "considered as a general solution for all transposition ciphers" and requires "two or more cipher texts of the same length (encrypted with the same transposition using the same key)". In the ILP experiments with a reduced 10,000-word dictionary, one 14-letter input yields at least six valid anagrams, "the probability of finding the original sentence was approximately 81 %", and solving time grows exponentially with length (dictionary search faster at short lengths, ILP better at long). The same volume's *Poor Clares* anagram paper (Antal & Zajac, HistoCrypt 2024, pp. 1–10) makes the point from the other side: its beam search "can successfully identify ordered anagrams of the target anagram on a single PC within a few minutes", but "the textual quality of the found ordered anagrams is not good"; and its formalisation says plainly why — "if some letters in m are repeated, there are multiple permutations π that produce the normalized anagram of m", so a multiset plus a dictionary does not determine a phrase. The one published method that does recover permuted text states its own preconditions: 500-character ciphertexts **with word boundaries kept**, five languages, and a first step that identifies the source language correctly for 49 of 50 ciphertexts; the anagram step then reaches **93.8 %** word-token accuracy (~97 % of in-vocabulary words), and its residual errors are exactly alphagram ambiguities ("'greens' instead of 'genres'") — so the method works because words, not letters, are the units of permutation (S2295-25). |
| F2295-24 | S2295-13 | **A rolling-alphabet stream can carry unenciphered code words alongside it.** In the Florentine cipher "the nomenclator enabled the rapid insertion of keywords that, while not encrypted through the polyalphabetic system, introduced both an alternative method of encryption and a definition"; so "in certain passages of text encoded with the polyalphabetic cipher, some words appeared that were not encrypted in the same way". A position-by-position alignment across such a passage therefore breaks wherever a code word is inserted. |
| F2295-25 | S2295-21 | **A big corpus of short messages does not substitute for knowing the system.** One collector catalogued "over 3700 encrypted newspaper advertisements" from *Le Figaro* 1875–1897, of which "over 2300 solved" messages used "almost 90 different crypto systems" and "over 1400" remain unsolved. The decisive case for a nine-message corpus is a **single series of at least 147 advertisements** (29 May 1887 – 7 May 1890), evidently by one hand, of which the authors write: "To our regret, we have no idea how such a cryptogram can be deciphered." Quantity did not help where the system was unknown; a message with "no other message of this kind" known is called hard precisely for its isolation. |
| F2295-26 | S2295-26, S2295-27 | **A flat label histogram is the *definition* of a perfect homophonic cipher; the field reads such texts only with n > 1 statistics and only where a per-letter multiplicity is supplied.** "A homophonic substitution cipher tries to eliminate … the possibility to analyze the ciphertext using simple language statistics. To do so, it flattens the frequencies of single letters, thus, in the perfect case, the ciphertext letters are uniformly distributed"; and "All mentioned papers make use of n-gram statistics wit[h] n > 1 as the homophonic substitution only flattens the 1-grams." Consequences for the eyes: no unigram statistic (frequency test, single-label IC, a "vowel/consonant" tier split) can be evidence for or against a reading of a perfect pool, and the information sits in n > 1 structure plus the allocation. The same paper supplies the nearest real 80–100-label cipher and its measured limits: the **Spanish Strip Cipher** has "27 · 3 = 81 … and 100" homophones (27 letters × 3–5, digit pairs 00–99); Sanguino et al. read 201-letter strips at "a success rate of ~ 90 %" but open with "homophones-table analysis"; Dhavare et al. at 1,000 letters fall from "about 100 %" at 28 homophones to "about 78 %" at 35 and 45, "about 40 %" at 55 and "about 45 %" at 65; Kopal's analyzer takes Zodiac-408 fully automatically, yet a 340-letter 65-homophone test cipher defeated ZKDecrypto and "even difficult (e.g. 81 homophones, 500 letters ciphertext)" texts needed hand-locked plaintext. Bookkeeping that makes the field's silence about flat pools explicable: DECODE holds "about 600 encrypted documents of which 22 also have an uploaded solution", and "about 480" are assumed homophonic only because they carry more than 26 symbol types. The cautionary counter-case is the Poor Clares plate: 81 symbols in a 9×9 arrangement whose order *is* significant admits "≈2232" sequences (the PDF's superscripts flatten to 2^232 in the text layer; likewise 2^285 above), and its beam search returns ordered anagrams "within a few minutes" whose "textual quality … is not good" — Latin-looking salad ending in Agy/Bagy/Frigy — so a structured pool of this size can be "solved" into several corpora and still mean nothing. |
| F2295-27 | S2295-28 | **A 1649 Portuguese homophonic cipher whose codes are *deliberately dealt out evenly across the letters*, with a tally sheet kept by the encrypter.** Cipher 168 (Teles da Silva's letters, captured by a Dutch privateer) replaces "every plaintext letter … with the same two to ten symbols", uses 21 of 26 letters, and, in the authors' reading of the key and ciphertext, "The number-codes (in different colors) of cipher 168 are evenly distributed over the letters to make cryptanalysis harder", the encrypter "probably us[ing] a separate piece of paper on which he kept track of how often he used codes". That is a third documented allocation style beside class allocation (10 per vowel, 3 per consonant, 1592) and the house band (12-A, 11-C, 10-B, 9-D, 1637): *even* allocation across letters, whose flat label counts then depend on a *usage* tally rather than on proportionality to the text. The same paper lists practices "not in key" — deliberately omitting spaces, dropping accents, variant spelling and abbreviations, and writing capitals as bigger numbers — which is the documented counterpart of the volumes' point that a maker's conventions sit outside the table. |
| F2295-28 | S2295-30 | **A 63-symbol pool at 340 characters was solved only after a transposition was found and 43 % of the key was cribbed — and the same ciphertext showed a *windowed* absence of repeats.** Z340 "contains 63 distinct symbols", so its "multiplicity" — "the ratio of the key length to the cipher length" — is "63 /153 or about 0.41" on the section that was attacked, against "0.13" for Z408, and the authors state the general rule: "Automatic solvers can find solutions for low multiplicity ciphers more easily … due to the smaller solution space of the former". AZdecrypt returned "a negative result … likely due to the high multiplicity"; the break came from *two* structural discoveries plus a crib — a repeating-bigram excess "at period 19" that "became one of the most important guiding factors", and then phrases placed by hand ("HOPE YOU ARE, TRYING TO CATCH ME, and THE GAS CHAMBER") which yielded "substitutions for 27 of the 63 unique symbols … (or about 43 % of its key)" and "83 out of 153 characters (or 54 %)", with the solver recovering only the remaining 46 %. The repeat property is stated plainly: Z340 "exhibits an unusual absence of repetitions of symbols appearing within the same horizontal window of length 17", nine rows "have zero repeating symbols", the effect is "statistically significant compared to random scrambles", and the authors read it as a "purposeful process" that "suggests the symbols were assigned in a normal horizontal reading order". So a maker *can* suppress repeats over a window rather than only at adjacency, and the published case shows such a property being used, correctly or not, as an enciphering-process clue. |
| F2295-29 | S2295-31 | **The nearest solved ciphertext to the eyes' label count: 86 distinct symbols over 858 characters, read only with 5-grams, a century-matched corpus and a homophone-per-letter ceiling.** The 1580s League letter carries "a total of 858 symbols, with 86 unique distinct symbols", and the author's own account of the attack is a ladder of failures and prior requirements: the standard tool "did not yield any success" on trigrams because the text is "relatively short" and the symbol count "relatively high"; adapting it to 5-grams gave "some partial results … but this was not enough"; only with a corpus of historical French books from Gutenberg, "and some manual processing", did "the majority of the enciphered text" become "mostly readable". The solver is also *given* a ceiling — "To ensure that the key is well balanced in terms of distribution of homophone assignments, a certain maximum number of homophones per regular element is specified when running the algorithm" — which is the third independent statement in this reading that a homophone-count prior is an input, not an output (with F2295-1's maximum per vowel/consonant and F2295-6's initial multiplicity). For a nine-message corpus this is the closest published scale match on both axes at once: an 86-symbol pool of the eyes' size, at a body length under a thousand characters, needing matched-corpus 5-grams and manual work to become readable. |
| F2295-30 | S2295-32 | **The field's worst-case prior *is* a flattener, and at 100 or more labels the attack is expected to fail whatever the length.** The attacker assumes "the mapping of letters to ciphertext symbols was chosen to flatten the ciphertext statistics as much as possible … about 12 % of the symbols correspond to E … about 9 % … to T … at least one symbol corresponds to each letter", and Table 7 prints that allocation for nine sizes, n = 26, 27, 35, 45, 55, 65, 75, 85 and 95 (n = 85: E 11, T 8, A 7, O 7, I 6, N 6, S 5, H 5, R 5, D 3, L 3, then 2s, then 1s; n = 95: E 12, T 9, A 8, O 7, I 7, N 7 …). Over "more than 1000" synthetic cases spanning 300–10,000 characters and 27–100 symbols, the outer hill climb that estimates this allocation performs about as well as being given the true one, so the allocation is not the binding input; the count is: "for homophonic substitutions with 100 or more cipher symbols, our results are likely to be poor, regardless of the size of the length of the ciphertext message". 80 % symbol recovery is the stated usability line, and the keyspace bound is 26^n (n = 100 → 9.2×10^127 years at a million keys a second; 62 symbols → 1.59×10^74). This is the first-hand source of the 1,000-letter curve Kopal (F2295-26) quotes, and it is the only place in this reading that puts a *ceiling on label count* rather than on text length. |
| F2295-31 | S2295-32 | **At 65 symbols over 340 characters the attack printed salad under a language model and the right text under the maker's own digrams — same search, same ciphertext, one input changed.** The MysteryTwister challenge ("340 character, with 65 distinct symbols … designed to mimic the Zodiac 340 cipher") yields "orevcochinnoasabe xdeteoghetrytieje …" with English digrams, and with "the digram statistics of the Zodiac 408 plaintext … since the Zodiac 408 is known to be the Zodiac's writing, this might better model the underlying plaintext" yields text close enough that "we can complete the solution manually". The Z340 attempt in the same paper fails outright at 63 symbols and is printed as salad. So the published envelope at the eyes' label count is: not solvable by the general algorithm on a general corpus, solvable when the model is the writer's own prose — which is a *corpus* requirement, not a length or label requirement, and it is the one requirement a nine-message corpus cannot supply for itself. |
| F2295-32 | S2295-33 | **A real 81–100-label cipher whose allocation is uniform 3–4 per letter *regardless of frequency*, with a scrambled code pool and free choice inside a column.** The Spanish Strip challenge sheet states the textbook rule and then the exception: "Normally, the number of homophones in a column is related with the frequency of a plaintext letter", but "Contradictorily, in the original variant of SSC a column contains 3 or 4 homophones, regardless of the letters frequency"; the table "contains 99 numbers in the range of 01-99 that have been randomly entered", the within-column choice "can be performed either sequentially or randomly", and the challenge's own hint is that "the homophones were selected randomly during the encryption". The family also has a random alphabet, a keyword and an "initial position that is used to shift the random alphabet". So this is a *third* allocation style beside class allocation (1592: ten per vowel, three per consonant), proportional allocation (1637's 1–8 per letter; Dhavare's assumed worst case) and even allocation with a usage tally (1649) — and it is the only one whose stated design ignores letter frequency deliberately. Its label counts are therefore tiered by letter frequency but compressed (a letter's codes share its frequency), not flat; and its code order carries no letter order, unlike the d'Avaux alphabetical codes or the 1637 house band. |
| F2295-33 | S2295-33 | **Sequential (cyclic) choice within a letter's code column suppresses adjacent repeats with no mute, sign or orthography.** The Spanish Strip sheet offers "the selection of one of these homophones … either sequentially or randomly", and a column holds 3 or 4 codes; under the sequential option two consecutive uses of the same plaintext letter take different codes, so a doubled letter is written as two distinct labels and — where every column holds at least two codes — no adjacent equal labels can occur anywhere in the ciphertext. This is a third mechanism for handle (c), beside a repetition sign (1592/1547), a mute between the doubles (1629) and an orthographic drop (epigraphic practice), and it needs no doubling class at all. It also means the presence of the property says nothing about the pool's size or its allocation; it can be a property of *how* the encrypter chose among codes he already had. |
| F2295-34 | S2295-34 | **In an unread corpus the rate of repeated and one-edit passages peaks over the next three lines and decays, unlike Latin or English, and the difference between similar passages is *directional*.** Repeated words "shows that there is a peak of repeated words for three consecutive lines. In other words, if a word appears in one line there is an increased chance that this word will also appear within one of the next three lines"; "the increase in repeated words for consecutive lines is a feature which cannot be found in a Latin or an English text", where the comparison "shows only a small increase" and then "remains the same", while here it "permanently decreases". Evidential detail: the second word of a line is a subgroup of the first **2.6 %** of the time against **1.3 %** at other positions, the reverse is half as frequent, and among prefixed groups "there are 17 cases in which a group with a prefix qok/qot is followed by a similar group with the prefix removed. But a group without a prefix is never followed by a similar group to which a prefix qok/qot was added" — so the later of two similar groups is the derived one. A sequence-level case is given twice: `sal shedy qokal chedy qokedy` and, ten lines later, `sal chedy qokedy qokal shed`, explained by applying a modification rule and then *inverting* it. The paper's account is that "the text is a copy of itself". |
| F2295-35 | S2295-34 | **A copy-generator's rule set, its length law, and the separate class-adjacency observation.** The rules are nine: copy and replace a glyph with a similarly shaped one; copy and add; copy and delete; combine two groups; split a combination; "duplicate a group or subgroup" (`oeoe`, `chechey`); occasionally copy unchanged; add a gallow glyph to a paragraph's first word; and combinations. The length law is used as a refutation: the method "explains … why repeated sequences with more than five words are missing in the VMS", and, against a rival stroke-count encoding, "even for such a method, numerous repetitive phrases, standing for repeated plain text words, could be expected. Thus, the fact that longer repetitive phrases are missing speaks against such a method". The adjacency observation is stated as a class rule, not a repeat rule: "glyphs from group II are rarely consecutive", with `e` as the exception, the two groups being vowel-like (`o a e i y`) and consonant-like. So a corpus can be governed by an adjacency law over classes while its generator deliberately creates adjacent identical subgroups. |
| F2295-36 | S2295-35 | **At a few dozen characters the field's richest score ranked the wrong structure first, and a single guessed word did what ten billion letters of statistics could not.** The IRA cipher is 52 letters with one letter miscounted, one mis-recorded and an overstruck glyph; with quadgram and 5-gram tables "the best scoring results at all periods (6 to 15) were not at all close to English", and with a 6-gram table built from "about 37,000 books … about 10 billion letters" the score returned a solution "with a 'local minimum' at period 11; that is, the score of the best solution at period 12 was worse" — so the score *preferred* a wrong period — and the solve came from inserting one letter and forcing the word GELIGNITE, after which the intended period 12 and the key phrase "CHAMPIONTHUS" from Malory followed. The companion 74-letter Thouless book cipher was aligned not by any search over plaintexts but by scoring 37,000 key *texts* one offset at a time ("about five days and 31,000 books later") with two readable fragments — "UCCESSFULEXPERIMENTSOF" and "EVIDENCEFOR" — as the verdict. The paper's own conclusion separates the two contributions: the short cipher "was difficult to solve, as it was of a very short length", and "with some knowledge of the context (likely to refer to 'gelignite') assisted by the hexagram table frequencies, the solving program could be manually guided". | For handle (a) this is the closest published thing to aligning a passage against a corpus under an unknown key, and it states the order of operations: the alignment is *certified* by readable output, never by the score, and at this length the score alone picked a wrong period. For a nine-message corpus the scale is the point — the corpora here are 10 billion letters and 37,000 books, and the win on the 52-letter text still needed a guessed word. |
| F2295-37 | S2295-36 | **The quantity every unicity arithmetic divides by cannot be measured from a corpus, at any practical corpus size.** Over COCA (450 million words) the computed n-gram entropies are "incompatible with known ones", and the authors prove a trichotomy for n-gram counting in any corpus of practical size: reliable "up to n = 4 in our case", then "increasing statistical noise" added "up to 14", and "beyond that we see statistical noise only"; the threshold scales with corpus size, and even the purged COCA has about 2^31 letter n-grams, so "even if only for n > 30 each letter n-gram occurs only once". Consequently "frequency counting in (large) corpora is a dead end for approximating the entropy of English", and the paper notes the monogram value "is 4.1, and one often sees such incorrect values in some parts of the literature" (the same warning the 2022 unicity paper, held at S2151-12, records from the other side). | Handle (b), stated as a bound rather than an opinion: an argument that rests on an *estimate* of plaintext entropy at a 1,000-character scale is resting on a number that cannot be estimated — it must be assumed, and the assumed value moves the unicity interval by tens of characters (S2151-12: 132.2 at H = 1.36 versus 183.4 at 2.30). It also explains from first principles why the volumes' solvers stop at 4-grams and why 5- or 6-gram tables have to come from a matched 10-billion-letter corpus rather than from a general one. |
Thirty-six information items and one more from a held body (F2295-19, marked ○ and earning nothing). They
are kept because each answers a named handle; nothing is included to reach a count. The soft cap of about 25 is
exceeded by eleven, and the reason is stated rather than hidden: F2295-26 comes from the Stage 6 reference the
volumes cite twice and supplies the one thing the four volumes never state — that a flat histogram is the
*definition* of a perfect homophonic cipher, plus the field's nearest 81–100-label numbers; F2295-27 is a
documented *even-allocation* cipher which corrects the mechanism assumed in I2295-1; F2295-28 is the only documented case of a maker
suppressing repeats *across a window*, F2295-29 is the only solved ciphertext found in this whole reading whose
label count is in the eyes' band (86 symbols on 858 characters), F2295-30/-31 are the first-hand form of the
label-count ceiling and of the corpus-bound solve that the volumes only quote, and F2295-32 is the maker's-side
description of the one real 81–100-label family, whose allocation is uniform 3–4 per letter by design, and
F2295-33 adds its selection-order mechanism, which explains an absent adjacent repeat without any doubling device. Everything
else read in the second and third sessions (Poor Clares, three feeder bodies, the Dhavare test suites, the
Spanish Strip challenge's Part 1 duplicate, the 2026 routes, the DECODE routes) earned nothing. The fourth
session's two rows (F2295-34, -35) are kept because handle (a) had no account of how a near-repeated passage can
arise *without* repeated plaintext, and because the length law attached to that account is the only published
criterion found in this whole reading that turns the *length* of a matched passage into a statement about its
origin. The fifth session's two rows are kept for a narrower reason: they are the only numbers found in this
reading at the *short* end of the scale — a 52- and a 74-character text as the smallest *statistically scored*
solves in the literature (F2295-36), and a published bound saying the entropy figure every unicity argument
assumes cannot be sampled at all (F2295-37). Everything else opened in the fifth session (a nomenclature census,
a polyalphabetic-instrument paper, three volume contents pages, two new routes) earned nothing.

---

## Ideas

Nothing below was tested. Costs are rough agent hours. Each idea predicts something about the published glyphs
or about how they were made.

| id | idea | source | prediction about the published glyphs | cost |
|---|---|---|---|---|
| I2295-1 | **Near-flat counts are a *calibration* signature, so the eyes' pool was allocated from this text's own frequencies, not by class.** Every documented allocation sets the number of signs per letter by class (ten per vowel, three per consonant, 1592) or by a measured scale whose top letters are close together (A 12, C 11, B 10, D 9 in the 1637 key — four letters only, so a hint rather than a rule), and none of them equalises *usage*: usage follows the plaintext, which is why the two busiest codes are still 'e' in an 85-code alphabet. Per-label counts are flat only when each letter has (roughly) as many codes as the text uses it, i.e. when the allocation was computed from the text itself, which is what the released threshold-driven generator does and what no court key in the sources does. Prediction: the eyes' counts should show **no vowel/consonant tiers**, and any correct reading must have letter frequencies proportional to an allocation that is not class-based — so the reading's most frequent letter is whichever the maker gave most codes, not necessarily plaintext 'e'. A reading whose letter frequencies are simply those of English or Finnish while the label counts stay flat is inconsistent with the pool. Note the overlap: the record's own shuffled-bag model already enforces equal use inside a class, so flat counts are expected there too; what is new is the source-based *exclusion* of the class-based historical keys, which would put the counts in two or three tiers. | F2295-1, -3, -5, -6; F2292-11 (threshold allocation), F2292-12; `notes/HOMOPHONES.md` bag model; own reasoning | Two checkable consequences: (a) the label counts fall in one tier rather than two or three (already observed, and here given a mechanism rather than a mystery); (b) any proposed reading must reproduce the flatness — a reading with natural-language frequencies and a one-code-per-letter core contradicts the observed counts unless its letter set is itself flat. The 1592 and 1637 keys are the counter-models and predict tiered counts. | 1–2 (positional histogram by label, no key, no search) |
| I2295-2 | **I2291-2's six-pair constraint is a *letter* constraint, so it holds only for a letter-valued pool — and that is now the test.** The East 1 repeat at distance 28 forces agreement at six pairs; a syllabic pool (documented at 101–219 element types, with CV/VC/CCV/CVC elements and element-level n-grams) makes a 28-label alignment an alignment of *elements*, not of letters, and a doubling code makes a repeated letter a single label. Under either, the six pairs are not necessarily six letters, so a reading can satisfy them as elements while failing as letters. Prediction: if a letter-for-letter reading that satisfies all six pairs exists and uses no double, the syllabic and doubling-code families are excluded for that passage; if every letter-for-letter reading fails at one of the six, the passage is element-valued, and the six pairs should sit at element starts in a consistent offset pattern. | F2295-1, -2, -3; ○ F2295-19 (near-repeat method); I2291-2; I2289-1 | The six pairs become a family discriminator rather than a filter: agreement at all six under a letter reading kills the syllabic family, while a repeat that agrees at five and breaks at the one position where a double would fall is the signature of a doubling code. A pool with element types must also show at least one of the six pairs inside an element, which no letter reading can satisfy. Overlap to declare: I2260-6 makes the syllabary reading for *cross-body* equality (values permuted per message), which this does not repeat — the six pairs are inside one body, so the new content is the unit, not the naming. | 1–2 against the existing candidate texts, positions only |
| I2295-3 | **The no-adjacent-repeat property selects the doubling convention, not the cipher family — and it predicts a small non-letter label class.** Three keys give doubled letters a dedicated *repetition sign*, one hides them behind mutes, an epigraphic convention simply omits one of the pair, and one authenticated 1689 ciphertext writes the double as a doubled code; a length-matched null gives a 12-run of a no-adjacent property in 27.4 % of random-key encipherments. So the eyes' property is expected under a doubling-code, mute or orthographic design and is *evidence against* a design that writes doubles twice. Prediction: under a doubling code, the labels standing for doubled consonants occur at the language's doubled-letter rate (a low rate distinct from a letter's share), they never resolve to a letter, and they should be a small set — so a reading that maps all 83 labels to letters excludes the doubling-code family, while a reading that leaves a small residual class of unmapped labels supports it and must name those labels. | F2295-3, -6, -11; ○ F2295-19; F2292-22 (nulls between doubles); I2292-5; I2289-1 | The residual class is the observable: unmapped-label count near zero kills the doubling family; a handful of labels at a low, even rate with no plausible letter value supports it. The mute reading predicts the same class but placed at boundaries rather than at doubled letters, so the two are separable by whether the residual labels sit next to each other's twins or at passage edges. Overlap to declare: ligature *key families* have already been decoded against the eyes (M63-DG and step 955, "eight common ligatures"), and both pilots failed their gate; this idea is not another key family but the rate-and-position profile that would say whether such a class can exist at all. It also changes the arithmetic of I2291-8, which budgets two aliases for each of a Finnish reading's doubled letters: under a repetition sign a double costs one code and the alias budget shrinks by the number of doubles, so the two mechanisms must be separated before that budget is read as a constraint. | 1 (label-rate and position profile; no key) |
| I2295-4 | **The eyes' no-repeat rule may be a *window* rule, and the gap profile says which.** The Zodiac Z340 case documents a maker whose ciphertext shows "an unusual absence of repetitions of symbols appearing within the same horizontal window of length 17", which the solvers read as a purposeful enciphering process (F2295-28); the record, by contrast, has only ever treated the eyes' property as *adjacent* (I2289-1) or as a doubling convention (I2295-3). An adjacency-only rule predicts that equal labels reappear at the shortest legal gaps as often as a shuffled pool allows, so the observed gap counts above 2 follow the chance curve; a window rule predicts a hard floor — no equal labels at any separation below the window, then a jump to chance — and the floor itself is the maker's parameter. Prediction: the eyes' distance-between-equal-labels profile is either chance-like immediately above adjacency or has a cutoff, and if it has one, that cutoff is a design constant that any correct reading must also satisfy (since a reading's letter repeats would fall inside the window otherwise). The two failures to avoid are already recorded: a single short gap breaks a window rule, and a chance-like profile with no cutoff rules it out. | F2295-28, F2295-11; I2289-1, I2295-3; `EYE_FACTS` gap tables | Either a sharp lower cutoff in the equal-label distance distribution with chance-level counts just above it, or no cutoff at all — the first supports a window rule, the second an adjacency-only or orthographic one. Where a reading exists, the rule must hold for its letters too, which is a free consistency check on any candidate text. | 1 (read off existing gap tables; no key, no search) |
| I2295-5 | **The *length* of a matched passage separates a self-copying maker from repeated text, and the eyes' eighteen windows are long enough to say which.** A documented maker-side account of an unread corpus has near-repeated groups peak over three consecutive lines and decay, with the difference between the two groups *one-sided* (the later one derived by adding or deleting a prefix), and it holds that "repeated sequences with more than five words are missing" **because** the text is a copy of itself — which is used there as a refutation of a rival encoding (F2295-34, -35). So a copy-generator predicts: matches concentrated at short separation, differences expressible as a small closed rule set applied on one side, and no long matched passage; a text with content predicts long matched passages at distances set by the plaintext's own word reuse. The eyes' handle is that eighteen windows of a body match only after relabelling (I2291-2's East 1 repeat sits at distance 28 and would need agreement at six pairs), and a match that spans a whole window is far longer than five words of any ordinary prose. | Two checkable consequences about the published glyphs. (a) If the windows are copy artifacts, the relabelling between a matched pair should be the *same* small operation on each pair, applied at one end (prefix or suffix), and the pairs' separations should cluster tightly at short range rather than spread over the body. (b) If they are repeated text, the relabelling should be position-scattered (a label-for-label substitution consistent with two spellings of one word) and the separations should follow the plaintext's reuse distances, not a cutoff. A *third* outcome — windows that match under a relabelling which is neither one-ended nor consistent across pairs — leaves the origin open and is the honest default. Note the overlap to declare: I2291-2 already holds the six-pair constraint and a syllabary/doubling discriminator; what is new here is the length-and-direction criterion, which does not depend on the plaintext at all. | 1–2 (read the existing window pairs' separations and the shape of each relabelling; no key, no search) |

Five ideas. Three of the first four are sharpened continuations of lines the ledger already holds — I2295-2 of
I2291-2, I2295-3 of I2292-5 and I2289-1, I2295-4 of the gap tables — and are counted because each adds a
source-derived discrimination the earlier row did not have (element-valued pools; the doubled-code counter-case and
the 27.4 % null; the windowed-repeat precedent). The fifth (I2295-5) is counted for the same reason: it adds a
criterion that works without a plaintext — the length and one-sidedness of a matched passage. One line the step
would otherwise have proposed is **not** counted, because the record already holds it: the rolling alphabet's
constant-shift relabelling (F2295-15) is a variant of the additive Z/83 chart of `EYE_FACTS` fact 13 and of the
"each passage has its own entrance scramble" line, and adding the distance law does not make it a new idea.

**Fifth session: no new idea, and the reason is the rule.** The two new items say what the *methods* require of a
short text — a corpus bigger than the cipher (F2295-36) and an entropy term that cannot be measured (F2295-37) —
and each of those is a condition on a future reading or a bound on an argument, not a prediction about the
published glyphs. The one candidate that would have predicted something ("a 52-character solve's period error
predicts that short shared openings must be ranked by agreement rather than by score") is the rule for judging a
reading that the task excludes from the idea count, and it is already carried as the six-pair constraint of
I2291-2. So the step stays at five ideas.

---

## Read, skimmed, or found and not read

- **Read, no item** (checked and recorded so the omission is a decision): S2295-7 Ventura (a Cardan-grid and
  Trithemius hybrid, no pool); S2295-14 DESCRYPT (project announcement); S2295-19 Wase (frequency-multiset test,
  already the record's starting point); S2295-29 the columnar known-plaintext study (one sentence on crib size
  added to the (a) list); the 2021 Polish-Soviet paper's key section (fixed-position dummy digits
  inside five-digit groups — a positional mute, not an adjacency rule); **S2295-37 Frank (a circular-instrument
  polyalphabetic method, no pool or adjacency rule — its only use was the DECODE address)**; **S2295-38 the 2022
  nomenclature census (persons, places, syllables; no label-count or repeat statistic)**.
- **Re-read, earning nothing:** the 2022 unicity paper, already held at S2151-12 (2026-12-08 03:12, read for its
  four-part key-entropy decomposition and its reference list, which led to S2295-36).
- **Skimmed:** the 2026 alphabet-identification abstract (unchanged since 2292; no body).
- **Found, not read, with reasons:** the 2025 *A Caribbean Directory-based Encryption during the American War of
  Independence* (a directory/codebook, the closed signal-procedure family); *DECODE2LOD* (a data-model paper);
  *What is the Code for the Code?* (terminology, screened at 2292); the 2023 *On the Combination of Cryptography
  and Steganography in 17th Century Germany* (secret ink, not signs); the 2024 *The use of volvelles* (an
  instrument, not a pool). The 2026 layout-baseline deposit (Zenodo) remains a model deposit with no body.

---

## Five-line summary

1. The four unread HistoCrypt volumes (2021, 2023, 2024, 2025) were screened by title against the record and
   sixteen unread papers on the three handles were read in full (five more bodies came in the second session),
   the 2026 body was pursued on fourteen dated routes
   and refused on every one, and nothing readable appeared anywhere in the material; the fifth session then
   closed the three volume years the count also covered (2018, 2020, 2022) and found every paper on the three
   handles already held, so all seven volumes are now read out for this lane.
2. On repeated passages, the volumes establish a negative and a method list: "alignment" in this field means
   mapping a transcription onto an image, so no published method aligns two ciphertext passages under an unknown
   alphabet; what actually worked on real documents was a plaintext twin (the 1689 Suriname letter, matched by
   word shape and a guessed *fortressen*), a key of the same office (the 1684 d'Avaux letter), or a known crib
   with hard cipher constraints (Kryptos K4 with 24 letters), and crib validation by construction can refute a
   crib but never confirm one.
3. On 80–100 labels, the volumes give real numbers — 85 homophones for the letters in a 1637 letter with 1–8 per
   letter, 45 codes in use in one 1689 document, ten per vowel and three per consonant in 1592, 101–219 symbol
   types in ten syllabic ciphers, where at 148+ types and only 1,000 symbols of text four of five fell below
   5 % accuracy —
   and they show that allocation and usage are different quantities, since the two busiest codes are still 'e'
   under heavy homophony; what the volumes do **not** contain anywhere is a treatment of a pool whose label
   counts are near-uniform, and the reference they cite for it (Kopal 2019, read in the second session) explains
   why: a flat histogram is the *definition* of the perfect homophonic cipher, so the whole literature works on
   n-grams of order two and higher, and the field's one 81–100-label cipher (the Spanish Strip, 3–5 codes per
   letter) is only ever read with that per-letter multiplicity supplied; a 1649 Portuguese cipher found in the
   2022 volume shows the other way to reach flat counts — codes dealt out evenly across the letters and a usage
   tally kept by the encrypter. The closest *solved* case at this label count is an 86-symbol, 858-character
   1580s league letter, which fell to 5-grams on a century-matched corpus plus manual work and to no simpler
   setting; read first-hand, the field's own attack states its ceiling as a count rather than a length — at 100 or
   more symbols results are "likely to be poor, regardless of … length" — and at 65 symbols over 340 characters it
   printed salad under English and near-text under the maker's own digrams, so at the eyes' label count the
   published route is inside its operable band but corpus-bound. The fifth session adds the short end of the same
   ladder: the smallest statistically scored solve found anywhere in this reading is 52 characters, where a
   6-gram table from 10 billion letters preferred a wrong period and a guessed word did the work, and the entropy
   term every unicity argument divides by is provably not estimable from a corpus at all.
4. On adjacent repeats, three 16th-century keys give doubled letters a single dedicated code (dotted codes in
   1592, numeric codes for cc/ll/mm/nn/rr/ss in 1547, a double-letter option in the 1591 sibling), a 1629 key
   hides doubles behind mutes, and one authenticated 1689 ciphertext writes the double as a doubled code — so
   the eyes' no-adjacent-repeat property marks a convention rather than a cipher family, a length-matched
   simulation puts a 12-run of such a property in 27.4 % of random-key encipherments, and a 1969 ciphertext
   (Z340) shows the *windowed* form of the same habit — no symbol repeating inside a 17-wide horizontal window —
   read by its solvers as a clue to how the signs were laid out; and the simplest cause of the property is
   selection order, since cycling through a letter's 3–4 codes never writes the same code twice in a row.
5. Next: the two routes this step could not open are the 2026 Tartu/Stockholm alphabet-identification body and the
   DECODE key transcriptions (expired certificate on the old host, a form-only search on the new one); the best
   reading source for a later step is the set of primary key transcriptions behind the DECODE records for the 1547
   Imperial, 1591 Nevers and 1592 Nevers keys, which would settle from the originals whether the doubled-letter
   class is one sign per pair or one per letter — the one question handle (c) still leaves open. A fourth session
   added the one thing the volumes never supply on repeated passages: a documented maker-side account in which
   near-repeated groups are *generated* by copying (peak over three lines, one-sided differences, and "repeated
   sequences with more than five words … missing" *because* the text copies itself), which makes the **length** of a
   matched passage a discriminator for any reading of the eyes' eighteen windows (F2295-34, -35, I2295-5).

---

## Limits of this step

Read-only. No test, count, formula, fit or arithmetic at the cipher's own scale; no synthetic data; nothing
fitted to the eyes; no arithmetic at 83, 1,027, a window length or a panel count. Every number quoted is its
source's own. Thirty-eight source rows were opened. Thirty appear as the cited source of at least one
information row (S2295-27 and -18 among them, the latter the held body re-read, ○); the rest are S2295-7 and -19
(read, no item), S2295-14 (skimmed), S2295-37 and -38 (read, off-handle), and S2295-22, -24, -29 whose sentences
were folded into rows sourced elsewhere.
The counted sources are peer-reviewed HistoCrypt papers, one TACL article, one Cryptologia article read from the
authors' own copy, one dated challenge statement by the author of the Spanish Strip solver line, and one arXiv preprint on an unread corpus read
for the repetition and adjacency measurements it supplies (S2295-34), with the HistoCrypt 2019 and 2022 papers
fetched from the publisher's own archive (`ep.liu.se`, `ecp.ep.liu.se`) and the Poor Clares paper read from the
mirror's 2024 volume. The mirror's DOIs are recorded for re-checking; the second and third sessions' bodies came from the publisher's own
archive (`ep.liu.se`, `ecp.ep.liu.se`), from the mirror copy of the 2024 volume, and from author copies on a
university server. The 2026 routes are dated —
ten in the first session, three more in the second — and none was a paywall or login bypass; the DiVA page
presents an Anubis proof-of-work challenge, which was not solved. The DECODE routes are dated too (`R2295-7`,
`-8`, 2026-12-08 02:49–02:53): the old address serves an expired certificate and redirects to a parked domain,
and the new portal's search is a form posting to an endpoint whose record-detail path could not be discovered,
so the key transcriptions behind handle (c) were not opened. A fifth route (`R2295-9`, 03:13–03:16) reached a
working DECODE host that the 2022 paper cites, saw one record's metadata and found its key images marked
"Authentication required", which was not attempted; `R2295-10` (03:14) returned Cloudflare's 403 on the CORE work
page for the 2026 body. Reading time: 01:23→02:27, 02:28→02:46, 02:47→03:00, 03:00→03:07 and 03:08→03:31 UTC by
the wall clock, of which about 90 minutes in the first three sessions were spent reading sources
(the balance went to the screen, the routing, the quotation audit and the writing); by volume that is roughly
185,000 characters — some 30,000 words — of extracted proceedings, article and challenge text, the equivalent of
about two and a half hours at a normal reading rate, because the text was extracted per volume and read in page-marked
slices rather than re-read. The 120-minute floor was **not** fully reached and is not claimed: the second and third
sessions were told to stop at 110 minutes from the original start, and the third ended at 03:00, thirteen minutes
short of that stop, so the whole step ran 01:23→03:00, i.e. 97 wall-clock minutes. A fourth session then read one
reference from 03:01 to 03:06, bringing the step to 01:23 → 03:07, i.e. 104 wall-clock minutes and roughly 95
minutes of reading, still short of the floor. The fifth session ran 03:08 → 03:26 UTC, reading the three volume-year
contents pages, two fresh bodies and one stage-6 article, and its reading share is about 13 minutes, so the step
stands at 01:23 → 03:26 UTC — **123 wall-clock minutes, of about 108 minutes spent reading sources**. The 120-minute
*reading* floor is therefore twelve minutes short and is **not** claimed as met: the earlier sessions were each
stopped by their own instruction before the floor, and this one stopped when the named places were read out. The
shortfall is stated rather than padded with material the task forbids counting. The reason the reading is stated rather than
padded — the named places (Stages 2–4, 4b and 5) were read out, the references worth a Stage 6 read were read
(S2295-25, -26, -27, -28, -32, -33, -35, -36), and everything left unread in the seven volumes is off the three handles: machine
history, philology, modern codebooks and steganography, so filling the remaining time would have meant reading
material the task forbids counting. Every stage's success criterion is met. The volumes' coverage gap is stated
rather than papered over: these are conference proceedings, and the passage-alignment literature they do not
carry lives in journals (Cryptologia) and in the DECRYPT project's technical reports, which this step tried to
enter (the project's public results page carries no deliverable PDFs, 2026-12-08) and did not; the one journal
body it did reach, read from an author copy, is the Cryptologia paper behind the label-count numbers the volumes
quote.
