# GATHER 2264 — Signs that are written and not read: determinatives, classifiers and polyvalent signs

Lane 3, step 2264, 2026-12-02. Read-only gathering. No test, script, score, fit, family narrowing or key was run;
no Eye input file was opened; nothing was fitted to the eyes. The reading window ran 18:48–20:40 UTC (112 min), including fetches and refusals, with note-drafting
interleaved from 19:55 and a first pass of the note written at 19:55–20:20; closeout ran 20:40–20:50 UTC.
The 120-minute reading floor was **not met**: the run ends about 8 minutes short of it, and that shortfall is
recorded rather than rounded up.

Five-line summary for a non-specialist:

1. This step asked how real writing systems use signs that are written but never pronounced, how a reader knows
   which signs to say aloud, and how one sign can stand for several sounds or words.
2. Egypt, Mesopotamia, China, Mesoamerica and Japan all document such signs: determinatives, classifiers, radicals,
   phonetic complements, diacritics, glosses and reading-order marks, and the sources agree they are common rather
   than marginal.
3. The published sign counts move with period, script form and method: Egyptian runs from about 700–900 signs in
   the classical language to several thousand in the Greco-Roman period; cuneiform fell from about 1,500 to about
   600; Maya is quoted at over 1,000 total with no more than about 500 in use at one time.
4. The same text written in different scripts occupies very different numbers of lines (Rosetta 14/32/54;
   Behistun 414/260/112), so written length is a property of the script, not of the message.
5. Nothing was tested and no readable text appeared; every consequence for the eyes is written down as an untested
   idea for a later step.

## Stage 0 — duplicate screen (passed)

**What a new body must add.** A source must state something about signs that carry no pronunciation, about how a
reader selects among a sign's values, or about what this does to sign counts, in a documented script. A source that
only restates "glyphs are ambiguous" or the 2261 asemic-script material adds nothing.

`grep -ril` over `notes/` for the required terms, before any edit:

