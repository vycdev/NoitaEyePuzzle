# Check of GATHER_2143 (Codex checker, GPT-6, 2026-12-02 16:02:00–16:16:58 UTC)

## Summary

The note is broadly reliable. Forty-one of 43 Information rows are confirmed, and two need narrower wording.

Biermann's 29/382 coincidence count compares lines ten apart across the text. The 10/141 count uses a fifteen-line offset.

The Animal Well video clue points to the blue bird. A separate Picross hint identifies the nonogram used to construct the second key.

Bellaso's real one-step clock hold, Ritter's read-then-swap order and Bayer–Diaconis's forward-riffle bound all check out.

The 32-step Animal Well route is present in the dated mirror. The original publication and first-solver dates remain unverified.

The strongest of the three conditional ideas is the common card-order restriction on genuine copy maps. It earns 3/5.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 43 | 43 | 41 | 2 | 0 | 0 | 0 | 1 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 3 | 3 | 3 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 39 | 39 | 4 |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2143-1 | Trithemius and the two Bellaso editions | CONFIRMED · ALREADY KNOWN in part | S2143-1 §2 and Fig. 2 give a 24-letter table stepped one row per letter. §§3–4 and Figs. 1 and 3 show 22 separate 1552 selectors and 11 paired rows in 1553. The general attribution of reciprocal tables to Bellaso and progressive tables to Trithemius was already recorded. The historical selector counts and edition comparison are additions. [Step 958 BE/TR](../MARATHON64_20261103.md#frozen-proposals-and-historical-scope) |
| F2143-2 | Bigram ICs, lag peaks and joint score | PARTLY | S2143-2 §4.1 prints all four ICs in the stated order. Table 3 in §4.3.3 uses offsets of 10 and 15 lines across the available aligned pairs. It gives 29/382 = .075916 and 10/141 = .070922. The first figure is described ambiguously as coming from ten printed lines. §4.3.4 sums over 11⁴ = 14,641 alphabet sequences with the key-corpus weight and both plaintext quadgram weights. |
| F2143-3 | Same-row doubles and editorial reductions | CONFIRMED | S2143-2 §4.2 reports two doubles in 549 within-group bigrams. Recounted as 0.3643% versus the paper's 3.0% period-text comparison, about 8.24 times as high. §2.2 n. 2 distinguishes advice for terzo modo from the requirement for quarto modo. |
| F2143-4 | Homophones, divider and frequency | CONFIRMED | S2143-2 §§2.4.1–2.4.2 give three alternatives for the divider and advance the alphabet after a word. §4.4.1 uses a one-alphabet illustration of the scoring calculation. Two choices for e times three for divider y give six spellings of pery, and .0012 ÷ 6 = .0002. |
| F2143-5 | Bellaso word-initial autokey | CONFIRMED | S2143-3, IOVE table instructions. The worked passage starts aue in the first alphabet, then uses a for maria, m for gratia and g for piena. [1564 facsimile OCR](https://archive.org/download/ilveromododiscri00bell/ilveromododiscri00bell_djvu.txt) |
| F2143-6 | Bellaso challenges 1 and 2 | CONFIRMED | S2143-4 shows DABAD under the proportione passage, with ten alphabets changing by word and hidden x divisions. For #2, the 11-letter SDARGBFSTRS has equal ends and seeded equinotiale. The alignment shows five phases. |
| F2143-7 | Two five-row entry rules | CONFIRMED | S2143-5 explains that #3 uses the group's first ciphertext letter to select a row. In #4 the preceding group's final plaintext letter selects the row. The displayed alignments distinguish both rules and mark two anomalous #3 selectors. |
| F2143-8 | A hidden x holds the #5 row | CONFIRMED | S2143-6, Biermann's 30 March 2016 comment. The text says “the next word starts with the same key”. Its numbered alignment repeats a row number at the x-to-next-letter transitions. |
| F2143-9 | Five-position repeat as a #6 crib lead | CONFIRMED | S2143-7 describes the four-letter repeat separated by five positions, consequentemente, reciprocal-pair deductions and the five distinct entry phases tried against the later distemperati group. |
| F2143-10 | Digram diagonal and #7 keyword | CONFIRMED | S2143-8 describes a mostly diagonal five-digram group. The crib altramente matches all five pairs, giving Gaffney some of the rows and columns. |
| F2143-11 | Porta BELLA / NROOP | CONFIRMED | S2143-9, Porta worked example. CASTV puts S and T on the two Ls. Both select ST, where L is paired with O. The page prints NROOP. |
| F2143-12 | Arthur Dee key fragments and 45-letter key | CONFIRMED | S2143-10 §2, Table 2 and Fig. 4. The dictionary guesses use compatible opposite halves. The authors join recurrent key fragments, extend with Latin hexagrams to 45 letters and verify the corresponding phrase on manuscript fol. 12v. |
| F2143-13 | Porta's caution and Viète's technique | CONFIRMED | S2143-11 §5 quotes Porta on the claim of infallibility. §4 and the translation of Dupuy 661 fols. 188–189 explain the triad and dyad reasoning, vowel identification and use of positions. Pesic labels the particular overlap procedure his interpretation. [Pesic, §§4–5 and appendix](https://static1.squarespace.com/static/549e4558e4b07c07777e8a60/t/5b3d50446d2a7346fadb5f73/1530744906150/Francois%2BViete%2C%2BFather%2Bof%2BModern%2BCryptanalysis.pdf#page=13) |
| F2143-14 | Devotional word lists and filler | CONFIRMED | S2143-12 pp. 124–125 assigns successive plaintext letters to successive columns of cover words. Between columns 8 and 9 it gives the choice cum omnibus or cum vniuersis, outside the letter-bearing columns. |
| F2143-15 | Ritter's single-table update order | CONFIRMED | S2143-13, Fig. 1 description and the single-table explanation. A plaintext value indexes the current substitution and produces the ciphertext value. The controller then swaps that entry with the entry selected by the second input. |
| F2143-16 | VMPC output before swap | CONFIRMED | S2143-14 Table 4 puts the state update in step 3, the output lookup in step 4, the n/s swap in step 5 and the n increment in step 6. |
| F2143-17 | Two-zero bias and revised VMPC estimate | CONFIRMED | S2143-15, original Theorem 2 and corrected Theorem 2 and Eq. (11). The conditioning is on internal clock i = 0. The original reports 2⁵⁴ bytes. The correction uses event mass 2⁻¹⁶ and relative bias about `2^(-7.98322)`. The revised byte exponent is 8 + 16 + 2 × 7.98322 = 39.96644. [Corrected paper, p. 8](https://eprint.iacr.org/2007/070.pdf#page=8) |
| F2143-18 | Literal tail in Ryabko's block variant | CONFIRMED | S2143-16 §3 says the first s letters of an n-letter block use FB and the remaining n−s go through the channel without coding. The Math-Net PDF link redirected to the article record, and its download button returned 403. The matching original Russian text is indexed in a document mirror. [Math-Net record](https://www.mathnet.ru/rus/ppi1458) · [Russian document mirror](https://ru.scribd.com/document/1041449696/ppi1458) |
| F2143-19 | Intermittent move-to-front | CONFIRMED | S2143-17 §3, report p. 6. It counts accesses separately for each item since its most recent move. On re-access the item is encoded at its current position and it physically moves on every τth access. [Princeton report, PDF p. 8](https://www.cs.princeton.edu/techreports/1985/004.pdf#page=8) |
| F2143-20 | Rivest's transpose rule | CONFIRMED | S2143-18, definition on printed p. 64 and asymptotic comparison in the analysis that follows. A head hit stays put. An interior hit swaps with its predecessor. Requested records are independent draws with fixed probabilities. |
| F2143-21 | Forward riffle support | CONFIRMED | S2143-19 §§2–3, Theorems 1 and 3. For a general a-shuffle the binomial coefficient vanishes at r > a. With the paper's displayed-order convention r is 1 plus the number of descents of the inverse. Fig. 2 illustrates the inverse shuffle. |
| F2143-22 | Jordan's trick and total variation | CONFIRMED | S2143-19 Table 2 prints 839 and 943 thousandths in the three-shuffle column for one and two guesses, respectively, in 1,000,000 trials per cell. Table 1 gives .334 at seven shuffles. |
| F2143-23 | Graham's five-bit card encoding | CONFIRMED | S2143-20 §8.3, printed pp. 128–129. A 32-card cycle uses five successive bits, two for suit and three for rank. Advancing one place shares the trailing four bits with the next card's leading four bits. |
| F2143-24 | Si Stebbins successor and cuts | CONFIRMED | S2143-21 Rules 1, 3 and 4 and Trick 1. Adding 3 cycles through all 13 ranks. The four-suit cycle returns simultaneously after 52 steps, and cyclic cuts preserve the successive-pair rule. Consecutive appearances of a rank are 13 positions apart. |
| F2143-25 | Tamariz's odd/even mirror display | CONFIRMED | S2143-22 p. 156, Fig. 76 and the following paragraph. After the specified transformation, odd mnemonic numbers mirror the following even numbers. The passage specifies out-faros or out-antifaros to make restoration easy. |
| F2143-26 | Aronson's permanent mnemonic number | CONFIRMED | S2143-23 p. 4 describes the number as a card's “secret identity” through changes of position. Appendix B starts JS, KC, 5C. JS and KC are black and KC and 5C are clubs. |
| F2143-27 | Rank-bin null probabilities | CONFIRMED | S2143-24 §1, Eq. (2). The classification uses the symbol's current stack number. Under the uniform independent null the probability for bin Aⱼ is its cardinality divided by the alphabet size. |
| F2143-28 | Sennaar script design | CONFIRMED | S2143-25, Moya's responses on artwork and language construction. He describes Kufic and Devanagari influences for the Bards and the Excel tables updated as the written detail changed. |
| F2143-29 | Sennaar notebook and plural systems | CONFIRMED | S2143-26, Putting the Mechanics into Words. The review describes all-or-nothing group confirmation and gives reduplication and a dedicated marker as different plural strategies. |
| F2143-30 | Authored Ancient lexicon and replays | CONFIRMED | S2143-27, Ingold's answer on designing the language. He gives “Person of knowledge” for God, the water/value example and reports longer inscriptions and new words on seventh or eighth replays. |
| F2143-31 | Inferring Ancient before UI suggestions | CONFIRMED | S2143-28, Translating Ancient and its pen-and-paper passage. The players grouped common components, including adjective/quality, and report reading some words for which the interface offered no translation. |
| F2143-32 | Recognition after one Heaven's Vault playthrough | CONFIRMED | S2143-29 reports 12 or 13 hours and recognition of some words and their component logic by the end. The opening describes one glyph associated with action and another with movement. |
| F2143-33 | Sethian design influences | CONFIRMED | S2143-30, An Original Language. The developer credits Chinese and American Sign Language, describes original grammar and vocabulary and explains that the computer operates in the lost language. |
| F2143-34 | Time to the journal-led Sethian ending | CONFIRMED | S2143-31 explicitly gives about an hour and a half for the ending that concludes the journal's story, then separately describes reaching the other ending with some external help. |
| F2143-35 | Hieroglyphika armour and movement | CONFIRMED | S2143-32 describes text-free effects and gives the example of heavy armour that “prevents you from moving diagonally”. This is a reviewer's gameplay example. |
| F2143-36 | The Riven schoolroom toy | CONFIRMED | S2143-33, School Room section. Match the displayed sign to the number of descent clicks and repeat for D'ni values 1 through 10. |
| F2143-37 | Quarter-turn rule in a 1997 thread | CONFIRMED | S2143-34, Bill Anderson's 9 November response. Turning signs 1–4 a quarter-turn counterclockwise multiplies them by five. Breaking up the rotated composite examples gives 15 + 1 = 16 and 20 + 1 = 21. The post is nine calendar days after the 31 October release date given by Cyan. [Cyan's Riven page](https://cyan.com/games/riven/) |
| F2143-38 | Riven's two forms of 25 and the watch slash | CONFIRMED | S2143-35, Numbering and Math, letters 1–2. Watson distinguishes rare single-sign 25 from positional 10 in base 25. He attributes the slash on Gehn's watch to accidental use of the old font. |
| F2143-39 | Prototype dome-code exclusion | CONFIRMED | S2143-35, Numbering and Math, letter 3, printed pp. 46–47. Watson checked the prototype's exclusion of 1 and 25 and says he could have missed exceptions in the Broderbund and Sunsoft versions. |
| F2143-40 | Animal Well route with incomplete fragments | CONFIRMED | S2143-36, What Do You Do With the Unicode Messages? It reports brute-forcing the remaining route and prints 32 direction tokens. The mirror displays 12 May 2024, three calendar days after the official 9 May release. The mirror supplies a displayed date and a reported solve, with first-solver time and original publication provenance unresolved. [Official release date](https://www.animalwell.net/) |
| F2143-41 | Animal Well video clue and second key | PARTLY | S2143-37, puzzles 1–2. The decoded instruction gives the email subject blue bird, which points back to the bird in the video. A separate Picross DS hint identifies the nonogram. The column-first, row-second conversion of clue numbers to letters is correct. The note compresses the two distinct clues into a single instruction pointing to the key. |
| F2143-42 | La-Mulana tablet progression | CONFIRMED | S2143-38 labels Tower of Ruin C-4 tablet #1, gives the second in Chamber of Birth D-1 and says the Shrine of the Mother F-3 tablet completes the translation after the other two. The walkthrough itself is labeled Wii. The wiki also corroborates three special tablets and identifies their parallel writing. [La-Mulanese wiki](https://lamulana-remake.fandom.com/wiki/La-Mulanese#Understanding_La-Mulanese) |
| F2143-43 | A wrong Ancient reading can misidentify an object's use | CONFIRMED | S2143-39, Ingold's glyph and narrative paragraphs. The combination of independently meaningful glyphs and the risk of misreading “what an artifact was for” are both explicit. |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | ---: | --- | --- |
| I2143-1 | Auxiliary clock holds after one hidden separator | NEW AND SOUND | I2141-3 proposed correlated holds in two components. Step 2106 checked full word resets and step 1842 checked one-step digit neighbours. This rule retains the deck and changes the relative phase of one observable auxiliary clock. [GATHER_2141](../gather/GATHER_2141.md#ideas) · [Eye facts, step 1842](../EYE_FACTS.md) · [Step 2106 word-reset result](../IDEAS.md#step-2106-pending-tier-1-rows) | 2 | With a fixed phase-to-glyph rule and one-to-one aligned genuine copies, relative phase stays constant until an unpaired separator. Each such event produces a signed one-step change modulo the phase width, reflected in the next observable arrow. Ordinary alignment gaps would need separate accounting. | Fix the observable phase rule on supplied synthetic copies. Mask the boundary cells of copies with one known separator disagreement. Compare predictions from a hold, an ordinary step and a full reset. About 2–3 hours. |
| I2143-2 | Shared swap partner avoids the union of next reads | NEW AND SOUND | The step 331 K0 guard uses a model-specific ejection from the read bank. The exact union here is across the readers scheduled for the next clock in all continuing bodies. Near the opening, a glyph fork from a common state requires distinct readers by injectivity. [Step 331 guard](../IDEAS.md) · [Eye facts 1–4](../EYE_FACTS.md#existing-record-collected-before-the-new-eye-measurements) | 2 | Under common initialization and a fixed reader chart, the preceding glyph sits at the same partner site in every continuing body after each swap. That site must avoid every next reader. At the first glyph fork, the common preswap layout gives distinct reader sites for the different glyphs, so at least two destinations are forbidden at the preceding swap. | Using supplied reader traces and labeled synthetic decks, constrain the shared stream on some bodies and check a held-out branch at the same clocks. Compare independent partners with the same no-double condition. A union-only pass is linear. Allow 1–2 hours for the supplied-trace comparison. |
| I2143-3 | Short forward riffles in one hidden order | NEW AND SOUND | Earlier work tests prepared-packet Gilbreath properties, a fixed word-driven riffle and how many labels copy transports must move. None of those tests bounds the rising sequences of multiple entrance maps under one unknown common order. Noncommutation can coexist with the bound. [GATHER_2136](../gather/GATHER_2136.md#ideas) · [Marathon 67 RF](../MARATHON67_20261103.md) · [Eye facts 34 and 41](../EYE_FACTS.md) | 3 | For a fixed common chart and k direct forward riffles, every genuine entrance map must admit at most 2ᵏ rising sequences. In the inverse of displayed-order notation, any observed subsequence with 2ᵏ or more descents rules that chart out. The same chart and direction convention must predict held-out maps. | On supplied-chart practice pairs, count descents of the partial inverse in increasing original-rank order against 2/4/8-run caps and free controls. About 1 hour. A common-order holdout adds roughly 2–4 hours. |

## Sources spot-check

I checked every numbered source, S2143-1 through S2143-39. Each led to a real substantive work, article, firsthand account or usable rendering of it. The four flagged rows below cover imprecise descriptions, an altered link and uncertain mirror provenance. The two versions in S2143-15 share a row as declared. The four Pelling/Biermann pages on the 1564 challenges contain distinct solutions. No counted row is a search-results page or a duplicate source row.

| # | passage located and any issue |
| --- | --- |
| S2143-1 | The proceedings URL leads to the correct volume. The publisher's standalone article furnished §§2–4 and Figs. 1–3. [Article PDF](https://ep.liu.se/ecp/171/007/ecp2020_171_007.pdf) |
| S2143-2 | Accepted manuscript, §§2–5, including Table 3, the quadgram objective and the recovered readings. |
| S2143-3 | Public facsimile record and OCR, including the IOVE example and the neighboring x-divider instructions. |
| S2143-4 | #1 and #2 alignments, palindrome, equal-ended crib and corrections. |
| S2143-5 | #3 selector table and #4 last-plaintext entry rule. |
| S2143-6 | The exact anchored Biermann comment contains the rows, alignment and Latin prayer. |
| S2143-7 | #6 crib sequence, all five longer-group phases and separate two-letter whole-word entries. |
| S2143-8 | **Flag.** The page gives several word guesses and a best match covering five digrams. Five is the number of matched pairs for altramente. The wording about candidate placements blurs the distinction between matched digrams and the number of trials. |
| S2143-9 | Porta's printed worked example, manuscript image and Neville's separate embedded-selector dispatch. |
| S2143-10 | Paper §2, Table 2 and Fig. 4 document the recovered Dee key. |
| S2143-11 | The author-hosted PDF is a scan. Indexed pages 13, 20 and 27 furnished the vowel rules, the Porta quotation and manuscript translation. |
| S2143-12 | Academia returned 403 to a direct request. The public text rendering includes pp. 124–125, the A-B-B-A table and the two fillers. |
| S2143-13 | Patent description, Fig. 1 and the preferred combiner/extractor operations. |
| S2143-14 | Żółtak's paper Tables 4–5, including the pre-swap lookup order. |
| S2143-15 | Direct PDF requests returned 403. I checked the 2005 full text in the web rendering and the indexed 2007 PDF p. 8, corroborated by the same author's dissertation §6.2.2. [Dissertation](https://lup.lub.lu.se/search/files/5437508/27883.pdf#page=154) |
| S2143-16 | **Flag.** The pinned PDF URL now redirects to the Math-Net bibliographic record and the PDF button returned 403. The Russian original is identifiable and the matching §§2–3 are readable in the indexed Scribd rendering linked under F2143-18. |
| S2143-17 | Princeton report is a scan. Its indexed page contains §3's intermittent rule. |
| S2143-18 | Author-hosted reprint pp. 63–67, transpose definition, fixed-probability model and cost comparison. |
| S2143-19 | Berkeley-hosted paper, forward and inverse figures, two tables and forward-shuffle support formula. |
| S2143-20 | UCSD timed out on a direct request. The indexed PDF furnished §8.3 and its exact code. |
| S2143-21 | The public transcription has Rules 1–4 and Trick 1. |
| S2143-22 | Scribd served a JavaScript challenge to a direct request. The public text rendering of the book has Fig. 76, p. 156 and the odd/even explanation. |
| S2143-23 | P. 4 and Appendix B. The entries at 33 and 34 also support the Sources row's extra same-rank example. |
| S2143-24 | Academia returned 403 to a direct request. Its text rendering contains the full rank-bin definition and Eq. (2). |
| S2143-25 | Moya's interview covers vocabulary, everyday scenes, visual conventions and tracking changes. |
| S2143-26 | The review gives the notebook mechanics and reports 10h of play. The separate recording description identifies 3:14:58 as its True Ending chapter and credits an advance key. [NeatPick walkthrough](https://www.youtube.com/watch?v=IxP48Axg6iw) |
| S2143-27 | The developer interview contains the composition examples and the replay account. |
| S2143-28 | The player report contains the pen-and-paper account, in-game suggestions and New Game Plus discussion. |
| S2143-29 | The PCWorld review contains the first-play duration and recognition statements. |
| S2143-30 | Developer's public Itch description covers original grammar, influences and the computer. |
| S2143-31 | Player article describes the two endings and gives the duration for the journal-led one. |
| S2143-32 | The review contains the armour example, ten levels and the few-hours campaign characterization. |
| S2143-33 | The direct transcription returned 403. Its public text rendering has Prima's 1997 copyright and the schoolroom passage. |
| S2143-34 | Google Groups preserves the dated Usenet replies, including the composite examples. The linked GDC Vault review and Cyan agree on 31 October. |
| S2143-35 | Public Watson compilation, Numbering and Math, letters 1–3. All three are signed by Watson of Cyan. |
| S2143-36 | **Flag.** The clinic-domain page really has the quoted guide and dated metadata. Its image URLs come from TechRaptor. The original article and publication time were unverified, so the mirror date alone cannot establish contemporaneous availability. |
| S2143-37 | The blog index includes the named solution post and its two clue paths. [Post permalink](https://animalwell.blogspot.com/2022/07/animal-well-day-of-devs-puzzle.html) |
| S2143-38 | **Flag.** Direct request returned 403, and the public GameFAQs rendering contained the passages. The URL is under the PC listing but the walkthrough heading explicitly says Wii. The linked mail describes parallel text and mentions “at least four scriptures”. The actual upgrade walkthrough and the wiki's mechanics page describe three paired monuments. [Xelpud mail #37](https://lamulana-remake.fandom.com/wiki/E-mails) |
| S2143-39 | Ingold's dated PlayStation Blog post has the glyph design, wrong-reading consequence and teaser. |

## Padding and counting

The numbered rows match all three reported totals, including the source split of 12 + 12 + 15 = 39. The source rows and the Information table sometimes summarize the same passages, as their separate functions imply. I counted **zero padded numbered items**. For example, the two VMPC items cover the encoder and a later probability result, and the three Riven numerals items cover the teaching device, a player derivation and the designer's symbol clarification. The access failures and missing documentation are outside the 43 Information rows.

I used the parent of the GATHER_2143 commit (`5f01e488d^`) to distinguish prior knowledge from later ledger entries. I searched the five requested record files and the gathering notes present at that point. The sole ALREADY KNOWN mark is partial and covers the general F2143-1 mechanisms. Earlier prepared riffles, word resets, move-to-front models, and de Bruijn read charts are related work with different predictions. The contextual Eye facts about body lengths, no neighbouring repeats and conditional copy maps were already in the published fact summary and are outside the Information count. [Eye facts](../EYE_FACTS.md#existing-record-collected-before-the-new-eye-measurements)

The original note's checkpoint arithmetic also holds. There are 42.580 seconds to the first awake reading and 1,005.849 measured awake seconds thereafter. Charging both gives 1,048.429 seconds, about 17 minutes 28 seconds. No proposed Eye test was run.

CHECK_SUMMARY step=2143 info=43 confirmed=41 partly=2 wrong=0 unreachable=0 notfact=0 known=1 ideas=3 new_sound=3 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=3 padded=0
