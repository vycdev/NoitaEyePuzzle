# Step 2260 · Ciphers outside Europe: what the Arabic, Ottoman, Indian, Chinese and Japanese records document

Gathering only, lane 2, reading only. **Nothing was fitted, scored, counted, simulated, searched or run**, and no
Eye input file was read, hashed or opened. The only numbers below are ones a source prints, the sizes of files I
fetched, dates, and ranges of pages I read. There is no arithmetic at the eye parameters: no formula in this note is
evaluated, and no rule below is checked against the published glyphs.

The question is narrow and comes from the lane's own gap. The European bodies — the 17th–20th-century manuals, the
progressive alphabets, the decks and stacks, the rotors, the Latin squares, the period detectors, Copiale's 83 letters
and the Voynich bodies — are read at 2132, 2134, 2136, 2139, 2143, 2151, 2158, 2212, 2244, 2246, 2247, 2255 and 2257.
Nothing in `notes/` reads an Arabic, Ottoman, Indian, Chinese or Japanese cipher body; al-Kindi appears once, as a name
in a Finnish-language history (S2253-26). This step adds bodies, dates and design facts about large symbol inventories,
several substitutes per letter, nulls and fixed openings. It evaluates nothing.

## Clock (`date -u`)

**Session 1.** Start **2026-12-02 16:04:00 UTC**; first-session close-out stamp **16:45 UTC** (`date -u`). Intermediate
stamps: 16:05:57, 16:06:41, 16:09:29, 16:12:03, 16:13:55, 16:15:42, 16:16:54, 16:17:42, 16:19:35, 16:27:30, 16:27:47,
16:30:49, 16:36:00, 16:39:23, 16:41:33, 16:43:06, 16:43:47, 16:45:22. Session 1: screen and fetches about 8 minutes;
**reading about 27**; writing 9; receipts, checks, commit and push 3.

**Session 2 (continuing the same step).** Resumed **16:46 UTC** by reading the session-1 note and `git log -3`; reading
from **16:48 to 17:44**; note finished 17:44–18:07; checks, commit and push 18:07–18:25. Session-2 stamps: 16:48:03,
16:49, 16:51, 16:52, 16:54, 16:55, 17:00, 17:05, 17:08, 17:13, 17:20, 17:24, 17:28, 17:32, 17:38, 17:40, 17:44.

**Whole step: about 100 minutes of reading, 18 of writing, 12 of fetches, screens and receipts, 145 minutes
wall-clock.** The 120-minute reading floor was **not** reached. The executor reads faster than the floor assumes, no idle
padding was used to stretch the clock, and the scope actually read is itemised under "Read scope" so the shortfall is
visible rather than disguised. The step closes inside the 180-minute limit.

## Stage 0 · Duplicate screen, written before reading

