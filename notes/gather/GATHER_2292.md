# Gather 2292 — one pool of signs, many documents: how a codebook was built and allocated, and what that predicts about the first glyph (label 66)

Lane 2, step 2292, 2026-12-07 23:18 → 2026-12-08 (UTC), in six sessions (first 23:18–00:08, second
00:10–00:35, third 00:34–00:56, fourth 00:44–01:02 (the third and fourth overlap while the third closed out its commit), fifth 01:03–01:08, sixth (close-out) 01:07–01:16; see `results/gather_2292_20261208/CHECKPOINTS.txt`).
Mode: **gathering only**. No test, count,
formula, fit or arithmetic at the cipher's own scale was run; nothing was fitted to the eyes; no synthetic
packet was generated. Every number below is quoted from its source and used only as the source uses it.

Question. Step 2289 found one public setting in which every document's key is a *different subset of one
shared homophonic pool* (F2289-26) and read it as the mechanism behind the shared opening (I2289-4), against
the devise reading held from 2284 (I2284-1, I2284-3). The two make opposite predictions about whether the
head's labels recur in the bodies. No step had read **how such a pool was built, written down and allocated**.
This step reads that and nothing else, and states what the practice says about the first glyph (label 66).

Precision about "the head": the record's shared opening is nested, not a single long run - the first glyph
(label 66) is the one position all nine messages share, and the shared lengths beyond it are two across all
nine, then 5, 9, 20 and 24 within the forks (the replay and its commit are `notes/HEADERIN_20261126.md`,
`results/headerin_1827_20261126/STAGE0.json`). "The head" below means those shared positions, and a claim about
"the head's labels" applies to whichever of the nested runs is being compared.

---

## Stage 0 — screen of the record

`grep -il` over `notes/` for `nomenclator`, `codebook`, "shared pool", "one pool", "per-document", "subset",
"homophonic corpus", then the ten named bodies plus every other hit (2132, 2134, 2136, 2137, 2138, 2139,
2143, 2158, 2214, 2221, 2249, 2250, 2260, 2264, 2266, 2286, 2289). Titles were screened, not only links.

| body | what it holds on this question | verdict |
|---|---|---|
| 2132 | Copiale "83 different cipher letters" (S2132-37); a fixed pool of control glyphs as escape codes (I2132-1). A sign *inventory*, not a pool shared between documents. | no decision |
| 2134 | Alberti's disc and numeral slots; Hebern's purpose-built codebook and wheels; Bazeries on the Rossignol tables, explicitly "a nomenclator" (line 134). Composition only. | no decision |
| 2136 | Marks the 2022 Marburg key-design paper as *unvisited* (line 120); it is read at 2137. | no decision |
| 2137 | S2137-14 = the Marburg paper, read for key-layout periodicity (nulls interspersed every four entries). Allocation by letter-column, and multi-user keys, were not recorded. | partial — the body is held, this step's angle is new (S2292-2, ○) |
| 2138 | Marathon 92 on "one unknown step codebook"; Marathon 97 lists homophones and nomenclators as failing construction stages. Failures, not allocation. | no decision |
| 2143 | Viète and Porta nomenclator practice; Porta rejects "general infallible rules". No pool. | no decision |
| 2158 | Says the Marburg paper "was on 2136's unvisited list but subsequently read". | no decision |
| 2214 | Popham's flag codebook and its "Preparatory"/"finished" markers; Bazeries on digit grouping. A signal book, closed material. | no decision |
| 2221 | Murray's shutter telegraph: "the codebook and the station order". | no decision |
| 2249 | Language identification for short segments; **no hit** for any pool or codebook term. | no decision |
| 2250 | S2250-9 = the HistCiph RESOURCEFUL 2026 paper, read for plaintext entropy and unicity distance only. | no decision |
| 2260 | Ottoman codebook tradition: after 1855 "the alphabet was one but the numeric equivalents (voices) were more than one", with random blank numbers inserted; an 1881 register that gives a word no fixed number; the Chinese telegraph code. Nearest thing in the record to a pool, but stated per office and per register, with nothing on how a document's subset was drawn. | no decision |
| 2264 | Akkadian determinatives, Egyptian and other sign lists: inventories and mute subsets, not a code shared across documents. | no decision |
| 2266 | "per-document" appears in a calibration context, not a corpus rule. | no decision |
| 2286 | Marburg only as a place-name in TICOM headings. | no decision |
| 2289 | The shared-pool setting itself (F2289-26), its unreleased corpus and independent-key sibling (F2289-31, -33, -34), and I2289-4. States *that* the setting exists and predicts recurrence; says nothing about how the pool is built, sized or allocated. | partial |

**Gate not triggered.** No held body states how one pool was built and allocated across many documents, nor
records whether an opening's signs recur in the bodies. The closest (2260) is a per-office homophonic
alphabet with blanks, with no drawing rule and no opening question. The step proceeds.

---

## Stage 1 — the shared-pool setting's own allocation rule

Re-read of S2289-34, §2 and the §3.1–3.2 corpus description (○ held body; the *example* below was not in the
record). The paper states the rule in its own words:

> "... no code is ever assigned to more than one plaintext character."

and, one sentence earlier, that each key's share is "which subset of the shared pool is assigned to each plain-text
character" (the source's own line break).

and gives the worked example:

> "if the shared key pool for ’A’ ={1, 2, 3, 4}, then ciphertext a might use ’A’ ={1, 2, 3}, while ciphertext b uses
> ’A’ ={2, 3, 4}."

The generation sentence is: codes "were randomly assigned within a fixed, shared homophonic space. Each
individual key is unique, while representing a subset of a larger homophonic key space."

What the setting does **not** state, after reading §2–§4 in full:

- **no subset-size rule** — nothing says whether every document's subset is a fixed fraction of the pool, a
  random proper subset, or a minimal core plus extras;
- **no draw distribution** — nothing says subsets are drawn uniformly, and nothing says a document's subset is
  nested in another's;
- **no frequency-rank rule across documents** — frequency enters only through the plaintext (the paper says
  difficulty tracks "the consistency of the shared space", not per-document key complexity);
- **nothing about openings, salutations or markers** — the paper's corpora have "all spacing and punctuation
  removed", so there are no markers to allocate;
- **no per-letter pool sizes** — no key-statistics table appears anywhere in the paper, unlike its own sibling
  dataset card.

The citations the paper offers are `ChronoFidelius` (held as S2289-42, code read at 2289), the HistCorp
plaintext corpus (S2292-8, new, one row) and the HuggingFace collection (held at S2289-43/47). The generation
*procedure* citation is the authors' 2025 HistoCrypt paper — which is one of the two bodies 2289 could not
reach and which Stage 4 re-tries.

**Gate passed**: the allocation rule is stated in the source's own words, with quotation and link. The gap is
recorded as an information item rather than papered over: the setting that predicts head recurrence publishes
no drawing rule, so no *quantitative* prediction (how many head labels recur) can be sourced from it.

---

## Stage 2 — many-document codebooks in practice

Twelve bodies were read for composition and allocation only (a thirteenth, the DECODE corpus paper, was read only for its data model; a fourteenth, the Hungarian practice handbook, was added in the continuation). Chancery/register/chirograph/devise material (closed
after 2284), message-head and close studies (closed after 2283) and signal-procedure or check-group material
(closed after 2283) were avoided; nothing here is from those families.

**Thirty Years' War key collection (S2292-2, ○ re-read of S2137-14, §2 and §3, footnote 9).** 126 keys in one
archive, 93 analysed, 78 of them nomenclators, 82 with a homophonic part. Two statements matter and neither was
in the 2137 row:

> "In some cases there are different key users written on similar/equal keys."

and, as one of the four design flaws of a homophonic table:

> "each column consists of a fixed/same number of elements."

The table is a grid with a **column per plaintext letter** and rows of homophones, often with *equal* column
lengths, i.e. a rare letter gets as many signs as a common one. Nulls ("Literae mutae") are rows **inside the
same table**, and a row of symbols can be confined to one sub-cipher part. So the pool is written on one sheet
as letter-columns, and it is a pool several *users* can hold.

**Venice, 1596–1647 (S2292-3, new).** A 1645 reform key is described as "a dual alphabet ... two homophones per
letter beginning with the A encrypted with 105 and 115", with a vowel-sorted syllabary running 100–104 and "a
large number of nulls", and:

> "The cipher A 105–115 was used for many years even after the adoption of a new one in 1645."

The same body quotes Agostino Amadi on why princes wanted tables rather than polyalphabetic ciphers: a prince
wants "to know that one cipher has that meaning (word or letter) and not another one". Fixity of sign-to-meaning
across a correspondence is the stated *design goal*, not a side effect.

**Charles Quint, 1547 (S2292-4, new).** One letter, 125 distinct symbols: 50 "simple" and 75 "complex", where a
complex symbol is a root carrying a dot or hyphen — "there is at least one occurrence in the ciphertext of this
symbol with a dot or a hyphen around it"; 17 roots; 8 symbols appear once. The pool is therefore **generated by
composition** (root × mark), not by listing 125 unrelated shapes. A letter can therefore have signs that are
single-mark variants of one another, and a reader who tests exact equality undercounts the pool's structure.

**García de Toledo to Philip II, 1565 (S2292-5, new).** Two letters (a *duplicado* pair) in one key: figures
12–43 "laid out in plain alphabetical order, used inline inside otherwise-clear Spanish", "three figures for
each vowel and one for each consonant; no word or name codes occur", and "12–43 is exactly 32 values with
nothing to spare, which is why no nulls or code groups exist". The allocation is **class-based, not
frequency-based**: vowels (the frequent letters) get three signs each, every consonant one; the same code means
the same letter in both letters; the homophones are used unevenly because "the clerk had favourites". The
deposit is self-published supporting material for a submission, not peer-reviewed, and says so.

**Borromeo–Speciano, 1573–1575 (S2292-6, new).** One graphic-symbol key shared by two correspondents across at
least three documents: a 103-sign calibration slip, then 178- and 35-sign passages, 316 tokens in all, with
"multi-homophone vowels, three double-letter ligatures, five static nulls, and an active cancellation sign ())
that erases the preceding symbol". Two facts bear directly on a head: the nulls are positional — "the
secretaries inserted static null symbols in pairs at cipher boundaries" — and the opening is not enciphered at
all: "immediately following the opening sentence in clear text, Speciano encloses 35 cipher symbols". The 1573
letter likewise has "five cipher passages ... interwoven with clear Italian prose". Finally the cipher and the
hand share a graphic vocabulary: "the cipher glyph for t is itself visually identical to Renaissance cursive
u", and a secretary slipped into plaintext cursive mid-encipherment. Self-published Zenodo deposit, one author,
not peer-reviewed; it is explicit that the decipherment is his reading.

**Margarita de Parma's general cipher, 1566 (S2292-10, new).** The closest thing in the record to an
*allocation rule for classes inside one pool*. Cifrario E has six sections — a simple alphabet, two-letter
combinations, three-letter combinations, double consonants, null signs, and a vocabulary of whole words — and
its alphabet is **the same house layout as the 1565 Toledo key**: a–z without j, k, v, w, numbered ascending
from 12 to 43, "cada vocal está codificada con tres números diferentes, mientras que las consonantes están
representadas únicamente por un número". The decisive sentence is the class rule:

> "los números hasta el 100 (incluido) se utilizan para representar letras, sílabas o palabras completas. Si
> presentan un punto encima, hacen referencia a una letra; si no tienen ningún símbolo, representan sílabas; y
> cuando codifican una palabra completa, se escriben con una línea o vírgula encima."

One numeric pool, and a **mark above the number decides its class**. Markers are just as positional: "Cualquier
línea que empiece con una ·H· o cualquier otra parte de un renglón después de este símbolo se considera también
nula" — a line-initial sign makes everything after it null. And the cipher coexisted with a particular one:
"Cifrario E se utilizó desde mediados de 1565 hasta, al menos, mediados de 1567", while "Cifrario F" was used
concurrently and then exclusively, in both Italian and Spanish.

