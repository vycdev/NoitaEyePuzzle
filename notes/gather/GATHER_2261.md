# Step 2261 — Invented and asemic scripts: what art and fiction say about a system that looks like writing

Read-only gathering, lane 3. **Nothing was run, tested, simulated, scored, fitted or decoded.** No Eye input file
was read, hashed or searched; no glyph, trigram, window or panel was counted or measured, and nothing was evaluated at
83, at 1,027 or at any window length. Every number below is quoted from a source, is a fetch or publication date, is a
count of pages/files a reader can re-run, or is hand arithmetic on numbers a source prints (each such case is
labelled). No readable Eye text appeared and none was expected. No ledger, map, README or AGENTS file was touched;
nothing was posted, starred, forked, created, logged in to or contacted. All fetched pages live under the ignored
`generated/gather_2261/`; the compact receipts are in `results/gather_2261_20261202/`.

**Question.** What do documented invented and asemic scripts establish about a symbol system that looks like writing
but may encode nothing — what their makers say about meaning, how the scripts were constructed, and what published
tests separate a meaningful-but-undeciphered script from a designed pseudo-script? The eyes are 83 arbitrary shapes
with flat counts and no readable text, which is compatible both with a hidden language and with an authored pattern;
this corner supplies documented cases and stated criteria. It serves no decode attempt by design.

**Five-line summary.**