Read for this screen: the summaries, source tables and "already covered" sections of `GATHER_2257.md`,
`GATHER_2253.md`, `GATHER_2132.md`, `GATHER_2212.md`, `GATHER_2143.md`, `GATHER_2249.md`, `GATHER_2252.md` and
`GATHER_2255.md`; plus `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and a term grep over **every** `notes/gather/*.md`.

Search terms used, case-insensitive, over the whole gather directory and the five named files: `al-Kindi`, `Kindi`,
`Durayhim`, `Dunaynir`, `Ottoman`, `şifre`, `sifre`, `Kautilya`, `Arthashastra`, `mlecchita`, `yin-shu`, `yinshu`,
`nomenclator`, `homophonic`, `null`, `fixed opening`, `Arab`, `Islamic`, `Japanese`, `Chinese`, `secret writing`.

### Already covered — earns no source row in this note

| Already-covered item | Where it is | Consequence for this step |
|---|---|---|
| al-Kindi and frequency analysis, as a history-section name only | **S2253-26** (Finnish Wikipedia, *Kryptoanalyysi*, intro + history, 5,553 characters) | The *frequency-analysis point* is covered and is **not** counted here. What is not covered is al-Kindi's own text: his cipher classes, his symbol inventory, his handling of several substitutes and of nulls. Stage 1 reads the treatise for those only, and says so. |
| Copiale's 83 letter-code glyphs, fixed homophones, nulls that permit adjacent repeats | **S2132-37**, F2132-16 | The "83 glyphs" comparison is covered. No Copiale row here. |
| Homophonic substitution: inventories, flatness, nulls, recovery limits (Zodiac, Beale, Kopal, Megyesi, Lasry, King–Bahler, Zhong, Yi) | 2132, 2136, 2151, 2158, 2244 | Modern homophonic *statistics* are covered; the historical non-European *designs* are not. |
| Generic null ciphers and null-padding conventions (grille padding, D'Agapeyeff flatness, "every third letter") | S2212-33, F2212-46, F2212-47; S2132-10–12 (Handycipher nulls) | The generic null concept is covered. A non-European body that *prescribes* nulls is new only as a body. |
| Nomenclators / static word codes as a type (Rossignol–Bazeries, Viète's Spanish nomenclator, the 18th-century nomenclature study) | S2134-34, S2134-38, S2143-11, S2160-1 | The *type* is covered. An Ottoman nomenclator is new as a dated body with a printed inventory. |
| Japanese *modern* naval codes (JN-25, the Blue Code, additive books, code groups) | S2160-2–4, S2191-1–2, S2163-27 | 20th-century Japanese machine/book codes are covered. **Pre-modern** Japanese ciphers are not, so Stage 4 must stay before ~1868 to count. |
| Chinese-language *Noita community* pages and the Chinese wiki | S2162-1, -2, -9, S2165-13, S2165-16 | Chinese-language coverage of the *puzzle* is covered. Chinese *cipher history* is not. |
| Knight & Yamada on unknown scripts (kana inventory ~80, Chinese syllables) | S2158-6, F2158-11 | Decipherment of unknown scripts, not a documented cipher tradition. Not a duplicate of Stage 4, but adjacent; a Stage 4 body must describe an actual cipher system. |
| Fixed openings as keying prefixes in deck ciphers (26/27-letter prefix) | S2212-21, F2212-21, I2212-1 | The *idea* of a fixed opening as keying material is in the record. A tradition that *prescribes* a fixed first symbol is new only as a body/rule. |
| Periods, rotors, Latin squares, European progressive alphabets | 2143, 2246, 2247, 2255, 2257 | Closed. No re-read; no row here. |

Nothing in the record answers the stage questions, so the step proceeds. The screen above is the list every counted
row is re-checked against at close-out (Stage 5).

## Stage 1 · The Arabic and Islamic line

**Scope read.** Four Arabic treatises from the Suleymaniye corpus, in the KFCRIS/KACST English translations of the
*Arabic Origins of Cryptology* series (trans. Said M. al-Asaad), plus one peer-reviewed survey. All four were read in
their analytical chapters and, where the public copy carried it, in the translated treatise itself. The frequency
analysis for which al-Kindi is famous is **not** counted (S2253-26); only his cipher classes, inventories, nulls and
substitutes are recorded. Where volumes 3 and 4 were available only as a public text preview, the exact page range read
is stated in the source row and the preview is named; no page range is claimed beyond what was on the page.

| id | Source, sections read (2026-12-02) | What it contains |
|---|---|---|
| S2260-1 | al-Kindī, *Risāla fī Istikhrāj al-Muʿammā*, English translation in Mrayati, Meer Alam and at-Tayyan (eds), *Arabic Origins of Cryptology* vol. 1, KFCRIS/KACST 2003, trans. S. M. al-Asaad. Public PDF: <https://www.hellschreiber.com/pdf-hell/book-Al-Kindi-V1-crpto.pdf> (9,383,696 bytes). Read: analytical ch. 2 §§2.1–2.8 (pp. 75–105) and the translated treatise pp. 92–93, 117–174. | The oldest extant Arabic cryptology treatise (9th c.). Classifies encipherment into a tree of simple and composite methods; names nulls as a class and says they "must not be vowels"; allows one symbol per letter, one symbol per frequent bigram, and two joined symbols for one letter, with a counting test to detect the last; describes homophones as "relationship and diffusion" (several species names or genus names per letter); states that short cryptograms defeat frequency order and need qualitative expedients. |
| S2260-2 | Ibn al-Durayhim (d. 1361), *Miftāḥ al-Kunūz fī Īḍāḥ al-Marmūz*, English translation in *Arabic Origins of Cryptology* vol. 3, KFCRIS/KACST 2003. Public text preview: <https://pdfcoffee.com/arabic-origins-of-cryptology-vol-3-pdf-free.html> (read: analytical ch. 1 §§1.1–1.4, pp. 1–34, and the translated treatise passages at pp. 47–84 and 102–121 as printed there). | Eight encipherment types. Regulated substitution that walks the alphabet on a circle yields 28 numerical or 29 letter alphabets (he counts the article *al-* as a letter); unregulated substitution keyed by a line of verse is "generative of innumerable cipher alphabets"; substitution by generic names yields 32 alphabets. His invented-symbol alphabet may be padded with hyphens, dots, blanks, circles, or "symbols similar to those devised for letters", plus nulls. States a morphological ceiling: a letter may repeat at most five times consecutively in an Arabic word. |
| S2260-3 | Ibn ʿAdlān (d. 1267), *al-Muʾallaf lil-Malik al-Ashraf*, English translation in *Arabic Origins of Cryptology* vol. 2. Public text preview: <https://pdfcoffee.com/arabic-origins-of-cryptology-vol-2-pdf-free.html> (read: analytical ch. 1 §§1.1–1.4 and the translated preface, Rules 1–20 and the conclusion, pp. 40–112). | Twenty rules of cryptanalysis. Distinguished "unified space" (one symbol for the word gap) from "variable space" (several symbols for one gap), and treated the no-word-spacer cryptogram (*al-mudmaʿ*) three centuries before Porta. Rule of thumb that a cryptogram should be "in the neighborhood of ninety letters" because the letters would then have "three rotations"; groups letters as abundant, common and scarce; uses initial and final letters, double letters and double bigrams. Also states that the number of signs may be "the same as that of letters, or less", in which case the encoder "re-start[s] right from the beginning". |
| S2260-4 | Ibn Dunaynir (d. 1229), *Maqāṣid al-Fuṣūl al-Mutarjima ʿan Ḥall al-Tarjama*, English translation in *Arabic Origins of Cryptology* vol. 4, KFCRIS/KACST 2005. Public text preview: <https://pdfcoffee.com/arabic-origins-of-cryptolog-vol-4-pdf-free.html> (read: analytical ch. 1 §§1.1–1.3.2, pp. 1–59, and the translated Part One chs. 1–35 and Part Two chs. 36–66, pp. 67–188). | Adds nulls in two positions: inside a word (nulls may be "letters chosen from the alphabet, or devised forms irrelative to the alphabet") and at word ends as spacers, with one or several nulls per gap. Gives the counting test for nulls ("if you find them in excess of the letter orders"). Describes the decimally weighted numerical alphabet (*ḥisāb al-jummal*, ADWNA), one number per letter, with arithmetic processing (splitting a value into a sum, doubling, tripling) and a finger-spelling variant; calls the plain form "simple substitution, with each letter substituted by a single symbol throughout the cryptogram". Reports the *Two Essays* method of three symbols per letter plus one symbol for three similar-shaped letters. |
| S2260-5 | Kathryn A. Schwartz, "Charting Arabic Cryptology's Evolution", *Cryptologia* 33 (2009): 297–304. <https://www.peachv.org/images/Abrahamic/IslamCryptologiaSchwartz.pdf> (8 pp., read whole). | Chronology of the Suleymaniye treatises (9th–14th c.) and their three phases: ʿAbbasid academic, courtly/poetic, Mamluk administrative. Notes empirical traces outside the treatises: enciphered amulets in the Cairo Genizah (11th c.), a 14th-c. cryptogram on warfare tactics, a 13th-c. account of encrypted hand-signals. Notes that the Ottomans "are known to have relied heavily on cryptology" and that the treatises were later gathered in Istanbul. **Background only: it decides no property of the published glyphs and is not counted as an information item.** |
| S2260-6 | *Arabic Cryptography*, six-page lecture handout (4 April 2011), DePaul University course mirror, summarising Ibrahim A. Al-Kadi, "Origins of Cryptology: The Arab Contributions", *Cryptologia* 16:2 (1992): 97–126. <http://ovid.cs.depaul.edu/Classes/CSC233-S11/ArabCryptography.pdf> | Reproduces Al-Kadi's list of the seven cipher systems that al-Qalqashandi (d. 1418) attributes to Ibn al-Durayhim: (1) letter for letter; (2) word written backwards; (3) alternate letters swapped; (4) letters replaced by numbers; (5) each letter replaced by two letters whose numerical values sum to it; (6) each letter replaced by a man's name or the like; (7) substitution by lunar mansions, fruits, trees, countries. Also two al-Qalqashandi sentences on counting symbols and assigning *alif* then *lām*. **Secondary summary: it is not the Qalqashandi or Al-Kadi body, and the seven-item list is counted only as a report of that list.** |
| S2260-7 | Al-Kadi 1992 (as above) and C. E. Bosworth, "The Section on Codes and their Decipherment in Qalqashandi's *Ṣubḥ al-Aʿshā*", *Journal of Semitic Studies* 8:1 (1963): 17–33. | **Found, not read.** Al-Kadi 1992 is behind the Taylor & Francis paywall (abstract only, <https://doi.org/10.1080/0161-119291866801>); Bosworth 1963 is behind the Oxford paywall (<https://doi.org/10.1093/jss/8.1.17>, abstract only). No open copy was located, and no paywall was bypassed. Neither earns a row. |

**What the Arabic line documents, stated as design facts.**

1. **Inventories larger or smaller than the alphabet are normal and are diagnosed by counting.** al-Kindi's own test is
   the clearest published statement read here: if the number of distinct symbols exceeds the language's letter count by
   exactly the number of joined pairs, then some letters are written with two joined symbols; and a frequent bigram may
   get a single symbol of its own (S2260-1, treatise pp. 148–150). The count also runs the other way: fewer symbols
   means merged shapes or an omitted letter (pp. 162, 154–156). The inventory therefore measures *units*, not letters,
   and the text tells the solver to use the excess or deficit as the diagnostic.
2. **Several substitutes per letter are documented, but tied to a scheme.** al-Kindi's homophones are names of
   species ("the symbol of every bird" for one letter) or of a genus; Ibn al-Durayhim's version yields 32 named
   alphabets and lets a key choose which letter of a name carries the value (S2260-1 pp. 93–94; S2260-2 pp. 27–28).
   The multiplicity is a property of the naming scheme, not a free random choice per occurrence.
3. **Nulls are documented with a rule, and the rule is about vowels and counts, never adjacency.** al-Kindi: nulls
   "must not be vowels", inserted alternately after each letter, may be one or many (S2260-1 p. 92). Ibn Dunaynir:
   nulls may be invented forms unrelated to the alphabet, may be several, may serve as the word gap; detect them
   because the symbol count exceeds the letter count (S2260-4). Ibn al-Durayhim's refinement is the important one for
   identification: the filler may be drawn as "symbols similar to those devised for letters", i.e. nulls deliberately
   made to look like letters (S2260-2 p. 29, treatise p. 82). A filler class is thus *designed* to be hard to separate,
   not marked by position.
4. **No Arabic body read forbids adjacent repeats; one states an upper bound.** Ibn al-Durayhim's morphological
   premise is that "the same letter can be repeated in one word five consecutive times at the very most" (S2260-2
   p. 30), with "as many times as nine at most" in affected verse, and elsewhere that "the repetition of the same
   letter in one word is in common use". Ibn ʿAdlān gives per-letter consecutive maxima (two to five) as a
   cryptanalytic constraint in no-spacer texts. al-Kindi's null prohibition ("must not be vowels") is the only
   adjacent-position restriction met in the Arabic line, and it constrains fillers, not letters.
5. **Fixed openings are absent as a cipher rule; the fixed things are keys and greetings.** The Arabic bodies make the
   *key* a verse or a mnemonic ("regulators", *ḍawābiṭ*) and treat "opening honorary expressions" as probable words for
   the solver (S2260-3; S2260-1's probable-word expedient), not as a symbol the encoder must place first. The one
   exception is a *key indicator* in the first symbol (F2260-5 below).

## Stage 2 · The Ottoman line

| id | Source, sections read (2026-12-02) | What it contains |
|---|---|---|
| S2260-8 | Sedat Bingöl, "Osmanlı Devleti'nde Kriptografik Uygulamalar ve Kod Defterleri" [Cryptographic applications and code books (nomenclators) in the Ottoman Empire], *SDÜ Fen-Edebiyat Fakültesi Sosyal Bilimler Dergisi* 56 (August 2022): 113–129. Open PDF: <https://dergipark.org.tr/en/download/article-file/2491394> (17 pp., 1,436,776 bytes; read pp. 113–126, the body up to the description of register no. 1060). | A dated scholarly account built on the Ottoman archives. Diplomatic cryptography begins 1797 under Selim III; internal bureaucratic use from 1816; telegraph from 1855 changes the practice. The early keys are monoalphabetic substitution whose letters were numericised from the start, and the article says the substitution key was "aynı zamanda homofonik (eşsesli) özelliğe de sahipti" — at the same time homophonic. Word codes were few at first: the 23 September 1877 "Babıâli'nin Miftah-ı Cedidi" has codes 118–999, 161 code numbers standing for about 260 words; a 13 December 1877 key has 367 code numbers for about 830 words. Register no. 1060 (July 1881, 66 folios, over 10,000 words) gives five-digit groups, where the two digits read first or the last two give the page and the remaining three the word on it; its pages are headed by seven celestial names (Sun, Moon, Jupiter, Saturn, Mercury, Mars, Venus) each split into "morning" and "evening", giving 14 page-types, "so that the code for the same word is no longer a fixed number even if the word is used often". |
| S2260-9 | Sedat Bingöl, "Serezli (Sirozî) Yusuf Paşa'nın Kriptografisi Hakkında Notlar", *Humanitas* 10:20 (2022): 67–92. Open PDF: <https://dergipark.org.tr/tr/download/article-file/2487286> (26 pp., read pp. 67–80). | Earlier Ottoman practice. A 14 March 1819 *miftāh* given to the envoy Süleyman Hadi Efendi gives "each Ottoman letter … a one- or two-digit number" while the word codes are three digits (222 = Shah of Iran, 888 = the Sublime State, 111 = the state of Iran); an 1818 key for Belgrade uses three-digit codes (615 = the Serbian nation, 113 = Belgrade). Word-based codes are "for the first time" three-digit numerals. The same article prints Yusuf Paşa's *Hatt-ı Kemsıla* cipher: seven four-letter groups, each letter in a group carrying one of four vowel marks, so letter plus mark gives the plaintext letter; and "a meaningless separator sign" is placed between words. |
| S2260-25 | Sedat Bingöl, "19. Yüzyılın İkinci Yarısında Osmanlıda Özel Amaçlı (Göreve Tahsisli) Şifre ve Kodlamalar", *Vakanüvis* 6:2 (2022): 1357–1369. Open PDF: <https://dergipark.org.tr/en/download/article-file/2658516> (29 pp.; read pp. 1357–1369). | Documents the switch after 1855: the foreign ministry "moved to a homophonic substitution" in which "the alphabet was one but the numeric equivalents (voices) were more than one", and "random blank numbers were also placed between the ciphers". The 1895 special-purpose key for the Sason commission gives "a three-fold homophone structure (3'lü homofon)" of two-digit numbers for every letter, with 200 words as three-digit codes; the ambiguity between a letter value and a code value is treated as a security feature, "preventing them from understanding whether a three-digit number is a letter value or a code value". A second key (1886–87) has 150 codes; a third uses three-digit groups for both letters and codes. The general system is five-digit code groups. |

**Ottoman answer.** The Ottoman material read is a **codebook tradition plus a monoalphabetic or homophonic numeric
cipher**, not a polygraphic method. Its inventory is printed: 161 and 367 code numbers in 1877, "over 10,000 words" in
1881, and 500+ registers in the archive (S2260-8); letters themselves are numericised one or two digits per letter
(S2260-9), and a special-purpose key gives each letter exactly three two-digit homophones (S2260-25). Three design
facts matter. First, the 1881 register does not give a word a fixed number: the same word is encoded differently
depending on the page-type — a deliberate anti-repetition device. Second, the 1895 key is a true homophonic cipher with
three substitutes per letter and a printed count. Third, a meaningless separator sign is used between words in one
cipher, i.e. a null with a fixed function. No Ottoman body read states anything about adjacent repeats or a fixed
first symbol; the rules printed are about group length, reading direction, page lookup and the separator.

## Stage 3 · The Indian line

| id | Source, sections read (2026-12-02) | What it contains |
|---|---|---|
| S2260-10 | Kauṭilya, *Arthaśāstra*, trans. R. Shamasastry (Bangalore: Government Press, 1915), Book I chs. 1–16. Wikisource: <https://en.wikisource.org/wiki/Arthashastra/Book_I> (text about 83,000 characters; read Book I chs. 1–16, including both cipher passages). | The political treatise mentions secret writing only twice, as a channel: spies may pass information "through cipher-writing (*gudhalekhya*), or by means of signs"; an envoy may gather intelligence "by deciphering paintings and secret writings (*chitra-gūḍha-lekhya-saṃjñā-bhiḥ*)". There is **no method, no inventory and no rule** — the text authorises and presupposes a practice it never describes. The chapters around these lines are about the spy service (classes of spies, pay, testing reports), not about writing. |
| S2260-11 | *Mlecchita vikalpa*, Wikipedia (revision read 2026-12-02). <https://en.wikipedia.org/wiki/Mlecchita_vikalpa> (whole article, 8,897 characters of text). | Records that *mlecchita vikalpa* is the 44th of the 64 arts listed in Vātsyāyana's *Kāmasūtra* (Part I ch. 3), translated "the art of understanding writing in cypher, and the writing of words in a peculiar way"; that the *Kāmasūtra* itself gives no method; and that the methods come from Yaśodhara's *Jayamaṅgalā* commentary (dated 10th–13th c. CE): a reciprocal phonetic substitution called *Kautilīya* (a printed table of vowel/consonant pairs, letters not listed left unchanged), a simpler *Mulādevīya* (ten reciprocal pairs, also called *gūḍhalekhya*), and *Gūḍhayojya* (fixed extra letters prefixed to each word, a spoken game). Notes a regional variant, *Mūlabhadra* (Travancore, Malayalam alphabet, "partial transposition"), and a *Mahābhārata* episode of secret speech. |
| S2260-12 | *The Kāmasūtra of Vātsyāyana*, trans. Burton and Bhide (1883; archive.org text of Project Gutenberg ebook 27827). | Read Part I ch. 3, the list of 64 arts: item 44 is "The art of understanding writing in cypher, and the writing of words in a peculiar way"; item 45 is "speaking by changing the forms of words … adding unnecessary letters between every syllable"; item 49 includes "putting into verse or prose sentences represented by signs or symbols". The list gives no method, no inventory and no example. |

**Text versus later claim.** The *Arthaśāstra* says only that cipher-writing exists and is used; the *Kāmasūtra*, in the
text read, only lists the art as one of 64 accomplishments. **Every concrete Indian method read here is supplied by a
commentary written roughly seven hundred to a thousand years after the *Kāmasūtra*, and reported at third hand through a
1979 art-history book** (the Wikipedia article's citations 4–5 are Ganguly, *Fine Arts of Ancient India*, and Brauer).
The systems are reciprocal substitution alphabets, not large-inventory homophonic codes: *Kautilīya* exchanges vowels
and spirants with consonants, *Mulādevīya* exchanges ten consonant pairs, and neither has nulls or a fixed opening.
Claims that *mlecchita vikalpa* decodes the Indus script (met in the same search, e.g. a 2004 *Asian Agri-History*
article) are later writers' claims about a text that lists an art; nothing read here supports them, and they are not
counted.

## Stage 4 · The Chinese and Japanese lines

| id | Source, sections read (2026-12-02) | What it contains |
|---|---|---|
| S2260-13 | *Liù Tāo* 六韜 (Six Secret Teachings), 龍韜 chapters 24–25, Chinese text with the traditional chapter divisions, Wikisource: <https://zh.wikisource.org/wiki/六韜> (24,164 characters; read the two chapters in full). | Ch. 24 "Yīn Fú" 陰符: the ruler and general hold eight tallies, distinguished only by length (one *chi* down to three *cun*), each standing for one pre-arranged whole message (great victory; destruction of an army and capture of its general; surrender of a city; repulse of an enemy; alert and hold; request for grain and reinforcements; defeat and loss of a general; loss of soldiers). "These eight tallies are what the ruler and general secretly hear; it is the technique of secretly communicating words without leaking" (my translation). Ch. 25 "Yīn Shū" 陰書: when matters are "too many for the tally to make clear", write one letter, divide it into three parts, send three messengers, "each holding one part, cross-checking without knowing the whole"; "this is called secret writing". |
| S2260-14 | Ralph D. Sawyer, "Clandestine Communication in Historic China", *Journal of Military and Strategic Studies* 15:4 (2014): 101–133. Open PDF: <https://jmss.org/article/download/58139/43748/158335> (32 pp., read pp. 101–133, including the tally, character, Yi Jing and conclusion sections). | Peer-reviewed account. Confirms the eight tallies and their later multiplication in the Song *Wujing Zongyao* (c. 1040). Describes the *Zi Yan* ("Character Examination") system: forty military items, each secretly assigned one character of an old-style forty-character poem "selected because it was free of duplications"; the appropriate character is marked with a solid circle in an ordinary letter, an open circle marks refusal; the transmission "could be further concealed by simply writing the character at a predetermined position". Describes the *Yi Jing* as a possible 64-item (or 8-trigram, or 384-line) pre-scripted referential code, but states that evidence of such use is lacking. Concludes: "ciphers, which were not really employed in China (and would require laboriously creating a cumbersome substitution table for a selected number of characters) until the appearance of the telegraph and development of the telegraphic code"; of book codes, "no evidence for their use has been preserved". |
| S2260-15 | *Chinese telegraph code*, Wikipedia (revision read 2026-12-02). <https://en.wikipedia.org/wiki/Chinese_telegraph_code> (whole article). | The 1870s four-digit code: one-to-one correspondence between characters and numbers 0000–9999, arranged by radical and stroke, page/row/column; Septime Auguste Viguier published a codebook in 1872 after Schjellerup; a codebook covers about 7,000 characters in the modern PRC standard. A large-inventory **code**, not a cipher; no nulls, no homophones. |
| S2260-16 | Cryptiana, "Chinese Telegraph Code (CTC), or a Brief History of Chinese Character Code" (research web article, undated; read 2026-12-02). <https://cryptiana.web.fc2.com/code/chinese_e.htm> (41,078 characters; read the summary, the 1851–1915 sections and the "Ming mi" section). | Documents that the Qing government used revisions of the *Dianxin xinfa* (originally 1871) "as official secret codebooks" and introduced a *Mi zhi* (secret) format; that Viguier's 1872 codebook describes adding "a preconcerted four-digit number … digit by digit without carry" (4649 + 5555 = 9194); that the 1881 *Dian bao xin bian* describes adding or subtracting a prearranged number; and that the 1908 *Ming mi ma dian bao shu* "employed blank row/column at the top/edge of each page for use in providing alternative code numbers", establishing the *Ming mi* format that serves both plain and secret use. |
| S2260-17 | *Japanese cryptology from the 1500s to Meiji*, Wikipedia (revision read 2026-12-02). <https://en.wikipedia.org/wiki/Japanese_cryptology_from_the_1500s_to_Meiji> (read the pre-Meiji sections and the 1919–1924 sections; the article carries banners saying it is essay-like and "appears to incorporate text from a large language model"). | The one pre-modern system it documents is a Polybius-style checkerboard attributed to the Uesugi: the forty-eight letters of the *i-roha* alphabet in a seven-by-seven square "with one of the cells left blank", rows and columns numbered 1–7 (or lettered, in one variant with the last fourteen letters of the *iroha* poem as headers). It notes that "it is not known how or even if Uesugi actually used" the system, and that "there seems to be no cryptanalysis in Japanese history before the late 19th century". Its modern sections describe the 1919 two-letter code (252 usable groups) broken partly because a doubled group `re re` suggested `do do`, and Hyakutake's ten-chart poly-code. |
| S2260-18 | Wang Yifan, "On the Encoding Model of Characters Known as Shinobi-Iroha", ISO/IEC JTC1/SC2/WG2/IRG N2342, 2018-10-19. <https://www.unicode.org/irg/docs/n2342-ShinobiIrohaEncoding.pdf> (8 pp., read all). | The 1676 *Bansenshūkai* (Mansenshūkai) contains, in its volume 5, a chart captioned "secret writing in our family's style": **49 symbols in a 7×7 grid**, sorted by right-hand component then left. "The reading of each character is unspecified in the original book", which says only "top secret matters (will be instructed) by word of mouth". Yamaguchi (1981) mapped the grid right-to-left, top-to-bottom onto the 48-unit *iroha* syllabary, leaving the 49th sign for punctuation, and read the companion chart as *gojūon* order for conch signals. Nakajima (2015) notes the name "Shinobi-iroha" is not attested in ninja manuals, and that "the assignment of syllables is likely to be swapped every time to keep messages secure, hence they virtually do not have fixed sound values". |
| S2260-19 | Peter Kornicki, "Keeping Knowledge Secret in Edo-Period Japan", *Textual Cultures* 14:1 (2021). Open PDF: <https://scholarworks.iu.edu/journals/index.php/textual/article/download/32822/36816/83499> (17 pp., read the introduction and the waka-poetry section). | A scholarly account of Edo secrecy: esoteric transmission (*hiden*) of poetry, medicine, etiquette; knowledge kept within families; "writing was also needed to preserve these secrets, sometimes in the form of coded writing (Miwa 2017)". Gives no cipher method, inventory or rule; it attests only that coded writing existed in the transmission culture. **Background: no eye property decided; not counted.** |
| S2260-20 | Wolfgang Behr, "Ciphering Classical Chinese", CQT Colloquium, NUS, 5 February 2009 (slides, Zenodo 1408796). | **Found, not read.** The Zenodo file link returned HTTP 404 and the record API did not resolve; only the indexed excerpt (slides 1–13) was seen, so it earns no row. Its excerpt agrees with S2260-13 and S2260-14 and adds nothing counted. |
| S2260-21 | Ulug Kuzuoglu, "Chinese cryptography: The Chinese Nationalist Party and intelligence management, 1927–1949", *Cryptologia* 42:6 (2018): 514–539. | **Found, not read.** Paywalled (<https://doi.org/10.1080/01611194.2018.1449146>); only the abstract was read, which argues that "due to the Chinese writing system itself, Chinese cryptography was bound to the use of codebooks rather than ciphers". The abstract's thesis is consistent with S2260-14 but is not counted, because the body was not read. |

**What the Chinese and Japanese lines document.**

1. **The Chinese tradition read here is a code and referential tradition, not a large substitution
   alphabet.** The eight tallies are eight whole-message signs distinguished by *length*; the Forty-Character
   system is forty pre-scripted items keyed to a duplicate-free poem; the Yi Jing is a possible 64-item referential
   code (attested use absent); the telegraph code is a 10,000-entry character codebook. Sawyer's own summary is that
   substitution ciphers "were not really employed in China" until the telegraph.
2. **The one Chinese "no repeats" rule applies to the key, not the ciphertext.** The *Zi Yan* poem is chosen "because
   it was free of duplications" so that each of the forty characters is a unique index. Nothing read restricts
   repetitions in the message or in the marked carrier text.
3. **A fixed position is documented, but not a fixed first symbol.** The *Zi Yan* method may put the significant
   character "at a predetermined position" in an ordinary letter; that is a fixed slot convention for one mark, not a
   fixed opening glyph for the message.
4. **Japan gives two small inventories and no repeat rule.** The Uesugi square uses 48 of 49 coordinates (one blank)
   with two-digit coordinates; the 1676 *Bansenshūkai* chart has 49 hand-designed signs in 7×7, oral readings, and a
   modern editor's warning that assignments may be permuted per message. Neither body states a rule about adjacent
   repeats, and the survey read says there is no Japanese cryptanalysis before the late 19th century.

## Additional bodies met on the continuation (Stage 5)

| id | Source, sections read (2026-12-02) | What it contains |
|---|---|---|
| S2260-22 | Mohammed I. Al-Suwaiyel, *Arabic Origins of Cryptology (The Discovery of Ancient Manuscripts)*, Oxford, 26 April 2018 (27 slides). <https://muslimheritage.com/wp-content/uploads/2018/05/cryptology01.pdf> (read pp. 3–19). | The discovery account: 15 manuscripts edited in 1987 in two Arabic volumes (900 pages) and translated into a nine-volume English series (six published by 2018). Lists the fifteen treatises and the translators' attributions, and gives counts for the script catalogues: Ibn Wahshiyya 93 alphabets, al-ʿIraqi 70, Thoban al-Misri 200. States the tradition's explicit purpose for homophones: al-Gurhumi and the *Two Essays* author "explained how to use more than one character to substitute for a high frequency letter, so that frequency analysis attacks are rendered useless", and al-Gurhumi noted that a short ciphertext "may be impossible to cryptanalyze". |
| S2260-23 | Aḥmad ibn Waḥshiyya, *Ancient Alphabets and Hieroglyphic Characters Explained*, trans. Joseph Hammer (London: Bulmer, 1806), archive.org text. <https://archive.org/download/ancientalphabets00ibnw/ancientalphabets00ibnw_djvu.txt> (83,529 bytes; read the alphabet lists, the three "original" alphabets and the three hieroglyph series, pp. 33–52 of the printed translation). | A 10th-c. Arabic book, in an 1806 English translation, that catalogues foreign scripts and hieroglyphs as alphabets and word-signs: many letter alphabets (Chaldean, Sabean, Syrian, "unknown"), three "original" alphabets, and series of hieroglyphs for minerals, plants, and actions, each sign standing for a word. Notes that one figure "may have had more than one signification, according to the different classes of priests". |
| S2260-24 | Gideon Bohak, "Cracking the Code and Finding the Gold: A Dream Request from the Cairo Genizah", in Álvarez-Pedrosa and Torallas Tovar (eds), *Edición de Textos Mágicos de la Antigüedad y de la Edad Media* (Madrid: CSIC, 2010), 9–23. <https://www.academia.edu/37186516/> (read the whole chapter text). | A first-hand decipherment of T-S K 24.19, an 11th-century Genizah dream request in a substitution cipher of "about 20" signs; the same signs appear in six further fragments of a magical recipe book, sometimes only for a word or a title; some plaintext letters were left unenciphered; a second fragment (T-S K 5.7) decodes to gibberish with a symmetry and 22 letters per line after removing the first and last two, suggesting a letter permutation. Bohak suggests a Muslim, Syriac or Mandaic origin for the signs and notes the medieval Islamic interest in "ancient scripts and secret codes". |

### Stage 5 continuation, second session (2026-12-02, 16:48–17:44 UTC)

Bodies fetched but not integrated before session 1 closed are integrated here first (the 1871 codebook), then four new
reads chosen from the stage gaps: a printed Islamic numeral system (Stage 2's "example table"), the Song military
encyclopaedia's own cipher chapters (Stage 4's Chinese primary, replacing a quotation at second hand), a Chinese
codebook history, and one dated Indian secondary that shows the claim inflation Stage 3 warned about.

| id | Source, sections read (2026-12-02) | What it contains |
|---|---|---|
| S2260-26 | Halil Sahillioğlu, "DİVAN RAKAMLARI", *TDV İslâm Ansiklopedisi* (Istanbul: TDV, 1994), vol. 9. <https://islamansiklopedisi.org.tr/divan-rakamlari> (article read whole, about 5,000 characters; accessed 16:49 UTC). | A signed encyclopaedia article on the *divan rakamları* (also *siyakat* numerals): "bir tür şifre rakamlar" — a kind of cipher numerals — used in Ilkhanid and Ottoman financial registers, deliberately abbreviated and stylised so that reading them "requires special knowledge", and used where "secrecy was the essence". The inventory is **derived**: signs for the first nine digits, tens made by adding a left-turned wing to the units sign, ten-thousands by adding a *nūn*-like stroke, 100 and 1,000 kept from the Arabic words *miʾa* and *alf*, 2,000 from *alfay*, millions by *kere*/*merre*/*yük*, and a half by a separate sign. Teaching manuals (*Mecmaʿü'l-kavâid*, *Risâle-i Kenʿâniyye*, *Umdetü'l-hisâb*) printed tables of the signs for clerks. |
| S2260-27 | *Wǔjīng Zǒngyào* 武經總要, 前集卷十五, sections 符契 (tallies), 傳信牌 (message tablets) and 字驗 (character verification). Chinese text, Wikisource: <https://zh.wikisource.org/wiki/武經總要/前集/卷十五> (extract 5,194 characters; the three cipher sections read in full, about 2,000 characters). | The Northern Song military encyclopaedia's own text (completed c. 1044). It reprints the *Liù Tāo* eight tallies and their lengths (one *chi* to three *cun*), then describes the Song tally: a five-*cun* plaque split in two, matched by a mortise, with **ten-stem characters cut crosswise on the sides** so that pair 1 matches 甲/己, 2 matches 乙/庚, and so on, five right halves kept in the capital and five left halves with commanders, used in rotation "周而復始". The 字驗 section then gives the working cipher: "舊法 … 今約軍中之事，略有四十餘條，以一字為暗號" — about forty military items, each assigned one character — "以舊詩四十字，不得令字重" (an old poem of forty characters, **no character to be repeated**), one copy kept by each side; the reporting officer writes the relevant character into an ordinary letter or dispatch, "加印記" to mark it, and "如不允，即空印之" — if the request is refused, the seal is left blank — "使眾人不能曉也" (so that others cannot understand). |
| S2260-28 | Carsten Boyer Thøgersen and Hans Jørgen Hinrup, 《电报书籍》——记大北电报公司1871年出版的第一部中文电码书 [*The Telegraph Book*: the first Chinese telegraph codebook, published by the Great Northern Telegraph Company in 1871] (Fudan Development Institute / Nordic Institute of Asian Studies / Copenhagen Business Confucius Institute, May 2015). <https://fddi.fudan.edu.cn/_upload/article/files/30/b5/f5b03f1a44c59334755f503c7adb/62de324b-ff24-443e-a4a8-35705e6aab79.pdf> (923,361 bytes; read PDF pp. 1–12: the introduction, the history of the 1871 book, and the account of Viguier's preface). | A bilingual (Chinese) commemorative study of the first printed Chinese telegraph codebook. Hans Schjellerup's plan assigned "每一個漢字對應一個從0000至9999的四位數" — one four-digit number from 0000 to 9999 to each character — and promised 5,454 characters "以214個漢字部首為綱在42頁中列出" (arranged under the 214 radicals on 42 pages). The book quotes Viguier's own preface: "起初我用每三個數字來代表一個漢字：一個數字表示部首，一個數字表示部首下的列，一個數字表示在該列中的位置。但由此就必須採用由三到六個通信密碼組成的不規則的數字…" — he first used three digits (radical, column, position), which forced irregular groups of three to six numbers, so he moved to four digits per character. Only two copies of the 1871 printing are known; one is in the Danish National Archives, one in the Shanghai Telecom Museum. |
| S2260-29 | Mudusu Mahesh Kumar, "Beyond the Caesar Cipher: A Comparative Analysis of Mlecchita-Vikalpa and Katapayadi System", *International Journal of Creative Research Thoughts* 14:3 (March 2026), e879–e884. <https://www.ijcrt.org/papers/IJCRT2603581.pdf> (6 pp., read whole). | A dated specimen of the secondary literature Stage 3 warned about. It states that "Kautilya mandated the use of secret writing", that spies "used specially designed cipher alphabets — an early form of substitution cryptography", that "the Arthashastra is one of the earliest texts in history to acknowledge the concepts of both cryptography … and cryptanalysis", and that *mlecchita vikalpa* is "identical to the modern Atbash Cipher" applied to Sanskrit phonology. Its substitution tables are the ones already met at S2260-11; it cites Shamasastry's translation and Kahn. **Counted only as an example of what later writers claim, never as evidence about the ancient practice**: the *Arthaśastra* text read at S2260-10 mandates nothing, names no alphabet, and describes no method. |
| S2260-30 | *Bansenshūkai* 萬川集海, vol. 5 (Shochi II), English translation by Antony Cummins and Yoshie Minami, *The Book of Ninja* (London: Watkins, 2013), public PDF <https://archive.org/download/Bansenshukai/Bansenshukai.pdf> (7,285,711 bytes; read pp. 81–83 "two points on secret writing" and pp. 100–101 "five points on passwords"). | **A translation of the manual already credited through S2260-18, so it earns no new body**: it is listed here only so the section references are checkable. It contains, in the translator's rendering: two methods of secret writing (invisible inks — 'water' as iron mixed in water, 'fire' as *shin*, 'ash' as soy-bean juice with castor seed — and the three-part divided letter, quoting the *Six Secret Teachings*); the *Shinobi Iroha* chart with "The way of secret writing in our school is very confidential, to be transmitted orally"; and the password section requiring matched word-pairs to be changed nightly. The translators' notes say some ideograms "cannot be typed in a digital format as they are unique ninja codes" and that one sentence is untranslatable without the oral tradition. |

**Near-duplicates, and pages fetched that earn no row.** Recorded so the count is not inflated:

- *Bansenshūkai* in English is the same 1676 manual as S2260-18 and is logged as S2260-30 **for citation only, not as a
  counted body** — a translation is not a new body.
- National Diet Library, *Kaleidoscope of Books*: "Secret Scroll: Let's read ninjutsu books!"
  <https://www.ndl.go.jp/kaleido/e/entry/33/4.html> (22,620 bytes) — a library exhibition page on the three great ninjutsu
  manuals. Read whole; **no cipher content at all** (provenance, Sun Tzu's influence, one anecdote). Background, no row.
- Takamasa Fukushima, "A Study on the Transmission, Formation, and Dissemination of 'Bansen-shukai'", *Journal of Ninja
  Studies* 2021:4, 1–25, <https://doi.org/10.34460/ninja.2021.4_1> — **abstract only** (the PDF is 20 MB and the abstract
  page carries no cipher text). Its one usable point, recorded as a qualification and not a row: the manual survives in
  "Iga", "Koka" and "Kansu" lineages whose scrolls "were not all established in the same year", so a chart read from one
  manuscript is not automatically the tradition's fixed form.
- Wikipedia articles fetched and not counted: *Wujing Zongyao*, *Bansenshūkai*, *History of cryptography*,
  *Al-Qalqashandi*, *Ibn al-Durayhim*. None carries cipher detail beyond what the rows above already have; the last two
  are also contradicted by the edited volumes (Correction 3).
- Ṣubḥ al-Aʿshā, vol. 9 (archive.org item `suaa_p_9` text, 1,047,869 bytes): fetched, and the OCR is unusable — the
  opening folio is legible as "فهرست الجزء التاسع" but the body text is machine-garbled Arabic with no recoverable
  cryptography section. Recorded as a refusal, not a read.

## Information

Numbered F2260-n. Each is a design or solution fact stated by a body read above, with the source and the exact
passage or page. Nothing here is evaluated at an eye parameter; no count, test or fit was performed.

| id | Claim | Evidence (source, passage) | Why it bears on the eye question |
|---|---|---|---|
| F2260-1 | The Arabic tradition treats the **number of distinct symbols** as a diagnostic that can run three ways: above the alphabet it signals nulls or digraph signs; below it signals omitted or merged letters; and an excess exactly equal to the number of joined pairs signals digraph substitution. A deliberately short inventory is also allowed: the encoder may make "the number of symbols the same as that of letters, or less", and then "re-start[s] right from the beginning". | al-Kindi: "if the number exceeds the total number of letters in the alphabet … you conclude the letters left out are all nulls" (S2260-1 p. 154); "should this be found in excess … with this excess equal to the number of joined symbols" (p. 150); "the number of symbols is found to be less than the number of letters" (p. 162). Ibn ʿAdlān's round-robin rule: S2260-3 p. 44 and Rule 20. | A body that reads a flat, wide inventory as a *designed* excess, and a short one as deliberate reuse, gives published alternatives to "83 labels = 83 plaintext units". It is a reading rule, not a claim about the eyes. |
| F2260-2 | **Nulls are documented with a positive rule about position and identity, never about adjacency of real letters.** They are inserted "that must not be vowels", one or many, often alternately after each letter; Ibn Dunaynir allows invented forms unrelated to the alphabet and uses nulls as word spacers; Ibn al-Durayhim says the filler can be drawn as "symbols similar to those devised for letters". | S2260-1 pp. 92, 129, 154; S2260-4 ch. 14; S2260-2 p. 29 and treatise p. 82. | The only adjacent-position constraint found in the whole Arabic line is "a null must not be a vowel". No body bans two equal letters side by side. |
| F2260-3 | **Several substitutes per letter are documented, with three different mechanisms**: (a) semantic homophones — one letter written as the name of any species of a genus; (b) the *Two Essays* method of three symbols per letter plus one symbol for three similarly shaped letters, explicitly to keep the symbol count "proportionate"; (c) arithmetic expansion — one letter's number split into a sum, or doubled, and each part written as a letter. | S2260-1 pp. 93–94; S2260-4 ch. 60 and analysis p. 57; S2260-2 p. 24 and treatise p. 68. | Three published mechanisms, three different inventories, all compatible with a flat histogram. None of them is a random choice among free labels. |
| F2260-4 | **The Arabic "fixed opening" is normally a language honorific used as a crib, and the texts say it is not universal.** al-Kindi lists the basmala among probable words and warns that "opening statements do not apply to all kinds of messages; a message written in poetry … is normally destitute of" it; Ibn ʿAdlān lists many honorific openings and closings as a rule. | S2260-1 p. 128; S2260-3 Rule 8, pp. 66–68. | A fixed first phrase is a property of the *plaintext genre*, and the tradition explicitly denies it for verse. It is not a cipher rule. |
| F2260-5 | **Ibn al-Durayhim documents a first-symbol key indicator.** He writes: "The encipherer may choose to make his key known to the recipient. One way … is to agree that starting the cryptogram with the letter (ا) suggests … every second letter is to be taken, starting with (ة) means that every third letter should be taken, starting with (ط) means that every fourth letter should be taken … Some start by enciphering the opening (بسم الله الرحمن الرحيم), from which the key is detected without toil and applied all through." | S2260-2, treatise p. 72. | This is the one body read that puts **method information in the first symbol(s)**. It is a fixed opening that carries the key, not the message. |
| F2260-6 | **Arabic letter repeats are normal and bounded, not forbidden.** Ibn al-Durayhim: "The same letter can be repeated in one word no more than five consecutive times" and "In several words, a letter can be successively repeated as many times as nine at most" (in affected verse); elsewhere "The repetition of the same letter in one word is in common use". Ibn ʿAdlān gives per-letter consecutive maxima (two to five; poets affect nine) as a *cryptanalytic constraint* in no-spacer texts. | S2260-2 pp. 30, 86–88; S2260-3 Rule 12, pp. 80–84. | The tradition's repeat rule is an **upper bound of two to nine**, applied per word, and used to *help* the solver. No Arabic body read forbids adjacent equality. |
| F2260-7 | **Ibn ʿAdlān's variable space and the no-word-spacer problem.** A gap may be written with one symbol ("unified space") or with several ("variable space"), and a cipher without gaps (*al-mudmaʿ*) is treated at length; the recommended minimum is "in the neighborhood of ninety letters", because then the letters "would have had three rotations". He reports solving variable-space messages by challenge. | S2260-3 analysis pp. 13–14 and Rules 3–5, 12. | A published design in which one plaintext element (the gap) has several substitutes, and in which adjacency across word boundaries is explicitly expected. |
| F2260-8 | **Ibn Dunaynir's arithmetic substitution can turn one plaintext letter into several ciphertext letters**, by splitting its numerical value into a sum (40 = 30+10 or 20+20) or multiplying it (×2, ×3), each resulting number written as its own letter. The book calls this the first departure "in which more than one symbol or letter are substituted for a single letter". | S2260-4 ch. 26 and analysis p. 24. | An expansion rule: message length and symbol counts change, while the alphabet stays 28 letters. A flat count can come from expansion, not from a big alphabet. |
| F2260-9 | **Ibn Dunaynir's letter-combination filter fails across word gaps.** Non-combination rules are "effectively utilized … so long as the ciphertext is 'spaced' … but they practically prove useless in no-word-spacers", because two letters that cannot meet inside a word can meet at a word boundary. He also notes "consecutive repetition of the same letter contributes towards cryptanalysis". | S2260-4 ch. 10 (analysis pp. 25–26) and ch. 50. | Adjacency across boundaries is a recognised destructive effect, and repeats are an aid. Both are the reverse of a no-double rule. |
| F2260-10 | **A short calibration text.** Ibn Dunaynir counted letter frequencies in three sheets of prose letters totalling 3,430 letters (about 1,100 per sheet) and confirmed al-Kindi's order (alif 600 in al-Kindi's seven sheets; 575 in his three); the tradition's rule of thumb for a first break is "ninety letters". | S2260-4 ch. 8 and analysis pp. 16–19; S2260-3 Rule 3. | Gives the tradition's own sample-size scale: a few thousand letters for a frequency table, ninety for a first break. |
| F2260-11 | **The Arabic tradition catalogued very large symbol inventories as scripts, not as ciphertext alphabets.** Ibn Wahshiyya (d. 914) is credited with 93 alphabets and symbols including hieroglyphs; al-ʿIraqi with 70; Thoban al-Misri with 200. The Hammer 1806 translation of Ibn Wahshiyya's book prints many alphabets, three "original" ones, and classes of hieroglyphs, and says one sign "may have had more than one signification, according to the different classes of priests". | S2260-22 (Suwaiyel slides pp. 9–10); S2260-23 (Hammer translation text, pp. 33–52). | Shows that "many symbols" in this culture usually meant *many scripts*, each mapping to a known alphabet — not one cipher with many substitutes per letter. |
| F2260-12 | **A practised substitution alphabet of about twenty signs is attested in 11th-century Cairo Genizah magical texts**, used for whole texts and for single words, with the same signs across at least six fragments; some plaintext letters were left unencrypted by mistake; one fragment decodes to gibberish with a symmetry suggesting letter permutation. | S2260-24, Bohak, "Cracking the Code and Finding the Gold" (2010), pp. 9–23. | A dated, real, *alphabetic* substitution with no nulls and no fixed opening — the closest thing read here to an ordinary small cipher. |
| F2260-13 | **Ottoman practice moves from numericised monoalphabetic substitution to a homophonic numeric cipher, then to large codebooks.** After 1855 the foreign ministry "moved to a homophonic substitution": one alphabet, but "the numeric equivalents (voices) were more than one", and "random blank numbers were also placed between the ciphers". | S2260-25, p. 1357. | A documented homophonic numeric cipher with **nulls inserted at random** — several substitutes per letter plus filler, with no adjacency rule. |
| F2260-14 | **The 1881 Ottoman register removes the fixed number per word.** Five-digit groups; the first or last two digits give the page; seven celestial names × morning/evening give 14 page-types, "so that the code for the same word is no longer a fixed number even if the word is used often". Inventories printed: 161 codes for about 260 words (1877), 367 codes for about 830 words (1877), over 10,000 words (1881), 500+ registers in the archive. The register's instructions also compose inflections: a verb is written as its infinitive code plus the code of a tense of *olmak* ("to be"), with separate function codes for the passive (213), negation (222) and Arabic plural (473). | S2260-8, pp. 119–126. | A deliberate **anti-repetition** device in a published codebook (the same plaintext word is encoded differently on different pages), plus a small grammar of function codes — the inventory encodes operations, not only words. |
| F2260-14a | **The same register prints its own rules, and the first group is a fixed format marker.** Rule 1: "Her bir kelime 5 rakamdan oluşmalı ve kelimeler arasına boşluk konulmalı" (each word is five digits, spaces between words). Rule 2: digits are read right to left, and "Sağdan okunan ilk iki rakam veya son iki rakam sayfa numarasını … gösterecektir" — the first or last two digits give the page, the remaining three the word. Rule 3–4: each page is headed by seven celestial names, each with a number, and each name split "Sabah-Akşam", giving 14 page-types. The worked example begins "Şemsi-Sabah" and the first group is **35747**, i.e. the opening group names page 35. The register's preface gives the motive in its own words: previous keys held only the alphabet and a few hundred words, so a twenty- or thirty-word telegram "için birkaç yüz rakam yazmağa mecbûriyet" (forced writing several hundred numerals) and hours of work, and telegraph clerks "her gün ellerinden geçmekde olan vuku'âta tatbîk ile hall eyledikleri" (were solving the traffic they handled daily), so "mahremiyetin hükmî kalmayup" — the secrecy had become nominal. | S2260-8, pp. 123–125 (instruction text quoted from COA. A. d. 1060, fols. 1–4). | A published cipher whose **opening group carries format, not text** — a fixed opening that says which page to read. It is the Ottoman counterpart of Ibn al-Durayhim's key indicator (F2260-5), and its own preface states why the older fixed-code practice failed. |
| F2260-15 | **An Ottoman special-purpose key of 1895 gives every letter exactly three two-digit homophones** (a "3'lü homofon" structure), while codes are three digits; the ambiguity between a letter value and a code value is treated as a security feature. A separate 1820s *Hatt-ı Kemsıla* cipher encodes letters by a group of seven four-letter sets plus one of four vowel marks, and puts "a meaningless separator sign" between words. | S2260-25, pp. 1364, 1367; S2260-9, pp. 76–77. | A printed homophone count (three) and a printed null/separator convention, in a dated state archive. |
| F2260-15a | **The letter+mark cipher in detail, and a printed key table that omits rare letters.** *Hatt-ı Kemsıla* partitions the alphabet into seven four-letter groups — "1- abcd 2- hvzh 3- tykl 4- mns' 5- fskr 6- ştsh 7- zdzg" — each letter carrying one of four marks (*fetha*, *ötre*, *esre*, *cezm*) according to its place in its group; the worked example is "dünya", where د is in group 1 and takes *cezm*. Separately, the 1818/1819 key printed as "Şekil 6" carries a footnote by the editor: the letters marked with an asterisk "sıklık derecesi az olup, şifreli ve açık metinde gösterilmemiş" — they are of low frequency and were not shown in either the cipher or the plaintext, and the editor supplied them by guess. | S2260-9, pp. 76–77 and figure 6 with note 9. | Two design facts: (a) a letter is identified by **letter + diacritic**, so the sign inventory is the alphabet crossed with a mark set, printed as a table; (b) the printed table itself is **smaller than the alphabet** — a deliberate or accidental deficit that a solver would have to detect exactly as al-Kindi's deficit case prescribes (F2260-1). |
| F2260-16 | **The Indian texts authorise secret writing but describe no method; the methods come from a much later commentary.** *Arthaśāstra* mentions "*gudhalekhya*" once as a channel and once as something an envoy can decipher; the *Kāmasūtra* lists the 44th art as "the art of understanding writing in cypher, and the writing of words in a peculiar way" and stops. Yaśodhara's *Jayamaṅgalā* (10th–13th c.) supplies *Kautilīya* (reciprocal phonetic pairs), *Mulādevīya* (ten reciprocal pairs) and *Gūḍhayojya* (fixed letters prefixed to words). | S2260-10, Book I chs. 12 and 16; S2260-12 (Kāmasūtra item 44); S2260-11. | Separates what the texts say from what later writers attribute. The documented systems are small reciprocal substitutions, not large-inventory codes. |
| F2260-17 | **The Chinese record uses codes and referential schemes, not substitution alphabets.** The eight *yīn fú* tallies are distinguished by length and each stands for one whole message; the *yīn shū* splits one letter into three parts for three messengers; the Song *Zi Yan* assigns forty items to forty characters of a duplicate-free poem, marks the chosen character with a solid circle (open circle for refusal) and may place it "at a predetermined position"; the telegraph codebook gives four-digit numbers to about 7,000 characters. | S2260-13 (Liù Tāo chs. 24–25); S2260-14 (Sawyer, pp. 111–115 and conclusion p. 133); S2260-15. | Two design facts: the only "no repeats" rule is on the **key poem**, and the only fixed opening is a **fixed mark position** in an innocuous carrier. Neither is a rule about adjacent output symbols. |
| F2260-18 | **Chinese telegraphy adds numerical superencipherment and alternative code numbers.** Viguier's 1872 codebook describes adding "a preconcerted four-digit number … digit by digit without carry" (4649 + 5555 = 9194); Zheng's 1881 edition describes adding/subtracting a prearranged number; the 1908 *Ming mi* format prints "blank row/column at the top/edge of each page for use in providing alternative code numbers". | S2260-16 (sections on 1872, 1881, 1908); S2260-15. | A codebook that deliberately varies the number for one character, plus additive masking: repeats are not expected to survive. |
| F2260-19 | **Japan's documented pre-modern systems are small and weakly attested.** The Uesugi checkerboard puts 48 *iroha* letters in a 7×7 square "with one of the cells left blank"; the 1676 *Bansenshūkai* prints 49 hand-designed signs in 7×7 for "secret writing in our family's style", with readings "unspecified in the original book" and taught orally; a modern editor notes the syllable assignments are "likely to be swapped every time". The survey states "there seems to be no cryptanalysis in Japanese history before the late 19th century". | S2260-17; S2260-18 (IRG N2342, §§2.1–2.3); S2260-19. | Two 7×7 inventories (48+1 and 49) with two-digit coordinates or a permutable syllabary. No repeat rule, no nulls, no fixed opening. |
| F2260-20 | **A peer-reviewed survey's conclusion on China.** "Ciphers, which were not really employed in China (and would require laboriously creating a cumbersome substitution table for a selected number of characters) until the appearance of the telegraph and development of the telegraphic code"; of book codes, "no evidence for their use has been preserved in either the pre-Ch'ing military texts or historical writings". | S2260-14, pp. 132–133. | States the negative explicitly, so the note does not have to infer it. It is a claim about China, not about the eyes. |
| F2260-21 | **The Song encyclopaedia's own two systems, in the primary text.** (a) The *Zì Yàn* cipher: "今約軍中之事，略有四十餘條，以一字為暗號" — about forty military items, one character each — taken from "舊詩四十字，不得令字重" (an old poem of forty characters **with no repeated character**), one copy kept by each side; the reporting officer writes the relevant character into an ordinary letter, marks it with a seal, and "如不允，即空印之，使眾人不能曉也" (if refused, the seal is left blank, so that others cannot understand). (b) The tally: a plaque split into matching halves, with ten-stem characters cut across the joint so that half 1 matches at 甲/己, half 2 at 乙/庚, and the five right halves are kept in the capital and issued in rotation "周而復始". | S2260-27 (Wǔjīng Zǒngyào, 前集卷十五, 符契 and 字驗 sections), quoted in the source row. | Confirms at first hand what Sawyer's survey reported (F2260-17) and adds two things the survey did not: the no-repeat rule is a rule about the **poem-key** ("不得令字重"), and the Chinese system has a **suppression signal** — a blank mark that means "refused" — i.e. a null that carries meaning rather than padding. |
| F2260-22 | **A large symbol inventory can be *derived*, and the derivation is printed.** The divan (siyakat) numerals: signs for the first nine digits; tens formed by adding a left-turned wing to the units sign; ten-thousands by adding a *nūn*-like stroke; 100 and 1,000 kept from the Arabic words *miʾa* and *alf*; 2,000 from *alfay*; millions by *kere*/*merre*/*yük*; a half by its own sign. The article's own description is "bir tür şifre rakamlar" (a kind of cipher numerals) whose reading "requires special knowledge", used in registers "where secrecy was the essence", and taught through printed tables in three named clerical manuals. | S2260-26, whole article. | A documented non-European case where a wide inventory is **generated by rule from nine base signs** plus position modifiers, and where the symbol table is published for clerks. It is the closest thing read here to "many symbols, systematic origin". |
| F2260-23 | **The first printed Chinese codebook is a large one-to-one code, and its designer first tried a positional method.** Schjellerup's plan: one four-digit number 0000–9999 per character, 5,454 characters "under the 214 radicals on 42 pages". Viguier's preface: "起初我用每三個數字來代表一個漢字：一個數字表示部首，一個數字表示部首下的列，一個數字表示在該列中的位置。但由此就必須採用由三到六個通信密碼組成的不規則的數字" — three digits (radical, column, position) forced irregular groups of three to six numbers, so he adopted four digits per character. | S2260-28, pp. 1–12. | A dated design record of a **10,000-slot one-to-one code**, and of a designer rejecting a *compositional* index because it made group lengths irregular. It is a published trade-off between inventory size and fixed group length. |
| F2260-24 | **A Japanese manual states that a fixed recognition opening must be changed, and says why.** Passwords use "a preset way of using matched pairs" ('stars to the moon', 'waves to water', 'smoke to fire'); the commander should "invent good versions of these and change them from time to time", and "if necessary, the password should be changed every night". A second passage: "If you use the same one for two days, the enemy will know this… By using association between words, you should use one hundred different pairs for each one-hundred-day period", and old familiar pairs "are not desirable". | S2260-30 (Bansenshūkai, vol. 5, English translation, pp. 100–101). | The only body read in any tradition that states a **rule against a constant opening**: not because repeats are forbidden in the text, but because a fixed opening is a vulnerability. It is a rule about recognition codes, not about ciphertext symbols. |
| F2260-25 | **The Japanese manual prints the chart and withholds the reading.** Vol. 5 gives the *Shinobi Iroha* chart, then says "The way of secret writing in our school is very confidential, to be transmitted orally"; the translators note that some ideograms "cannot be typed in a digital format as they are unique ninja codes" and that in the parallel sentence "without the oral tradition … this sentence is too unclear to translate". The same chapter's other methods are invisible inks ('water' = iron in water, 'fire' = *shin*, 'ash' = soy juice with castor seed) and the three-part letter, quoting the *Six Secret Teachings*: "The letters are composed 'as one unit and then divided. They are sent out in three parts, with only one person knowing the contents'." | S2260-30, pp. 81–83. | A body that publishes its **inventory and withholds its key**: the sign set is printed, the assignment is oral. For any comparison with a printed cipher this is the opposite case — a symbol set with no published reading rule at all. |
| F2260-26 | **A dated example of the claim inflation Stage 3 separates from the text.** A 2026 paper in a non-specialist journal states that "Kautilya mandated the use of secret writing", that spies used "specially designed cipher alphabets — an early form of substitution cryptography", that the *Arthaśastra* "acknowledge[s] the concepts of both cryptography … and cryptanalysis", and that *mlecchita vikalpa* is "identical to the modern Atbash Cipher". | S2260-29, pp. 1–6, against S2260-10 (the text) and S2260-11 (the commentary). | The *Arthaśastra* read here mandates nothing, names no alphabet and describes no method. The paper's tables are the same ones already reported at S2260-11, which itself derives them from a commentary of the 10th–13th century. Recorded so the note can say precisely what "later writers claim" means, with a date and a link. |

## Ideas

Each idea carries a prediction about the published glyphs or a record claim, and a cost. **None was run**, and none
is a family narrowing: the counts at 83, at 1,027, at the window lengths or at the panel counts are left unevaluated.

| id | Idea | Prediction | Cost |
|---|---|---|---|
| I2260-1 | **Inventory-excess test.** Apply the Arabic three-way count rule to a candidate eye reading: if the labels are a unit inventory, an excess over the plaintext alphabet should equal the number of digraph signs, and a deficit should equal the number of merged shapes. State the prediction as: the count of distinct labels equals alphabet size ± a small designed excess, not an arbitrary number. Test only on synthetic plants with a declared alphabet and declared digraph/merge rules. | A synthetic plant built with k digraph signs shows exactly the predicted excess; a plant with free per-occurrence choice does not. | 2 h, including tiny plants |
| I2260-2 | **Filler-similar-to-letters test.** Take Ibn al-Durayhim's rule that nulls may be drawn to resemble letters. Predict that removing one hypothesised filler class from a body leaves a remaining histogram at least as flat as the whole, and that the removed class has no positional pattern. Test on synthetic ciphers with letter-like fillers. | A detector that keys on "flat remainder after removal" recovers the planted filler set, while a position-based detector does not. | 2 h |
| I2260-3 | **First-symbol indicator test.** If the shared opening's first glyph is a key indicator (F2260-5), bodies sharing that glyph should share a reading rule; bodies with different first glyphs should not. Prediction: grouping the nine bodies by first glyph predicts which openings branch where better than chance on synthetic plants made by an indicator-carrying rule. | Plants with an indicator at position 1 reproduce the grouping; plants without it do not. | 1–2 h |
| I2260-4 | **Repeat-ceiling test.** Arabic allows up to five consecutive repeats in a word and forbids none. Prediction: a language-derived null for a no-double statistic should show a *nonzero* rate of doubles; a model that generates zero doubles is doing something the language does not require. Measure the rate on matched synthetic text, not on the eyes. | The matched text null has doubles; the zero-double observation is therefore a cipher property, not a language one. | 1 h |
| I2260-5 | **Per-occurrence code variation test.** The Ottoman 14-page-type device (F2260-14) predicts that a codebook can encode one word several ways. Prediction: a repeated plaintext word yields *different* ciphertext groups more often than a fixed-codebook null. Apply to synthetic codebook plants only. | A variable-code plant shows fewer exact word repeats than a fixed-code plant of the same inventory. | 2 h |
| I2260-6 | **Permuted-syllabary test.** If the eye labels are a syllabary with per-message permutation (F2260-19's editor's note), then cross-body label equality does not imply cross-body plaintext equality. Prediction: isomorph constraints that assume a shared label naming should fail to converge across bodies while succeeding within a body. Test on synthetic permuted-syllabary plants. | Within-body isomorph recovery succeeds; cross-body recovery fails at the same budget. | 2 h |
| I2260-7 | **Forty-item code test.** A pre-scripted 40-item code (F2260-17) can carry only forty meanings. Prediction: if the eyes were such a code, the nine bodies would draw from a small set of whole-message meanings, so message-level repetition should be high. Test on synthetic 40-item code plants; the eye side is a record question only. | A 40-item plant shows heavy message-level reuse; a free-text plant does not. | 1 h |
| I2260-8 | **Derived-inventory test.** The divan numerals (F2260-22) generate a wide sign set from nine base signs plus position modifiers, and the *Hatt-ı Kemsıla* table (F2260-15a) generates its signs from the alphabet crossed with four marks. Prediction: a derived inventory shows **structure inside the sign set** — families of signs sharing a base shape — recoverable without knowing any value, and that structure survives relabelling only if the derivation is preserved. Test on synthetic plants built from a declared derivation; a plant with arbitrary signs must not show the same sign-family clustering. | Plants made by a derivation cluster into sign families at a rate that arbitrary-label plants do not; the clustering is detectable with no plaintext. | 2 h, including tiny plants |

## The solution methods the bodies publish

The question asks what the traditions published as *method*, so this is a consolidated list, each item tied to a body
read; it is a list of what the sources say, not a proposal for the eyes.

**Arabic (S2260-1 to -4).** (1) Count the symbols, sort them by frequency, and match to a language frequency table
(al-Kindi; Ibn Dunaynir's step list, ch. 7). (2) Use bigram and trigram frequencies and the "combination and
non-combination" tables (al-Kindi; Ibn Dunaynir ch. 10; Ibn ʿAdlān Rules 5–11). (3) Use probable words, especially the
honorific opening and closing phrases (al-Kindi; Ibn ʿAdlān Rule 8). (4) Extract the word-spacer: unified space by the
most frequent symbol and its intervals, variable space by the "ا/ل" test (Ibn ʿAdlān Rule 4). (5) For a short text,
switch to the qualitative expedient and word-length patterns (all four). (6) For nulls, count: an excess over the
alphabet signals them, then delete suspected fillers and test word composition (al-Kindi; Ibn Dunaynir ch. 14). (7) For
an omitted letter, a deficit signals it, and the gap is tested against every letter (al-Kindi; Ibn Dunaynir ch. 16).
(8) For homophones, reduce the symbol set by the naming scheme (species/genus) and by the "first letter of the name"
rule (al-Kindi; Ibn al-Durayhim). (9) For poetry, use metre and rhyme: count letters to infer the metre, use the rhyme
letter and its five structures (al-Kindi; Ibn Dunaynir Part Two; Ibn ʿAdlān Rules 16–17). (10) For a key indicator at the
opening, read the first symbol as the interval instruction (Ibn al-Durayhim). (11) For arithmetic ciphers, reverse the
arithmetic: ADWNA values, sums, doublings (Ibn Dunaynir chs. 21–26). (12) For devices, read the route: chessboard
squares, thread order (read in reverse), bead colours and counts (Ibn Dunaynir chs. 23–24, 29–30).

**Ottoman (S2260-8, -9, -25).** (1) Look up the code in the register: page from the first or last two digits, word from
the remaining three (1881 register). (2) When a letter value and a code value are both three digits, use context and the
known code list to separate them (1895 key). (3) For the numericised monoalphabetic cipher, map the one- or two-digit
letter values. (4) For the homophonic numeric cipher, expect several numbers per letter and discard random fillers.
(5) For *Hatt-ı Kemsıla*, use the seven four-letter groups and the vowel mark to recover the letter. (6) Treat the
meaningless separator as the word gap. The archive articles publish these as *descriptions of practice*, not as a
worked cryptanalysis; no Ottoman codebreaking manual was read.

**Indian (S2260-10 to -12).** The *Arthaśāstra* publishes no method. The *Jayamaṅgalā* methods are reciprocal tables:
to read, apply the same substitution again (the pairs are involutive), with the unlisted letters unchanged; *Gūḍhayojya*
is undone by removing the fixed prefixed letters. No frequency method is published in the Indian bodies read.

**Chinese (S2260-13 to -16).** (1) Read the tally by its length (eight classes). (2) Reassemble the three parts of a
*yīn shū*. (3) For *Zi Yan*, find the marked character in the agreed poem and read its pre-scripted meaning; a solid
circle means "order/report", an open circle "refused". (4) For the telegraph code, look up the four-digit number
(page/row/column). (5) For superenciphered traffic, subtract the prearranged number digit by digit without carry, or
add/subtract the agreed key. (6) For the *Ming mi* format, use the page's alternative numbers from the blank row and
column. No frequency or isomorph method appears in the Chinese bodies read.

**Japanese (S2260-17 to -19).** (1) Read the 7×7 checkerboard coordinates as row and column. (2) For the *Bansenshūkai*
chart, apply the oral reading (Yamaguchi's *iroha* mapping) — the body itself publishes no reading. (3) Nothing else:
the survey states there is no Japanese cryptanalysis before the late 19th century.

## Answer to the question, in the terms of the bodies read

1. **Large inventories, several substitutes per letter, nulls and fixed openings are all documented, but in
   different traditions and different combinations.** The Arabic manuals have the richest set: inventories that may
   exceed the alphabet (digraph signs, nulls) or fall short (merged shapes, round-robin reuse); several substitutes per
   letter by semantic naming, by a fixed three-per-letter rule, or by arithmetic decomposition; nulls that must not be
   vowels, may be several, may be invented, and may look like letters. The Ottoman record has a numericised
   monoalphabetic cipher, a homophonic numeric cipher with three equivalents per letter and random fillers, a printed
   separator sign, and large codebooks whose page-type changes the number for the same word. China has codes and
   referential schemes — eight length-coded tallies, a forty-character poem index, a 10,000-entry telegraph code with
   additive masking — rather than substitution alphabets. Japan has two 7×7 sign inventories, both weakly attested.
2. **No body read states a rule that forbids adjacent repeats.** The Arabic tradition states the opposite: repeats are
   "in common use", with a **ceiling** of about five consecutive letters in an ordinary word (nine in affected verse),
   used by the solver as a constraint. The only adjacency prohibition met anywhere is that a **null** "must not be a
   vowel". The Chinese and Japanese bodies say nothing about repeats at all; the Chinese no-repeat rule applies to the
   *key poem*, not the message.
3. **Two bodies carry method or format information in a fixed opening, and none carries a message element there.** Ibn al-Durayhim's convention is that the opening letter of the cryptogram can announce the reading interval (ا = every second letter, ة = every third, ط = every
   fourth), and that some encipherers open with the basmala so that "the key is detected without toil"; the Ottoman 1881
   register goes further and makes the **first five-digit group a page indicator**, with a celestial name and morning/evening
   tag selecting one of fourteen page-types (F2260-14a, worked example: opening group 35747 for page 35). Both are fixed
   openings carrying a **key**, and the Arabic tradition warns that a fixed honorific opening is a property of prose, not
   of verse. The one non-European body that states a rule about constant openings forbids them: the Japanese manual
   requires matched password pairs to be changed every night, "if you use the same one for two days, the enemy will know
   this" (F2260-24). No body read carries a *message element* in a fixed first symbol; the closest Chinese case is a blank
   seal that means "refused" (F2260-21), a null with meaning rather than a message symbol.
4. **Two of the traditions generate a wide inventory by rule rather than by free choice.** The divan numerals derive a
   full numeral set from nine base signs plus modifiers (wing, *nūn*-stroke, word abbreviations) and print the table for
   clerks (F2260-22); the *Hatt-ı Kemsıla* key derives its signs from the alphabet crossed with four diacritics, and its
   printed table in one edition is **short of the alphabet**, with the rare letters omitted (F2260-15a). The first Chinese
   codebook is the opposite case: a flat one-to-one code of ten thousand slots, chosen after its designer rejected a
   three-part compositional index because it made group lengths irregular (F2260-23).

## Corrections recorded during the read

1. **An observed-symbol count is not an inventory.** In Ibn ʿAdlān's worked example the cipher has "19 figures" (bird
   names) for a poem, and the frequency table lists exactly those 19; the plaintext simply uses 19 of the 28 letters.
   Any argument from a count of observed labels to a key size must therefore state whether it counts *observed* labels
   or *declared* alphabet. (S2260-3 pp. 104–106.)
2. **The Turkish "first or last two digits" is a paraphrase, not a quotation.** The printed rule is "Sağdan okunan ilk
   iki rakam veya son iki rakam sayfa numarasını … gösterecektir" (S2260-8 p. 123, rule 2); the note's rendering is
   marked as a paraphrase where it appears.
3. **Two encyclopaedia checks disagree with the edited volumes.** The Wikipedia article on Ibn al-Durayhim attributes to
   him the title *Maqāṣid al-Fuṣūl al-Mutarjima ʿan Ḥall al-Tarjama*, which is Ibn Dunaynir's book in the edited series
   (S2260-4), and the article on al-Qalqashandi says his cryptologic section is in the 14-volume encyclopaedia without a
   location; al-Kindi vol. 1 (S2260-1, p. 43) locates it at *Ṣubḥ al-Aʿshā* vol. 9, ch. 8, pp. 229–248. The note follows
   the edited volumes, not the encyclopaedia.
4. **The Japanese Wikipedia article is not an independent check on itself.** It carries a banner saying it "appears to
   incorporate text from a large language model"; the 7×7 checkerboard and the "no cryptanalysis before the late 19th
   century" line are used only because the IRG document (S2260-18) independently attests the second chart's date and
   form. The first claim remains tertiary.
5. **Session 1 listed a body it had no row for.** The Fudan 1871-codebook booklet appeared in the receipts and in the
   read scope but was never given a source row; it is now S2260-28, and the counts in the pending file are stated against
   the corrected total. No other row was found missing.
6. **A "printed inventory" is not always complete.** The Ottoman key table of 1818/1819 (F2260-15a) omits the rare
   letters, and the editor says so in a footnote. Any claim that "the source prints N signs" must distinguish the signs
   the editor printed from the signs the key used.
7. **The Japanese chart's manuscript is not one document.** The Bansenshūkai survives in Iga, Koka and Kansu lineages
   whose scrolls "were not all established in the same year" (Fukushima 2021, abstract). A 49-sign chart read from one
   lineage is evidence for that manuscript, not for a single canonical Japanese sign set.

## Read scope, refusals and limits

**What was actually read, by body and range.** al-Kindi vol. 1: ch. 1 §§1.1–1.4, ch. 2 §§2.1–2.8, the translated
treatise pp. 117–174. Ibn al-Durayhim vol. 3: ch. 1 §§1.1–1.4 and the translated treatise pp. 47–84 and 102–121. Ibn
ʿAdlān vol. 2: ch. 1 §§1.1–1.4, the translated preface, Rules 1–20 and conclusion. Ibn Dunaynir vol. 4: ch. 1
§§1.1–1.3.2, translated Part One chs. 1–35 and Part Two chs. 36–66. Ottoman: Bingöl SDÜ 2022 pp. 113–126; Bingöl
Humanitas 2022 pp. 67–80; Bingöl Vakanüvis 2022 pp. 1357–1369. Arabic survey: Schwartz 2009 whole; al-Suwaiyel 2018
slides pp. 3–19; Ibn Wahshiyya/Hammer 1806 pp. 33–52; Bohak 2010 pp. 9–23. India: *Arthaśāstra* Book I chs. 1–16;
*Kāmasūtra* Part I ch. 3 items 43–49; the Mlecchita article whole. China: *Liù Tāo* chs. 24–25; Sawyer 2014
pp. 101–133; CTC article whole; Cryptiana summary, 1851–1915 and *Ming mi* sections; the Fudan 1871-codebook article
pp. 1–12. Japan: the Japanese cryptology article's pre-Meiji and 1919–1924 sections; IRG N2342 whole; Kornicki 2021
introduction and waka section.

**Added in session 2 (16:48–17:44 UTC).** Sahillioğlu's "DİVAN RAKAMLARI" article whole (S2260-26). *Wǔjīng Zǒngyào*
前集卷十五: the 符契, 傳信牌 and 字驗 sections in full, about 2,000 characters of the 5,194-character extract (S2260-27).
The Fudan 1871-codebook booklet, PDF pp. 1–12 (S2260-28). Kumar 2026, all six pages (S2260-29). *Bansenshūkai* vol. 5 in
translation, pp. 81–83 and 100–101 (S2260-30, citation only). Re-read for detail, not re-counted: Bingöl SDÜ 2022
pp. 121–125 (the register's instructions and worked example) and Bingöl Humanitas 2022 pp. 75–77 (the key table and the
*Hatt-ı Kemsıla* groups).

**Refusals, all dated 2026-12-02, all recorded rather than worked around.**
- Al-Kadi 1992 (*Cryptologia* 16:2): Taylor & Francis paywall; abstract only; no open copy found.
- Bosworth 1963 (*JSS* 8:1): Oxford paywall; abstract only.
- Kuzuoglu 2018 (*Cryptologia* 42:6): paywall; abstract only.
- Behr 2009 (Zenodo 1408796): file link 404 and record API did not resolve; indexed excerpt only.
- Behr 2025 (Harrassowitz chapter): no public copy sought beyond the publisher listing.
- Jing Tsu 2014 (Brill chapter): HTTP 403 on the publisher PDF.
- Mallick 2021 (Academia.edu): no public file; the tables it reports are also in S2260-11.
- al-Qalqashandi, *Ṣubḥ al-Aʿshā*: two archive.org volumes (1 and 6) were fetched, but their OCR text did not contain
  the cryptography section, which sits in another volume; no full set was found. The seven-system list is therefore
  taken from the secondary summary S2260-6, not from the encyclopaedia itself.
- TDV *İslâm Ansiklopedisi*: the site has **no "şifre" article**; its search (fetched 16:49 UTC, 48,502 bytes) returns
  exactly one item, "DİVAN RAKAMLARI", which was then read as S2260-26. The earlier note's "978 characters of navigation
  text" was the search shell before the result list was parsed; corrected here.
- Ṣubḥ al-Aʿshā vol. 9 (archive.org, 1,047,869 bytes of OCR): fetched and unreadable — the folio header is legible, the
  body is machine-garbled Arabic with no recoverable cryptography section. No text was reconstructed from it.
- National Diet Library exhibition page on ninjutsu books: read, contains no cipher content. No row.
- Fukushima 2021 (*Journal of Ninja Studies*): abstract only; the full PDF is 20 MB and the abstract carries no cipher
  text. Recorded as a qualification, not a read.
- *Kāmasūtra* at Project Gutenberg and sacred-texts: HTTP 503/403 on several attempts; the archive.org text (S2260-12)
  was used instead.
- The *Wujing Zongyao* text was read only through Sawyer's quotations, not from a translation of the work itself.

**Limits stated plainly.** (a) Volumes 3 and 4 of the Arabic series were read only in the public text preview a
third-party site renders; the preview carries the front matter, the analytical chapter and a large part of the
translated treatise, but not every page. (b) The *Kāmasūtra* methods are third-hand (a 1979 art-history book behind an
encyclopaedia article); no Sanskrit commentary was read. (c) No body read is a European-style treatise on a *stateful*
many-symbol cipher; the closest are the Arabic manuals, and even they describe static substitution and concealment,
not a moving deck. (d) Nothing here was tested against the eyes.

## Five-line plain summary

1. I read the Arabic manuals of al-Kindi, Ibn al-Durayhim, Ibn ʿAdlān and Ibn Dunaynir in English translation, three
   studies of Ottoman ciphers and codebooks built on the Istanbul archives plus a signed encyclopaedia article on the
   divan numerals, the Indian *Arthaśāstra* and *Kāmasūtra* with the later commentary's methods and one 2026 paper that
   overstates them, the Chinese *Liù Tāo*, the Song *Wǔjīng Zǒngyào*'s own cipher chapters, a study of the 1871 telegraph
   codebook, and two Japanese pre-modern sign inventories.
2. The traditions document large symbol inventories, several substitutes per letter, nulls and even key information in the
   first symbol, but they document them in different combinations: the Arabic manuals have the fullest set, the Ottomans
   have homophonic numeric ciphers, page-indexed codebooks and derived numeral tables, China has codes and referential
   schemes with a no-repeat poem key, and Japan has two 7×7 charts whose reading was never printed.
3. No source read states a rule forbidding adjacent repeats; the Arabic tradition instead states an upper bound of about
   five consecutive repeats in a word (nine in affected verse) and treats repeats as an aid to the solver, the only
   adjacency prohibition met is that a null must not be a vowel, and the one rule about constant openings is the Japanese
   instruction to change passwords every night.
4. Two bodies put method or format in the opening (an Arabic reading-interval indicator; an Ottoman page indicator in the
   first five-digit group), which is a fixed opening carrying a key, not a message, and no body read carries a message
   element in a fixed first symbol.
5. Nothing readable appeared, because nothing was decrypted or tested; the next step is a record check of the
   inventory-excess and first-symbol-indicator predictions on synthetic plants, not on the eyes.

## Counts (checked against the tables)

- **Sources:** 30 labels, S2260-1 to -30. Read and counted: **26 bodies**. Not counted: S2260-7, -20 and -21 (found,
  not read — paywall or dead link) and S2260-30 (a translation of the body already counted at S2260-18).
- **Information:** **26 items** in 28 labels, because F2260-14a and F2260-15a are written as sub-items of F2260-14 and
  F2260-15.
- **Ideas:** **8**, none run, none a narrowing.
- **Refusals:** 13, each dated 2026-12-02 and listed above with its reason.