**Philip III's 1610 nomenclator, one pool and two secretaries (S2292-11, new).** The clearest case of one pool shared by two hands. One royal nomenclator is shared by two secretaries: "Prada used the same nomenclator and
preferred other homophones (na or 15 for a, 30 for e, 45/50 for i, 60/65 for o, 16 for c, 31 for q, xi for t) and
more codes", while "the two offices did not use every sign identically". The pool is mixed: letters as numbers
"with homophones for frequent letters: a = 10, 15, 20 ... e = 25, 35, 30; i = 40, 45, 50", a numeric syllabary
in consonant–vowel series, disguised syllables, single-sign codes, word codes of two or three letters and
numbers 98–257 for words and names, and modifiers — "a '+' above a sign doubles it ... a loop or tilde above a
sign makes it a null". Two features bear straight on a head. First, a **fixed closing formula recurs across
documents with the same groups**: the close glossed "y me avisareis de lo que se hiziere" is "enciphered in
thirteen groups", and a second letter "closes with the same thirteen groups, two of them in a different order".
Second, **headings are enciphered with the same pool**: 33 of one document's tokens are "in the heading", and a
heading reads "A‹7›teza" with a code sign inside it — while another letter's "opening is not in cipher" at all.
The twin encipherments of one letter use "different homophones (70/75, na/15, 30/35, R/S, 24/21)", spell some words out in one copy and code them in the other, and still read to the same text. One structural caveat: the cédulas put the address and the dorsal reseña on the last verso, so the head material is physically *outside* the cipher block - unlike the 1629 page, where the address formula stands at the head of the cipher page itself. Preprint, version 1, dated and
self-deposited, not peer-reviewed.

**A 1629 imperial order, where the opening is half code and half letters (S2292-13, new).** The single closest analogue to the eyes' head. The page is almost wholly cipher, but its salutation is clear - "The clear salutation and subscription are in a cursive chancery hand" - and immediately after it stands a cipher **opening group**: "a barred square, the numeral 15, '&', d, the numeral 20, i, e, followed by a clear 'A.'". Most of the archive's ciphered material is drafted "in which the signs are written over a clear text, so the key has never been in doubt", while this page "is a single page in signs throughout, apart from the clear address formula at the head and the clear subscription": the head is clear again. The two numerals are title codes of unknown value (20 "stands for a title or office before 'Herrn'"), while d, i, e are ordinary letter signs from the same key. The author's declared next step is to find "another letter in the same system that uses codes 15 and 20" - the codes belong to the key, so they recur wherever that formula is needed, and they never occur as body letters. The same page shows what its nulls are for: of sixteen null signs, eleven stand between two identical letters - "Placed this way they hide the doubled letters that would otherwise betray ss, rr and mm to a reader counting signs" - and five stand inside words or in the opening group. Preprint, v2, self-deposited, not peer-reviewed; the key table was read directly (23 letter rows - a to z without j and x, u/v merged - mostly one sign each, one null sign, one chancery-abbreviation group, a Sultan nomenclator entry, and the opening codes).

**A papal nuncio's 1625 cipher, one table across a year's despatches (S2292-14, new).** The scale case: the key is reconstructed from one letter and its contemporary Roman decipherment, then frozen and applied to the whole nunciature file - 143 cipher half-pages, about 173,000 digits - where it "reproduces the Roman decipherment for 94% of the two-digit groups" and decodes every block into Italian far closer to a language model than a shuffled-key control, "showing that one table" served the file. Every letter in the register is moreover "preceded by a clear page headed 'Di [place], dal Vescovo d'Aversa Nunzio, li [date]'" - a fixed heading formula in clear, varying only in place and date, exactly the kind of string a head could be. Its opening words are also what started the work: alignment began "from fourteen groups read by eye from the opening words", i.e. a predictable formula is the natural crib. His successor's cipher is a separate table filed separately, so the pool is bounded by the office-holder, not by the archive. Preprint, self-deposited, not peer-reviewed.

**The Spanish state ciphers, 1554–1559 (S2292-9, new).** An archival study of Joanna of Austria's regency
catalogues the ciphers and the letters that use them, and supplies the vocabulary the record has been missing:
keys are "cifras generales o particulares", and the study's aim is to "identificar las claves y asociarlas a las
cartas cifradas", i.e. to decide *which* key a ciphertext belongs to before reading it. One key, **Cifrario B**,
is indexed against dozens of documents across 1554–1559 sent by different people (Charles V to Joanna, Philip II
to Joanna, Joanna to the Council of Finance, with duplicates), and the reconstructed keys are described by their
user set and duration — "Cifrario mixto, usado entre 1554-1559 por Felipe II y Juana de Austria", "usado en 1556
por Felipe II, Juana de Austria y Duque D'Alba". A key document is "habitualmente del tamaño de un folio" with a
very small sign hand, and a reconstruction "nunca ofrece un cifrario completo" — the working key is often a
partial table, and identification proceeds from fragments.

**Gate passed**: three sourced statements about sharing (S2292-2's multi-user keys; S2292-6's one key over three
documents and two correspondents; S2292-9's Cifrario B with seven named users over five years and S2292-14's one table
across a nunciature's despatches; and S2292-21's one table used with a second correspondent over five years and
dozens of letters), plus sourced statements of fixed sign-to-meaning across documents (S2292-3,
S2292-5, S2292-11) and of the three ways an opening is handled (S2292-11, S2292-13, S2292-21).

**Keys allocated by recipient, and a defective key (S2292-16, new).** One 1678 correspondent used **five keys in three months** across fourteen letters, assigned by recipient - Key A to his steward and the prince, B to one official, C to the steward from 23 January, E and R to two others - and "the change is visible in the letters themselves": one key up to 18 January, another from 23 January. He complains that the key he left with his steward is "very awkward to write with, since many letters are missing from it", and sends a replacement, so a table can lack signs for some letters altogether. Allocation here is at the level of *which pool for which recipient*, not which signs for which letters.

**The rule was oral (S2292-15, new).** A study of French Renaissance cipher sources states the negative that reframes the whole question: cipher tables "did not document the way they were used, and neither did diplomatic instructions describe the way ciphers had to be employed", and for the one decision that matters here - "when a plain-text letter could be represented by two or three cipher-text characters, how was the cipher-text character chosen?" - "their concrete functioning stays unclear as it was probably explained orally before the correspondence or the embassy started". Ciphering tables also carried "no name and/or date on the verso or on the top", so matching a letter to its table is itself a historical problem. Practice "relied certainly on a subjective interpretation by each user", with many aspects common to the whole diplomatic society. The silence is explained in the same body as deliberate: this information "needed to remain secret. Otherwise it would help other countries to break the French ciphers". So the *drawing* rule a shared pool needs was, in this tradition, never written down - and deliberately so - which makes the 2026 setting's silence a mirror of the archive rather than an omission.
**A many-message archive, counted (S2292-19, new).** The peer-reviewed Vatican study is the only body read here
that had to *sort* hundreds of letters before reading any of them, and two of its findings bear on a head. First,
ciphertext is scarce and embedded: "about 1% of the material was actually encrypted", and cipher passages are
"mixed with letters written in cleartext". Second, one key is one file: a clustering algorithm on digit
frequencies puts transcripts together so that "all ciphertexts in a cluster represent plaintexts enciphered with
the same key", and "in most cases" this recovers "a one-to-one matching between the original Vatican collections
and the resulting clusters". Its scheme cards repeat the class rule from the other side of Europe - the
sixteenth-century F283 has "only the vowels ... two homophones" and no nulls, while the later ciphers are
"exclusively fixed-length homophonic, with deterministic parsing" and carry nomenclature codes "always followed
by a null" - and its recovered regular elements are syllables and prepositions as well as letters, so a table's
"letters" need not all be letters. One caution for the record's no-adjacent-repeat property: this system
removes one of a doubled pair before enciphering, so a ciphered stream can lack adjacent repeats without any
mute class being used, and the property alone does not show that nulls exist.

**A court's practice handbook, and the reserved header class (S2292-21, new).** The book the record had listed
as "found, not read" since the first session (OAPEN refused it with 403 twice) was reached on a third route - the
Open Research Library copy that OpenAIRE's index points at - and it answers the head question more directly than
anything else read. Three passages matter.

First, the table's composition is given as a five-part recipe with the allocation rule stated: "Three or four
different characters, that is, homophones assigned to each letter of the alphabet. More common letters are usually
assigned more characters than the less common ones." It then fixes the arithmetic of a mature table - "If one takes
two or three homophones for each letter, that makes up an alphabet of approximately one hundred characters. There
are usually no more than ten nullities, and the same number of letter pairs. Characters standing for syllables
usually number between 100 and 150, while a dictionary of code words could contain 300 items or more" - all of it
"one big or two smaller pages".

Second, and decisive here, careful practice gave the header **its own signs**:

> "The same goes for salutations, greetings, or the name of the addressee, all of which can be easily identified by
> traffic analysis. Assigning separate characters to these in the code table is a sign of cautious and wise
> behavior."