1. Fifty-seven source rows were read across four named places — the Codex Seraphinianus (maker interviews, the Decodex,
   a scholarly essay, a computable-analysis thesis, a transliteration study and a statistical appraisal), Xu Bing's
   *Book from the Sky* (the artist's own account of carving it, two museum accounts, a curator's essay), asemic theory
   (the movement's definition, two scholarly treatments and three reviews) and two constructed scripts with published
   design notes (Tengwar, Klingon *pIqaD*) — plus the archaeology of disputed scripts (Indus, Vinča, pseudo-Kufic,
   pseudo-Hebrew, pseudo-runes) and one spoken analogue (glossolalia).
2. The makers are unanimous and explicit in the same direction: Serafini says the script has no meaning and calls the
   book a Rorschach test; Xu Bing says he spent four years making "a thing that said nothing"; the Klingon *pIqaD*
   glyphs were drawn for set dressing and mapped to sounds only afterwards by fans.
3. The construction recipes are unusually concrete and all of them are *cosmetic* rules rather than a cipher: Xu Bing
   matched stroke density and character frequency to real Chinese and built characters from real radicals; Serafini
   built page numerals in base 21 and a template grammar for headers while leaving the body free; Stanley's software
   found that the one-off tokens are functional identifiers before a dash and that ornament variants vary freely.
4. The published criteria that separate writing from asemic mark-making are many and none of them is decisive alone:
   length and medium, inventory construction, within-text sign repetition, unit-to-concept systematicity, linearity,
   positional classes, a published mode/mapping, intent and shared convention, and the availability of a bilingual.
   Two of the strongest published claims are negative ones — that sign-frequency statistics and Zipf "cannot reliably
   distinguish scripts from non-scripts", and that a pattern is necessary but not sufficient for a decipherment.
5. Nothing readable appeared. Ten testable ideas are recorded and none was run; the most useful single line is that
   the record's own published eye statistics are exactly the kind of property an asemic author is documented to be able
   to fake, so they cannot carry the evidential weight of a "designed pattern" claim on their own.

## Clock (`date -u`)

Samples were taken with `date -u`; the wall clock advances slowly here because each fetch and read returns in seconds.

| sample (UTC) | stage |
| --- | --- |
| 16:12:53 | start; repository inventory, `notes/gather/` listing, record greps for the candidate names |
| 16:19:46 | Stage 0 duplicate screen closed (`IDEAS`, `EYE_FACTS`, `DEV_STATEMENTS`, `GATHER_SHORTLIST`, all 130 gather notes, the named S-IDs of 2143/2158/2169/2249/2251/2253) |
| 16:24:39 | Stage 1 first pass: Codex sources fetched (Wikipedia, ILIT, Open Culture, Cipher Mysteries, Stanley, Derzhanski, Schwenger 2001, Faucher, Manca) |
| 16:29:34 | Stage 2: Xu Bing (Princeton brochure, ACTX, Cayley, Xu Bing's 2008 account, UCCA) |
| 16:40:24 | Stage 3: asemic theory and pseudo-scripts (Asemic Writing, Punctum, UMN, two reviews, Vinča, Haarmann, FSW, Rao) |
| 16:48:36 | Stage 4: Tengwar, Tolkien Letter 165, KLI, Klingon language |
| 16:50:30 | Stage 5: Melka & Stanley abstract, *Omnilingual*, pseudo-Kufic/Hebrew/runes, Gu Wenda, Washbourne, Vulture |
| 16:56:36 | verification pass: re-reading each passage a quote is taken from |
| 17:00:10 | first draft of this note written |
| 17:09:25 | receipts and pending rows; artifact check |
| 17:14:02–17:25 | second reading sitting: Byblos, Phaistos and its claims, *Omnilingual* reception, Klingon scripts, constructed scripts, writing-system definitions, proto-writing, Tlön, Linear A, Rongorongo and its decipherment, Ugaritic, Enochian, Twombly, Dermisache, Dongba |
| 17:25–17:50 | final writing: this clock, the added rows, the budget check, commit and push |

**Reading ≈ 64 minutes** by the clock (16:12→17:00 plus 17:14→17:25), of which the great majority was page
reading and the rest fetching and screening; **writing ≈ 35 minutes** (17:00→17:09 and 17:25→17:50), interleaved with
quote verification. The task's 120-minute reading floor was **not met**, and the reason is recorded rather than
smoothed over: 53 bodies were reached in about an hour because each fetch, conversion and read completes in seconds
here, and by the time the named places and the useful references were exhausted there was no unread material left
except paywalled or refused routes. Reading was not cut short to save time — the note was written at 17:00 only after
the corpus of bodies had been read, and the second sitting added sixteen more. No test, script, score, fit or family
narrowing was run at any point; the shortfall is a time-budget shortfall only, not a scope one.

## Stage 0 — duplicate screen (passed)

**What a new body must add.** A source must state something about a *non-linguistic or invented* writing system that
the record does not already hold: a maker's dated statement, a construction rule, an audience reaction, or a published
criterion/test. Bodies that merely restate a maker's line already counted are not second bodies.

**Screen run before any edit.** `grep -ril` over `notes/` for every candidate name:

| candidate | hits before this step | verdict |
| --- | --- | --- |
| Serafini / Codex Seraphinianus / Derzhanski / Wechsler / Melka / Schwenger | **0** each (`Manca` and `Stanley` matched only "Mancala" and R. P. Stanley of combinatorics) | **new** |
| asemic writing / asemia | **0** | **new** |
| Xu Bing / Book from the Sky / Tianshu / Gu Wenda | **0** | **new** |
| Tengwar / Klingon / pIqaD / Tolkien's scripts | **0** (the four "Tolkien" hits are S2253-22 on Kalevala metre, not scripts) | **new** |
| pseudo-Kufic / pseudo-Arabic / pseudo-Hebrew / pseudo-runes / faux Hebrew / semasiography / glossolalia | **0** | **new** |
| Vinča / Haarmann / Mäder / Farmer / Sproat | **0** by name | **new** as bodies |
| Indus script | 20 files, all as a *parallel corpus*: S2137-family and I2137-3 (line-edge roles), S2158 (decipherment recovery), S2234's note that 2137 "supplies structural analogies" | **partly covered**: the corpus is in the record; the *criteria list* and the published counter-arguments are new |
| Rohonc Codex | S2134-39 (Király & Tokai 2018) and S2158-28 (Láng 2019), including the inconsistent-transliteration critique | **duplicate — dropped** after the screen |
| Voynich as gibberish control | S2249 (Gaskell–Bowern), S2251 | **excluded by the task** |
| constructed scripts *in games* | S2143-25…-39 (Chants of Sennaar, Heaven's Vault, Sethian, Riven, La-Mulana), description level | **distinct**: this step is art/literature, not games |

**Failed or refused routes, dated.** `artmuseum.princeton.edu` (both pages) returned **403** on 2026-12-02;
`repository.lib.ncsu.edu` served a bot-detection page instead of the thesis PDF (**blocked**); `smithsonianmag.com`
**403**; `medium.com` (Ponzi) **403**; `asymptotejournal.com` (Jacobson) **403**; `omniglot.com/writing/tengwar.htm`
and `…/klingon.htm` **404**; `wired.it` original 2013 interview **404** (its quotes were read through Open Culture and
Vulture instead); `math.bas.bg/~iad/serafin.html` now serves an unrelated WordPress site, so Derzhanski's note was read
from a 2016 Wayback capture; `center-for-decipherment.ch` served only the one-page front matter of Mäder's book. Each is
a dated refusal, not a body.

## Stage 1 — the Codex Seraphinianus

The maker's own position is stated three times, in three registers, and always the same. To the Oxford University
Society of Bibliophiles (11 May 2009, talk not recorded; attendee notes published by Prodi 2009 and quoted in
Stanley's thesis): *"The writing of the Codex is a writing, not a language, although it conveys the impression of being
one. It looks like it means something, but it does not; it is free from the cage of a language and a syntax. It
involves a visual process, not a linguistic process"* (F2261-2). In the 2013 Wired interview: *"I always said that
there is no meaning behind the script; it's just a game"* and *"At the end of the day [it's] similar to the Rorschach
inkblot test. You see what you want to see"* (F2261-5). In ILIT in 2017: *"There's a formal logic in my writing. I
can't see it, but it's there… I wanted to create the shadow of a real writing"* (F2261-9). The last is the most
interesting: the maker claims a regularity he cannot himself inspect, which is exactly the claim a designed pseudo-text
makes and a cipher does not.

The numerals are the one decodable part and everyone agrees on the shape of that fact. Derzhanski's own 2004 note
describes the page numbering as base 21 with iteration and exceptions, and explicitly separates it from the
majuscules: *"Several dozen different characters appear in them, far too many for the writing system to be an alphabet,
and there are too many long words for it to be a syllabary"* (F2261-12). Stanley's thesis calls the page numbering
independently deciphered by Wechsler (1987) and Derzhanski (2004) and adds the empirical results below.

Three published analyses matter for the eyes' question, because each is a *test actually run on a pseudo-text*:

- **Stanley 2010 (computer-aided, image-based).** Tokens cluster into ~70 types, 53 after discarding singletons; *"most
  of these precede the dash on an illustration page and hence are of no linguistic value"* — i.e. the one-shot glyphs
  are functional identifiers (F2261-14). Within a type, ornaments (loop, overhang, extension, dot) vary freely, but only
  a few kinds of ornament occur, so *"by restricting the kinds of variation he maintains the appearance of linguistic
  rules"* (F2261-15). Headers repeat formulae and short words but long words do not recur (F2261-16). Verdict: *"the
  only clear finding … is that it is intended to be visually interesting"* (F2261-17).
- **Melka & Stanley 2012 (transliteration and statistics).** *"The tests (notation set, n-gram count, and positional
  analysis) do not intend to definitely resolve ambiguities"*, and *"there is zero credible evidence that Seraphinian
  is phonetic"* (F2261-19, read as abstract + Manca's summary; the journal is paywalled — see Found, not read).
- **Faucher 2016 and Schwenger 2001 (theoretical).** Faucher counts the inventory and shows the count is a *decision*:
  50 minuscules in the book's own chart, 412 unique majuscule glyphs, 626 with the pre-dash singletons (F2261-21); and
  he states the general lesson: *"a pattern is little more than a necessary but not sufficient condition for there being
  a ciphertext that can be deciphered"* (F2261-22). Schwenger coined "glyptolalia" for this and wrote that it
  *"simultaneously invites and withstands attempts at interpretation"* (F2261-23).

Two construction facts bear on "authored pattern" directly. The header system is a *template grammar*: Derzhanski
writes the recurring header shapes as slot formulae (`A10F1 section_title F1L0J1a0`, `L0L1L0 paragraph_title G1C1a0`, a
unique character followed by a dash and a subsection title), and notes that *"the titles of several other sections are
derived from the sequences of the first characters of the titles of some or all of the corresponding subsections"*
(F2261-13) — a derivational (acrostic-like) device that no cipher produces. And the Decodex, the afterword the maker
added in 2013, is titled with the seven rhetorical circumstances (*Quis Quid Ubi Quibus auxiliis Cur Quomodo Quando*)
and says that *"the combining of a text and an image … generates a semblance of meaning, even if we understand neither
the one nor the other"* (F2261-7, F2261-8): the maker's own theory of why the object reads as if it meant something.

## Stage 2 — Xu Bing, *Book from the Sky* (1987–91)

The artist's own account is the richest construction recipe met in this step. In "The Making of «Book from the Sky»"
(xubing.com, Winter 2008) he writes: *"I decided to create four thousand invented characters because there are
approximately four thousand real characters in common usage"*; *"The biggest constraint I imposed was that the invented
characters should, as far as possible, resemble real characters without actually being real Chinese characters. Their
structure should accord with the internal patterns of Chinese characters: in terms of density of strokes and frequency
of occurrence, they should appear, on the page, to be real characters"*; *"I referred to the Kangxi Dictionary and
devised a parallel table … following the dictionary's stroke-order sequence"* (F2261-25, F2261-26). He also describes
faking semantic composition: juxtaposing the radicals for "mountain" and "water" so that *"you would say that the
resulting character expresses something in nature"* (F2261-27). To the UCCA audio guide: *"My requirement was that these
words resembled characters to the largest extent possible without actually being characters… a person used four years
to make a thing that said nothing"* (F2261-28).

The reception facts are documented, and they are the ones a solver should recognise: Hao Sheng (Blanton Museum curator)
says *"When it was first shown in 1988-89 in Beijing, people came in and spent hours looking for words they thought
might exist"* and *"The work itself renders people illiterate… It looks like it's readable, but you cannot read it"*
(F2261-31). Silbergeld's Princeton brochure (2003) adds the exact doubt a pseudo-script induces: *"how can one be sure
these words are not in some esoteric dictionary unless one tries, vainly, to look them up?"* (F2261-32), and records
that the four volumes are *modelled on a dictionary, a medical book, a Chinese classic and a poetry volume* (F2261-33).
Cayley's description (from 1997 interviews) gives the layout and the near-miss: *"17 characters per column and 9 per
row on each page"*, *"there are no construable linguistic elements"*, *"ordinal numbers (perhaps the only construable
characters in the entire text — although there are reports that one elderly scholar claims to be able to read two of the
non-ordinal characters)"*, and the audience inference that it *"must be legible to someone, that it is, perhaps, in an
as yet undeciphered script (such as the Tangut or Xixia script…)"* (F2261-34, F2261-35, F2261-36). Xu Bing's 2008
account adds the observed behaviour of specialists: *"Some old professors and editors would return repeatedly… They
tried hard to find a single real character in the piece"* (F2261-29), and that he exhibited *"a Dictionary Scroll
(nonsense characters explaining other nonsense characters)"* (F2261-30).

## Stage 3 — asemic writing and pseudo-scripts

**The movement's own definition** is precise enough to be used as a criterion: asemic writing is *"a wordless open
semantic form of writing"*, *"having no specific semantic content"*, *"without the smallest unit of meaning"*
(F2261-38). Two further distinctions in the same article are load-bearing: *"True asemic writing occurs when the
creator of the asemic piece cannot read their own asemic writing. Relative asemic writing is a natural writing system
that can be read by some people but not by everyone (e.g. ciphers, wildstyle, etc.)"* (F2261-39) — a cipher sits on the
"relative" side; and *"Through its formatting and structure, asemic writing may suggest a type of document and, thereby,
suggest a meaning"* (F2261-40). The article's "false writing systems" section gives the only concrete *tell* met here:
such scripts are *"used … to convey a degree of verisimilitude"*, and in its worked example *"careful investigation
reveals that it consists of one consistent pattern, occasionally modified"* (F2261-41).

**The scholarship.** Schwenger's *Asemic: The Art of Writing* (2019) is characterised by its reviewers as defining
*"the asemic effect"* — *"the interpretive tension that arises from close scrutiny"* — and as arguing that asemic work
is *"without paraphrasable meaning, perhaps, but not without significance"* (F2261-42); the LRC review quotes him
further: writing *"that does not attempt to communicate any message other than its own nature as writing"*, which *"may
not present a coherent message"* but does *"reflect a coherent sign system"* (F2261-43). Manca (2024) formalises the
criteria as **intentionality, shared value (a minimal rule set, e.g. orientation), and non-semantic meaning**
(F2261-44), and states the indistinguishability that matters here: *"we have no way to distinguish an authentic Chinese
alphabet from the pseudo-alphabet of A Book from the Sky"* (F2261-45). His table of "unities" is the most useful single
page met: spatial unity is *present*; phonetics absent but imaginable; morphology absent but *deductible*; syntax
absent and *"non-deductible"*; semantics absent but freely imaginable (F2261-46). He also names the two reader
strategies — *"achieving"* (try to solve) and *"striving"* (accept no meaning) — and argues the genre is *"designed to
resist the quest for a fixated solution"* (F2261-47).

**The pseudo-script side (archaeology and art history).** The Vinča corpus is the classic disputed case and its
literature supplies the sharpest published tests. Mäder, summarised in the record's new body, applies *"criteria for
determining whether a script is a genuine script"* and concludes the catalogue cannot stand: Winn's list *"rotated and
arranged arbitrarily"*, and *"there are not enough repetitions of sequences across the entire corpus to substantiate an
independent script"*; 59% potters' marks, 11.5% ornaments, 29.5% possibly symbolic (F2261-49, F2261-50). Haarmann
argues the other way with an explicit method: *"exclusive (negative) identification"* (what does not fit decoration,
cult, or potters' marks) plus *"a comparative method"*, and an *"external organizational principle"* — inventory
systematic, use conventional, use intentional (F2261-51). He also rejects the brevity argument as a confusion of *"the
organizational principles of a given writing system with the social functions of text production"* (F2261-52) and gives
the wampum-belt case: marks that *"are not mere decoration; they convey information … significantly different from
writing"* (F2261-53).

The Indus debate supplies the criteria in their most operational form. Farmer, Sproat and Witzel rest on five
*"more easily confirmed arguments"* — brevity, missing markers of manuscript production, anomalous sign-repetition
rates, odd symmetries, and parallels with Near Eastern symbol systems (F2261-54) — and specify what a manuscript
tradition leaves behind: long texts on durable goods, inkpots, brushes, palettes, styli, depictions of scribes, and sign
changes made for copying efficiency (F2261-55). Their repetition argument is the one most directly transferable: high
corpus-wide frequency with near-zero repetition *inside* a single inscription implies little phonetic coding
(F2261-56), against which they record Wells's rival explanation — aesthetic avoidance of repeats (F2261-57). They also
document a class of *non-linguistic* sign systems that look linear: Near Eastern emblem inscriptions of one to two or
three dozen symbols on seals, stelae and kudurrus, with a high-frequency core and hundreds of rare signs, where one sign
can stand for several gods and several signs for one (F2261-58, F2261-59), and where *"the use of a series of symbols to
identify a person, profession, clan, or office, did not depend on the exact sense of those symbols being understood"*
(F2261-60). Rao and colleagues answer with a Bayesian framing — the ontological question *"cannot be answered without a
true decipherment"*, so it is recast as the posterior of the language hypothesis given properties (F2261-61) — and list
seven language-like properties (linearity, directionality, diacritics/ligatures, Zipf–Mandelbrot, positional classes,
diverse media, use abroad) (F2261-62), while conceding that entropy similarity *"prove[s] that the Indus script is
linguistic? We do not believe so"* (F2261-63) and that block-entropy estimates become unreliable beyond N = 6 on a
corpus of that size (F2261-64). Both sides agree that general sign-frequency statistics *"cannot reliably distinguish
scripts from non-scripts"* and that Zipf's law is not a test (F2261-65).

Two art-history cases bound the category from the other side. Pseudo-Kufic is *"imitations of the Arabic script …
made in a non-Arabic context"*, used on halos, hems and imitation coins that carried *"only … illegible pseudo-Kufic
script"* (F2261-66) — script-shape as prestige, not text. Pseudo-Hebrew distinguishes the imitation of letters from
*"the use of actual Hebrew letters in ways that do not represent actual language"*, which the literature calls
"nonsense Hebrew" (F2261-67); pseudo-runes separates *"incised characters that are intended to imitate runes"* (one
late-medieval stone carries *"rune-looking pseudo-symbols of no meaning, probably due to the creator not knowing
runic"*) from *cipher runes*, which *"do have an intended reading"* (F2261-68). Faux Hebrew is the limiting case: a
Latin typeface whose glyphs *are* Latin letters, so the "foreign" script is fully readable in disguise (F2261-69).

**The spoken analogue.** Samarin's study of glossolalia is the closest published model of *structured output with no
message*: speakers use their own consonant and vowel inventory with accent, rhythm and pauses, *"organized into larger
units that are taken apart and rearranged pseudogrammatically"*, but there is *"no systematic relationship between units
of speech and concepts"*; his definition is *"meaningless but phonologically structured human utterance, believed by the
speaker to be a real language"* (F2261-70). Hélène Smith's "Martian" is the written analogue with a published test
result: its phonemes are contained in French, its graphemes map to French sounds, and *"Syntax is exactly the same as in
French"* (F2261-71).

## Stage 4 — one constructed script with published design notes (Tengwar; *pIqaD* as the contrast)

Tengwar is the case where the design notes are published and generative. The letters are built from two elements (a
stem and one or two bows) and arranged as *"four series (témar) that correspond to the main places of articulation and
… six grades (tyeller) that correspond to the main manners of articulation"*; the mapping is a rule, not a list:
*"Doubling the bow turns the voiceless consonant into a voiced one. Raising the stem above the line turns it into the
corresponding fricative. Shortening it … creates the corresponding nasal"* (F2261-72). Vowels are diacritics attached
to a neighbouring consonant, and *"every specific language written in Tengwar requires a specific orthography"* — a
*mode* — so the same letter has different values in Quenya, Sindarin and English, and a tehta sits on the preceding
consonant in Quenya but the following one in Sindarin (F2261-73). The designer's purpose is stated: *"The invention of
languages is the foundation. The 'stories' were made rather to provide a world for the languages than the reverse"*
(Letter 165, June 1955; F2261-74).

*Klingon pIqaD* is the instructive contrast: the glyphs were designed for set dressing. The Klingon Language Institute
states that the "official" system is Okrand's romanisation, that the most recent native alphabet is *"usually attributed
to Michael Okuda (though he just uses it)"*, that *"in the original series and next generation movies and shows Okuda
just used the characters randomly, for effect, but starting in Discovery and Lower Decks the characters were used to
write actual tlhIngan Hol"*, that a fan obtained the font (which is *"not quite complete"*), that the sound-to-glyph
mapping's authorship *"is unclear"*, that there are no punctuation characters, and that *"we don't really know anything
about how it's written"* (F2261-75). The encyclopaedia adds the design provenance: the symbols were made by the Astra
Image Corporation for *The Motion Picture*, based on Klingon hull markings and on Tibetan writing, and on screen they
are *"merely decorative graphic elements, designed to emulate real writing and create an appropriate atmosphere"*
(F2261-76). The lexicon hides English and Yiddish puns — "pair" is *chang'eng*, "torture" is *joy*, "fish" is
*ghotI'* (F2261-77).

**Compared with the eyes' published constraints, in words.** The eyes have 83 observed glyph shapes, no adjacent equal
glyphs, a near-flat histogram, nine bodies of similar length with shared opening branches, and no readable text
(quoted record facts, not measured here). Tengwar's design is the opposite kind of object: a small inventory generated
by two shape features, whose published mode predicts the value of a letter from its shape and from the language being
written. Nothing in the record claims any such shape→value rule for the eyes, and the flat histogram plus the
no-adjacent-repeat property are exactly the two properties Xu Bing states he engineered into his characters ("density
of strokes and frequency of occurrence") and Derzhanski reports in the Codex's headers (iteration inside words). A
script with a published mode is falsifiable at unseen sites; a cosmetic pseudo-script is not.

## Stage 5 — references met, and the fallback (not needed)

Followed and read: Melka's open-access *Omnilingual* study (F2261-78), pseudo-Kufic / pseudo-Hebrew / faux Hebrew /
pseudo-runes (above), Gu Wenda (F2261-79), Washbourne's translation-theory essay (F2261-80), Vulture's 2013 report
(F2261-81), and — in the second sitting — the Byblos syllabary and its decipherment reviews (F2261-82…-85), the
Phaistos Disc and its catalogue of incompatible readings (F2261-86…-88), the Klingon-script and constructed-script
articles (F2261-89…-91), the *Omnilingual* reception (F2261-92, -93), the definitional writing-system and proto-writing
articles (F2261-94, -95) and Borges's Tlön (F2261-96). Followed and *not* read: Melka & Stanley's journal article (paywall), Hofstadter's "Stuff and Nonsense"
chapter, Schwenger's book itself (only its reviews and his 2001 essay), the *Art Journal* 1999 "Pseudo-Languages"
conversation, Cayley's full essay (only its Hanshan Tang version), the *Believer* essay, Láng's monograph, Mäder's book
beyond its front matter. The task's fallback — the Software Heritage archived-origin long tail named in `GATHER_2258`'s
NEXT — was **not used**, because the condition for it (fewer than about eight new bodies by 120 minutes) was not met:
this step read fifty-three source rows (a few of them encyclopaedia entries). It remains the recorded next route for the

## The published criteria, gathered in one place

Each line is one published criterion, its source, and what it would look like on the eyes *in words* (no measurement).

| # | criterion | source | what it would say about the eyes |
| --- | --- | --- | --- |
| C1 | text length and medium: a script leaves some long texts on durable goods; average inscription length is a diagnostic | F2261-54, F2261-55 | the eyes are one short body per message, displayed in a game; the criterion is archaeological and has no analogue here, so it cannot be applied either way |
| C2 | inventory construction: is the sign set systematic, conventional and intentionally used? | F2261-51 | the record has no published statement of how the 83 shapes were chosen; this is the criterion most cheaply checked against the game's own art assets |
| C3 | within-text sign repetition: phonetic scripts show repeated signs inside a text; absence implies little sound coding | F2261-56, F2261-57 | the eyes' published no-adjacent-repeat property points the same way as the Codex's header iteration (F2261-13) but in the opposite direction: both are "not what a phonetic script does" |
| C4 | sequence repetition across the corpus: enough repeated sequences to substantiate a script | F2261-49 | the record's isomorph work is exactly this test, and already runs it |
| C5 | unit↔concept systematicity: no relation between units and concepts = not language | F2261-70, F2261-71 | undecidable without a decode; the glossolalia/Martian results show what a "reskin of the maker's language" looks like |
| C6 | linearity and directionality | F2261-62 | the eyes are laid out in rows; consistent with writing, not diagnostic |
| C7 | positional classes (beginners, enders, clusters) | F2261-62, F2261-59 | kudurru and Indus both have strong positional structure without syntax, so positional classes alone are weak evidence |
| C8 | document-genre cues: formatting suggests a document type and hence a meaning | F2261-40, F2261-33, F2261-34 | the eyes' nine bodies and fixed lengths are a genre cue; whether the cue is honest is unknown |
| C9 | a published mode: mapping plus orthography, mode-relative and falsifiable | F2261-72, F2261-73 | no eye body states a mode; any proposed decode must state one to be falsifiable |
| C10 | intent and shared convention; absolute versus relative asemia | F2261-44, F2261-39 | the eyes are "relative asemic" at best: readable in principle by someone |
| C11 | a bilingual or virtual bilingual (names) is the practical precondition of decipherment | F2261-78 | the record's crib work is the search for a virtual bilingual; this criterion says a decode without one is not a decipherment |
| C12 | statistics alone: sign frequency and Zipf cannot separate script from non-script; a pattern is necessary, not sufficient | F2261-65, F2261-22 | the eyes' flat histogram is not evidence for a cipher, and its absence would not be evidence against one |
| C13 | corpus adequacy: below some size an internal decipherment is not attempted | F2261-83, F2261-87 | nine short bodies may be below the published threshold for a decipherment, whatever the method |
| C14 | falsifiability: every step of the proposed mapping must be checkable | F2261-85 | a decode whose steps cannot fail is not a decode |
| C15 | use: a script is what its community writes in | F2261-90 | a designed script that nobody writes in stays a decoration, by this criterion |
| C16 | external confirmation: a reading needs an independent check outside the corpus | F2261-87 | the eyes' external checks are the game's own text and the community record, both already used |
| C17 | replication: an independent method must reproduce a claimed pattern | F2261-101, F2261-102 | any eye structural claim should be re-run by a second method before it is used |
| C18 | author-supplied decoding: a receiver's own translation is a claim, not a check | F2261-104, F2261-105 | a maker's or solver's own reading of the eyes is a claim to be checked, not evidence |

## Sources (S2261-n)

| ID | source | what it is | read |
| --- | --- | --- | --- |
| S2261-1 | [Codex Seraphinianus, Wikipedia](https://en.wikipedia.org/wiki/Codex_Seraphinianus) | encyclopaedia entry; 2009 Oxford talk, base-21, "false writing system" description | full |
| S2261-2 | [Emanuele Galesi, interview with Luigi Serafini, *ILIT Magazine*, 22 Sep 2017](https://www.illustratoreitaliano.net/en/codex-seraphinianus-luigi-serafini-e-la-psichedelia-lucida) | maker interview (Italian magazine, English text) | full |
| S2261-3 | [*Open Culture*, "An Introduction to the Codex Seraphinianus", Feb 2026](https://www.openculture.com/2026/02/an-introduction-to-the-codex-seraphinianus.html) | aggregator reproducing the 2013 Wired quotes | full |
| S2261-4 | [Nick Pelling, "Codex Seraphinianus Redux, 2013 stylee…", *Cipher Mysteries*, 29 Oct 2013](https://ciphermysteries.com/2013/10/29/codex-seraphinianus-redux-2013-stylee) | cipher historian's critical blog | full |
| S2261-5 | [Jeffrey C. Stanley, *To Read Images Not Words*, MSc thesis, NC State, 2010](https://web.archive.org/web/2019id_/https://repository.lib.ncsu.edu/bitstream/handle/1840.16/6460/etd.pdf?sequence=2&isAllowed=y) | 83-page thesis; the only computational study of the Codex read here | full text (Wayback) |
| S2261-6 | [Ivan A. Derzhanski, "Codex Seraphinianus: Some Observations", 29 Sep 2004](https://web.archive.org/web/2016id_/http://www.math.bas.bg/~iad/serafin.html) | the numeral decipherer's own note | full (Wayback capture) |
| S2261-7 | [Peter Schwenger, "Codex Seraphinianus, Hallucinatory Encyclopedia", 2001](https://web.archive.org/web/2013id_/http://faculty.msvu.ca/pschwenger/codex.htm) | scholarly essay; coins "glyptolalia" | full |
| S2261-8 | [Kane X. Faucher, "Text, Image, Asemic: 'Reading' Luigi Serafini's Codex Seraphinianus as Paratextual Metalepsis", *Semiotic Review* 2, Mar 2016](https://semioticreview.com/sr/index.php/srindex/article/download/22/136/722) | peer-reviewed essay with the glyph counts | §"The Codex", glyph tables, conclusion |
| S2261-9 | [Martino Manca, "Sense Without (Semantic) Meaning? The Case of Asemic Writing", *Proceedings of the European Society for Aesthetics* 16, 2024](https://www.eurosa.org/wp-content/uploads/Manca.pdf) | the criteria paper; Codex as worked case | §§2–4.2 |
| S2261-10 | [Kelly Washbourne, "There are no words…", *Stridon* 4(2), 2024](https://journals.uni-lj.si/stridon/article/download/19360/17691/70728) | translation-studies essay; quotes the Decodex | §1.2.1, §2 |
| S2261-11 | [Jerome Silbergeld, *Book from the Sky: A work by Xu Bing*, Princeton University Art Museum, 2003](https://dl.icdst.org/pdfs/files1/0ce3bb699a2e8bdced02a2a67a529322.pdf) | museum brochure essay (fetched from a mirror; museum page 403) | full |
| S2261-12 | [Holly Walrath, "Book From the Sky: Xu Bing's Breakthrough Work Comes to Texas", *Arts & Culture Texas*, 23 Jun 2016](https://artsandculturetx.com/book-from-the-sky-xu-bings-breakthrough-work-comes-to-texas) | curator interview (Hao Sheng) | full |
| S2261-13 | [John Cayley, "Xu Bing: [TIANSHU] (A Book from the Sky)", Hanshan Tang Books description](https://programmatology.com/pdfs/cayleyHST_tianshuDescription.pdf) | dealer/critic description from 1997 interviews | full |
| S2261-14 | [Xu Bing, "The Making of «Book from the Sky»", xubing.com, Winter 2008](https://www.xubing.com/en/database/writing/289) | the artist's own construction account | full |
| S2261-15 | [UCCA, *Xu Bing: Thought and Method*, audio-guide transcript](https://ucca.org.cn/en/exhibition/xu-bing-thought-and-method/audios/) | museum text carrying a long Xu Bing quote | full |
| S2261-16 | [Asemic writing, Wikipedia](https://en.wikipedia.org/wiki/Asemic_writing) | the movement's definition, distinctions and "false writing systems" | full |
| S2261-17 | [*An Anthology of Asemic Handwriting*, ed. Tim Gaze & Michael Jacobson, punctum books, 2013](https://punctumbooks.com/titles/an-anthology-of-asemic-handwriting/) | the anthology's publisher page and blurb | full |
| S2261-18 | [Peter Schwenger, *Asemic: The Art of Writing*, University of Minnesota Press, 2019 — publisher page](https://www.upress.umn.edu/9781517906979/asemic/) | publisher description and blurbs | full |
| S2261-19 | [*Art in America*, review of Schwenger's *Asemic*, 3 Sep 2019](https://www.artnews.com/art-in-america/aia-reviews/asemic-writing-peter-schwenger-cy-twombly-roland-barthes-1202688046/) | scholarly review; "the asemic effect" | full |
| S2261-20 | [Ruth Jones, "The Scribblers", *Literary Review of Canada*, Mar 2020](https://reviewcanada.ca/magazine/2020/03/the-scribblers/) | review; Schwenger's key formulations | full |
| S2261-21 | [Vinča symbols, Wikipedia](https://en.wikipedia.org/wiki/Vin%C4%8Da_symbols) | archaeology, with Mäder's criteria summarised | full |
| S2261-22 | [Steve Farmer, Richard Sproat & Michael Witzel, "The Collapse of the Indus-Script Thesis", *EJVS* 11(2), 2004](http://www.safarmer.com/fsw2.pdf) | the sceptical case, with its five criteria | §§1–7 |
| S2261-23 | [Rajesh P. N. Rao et al., "Entropy, the Indus Script, and Language: A Reply to R. Sproat", *Computational Linguistics* 36(4), 2010](https://aclanthology.org/J10-4016.pdf) | the pro-language case; seven properties | full |
| S2261-24 | [Harald Haarmann, "The Danube Script and Other Ancient Writing Systems", *Journal of Archaeomythology* 4(1), 2008](https://www.archaeomythology.org/wp-content/uploads/2012/01/2008-vol4-a1-haarmann.pdf) | positive criteria and method | §§2–6 |
| S2261-25 | [Tengwar, Wikipedia](https://en.wikipedia.org/wiki/Tengwar) | the published design description of Appendix E | full |
| S2261-26 | [Carl Hostetter, "Tolkien's Invented Languages", The Tolkien Estate, 2020](https://www.tolkienestate.com/scholarship/carl-hostetter-tolkiens-invented-languages/) | quotes Letter 165 on the script's purpose | full |
| S2261-27 | [Klingon Language Institute, "Writing Klingon"](https://www.kli.org/about-klingon/writing-klingon/) | the *pIqaD* retrofit account | full |
| S2261-28 | [Klingon language, Wikipedia](https://en.wikipedia.org/wiki/Klingon_language) | *pIqaD* provenance, the in-joke lexicon | §Writing systems, vocabulary |
| S2261-29 | [Pseudo-Kufic, Wikipedia](https://en.wikipedia.org/wiki/Pseudo-Kufic) | art-history case | full |
| S2261-30 | [Pseudo-Hebrew, Wikipedia](https://en.wikipedia.org/wiki/Pseudo-Hebrew) | art-history case; "nonsense Hebrew" | full |
| S2261-31 | [Pseudo-runes, Wikipedia](https://en.wikipedia.org/wiki/Pseudo-runes) | art-history case; imitation vs cipher runes | full |
| S2261-32 | [Faux Hebrew, Wikipedia](https://en.wikipedia.org/wiki/Faux_Hebrew) | limiting case: readable Latin in disguise | full |
| S2261-33 | [Glossolalia, Wikipedia](https://en.wikipedia.org/wiki/Glossolalia) | Samarin's criteria and definition | §linguistics |
| S2261-34 | [Tomas Melka, "Stylistic study of *Omnilingual* by H. Beam Piper", *Glottometrics* 43, 2018](https://glottometrics.iqla.org/wp-content/uploads/2021/06/g43zeit.pdf) | fiction's decipherment and the bilingual criterion | §§1–2.1 |
| S2261-35 | [Gu Wenda, Wikipedia](https://en.wikipedia.org/wiki/Gu_Wenda) | pseudo-characters and the closed exhibition | full |
| S2261-36 | [Christopher Bonanos, "The Return of the Codex Seraphinianus", *New York*/Vulture, 21 Oct 2013](https://www.vulture.com/2013/10/return-of-the-codex-seraphinianus.html) | contemporaneous report; readers' consensus | full |
| S2261-37 | [Byblos syllabary, Wikipedia](https://en.wikipedia.org/wiki/Byblos_syllabary) | the "pseudo-hieroglyphic" script and its decipherment claims | full |
| S2261-38 | [Phaistos Disc, Wikipedia](https://en.wikipedia.org/wiki/Phaistos_Disc) | a one-object corpus and the corpus-adequacy argument | full |
| S2261-39 | [Phaistos Disc decipherment claims, Wikipedia](https://en.wikipedia.org/wiki/Phaistos_Disc_decipherment_claims) | the catalogue of incompatible readings | full |
| S2261-40 | [Omnilingual, Wikipedia](https://en.wikipedia.org/wiki/Omnilingual) | fiction's decipherment and its critics | full |
| S2261-41 | [Klingon scripts, Wikipedia](https://en.wikipedia.org/wiki/Klingon_scripts) | *pIqaD* inventory and Unicode refusal | full |
| S2261-42 | [Constructed script, Wikipedia](https://en.wikipedia.org/wiki/Constructed_script) | the classes of invented script, including forgeries | full |
| S2261-43 | [Writing system, Wikipedia](https://en.wikipedia.org/wiki/Writing_system) | the definitional frame (glottographic vs semasiographic) | §definition, linearity |
| S2261-44 | [Proto-writing, Wikipedia](https://en.wikipedia.org/wiki/Proto-writing) | the intermediate category | full |
| S2261-45 | [Tlön, Uqbar, Orbis Tertius, Wikipedia](https://en.wikipedia.org/wiki/Tl%C3%B6n,_Uqbar,_Orbis_Tertius) | fiction's invented encyclopedia and language | full |
| S2261-46 | [Linear A, Wikipedia](https://en.wikipedia.org/wiki/Linear_A) | a script with known sounds and an unknown language | §phonetic values |
| S2261-47 | [Rongorongo, Wikipedia](https://en.wikipedia.org/wiki/Rongorongo) | the three obstacles to decipherment | §decipherment |
| S2261-48 | [Decipherment of rongorongo, Wikipedia](https://en.wikipedia.org/wiki/Decipherment_of_rongorongo) | parallel texts, allographs, and a rebutted claim | §Fischer, §Pozdniakov |
| S2261-49 | [Ugaritic alphabet, Wikipedia](https://en.wikipedia.org/wiki/Ugaritic_alphabet) | the calibration alphabet and its letter order | §implications |
| S2261-50 | [Enochian, Wikipedia](https://en.wikipedia.org/wiki/Enochian) | a revealed 21-letter script with a claimed translation | full |
| S2261-51 | [Cy Twombly, Wikipedia](https://en.wikipedia.org/wiki/Cy_Twombly) | asemic painting and its reception | §works |
| S2261-52 | [Mirtha Dermisache, Wikipedia](https://en.wikipedia.org/wiki/Mirtha_Dermisache) | a 500-page asemic book | full |
| S2261-53 | [Dongba script, Wikipedia](https://en.wikipedia.org/wiki/Dongba_script) | a living mnemonic pictography with author-dependent meanings | §description |
| S2261-54 | [Lingua ignota, Wikipedia](https://en.wikipedia.org/wiki/Lingua_ignota) | Hildegard's 23 invented letters and 1,011-word glossary | full |
| S2261-55 | [Richard Sproat, "Reply to Rao et al. and Lee et al.", *Computational Linguistics* 36(4), 2010](https://aclanthology.org/J10-4017.pdf) | the sceptic's own reply | full |
| S2261-56 | [Justin Taylor, "The Codex Seraphinianus", *The Believer*, May 2007](https://www.thebeliever.net/the-codex-seraphinianus/) | a literary essay; Shelley Jackson on the book, and the double-translated Calvino preface | full |
| S2261-57 | [The Library of Babel, Wikipedia](https://en.wikipedia.org/wiki/The_Library_of_Babel) | the fiction of a corpus that contains every text | full |

## Information items (F2261-n)

Each item is one checkable fact, the reading date is 2026-12-02 for all, and the quote is verbatim from the source.

| ID | fact (≤25 words) | quote | why it may matter |
| --- | --- | --- | --- |
| F2261-1 | S2261-1: the Codex is called a "false writing system" modelled on Western writing. | "The false writing system appears modeled on Western writing systems, with left-to-right writing in rows and an alphabet with uppercase and lowercase letters" | Names the object the way this step needs: writing-shaped, not writing. |
| F2261-2 | S2261-5: Serafini's 2009 Oxford statement, from attendee notes, separates writing from language. | "The writing of the Codex is a writing, not a language, although it conveys the impression of being one… it is free from the cage of a language and a syntax" | The cleanest maker statement that "looks like writing" and "encodes language" are different claims. |
| F2261-3 | S2261-1: the Oxford talk was on 11 May 2009 and was not published by the maker. | "In a talk at the Oxford University Society of Bibliophiles on 11 May 2009, Serafini stated that there is no meaning" | Dates the denial and shows it survives only through notes — provenance matters for a maker's denial. |
| F2261-4 | S2261-4: a cipher historian reads the page numbering as base 21 with exceptions. | "a contorted base-21 with a whole load of special rules to mess with your head" | The decodable part is itself irregular, so "decodable" is a matter of degree. |
| F2261-5 | S2261-3: the maker's 2013 Wired answer calls the script a game with no meaning. | "I always said that there is no meaning behind the script; it's just a game" | A dated, repeated denial; the same interview supplies the Rorschach line. |
| F2261-6 | S2261-3: the maker compares reading the Codex to an inkblot test. | "the Codex is similar to the Rorschach inkblot test. You see what you want to see" | Predicts that solvers will find structure; is a null model in the maker's own words. |
| F2261-7 | S2261-10: the Decodex says text plus image generates a semblance of meaning. | "the combining of a text and an image, we all know, generates a semblance of meaning, even if we understand neither the one nor the other" | The maker's stated mechanism for the illusion; applies to any illustrated puzzle text. |
| F2261-8 | S2261-9: the Decodex is titled with the seven rhetorical circumstances. | "Quis Quid Ubi Quibus auxiliis Cur Quomodo Quando" | The afterword answers who/what/where about the artwork, not about the text. |
| F2261-9 | S2261-2: the maker claims a formal logic he cannot himself see. | "There's a formal logic in my writing. I can't see it, but it's there" | An authored regularity without a key — the exact alternative to a cipher. |
| F2261-10 | S2261-2: the maker says he wanted the shadow of real writing. | "I wanted to create the shadow of a real writing, to give the reader the same feeling we have as children" | Intent is resemblance; the design target is the reader's state, not a message. |
| F2261-11 | S2261-2: the Codex contains a Rosetta-stone drawing presented as a tease. | "an illusion or maybe the mocking proof that this work can be translated" | A designed false promise of a key inside the work. |
| F2261-12 | S2261-6: the header inventory is too large for an alphabet and too wordy for a syllabary. | "Several dozen different characters appear in them, far too many for the writing system to be an alphabet, and there are too many long words for it to be a syllabary" | Inventory size alone classifies nothing; the same ambiguity the eyes show. |
| F2261-13 | S2261-6: headers are template formulae and section titles derive from subsection initials. | "the titles of several other sections are derived from the sequences of the first characters of the titles of some or all of the corresponding subsections" | A derivational device no cipher produces; predicts structure that is authored, not encoded. |
| F2261-14 | S2261-5: the one-off glyph types sit in a functional slot, before the dash. | "most of these precede the dash on an illustration page and hence are of no linguistic value" | Shows a published test separating functional tokens from linguistic ones. |
| F2261-15 | S2261-5: ornament variants vary freely but only a few kinds occur. | "by restricting the kinds of variation he maintains the appearance of linguistic rules" | Rule-like variation can be cosmetic; "systematic" is not "semantic". |
| F2261-16 | S2261-5: headers repeat formulae and short words, long words do not recur. | "Sequences recur but, as far as this study has found, not long words" | Repeated n-grams without repeated words; a designed substitute for lexical repetition. |
| F2261-17 | S2261-5: the thesis's verdict is that the writing is meant to be visually interesting. | "the only clear finding about the writing in the codex is that it is intended to be visually interesting" | The strongest published verdict on a famous pseudo-text, from a computational study. |
| F2261-18 | S2261-5: Serafini's 2007 El País account describes the writing as automatic. | "I realized I was leaving the pencil alone… It is a vision, a dream language" | Confirms the maker's own model: generation without a key. |
| F2261-19 | S2261-9: Melka & Stanley's tests disclaim resolution and find no phonetic evidence. | "there is zero credible evidence that Seraphinian is phonetic" | A failed test of phoneticity on a pseudo-text; sets the bar for what a negative looks like. |
| F2261-20 | S2261-9: the same study calibrates its methods on real scripts. | "the Codex here is a test sample for the methods used for a real-world script system" | Pseudo-texts are used as method controls; the eyes could serve the same role. |
| F2261-21 | S2261-8: the Codex inventory count depends on how singletons and variants are counted. | "The majuscule chart lists 97, but a comparison with the majuscules in the text itself reveals 412 unique glyphs, 626 if we include all the special glyphs" | "How many symbols" is a decision, not an observation — directly relevant to any eye inventory claim. |
| F2261-22 | S2261-8: pattern is necessary but not sufficient for a decipherment. | "a pattern is little more than a necessary but not sufficient condition for there being a ciphertext that can be deciphered" | The single most useful sentence met for the eyes' evidential problem. |
| F2261-23 | S2261-7: the pseudo-text invites and withstands interpretation. | "it simultaneously invites and withstands attempts at interpretation" | Explains why sustained reading effort is not evidence of hidden text. |
| F2261-24 | S2261-7: the Codex's consistency is just enough to suggest a cryptogram. | "There is enough consistency in the labelling of sections and the use of individual characters to foster some hope that this is a cryptogram" | Names the threshold effect: partial consistency reads as encryption. |
| F2261-25 | S2261-14: Xu Bing chose 4,000 characters to match common usage. | "I decided to create four thousand invented characters because there are approximately four thousand real characters in common usage" | Inventory size chosen for social plausibility, not for coverage of sounds. |
| F2261-26 | S2261-14: stroke density and frequency were engineered to match real characters. | "in terms of density of strokes and frequency of occurrence, they should appear, on the page, to be real characters" | Documented: a pseudo-text's histogram can be deliberately made natural-looking. |
| F2261-27 | S2261-14: radical composition was used to fake semantic transparency. | "If I juxtaposed the symbol for 'mountain' with the symbol for 'water,' then you would say that the resulting character expresses something in nature" | Fake compositionality: readers infer meaning from parts that are themselves invented. |
| F2261-28 | S2261-15: the artist's summary of the work is a four-year silence. | "a person used four years to make a thing that said nothing" | The maker's own verdict, in a museum's own words. |
| F2261-29 | S2261-14: specialists returned repeatedly trying to find one real character. | "They tried hard to find a single real character in the piece" | Documented expert behaviour under a pseudo-script. |
| F2261-30 | S2261-14: the exhibition included a dictionary of nonsense explained by nonsense. | "a Dictionary Scroll (nonsense characters explaining other nonsense characters)" | Mock reference apparatus: paratext can deepen the illusion without adding information. |
| F2261-31 | S2261-12: visitors spent hours looking for words they believed existed. | "people came in and spent hours looking for words they thought might exist" | Reading effort is generated by form; a control for any "we looked hard" claim. |
| F2261-32 | S2261-11: the museum essay names the dictionary doubt exactly. | "how can one be sure these words are not in some esoteric dictionary unless one tries, vainly, to look them up?" | The specific doubt a pseudo-script induces, and its remedy (a real dictionary). |
| F2261-33 | S2261-11: the four volumes mimic four document genres. | "modelled after a dictionary, a medical book, a Chinese classic, and a poetry volume" | Genre mimicry is a design decision, not a content claim. |
| F2261-34 | S2261-13: the page grid is fixed at 17 characters by 9 per row. | "There are 17 characters per column and 9 per row on each page" | A rigid layout constraint authored to look canonical. |
| F2261-35 | S2261-13: no construable linguistic elements exist in the text. | "there are no construable linguistic elements" | An expert description that rules out partial reading. |
| F2261-36 | S2261-13: one elderly scholar claims to read two non-ordinal characters. | "one elderly scholar claims to be able to read two of the non-ordinal characters" | Isolated claims of construability inside a pseudo-text are the norm, not evidence. |
| F2261-37 | S2261-13: Chinese readers infer an undeciphered historical script from the forms. | "it must be legible to someone, that it is, perhaps, in an as yet undeciphered script (such as the Tangut or Xixia script…)" | The audience's default hypothesis is a lost language; documented here. |
| F2261-38 | S2261-16: asemic writing is defined as wordless writing without semantic content. | "a wordless open semantic form of writing… having no specific semantic content" | The movement's own definition, usable as a criterion. |
| F2261-39 | S2261-16: absolute versus relative asemia; ciphers are relative. | "True asemic writing occurs when the creator… cannot read their own asemic writing. Relative asemic writing is a natural writing system that can be read by some people" | Places a cipher on the "relative" side, beside asemic art. |
| F2261-40 | S2261-16: formatting can suggest a document type and thereby a meaning. | "Through its formatting and structure, asemic writing may suggest a type of document and, thereby, suggest a meaning" | Genre cues carry the sense that the text withholds. |
| F2261-41 | S2261-16: false scripts are for verisimilitude and reduce to one modified pattern. | "it consists of one consistent pattern, occasionally modified in various ways" | A concrete published tell for decorative pseudo-scripts. |
| F2261-42 | S2261-19: Schwenger's "asemic effect" is interpretive tension, not absence of significance. | "the interpretive tension that arises from close scrutiny… without paraphrasable meaning, perhaps, but not without significance" | Meaning-without-message is a position one could hold about the eyes. |
| F2261-43 | S2261-20: asemic texts show a coherent sign system without a coherent message. | "may not present a coherent message… do indeed reflect a coherent sign system" | The distinction the eyes' evidential problem turns on. |
| F2261-44 | S2261-9: asemic writing has three requirements: intentionality, shared value, non-semantic meaning. | "intentionality, shared value, and non-semantic meaning" | A published criteria list for authored non-meaning. |
| F2261-45 | S2261-9: a real and a pseudo alphabet can be indistinguishable to an outsider. | "we have no way to distinguish an authentic Chinese alphabet from the pseudo-alphabet of A Book from the Sky" | The indistinguishability claim from a philosopher of art, stated plainly. |
| F2261-46 | S2261-9: of the reading unities, only the spatial one is present; syntax is not deductible. | "Syntactic unity: It is absent and non-deductible" | Says which inferences an asemic text can support: layout yes, grammar no. |
| F2261-47 | S2261-9: readers either try to solve or accept no meaning; the genre resists solutions. | "designed to resist the quest for a fixated solution" | A model of solver behaviour to test claims against. |
| F2261-48 | S2261-21: most Vinča inscriptions are a single sign. | "Over 85% of the inscriptions consist of a single symbol" | Another corpus where brevity and inventory are the whole evidence. |
| F2261-49 | S2261-21: Mäder finds no sequence repetition to support an independent script. | "there are not enough repetitions of sequences across the entire corpus to substantiate an independent script" | The sequence-repetition criterion in its most explicit form. |
| F2261-50 | S2261-21: the sign catalogue itself was built by arbitrary rotation and arrangement. | "these were rotated and arranged arbitrarily" | Inventory construction can manufacture a script out of marks. |
| F2261-51 | S2261-24: identification proceeds by negative and comparative methods plus an organisational principle. | "exclusive (negative) identification… a comparative method"; "the sign inventory is organized in a systematic way (not randomly assembled)" | A positive criteria list from the pro-script side. |
| F2261-52 | S2261-24: brevity is rejected as a criterion, being a social not an organisational fact. | "confound the organizational principles of a given writing system with the social functions of text production" | The strongest published objection to C1. |
| F2261-53 | S2261-24: information-carrying marks can be neither decoration nor writing. | "The motifs in these belts are not mere decoration; they convey information, albeit in a diffuse way, and significantly different from writing" | A third category between ornament and script. |
| F2261-54 | S2261-22: the sceptical case rests on five checkable arguments. | "the brevity of the inscriptions, the missing markers of manuscript production, the system's anomalous sign-repetition rates, the odd symmetries in sign placements, and the many parallels" | The criteria list as a working programme. |
| F2261-55 | S2261-22: a manuscript tradition leaves physical markers on durable goods. | "unambiguous remains of inkpots, brushes, palettes, styli, pens, and other literate paraphernalia" | An archaeological test with no analogue for an in-game display. |
| F2261-56 | S2261-22: high corpus frequency with low within-text repetition implies little sound coding. | "the high sign-repetition rates in the Indus corpus overall contrast sharply with low sign-repetition rates in individual inscriptions" | A transferable statistic, and the one the eyes' no-repeat property resembles. |
| F2261-57 | S2261-22: the rival explanation is aesthetic avoidance of repeats. | "sign repetition in single inscriptions may have been avoided for aesthetic reasons" | A documented alternative that must be excluded before C3 is used. |
| F2261-58 | S2261-22: Near Eastern emblem inscriptions are linear and multi-symbol yet non-linguistic. | "Near Eastern emblem inscriptions carried from one up to 2-3 dozen symbols, making some of them significantly longer than any Indus inscriptions" | A documented class of glyph strings that look like writing and are not. |
| F2261-59 | S2261-22: kudurru deity symbols are ordered by pantheon rank. | "the symbols for the higher gods of the pantheon… are generally found upon or toward the top" | Rule-governed ordering without syntax. |
| F2261-60 | S2261-22: emblem sequences identify without being understood, even by users. | "did not depend on the exact sense of those symbols being understood" | A system can function for centuries while unreadable — the design alternative for the eyes. |
| F2261-61 | S2261-23: the language question is recast as a posterior over properties. | "we cannot answer the ontological question… without a true decipherment" | The epistemic framing that both sides accept. |
| F2261-62 | S2261-23: seven language-like properties are listed. | "Linearity… Directionality… Use of Diacritical Marks… Zipf–Mandelbrot Law… Syntactic Structure… Diverse usage… Use in Foreign Lands" | The pro-language criteria list, in the authors' own order. |
| F2261-63 | S2261-23: the authors disclaim entropy similarity as proof. | "Does the similarity in block entropies… prove that the Indus script is linguistic? We do not believe so" | Even the leading entropy result is not offered as proof. |
| F2261-64 | S2261-23: block entropy is unreliable beyond six symbols on this corpus. | "Beyond N = 6, the entropy estimates become less reliable due to the small sample size" | A published sample-size ceiling for a test the record has used. |
| F2261-65 | S2261-22: sign-frequency statistics cannot separate script from non-script. | "studies of general sign frequencies cannot reliably distinguish scripts from non-scripts" | The negative result that limits every histogram-based argument. |
| F2261-66 | S2261-29: pseudo-Kufic is imitation Arabic used decoratively in a non-Arabic context. | "imitations of the Arabic script… made in a non-Arabic context" | Script-shape as prestige; a documented decorative use of writing-forms. |
| F2261-67 | S2261-30: real letters can be used non-linguistically ("nonsense Hebrew"). | "the use of actual Hebrew letters in ways that do not represent actual language may be called 'nonsense Hebrew'" | Separates glyph identity from glyph use. |
| F2261-68 | S2261-31: pseudo-runes imitate runes without linguistic content; cipher runes have readings. | "rune-looking pseudo-symbols of no meaning, probably due to the creator not knowing runic" | A documented mechanism for accidental pseudo-script. |
| F2261-69 | S2261-32: a "foreign" script can be readable Latin in disguise. | "Faux Hebrew is a Latin script typeface that mimics the calligraphic curves and large serif of Hebrew characters" | Unreadability to an outsider is not evidence of non-writing. |
| F2261-70 | S2261-33: glossolalia is phonologically structured but has no unit-concept relation. | "meaningless but phonologically structured human utterance, believed by the speaker to be a real language" | The spoken model of structured non-language, with Samarin's criteria. |
| F2261-71 | S2261-5: Hélène Smith's "Martian" shares French phonemes, graphemes and syntax. | "The Martian phonemes are completely contained within the French phoneme inventory… Syntax is exactly the same as in French" | A published test for a reskinned native language. |
| F2261-72 | S2261-25: Tengwar's shapes are generated by place and manner features. | "Doubling the bow turns the voiceless consonant into a voiced one. Raising the stem above the line turns it into the corresponding fricative" | A generative shape→sound rule, the opposite of an arbitrary inventory. |
| F2261-73 | S2261-25: Tengwar needs a per-language mode; vowels attach either side. | "every specific language written in Tengwar requires a specific orthography" | A published mapping is mode-relative and therefore falsifiable. |
| F2261-74 | S2261-26: Tolkien's purpose was the languages, the stories their setting. | "The invention of languages is the foundation. The 'stories' were made rather to provide a world for the languages than the reverse" | A designer's stated purpose, dated in a letter. |
| F2261-75 | S2261-27: Klingon glyphs were set dressing, mapped to sounds later and informally. | "in the original series and next generation movies and shows Okuda just used the characters randomly, for effect" | A documented pseudo-script later given a mapping without changing shapes. |
| F2261-76 | S2261-28: the pIqaD glyphs were designed for the film from hull markings and Tibetan. | "the symbols… are merely decorative graphic elements, designed to emulate real writing and create an appropriate atmosphere" | Design provenance and motive for a decorative script. |
| F2261-77 | S2261-28: the Klingon lexicon hides English and Yiddish puns. | "the word for 'pair' is chang'eng… 'torture' is joy; 'hangover' is 'uH, and the word for 'fish' is ghotI'" | A foreign-looking lexicon built from the makers' own languages. |
| F2261-78 | S2261-34: decipherment's precondition is a bilingual or a virtual bilingual. | "one basic criterion for a feasible decipherment of an unknown script/language: securing bilingual inscriptions" | The practical precondition the eyes lack. |
| F2261-79 | S2261-35: an exhibition of invented characters was closed as suspected subversion. | "was shut down by the authorities who, being unable to read it, assumed it carried a subversive message" | Illegibility is read as concealment by institutions, not only by scholars. |
| F2261-80 | S2261-10: translation theory treats the Codex as untranslatability made into meaning. | "the Codex is significant for its presentation of untranslatedness as meaning" | A framework in which "no decode" is the intended outcome. |
| F2261-81 | S2261-36: readers' consensus in 2013 was that the text does encode a language. | "Most 'readers' agree that it does translate into actual language rather than gibberish" | The community belief the maker denies; a documented prior, not evidence. |
| F2261-82 | S2261-37: the Byblos script's common name is "pseudo-hieroglyphic". | "also known as the Byblos syllabary, Pseudo-hieroglyphic script, Proto-Byblian" | In this literature "pseudo" can mean "resembling", not "fake" — the term is not a verdict. |
| F2261-83 | S2261-37: the Byblos corpus is judged too small for internal decipherment. | "The corpus of inscriptions is generally considered far too small to permit a systematic decipherment on the basis of an internal analysis of the texts" | A published corpus-adequacy criterion, stated by the field rather than by a sceptic. |
| F2261-84 | S2261-37: the Byblos sign count falls from 114 to about 90 when variants are merged. | "Garbini has noted that the latter number probably is too high… Taking these variants into account would reduce the total number of signs" | Count-dependence again, in a second corpus. |
| F2261-85 | S2261-37: a 2024 review rejects a decipherment as unfalsifiable. | "none of the steps taken were falsifiable, meaning that the Woudhuizen/Best translations were therefore scientifically inadequate" | Falsifiability named explicitly as the standard for a decipherment. |
| F2261-86 | S2261-38: the Phaistos Disc's status as a script is itself uncertain. | "While it is not clear that it is a script, most attempted decipherments assume that it is" | Even the object's category can be the open question, as with the eyes. |
| F2261-87 | S2261-38: a decipherment without external confirmation is unlikely to be accepted. | "Any decipherment without external confirmation, such as successful comparison to other inscriptions, is unlikely to be accepted as conclusive" | The external-confirmation rule, stated for a single-object corpus. |
| F2261-88 | S2261-39: Phaistos has incompatible published readings in Greek, Luwian, Hittite, Egyptian, Semitic and ideographic. | "several scholars have argued… Greek"; "Luwian"; "Hittite"; "Egyptian"; "Semitic"; "Ideographic" | A short corpus can host many incompatible "solutions"; a documented base rate for claimed readings. |
| F2261-89 | S2261-41: KLI *pIqaD* is 26 letters in one-to-one sound correspondence plus ten digits. | "twenty-six letters with a one-to-one grapheme-phoneme correspondence… also includes ten digits" | A clean case of a small inventory with a published mapping. |
| F2261-90 | S2261-41: Unicode refused *pIqaD* because almost nobody wrote in it. | "research showed almost no use of the script for communication, and the vast majority of the people who did use Klingon employed the Latin alphabet" | A behavioural test of script status: use, not design. |
| F2261-91 | S2261-42: invented scripts include forgeries and "revealed" scripts. | "Frenchman George Psalmanazar invented a purported 'Formosan' alphabet to further his fraudulent claims" | Motive classes for an invented script, from fraud to revelation. |
| F2261-92 | S2261-40: the fictional decipherment turns on a periodic table as Rosetta stone. | "they find a 'Rosetta Stone': the periodic table of the elements" | Fiction supplies the bilingual that reality withholds. |
| F2261-93 | S2261-40: critics call that premise an ideological sleight-of-hand. | "the extinct Martian civilization closely resembles the [then-]contemporary US" | Names the hidden assumption in every "science is universal" decipherment story. |
| F2261-94 | S2261-43: writing is defined as notation of spoken language, with a broader semasiographic sense. | "writing is a visual and tactile notation of a spoken language"; "also includes semasiography" | The definitional fork the eyes sit on. |
| F2261-95 | S2261-44: proto-writing communicates limited information without recording language. | "visible marks communicating limited information… indicate ownership or other information, but do not record any language" | A named intermediate category, neither ornament nor script. |
| F2261-96 | S2261-45: Borges's invented world has a language without nouns and an encyclopedia. | "One of the imagined language families of Tlön lacks nouns" | Fiction designs grammars as thought experiments; the encyclopedia frame is the one the Codex borrows. |
| F2261-97 | S2261-46: Linear A's sound values are largely known while its language is not. | "researchers are reasonably confident in the approximate sound values of most syllabic signs… the language thus is sometimes described as" unknown | A third state between "decoded" and "opaque": transliterated but not understood. |
| F2261-98 | S2261-46: the transfer of values between related scripts is a named principle. | "the homomorphy-homophony principle which states that in related writing systems, signs with similar forms will generally have similar phonetic values" | A published rule for borrowing values — it needs a *related* script, which the eyes do not have. |
| F2261-99 | S2261-47: rongorongo's decipherment faces three named obstacles. | "the small number of remaining texts, the lack of context such as illustrations in which to interpret them, and the poor attestation of the Old Rapa Nui language" | A checklist of the resources a decipherment consumes; the eyes have the middle one and lack the others. |
| F2261-100 | S2261-47: the prevailing view is that rongorongo is not true writing. | "the majority… have taken the line that rongorongo was not true writing but proto-writing… an ideographic- and rebus-based mnemonic device" | A whole corpus can be reclassified rather than decoded. |
| F2261-101 | S2261-48: a claimed structural rule failed a published count. | "only 63 out of the 113 sequences on the staff fully obey the triad structure" | A pattern claim that survives only at a 56% rate is not a law; a base rate for structural claims. |
| F2261-102 | S2261-48: an automated search could not replicate the claimed parallels. | "Sproat… automated the search for string matches between the texts and found that the staff stood alone" | Replication by an independent method is a published requirement. |
| F2261-103 | S2261-49: Ugaritic's own letter order ("abgd") is used as evidence for other scripts. | "Cartwright uses comparisons (MISS.A 2 + Ugaritic alphabet) and (abgd + Tay 19) as new evidence" | A script's internal order is itself a structural fingerprint. |
| F2261-104 | S2261-50: Enochian is a 21-letter revealed script with a claimed translation. | "said by its originators to have been received from angels"; "48 poetic verses with English translation" | The receiver supplies the bilingual himself — an authored decode inside the source. |
| F2261-105 | S2261-50: a linguist finds nothing extraordinary in Enochian. | "Linguist Donald Laycock… argues against any extraordinary features" | An author-claimed language can be checked and found ordinary. |
| F2261-106 | S2261-51: an asemic painter worked as a cryptologist. | "the work recalls his experience as a cryptologist at the Pentagon" | Asemic mark-making and code-making are neighbouring practices, not opposites. |
| F2261-107 | S2261-52: an asemic artist published a 500-page book of illegible writing. | "Dermisache published her first 500-page book in 1966–1967" | Illegible writing at book scale exists as an art form, not only as a puzzle. |
| F2261-108 | S2261-53: Dongba glyphs are mnemonic and vary in meaning by author. | "largely a mnemonic system, and cannot by itself represent the Naxi language; different authors may use the same glyphs with different meanings" | Documented: glyph-to-meaning can be author-dependent and still functional. |
| F2261-109 | S2261-46: the whole Linear A corpus typesets to under two pages, and its texts are lists. | "the entire Linear A corpus takes up only 1.84 pages of letter paper when typeset"; "many are lists where each entry consists of a toponym or personal name followed by a logogram and then a numeral" | A vivid corpus-size comparison, and a record-format rather than prose format. |
| F2261-110 | S2261-46: the route to Linear B was a systematic relation between variant sign pairs. | "similar to the method used by Alice Kober which led to the decipherment of Linear B" | Names the structural technique: variant pairs imply phonological contrast, no crib needed. |
| F2261-111 | S2261-48: statistics computed on a poor transcription reversed a conclusion. | "Butinov and Knorozov had used Barthel's preliminary encoding, which… Pozdniakov… noted was inappropriate for statistical analysis" | Transcription quality can invert a statistical verdict; a warning for any eye transcription. |
| F2261-112 | S2261-48: allograph merging cut the rongorongo inventory from ~600 to 52 glyphs. | "52 glyphs accounted for 99.7% of the corpus" | Inventory size is a function of merging decisions, a third documented case. |
| F2261-113 | S2261-50: Enochian's 21 glyphs were mapped onto 22 Latin letters by the receiver. | "Dee mapped these letters of the 'Adamical alphabet' onto 22 of the letters of the English alphabet" | A published, checkable glyph→letter mapping for a revealed script. |
| F2261-114 | S2261-50: Enochian's phonology is judged thoroughly English. | "The phonology of Enochian is 'thoroughly English'" | The reskin result again, in a revealed script. |
| F2261-115 | S2261-50: Laycock supplies a hand-runnable null for "Enochian-looking" text. | "taking, for example, every tenth letter on this page, and dividing the string of letters into words. The 'text' created will tend to look rather like Enochian" | A published demonstration that word-shape alone cannot establish a language. |
| F2261-116 | S2261-50: the 49 letter-tables are untranslated while the 48 Calls carry translations. | "Dee and Kelley said the angels never translated the texts in this book"; "48 poetic verses with English translations" | Half the corpus is a claimed bilingual; a decode that depends on it is self-certified. |
| F2261-117 | S2261-51: a curator defends asemic marks as ordered by personal, uncodified rules. | "the art lies not so much in the finesse of the individual mark, but in the orchestration of a previously uncodified set of personal 'rules' about where to act and where not" | The art-critical statement of authored order without a decodable system. |
| F2261-118 | S2261-53: a living mnemonic script's glyph count is fluid and its texts personalised. | "There are about a thousand glyphs, but this number is fluid as new glyphs are coined… texts are often personalized by the author's unique use of symbols" | A real culture where the inventory and the readings vary by author. |
| F2261-119 | S2261-53: Dongba was a ritual prompt, with a syllabary used for records. | "The script was originally used as a prompt for the recitation of ritual texts. For inventories, contracts, and letters, the geba script was used" | Two scripts for two jobs: a mnemonic one for ritual, a syllabic one for records. |
| F2261-120 | S2261-54: Hildegard's invented alphabet has 23 letters covering the Latin letters. | "Hildegard used an alphabet of 23 letters denominated litterae ignotae"; "covers the same letters as the contemporary Latin alphabet rather than any peculiar sounds" | A documented case where an invented script is a straight substitution alphabet. |
| F2261-121 | S2261-54: the language is a relexified Latin with no independent grammar. | "it appears to be a partial relexification of Latin… a code or language formed by substituting new vocabulary into an existing grammar" | A claimed sacred language that is the author's own language with new words. |
| F2261-122 | S2261-54: the glossary is ordered by a scala naturae and lacks verbs and function words. | "The glossary is in a hierarchical order (scala naturae)… Lacking are most adjectives, numbers, and grammatical terms, as well as any verbs" | A word list can look systematic (ordered) while being unusable as a language. |
| F2261-123 | S2261-55: a claim is judged on its own evidence, not on later support. | "A problematic paper that cannot stand on its own does not become unproblematic even if subsequent research were to show the conclusions to be correct" | Sets the unit of evidential judgement: the argument as published. |
| F2261-124 | S2261-55: the statistical demand is a corpus of real non-linguistic systems to compare against. | "electronic corpora do not exist on which one could carry out the kinds of statistical tests… there is no such set of corpora" | Statistics need a matched baseline of actual non-scripts; this is what an asemic control corpus would provide. |
| F2261-125 | S2261-55: sign counts of non-linguistic systems are far below script inventories. | "the number of distinct signs in the systems he examines is 44, 'a far cry from the 400 or so signs in the Indus script'" | A published gap in inventory size, offered as the discriminating quantity. |
| F2261-126 | S2261-56: the maker answered a 2006 interview request but never the questions. | "It was the last I heard from him. For whatever reason, Serafini did not answer any of the questions I sent" | A documented refusal: the maker's silence is itself part of the record. |
| F2261-127 | S2261-56: a novelist's description of the intended effect is "hover on the verge of scrutability". | "it's probably meant to hover on the verge of scrutability, to constantly hold forth the possibility of being read but stay resistant at the same time" | An independent reader states the design target the maker implies. |
| F2261-128 | S2261-56: the same reader calls it "a really really elaborate inkblot". | "You could see this as a really really elaborate inkblot… it teasingly asks to be read and then refuses" | The Rorschach comparison recurs from three unconnected readers (maker, critic, novelist). |
| F2261-129 | S2261-56: Calvino's preface treats the script as possibly very like ours. | "the writing… could have developed very similarly to ours in a linguistic forum that is unknown to us, without being altogether unknowable" | A published argument that resemblance is not evidence of relation. |
| F2261-130 | S2261-56: the in-book Rosetta-stone drawing translates the hieroglyphs, not the script. | "The image is concerned with the translation of the hieroglyphics, not the Serafinian script" | The bait image is internally consistent and still leads nowhere. |
| F2261-131 | S2261-57: a corpus holding every possible text conveys nothing without selection. | "all books are functionally totally useless to the reader, as any correct, legible text that can exist occurs due to pure chance" | The limiting case: possibility is not information; a decode needs selection, not just fit. |

## Ideas (I2261-n) — none was run

Costs are rough agent-hours. All are stated against published structure or against the record, none against raw input.

| ID | hypothesis | prediction | cost |
| --- | --- | --- | --- |
| I2261-1 | **Asemic null model.** Build a generator using only documented asemic devices (restricted ornament variants, one unique token per "page", repeated sequences without repeated words, natural-looking glyph frequency, template headers) and ask whether the record's published statistics separate it from the eyes. | If it matches, those statistics are not evidence of a cipher; if it does not, the mismatch names a property to explain. | 3–4 |
| I2261-2 | **Mode requirement.** Any proposed eye decode must publish a mode (glyph→value rule, orthography, direction, diacritic convention) and predict values at held-out sites before those sites are read. | Decodes that cannot state a mode are unfalsifiable; the requirement itself costs nothing and can be adopted as bookkeeping. | 0.5 |
| I2261-3 | **Singleton-curve test.** In a language, glyph types used once are a small minority of types; in a pseudo-text, singletons can be functional (Stanley: pre-dash identifiers). Predict a slope difference between a decoded eye plaintext and a pseudo-text model. | A proposed decode whose rare-glyph distribution matches the pseudo-text model is suspect. | 1.5 (partly covered: the record's rare-glyph and inventory work) |
| I2261-4 | **Scoped-subsystem test.** The Codex has exactly one decodable subsystem (the page numerals). Look for a *scoped* rule in the eyes' header/c0 region whose predictions fail in the bodies. | A design signature (numerals, headings, ordering) rather than a message; a rule that holds only at the edges is evidence for authorship, not for a cipher. | 2 (overlaps the record's header/c0 work) |
| I2261-5 | **Template-frame versus copy.** Derzhanski's header formulae and Stanley's templates show that shared openings can arise from a slot grammar with no shared plaintext. Ask whether the eyes' shared opening branches are equally compatible with a frame grammar. | If a frame grammar fits, the opening equality is not evidence of copied plaintext. | 2 (the opening geometry is in the record; the frame-generator alternative is the new part) |
| I2261-6 | **Intra-word iteration criterion.** Pseudo-texts show glyph iteration inside words at rates no phonetic script shows (Derzhanski: "up to six times altogether"); the eyes' published no-adjacent-repeat property is the opposite. Formalise both as one statistic and apply it to any candidate plaintext. | A plaintext that needs repeated letters at pseudo-text rates is not a plaintext. | 1 (partly covered by the no-double work) |
| I2261-7 | **Reading-effort stopping rule.** Manca's "achieving/striving" and Schwenger's "invites and withstands" predict that human readers will report near-readability on asemic controls. Pre-register how many readers, for how long, on matched asemic controls before calling any continuation "readable". | Readable-looking output is cheap; the control sets the bar. | 1 (process, no computation) |
| I2261-8 | **Genre-signal audit.** List the document-genre cues in the eyes' presentation (page grid, rows, nine bodies, fixed lengths) the way Tianshu's four volumes signal four genres, and ask whether the cues are consistent with one text or with a set of document types. | If the cues vary by body, the corpus may be a shelf, not a book — which changes what "one plaintext" means. | 1.5 (uses published descriptions only; no glyph counting) |
| I2261-9 | **Incompatible-solutions census.** Catalogue every published eye reading and score each against three published failure modes: inconsistent transliteration (same glyph, same context, different value), unfalsifiable steps, and no external confirmation. | A reading that fails all three is not a decipherment, whatever its language score. | 2 h (the record's claimed-solution history is the input; this adds only the scoring scheme) |
| I2261-10 | **Replication test for structural claims.** For every eye "pattern" the record uses, re-derive it with a second, independent method and report the fraction of cases that obey it (the rongorongo triad claim obeyed 63/113). | A claim that holds on a bare majority is a description, not a law. | 2 h (the record already holds the claims; this adds the re-derivation and the fraction) |

## Found, not read

| candidate | route | why not read |
| --- | --- | --- |
| Melka & Stanley, "Performance of Seraphinian in reference to some statistical tests", *Writing Systems Research* 4(2), 2012 | Taylor & Francis | paywalled; abstract and Manca's summary read (F2261-19) |
| Peter Schwenger, *Asemic: The Art of Writing*, Minnesota, 2019 | UMN Press page | book; only the publisher page, two reviews and the author's 2001 essay read |
| Douglas Hofstadter, "Stuff and Nonsense", *Metamagical Themas*, 1985 | cited by Manca | book chapter, not online |
| "Pseudo-Languages: A Conversation with Wenda Gu, Xu Bing, and Jonathan Hay", *Art Journal* 58(3), 1999 | JSTOR | paywalled |
| John Cayley, "Writing (Under-) Sky", in *A Book of the Book*, 2000 | cited everywhere | not online; the Hanshan Tang description by the same author read instead |
| Benedek Láng, *A Rohonc Codex* monograph, 2011 | cited by Wikipedia | book; the record already holds S2158-28 on the same case |
| Mäder, *Ist die Donauschrift Schrift?*, 2019 | centre-for-decipherment.ch | only the one-page front matter serves; findings used through S2261-21 |
| Marco Ponzi, "Neural-Network transliteration of the Codex Seraphinianus", Medium, 2023 | medium.com | 403; its three findings are quoted through Manca (F2261-46 area) |
| Tim Gaze / Michael Jacobson, "On asemic writing", *Asymptote*, 2013 | asymptotejournal.com | 403 |
| Smithsonian, "A 360-Page Book That No One's Ever Been Able to Read", 2013 | smithsonianmag.com | 403 |
| Omniglot Tengwar and Klingon pages | omniglot.com | 404 |
| Software Heritage archived-origin long tail | see `GATHER_2258` NEXT | not needed: more than eight bodies were read |

## Limits

- **No tests.** Nothing here evaluates any formula, statistic or model. The criteria table is a reading of what
  published sources claim; it is not a measurement of the eyes and supplies no family exclusion.
- **Third-party summaries of makers.** Serafini's Oxford statement survives only as attendee notes (Prodi 2009) quoted
  by Stanley; the Wired interview was read through Open Culture and Vulture, not the original Italian page (404). Where
  a quote reaches me through a secondary body, the secondary body is the source row.
- **Books not read.** Schwenger's book, Hofstadter's chapter, Láng's monograph, Mäder's book and Melka & Stanley's
  article are recorded as found-not-read; no claim here rests on their full text.
- **Two inventory counts.** Faucher's counts are his own hand count of a printed edition and are not independently
  replicated here; they are quoted as a published example of count-dependence, not as a fact about the Codex.
- **The archaeology is contested.** FSW and Rao disagree about the same corpus; both are recorded, and neither is
  treated as settled. The criteria table marks where each side's objection bites (C1/C3/C12).
- **The eyes were not touched.** No eye file, glyph, count or statistic was opened, and no claim in this note is about
  the eyes' content; the "what it would say" column is words only.

## Receipts

`results/gather_2261_20261202/SOURCES.tsv` (URL, fetch date, HTTP status, short quote, saved file), `NOTES.md` (the
fetched-file list and refusals). Pages are kept under the ignored `generated/gather_2261/pages/` (17 MiB after
conversion); no bulk page is committed.