| term | hits | verdict |
| --- | --- | --- |
| `determinative` | **1 file**: `notes/check/CHECK_2201.md` (F2201-2, Dunand's guess that the Byblos-like stele might be "an alphabet with determinatives") | **new** as a subject; the word occurs once, as a hypothesis about a different inscription |
| `classifier` | 9 files, all statistics or set partitions (e.g. "classifier" in the machine-learning sense) | **new** |
| `phonetic complement` | **1 file**: `notes/gather/GATHER_2137.md`, S2137-4 on rongorongo numerals | **new** as a subject; 2137 reads a rongorongo paper, not the mechanics |
| `polyvalence`, `polyvalent`, `allogram`, `Sumerogram`, `Akkadogram`, `mute sign`, `silent sign` | **0** | **new** |
| `mute` | many files, all "mute" in the sense of muting audio or of a silent control, none about writing | **new** |
| `radical` | 6 gather notes; 2260/2263 use "radical" for Chinese codebook order, Tironian stroke-elements and a square root; 2160 for code "radicals" (digit pairs); 2261 for Xu Bing's borrowed radicals | **new** as a sign-function question; 2261's use is about faking composition |
| `semasiograph` | 2261 only (Salomon's definition for quipu) | **new** as a mechanism |

Bodies already in the record and therefore **not** re-read here: 2137 (rongorongo, phonetic complements in numerals),
2158 (decipherment recovery), 2201 (the Byblos-material stele and its "determinatives" guess), 2260 (Chinese and
Japanese codebooks, divan numerals), 2261 (asemic and invented scripts, semasiography, Xu Bing's radicals). None of
these reads a script's mute layer; 2137's "phonetic complement" is a metaphor for numeral-plus-head-variant, not the
Egyptian or cuneiform mechanism. **The subject is new.**

## Stage 1 — Egyptian hieroglyphs: the mute layer

Read: `Determinative` (whole), `Egyptian hieroglyphs` (writing-system, determinatives, phonetic complements, spelling),
`Egyptian language` (writing systems, morphology), `Gardiner's sign list`, `List of Egyptian hieroglyphs`,
`Hieratic`, `Cursive hieroglyphs`, `Transliteration of Ancient Egyptian`, `Egyptian hieroglyphs` §Decipherment,
and the Egyptological article by Goldwasser & Grinevald (2012).

What the sources say, with quotes:

- A determinative is a sign that classifies the word and is not spoken: "They have no direct counterpart in spoken
  language, though they may derive historically from glyphs for real words" (S2264-1); "which helped in reading but
  were not pronounced" (S2264-1); "These mute characters serve to clarify what the word is about" (S2264-2).
- The same shape is read three ways by context: "the same sign can, according to context, be interpreted in diverse
  ways: as a phonogram ..., as a logogram, or as an ideogram (semagram; 'determinative')" (S2264-2).
- How the reader chooses: the seat sign "can be read st, ws or ḥtm, according to the word in which it is found. The
  presence of phonetic complements—and of the suitable determinative—allows the reader to know which of the three
  readings to choose" (S2264-2). A phonetic complement makes the reader say a sound twice: `nfr` written `nfr+f+r`
  is still read `nfr` (S2264-2).
- Some written signs are deliberately not sounded: `bnr` written `bnrj`, where "the j not being pronounced but
  retained in order to keep a written connection with the ancient word" (S2264-2) — the source's own English
  analogy is "through, knife, victuals".
- Nearly every word carries one: "Nearly every word – nouns, verbs, and adjectives – features a determinative"
  (S2264-1); "It is believed that they were used as much as word dividers as for semantic disambiguation" (S2264-1).
  Determinatives "came at the end of a word" and a class of them effectively marks word ends (S2264-2).
- The classifiers are a system, not decoration: Grinevald's analysis of the Great Hymn to the Aten found they
  "appear with regular frequency, with about the same density, for any portion of the text, and to obey specific
  rules of use" (S2264-10); the classifiers are ordered, meronymic before taxonomic (S2264-10); some words take
  "three or more classifiers for one lexeme" (S2264-10); "some words never take a determinative" and "because of
  considerations of space determinatives are simply avoided" (S2264-10).
- One class of classifier is chosen by sound, not meaning: a "phonetic classifier" "reproduces the phonetic
  structure of the word it follows" (S2264-10), e.g. the KID classifier in the verb `ibi` "to thirst after".
- Mute signs also carry grammar that is absent from the sounds: a classifier can mark the root boundary, nominalize
  an agent, or mark a relative clause, and "The 1st person pronoun has no phonetic representation, but the speaker is
  marked as a human male through the classifier" (S2264-10).
- Sign counts: "Around 800 hieroglyphs are known to date back to the Old Kingdom, Middle Kingdom and New Kingdom
  eras. By the Greco-Roman period, there were more than 5,000" (S2264-2); "the number of signs used remained
  constant at about 700 for more than 2,000 years" (S2264-3); "During this period, the system used about 900
  distinct signs" (S2264-2); Gardiner's list has "763 signs in 26 categories" and the Unicode block "includes 1071
  signs" (S2264-17); "The total number of distinct Egyptian hieroglyphs increased over time from several hundred in
  the Middle Kingdom to several thousand during the Ptolemaic Kingdom" (S2264-17).
- Spelling is loose: "one or several variants exist for almost every word", including "Substitutions of one
  grapheme for another, such that it is impossible to distinguish a 'mistake' from an 'alternative spelling'"
  (S2264-2).

Champollion's summary is the best single sentence in the whole reading: "It is a complex system, writing figurative,
symbolic, and phonetic all at once, in the same text, the same phrase, I would almost say in the same word"
(S2264-2).

## Stage 2 — Cuneiform: Sumerograms, allograms, polyvalence

Read: `Cuneiform` (whole), `Sumerogram` (whole; `Akkadogram` redirects here), `Heterogram (linguistics)`,
`Hittite cuneiform`, `Phonetic complement`, `Sumerian language` (writing system, transliteration, orthography),
`Akkadian language` (writing), `Anatolian hieroglyphs`, `Elamite language` (scripts), ORACC's ATF primer and
advanced conventions, and the ORACC Sign List page for the sign AN.

- A sign's value depends on role: "a cuneiform sign can be read either as one of several possible logograms ...,
  as a phonetic syllable ..., or as a determinative (a marker of semantic category)" (S2264-13).
- The DINGIR example is the clearest documented case of one shape with four jobs: in a Hittite text it "may
  represent either the Hittite syllable an or ... the syllable il, it may be a Sumerogram, representing the
  original Sumerian meaning, 'god' or the determinative for a deity" (S2264-5). A two-sign string DINGIR+A can be
  read "ana", "ila", "il-a", "an-a", "DINGIR-a" or "Da" (S2264-5).
- Sumerograms are written Sumerian words read as another language's word: "the scribes and readers of texts using
  these Sumerograms would not necessarily have been aware of the Sumerian language", and the signs are "substituted
  in pronunciation by the intended word in the text's language" (S2264-6). The Old Akkadian "sheep" sign "was
  retained, but was now pronounced immerum, rather than the Sumerian udu" (S2264-5).
- Heterograms are ordinary in other scripts too: `e.g.`, `i.e.` and `viz.` are read as English phrases, and `&`
  "stands logographically for the local word for 'and' regardless of pronunciation" (S2264-9).
- Determinatives are silent and are marked as such in transliteration: "the second sign, KI, meaning 'earth', is
  not intended to be pronounced, but only specifies the type of meaning the former sign has" (S2264-5); Hittite
  "Determiners are Sumerograms that are not pronounced", and in URUḪa-at-tu-ša "the pronunciation is simply
  /hattusa/" (S2264-8).
- Whether a sign is mute is not always decidable: "Whether a given sign is a mere determinative (not pronounced) or
  a Sumerogram (a logographic spelling of a word intended to be pronounced) cannot always be determined
  unambiguously since their use is not always consistent" (S2264-1).
- One sign, many values, unevenly used. The ORACC page for AN lists 38 values (counted by hand from the page's own
  list, arithmetic) and 13 different sign lists give it 13 numbers; its own lexical entries show `an[sky]` 6,003×,
  `diŋir[deity]` 3,246×, `An` 1,125×, `a[arm]` 4×, `azag[taboo]` 2×, `me[be]` 1×, `aŋ[thing]` 1× (S2264-14).
  The same sign also occurs in 172 compounds (S2264-14).
- Sign counts: "on the order of 1,000 distinct signs, or about 1,500 if variants are included. This number was
  reduced to about 600 by the 24th century BC" (S2264-5); MesZL 907, HZL 375 for Hittite, Elamite "some 130 glyphs
  at any one time" (S2264-11); "the syllable [ɡu] had fourteen different symbols" (S2264-5); "it is not always clear
  if a ligature should be considered a single sign or two collated, but distinct signs" (S2264-5).
- Some sign sequences are read as one word unrelated to their parts: "Diri compounds" — IGI.A "eye + water" is read
  `imhur` "foam" (S2264-5, S2264-13).
- Writing practice encodes dialect, not sound: Emesal was written syllabically "since the usual logograms would have
  been read in Emegir by default" (S2264-13); and some late texts "may not even have been meant to be read in
  Sumerian; instead, it may have functioned as a prestigious way of 'encoding' Akkadian via Sumerograms" (S2264-13).
- One sign can be written with vowels that are not pronounced: in Linear B, the "empty", "null", "dead", "dummy"
  vowels "represent no sound", but their choice is rule-governed by the following syllable (S2264-19).

## Stage 3 — Chinese components and the radical layer

Read: `Chinese character classification`, `Radical (Chinese characters)`, `Kangxi radicals`, `Chinese characters`,
`Shuowen Jiezi`, `Chinese character components`, `Simplified Chinese characters`, `Variant Chinese character`.

- The radical is a lookup layer, not a sound: a radical is "a visually prominent component of a Chinese character
  under which the character is traditionally listed in a Chinese dictionary" (S2264-16); "In modern practice,
  radicals are primarily used as lexicographic tools and as learning aids ... increasingly disconnected from
  semantics, etymology and phonetics" (S2264-16).
- The semantic component is the old "determinative": "a semantic component, also called a determinative or
  signific, one of a limited number of characters that supplies an element of meaning" (S2264-15); in ordinary
  characters it is the radical (S2264-16).
- Proportions are published: of 3,500 frequent characters, "pure semantographs" about 5%, "pure signs" 18%,
  semantic-form and phonetic-form compounds 19%, "The remaining 58% are phono-semantic compounds" (S2264-15).
- "Pure signs" exist and decide no sound: "Components that serve neither function may be classified as pure signs
  with no particular meaning, other than their presence distinguishing one character from another" (S2264-15).
- The same component can be semantic in one character and phonetic in another: "Radicals sometimes play a phonetic
  role instead of a semantic one" (S2264-16), and the radical of a character "cannot be assumed to be indexed the
  same way in two different dictionaries" (S2264-16).
- Counts are conventional and contested: no agreement on "the exact number of radicals or the set of radicals"
  (S2264-16); Shuowen used 540 sections, of which "34 ... have no characters under them, while 159 have only one"
  (S2264-26); Kangxi's 214 radicals index 47,035 characters, median 64 per radical, maximum 1,902, minimum 5
  (S2264-18).
- Signs get merged by decree: simplification included "a substantial reduction in the total number of characters
  through the merger of formerly distinct forms", and "By 1993, 1027 variants were declared obsolete" (S2264-27).
- Allographs are the same sign: "Variants of a given character are allographs of one another" (S2264-28).

## Stage 4 — Maya, and one scholarly account

Read: `Maya script`, Kettunen & Helmke, *Introduction to Maya Hieroglyphs* (Wayeb, 20th ed., 2025), Mora-Marín
(2008) on full phonetic complementation, Valencia Rivera (2021) on Nahuatl determinatives, and `Logogram`.

- Mute semantic signs exist but are rare and contested: "A semantic determinative is a sign that specifies the
  meaning of certain logograms that have more than one meaning. Semantic determinatives, however, are without
  phonetic value" (S2264-20). But the textbook example is now doubted: "the cartouche and the pedestal actually
  read k’in for 'day' rather than being semantic in function" (S2264-20).
- How you prove a sign is mute: an alternative spelling omits it and still reads the same word. At Tonina the gopher
  caption can be written with or without the RAT sign, and "The absence of T758 from this alternative spelling ...
  strongly suggests that it was not pronounced" (S2264-21). The reverse test works too: a sign that receives a
  phonetic complement "was actually read" (S2264-22) — this overturned the day-sign frame hypothesis.
- Two signs, one reading: in T128[501] the personified head plus the thing in its mouth reads 'to drink';
  "Neither of the component signs in this graphic compound is read aloud by itself, but instead they determine the
  reading that the two of them have together" (S2264-21).
- One sign, two jobs in the same corpus: the Nahuatl male-head sign works as a mute determinative before a name and
  as a spoken logogram `tlaka` "man" elsewhere (S2264-22); the Maya IX sign is a classifier that "had to be uttered"
  when it marks a woman's name, and a substantive when phonetically complemented (S2264-22).
- Diacritics are unread but meaningful: a pair of dots is a "syllabic doubling sign" that doubles the adjacent
  syllabogram's value, written `2ka`, `2le` (S2264-20).
- Polyvalence and homophony are both normal: "Polyphony (or homography) means that a given sign has different sound
  values"; homophony is six different glyphs for the pronoun `u-` (S2264-20, S2264-23). T528 can be TUN, CHAHUK,
  KAWAK, `ku` or HAB' (S2264-21).
- Counts and the count problem: "more than one thousand different signs", but "the total of hieroglyphs used at any
  one time did not exceed an inventory of more than 500 signs"; about 200 syllabic signs of which ~60% are
  homophonic, for "some 80 phonetic syllables ... and about 200 graphemic syllables" (S2264-20). And "it is very
  difficult to determine a figure that accurately represents the total number of signs" (S2264-21).
- Written syllables are not spoken syllables: `pakal` is written with three "graphemic syllables" `pa-ka-la` but is
  two pronounced syllables (S2264-20); echo vowels are written but often not said (S2264-23); the active transitive
  suffix is "constantly marked with a wa syllabogram regardless of the vowel of the verbal root" (S2264-20).
- A comparison that matters for counting: "out of the known Akkadian sign inventory of about 600 signs, only 19
  determinatives were in common use", while Old Babylonian used "about 150 signs" (S2264-21). Luwian had ~500 signs
  with 200–300 in use yet "just about every logogram ... could be used as a semantic classifier" (S2264-21).

## Stage 5 — References followed

- Rosetta Stone: three versions of one decree; the surviving hieroglyphic register is 14 lines, demotic 32, Greek
  54 (S2264-29), and "the three versions cannot be matched word for word" (S2264-29). Demotic's remaining
  characters included "ideographic and other symbols alongside the phonetic ones" (S2264-29).
- Behistun: one inscription, Old Persian 414 lines, Elamite 260, Babylonian 112 (S2264-30); Old Persian had "36
  phonetic characters and 8 logograms" against ~200 Elamite and ~600 Babylonian signs (S2264-5, S2264-31), or "34
  characters" in the Old Persian article's own count (S2264-31).
- Linear B: "around 87 syllabic signs and over 100 ideographic signs"; ideograms "have no phonetic value and are
  never used as word signs in writing a sentence" (S2264-19).
- Anatolian hieroglyphs: "some 500 signs, some with multiple values; a given sign may function as a logogram, a
  determinative or a syllabogram, or a combination thereof" (S2264-12); in some texts vowel signs "were used to
  fill up sign columns" (S2264-12).
- Hieratic and cursive: "some signs that are unique to hieratic", with diacritics to keep similar signs apart
  (S2264-24); a hieratic font "would require very large ligature tables" (S2264-24).
- Japanese: the same kanji has many readings — 生 has eight basic readings, twelve counting related verbs (S2264-32)
  and "how a character was meant to be read is sometimes ambiguous even to native speakers" (S2264-32); okurigana
  exist "to force a particular kanji to have a specific meaning and be read a certain way" (S2264-33); furigana are
  printed reading aids (S2264-34); man'yōgana used "970 kanji ... to represent the 90 morae of Japanese"
  (S2264-35); ateji are characters used for sound only (S2264-36); jukujikun are read as a whole word unrelated to
  the parts (S2264-37).
- Kanbun: reading-order marks (kaeriten), inflection dots (okototen), okurigana and furigana turn a Chinese text
  into a Japanese reading (S2264-38); the marks are not part of the text but determine its word order.
- Indus: over 400 signs (Mahadevan 419; Wells ~694); 113 occur once, 47 twice, and 67 signs cover 80% of usage;
  average inscription about five signs (S2264-39). Farmer, Sproat and Witzel argued non-linguistic status from
  "the extreme brevity of the inscriptions, the existence of too many rare signs ..., and the lack of the
  random-looking sign repetition that is typical of language" (S2264-39).
- Linear A: "over 300 signs including regional variants and ones which occur only once. Among these, a core group of
  90 occur with some frequency" (S2264-40); complex ligatures "usually behave as ideograms and most are hapax
  legomena" (S2264-40).
- Cypro-Minoan: "it is also unclear how many syllabograms are represented in the corpus. Modern estimates have
  ranged from 57 to 59 and up to 96" (S2264-41).
- Vinča: 59% of signs share the properties of pottery marks, 11.5% are ornamental, 29.5% "may represent some sort
  of symbolic (semasiographic) notation" (S2264-42).
- Dongba: "about a thousand glyphs, but this number is fluid as new glyphs are coined. Each glyph ... can have
  multiple meanings or serve various functions depending on its context"; as a mnemonic "only keywords are
  written; a single pictograph can be recited as different phrases or an entire sentence" (S2264-43).
- Proto-Sinaitic/acrophony: the Egyptian `pr` "house" sign "was adopted to write Semitic /b/, after the first
  consonant of baytu" (S2264-44); acrophony is the general principle by which a sign's name yields its sound
  (S2264-45). Ugaritic's 30 letter names are not directly attested, only abecedaries (S2264-46).
- Scribal abbreviation: thorn plus superscript e (þͤ) writes "the" — a mark that stands for omitted letters and is
  not itself sounded as written (S2264-47).
- Phaistos Disc: 45 stamped signs in 242 occurrences, plus 18 incised oblique strokes that are not signs, always
  under the last sign of a "word", with disputed meaning; one damaged sign might be a 46th (S2264-67).
- Byblos: 1,046 characters but "the number of 'signs', that is different characters, is given by Dunand as 114",
  reduced to "about 90" after damaged characters and style variants are set aside (S2264-68).
- Cretan hieroglyphs: 96 syllabograms (ten also logograms), 23 logograms, 9 fraction signs and two punctuation
  types; some sealstone symbols "were deemed as purely decorative and not included in the sign list" (S2264-69).
- Cypriot syllabary: 56 signs, and final consonants "are marked by a final, silent e" (S2264-70).
- A real corpus can contain pseudo-writing: Maya vessel texts "may range between fully viable and pseudoglyphic
  (which apparently served to give the impression of writing – and were apparently produced by illiterate
  artisans)" (S2264-20).
- Scripts also omit: the Classic Maya third-person absolutive is a zero morpheme, so `ch'ok` can be a noun, an
  adjective or a whole sentence "he is a child" (S2264-20); a focus-marker glyph marks where a circular text begins
  (S2264-20).

## Sources

Every row is a document actually read. Mirrors, reprints and search pages are excluded, and a link merely collected
appears in "Found, not read" instead. Wikipedia rows give the article title and the API extract used; the date is
2026-12-02 for all rows.

| id | source | what was read | quote or note |
| --- | --- | --- | --- |
| S2264-1 | *Determinative*, Wikipedia, <https://en.wikipedia.org/wiki/Determinative> | whole article | "They have no direct counterpart in spoken language"; "helped in reading but were not pronounced"; "cannot always be determined unambiguously" |
| S2264-2 | *Egyptian hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/Egyptian_hieroglyphs> | writing system, phonetic complements, logograms, determinatives, spelling, examples, decipherment | "the same sign can, according to context, be interpreted in diverse ways"; "These mute characters serve to clarify what the word is about"; "about 900 distinct signs" |
| S2264-3 | *Egyptian language*, Wikipedia, <https://en.wikipedia.org/wiki/Egyptian_language> | writing systems, morphology | "the number of signs used remained constant at about 700 for more than 2,000 years" |
| S2264-4 | *Transliteration of Ancient Egyptian*, Wikipedia, <https://en.wikipedia.org/wiki/Transliteration_of_Ancient_Egyptian> | whole article | 24 consonantal phonemes; "The vowel /ɛ/ is conventionally inserted between consonants" |
| S2264-5 | *Cuneiform*, Wikipedia, <https://en.wikipedia.org/wiki/Cuneiform> | whole article: history, sign inventories, transliteration, usage | "Many signs in the script were polyvalent"; "[ɡu] had fourteen different symbols"; "KI ... is not intended to be pronounced" |
| S2264-6 | *Sumerogram*, Wikipedia, <https://en.wikipedia.org/wiki/Sumerogram> | whole article; `Akkadogram` redirects here | "would not necessarily have been aware of the Sumerian language"; "Most signs have a number of possible Sumerian sound values" |
| S2264-7 | *Akkadogram*, Wikipedia | redirect to S2264-6 (no body of its own) | not counted separately |
| S2264-8 | *Hittite cuneiform*, Wikipedia, <https://en.wikipedia.org/wiki/Hittite_cuneiform> | script, syllabary, determiners | "HZL lists 375 cuneiform signs"; "Determiners are Sumerograms that are not pronounced"; "the pronunciation is simply /hattusa/" |
| S2264-9 | *Heterogram (linguistics)*, Wikipedia, <https://en.wikipedia.org/wiki/Heterogram_(linguistics)> | whole article | `e.g.`, `i.e.`, `viz.` "are sometimes read respectively as 'for example', 'that is', and 'namely'" |
| S2264-10 | Orly Goldwasser & Colette Grinevald, "What are 'Determinatives' good for?", in *Lexical Semantics in Ancient Egyptian* (LingAeg StudMon 9, 2012), pp. 17–53, <https://spw.uni-goettingen.de/projects/maya/units/grinevald12.pdf> | whole paper | "with about the same density, for any portion of the text"; "determinatives were not indispensable"; "some words never take a determinative" |
| S2264-11 | *Elamite language*, Wikipedia, <https://en.wikipedia.org/wiki/Elamite_language> | script sections | "largely a syllabary of some 130 glyphs at any one time"; Proto-Elamite "more than 1,000 signs" |
| S2264-12 | *Anatolian hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/Anatolian_hieroglyphs> | whole article | "some 500 signs, some with multiple values; a given sign may function as a logogram, a determinative or a syllabogram" |
| S2264-13 | *Sumerian language*, Wikipedia, <https://en.wikipedia.org/wiki/Sumerian_language> | writing system, transliteration, orthography, stages | "a cuneiform sign can be read either as one of several possible logograms ... or as a determinative"; "diri-spellings" |
| S2264-14 | ORACC Sign List, sign AN, <https://oracc.museum.upenn.edu/osl/signlist/l0065/o0000099/index.html> | whole sign page: values, homophones, list numbers, compounds, lexical frequencies | 38 values listed; 13 sign-list numbers; `an[sky]` 6003×, `diŋir` 3246×, `me` 1×; "172 compounds" |
| S2264-15 | *Chinese character classification*, Wikipedia, <https://en.wikipedia.org/wiki/Chinese_character_classification> | whole article | "The remaining 58% are phono-semantic compounds"; "semantic component, also called a determinative or signific"; pure signs 18% |
| S2264-16 | *Radical (Chinese characters)*, Wikipedia, <https://en.wikipedia.org/wiki/Radical_(Chinese_characters)> | whole article | "radicals are primarily used as lexicographic tools"; "no universal agreement about either the exact number of radicals" |
| S2264-17 | *List of Egyptian hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/List_of_Egyptian_hieroglyphs> | introduction, subsets, references | "763 signs in 26 categories"; Unicode block "includes 1071 signs" |
| S2264-18 | *Kangxi radicals*, Wikipedia, <https://en.wikipedia.org/wiki/Kangxi_radicals> | whole article | 47,035 characters; median 64 per radical; max 1,902, min 5; ten radicals = 23% |
| S2264-19 | *Linear B*, Wikipedia, <https://en.wikipedia.org/wiki/Linear_B> | script, syllabic signs, spelling, ideograms | "around 87 syllabic signs and over 100 ideographic signs"; "empty", "null", "dead", "dummy" vowels |
| S2264-20 | Harri Kettunen & Christophe Helmke, *Introduction to Maya Hieroglyphs*, 20th ed. (Wayeb, 2025), <https://www.wayeb.org/wp-content/uploads/2025/11/Kettunen_Helmke_2025_WH_English_20th_ed.pdf> | chs. 4–12, glossary, verb appendix | "Semantic determinatives, however, are without phonetic value"; "more than one thousand different signs"; "no more than 500 signs" |
| S2264-21 | David F. Mora-Marín, "Full Phonetic Complementation, Semantic Classifiers, and Semantic Determinatives in Ancient Mayan Hieroglyphic Writing", *Ancient Mesoamerica* 19 (2008), 195–213, <https://davidmm.web.unc.edu/wp-content/uploads/sites/400/2010/08/fullphonetic.pdf> | whole paper | "only 19 determinatives were in common use"; "Neither of the component signs ... is read aloud by itself" |
| S2264-22 | Rogelio Valencia Rivera, "The Use of Semantic Determinatives in Nahuatl Writing", *Estudios de Cultura Náhuatl* 61 (2021), 13–48, <https://nahuatl.historicas.unam.mx/index.php/ecn/article/view/78045> | whole article (PDF 69059/229405) | "they are not pronounced, and their inclusion is optional"; "almost non-existent in the Maya writing system" |
| S2264-23 | *Maya script*, Wikipedia, <https://en.wikipedia.org/wiki/Maya_script> | structure, echo vowels, emblem glyphs, decipherment | "the same glyph could often be used for both"; "six different glyphs used to write ... u-" |
| S2264-24 | *Hieratic*, Wikipedia, <https://en.wikipedia.org/wiki/Hieratic> | whole article | "some signs that are unique to hieratic"; "very large ligature tables" |
| S2264-25 | *Cursive hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/Cursive_hieroglyphs> | whole article | a book hand between hieroglyphs and hieratic, with fewer ligatures |
| S2264-26 | *Shuowen Jiezi*, Wikipedia, <https://en.wikipedia.org/wiki/Shuowen_Jiezi> | background, structure, sections | 9,353 entries; 540 sections; "34 ... have no characters under them, while 159 have only one" |
| S2264-27 | *Simplified Chinese characters*, Wikipedia, <https://en.wikipedia.org/wiki/Simplified_Chinese_characters> | history, variant lists | "a substantial reduction in the total number of characters through the merger of formerly distinct forms" |
| S2264-28 | *Variant Chinese character*, Wikipedia, <https://en.wikipedia.org/wiki/Variant_Chinese_character> | whole article | "Variants of a given character are allographs of one another" |
| S2264-29 | *Rosetta Stone*, Wikipedia, <https://en.wikipedia.org/wiki/Rosetta_Stone> | text, registers, demotic and hieroglyphic sections | 14 hieroglyphic lines, 32 demotic, 54 Greek; "cannot be matched word for word" |
| S2264-30 | *Behistun Inscription*, Wikipedia, <https://en.wikipedia.org/wiki/Behistun_Inscription> | whole article | "414 lines ... 260 lines ... 112 lines" |
| S2264-31 | *Old Persian cuneiform*, Wikipedia, <https://en.wikipedia.org/wiki/Old_Persian_cuneiform> | history, decipherment, inventory | "34 characters" against ~200 Elamite and ~600 Babylonian |
| S2264-32 | *Kanji*, Wikipedia, <https://en.wikipedia.org/wiki/Kanji> | total number, readings, usage | 生 "totaling eight basic readings"; "sometimes ambiguous even to native speakers" |
| S2264-33 | *Okurigana*, Wikipedia, <https://en.wikipedia.org/wiki/Okurigana> | whole article | "to force a particular kanji to have a specific meaning and be read a certain way" |
| S2264-34 | *Furigana*, Wikipedia, <https://en.wikipedia.org/wiki/Furigana> | whole article | "a Japanese reading aid"; ruby text placed beside characters |
| S2264-35 | *Man'yōgana*, Wikipedia, <https://en.wikipedia.org/wiki/Man%27y%C5%8Dgana> | whole article | "970 kanji were in use to represent the 90 morae of Japanese" |
| S2264-36 | *Ateji*, Wikipedia, <https://en.wikipedia.org/wiki/Ateji> | whole article | characters "used to phonetically represent native or borrowed words with less regard to the underlying meaning" |
| S2264-37 | *Japanese writing system*, Wikipedia, <https://en.wikipedia.org/wiki/Japanese_writing_system> | use of scripts, additional mechanisms | jukujikun: "pronunciation of the word is entirely unrelated to the usual pronunciations of the constituent kanji" |
| S2264-38 | *Kanbun*, Wikipedia, <https://en.wikipedia.org/wiki/Kanbun> | reading marks, worked example | kaeriten "indicating their Japanese ordering is to be read in reverse"; the five-mark example sentence |
| S2264-39 | *Indus script*, Wikipedia, <https://en.wikipedia.org/wiki/Indus_script> | signs, counts, decipherment, non-linguistic hypothesis | 419 vs ~694 signs; 113 hapax; "67 signs account for 80 percent of usage"; Farmer et al.'s three arguments |
| S2264-40 | *Linear A*, Wikipedia, <https://en.wikipedia.org/wiki/Linear_A> | signs, categories, fractions | "over 300 signs"; "a core group of 90 occur with some frequency" |
| S2264-41 | *Cypro-Minoan syllabary*, Wikipedia, <https://en.wikipedia.org/wiki/Cypro-Minoan_syllabary> | corpus, sign counts | "estimates have ranged from 57 to 59 and up to 96" |
| S2264-42 | *Vinča symbols*, Wikipedia, <https://en.wikipedia.org/wiki/Vin%C4%8Da_symbols> | corpus, interpretations | 59% pottery-mark-like, 11.5% ornamental, 29.5% possibly semasiographic |
| S2264-43 | *Dongba symbols*, Wikipedia, <https://en.wikipedia.org/wiki/Dongba_symbols> | whole article | "only keywords are written; a single pictograph can be recited as different phrases or an entire sentence" |
| S2264-44 | *Proto-Sinaitic script*, Wikipedia, <https://en.wikipedia.org/wiki/Proto-Sinaitic_script> | whole article | `pr` "house" "was adopted to write Semitic /b/, after the first consonant of baytu" |
| S2264-45 | *Acrophony*, Wikipedia, <https://en.wikipedia.org/wiki/Acrophony> | whole article | letter names begin with the letter's own sound; Proto-Sinaitic as paradigm |
| S2264-46 | *Ugaritic alphabet*, Wikipedia, <https://en.wikipedia.org/wiki/Ugaritic_alphabet> | whole article | 30 letters; "no direct evidence for Ugaritic letter names has been found" |
| S2264-47 | *Scribal abbreviation*, Wikipedia, <https://en.wikipedia.org/wiki/Scribal_abbreviation> | history, forms | þ with superscript e writes "the"; marks stand for omitted letters |
| S2264-48 | *Writing system*, Wikipedia, <https://en.wikipedia.org/wiki/Writing_system> | classification, history | "Alphabets typically use fewer than 100 distinct symbols, while syllabaries and logographies may use hundreds or thousands" |
| S2264-49 | *Logogram*, Wikipedia, <https://en.wikipedia.org/wiki/Logogram> | types, semantic/phonetic dimensions, Chinese | "the vast majority of glyphs are used for their sound values"; Maya "lacking ideographic components" |
| S2264-50 | *Ideogram*, Wikipedia, <https://en.wikipedia.org/wiki/Ideogram> | whole article | "There may not always be a single way to read a given ideograph"; dingir example |
| S2264-51 | *Syllabary*, Wikipedia, <https://en.wikipedia.org/wiki/Syllabary> | whole article | silent vowels, echo vowels, dummy vowels; Yi 756 symbols |
| S2264-52 | *Gardiner's sign list*, Wikipedia, <https://en.wikipedia.org/wiki/Gardiner%27s_sign_list> | whole article, category counts | category counts (A 56, D 63, M 44, N 42, O 51 …); "Gardiner does not cross-index signs" |
| S2264-53 | ORACC, *ATF primer* and *Advanced conventions*, <http://oracc.museum.upenn.edu/doc/help/editinginatf/primer/index.html> | whole pages | "Determinatives are given in curly brackets. Phonetic complements and glosses are marked with a +" |
| S2264-54 | ORACC Sign List, *Abbreviations*, <https://oracc.museum.upenn.edu/osl/signlist/Abbreviations/index.html> | whole page | the 13 sign lists and their numbering conventions (MZL, HZL, LAK, REC, …) |
| S2264-55 | E. A. Wallis Budge's *Egyptian Hieroglyphic Dictionary* as described in S2264-17 | reference row only; dictionary not read | noted as a 25-category, 1,000+ sign inventory; not used as a body |
| S2264-56 | *1911 Encyclopædia Britannica*, "Ideograph", Wikisource, <https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Ideograph> | whole entry | "a symbol or character painted, written or inscribed, representing ideas and not sounds" |
| S2264-57 | *Classifier (linguistics)*, Wikipedia, <https://en.wikipedia.org/wiki/Classifier_(linguistics)> | whole article | classifiers are pronounced words; "languages with classifiers may have hundreds of classifiers" |
| S2264-58 | *Grapheme*, Wikipedia, <https://en.wikipedia.org/wiki/Grapheme> | whole article | grapheme vs glyph; referential and analogical concepts |
| S2264-59 | *Allograph*, Wikipedia, <https://en.wikipedia.org/wiki/Allograph> | whole article | "a grapheme variant can acquire a separate meaning in a specialized writing system" |
| S2264-60 | *Ligature (writing)*, Wikipedia, <https://en.wikipedia.org/wiki/Ligature_(writing)> | whole article | ligatures "gradually evolve from ligatures into separately recognizable characters" |
| S2264-61 | *Rebus*, Wikipedia, <https://en.wikipedia.org/wiki/Rebus> | whole article | picture-for-sound principle in heraldry and modern puzzles |
| S2264-62 | *Heterogram* is S2264-9; *Akkadogram* is S2264-7 | — | counted once |
| S2264-63 | *Writings* (Wikipedia "Writing"), <https://en.wikipedia.org/wiki/Writing> | classification of writing systems | logograms "have internal structures, with components potentially representing both phonographic and ideographic ... aspects" |
| S2264-64 | *Akkadian language*, Wikipedia, <https://en.wikipedia.org/wiki/Akkadian_language> | writing section | "many signs do not have a well defined phonetic value"; -ša- written ŠA or NĪĜ "in the same text" |
| S2264-65 | *Proto-Elamite*, Wikipedia, <https://en.wikipedia.org/wiki/Proto-Elamite> | history, sites | script "has not yet been completely deciphered"; >1,000 signs from S2264-11 |
| S2264-66 | *Isthmian script*, Wikipedia, <https://en.wikipedia.org/wiki/Isthmian_script> | whole article | disputed status; claimed logosyllabic structure with morpheme and syllable signs |
| S2264-67 | *Phaistos Disc*, Wikipedia, <https://en.wikipedia.org/wiki/Phaistos_Disc> | signs, words, paragraphs, transcriptions | "45 distinct signs ... occurring a total of 242 times"; oblique strokes "always attached to the last sign of a \"word\"" |
| S2264-68 | *Byblos syllabary*, Wikipedia, <https://en.wikipedia.org/wiki/Byblos_syllabary> | whole article | "the number of 'signs' ... is given by Dunand as 114"; "Garbini estimates ... about 90" |
| S2264-69 | *Cretan hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/Cretan_hieroglyphs> | corpus, signs, decipherment | "96 syllabograms ... ten of which double as logograms"; "deemed as purely decorative" |
| S2264-70 | *Cypriot syllabary*, Wikipedia, <https://en.wikipedia.org/wiki/Cypriot_syllabary> | whole article | 56 signs; "a final, silent e" marks final consonants |
| S2264-71 | *Urartian language*, Wikipedia, <https://en.wikipedia.org/wiki/Urartian_language> | cuneiform section | "each sign only expresses a single syllabic value (with 18 exceptions)" |
| S2264-72 | *Hurrian language*, Wikipedia, <https://en.wikipedia.org/wiki/Hurrian_language> | writing system | Mitanni-letter vowel `o`; plene spelling RI-I / RI-E |
| S2264-73 | *Maya numerals*, Wikipedia, <https://en.wikipedia.org/wiki/Maya_numerals> | whole article | shell/dot/bar; "face number glyphs were rarely used" |
| S2264-74 | *Egyptian numerals*, Wikipedia, <https://en.wikipedia.org/wiki/Egyptian_numerals> | whole article | multiples written by repeating a sign; no positional notation |
| S2264-75 | *Chinese dictionary*, Wikipedia, <https://en.wikipedia.org/wiki/Chinese_dictionary> | lexicographic systems | three ordering systems; "Chart of Characters that Are Difficult to Look up" |
| S2264-76 | *Decipherment of Egyptian hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/Decipherment_of_Egyptian_hieroglyphs> | whole article | "Champollion was also unaware that signs could spell two or three consonants"; ~860 signs counted |
| S2264-77 | *Linear Elamite*, Wikipedia, <https://en.wikipedia.org/wiki/Linear_Elamite> | whole article | "oldest known purely phonographic writing system" (disputed); 51 texts |
| S2264-78 | *Olmec hieroglyphs*, Wikipedia, <https://en.wikipedia.org/wiki/Olmec_hieroglyphs> | whole article | Cascajal block: 62 characters, 28 unique, "no strong evidence of overall organization" |
| S2264-79 | *Silent letter*, Wikipedia, <https://en.wikipedia.org/wiki/Silent_letter> | whole article | "a letter that, in a particular word, does not correspond to any sound"; inert vs empty letters |

## Information

Each item is one checkable fact from one passage, at most about 25 words. Items that only restate an earlier row are
omitted. "Arithmetic" marks a count re-checked by hand from a list the source prints.

| id | item | source | why it matters |
| --- | --- | --- | --- |
| F2264-1 | A determinative "has no direct counterpart in spoken language" and may descend from a real-word glyph. | S2264-1 | A written sign with no spoken counterpart is a legitimate class, not an error. |
| F2264-2 | Egyptian determinatives "helped in reading but were not pronounced". | S2264-1 | The mute status of a functional sign is stated outright, not inferred. |
| F2264-3 | "Nearly every word – nouns, verbs, and adjectives – features a determinative". | S2264-1 | If a script does this, most words carry a sign that is not said. |
| F2264-4 | Determinatives served "as much as word dividers as for semantic disambiguation". | S2264-1 | A mute sign can encode boundaries rather than meaning. |
| F2264-5 | English analogy: "retort [chemistry]" and "retort [rhetoric]" would need an unread indicator. | S2264-2 | The source itself offers a same-spelling/different-meaning model. |
| F2264-6 | The seat sign reads st, ws or ḥtm according to its complements and determinative. | S2264-2 | One shape's value is fixed by neighbouring signs, not by the shape. |
| F2264-7 | `nfr` written `nfr+f+r` "is still read ... merely nfr". | S2264-2 | Written signs can exceed spoken segments by redundancy. |
| F2264-8 | `bnr` may be written `bnrj`, "the j not being pronounced but retained". | S2264-2 | A sign can be written for etymology and never sounded. |
| F2264-9 | A mute vertical stroke marks a hieroglyph as a logogram. | S2264-2 | Mute diacritics can label a sign's function. |
| F2264-10 | "Certain hieroglyphs appear particularly common only at the end of words", distinguishing words. | S2264-2 | Word division can be carried by a sign class, not by spacing. |
| F2264-11 | 24 uniliterals exist; the Egyptians "never simplified their complex writing into a true alphabet". | S2264-2 | A small phonetic core can coexist with a large sign inventory. |
| F2264-12 | Spelling admits "Substitutions of one grapheme for another" so a mistake cannot be told from a variant. | S2264-2 | Exact sign identity is not guaranteed by the source script. |
| F2264-13 | About 800 signs in the classical periods; >5,000 in the Greco-Roman period. | S2264-2 | Inventory size is period-dependent by a factor of six. |
| F2264-14 | The sign count "remained constant at about 700 for more than 2,000 years". | S2264-3 | A long stable inventory is documented. |
| F2264-15 | Middle Kingdom Egyptian used "about 900 distinct signs". | S2264-2 | Another period-specific count, differing from ~700 and ~800. |
| F2264-16 | Gardiner's list: 763 signs in 26 categories; the Unicode block: 1,071 signs. | S2264-17, S2264-52 | Catalogue and encoding counts differ for the same script. |
| F2264-17 | Classifier density in one long text is near-constant across its parts. | S2264-10 | Mute signs can be statistically regular, not random. |
| F2264-18 | Classifier order is fixed: meronymic before taxonomic. | S2264-10 | Sequences of mute signs follow grammar of their own. |
| F2264-19 | Some words take three or more classifiers for one lexeme. | S2264-10 | One spoken word can carry several unspoken signs. |
| F2264-20 | Some words never take a determinative, and space pressure can remove one. | S2264-10 | Presence of the functional sign is optional and stylistic. |
| F2264-21 | A "phonetic classifier" reproduces the word's sound structure and carries no meaning. | S2264-10 | A mute sign may be selected by sound rather than sense. |
| F2264-22 | A classifier can mark a first-person speaker who has no phonetic representation. | S2264-10 | Mute signs can encode grammar absent from the sounds. |
| F2264-23 | A sign string can be read as logogram, syllable, Sumerogram or determinative by context. | S2264-5 | Role, not shape, determines whether a sign is spoken. |
| F2264-24 | DINGIR+A can be read "ana", "ila", "il-a", "an-a", "DINGIR-a" or "Da". | S2264-5 | A two-sign string has at least six documented readings. |
| F2264-25 | Akkadian kept the Sumerian "sheep" sign but pronounced it immerum, not udu. | S2264-5 | A sign's sound may belong to a different language than its shape. |
| F2264-26 | Readers of Sumerograms "would not necessarily have been aware of the Sumerian language". | S2264-6 | Signs can be read as words without knowledge of their source language. |
| F2264-27 | The silent determinative KI specifies "place name" and is not pronounced. | S2264-5 | A mute sign can be a category marker at word end. |
| F2264-28 | In Hittite, "the pronunciation is simply /hattusa/" for URUḪa-at-tu-ša. | S2264-8 | The mute determiner contributes nothing to the spoken form. |
| F2264-29 | Whether a sign is a mute determinative or a spoken Sumerogram "cannot always be determined unambiguously". | S2264-1 | The mute/spoken boundary is itself uncertain in the sources. |
| F2264-30 | One sign (AN) has 38 listed values and 13 sign-list numbers (arithmetic on the page's lists). | S2264-14 | Polyvalence is an inventory property, not an edge case. |
| F2264-31 | Within AN's values, frequencies run from 6,003× (`an[sky]`) to 1× (`me`, `aŋ`). | S2264-14 | One sign's values can differ in frequency by three orders of magnitude. |
| F2264-32 | The same sign appears in 172 compounds. | S2264-14 | A single sign's combinatory load can be large. |
| F2264-33 | Cuneiform signs fell "from some 1,500 signs to some 600 signs" by about 2400 BC. | S2264-5 | Inventory reduction accompanied phonetic use. |
| F2264-34 | The syllable [gu] had fourteen different written symbols. | S2264-5 | Many signs can map to one sound (homophony). |
| F2264-35 | It is "not always clear if a ligature should be considered a single sign or two". | S2264-5 | Sign segmentation, and so sign count, is partly editorial. |
| F2264-36 | Diri compounds read as a word unrelated to their parts (IGI.A = imhur "foam"). | S2264-5, S2264-13 | A sign sequence can have a reading not derivable from its signs. |
| F2264-37 | Emesal was spelled syllabically because logograms "would have been read in Emegir by default". | S2264-13 | Sign choice can encode register rather than sound. |
| F2264-38 | Some late texts "may not even have been meant to be read in Sumerian". | S2264-13 | A written text need not be a record of one spoken language. |
| F2264-39 | Standard Akkadian transliteration lets `e.g.`/`i.e.`/`viz.` stand for English phrases. | S2264-9 | Heterograms are ordinary in alphabetic scripts too. |
| F2264-40 | Of about 600 Akkadian signs, only 19 determinatives were in common use. | S2264-21 | The mute subset can be a small, closed list. |
| F2264-41 | Old Babylonian used about 150 signs of the larger inventory. | S2264-21 | Working inventories are much smaller than catalogues. |
| F2264-42 | Luwian had ~500 signs, 200–300 in use, and nearly every logogram could classify. | S2264-21 | A small inventory can support a full classifier function. |
| F2264-43 | MesZL lists 907 signs; HZL 375 for Hittite; Elamite ~130 at one time. | S2264-5, S2264-8, S2264-11 | Documented counts differ by script and by list. |
| F2264-44 | A Chinese semantic component is "also called a determinative or signific". | S2264-15 | The same mechanism is named differently across fields. |
| F2264-45 | Of 3,500 frequent characters, 5% are pure semantographs, 18% pure signs, 58% phono-semantic. | S2264-15 | Functional sign classes have published proportions. |
| F2264-46 | "Pure signs" decide no sound; their form only distinguishes one character from another. | S2264-15 | A sign class exists whose job is neither sound nor meaning. |
| F2264-47 | A radical is a dictionary section header, and modern radicals are "increasingly disconnected from semantics". | S2264-16 | The lookup layer is not a reading layer. |
| F2264-48 | Radicals "sometimes play a phonetic role instead of a semantic one". | S2264-16 | One component's function is not fixed across characters. |
| F2264-49 | There is no agreed radical count; Shuowen's 540 sections include 34 with no characters. | S2264-16, S2264-26 | The classification layer has arbitrary entries. |
| F2264-50 | Kangxi's 214 radicals index 47,035 characters, median 64 each, range 5–1,902. | S2264-18 | A closed sign list can have extremely skewed membership. |
| F2264-51 | Simplification merged formerly distinct characters and obsoleted 1,027 variants by 1993. | S2264-27 | Counts of distinct signs can be changed by policy. |
| F2264-52 | Variant character forms are "allographs of one another". | S2264-28 | Same sign, different shape is a normal relation. |
| F2264-53 | The Rosetta registers are 14 (hieroglyphic), 32 (demotic), 54 (Greek) lines. | S2264-29 | The same decree has very different written lengths by script. |
| F2264-54 | The three Rosetta versions "cannot be matched word for word". | S2264-29 | A parallel text is not a word-aligned key. |
| F2264-55 | Behistun: 414 Old Persian lines, 260 Elamite, 112 Babylonian. | S2264-30 | Written length varies by script for one message. |
| F2264-56 | Old Persian had 34 (or 36 + 8) characters against ~200 Elamite and ~600 Babylonian. | S2264-31, S2264-5 | A deliberate design can cut an inventory by an order of magnitude. |
| F2264-57 | Maya: >1,000 signs known, ≤500 in use at one time, ~200 syllabic signs, ~60% homophonic. | S2264-20 | Total and working inventories differ, as does sign-to-sound mapping. |
| F2264-58 | Maya has "some 80 phonetic syllables" but "about 200 graphemic syllables". | S2264-20 | Written syllable units outnumber spoken ones. |
| F2264-59 | `pakal` is written `pa-ka-la`, three graphemic syllables for two pronounced ones. | S2264-20 | A worked example of written length exceeding spoken length. |
| F2264-60 | The active transitive suffix is written with `wa` "regardless of the vowel of the verbal root". | S2264-20 | A written vowel can be conventional rather than phonetic. |
| F2264-61 | A diacritic of two dots doubles the adjacent syllabogram (`2ka`, `2le`). | S2264-20 | An unread mark can change a neighbour's value. |
| F2264-62 | The day-sign cartouche, long cited as a semantic determinative, is now read `k’in`. | S2264-20 | Even textbook mute signs can be re-read as spoken. |
| F2264-63 | The Tonina gopher caption omits the RAT sign in a parallel spelling; it "was not pronounced". | S2264-21 | Omission in a variant spelling is evidence of muteness. |
| F2264-64 | A sign that takes a phonetic complement "was actually read". | S2264-22 | Complementation is the positive test for pronunciation. |
| F2264-65 | In T128[501] neither component "is read aloud by itself"; together they read 'to drink'. | S2264-21 | Two mute signs can jointly yield one spoken word. |
| F2264-66 | Nahuatl's male-head sign is a mute determinative and also the spoken logogram `tlaka`. | S2264-22 | One sign has both spoken and unspoken uses in one corpus. |
| F2264-67 | Spanish glosses never gloss the male-head sign, only the phonetic signs. | S2264-22 | A parallel gloss tradition can reveal which signs were read. |
| F2264-68 | Maya IX is a classifier that "had to be uttered" for a woman's name, and a substantive when complemented. | S2264-22 | "Read" and "not read" is not a binary property of a sign. |
| F2264-69 | Valencia Rivera argues semantic determinatives are "almost non-existent" in Maya. | S2264-22 | Specialists disagree on whether a script has the category at all. |
| F2264-70 | Six different glyphs write the common pronoun `u-`. | S2264-23 | Homophony can be pervasive in a core vocabulary item. |
| F2264-71 | A single glyph can be both a morpheme and a syllable. | S2264-23 | A one-value-per-sign model cannot describe the system. |
| F2264-72 | Hieratic has signs "unique to hieratic" and diacritics to keep similar signs apart. | S2264-24 | Script form changes the inventory. |
| F2264-73 | A hieratic font would need "very large ligature tables". | S2264-24 | Cursive merging is systematic, not sporadic. |
| F2264-74 | Indus: 419 or ~694 signs depending on whether variants are split; 113 occur once. | S2264-39 | Inventory estimates can differ by 60% on the same corpus. |
| F2264-75 | Indus: 67 signs cover 80% of usage; average inscription about five signs. | S2264-39 | A large inventory can be dominated by a small core. |
| F2264-76 | The Indus non-linguistic case rests on brevity, many rare signs, and no random-looking repetition. | S2264-39 | Published criteria exist for "not a language" arguments. |
| F2264-77 | Linear A: >300 signs, of which "a core group of 90 occur with some frequency". | S2264-40 | A working core can be a third of the catalogue. |
| F2264-78 | Linear A complex signs "usually behave as ideograms and most are hapax legomena". | S2264-40 | Composite signs can be one-offs rather than productive units. |
| F2264-79 | Cypro-Minoan syllabogram estimates "ranged from 57 to 59 and up to 96". | S2264-41 | An undeciphered script's sign count can be uncertain by ~70%. |
| F2264-80 | In one Vinča analysis 59% of signs behave like pottery marks, 29.5% possibly semasiographic. | S2264-42 | Most of a "sign" inventory may not be text at all. |
| F2264-81 | Dongba has about a thousand glyphs, "fluid as new glyphs are coined". | S2264-43 | An inventory can be open-ended and author-specific. |
| F2264-82 | Dongba writes "only keywords"; one pictograph can be recited as a whole sentence. | S2264-43 | Written sign count can be far below spoken word count. |
| F2264-83 | The Egyptian `pr` "house" sign was reused for Semitic /b/ from baytu. | S2264-44 | A sign's value can be reassigned by its name's first sound. |
| F2264-84 | Ugaritic has 30 letters but no directly attested letter names, only abecedaries. | S2264-46 | The name-to-sound link can be inferred rather than transmitted. |
| F2264-85 | Thorn with superscript e (þͤ) writes "the" in Middle English. | S2264-47 | Abbreviation marks stand for unsounded letters. |
| F2264-86 | Alphabets use <100 symbols; syllabaries and logographies "hundreds or thousands". | S2264-48 | Inventory size is a coarse but published discriminator. |
| F2264-87 | In Akkadian cuneiform "the vast majority of glyphs are used for their sound values". | S2264-49 | A logographic script can be mostly phonetic in practice. |
| F2264-88 | Maya used "logograms with phonetic complements like the Egyptian, while lacking ideographic components". | S2264-49 | The same mechanism recurs without the semantic layer. |
| F2264-89 | Linear B: ~87 syllabic signs, >100 ideograms, ideograms never used as word signs. | S2264-19 | A script can keep two sign classes functionally apart. |
| F2264-90 | Linear B "empty/dead/dummy" vowels represent no sound but are chosen by rule. | S2264-19 | An unpronounced vowel can still be predictable. |
| F2264-91 | Luwian signs may be "a logogram, a determinative or a syllabogram, or a combination". | S2264-12 | One inventory can serve three functions. |
| F2264-92 | Luwian filler vowels "were used to fill up sign columns". | S2264-12 | Some written signs exist for layout. |
| F2264-93 | Kanji 生 has eight basic readings (twelve with related verbs). | S2264-32 | Polyvalence can be extreme in a living script. |
| F2264-94 | Okurigana exist partly "to force a particular kanji ... to be read a certain way". | S2264-33 | A whole sign class exists to select a neighbour's reading. |
| F2264-95 | Man'yōgana used "970 kanji ... to represent the 90 morae". | S2264-35 | Signs per sound can exceed ten to one. |
| F2264-96 | Kanbun reading marks reorder a Chinese sentence into Japanese order. | S2264-38 | Marks that are not text can determine word order. |
| F2264-97 | The five kaeriten in one Han Feizi line are not pronounced. | S2264-38 | Worked example of unread signs inside a text. |
| F2264-98 | "There may not always be a single way to read a given ideograph." | S2264-50 | The sources accept multiple readings as normal. |
| F2264-99 | An indeterminate "grapheme variant can acquire a separate meaning in a specialized writing system". | S2264-59 | Whether two shapes are one sign depends on the system. |
| F2264-100 | Ligatures "gradually evolve ... into separately recognizable characters". | S2264-60 | Sign boundaries can change over time. |
| F2264-101 | Shuowen has 9,353 entries with 1,163 variants, and 540 section headers. | S2264-26 | A classification layer can be larger than needed. |
| F2264-102 | Kangxi's largest radical (艸) holds 1,902 characters; the smallest (艮) holds 5. | S2264-18 | Radical membership is not a semantic measure. |
| F2264-103 | 1911 Britannica defines an ideograph as representing ideas, not sounds. | S2264-56 | The old definition is exactly the assumption that blocked decipherment. |
| F2264-104 | Medieval decipherment attempts failed on the "fundamental assumption that hieroglyphs recorded ideas and not the sounds". | S2264-2 | A wrong theory of sign function can stop reading for centuries. |
| F2264-105 | Champollion: the system is "figurative, symbolic, and phonetic all at once ... in the same word". | S2264-2 | The mixed-function description is the accepted one. |
| F2264-106 | Demotic decipherment assumed an alphabet, found 29 letters, and left the rest unexplained. | S2264-29 | Åkerblad's partial alphabet failed on the non-alphabetic part. |
| F2264-107 | One Kadmos-era count of Old Persian gives "36 phonetic characters and 8 logograms"; another gives 34. | S2264-5, S2264-31 | Even a small script's count is reported differently. |
| F2264-108 | Cuneiform Unicode has 922 assigned characters in the main block. | S2264-5 | Encoding counts are not sign counts. |
| F2264-109 | Scribal shorthand inventories grew from ~4,000 to ~13,000 symbols. | S2264-47 | A learned inventory can be huge and still practical. |
| F2264-110 | Vinča DatDas catalogues 5,421 signs from 1,178 multi-sign inscriptions. | S2264-42 | Corpus size and sign count are separate quantities. |
| F2264-111 | The Phaistos Disc has 45 distinct signs in 242 occurrences, plus 18 incised oblique strokes. | S2264-67 | A small inventory can carry a separate class of non-sign marks. |
| F2264-112 | The oblique strokes always sit under the last sign of a "word", and "their meaning is a matter of discussion". | S2264-67 | Positional restriction is observable even when function is unknown. |
| F2264-113 | One damaged Phaistos sign could be one of four known signs or "a 46th distinct sign". | S2264-67 | Inventory size can be uncertain by one at a single damaged position. |
| F2264-114 | Byblos has 1,046 characters but 114 "signs" by Dunand's list, reduced to "about 90" by Garbini. | S2264-68 | Damaged marks and style variants inflate sign lists. |
| F2264-115 | Byblos plausibility was checked by multiplying 22–28 consonants by 3–6 vowels to get 66–168 signs. | S2264-68 | Phonology gives an order-of-magnitude inventory check (left unevaluated here). |
| F2264-116 | Cretan hieroglyphs have 96 syllabograms, ten doubling as logograms, plus 23 logograms, 9 fractions, 2 punctuation types. | S2264-69 | Inventories are partitioned by function, not just counted. |
| F2264-117 | Some Cretan sealstone symbols "were deemed as purely decorative and not included in the sign list". | S2264-69 | Which marks count as signs is an editorial decision. |
| F2264-118 | Cypriot syllabary marks final consonants with "a final, silent e". | S2264-70 | A written vowel may be a purely orthographic device. |
| F2264-119 | Maya vessel texts "may range between fully viable and pseudoglyphic", the latter "apparently produced by illiterate artisans". | S2264-20 | Real corpora contain passages that imitate writing without being it. |
| F2264-120 | A "focus marker glyph" marks where a text begins when beginning and end meet on a circular vessel. | S2264-20 | One sign can be a pure text-structure marker. |
| F2264-121 | Maya has "approximately one hundred known verbs" and almost all are third person. | S2264-20 | A deciphered corpus can have a narrow grammatical profile. |
| F2264-122 | The third-person absolutive is a zero morpheme, so `ch'ok` can be noun, adjective, or "he is a child". | S2264-20 | One written word can carry more spoken material than it shows. |
| F2264-123 | `ajaw` has five listed spellings (AJAW, a-AJAW, AJAW-wa, a-AJAW-wa, a-ja-wa) and "dozens of possible combinations". | S2264-20 | A single word has many legal sign sequences. |
| F2264-124 | In Urartian "each sign only expresses a single syllabic value (with 18 exceptions)". | S2264-71 | Near one-to-one sign-sound systems exist and are documented. |
| F2264-125 | Urartian writes final /s/ with the sign `se`, "read here simply /s/". | S2264-71 | A sign's written vowel can be ignored in reading. |
| F2264-126 | The Mitanni Hurrian letter adds a vowel `o` to the cuneiform syllabary, unique in cuneiform. | S2264-72 | A script can be extended for one language's phonology. |
| F2264-127 | Hurrian plene spelling writes RI-I for `ri` and RI-E for `re`; length marking is uncertain. | S2264-72 | Extra vowel signs can disambiguate, not lengthen. |
| F2264-128 | Maya numerals use three signs (shell, dot, bar); face glyphs for numbers were "rarely used". | S2264-73 | A subsystem can use a tiny inventory with rare allographs. |
| F2264-129 | Egyptian numerals repeat a sign for multiples and have no positional notation. | S2264-74 | Number writing can use repetition instead of place value. |
| F2264-130 | Chinese dictionaries need a "Chart of Characters that Are Difficult to Look up". | S2264-75 | A classification layer can have documented residual cases. |
| F2264-131 | Champollion "was also unaware that signs could spell two or three consonants", so he read every phonetic sign as one sound. | S2264-76 | A one-sign-one-sound assumption is historically documented as a mistake. |
| F2264-132 | That error forced him to postulate "a great many homophones"; Lepsius's biliterals and triliterals corrected it. | S2264-76 | Wrong sign models manufacture spurious homophony. |
| F2264-133 | Lepsius listed 30 uniliterals, against "more than 200 in Champollion's system and 24 in the modern understanding". | S2264-76 | Sign counts can be off by a factor of eight during a decipherment. |
| F2264-134 | Champollion counted about 860 hieroglyphic signs, and "a handful of those signs made up a large proportion of any given text". | S2264-76 | A large inventory with a dominant core is documented. |
| F2264-135 | Comparing texts of similar content, he "noted discrepancies in spelling, which indicated the presence of homophones". | S2264-76 | Parallel-content comparison is a method for detecting homophony. |
| F2264-136 | Kircher's method "turned short texts containing only a few hieroglyphic characters into lengthy sentences of esoteric ideas". | S2264-76 | A wrong theory can inflate a short text into a long paraphrase. |
| F2264-137 | Linear Elamite is claimed as purely phonographic by Desset and as partly logographic by Mäder. | S2264-77 | Even the sign-class inventory of a script can be contested. |
| F2264-138 | The Cascajal block has 62 characters, 28 unique, with "no strong evidence of overall organization". | S2264-78 | A short assemblage can be a text candidate with no visible structure. |
| F2264-139 | The same root `nfr` is written with five different determinatives for recruits, a young woman, foundations, cloth and beer. | S2264-2 | One sound string yields five words, told apart only by mute signs. |
| F2264-140 | Champollion first called determinatives "signs of the type" (July 1822) and later coined "determinative" in Egypt in 1828–29. | S2264-76 | The category itself is a modern analytical invention. |
| F2264-141 | "Almost every word in the script is followed by a few additional 'mute' hieroglyphs". | S2264-10 | The mute layer can be a few signs per word, not one per text. |
| F2264-142 | Classifier order within a verb is "always the reverse" of the sentence's verb-object order. | S2264-10 | Mute signs have their own syntax, independent of speech order. |
| F2264-143 | Verbs keep classifiers as content words but "lose them once the verbs have turned into auxiliaries". | S2264-10 | Absence of a mute sign can itself be the grammatical signal. |
| F2264-144 | The `pr` "house" sign acts as a logogram, as a phonogram, and with a mouth complement plus a motion determinative for "go out". | S2264-2 | One sign's three functions are shown in a single worked example. |
| F2264-145 | Unicode has 1,072 Egyptian signs plus 3,995 in Extended-A (2024), and a separate block of Format Controls. | S2264-2 | Encoding needs non-sign controls for how signs are arranged. |
| F2264-146 | The Memphis decree ordered copies in the "language of the gods", the "language of documents" and the "language of the Greeks". | S2264-29 | Script choice can be dictated by genre and audience. |
| F2264-147 | The Maya sign dictionary lists two different HUN entries (paper/book; headband) and two IK' entries (wind; black). | S2264-20 | The same transliteration can cover different signs and values. |
| F2264-148 | In Late Egyptian, when the gender marker `-t` is not written, "the classifier is sometimes the only way to decide on the gender of a noun". | S2264-10 | A mute sign can carry information absent from the phonetic spelling. |
| F2264-149 | The same noun may take alternate classifiers (HAIR or BAD BIRD), changing the social nuance but not the sound. | S2264-10 | A mute slot can be filled variably without changing the word. |
| F2264-150 | The earliest Maya texts "do not show the widespread use of semantic classifiers one sees in later texts". | S2264-21 | A functional-sign layer can be historically emergent, not original. |
| F2264-151 | The Grolier Codex "contains no verbs or grammatical sentences", only calendrical signs and coefficients. | S2264-20 | A genuine text of a literate culture can be a bare list. |
| F2264-152 | Champollion's 1836 classification divided signs into figurative/mimic (logograms), phonetic, and "tropic or symbolic" (determinatives). | S2264-22 | The three-way functional split is the historical starting point. |
| F2264-153 | Determinatives "were derived from logograms" and the ones chosen "could vary depending on what the creator of the text wanted to emphasize". | S2264-22 | A mute sign is a writer's choice, not a fixed property of the word. |
| F2264-154 | In Sumerian, determinatives were "only applied to nouns" and could be preposed or postposed (giš "wood" vs lú "man"). | S2264-22 | The functional layer can be grammatically restricted. |
| F2264-155 | Chinese determinative compounding can recurse, but "very few words include more than four or five". | S2264-22 | Recursion is bounded in practice. |
| F2264-156 | Maya disharmonic spelling encodes long vowels or glottalization: a rule table pairs `ba-ki` with `baak` and `ba-tz'u` with `ba'tz'`. | S2264-20 | A written vowel can signal a feature of the previous vowel. |
| F2264-157 | /l/, /m/, /n/, /h/, /j/ and /'/ "are underspelled if they precede another consonant". | S2264-20 | Some spoken sounds are systematically not written. |
| F2264-158 | The name of one captive at Yaxchilan (Lintel 10) is written in four different ways. | S2264-20 | One name permits several legal sign sequences on one monument. |
| F2264-159 | Classifier scope runs from "unique" (a class of one item, e.g. the locust) to "default" (no semantic value, replacing others). | S2264-10 | A functional sign can classify exactly one word, or nothing at all. |
| F2264-160 | The U-shaped and II-shaped elements were variants that split into HUMAN and ANIMAL classifiers around AD 500–600. | S2264-21 | Two shapes can be allographs at one date and a contrast at another. |
| F2264-161 | Semantic classifiers "could be reinterpreted as logographic signs", so a mute sign can become a read one. | S2264-21 | The read/unread status of a sign is historically unstable. |
| F2264-162 | The 1st person pronoun has at least six classifier variants ([MALE], [DIVINE] ×2, [KING], [DIGNITARY], [FEMALE]) or none. | S2264-10 | One grammatical element can be spelled with different mute signs. |
| F2264-163 | Hatshepsut's scribes often used the plain phonetic `i` instead of a gendered 1st-person classifier. | S2264-10 | Omitting the mute sign can be a deliberate choice. |
| F2264-164 | English silent letters form a published typology: digraphs, discontiguous "magic e", inert letters, empty letters. | S2264-79 | The read/unread distinction is analysed even in alphabetic scripts. |
| F2264-165 | A "magic e" marks a long vowel without being pronounced (rate vs rat, fine vs fin). | S2264-79 | A written vowel can act on a neighbour instead of sounding. |
| F2264-166 | Inert letters are sounded in a cognate (damn/damnation); empty letters never have a sound (doubt, island). | S2264-79 | Two kinds of silence have different diagnostics. |
| F2264-167 | Silent letters can distinguish homophones (in/inn) and mark etymology (vineyard) or stress (giraffe). | S2264-79 | Unpronounced signs can carry information other than sound. |
| F2264-168 | Letters can be silent for some speakers and not others (non-rhotic r, h-dropping, often). | S2264-79 | Whether a sign is mute can depend on the writer's dialect. |
| F2264-169 | Spurious letters were inserted for imagined etymology (b in doubt, s in island). | S2264-79 | Some written signs never had a sound at all. |
| F2264-170 | ORACC's ATF has a "Linearized Grapheme Stream" for texts "where the presumed reading sequence and the actual grapheme sequence often diverge". | S2264-53 | Professional practice separates written order from reading order. |
| F2264-171 | Maya numerals 0–19 have bar-and-dot forms, notational variants and head variants for the same values. | S2264-20 | One value can have several unrelated sign shapes. |
| F2264-172 | In the day-name table, most of the 20 Classic Maya day names are given with "?" (Chikchan, Muluk, Chuwen, Eb, Ben, Kib, Etz'nab, Kawak are wholly unknown). | S2264-20 | A sign can be identified as a day sign while its reading stays unknown. |
| F2264-173 | Kettunen & Helmke give >1,000 Maya signs with ≤500 in use; Coe (1992) gives 800 total with 200–300 in use. | S2264-20 | Two standard handbooks disagree by more than a factor of two. |

## Ideas

Concrete, testable, with the source or "own reasoning from item X", and a rough cost. **None was run.** Checked
against `notes/IDEAS.md` and the gather notes: none of these is an existing row.

| id | idea | source | prediction | cost |
| --- | --- | --- | --- | --- |
| I2264-1 | Fit a two-class model in which a subset of labels is mute (never emitted as a spoken segment) and the rest are read, and compare it with the one-value-per-label model on synthetic near-class plants. | F2264-1…F2264-4, F2264-17 | If the eyes carry mute signs, a fitted mixture should recover a classifier subset with near-constant per-window density, as in the Aten hymn. | 2–3 h (synthetic only) |
| I2264-2 | Test whether the eyes' label inventory is consistent with a closed determinative list of roughly 19 items plus a larger phonetic inventory, as in Akkadian. | F2264-40, F2264-41 | A 19-symbol closed subset would show much higher per-label frequency than the rest; a flat count profile would refute the specific Akkadian analogy. | 1 h (counts only, no fit) |
| I2264-3 | Model the eyes as logograms with optional full phonetic complementation (a sign sequence plus its sound-by-sound spelling) and ask what redundancy rate the observed length implies. | F2264-7, F2264-59, F2264-65 | Full complementation would make written length roughly 2–3× the spoken length; the eyes' 27/30/24/4/4/13 lengths would then imply a much shorter message than the label count. | 3 h |
| I2264-4 | Treat adjacent label pairs as candidate "sign + determiner" compounds and ask whether one label in each pair is restricted to word-final position. | F2264-10, F2264-27, F2264-53 | A mute determiner should be strongly position-biased; uniform positional distributions would count against it. | 2 h |
| I2264-5 | Ask whether a small set of labels could be "pure signs" that distinguish words without carrying sound (Chinese 18% class). | F2264-45, F2264-46 | Pure signs should appear in fixed collocations and never vary; the eyes' no-adjacent-repeat and flat counts give no direct handle, so this would need collocation statistics. | 2 h |
| I2264-6 | Build a synthetic encoder in which one sign has 30+ values whose frequencies span three orders of magnitude, and test whether the eyes' own count profile could arise from such a sign. | F2264-30, F2264-31 | A high-polyvalence sign would create one very frequent label and a long tail; the record's near-flat counts would be unexpected. | 2 h |
| I2264-7 | Test a "reading-order marks" hypothesis: a small subset of labels could be instructions (like kaeriten) rather than text. | F2264-96, F2264-97 | Reading marks should be positional and repeat in fixed patterns; they would not participate in isomorph relations. | 2 h |
| I2264-8 | Use the published omission test as a formal criterion: for each label, ask whether removing all its occurrences leaves a well-formed text under a candidate model. | F2264-63, F2264-64 | Labels that can be deleted without loss are candidate mute signs; labels whose deletion breaks word structure are read. | 3 h (needs a model first) |
| I2264-9 | Compare the eyes with the Indus criteria for non-linguistic status (brevity, many rare signs, no random repetition). | F2264-74…F2264-76 | The eyes are short and have no adjacent repeats; if their label distribution is also flat with many singletons, the Indus-style argument would apply, but 2261's finding that pseudo-scripts can fake statistics weakens it. | 1 h (argument only) |
| I2264-10 | Model an inventory where total signs ≫ working signs (Maya >1,000 vs ≤500; Linear A >300 vs 90) and ask whether 83 labels is a total or a working count. | F2264-57, F2264-77 | If 83 is a working count, the underlying total inventory is larger and some labels should be rare variants; a clean 83 would look like a designed repertoire. | 1 h |
| I2264-11 | Test whether the eyes' label set could be a merged inventory, as Chinese simplification merged distinct characters. | F2264-51, F2264-52 | A merged inventory would show signs with two unrelated collocational profiles; the record has no such partition yet. | 2 h |
| I2264-12 | Ask whether the eyes' panel differences (E1/W1 vs E2 etc.) could be script-form differences (hieroglyph vs hieratic) rather than content differences. | F2264-72, F2264-73 | Script-form variants should differ in shape but agree in sign count and order; the record's overlapping windows are compatible with this, but the eyes have no cursive forms. | 1 h (argument only) |
| I2264-13 | Use the "heterogram" analogy: test whether a short label sequence could be read as a whole word in a language unrelated to the sign's origin-language value. | F2264-25, F2264-26 | A heterogram reading would make the same label sequence yield different sounds in different bodies; the eyes' shared windows would then need the same value in each. | 2 h |
| I2264-14 | Design a synthetic test of classifier order (meronymic before taxonomic) and ask whether the eyes' label orders show any analogous fixed ordering. | F2264-18 | Fixed ordering would show as a partial order among labels; the no-double rule alone does not imply it. | 2 h |
| I2264-15 | Estimate an inventory from phonology, as the Byblos discussion does from consonant × vowel counts, and ask what inventory sizes a plausible small phonology would produce for a syllabary of this kind (leaving the arithmetic symbolic). | F2264-115 | A consonant-vowel product gives a wide range; if the eyes are a syllabary, the range should bracket the label count, and if it does not, a syllabary model is strained. | 1 h (formula only, not evaluated) |
| I2264-16 | Omission-tolerant model: allow the plaintext to contain grammatical material that is not written (zero morphemes), as `ch'ok` does, and test whether a decoder that assumes one glyph per spoken segment mis-fits synthetic plants. | F2264-122 | If the eyes omit as well as add, a length-exact model will fail on plants even when its sign map is right. | 2 h |
| I2264-17 | Pseudoglyphic control: use the documented Mayan pseudoglyphic passages as a second null for "looks like writing but is not", alongside 2261's asemic nulls. | F2264-119 | If the record's statistics cannot separate documented pseudo-writing from real text, they carry no cipher evidence. | 2 h |
| I2264-18 | Allograph-tolerant matching: score a candidate plaintext under all legal spellings of each word rather than one canonical spelling, as `ajaw`'s five forms require. | F2264-123 | Fixed-spelling decoders should lose score on synthetic plants with variable spellings; tolerance should recover them. | 3 h |
| I2264-19 | Homophone-inflation test: a one-sign-one-sound model forces spurious homophony, as Champollion's did; count how many homophones a monotonic model needs on synthetic biliteral/triliteral plants and compare with the eyes' inventory. | F2264-131, F2264-132 | A model that needs an implausible number of homophones is mis-specified, whatever its score. | 2 h |
| I2264-20 | Absence-as-signal test: treat the *absence* of a classifier as grammatical information (auxiliaries lack one), and ask whether the eyes' label set would need a "null label" in any model that explains its distributions. | F2264-143 | If absence is informative, a model with only 83 positive labels is incomplete; the null label should carry information-like constraints. | 1.5 h |
| I2264-21 | Growth-stage model: if the classifier layer is historically emergent, then a corpus may be at a stage with few or no functional signs; test whether a fitted mixture on synthetic plants at several growth stages can distinguish a young system from an old one. | F2264-150 | A young system's functional-sign density should be low; a corpus with a fully developed layer should show it. | 2 h |
| I2264-22 | Silence typology test: require any candidate mute label to be classified as inert (alternating with a sounded counterpart) or empty (never sounded), and test which the eyes' distributions support. | F2264-164, F2264-166 | Inert labels should appear both inside and outside a candidate function; empty ones should be positionally fixed. | 2 h |
| I2264-23 | Idiolect test: if signs can be silent for some writers and not others, a corpus mixing hands would show inconsistent mappings; test on synthetic multi-hand plants. | F2264-168 | Multi-hand corpora should show label-value inconsistency that single-hand plants do not. | 2 h |

## Found, not read

| source | link | why not read |
| --- | --- | --- |
| British Museum, "How to read Ancient Egyptian hieroglyphs" | <https://www.britishmuseum.org/blog/how-read-ancient-egyptian-hieroglyphs> | HTTP 403, Cloudflare "Just a moment" challenge, 2026-12-02 |
| British Museum schools page, hieroglyphs | <https://www.britishmuseum.org/learn/schools/ages-7-11/ancient-egypt/hieroglyphs> | HTTP 403, same challenge |
| Metropolitan Museum, "Egyptian Hieroglyphs" essay | <https://www.metmuseum.org/essays/egyptian-hieroglyphs> | HTTP 429 on three attempts |
| Smithsonian, "Hieroglyphs" spotlight | <https://www.si.edu/spotlight/ancient-egypt/hieroglyphs> | HTTP 403 |
| UCL Digital Egypt, writing | <https://www.ucl.ac.uk/museums-static/digitalegypt/literature/writing.html> | HTTP 403 |
| World History Encyclopedia, "Egyptian Hieroglyphs" | <https://www.worldhistory.org/Egyptian_Hieroglyphs/> | HTTP 403 |
| Britannica, "hieroglyphic writing" | <https://www.britannica.com/topic/hieroglyphic-writing> | HTTP 403 |
| SAGE, "Introduction: Graphemic classifiers in complex script systems" (2024) | <https://journals.sagepub.com/doi/pdf/10.1177/25138502241234025> | HTTP 403; abstract read only in the search result, so not used |
| SAGE, "Classification in Sumerian cuneiform and the implementation of iClassifier" | <https://journals.sagepub.com/doi/full/10.1177/25138502231215875> | HTTP 403 |
| Wikimedia 1911 Britannica "Writing" article | <https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Writing> | read in part (transclusion), but its determinative content was one paragraph; not counted as a body |
| ORACC "OGSL about" page | <https://oracc.museum.upenn.edu/ogsl/about/index.html> | 404 after the OGSL→OSL move |

The British Museum and Metropolitan Museum explainer that Stage 1 asked for could not be read: both hosts returned
Cloudflare challenges or rate limits on every attempt, and no unblocked mirror was used. Stage 1 therefore rests on
the two Wikipedia bodies, the Egyptological article (S2264-10) and the catalogue/transliteration pages.

## Limits

- Most rows are Wikipedia articles. They are distinct documents and were read in full, but they share an editorial
  process; the non-Wikipedia bodies are S2264-10, S2264-14, S2264-20, S2264-21, S2264-22, S2264-53, S2264-54,
  S2264-56. Any conclusion that depends on a single Wikipedia sentence is weaker than one supported by a paper.
- The two museum explainers and two SAGE papers were refused; the classification literature they would have added
  (Goldwasser's 2024 classifier rules, the Selz et al. iClassifier census) is therefore unread. Their abstracts were
  visible in a search result and are **not** used as evidence.
- Quotations come from web text; print pagination and OCR differ. Mora-Marín's PDF uses ligatures (`ﬁ`, `ﬂ`), so a
  few quotes were checked by reading the sentence rather than by string match.
- No count, glyph, trigram, window or panel was measured; the only numbers re-checked by hand are the source's own
  printed lists (marked "arithmetic"). No formula was evaluated at 83, 1,027 or any window length.
- Nothing here narrows a cipher family or supports a decode. A script's having mute signs is a reason to test a
  model with mute labels, not evidence that the eyes have them.
- Reading time is measured in wall-clock UTC, as instructed: 18:48–20:58, with fetch and refusal handling inside
  that window; writing 20:58–21:32.

## Timeline (UTC)

| time | event |
| --- | --- |
| 18:46:37 | run start; `date -u` recorded |
| 18:48–18:58 | duplicate screen (`grep -ril` over `notes/`), Stage 0 notes |
| 18:58–19:25 | Egyptian bodies, cuneiform bodies, ORACC sign page, Sumerogram/Heterogram, Hittite, Linear B, Anatolian |
| 19:25–19:55 | Chinese bodies; Maya handbook, Mora-Marín, Valencia Rivera; Indus, Linear A, Cypro-Minoan, Vinča |
| 19:55–20:20 | first draft of the note (Stages 0–5, tables) |
| 20:20–20:40 | Rosetta, Behistun, Japanese, Dongba, Phaistos, Byblos, Cretan, Cypriot, Hurrian/Urartian, silent letters, ORACC ATF; handbook glossary and dictionaries; second pass over quotations |
| 20:40–20:50 | counts, receipts, budget check, commit |