with the reason spelled out: such items sit "in a special place (at the end or beginning of the letter)", so a
codebreaker holding several letters gets an anchor. The same argument is applied to months ("A number of homophonic
tables assigned a special sign for the numbers and the names of the months") and the design conclusion is stated as
a paradox: "leaving certain parts open actually increases the level of security."

Third, the layout separates classes by sign type, and the book counts that as a *defect*: letters "always assigned
two-digit numbers, and nomenclatures three-digit ones" so the addressee "can quickly find the right category",
which "helps the codebreaker just as much, who will be able to differentiate between letters and nomenclatures just
by looking at them, and will soon leave the latter out of the frequency analysis." A head written as a formula
entry is therefore expected to be *visually separable* from body letters - and a cipherer who wanted to defeat that
would put head entries in the letters' own range.

The sharing side is §6.1-6.2: the key "was usually not more than a folded paper"; two copies were needed, "one for
the sender and one for the addressee", so "some keys have survived in several copies"; Rákóczi's envoy Pápai used
one table with the prince and with a second correspondent over five years and dozens of letters, and of three of
those letters "three of them begin with similar combinations of numbers" - a repeated opening in a shared table,
noted by the historian as a codebreaking aid. Carelessness is documented alongside the caution: nulls were
"place[d] ... at the beginning and end of each row" by "less diligent encoders", correspondents "were not careful to
use a clavis with one particular person only", and some letters mix ciphered and clear words inside one word.

**A key that assigned homophones by letter, not class, and a lazy clerk (S2292-20, new).** A 1649 French
prince's cipher is the counterexample to the class rule: "two homophones are assigned to each of the plaintext
letters L and R. All the other plaintext letters have only one homophone, which is not typical of contemporary
homophonic ciphers, where the vowels and the most frequent letters were usually assigned more than one cipher
symbol". The decipherer's reading of the usage is the second point: the near-total absence of the second sign
"may also indicate a 'lazy' use of the homophones, the person enciphering the letter almost always using only
one of the two homophones assigned to each letter". So a pool's extra signs can be *assigned and not used*, and
the draughtsman's habit, not the rule, can decide what the body looks like.

**A spy's cipher, four letters, one nomenclature, and a shift the writer never marked (S2292-25, new).** The
smallest many-document pool read here, and the only one where a rule makes the *written* code differ from the
table entry. A Portuguese spy in Dutch Brazil sent four enciphered letters; after capture a period decipherer,
Abraham de Pina, wrote a five-page statement giving the key and the content. The table is a letter range plus a
word list: "Plaintext letters are randomly coded with the first letter range below 504", words are banded by
initial letter, and "all four cipher letters that De Pina deciphered used the identical nomenclature". Homophony
is on words rather than letters ("Some plaintext words (14 times) and plaintext numbers (3 times) have two cipher
codes"), the order inside each band "appears to be random" so a code's size gives away nothing, and 16 of 472
codes carry a "#". De Pina's own rule is the part that bears on any shape-to-table comparison: the writer "almost
always uses one less than the one he points out, because 474 is 473 and 352 is 351", and only a code marked "#"
is read at face value. So the sign printed on the page is systematically one step off its table entry, by an
unmarked habit, and the decipherer's report shows the failure mode on the other side too: four codes stayed
unread because he "probably did not have the complete nomenclature at his disposal".

**A 1572 imperial key and a head buried in nulls (S2292-26, new).** The one body read here where the head formula is
enciphered *and* surrounded by mutes, with the key known. One key, "Cyffra nova ad Poloniam", serves at least five
letters over 1574–1575 (three from Maximilian's side, two from Chodkiewicz's, but the last two under a *different*
key of the same house). The alphabet is homophonic with about 80 symbols, drawn from "a mixture of astrological
signs, Greek letters, and esoteric symbols", with bigram and word symbols and at most two homophones each. The head
is not clear: the recipient's name in the first line and the date at the end are "hidden between nulls", and
"Having both copies of the original key helped to decrypt the first line of letters A and B, which contained a
multitude of null symbols". Latin words standing in clear inside the cipher turned out to be code words. This is
the direct counter-case to the clear-opening rule, and it shows what a ciphered head looks like in a real document:
ordinary letter signs, salted with a run of mutes, inside the same pool as the body.

**A clerk with two tables (S2292-27, new; the 2024 volume the record held for one paper only).** The last body read
is the one that complicates every recurrence count. Mary Stuart's letters contain a "large number of systematic
encryption errors", explained by concurrent keys: a secretary who "continues to rely on his memory rather than on
the cipher table to encipher the most frequent letters of the alphabet (e.g., i or e) ... may subconsciously recall
the symbol for that letter from the wrong cipher table", and because he is unaware of it "he repeats them
throughout the document he is currently enciphering". So a document written from one pool can carry a small,
systematic set of signs from a different, concurrent pool — the one documented process that puts a foreign sign
into a body, and it puts it there repeatedly rather than once.

**What the practice says, in one paragraph.** In every many-document system read, the table is one object with a
column per letter; the same sign means the same letter in every document that holds that table; homophone counts
are set by **class** (vowels more, consonants one), by a **fixed column length**, or by **measured frequency**
("More common letters are usually assigned more characters than the less common ones"), all three documented; spare capacity is spent on ligatures and nulls; a court distinguishes a **general** or **mixed**
cipher shared by a named group of users over years from **particular** ciphers tied to one correspondent; a key is allocated by
recipient and time, not by document type, and can lack signs for some letters; and the openings are handled separately from the body. Mostly they are simply **not enciphered** — clear prose in the Spanish and Italian courts, a fixed clear heading before every Roman letter. Where a head *is* enciphered it is a **reserved class**: the cautious rule is to give salutations, greetings, addressee names and dates "separate characters" in the table (S2292-21), and the documented examples are a fixed entry or code (1610, 1629) with, inside such a group, ordinary letter signs (1629's d, i, e). The class is marked, and marking it is a known weakness: a key that puts letters in two digits and nomenclature in three "helps the codebreaker just as much, who will be able to differentiate between letters and nomenclatures just by looking at them" (S2292-21). Nothing read shows an opening enciphered as running body text from the general letter columns; the one case of a
fully ciphered head (F2292-34, Mary Stuart's two volumes, "fully encrypted (even the address)") does not say which
signs its address used. The reason the head usually stays clear is functional rather than structural: the 1547 decipherers observe that "his concerns were encrypted while his public demonstration of goodwill ... was written in cleartext",
i.e. ceremonial text stays clear because it is not sensitive. Where a head does repeat across documents (S2292-21's three letters "begin with similar combinations of numbers", the 1610 thirteen-group close, the 1625 fixed heading), the repeat sits inside a formula the key supplies as a unit; a head that was instead running text would repeat only if the plaintext did. And the choice among a letter's several signs was rarely written down - it was usually taught orally and left to each user's judgement - but where a key did carry instructions they say to **alternate** the homophones rather than pick freely (S2292-18, Stage 3 cont.), and one documented clerk instead used a single sign for a letter almost always (S2292-20). Both are deterministic, so the practical question is which deterministic habit a draughtsman had, not whether his choice was random. One further caution from the key-design literature: a word or phrase entry can itself be homophonic - "exactly two adjacent numbers assigned to each word/phrase" - so a shared formula need not look identical in two documents, and identity across documents is evidence for a *fixed* entry, not for pool membership in general.

---

## Stage 3 — released-corpus documentation

Screened first, as required: S2289-42 (ChronoFidelius README and `encryption_dict` code — held, no new read),
S2289-43 (English HistCiph card, mean 2.98 homophones, min 1 max 5 — held), S2289-47 (datasets-server record and
PyPI JSON — held). None is re-counted.

New documentation: the corpus paper behind the released collection (S2292-7, ○ held as S2250-9 but read there
only for plaintext entropy and unicity distance; §3.2 and §4.2 were not in the record). It gives the formal
allocation rule and the mechanism:

> "For each plaintext character c ∈ Σ, a homophone set Hc ⊂ Γ3 ∪ Γ4 is sampled, where 1 ≤ |Hc| ≤ 5" (subscripts flattened by the PDF text layer)

with "each occurrence of c ... replaced by a randomly selected code from Hc with equal probability", keys
"generated independently for each text", drawn from "a global pool of 11,000", and the
mechanism behind the unequal sizes:

> "characters must exceed frequency thresholds within a text to receive additional homophones."

The reported ladder is the source's own: mean allocation 2.12 codes per character at 50 characters, rising
through 2.79 (100), 3.50 (200), 4.07 (400), 4.31 (600), 4.43 (800) to 4.50 at 1000; "frequently occurring
characters receive the maximum of 5 codes, while least frequent characters receive a single code"; ciphertext
entropy 99.46–99.80 % of log₂(11 000) ≈ 13.43 bits; and the sentence that separates this corpus from the paper
of Stage 1: "Because keys are generated independently, ciphertext entropy is not artificially constrained by
global code reuse."

So the released generator **is** a pool-construction rule (per-letter sets with 1–5 members, threshold-driven,
uniform draw inside a set) but it is applied per document, and no released path draws a *document subset* from a
pre-built pool. The one thing a pool builder would need — how a subset is chosen — is exactly what is missing.

---

## Stage 3 (cont.) — the released key database, and the usage rules that *were* written

Two bodies in the same DECODE / HistoCrypt line answer the two halves of the Stage 1 gap: how a pool is written
down at scale, and whether the drawing rule was ever written.

**Key design across 700 originals (S2292-17, new).** A survey of 700 original keys from four centuries
(the DECODE database then held 1,116 keys; 41 % transcribed) describes composition statistically. The alphabet
is homophonic and the nomenclature is not:

> "Typically, while several characters in alphabets are often encoded with two or more codes resulting in a
> homophonic substitution, elements in nomenclatures tend to have one code only."

Its own example key gives the class rule in miniature: every letter carries at least one two-digit sign, and
"the vowels and double consonants have one additional graphical sign (e.g. A – 18, m; B – 20; C – 19)". The
pool is mostly numeric (98 % of keys use digits, 72 % digits only), and mostly variable-length (85 %; fixed
codes 15 %, "mostly 2-digit"), which matters for a head: "most of the homophonic ciphers use variable length
codes", so a sign's boundary is a table convention, not a property of the mark. Nulls are common but declining:
"32 % of the keys contains one or several nulls", 96 % of fifteenth-century keys against 27 % of eighteenth-
century ones, and in "94 %" of cases a null is "encoded with at least two possible codes" — the mute class is
itself homophonic, i.e. drawn from a set of equivalent signs. Cancellation appears in about 4 % of keys and
"not until the 18th century".

**The instructions that were written inside keys (S2292-18, new).** 2289's and the prior session's reading of
the drawing rule as purely oral is only half true. Of 1,610 keys, 235 (15 %) carry instructions, and the
instructions for homophonic keys repeatedly state the drawing rule:

> "They typically stress the importance of alternating the homophones (not always using the first code element
> for each letter), to make full and varied use of the code elements signifying syllables..."

A concrete Latin example is quoted from a key's first table: *"… notæ alternatim cum superioribus adhibendæ"* —
"The vowels, whose codes should be used alternately with the preceding ones" (the PDF's text layer splits the
first word, "V ocales"). So the canonical
rule is a **rotation**, not a free or random choice, and its purpose is stated as avoiding "always using the
first code element". The same paper shows the other conventions a head would meet: nulls defined as whole
intervals ("Nullae a 1° usque ad 9vum, item a 450 usque ad infnitum" [sic]), spacing suppressed by rule ("words
should not be distinguished from each other, so that in this way, the writing becomes more difficult to
read"), and one polyalphabetic homophonic key carrying a code element, *"numeris indicans Tabellam"*, that
announces a change of table mid-message. It also qualifies the oral picture rather than reversing it:
"knowledge transfer was primarily oral", the 15 % are the surviving written minority, and "in groups of keys
from the same place and time period, similar expressions and sentences were applied" — instruction texts were
themselves copied, so a rule found in one key speaks for a house style.

---

## Stage 4 — the two unread HistoCrypt bodies

Routes 2289 did not try, dated 2026-12-08 UTC, all polite, none a paywall or login bypass:

| route | body | result |
|---|---|---|
| `dspace.ut.ee` bitstream (HTTPS and HTTP, 25–75 s caps) | 2025 automatic key extraction (S2289-59) and 2026 alphabet identification (F2289-54) | **timeout, third refusal** — not retried again |
| Wayback `available?url=` for both bitstreams and a handle | both | **no capture** |
| OpenAlex title/author search | both | metadata only for the 2026 paper (dspace + handle `10062/122083`); the 2025 paper is **not indexed** |
| Crossref bibliographic query | 2025 paper | no match |
| arXiv API, `au:Bruton_M` and `all:"homophonic cipher"` | 2025 paper | 0 and 2 hits, neither it |
| Zenodo record and title search | both | the 2026 layout-baseline sibling is on Zenodo; neither target is |
| `ecp.ep.liu.se` HistoCrypt archive | proceedings 2024–2026 | **the archive stops at 2023** (six issues, 2018–2023) |
| `histocrypt.org/proceedings` and past-events | 2025/2026 | the live page advertises only the 2027 volume; past-events is a 404 |
| OpenAIRE publication search (`api.openaire.eu/search/publications`) | the 2025 key-extraction paper | **indexed**, title and handle `10062/109741`, from DSpace at Tartu; abstract only, identical to S2289-59 |
| CORE v3 search API (`api.core.ac.uk/v3/search/works`, title filter), fifth session | **the 2026 alphabet-identification paper** | **metadata and abstract returned** (work 420076848): Fornés, Reinares, De Gregorio & Megyesi, *Exploring the Automatic Alphabet Identification of Images of Handwritten Ciphers*, Tartu University Library 2026. The abstract is new; its own PDF (`core.ac.uk/download/745819416.pdf`) answers with a Cloudflare "Just a moment" challenge, so **no body** and no item. |
| `hdl.handle.net/10062/109741` (the handle OpenAIRE gives) | same paper | 302 to `dspace.ut.ee`, then **timeout at 25 s** - the host's fifth refusal; not retried |
| Semantic Scholar Graph API | either paper | **429 rate limit** on first query, not retried |

**Dated negative, partly lifted in the fourth session.** Neither body was read on any of these routes. The 2025
key-extraction paper stayed abstract-only (as at 2289) and the 2026 alphabet-identification paper
title-and-metadata-only at the close of the third session.

**Fourth session — the 2025 body found on a mirror no earlier session had listed (S2292-23, new; R2292-4).** The
third session reached the *2024* proceedings only through a mirror at `apprendre-en-ligne.net`; that host's PDF
directory also carries the **2025** volume (`HistoCrypt_2025_proceedings.pdf`, HTTP 200, 45,067,382 bytes,
Last-Modified 2025-10-15), which had not been listed. It is NEALT Proceedings 58, DOI
`10.58009/aere-perennius0158`, and the target paper sits at pp. 18–29. Its body was read (§1, §3.1–3.2, §4) and
counted as S2292-23; what it contributes is F2292-35. Two other papers in the same volume were read in the same
pass and are counted separately, because both bear on the head and neither duplicates anything held: the Elio
polyphonic-syllabic cipher, the closest documented mechanism to a sign whose reading depends on a mark on its
neighbour (S2292-22), and the Desenclos–Lasry study of *unidentified* encrypted documents in quantity
(S2292-24).

The **2026** alphabet-identification paper remains unread as a body: it is not in the 2025 volume, and every route tried for
it (dspace, Wayback, OpenAlex metadata only, Zenodo, the two HistoCrypt sites, Semantic Scholar's 429) is dated
above and not retried. Stage 4's gate is therefore met by one body read and counted (S2292-23), with the 2026 body
a dated negative. The fifth session added one further route, CORE's v3 API, which returns the paper's **metadata and
abstract** (the abstract says the method segments characters, clusters visually similar symbols unsupervised and
matches the clusters to a reference alphabet database, and that handwriting style dominates shape similarity when
handwritten symbols are compared with printed alphabets) but not its PDF. That lifts the 2026 negative from
"title only" to "abstract only"; it earns no information item, because alphabet *segmentation* is upstream of the
pool-allocation question and the abstract says nothing about how a document's subset was drawn or about openings.

The 2025 contents also list papers on **Dutch cryptanalysis of four American diplomatic codes in WWI** (p. 65)
and on the **Czechoslovak "Maffie" ciphers** (p. 76) — codebook-and-many-messages material passed over
deliberately: a modern state code system and a field cipher service are not a homophonic sign pool allocated per
document. Recorded as a decision, not a blank.

---

## Stage 4 (cont.) — two more bodies from the recovered volume, both about how a sign is *read*

**Elio's polyphonic-syllabic cipher, 1535–1576 (S2292-22, new).** The most direct documented case of a sign
carrying several plaintext meanings at once, and of one meaning being signalled on a *different* sign. In the
earliest polyphonic key shown (Farnese, 1545) one digit stands for two letters — "the digit 5 is used to encode
both the letters “a” and “c”" — so the shared-pool rule of F2292-1 ("no code is ever assigned to more than one
plaintext character") is not a universal of the tradition, and a pool can be polyphonic instead of homophonic. In
Elio's own design the class is carried by a mark on the neighbour:

> "The second choice (“do”) is indicated by adding a dot above the previous cipher symbol."

and the dots are unreliable:

> "those dots are not consistently inserted; in other cases, they might not be visible. As a result, deciphering
> those symbols is often non-deterministic."

Segment boundaries are ambiguous in the same way: compound symbols are "pairs of graphical or letter symbols", so
"any symbol may be either a stand-alone symbol or part of a pair of symbols used in conjunction". The body is a
peer-reviewed HistoCrypt paper by the group that has read most of the papal material; it also notes that the 1545
polyphonic keys are "not difficult to break", which is why the homophonic form won.

**Unidentified documents in quantity (S2292-24, new).** A peer-reviewed methods paper on three 16th-century sets,
and it states the clear-part convention as the *general* case while recording the exception that matters for a
head:

> "In most cases, historical encrypted documents include some parts in cleartext, such as headers, dates,
> signatures, or addresses, which allows the origin, date, and language of these documents to be established."

The exception is explicit: of Mary Stuart's 57 letters, two volumes are

> "fully encrypted (even the address)"

so a head can be cipher throughout, and then "nothing could help connect them" to their writer until the content
was recovered. Its account of reading Mary Stuart's nomenclature is the sharpest caution in this note for anyone
segmenting a head by shape: the nomenclature's structure was "five different meanings for a single ciphertext
character based on adding diacritics", and "Some of the diacritics were first assumed to be individual ciphertext
characters." An expert team mis-read marks on a base as separate signs. The paper's other quantitative content
(a homophonic French cipher of the 1580s expected "with 2-4 homophones per alphabet letter", a 1,100-character
letter with 120 distinct characters, a reported ~35 distinct characters for a monoalphabetic set) is background
for how a table's size is guessed from a transcript, and is recorded only as the source states it.

---

## Sources

▲ = read this step and counted; ○ = held body re-read for a new angle (the angle, not the source, is new).

| id | source | read | date | ▲/○ |
|---|---|---|---|---|
| S2292-1 | Bruton, Beloucif & Megyesi, *Attention-Augmented LSTMs for Automatic Homophonic Ciphertext Decipherment*, arXiv 2606.05078, <https://arxiv.org/abs/2606.05078> | §1–2, §3.1–3.2, §4.2 | 2026-06-03 (paper); read 2026-12-07 | ○ held S2289-34 |
| S2292-2 | Antal & Mírka, *Wrong Design of Cipher Keys* (HistoCrypt 2022), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/387/345> | §2, §3.1–3.2, fn. 9 | 2022; read 2026-12-07 | ○ held S2137-14 |
| S2292-3 | Bonavoglia, *Ottavian Medici and the decline of Venetian cryptography* (HistoCrypt 2023), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/691/597> | §§2, 6–8 | 2023; read 2026-12-07 | ▲ |
| S2292-4 | Pierrot & Desenclos, *Deciphering Charles Quint (a diplomatic letter from 1547)* (HistoCrypt 2021), <https://members.loria.fr/PZimmermann/papers/Histocrypt_Final.pdf> | §3.1–3.2 | 2021; read 2026-12-07 | ▲ |
| S2292-5 | Bourdeau, *García de Toledo to Philip II, 1565: transcription, key and reading*, Zenodo 24430752, <https://zenodo.org/records/24430752> | record description, `NOTES.md`, `reading.md`, `transcription.txt` head | 2026-11-22 (v2); read 2026-12-07 | ▲ |
| S2292-6 | Corso, *The Homophonic Cipher of San Carlo Borromeo and Cesare Speciano (1573–1575)*, Zenodo 24726855, <https://zenodo.org/records/24726855> | English PDF §§1–4.2 | 2026-12-01; read 2026-12-07 | ▲ |
| S2292-7 | Bruton, Beloucif & Megyesi, *Bridging the Low Resource Gap in Historical Cryptology*, RESOURCEFUL 2026, <https://aclanthology.org/2026.resourceful-4.2.pdf> | §3.2, §4.2–4.3 | 2026-05-11; read 2026-12-08 | ○ held S2250-9 |
| S2292-8 | Pettersson & Megyesi, *The HistCorp Collection of Historical Corpora and Resources*, <https://journals.uio.no/dhnbpub/article/download/11045/9418> | §1, §3 | 2018; read 2026-12-08 | ▲ |
| S2292-9 | Luo, *Las cifras de Juana de Austria durante la regencia (1554–1559)*, Estudios Románicos 34 (2025): 105–114, <https://doi.org/10.6018/ER.615151> | §2 method, §3 index, §6 cipher index | 2025; read 2026-12-08 | ▲ |
| S2292-10 | Florio, *Las últimas cifras de Margarita de Parma en su primer gobierno de los Países Bajos (1566)*, Estudios Románicos 34 (2025): 75–91, <https://doi.org/10.6018/ER.613411> | §2–3.6 (Cifrario E sections) | 2025; read 2026-12-08 | ▲ |
| S2292-11 | Prizmic, *Philip III's Ciphered Orders to the Count of Añover, May–June 1610*, Zenodo 24233438, <https://zenodo.org/records/24233438> | §§3.2–3.4, §4 conventions | 2026-11-14 (v1 preprint); read 2026-12-08 | ▲ |
| S2292-12 | Héder & Megyesi, *The DECODE Database of Historical Ciphers and Keys: Version 2* (HistoCrypt 2022), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/397/355> | §3 collection, §4 outlook | 2022; read 2026-12-08 | ▲ |
| S2292-13 | Prizmic, *Vienna Asks Constantinople: The Imperial War Council to Johann Ludwig Kuefstein, 27 October 1629*, Zenodo 24116867 (record 24509066), <https://zenodo.org/records/24509066> | key TSV in full; preprint §edition, opening-group notes | 2026-11-24 (v2 preprint); read 2026-12-08 | ▲ |
| S2292-14 | Prizmic, *Reconstructing the 1625 Cipher of the Papal Nuncio Carlo Carafa*, Zenodo 24240174, <https://zenodo.org/records/24240175> | abstract, §method, held-out page, machine transcription | 2026; read 2026-12-08 | ▲ |
| S2292-15 | Desenclos, *Unsealing the Secret: Rebuilding the Renaissance French Cryptographic Sources (1530–1630)* (HistoCrypt 2018), <https://hal.science/hal-04712231v1/document> | §2 treatises and practice | 2018; read 2026-12-08 | ▲ |
| S2292-16 | Prizmic, 1678 Teleki-correspondence key study (preprint v1, EN; file `Prizmic_Teleki1678_preprint_v1_EN.pdf`), Zenodo 24234165, <https://zenodo.org/records/24234165> | key inventory, letter dates, the missing-letters complaint | 2026 (preprint v1, not peer-reviewed); read 2026-12-07 | ▲ |
| S2292-17 | Megyesi, Láng, Lehofer & Tudor, *Key Design in the Early Modern Era in Europe* (HistoCrypt 2021), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/165/121/64> | §1, §3, §4.1, §5.2–5.3, references | 2021-05-03; read 2026-12-08 | ▲ |
| S2292-18 | Megyesi, Láng, Kopal, Mikhalev, Tudor & Waldispühl, *A Typology for Cipher Key Instructions in Early Modern Times* (HistoCrypt 2024), <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/Proceedings_HistoCrypt_2024.pdf> | pp. 191–200 (§4–§7) | 2024-06; read 2026-12-08 | ▲ |
| S2292-19 | Lasry, Megyesi & Kopal, *Deciphering papal ciphers from the 16th to the 18th Century*, Cryptologia 45:6 (2021) 479–540, <https://uu.diva-portal.org/smash/get/diva2%3A1511292/FULLTEXT01.pdf> | abstract, §4–§5.1, §7, Appendix A cards | 2020-06-23 online; read 2026-12-08 | ▲ |
| S2292-20 | Lasry, *Armand de Bourbon's Poly-Homophonic Cipher – 1649* (HistoCrypt 2023), <https://ecp.ep.liu.se/index.php/histocrypt/article/download/699/605/716> | §2 opening, fn. 5, §2.3 | 2023-05-30; read 2026-12-08 | ▲ |
| S2292-21 | Láng, *Real Life Cryptology: Ciphers and Secrets in Early Modern Hungary* (Amsterdam University Press, 2018; open access), <https://openresearchlibrary.org/ext/api/media/78a0a707-aea1-4325-a362-849a20d55cd2/assets/external_content.pdf> | §4.4, §5.2–5.3, §6.1–6.2, §6.5 | 2018; read 2026-12-08 | ▲ |
| S2292-22 | Lasry, Simonetta & Biermann, *Antonio Elio "Cipher" and his Polyphonic-Syllabic Cipher*, HistoCrypt 2025 (NEALT 58), pp. 80–89, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/HistoCrypt_2025_proceedings.pdf> (DOI of the volume: <https://doi.org/10.58009/aere-perennius0158>) | §1, §2 (polyphony, marks, compound symbols), Figs. 4–5 captions | 2025-06-16/18 (conference); read 2026-12-08 | ▲ |
| S2292-23 | Bruton & Megyesi, *From Statistics to Neural Networks: Enhancing Ciphertext–Plaintext Alignment in Historical Substitution Ciphers for Automatic Key Extraction*, HistoCrypt 2025, pp. 18–29, same PDF | abstract, §1, §3.1–3.2, §4 (results summary) | 2025-06; read 2026-12-08 | ▲ — the Stage 4 target body |
| S2292-24 | Desenclos & Lasry, *Cryptanalytic and historical challenges with unidentified encrypted documents from the early modern era*, HistoCrypt 2025, pp. 41–51, same PDF | abstract, §1–2.1 (Mary Stuart), §3 (four stages), §4 (size guessing) | 2025-06; read 2026-12-08 | ▲ |
| S2292-27 | Biermann, Tomokiyo & Lasry, *What Encryption Errors Can Reveal: Cross-Cipher Errors in Mary Queen of Scots' Letters*, HistoCrypt 2024, pp. 11-20, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/Proceedings_HistoCrypt_2024.pdf> | abstract, §1 (the error mechanism), §2 (error classes) | 2024; read 2026-12-08 | ▲ |
| R2292-4 | `apprendre-en-ligne.net` PDF directory index, then `HistoCrypt_2025_proceedings.pdf` | — | 2026-12-08 | route, HTTP 200, 45,067,382 B, Last-Modified 2025-10-15 — the route that recovered the 2025 body |
| S2292-25 | Dinnissen & Araújo, *A "Mirror for All Traitors". Captured Ciphertexts from a Portuguese Spy in Dutch Brazil (1646)*, HistoCrypt 2023, pp. 36–46, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/Proceedings_HistoCrypt_2023.pdf> | §2.2 (composition), §2.3 (De Pina's rules), Table 1 | 2023; read 2026-12-08 | ▲ |
| S2292-26 | Kopal & Waldispühl, *Two Encrypted Diplomatic Letters Sent by Jan Chodkiewicz to Emperor Maximilian II in 1574-1575*, HistoCrypt 2021, pp. 80–89, <https://www.apprendre-en-ligne.net/crypto/bibliotheque/PDF/HistoCrypt2021.pdf> | §1–2 (the key and its copies), §3 (letters A–C), Table 2 (partial key) | 2021; read 2026-12-08 | ▲ |
| R2292-1 | `dspace.ut.ee` bitstreams, HTTPS + HTTP, 2025 and 2026 papers, and the HistoCrypt 2024 proceedings API bitstream | — | 2026-12-08 | route, timeout (fourth refusal of the host) |
| R2292-2 | Wayback `available?url=` for both bitstreams and a handle | — | 2026-12-08 | route, no capture |
| R2292-3 | `ecp.ep.liu.se` HistoCrypt archive; `histocrypt.org/proceedings`; `/past-events` | — | 2026-12-08 | route, archive ends 2023; past-events 404 |
| R2292-5 | CORE v3 search API (title query), then the CORE PDF for work 420076848 | — | 2026-12-08 | route, metadata+abstract 200; PDF Cloudflare challenge (no body) |

Every row has a link and a date; the five R rows are routes, not sources, and earn nothing. **Provenance caveat:** S2292-11, -13 and -14 are three separate self-deposited preprints by one author (Prizmic). They are the strongest head-side evidence here and they are mutually independent in subject (1610 Spain, 1629 Vienna, 1625 Rome) but not institutionally reviewed; the peer-reviewed bodies (S2292-2, -3, -4, -10, -21, -22, -23, -24, -25, -26, -27) carry the structural claims and the preprints only the opening-group detail, which is a reading of a table, not a statistical claim. S2292-21 is a university-press monograph, twice cited above for the header rule; its evidence is archival case material from one court's correspondence, so "cautious practice" there means the practice of that circle, not a statistical norm. S2292-22, -23 and -24 come from the 2025 volume and S2292-25, -26 from the 2023 and 2021 volumes, all via one mirror host; the five are independent in subject and none is by the same hand as another, though Lasry appears in two of them.

---

## Information

| id | source | information |
|---|---|---|
| F2292-1 | S2292-1 | The shared-pool setting's rule in its own words: subset per document, no code carrying two letters, with the {1,2,3,4}→{1,2,3}/{2,3,4} example. New material relative to F2289-26: the *example*, i.e. the pool is per-letter and the subset is a proper subset of a *letter's* set. |
| F2292-2 | S2292-1 | The setting publishes **no** subset-size rule, no draw distribution, no cross-document frequency-rank rule, no per-letter pool sizes and nothing about openings or markers (§2–§4 read in full). The predictive direction is therefore qualitative only. |
| F2292-3 | S2292-2 | One archive holds 126 Thirty Years' War keys, 93 analysed (78 nomenclators, 82 with a homophonic part). The table is a letter-column grid and "each column consists of a fixed/same number of elements" is listed as a flaw, so equal homophone counts across letters are common and a rare letter gets as many signs as a common one; and "in some cases there are different key users written on similar/equal keys", so one pool is held by several users rather than by one. The code section shows the same freedom: a "one-part code" sorts words alphabetically inside sub-groups keyed by a two-digit prefix, and a "one-part homophonic code" gives each word or phrase "exactly two adjacent numbers". |
| F2292-4 | S2292-3 | Venice's 1645 key: "two homophones per letter beginning with the A encrypted with 105 and 115", a vowel-sorted syllabary at 100–104, "a large number of nulls"; and the same cipher "was used for many years even after the adoption of a new one in 1645" — a table outliving its replacement. The two-or-three-signs-per-letter rule is a house standard across courts in the same decades: French diplomacy used "two or three ciphertext symbols for each plaintext letter" in the 1530s, and Ferdinand's ciphers for his ambassadors did the same in the 1540s. The same body quotes Agostino Amadi's design criterion: a prince wants "to know that one cipher has that meaning (word or letter) and not another one" — fixity of the sign-to-meaning map across a correspondence is the stated goal. Replacement was driven by compromise, not by schedule: "the 1624 cipher also had to be abandoned due to theft". The 1624 variable-size design marks class by position instead of by a mark: "numerals 5 and 6 are used exclusively as the first number of a group", so the leading digit announces the group's length. |
| F2292-5 | S2292-4, S2292-6 | Signs are built by rule, not listed. The 1547 imperial key has 125 symbols, 50 simple and 75 complex, where a complex symbol is a consonant sign carrying a diacritic that encodes the following vowel (dot below = a, dot above = i, hyphen below = o, dot left = u, no mark = e), and "symbols have been assigned in alphabetical order, and rotations were done to create new symbols"; 17 roots, 8 symbols used once. The 1573 Italian key shows the same freedom of shape: "the cipher glyph for t is itself visually identical to Renaissance cursive u". Shape similarity is therefore not a guide to identity - in the imperial key rotation and diacritics mark *different letters*. |
| F2292-6 | S2292-5 | The 1565 Spanish cipher: figures 12–43 in alphabetical order, "three figures for each vowel and one for each consonant; no word or name codes occur", cipher "used inline inside otherwise-clear Spanish", the same key in two letters, with "three figures each, every consonant one" for the five vowels plus u/v. The deposit also reports its own validation profile for the reading (reading score -2.143; random keys z 8.6; shuffled refit z 91.6). |
| F2292-7 | S2292-5 | Its capacity statement: "12–43 is exactly 32 values with nothing to spare, which is why no nulls or code groups exist." A table sized exactly to the alphabet has no room for a marker class. |
| F2292-8 | S2292-6 | One graphic-symbol key across three documents and two correspondents within a circle of four named agents (Borromeo, Speciano, Carniglia, Castelli), 1573–1575: a 103-sign calibration slip, then 178- and 35-sign passages, 316 tokens total, with vowel homophones, three double-letter ligatures, five static nulls and a cancellation sign that erases the preceding symbol (4/4). A fourth document previously assumed to share the key does not - it "draws from a similar graphic family of Greek-derived and geometric shapes" yet "does not obey the substitution table shared by the three 1573 to 1575 letters", being "a separate cipher key permutation used in the same correspondence", and by 1578 the same two men had abandoned the table for "isolated three-digit numeric name codes embedded in clear Italian prose" - a pool can shrink to name codes within five years. |
| F2292-9 | S2292-6 | Nulls are positional: they are "inserted ... in pairs at cipher boundaries", and also inside a word — a boundary is where mutes collect. |
| F2292-10 | S2292-6 | Openings are clear text: "immediately following the opening sentence in clear text, Speciano encloses 35 cipher symbols"; the 1573 letter has "five cipher passages ... interwoven with clear Italian prose". |
| F2292-11 | S2292-7 | The released generator's rule: Hc ⊂ Γ3 ∪ Γ4, 1 ≤ |Hc| ≤ 5, uniform draw inside Hc, keys independent per text, all drawn from a pool of 11,000 sequences. It also states the consequence plainly: "Because keys are generated independently, ciphertext entropy is not artificially constrained by global code reuse" - the released corpus is explicitly not the shared-pool setting. |
| F2292-12 | S2292-7 | The size is threshold-driven: "characters must exceed frequency thresholds within a text to receive additional homophones", giving the source's ladder 2.12 (50 chars) → 4.50 (1000), rarest letter one code, commonest five; the threshold is computed inside each text, which is the one place the released generator and a shared pool pull in opposite directions. |
| F2292-13 | S2292-8 | The plaintext behind such a corpus is HistCorp: 14 European languages, several genres and periods, with spelling-normalisation tools — so a frequency-dependent allocation is computed over a normalised, genre-mixed corpus, not over any one document. |
| F2292-14 | S2292-9 | Spanish state practice distinguishes "cifras generales o particulares"; one key (**Cifrario B**) is indexed against dozens of 1554–1559 documents from different senders, and reconstructed keys are catalogued by user set and duration ("Cifrario mixto, usado entre 1554-1559 por Felipe II y Juana de Austria"). The research task is stated as identifying which key a ciphertext belongs to. A key document is "habitualmente del tamaño de un folio" with a very small sign hand, and reconstruction "nunca ofrece un cifrario completo": the working table is usually partial and identification proceeds from fragments. The study's own chronology section dates Cifrario B from 29 June 1554 to 24 April 1559 and names its users: "Felipe II; Juana de Austria; Consejo de Hazienda; Secretario Eraso, Juan Vázquez; don Juan de Villarroel; el arcobispo de Toledo" - seven holders of one table over five years - while Cifrario G ran from 30 July to 4 December 1556 for three named users. |
| F2292-15 | S2292-10 | The 1566 general cipher has six sections (simple alphabet, two-letter combinations, three-letter combinations, double consonants, null signs, whole-word vocabulary). Its alphabet is the same house layout as the 1565 Spanish key: numbers ascending 12–43, each with a dot above, every vowel three numbers and every consonant one — so a "pool design", not a one-off, is what a court reuses across ciphers. Class is carried by the *script* as well as the mark: the trigram section is written in letter pairs ("an, en, in, on, un"), the alphabet and word codes in numbers, and in the particular cipher of the same year the vowels are "signos esteganográficos" while the consonants are numbers. |
| F2292-16 | S2292-10 | The class rule: "los números hasta el 100 (incluido) se utilizan para representar letras, sílabas o palabras completas. Si presentan un punto encima, hacen referencia a una letra; si no tienen ningún símbolo, representan sílabas; y cuando codifican una palabra completa, se escriben con una línea o vírgula encima." One numeric pool; a superposed mark assigns the class. |
| F2292-17 | S2292-10 | Markers are positional and shared: nulls are any sign followed by a set symbol, and "cualquier línea que empiece con una ·H· o cualquier otra parte de un renglón después de este símbolo se considera también nula" — a line-initial sign nulls what follows. A general cipher and a particular cipher coexisted in the same correspondence (Cifrario E from mid-1565 to at least mid-1567; Cifrario F used concurrently and then exclusively). |
| F2292-18 | S2292-11 | A royal nomenclator shared by two secretaries: letters as numbers with homophones for frequent letters (a = 10, 15, 20; e = 25, 35, 30; i = 40, 45, 50; o = 55, and 60/65 in the other hand), a numeric syllabary, disguised syllables, single-sign codes, word codes 98–257, and modifiers where "a '+' above a sign doubles it" and "a loop or tilde above a sign makes it a null". The two hands "did not use every sign identically", though both hold the same pool. And a named general cipher of the same office, Cg.48 in Tomokiyo's Devos-based survey, is described as "in use from 1604 to 1618" - one pool for fourteen years, with particular ciphers issued alongside it for correspondents in Flanders. The same author's particular cipher of the same year extends the rule to digraphs: the two-letter combinations use "los mismos caracteres numéricos que en el alfabeto simple" with "una marca en forma de punto o una pequeña raya oblicua" added, so one numeral is a letter bare and a syllable marked. |
| F2292-19 | S2292-11 | The head-side facts: a fixed closing formula of thirteen groups recurs across two documents ("the same thirteen groups, two of them in a different order"); one heading is enciphered inside the pool (33 tokens "in the heading"; "A‹7›teza"), while another letter's "opening is not in cipher"; twin encipherments of one letter use "different homophones" and mix spelled and coded words yet read the same. |

| F2292-20 | S2292-10 | The 1566 general cipher's vocabulary holds 315 whole-word terms ("dinero, hombre, favor o respuesta", connectives, and two words standing for titles: "felix y vivat ... para hacer referencia a Vuestra Magestad y Vuestra Alteza"), encoded as numbers 12–99 *with a line above* — the same numerals used for letters — and then as three-letter alphabetic groups. A title or formula is therefore a fixed entry in the same pool, not a letter sequence. |
| F2292-21 | S2292-4 | Openings in clear, and a key family rather than one key: "the first lines and the last two paragraphs on the first page as well as the last lines of the third page (date and signatures) are cleartext"; and letters by Charles and Granvelle two years earlier "were encrypted with almost the same cipher", so a pool has near-copies across correspondents and years. |

| F2292-22 | S2292-13 | A 1629 imperial order shows the opening mechanism directly. Its **salutation is clear** ("The clear salutation and subscription are in a cursive chancery hand"), and immediately after it comes a cipher **opening group**: a barred square, the numeral 15, "&", the letter d, the numeral 20, i, e, then a clear "A." The numerals are title codes - 20 "stands for a title or office before 'Herrn'", and both 15 and 20 are of unknown value - while d, i, e are ordinary letter signs of the same table. The author's next step is to find "another letter in the same system that uses codes 15 and 20", i.e. the codes belong to the key and repeat across the system. The page also shows what nulls are for: of sixteen null signs, "Eleven stand between two identical letters ... Placed this way they hide the doubled letters that would otherwise betray ss, rr and mm to a reader counting signs", so a mute between a doubled pair is a documented way to make a stream with no adjacent repeats. |
| F2292-23 | S2292-14 | Scale, and what happens at a change of office-holder. A papal nuncio's 1625 cipher is reconstructed from one letter and its contemporary Roman decipherment; the frozen key then covers **143 cipher half-pages** (about 173,000 digits of one year's despatches) and "reproduces the Roman decipherment for 94% of the two-digit groups", decoding every block into Italian far closer to a language model than a shuffled-key control - "one table" for a whole nunciature. His successor's cipher is a separate table whose architecture is identical and whose assignments all differ - "a secretariat issuing each nuncio a fresh table built on a fixed template" - so *template sharing* and *table sharing* are different things, and only the second makes a sign mean the same letter in two documents. Even here, whether the letters of 1621–22 used the same table is left as further work, so continuity across years is an open question even in a well-kept archive. |
| F2292-24 | S2292-15 | **The usage rule was transmitted orally.** Renaissance French cipher tables "did not document the way they were used, and neither did diplomatic instructions describe the way ciphers had to be employed"; and "when a plain-text letter could be represented by two or three cipher-text characters, how was the cipher-text character chosen? Their concrete functioning stays unclear as it was probably explained orally before the correspondence or the embassy started." The one thing the modern shared-pool setting leaves unpublished is therefore also the thing the historical record never wrote down. |
| F2292-25 | S2292-16 | **Keys are allocated by recipient, and can be defective.** One 1678 correspondent used five keys in three months across fourteen letters, assigned by recipient (Key A to his steward and the prince, B to one official, C to the steward from 23 January, E and R to two others), and the change of key is visible in the letters themselves as a date boundary. He complains of one key that it is "very awkward to write with, since many letters are missing from it", and sends a replacement - so a key can lack signs for some letters altogether. |
| F2292-26 | S2292-17, S2292-21 | **How a pool is written down at scale.** Across 700 original keys: the alphabet is homophonic and the nomenclature is not ("several characters in alphabets are often encoded with two or more codes ... elements in nomenclatures tend to have one code only"); the extra signs are assigned by class, as in the example key where "the vowels and double consonants have one additional graphical sign"; the symbols are mostly digits (98 % of keys use digits, 72 % digits only) and the codes mostly variable-length (85 %, against 15 % fixed, "mostly 2-digit"), so a sign's extent is a table convention, not a property of the mark. Nulls occur in "32 % of the keys", their use falls from 96 % of fifteenth-century keys to 27 % of eighteenth-century ones, and in 94 % of cases a null is "encoded with at least two possible codes" - the mute class is itself homophonic, a set of interchangeable signs rather than one sign. Cancellation appears in about 4 % of keys and "not until the 18th century". A court practice handbook states the same allocation as a prescription rather than a statistic: "More common letters are usually assigned more characters than the less common ones", a mature table holds "approximately one hundred characters", "usually no more than ten nullities", 100–150 syllable signs and "300 items or more" of nomenclature, all on "one big or two smaller pages" (S2292-21) — so homophone counts are set by measured frequency in some houses and by fixed class columns in others, and both are documented design, not one rule with exceptions. |
| F2292-27 | S2292-18 | **The drawing rule was sometimes written, and it is a rotation.** Of 1,610 keys, 235 (15 %) carry instructions. The instructions to homophonic keys "typically stress the importance of alternating the homophones (not always using the first code element for each letter)", and one key quotes the rule in Latin: *"notæ alternatim cum superioribus adhibendæ"* - the vowels' codes "should be used alternately with the preceding ones". The same genre fixes the conventions a head would meet: nulls are defined as whole intervals ("Nullae a 1° usque ad 9vum, item a 450 usque ad infnitum" [sic]), word spaces are suppressed by instruction ("words should not be distinguished from each other, so that in this way, the writing becomes more difficult to read"), diacritics above a sign are explained, and one polyalphabetic homophonic key carries a code element *"numeris indicans Tabellam"* that announces a change of table mid-message. The written rule is a minority: "knowledge transfer was primarily oral", and instruction texts were copied between keys of the same place and period, so one key's rule speaks for a house style. |
| F2292-28 | S2292-19 | **What a many-message archive actually looks like.** The Vatican study gathered several hundred letters, found that "about 1% of the material was actually encrypted", and that ciphertext is "mixed with letters written in cleartext" - a page in signs throughout is the exception, not the rule. Its first operation is not decipherment but **clustering**: a key-clustering algorithm "based on the frequencies of the digits (0 to 9)" groups transcripts so that "all ciphertexts in a cluster represent plaintexts enciphered with the same key", and "in most cases ... found a one-to-one matching between the original Vatican collections and the resulting clusters" - one key, one file of many letters. The schemes are class-built: two digits reserved as nulls, 2-digit regular codes, 3-digit nomenclature codes "always followed by a null"; the 16th-century F283 has "only the vowels ... two homophones" and no nulls; the 17th- and 18th-century ciphers are "exclusively fixed-length homophonic, with deterministic parsing", all with some nomenclature and "typically larger". The recovered regular elements include syllables and prepositions, not only letters, and the enciphering conventions are spelled out: "In doubled letters, such as ss or ll, one of the letters is usually omitted", h is "most often omitted", u and v "are interchangeable and represented by the same regular element", and a common syllable or preposition takes one element ("con" as the prefix of "confidente"). |
| F2292-29 | S2292-20 | **Homophones assigned by letter, and assigned but not used.** A 1649 French cipher has "two homophones are assigned to each of the plaintext letters L and R", every other letter one, "which is not typical of contemporary homophonic ciphers, where the vowels and the most frequent letters were usually assigned more than one cipher symbol" - so allocation can follow the letters a particular text needs, not frequency or class. Its decipherer notes that the near-absence of the second sign "may also indicate a 'lazy' use of the homophones, the person enciphering the letter almost always using only one of the two homophones assigned to each letter". |
| F2292-30 | S2292-21 | **The header is a reserved sign class, by rule.** Cautious practice gave the opening formula its own signs: "The same goes for salutations, greetings, or the name of the addressee, all of which can be easily identified by traffic analysis. Assigning separate characters to these in the code table is a sign of cautious and wise behavior." The reason is positional recurrence - such items sit "in a special place (at the end or beginning of the letter)" and months likewise get "a special sign" - and the design trade is stated as a paradox: "leaving certain parts open actually increases the level of security" (a date left clear costs nothing; a date enciphered letter-by-letter hands the breaker a guessed word and its signs). The class is marked as well as reserved: letters are "always assigned two-digit numbers, and nomenclatures three-digit ones", which the addressee uses to find the category and the breaker uses to exclude the formula from frequency analysis ("helps the codebreaker just as much, who will be able to differentiate between letters and nomenclatures just by looking at them"). So in this tradition a head's signs are (i) distinct entries, (ii) often visually separable, and (iii) absent from body text; a cipherer who wanted to hide that would deliberately put head entries inside the letters' own range. The physical layout is the same message: "the letters of the alphabet in the top row, with the corresponding homophones underneath", then syllables, words and nomenclature "in 6 to 14 columns", and "it is not rare to have the names of the months and nullities given separately, in one of the last columns. Sometimes common titles get their code numbers, and these also are often listed separately." |
| F2292-31 | S2292-21 | **One table, many documents, and the opening combinations recur.** A key "was usually not more than a folded paper"; two copies were needed, "one for the sender and one for the addressee", and because secretaries kept them "some keys have survived in several copies". One table (that of the envoy Pápai) served the prince and a second correspondent over five years and dozens of letters from several cities, and of three of those letters "three of them begin with similar combinations of numbers" - a repeated opening inside a shared table, counted by the historian as a codebreaking aid along with the key's reuse. The same body records the opposite habit: "less diligent encoders tended to place the meaningless numbers at the beginning and end of each row", correspondents "were not careful to use a clavis with one particular person only", and one envoy mixed ciphered and clear words inside a single word. A clavis could also change hands mid-correspondence and be re-used years later when no fresher key was to hand. Its precondition is stated as fixity: both partners own "a copy of the code table", which "ensures that the encryption and the decryption are symmetric, that is, the addressee reads exactly what the sender wrote" - so within one key the same sign means the same letter by definition, and the open question is only how the several signs were chosen. |
| F2292-32 | S2292-22 | **One sign, several letters (polyphony), in the same tradition.** The earliest published polyphonic key (Farnese, 1545) encodes 17 or 18 letters of the alphabet with "only 9 of the 10 digits", and "the digit 5 is used to encode both the letters “a” and “c,” and the digit 2 is used for the letters “e” and “b”" — the tenth digit is the null, "&" shares the digit of s, and words and names take two-digit numbers. So the 2026 setting's rule that "no code is ever assigned to more than one plaintext character" (F2292-1) is a modern design choice, not a law of the tradition: a pool may instead be polyphonic, in which case the same sign recurring means nothing about the letter. "Dozens of similar polyphonic papal ciphers from 1545 to 1583 are documented", and the form was given up for a stated reason — "polyphonic ciphers, such as the example above, are not difficult to break". The same body's account of the earlier Florentine polyalphabetic cipher states the general form of the idea: for the word "papa" it "has formed four different signs to write in cipher, as if they were homophones, but with the characteristic that they can be used with several letters and not exclusively with one". |
| F2292-33 | S2292-22 | **A meaning carried on the neighbouring sign.** In Elio's own design a syllable symbol has a dual meaning and "The second choice (“do”) is indicated by adding a dot above the previous cipher symbol"; without that dot the same symbol reads “de”. "In theory, decipherment is deterministic. However, those dots are not consistently inserted; in other cases, they might not be visible. As a result, deciphering those symbols is often non-deterministic." Boundaries are as ambiguous as marks: compound symbols are "pairs of graphical or letter symbols" encoding single letters, so "any symbol may be either a stand-alone symbol or part of a pair of symbols used in conjunction". Both defects are in a peer-reviewed reading of a key whose principles are known; a reader who does not know the principle has two independent ways to mis-segment. The paper supplies its own cost datum for exactly that work: with matching plaintext–ciphertext segments and "approximately 40 distinct cipher symbols", the authors expected the analysis to take "no more than an hour or two" and it "took two full days of intensive work to make initial inroads into the cipher and begin to understand its principles", partly because "Some symbols have dots on top, and we also needed to determine their role in the enciphering and deciphering process." |
| F2292-34 | S2292-24 | **The clear part is the rule, and a fully ciphered head is the documented exception.** "In most cases, historical encrypted documents include some parts in cleartext, such as headers, dates, signatures, or addresses, which allows the origin, date, and language of these documents to be established" — identification normally proceeds from the clear part. The exception is stated for two of Mary Stuart's three volumes: "as each letter is fully encrypted (even the address), nothing could help connect them with Mary Stuart or Castelnau" until the content itself was recovered. So a head that is cipher throughout is documented, and in that case the clear-part route to identification is closed. The same body records how hard marks on a base are to segment: Mary Stuart's nomenclature carries "five different meanings for a single ciphertext character based on adding diacritics", and "Some of the diacritics were first assumed to be individual ciphertext characters" — an expert team's documented mis-reading. Size is guessed from the transcript, e.g. a homophonic French cipher of the 1580s expected "with 2-4 homophones per alphabet letter", a 1,100-character letter with 120 distinct characters, and about 35 distinct characters for a monoalphabetic set. |
| F2292-35 | S2292-23 | **The same group's own generator, documented from the inside, and a measured short-text ceiling.** The released tool maps "Each plaintext character ... to between 1 and 5 unique four-digit numbers", frequency-weighted for the training sets and flat 1:1 to 5:1 for the evaluation sets, with spaces removed — a key per text, never a document subset of a shared pool. Its reported result is the only measured matching rate met in the pooled setting's own family: the alignment models achieve "perfect alignment for ciphertexts of 50 characters or less", and the DECODE database it works against "contains 3,285 ciphertexts and 5,717 keys, yet only 13.9% have been fully decrypted or matched to their respective keys". The paper's own framing is archival: manuscripts are "intermingled", so matching a text to its key is the labour the tool automates. |
| F2292-36 | S2292-25 | **One pool, four documents, and a rule that makes the printed code differ from the table entry.** A 1646 Portuguese spy cipher, reconstructed from a period decipherer's report, consists of letter codes and a word list: "Plaintext letters are randomly coded with the first letter range below 504", words are grouped by initial letter ("words beginning with A fall between 1 to 139, B from 145 to 164"), and "all four cipher letters that De Pina deciphered used the identical nomenclature", while the second-letter order inside each range "appears to be random" so a code's magnitude leaks no alphabet order. Homophony sits on *words and numbers*, not letters ("Some plaintext words (14 times) and plaintext numbers (3 times) have two cipher codes, thus, it's homophonic"). The decisive rule for a shape-based test: the encipherer "almost always uses one less than the one he points out" — "474 is 473 and 352 is 351" — and only 16 of 472 codes carry a "#" that cancels the shift, so the sign written is systematically not the table entry, and a reader matching shapes to a recovered table would be off by one number throughout unless he knew the habit. The decipherer also failed on four codes because he "probably did not have the complete nomenclature at his disposal". |
| F2292-37 | S2292-26 | **One key, five letters, two correspondents, and the head enciphered *inside* a nest of nulls.** A 1572 imperial key, "Cyffra nova ad Poloniam", was found as a photograph in the DECODE database and then matched to letters: it serves A, B and C from one side and "Letters D and E are encrypted using the same key, but it was a different key than the one used in the Maximilian letters". The cipher is "a homophonic substitution cipher with nomenclature elements and null symbols" whose symbols are "a mixture of astrological signs, Greek letters, and esoteric symbols", "a total of about 80 distinct ciphertext symbols", with I/J and U/V merged, bigram symbols ("NN", "ST") and a homophone for "UND", and "for each of these, at most two different homophones are used". The head treatment is the opposite of the clear-opening rule: the recipient's name and the date sit at the head and foot of the cipher, "hidden between nulls" — "Having both copies of the original key helped to decrypt the first line of letters A and B, which contained a multitude of null symbols". Latin words written in clear inside the cipher ("Benigni", "Ater") turned out to be code words, not plaintext. And 80 % of one letter was read *without* the key by hill-climbing, so a partially readable body does not imply a recovered pool. |

| F2292-38 | S2292-27 | **A clerk with two tables writes signs from the wrong one, and does it systematically.** Mary Stuart's letters to one ambassador contain a "large number of systematic encryption errors", and the explanation is concurrent keys: when a secretary "continues to rely on his memory rather than on the cipher table to encipher the most frequent letters of the alphabet (e.g., i or e), he may subconsciously recall the symbol for that letter from the wrong cipher table, which he may have used recently to encipher another document". Because "the secretary might not be aware of them, he repeats them throughout the document he is currently enciphering" — so contamination is *within-document systematic*, not random, and the same letter can carry another pool's sign for a whole letter. The paper's own purpose is to use such errors to find further keys; the fact that matters here is that a document enciphered from one pool can contain a small set of signs that belong to a different, concurrent pool. The scale is not anecdotal: the survey covers "thousands of cross-cipher errors" across the letters, and the bodies are ordinary nomenclators of the standard shape - "An alphabet section with one or more symbols (homophones) representing each letter of the alphabet", a nomenclature of "common words, parts of words, persons, or places", and "Special symbols like nulls ... a deleter symbol ... a repeater symbol for doubling the last symbol, or symbols for punctuation marks". |

Thirty-eight items, each one passage making one point. Fourteen are above the soft cap of about 25: the two halves of the Stage 1 gap (how a pool is written
down; whether the draw rule was ever written), the one peer-reviewed body that shows the clustering step in
practice, the one body that documents the opposite drawing habit (assigned but unused homophones), the two
items from the Hungarian practice handbook - the reserved header class (F2292-30) and one table across many
documents with repeated opening combinations (F2292-31), the four added in the fourth session from the
recovered 2025 volume, the one from the 2023 volume (F2292-36), and the one from the 2021 volume (F2292-37), and the contamination item from the 2024
volume (F2292-38). Those last two were kept because they answer the two
halves of this step's question directly and from a peer-reviewed university press, not because the table needed
volume; the composition clause of F2292-26 was folded into an existing row rather than given a new one. The
fourth-session four (F2292-32 to -35) are kept for a different reason: they are the only documented mechanisms in
the whole reading that make a sign's *reading* depend on something other than the sign, which is exactly the
question a first glyph at position zero raises, and each comes from a body the step was told to try to reach.
None of them is padding: they are four distinct mechanisms (polyphony, a mark on the neighbour, a fully ciphered
head, and a per-text generator with a measured short-text ceiling). F2292-36 adds a fifth: a code whose printed
value is shifted from its table entry by an unmarked habit, which is the one documented case where matching
shapes to a table would be systematically off even with the right pool. F2292-37 and -38 were kept because
they are the two processes that can *fake* the head pattern the rest of the note reasons about: a ciphered
formula buried in nulls, and a clerk importing signs from a second table.

---

## Ideas

Nothing below was tested. Costs are rough agent hours.

| id | idea | source | prediction about the published glyphs | cost |
|---|---|---|---|---|
| I2292-1 | **The head is a fixed table entry, not a per-document subset draw.** In every many-document system read, the openings are the part that is not enciphered from the table (clear prose in both 1565 and 1574, or a dedicated fixed entry in the key-design literature, or a general/mixed cipher shared by a named user set), while the table itself is one sheet several users hold. If the eyes' head is such an entry, its signs are ordinary table signs, copied into every document, and never used as body letters. | own reasoning from F2292-2, -3, -7, -9, -11, -16, -17, -19, -21, -22, -23, -24, -25 | The first glyph (label 66) should match body labels in **graphic module** (same stroke vocabulary and size, as in F2292-5/F2292-5) but have **no body occurrences as a letter**; whereas the devise reading predicts a different graphic mode and a segmentation break, and a pooled-letter reading predicts body-frequency recurrence. The discriminator moves from *recurrence* to *module + distribution*. The 1629 case points to a *mixture* rather than a uniform head: an opening group there consists of two title codes that appear nowhere else plus ordinary letter signs, so expect the head's labels to split into a few with no body occurrences and others with letter-like body frequency.| 2–4 Two cautions keep this honest: a formula entry can itself be homophonic, so a shared head need not be sign-for-sign identical across documents and non-identity does not refute the reading; and identity, where it is found, argues for a *fixed* entry rather than for pool membership in general. F2292-27 makes the second caution sharper: a key's written rule is to *alternate* homophones, and under alternation the same opening text enciphered afresh is sign-identical by construction, so the shared opening run is what pooled text would look like and identity alone still does not prove a fixed entry (see I2292-6).
| I2292-2 | **Boundary mutes.** Because nulls collect at cipher boundaries (F2292-9) and a head sits at a boundary, the labels immediately flanking the head should behave like mutes: a small set, low body frequency, regular position. The 1572 imperial key is the case to beat: its recipient line and date sit in the cipher "between nulls", so a run of mutes around a formula is what a ciphered head looks like when it is documented. | F2292-9, F2292-17, F2292-19, F2292-22, F2292-3, F2292-37 | Labels adjacent to the head are disproportionately ones that occur nowhere else, and the *first body label* after the head repeats across the bodies — a pattern that a devise does not produce, since a devise has no reason to attract mutes. | 1 |
| I2292-3 | **Class marks on a shared base.** Two documented keys build signs from a base plus a mark, and they use the mark for opposite purposes. In the 1566 Spanish general cipher the same numbers up to 100 carry letters, syllables or whole words, and the mark above decides which (dot = letter, none = syllable, line = whole word). In the 1547 imperial key the mark decides the *following vowel* - dot below = a, above = i, hyphen below = o, left = u, none = e - and new signs are made by rotating old ones, so a marked or rotated relative is a **different letter**. A shared pool therefore admits both readings of a near-variant, and only the distribution of its occurrences can say which one the eyes' head uses. | F2292-5, F2292-16 | If the head is a class-marked entry, the first glyph (label 66) should share its **base** with a body label while differing in the superposed mark - one added dot, stroke or line - and that body label should behave like a letter. If no head label has a same-base body relative at all, the class-mark reading fails and a separate graphic mode (devise) gains. | Image work: a base-plus-mark decomposition for head and body labels, looking for same-base pairs. Two to four hours; needs a transcription-to-shape mapping. | unrun |
| I2292-4 | **Two-axis head test.** Replace 2289's deferred presence test (T6) with a joint test: for each head label, record (a) whether it repeats in *every* body's head, and (b) its frequency in body positions. Three mechanisms then separate: fixed entry = repeats in every head, rare in bodies; pooled letter = repeats in every head only if it is in the pool's shared core, and frequent in bodies; clear-text opening = language-like frequencies in both. | own reasoning from F2292-1, -7, -11; extends T6 | The eyes' head labels should fall in one cell of that 2×2 pattern table, and the cell identifies the mechanism without any key recovery. | 1 |
| I2292-5 | **Spare capacity decides whether a marker class can exist at all.** A table sized exactly to the alphabet has "nothing to spare" and no nulls (F2292-7); a table with vowel homophones, syllables, null signs and a 315-term word vocabulary has spare slots and spare classes (F2292-15, F2292-20). If the eyes' inventory contains signs that never behave like letters, the table had spare capacity and a head-entry or mute class is available; if every label behaves like a letter, the head must be letters. F2292-27 adds that a mute class need not be one sign: nulls can be defined as a whole interval, so a set of interchangeable non-letter signs is a documented design. | F2292-7, F2292-8, F2292-15, F2292-20, F2292-27 | The count of labels whose distribution is non-letter-like is decisive in one direction: zero such labels rules out a marker class for the head, whatever the shape evidence says. | 1–2 |
| I2292-6 | **The head's recurrence depends on which drawing habit the clerk had, and the two documented habits predict opposite things.** Keys with instructions tell the clerk to alternate a letter's homophones rather than reuse the first (F2292-27), and alternation fixes the sign at a position by how many times that letter has already occurred in the document, so the same opening text enciphered afresh is *necessarily* sign-identical - which is what the record's nested shared openings show (two positions across all nine, then longer runs within the forks) and what rules out a random draw among homophones, which would have made even the first two positions differ. But a documented 1649 case shows the pool being assigned and not alternated: the clerk "almost always using only one of the two homophones assigned to each letter" (F2292-29). The two habits separate on the same observable. Under rotation the head label is the *first* draw and should be scarce in the bodies, with its partner taking the later occurrences; under lazy use the head label is simply the letter's usual sign and should recur in the bodies at that letter's normal rate. | own reasoning from F2292-27, F2292-29, F2292-26; F2292-19 (a close repeated sign-for-sign with small variation) | For each head label, its body frequency is either near the letter's ordinary share (lazy habit: recurrence) or near half of it with a partner label filling the gaps (rotation: scarcity plus complement). The first glyph (label 66) and its companions should fall on one side of that line, and the side names the drawing practice without any key. | One count of label frequencies on the published positions, with the partner-pair check, about an hour; no key, no search. | unrun |
| I2292-7 | **The head is a reserved entry class, so its labels should be absent from the bodies and (if the shop was careless about marking) visually separable.** The practice handbook states it as a prescription: giving salutations, greetings, addressee names and dates "separate characters" is "a sign of cautious and wise behavior", while the same book records that marking the class by sign type lets a breaker "differentiate between letters and nomenclatures just by looking at them". Read against the record, this makes the *absence* of head labels from bodies the expected result of good practice, not an oddity needing a devise. It also gives the negative that matters: a head label that recurs in the bodies at letter-like frequency is evidence against the reserved-entry reading *for that label*, and if several do, the head is running text after all. | own reasoning from F2292-30, F2292-31, F2292-19, F2292-23; F2292-22 | Two testable expectations: (a) the first glyph (label 66) and the labels of the shared 2-, 5-, 9-, 20- and 24-length runs have no body occurrences at all, or only occurrences inside other documents' heads; (b) where a head label does appear in a body, its count is indistinguishable from the ordinary letter share, not intermediate. A third, weaker one: the head's label set is separable by a graphic feature from the body's set, unless the cipherer deliberately used the letters' range. | One positional pass over the published transcription: mark every occurrence of each head label outside the head (an hour), plus the class-mark inventory if (c) is to be looked at (2–4 hours of image work). No key, no search, no count at 83 or 1,027 in this step. | unrun |
| I2292-8 | **A sign's reading may live on its neighbour, or on a second voice.** Elio's polyphonic-syllabic key gives a syllable symbol two meanings and says which one is meant with a dot on the *previous* symbol; the dots are "not consistently inserted" and may be invisible, so the reading of a sign depends on a mark on another sign (F2292-33). In the same tradition one digit stands for two letters at once (F2292-32), so a pool need not obey "one code, one letter" at all. If the eyes' pool is of this kind, then the first glyph (label 66) sits where there is no left neighbour, so it can only carry the default reading, and the same shape appearing in a body may mean something else. | F2292-32, F2292-33; own reasoning | Three expectations. (a) Where the first glyph's shape recurs in the bodies, the occurrence should be *preceded* by a marked or different variant of the neighbouring sign, in a small recurring set. (b) Body occurrences of one base shape should split into two groups conditioned on the preceding label's class, i.e. a positional Markov pattern rather than a plain letter frequency. (c) Exact-equality recurrence counts then *understate* a sign's use, so a head label that looks rare in the bodies may be common under its second reading — which would make I2292-1's "no body occurrences" the *strong* form of the reserved-entry test and "few body occurrences" the weak one. A falsifier for the polyphonic reading: every repetition of a base shape is preceded by the same label class and carries the same distribution. | Image work plus a positional pass: 2–4 hours, needing a transcription-to-shape map; no key, no search. | unrun |

| I2292-9 | **Cross-key contamination.** A clerk who holds two tables writes the occasional letter with the other table's sign, and repeats the mistake systematically through the document he is writing (F2292-38). If the nine documents came from a scribe with more than one table, a few of their labels may belong to a foreign pool, so a head label can appear in a body, or a body label can be absent, for reasons that have nothing to do with the head's design. | F2292-38; own reasoning | (a) The set of labels occurring exactly once, or in one document only, should be small and *graphically close to the head's or another document's vocabulary* rather than spread across the whole sign inventory. (b) Substituting the foreign label back to its home-pool value should repair a local passage in one document without disturbing the others — the pattern a contamination error leaves. (c) It gives a non-design explanation for a head label recurring in a body at low frequency, which the reserved-entry reading would otherwise have to explain away. Falsifier: every singleton label is used at a position that reads plausibly as itself, i.e. no local repair is ever needed. | One positional pass on the published transcription for singleton and single-document labels (about an hour), plus the graphic comparison already costed in I2292-1 if (a) is to be checked properly. | unrun |

Nine ideas; I2292-1 is the one this step would defend, with I2292-7 as its sharpened, falsifiable form and
I2292-8 as the reading that would defeat a purely shape-based test, and I2292-9 as the error process that can fake a recurrence.

---

## Skimmed, not counted

- CORE work 420076848 and its abstract: Fornés, Reinares, De Gregorio & Megyesi, *Exploring the Automatic Alphabet
  Identification of Images of Handwritten Ciphers* (Tartu University Library, 2026),
  <https://core.ac.uk/works/420076848>, metadata and abstract read 2026-12-08; PDF at
  <https://core.ac.uk/download/745819416.pdf> returned a Cloudflare challenge, so no body. Abstract only: it
  segments and clusters handwritten cipher glyphs and matches them to a reference alphabet database; style
  dominates over printed reference alphabets. Not a pool or a head, so no item.
- `ecp.ep.liu.se` HistoCrypt issue archive and `histocrypt.org` proceedings/past-events pages — used only as
  routes (R2292-3); checked 2026-12-08.
- The Marburg paper's figures 1–16 are images and were not read; only the text claims about them are used
  (text read 2026-12-07).
- OpenAIRE metadata for the 2025 key-extraction paper (title, handle `10062/109741`, abstract), read 2026-12-08.
  The abstract is the same one 2289 already held as S2289-59, so it is a re-read and earns nothing; the handle is
  recorded in Stage 4.
- A search (2026-12-08) for commercial telegraph codebooks (printed volumes sold in ~100,000 copies, private
  supplements added by their holders) surfaced the Cipher Museum page, the `cryptiana.web.fc2.com` articles and a
  2025 Cryptologia survey. It was **deliberately not read**: printed commercial codebooks are word/phrase codes and belong to the
  signal-procedure family closed after 2283, and nothing in them would bear on a letter-homophone pool or on a
  header's signs. Recorded so the omission is a decision, not an oversight.
- The 2025 proceedings' contents page lists *Dutch Cryptanalysis of Four American Diplomatic Codes in World War I*
  (p. 65) and *Overview of Ciphers Used by the Czechoslovak "Maffie"* (p. 76); both are many-messages codebook
  material of a different kind (modern state codes, a field cipher service) and neither was opened. Also on the
  contents: *A Typology of Pseudo-Cryptology* (Láng, p. 90) and *A new attack on the mysterious inscription of
  Santa Maria La Nova* (p. 106), neither relevant to a pool or a head. Titles screened, nothing earned.
- Antal, Marák, Zajac, Lengyelová & Duchoňová, *Encrypted Documents and Cipher Keys From the 18th and 19th Century
  in the Archives of Aristocratic Families in Slovakia* (HistoCrypt 2023, pp. 1–12), read for ~10 minutes for the
  key/document relation. It states that the keys "copy the structure of a classical nomenclator system ... simple/
  homophonic substitution, bigram (and trigram) substitution, codes, and nulls", that "the individual sub-encryption
  systems are graphically separated in a table", and that there are two keys in one family archive; the rest is
  digit-detection tooling (YOLOv7) for transcription. It says nothing about how a document's share of a pool was
  drawn, nor about openings, so it earns no item. Recorded because the check was made.

## Found, not read

- *A Material History of Medieval and Early Modern Ciphers* (Routledge 2017) — only the publisher preview was
  reachable; paywalled body, no bypass attempted (checked 2026-12-08).
- Corso's Italian PDF of the Borromeo paper (same content as the English one read; Zenodo 24726855, checked
  2026-12-08).
- Zenodo 19911173, *Establishing a Document Layout Analysis Baseline for Historical Cipher Keys* (2026) — found
  while routing; the record is a **model** deposit (checkpoints, evaluation summaries, scripts) whose paper is
  "to appear at HistoCrypt 2026", so there is no body to read; the key-image layout question is adjacent but not
  this question. The mirror that supplied the 2023 and 2025 volumes has no 2026 volume (directory listing checked
  2026-12-08), which is a second dated route for the 2026 body.
- Retortillo Atienza's study cited by S2292-10 — not open access (checked 2026-12-08); the *Estudios Románicos*
  version of the same author's work was read instead.

---

## Five-line summary

1. Everything the record holds on shared sign pools was screened first, and no held body says how one pool was
   built, sized or allocated across documents, so the step went on.
2. The 2026 shared-pool setting states its rule plainly — each document uses a different proper subset of one
   per-letter pool and no code carries two letters — but publishes no drawing rule, no subset size and nothing
   about openings, so it cannot predict how many head signs recur; and a survey of 700 original keys shows why
   the question is hard to answer from the practice either, since the pools are class-built grids written as
   letter-columns, with homophones in the alphabet and one code per nomenclature entry, and nulls that are
   themselves sets of interchangeable signs.
3. Fifteen documented many-document systems were read: a Thirty Years' War key collection where one table has
   several users and often equal homophone counts per letter; a Venetian key reused for years; a 1547 imperial
   nomenclator whose signs are built as root-plus-mark; the 1565 Spanish and 1573-1575 Italian ciphers, both keeping
   the opening in clear prose with the cipher inline; Cifrario B, one table with seven named users over five years,
   and the 1566 general cipher that puts letters, syllables and whole words on the same numbers under a class mark;
   Philip III's 1610 nomenclator, where two secretaries share one pool and a fixed thirteen-group close recurs; a
   1629 order whose clear salutation precedes an opening group of two title codes plus ordinary letter signs; a
   papal nuncio's key covering a year of despatches until the office changed hands; a 1678 correspondent's five
   keys, allocated by recipient and replaced when one proved to be missing letters; a papal archive where a
   clustering step sorted hundreds of letters by key before any was read; a 1646 spy cipher in which four captured
   letters used "the identical nomenclature" and every code was written one below its table value except for a
   marked sixteen; a 1572 imperial key "Cyffra nova ad Poloniam" shared by five letters, with the recipient's name
   and the date buried between nulls; and a Hungarian practice handbook.
4. The handbook supplies the rule the others only show in use. Cautious cipherers gave the header **its own
   signs** — "Assigning separate characters to these in the code table is a sign of cautious and wise
   behavior" — because salutations, greetings, addressee names and dates sit in a predictable slot and would
   otherwise hand a breaker a guessed word; a key kept letters in one sign range and nomenclature in another, and
   the book counts that marking as a weakness. It also records one table used by two correspondents over five
   years and dozens of letters, in which "three of them begin with similar combinations of numbers", so a repeated
   opening is documented practice. Meanwhile the written instructions in 15 % of surviving keys say to
   *alternate* a letter's homophones, which makes the same opening text sign-identical by construction, while a
   1649 clerk assigned two signs to a letter and used one. The recovered 2025 volume adds the two readings that
   defeat a purely shape-based test: one sign can stand for two letters at once (polyphony), and a sign's second
   meaning can be signalled by a dot on the *previous* sign, inserted inconsistently or not visible. So the head's
   labels are expected to be absent from the bodies by good practice, and their recurrence, if it comes, is a mark
   either of carelessness or of a header that is running text — or of a clerk importing signs from a second table,
   which a 2024 study of Mary Stuart's letters documents at the scale of "thousands of cross-cipher errors"; one
   count of their body frequencies separates the cases.
5. Next: on the published positions only, count whether the first glyph (label 66) and the labels of the shared
   2-, 5-, 9-, 20- and 24-length runs occur outside the heads at all, and if they do, whether their counts look
   like an ordinary letter's share or like a rotated partner pair; separately note whether the head's signs are
   graphically separable from the body's, as a reserved class would predict, and whether a head shape's body
   occurrences are conditioned on the mark or class of the sign before them, as a polyphonic neighbour-marked
   key would require.

---

## Limits of this step

Read-only. No test, count, formula or fit at the cipher's own scale; no synthetic data; nothing fitted to the
eyes; no arithmetic at 83, 1,027, a window length or a panel count. Every number quoted is its source's own.
Six of the twenty-four new bodies (S2292-5, S2292-6, S2292-11, S2292-13, S2292-14, S2292-16) are self-published
Zenodo deposits or preprints, not peer-reviewed, and are marked as such wherever used; the HistoCrypt bodies
(S2292-17, -18, -22, -23, -24, -25) are peer-reviewed conference papers, and the two key-design ones share a
research group with the key database they analyse,
so their statistics inherit that database's sampling (the authors call it "opportunistic" and unevenly
distributed by country). Six bodies (S2292-22 to -27) were read from one mirror host and three volumes; the mirror
is a public teaching site, not the publisher, and the volume's DOI is recorded with each so the texts can be
re-checked against the publisher's copy.
The 2026 alphabet-identification paper remains unreached as a body; every route is dated above and none was retried,
though CORE's API now gives its abstract (fifth session, "Skimmed"). The 2025 key-extraction paper was reached only in the fourth session, on a mirror no earlier session had listed —
recorded as R2292-4, because the route is part of the result. The 2020 papal-cipher study was reached only on a
third attempt (`uu.diva-portal.org`, two truncated transfers before a complete one) and is counted, because the
whole body was read.
Reading time: 23:18–00:08, 00:10–00:35, 00:34–00:44, 00:44–01:02, 01:03–01:08 and 01:07–01:16 UTC, about
110 minutes of reading of new sources across five sessions (47, 25, 10, 18 and 5) plus a sixth close-out
session that read no new source and only verified the note against its receipts (header, item deduplication,
counts, budget check, commit). The third and fourth overlap because the third was closing out its commit while the
fourth began; the fifth and sixth overlap for the same reason. The 120-minute floor in the original task is missed
by about ten minutes, and the reason is stated rather than padded: the
information table was already over its soft cap when the fourth session began, and after the last body nothing on
the remaining contents pages could bear on a pool or a head; the alternative would have been to re-read bodies
already counted. A fourth body family that might have
added volume (printed commercial telegraph codebooks) was deliberately not read because it is the closed
signal-procedure family. Both are recorded above as decisions, not blanks.
