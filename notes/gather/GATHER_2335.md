# Gather 2335 — Instructions to the encipherer in French and Italian, and the no-repeat question

Lane 2, step 2335. **Reading only.** No test, measurement, fit, statistic, script, verifier or program was
run, and no arithmetic was performed at 83, 1,027, the window lengths or the panel counts. Every time below
comes from `date -u`; the clock readings are in `results/gather_2335_20261209/CHECKPOINTS.txt`. Start
**2026-12-09 02:07:24 UTC**; the first session ended at 02:36:36 UTC, 29 minutes after the start. **Continuation
2026-12-09 02:39:35 UTC**, same step, reading new sources only. Nothing here was fitted to the eyes, nothing
was tested, and no gathered idea was run.

**What the continuation added.** One new body, Giovanbattista Palatino's *Libro … nel qual s'insegna a
scrivere ogni sorte lettera … con un breve et util discorso de le cifre* (1556 edition; the 1548 copy carries
the same passage in a worse text layer), together with new sections of held works: Vigenère's null cadence,
Somogyi's verdict on the 1379 Lavinde manual, and Vito's worked homophone split. Seven facts and one idea are
added below. The note now counts **4 sources, 19 facts, 4 ideas**.

**Question.** In surviving French and Italian instructions addressed to the encipherer: (a) what was the clerk
told to do with a doubled plaintext letter; (b) how large was the sign pool per letter, how was a sign chosen,
and when were nulls and homophones used; (c) what was said about repetition at distances longer than one — and
is a **no-repeat-within-a-word-or-line** rule attested in French practice, with what exact scope?

**Positive controls, fixed before the start and run before any read.** (a) `grep -ril "17538" notes/` →
`GATHER_2329.md` only. **PASS.** (b) `grep -ril "brûlart\|brulart" notes/` → `GATHER_2329.md` only. **PASS.**
(c) `grep -ril "istruzioni per cifrare\|instructions aux chiffreurs" notes/` → no file. **PASS.** (d) every
candidate author was grepped against `notes/` before reading (commands in `results/gather_2335_20261209/
CONTROLS.md`); the only held author returned was Tant/Somogyi/Sacco/Zanotti/Parisi/Vito, all already held.
**Screening-order miss, disclosed:** Palatino was a new author and the grep for him was run immediately
**after** the first page was read, not before; it returned no earlier note, so nothing was duplicated, but the
order was wrong and is recorded in CONTROLS.md rather than hidden.
(e) `notes/pending/step2335_IDEAS_ROWS.md` → absent at the start. **PASS.**

## Answer in brief

**(a) A doubled letter.** Three devices and one explicit rule, all of which prevent two equal signs from
meeting, and none of which is a rule against repetition as such. The Venetian civil service ordered the second
letter **omitted** (F2335-2); a mid-sixteenth-century Venetian key gave each geminate pair **its own single
sign** (F2335-6); the Pisan key used a **titulus** meaning "the preceding consonant is doubled" (F2335-10);
and Palatino, in a printed instruction addressed to the writer, says outright **never to put a doubled
letter**, and explains that he means not only two identical signs but also "two similar signs or characters
that signify the same letter in the same syllable", because "such doubling lends very great light to
interpreting it" (F2335-16). French practice used the same two last routes: the 1650 Reims keys have a class of
marks that "doublent leurs précédens" (held, F2329-14), and Trithemius prints a doubled numeral once with a dot
above it, expressly so that no repeated numeral betrays the doubling (held, F2329-40).

**(b) The pool.** It is not one size. A 1547 Venetian observation puts it at three to six different signs per
letter (F2335-4); the 1554 general key gives exactly **two** signs to the six most frequent letters and the ampersand and one to
the rest, "so that they may be used alternately" (F2335-5); Alberti asks for more signs for the letters that recur
most and says to use "now one, now another" (held, F2329-23); and Palatino describes clerks "doubling, tripling
and quadrupling" the vowels and the most frequent consonants, and in important cases doubling the whole
alphabet, "using now one letter or character and now another for the same letter" (F2335-14). Nulls are placed
by rule at the **boundaries** — beginning and end of a period or line (F2335-3, F2335-7), at the end of the
table to mark paragraphs (F2335-9), or as random padding at the head and tail of a dispatch (F2335-9) — or, in
Vigenère's instruction, inserted "only every four or five letters", sometimes two together and sometimes
separate (F2335-17). Palatino defines nulls as "letters or signs that import nothing", placed "only to confound
whoever tries to interpret it" (F2335-15). None of the instructions read assigns nulls the job of separating two
equal signs.

**(c) Repetition at a distance.** One text addresses a repeated sign at a distance, and it is not a
letter-level ban. The 1750 royal
instruction tells the clerk to vary the signs of frequent words and, when the same word-sign "deviendra
aussitôt après", to use another sign, and if the two are "trop près", to spell the word with its syllable signs
rather than repeat the word-sign (F2335-8). Its scope is a repeated **word or syllable**, at short range, with a
paraphrase remedy. Palatino's instruction is about **word division**, not about repeated labels at a distance:
write continuously and do not separate one word from another, because "having the words distinguished is one of
the greatest lights and supports" an interpreter can have (F2335-13). No instruction read forbids a repeated
**letter** label at a distance, and none forbids any repeat within a word except the geminate devices, which act
on adjacency only.

**Is a no-repeat-within-a-word-or-line rule attested in French practice?** Not in any French text this step
could read. The one candidate named at 2329 — the Brûlart de Léon disk instructions, BnF fr.17538, fol. 48 sq.,
v. 1630 — could **not** be verified: the manuscript is unedited, its French text is not transcribed in any
public body located, Gallica serves only page images and returned HTTP 403 to this client on every text route
tried (the `.texteBrut` and IIIF endpoints as well as the ordinary page), and image plates are barred by the
task. The BnF's own Archives et manuscrits record was reached this session and prints the manuscript's contents
note exactly: « Extraicts faicts par Monsieur de Léon, où est à la fin un traicté des chifres et la manière de
s'en servir pour le secret de l'Estat par une roue qui y est. » It confirms that instructions were attached to a
disk; it does not print them. The rule therefore remains **reported at second hand** (an English analysis,
excluded here), not attested. The nearest printed French statements are the 1750 word-sign rule (F2335-8) and
Vito's maxim "use as many different signs as possible and avoid repetitions", which the record already holds as
F2329-10; neither is a ban on a repeated letter label within a word or line.

**In Italian practice, by contrast, a no-repeat rule is attested, and its scope is narrow.** Palatino's printed
instruction forbids putting "two similar signs or characters that signify the same letter in the same syllable"
(F2335-16). It therefore covers two things: an identical sign repeated, and two **different** signs that stand
for one letter placed side by side — the homophone-selection reading — and it is expressly limited to the
syllable, with the remedy being a single geminate sign or omission of one letter. It is a rule against adjacent
**equivalence**, not against a label recurring later in a word or line. So if the Brûlart report says only "do
not repeat a symbol within a word or line", it says more than the printed Italian rule; if it says "do not use
the same sign twice for the same letter in a word", it is the homophone-selection norm in slightly wider dress.
Both readings stay open, and the strong one cannot be used against the eyes on this evidence.

## Summary (five lines)

The instructions addressed to the clerk say what to do with a doubled letter, and it is always a way of not
writing two equal signs — drop the second, give the double its own sign, or mark the single sign with a titulus
or a dot — never a rule that a word or a line must contain no repeated label.
Palatino states the Italian rule outright: never put a doubled letter, meaning two identical signs or two
similar signs for the same letter in the same syllable, because the doubling gives the interpreter great light;
his scope is the syllable, and his remedy a geminate sign or an omitted letter.
The pool is set by rule in one place at exactly two signs for the six most frequent letters and the ampersand and one for the
rest, observed in another at three to six signs per letter, and described by Palatino as doubling, tripling or
quadrupling the frequent letters and sometimes the whole alphabet, with nulls added "only to confound" an
interpreter.
Word division itself is instructed against: Palatino tells the writer to run the text continuously and not to
separate words, because word boundaries are one of the greatest aids to reading the cipher.
Only the 1750 French instruction mentions a repeated sign at close distance, and it is about a recurring
word-sign, not a letter; the Brûlart manuscript that reportedly forbids repetition within a word or line remains
unedited and public only as barred images, so the strong reading is still second-hand and cannot be used against
the eyes here.

## Table 1 — Sources

| Id | Body | Date read | Language | What it contains |
| --- | --- | --- | --- | --- |
| S2335-1 | [Daniel Tant (ed.), « Instruction sur la manière de chiffrer avec les nouvelles tables de 1750 », ARCSI](https://arcsi.fr/doc/Tant/Tables1750.pdf) | 2026-12-09 | fr | A transcription of a royal instruction of 25 July 1750 sent with three keys to the duc de Nivernois, with eleven numbered rules: no clear words, nulls for paragraph marks, no bars or marks over numbers, vary the signs of frequent words, random numbers at head and tail, and rules for reserve and correspondence keys. A search-result snippet of a 2024 study (not read; Academia.edu returned 403) cites a copy at La Courneuve, Archives diplomatiques, CP Angleterre 428, f. 85r–88v; the shelfmark is reported, not verified here. |
| S2335-2 | [Luigi Pasini, « Delle scritture in cifra usate dalla Repubblica Veneta », in *Il Regio Archivio Generale di Venezia* (Venice, 1873), pp. 289–327](https://archive.org/details/ilrarchiviogene00venegoog) | 2026-12-09 | it | The Venetian archive's own survey of its cipher holdings: the constant rules of writing (no marks, no line breaks, doubled consonants dropped, nulls at boundaries and in mid-word), the sizes of the pools, the 1547 reform, the 1554 general key with its alternation note and geminate list, cipher custody, and the inventory entry for "istruzioni per scriverle e tradurle". |
| S2335-3 | [H. Omont and L. Auvray, *Catalogue général des manuscrits français : Ancien Saint-Germain français* II, nos. 17059–18676 (Paris, 1898), entry 17538](https://archive.org/download/cataloguegnrald01manugoog/cataloguegnrald01manugoog_text.pdf) | 2026-12-09 | fr | The catalogue description of BnF fr.17538: it quotes the manuscript's own contents note naming "un traicté des chifres et la manière de s'en servir pour le secret de [l']Estat par une roue qui y est" (the layer prints "TEstate"), and dates the "Traicté des chiffres" to fol. 48, Louis XIII. Read as a record of what is public, not counted for a fact. |
| S2335-4 | [Giovanbattista Palatino, *Libro di M. Giovanbattista Palatino cittadino romano, nel qual s'insegna a scrivere ogni sorte lettera … et con un breve et util discorso de le cifre* (Rome, 1556; the 1548 issue is the same text in a worse layer)](https://archive.org/details/bub_gb_4kbx4WdMLTEC) | 2026-12-09 | it | A writing master's printed discourse on ciphers, with a page of rules addressed to the writer: write continuously and do not divide words; add nulls and many characters per letter, syllable and frequent word; and above all never put a doubled letter or two similar signs for the same letter in the same syllable. |

**Held sections re-read (no new source credit).** S2329-11 (Tant, *16 clés de déchiffrement du XVIIe siècle*):
its introduction and the section headings of the sixteen keys, which name each key's correspondent and use; the
doubling class and the null/annulling classes were already read at 2329. This time the whole introduction was
read for any instruction sheet: it carries only the modern editor's commentary (the homophone rationale, the
four nullity classes, the warning that names may encode other names), and the keys are printed as images with no
period usage rules in the text layer — a coverage negative, not a fact. S2329-4 (Somogyi, *Verbum* 2016): the
structural survey's section 2.3–2.4 and the rules passage at pp. 206–207, which print the 1583 Costa
instruction, the Pi1 tituli, the Ma7 dot rule and the Mi2 bracketing nulls; new this session, section 3.1.2 on
the 1379 Lavinde manual (F2335-18). S2329-16 (Sacco 1958): the Alberti chapter, the Italian translation of the
treatise, and the Porta/Bellaso chapters. S2329-5 (Parisi, Urbino): the rules page. **S2329-6 (Vito 2025)**:
the homophone-split worked example, the 1401 Mantuan key's four equal signs for *e* and the 58→29→14.5
arithmetic (F2335-19), new this session. **Vigenère**, *Traicté des
chiffres* (1586), held in the record but not previously read for this question: the passage on inserting null
vowels into a two-sense cipher (F2335-17) and the passage on filling spaces with the same letter to make the
writing uniform (recorded under corroboration). **Palatino 1548** (the other Internet Archive copy,
`bub_gb_TM7Y4eNQfcMC`): the same rules page in a much worse text layer, used only to confirm that the 1556
reading is not an OCR accident.

**Found, not read.** The Académie.edu paper « Le chiffre diplomatique français au dix-huitième siècle » (2024)
returned HTTP 403 and was not read; a search snippet shows it cites the same 1750 instruction. The Archives
diplomatiques finding aid `FR MAE 576PO/1` lists the 1750 instruction in its inventory and was not counted. The
English paper on the Brûlart disk and the Japanese page that reproduces its shelfmarks are outside this corner's
language rule and were not read.

## Table 2 — Facts

| Id | Source | Original and translation | Property | Why it matters |
| --- | --- | --- | --- | --- |
| F2335-1 | S2335-2 | « Nelle cifre era regola costante il non usar mai accenti, asterischi, apostrofi, punti, virgole, parentesi, né segno alcuno indicante la qualità, l'accorciamento, la disposizione delle parole, o la divisione del senso. In poche scritture venete in cifra è indicato il fine del periodo; si scriveva per solito distesamente senza mai andar a capo riga. » — "In ciphers it was a constant rule never to use accents, asterisks, apostrophes, stops, commas, parentheses, nor any sign indicating the quality, abbreviation, arrangement of words, or division of sense. In few Venetian cipher writings is the end of the period indicated; one usually wrote at length without ever going to a new line." (OCR: spacing collapsed.) | **R** | The ban is on **marks**, not on repeated letters; and a ciphertext written "without ever going to a new line" has no lines for a no-repeat-within-a-line rule to refer to. Any appeal to such a rule must first say what a "line" is in the ciphertext. |
| F2335-2 | S2335-2 | « Oltre a ciò non si seguivano regole di ortografia, e perciò nelle parole nelle quali la consonante era doppia, si scriveva in cifra la prima, e si ommetteva la seconda. » — "Besides this, spelling rules were not followed, and therefore in words in which the consonant was double, the first was written in cipher and the second omitted." (OCR: spacing collapsed.) | **R** | The doubled letter is **deleted before the key acts**; the ciphertext can contain no two signs for a geminate, and the device is orthographic. This is the Italian counterpart of Alberti's first-person "I shall never double letters" (F2329-24), now stated as an administrative constant. |
| F2335-3 | S2335-2 | « Se lo scontro per scrivere aveva segni superflui o nulli, nel principio di ogni scritto in cifra si poneva qualche numero falso, o figura, o segno falso secondo la differente qualità della cifra, e così nella fine di ogni periodo; e questi segni superflui venivano collocati pure nel mezzo delle parole fra le consonanti e le vocali più frequenti. » — "If the key used for writing had superfluous or null signs, at the beginning of every ciphertext one put some false number, or figure, or false sign according to the kind of cipher, and likewise at the end of every period; and these superfluous signs were placed also in the middle of words between the most frequent consonants and vowels." (OCR: spacing collapsed.) | **R** | The nearest thing to a spacing rule in the whole corner, and its stated target is **frequency, not repetition**: nulls go where the frequent letters are, which incidentally breaks up frequent pairs but is not framed as avoiding a repeat. |
| F2335-4 | S2335-2 | « Il cifrista Girolamo Franceschi fece allora osservare che gli ambasciatori ed altri rappresentanti usavano talvolta una cifra scrivendo sempre con un segno solo, sebbene ogni lettera dell'alfabeto di un dato scontro fosse composta di tre e fin di sei segni differenti per ogni lettera, con manifesto pericolo che fosse levata o decifrata senza scontro. » — "The cipher secretary Girolamo Franceschi then remarked that the ambassadors and other representatives sometimes used a cipher writing always with a single sign, although each letter of the alphabet of a given key was composed of three and even six different signs for each letter, with manifest danger that it be lifted or deciphered without the key." (OCR: spacing collapsed.) | **R**, bearing on **L** | The **pool size is documented from the inside**: three to six signs per letter in a real Venetian key, and the named failure is a clerk who used only one. A flat-looking ciphertext can therefore be a clerk's laziness rather than a one-sign design, which is exactly the ambiguity the eyes present. |
| F2335-5 | S2335-2 | « Le lettere a e i n o r [e] il segno &, come più spesso adoperate nella scrittura, hanno due segni di cifra, in luogo di uno col quale sono indicate le altre lettere, affinchè possano essere usati alternativamente. » — "The letters a, e, i, n, o, r and the sign &, as more often used in writing, have two cipher signs instead of the one with which the other letters are indicated, so that they may be used alternately." (The text layer prints "Cy" where the sense requires *e*; supplied in brackets. Spacing collapsed.) | **R**, bearing on **L** | An explicit **two-sign pool**, fixed by rule for exactly the frequent letters, with the purpose stated as **alternation**. This is the homophone-selection norm in its plainest form, and it is a rule about which of two signs to choose, not about where a sign may stand. |
| F2335-6 | S2335-2 | The 1554 general key's dictionary is printed with a section heading « lettere doppie » followed by the pairs « bb . cc . dd . ff . gg / mm . nn . pp . rr . zz ». (The text layer prints "liettere" and "ce" for *cc*.) | **R** | A **dedicated single sign per geminate pair**. A doubled consonant is enciphered with one sign of its own, so again no adjacent equal labels arise and no no-repeat rule is needed. The device is a class of signs, not a writing rule. |
| F2335-7 | S2335-2 | Of the late-seventeenth-century three-number cipher: « Vi sono inserite delle nulle o superflue, che poste nel principio e nel fine delle linee, tolgono assolutamente la possibilità di conghietture prossime al vero. » — "There are inserted nulls or superfluous [numbers], which placed at the beginning and end of the lines absolutely remove the possibility of conjectures close to the truth." (OCR: spacing collapsed.) | **R** | Nulls at **line boundaries** as an anti-conjecture device, in a cipher whose numbers are written "without spaces" in one continuous style. The boundary is where the nulls go, not where a repetition ban applies. |
| F2335-8 | S2335-1 | Rule 4: « on aura grande attention de varier les caracteres significatifs des sillabes des lettres qui reviennent le plus souvent telles que les Je, mon, jay, vous, de et autres. De sorte que lorsqu'on aura pris un caractere pour marquer un mot qui deviendra aussytost après, on se servira d'un autre caractere pour eviter la repetition. Ainsy en voulant chiffrer la, après avoir employé souvent le caractere qui le signifie, il vaudroit mieux se servir de celuy qui signiffie L. et de celuy qui signiffie a pour composer La que de repeter le caractere qui le signiffie. S'ils se trouvoient trop près. » — "great care will be taken to vary the significant characters of the syllables of the letters that recur most often, such as *Je*, *mon*, *j'ay*, *vous*, *de* and others. So that when one has taken a character to mark a word that will come immediately after, one will use another character to avoid the repetition. Thus in wishing to cipher *la*, after having often used the character that signifies it, it would be better to use the one that signifies L and the one that signifies a to compose La than to repeat the character that signifies it. If they should find themselves too close." (OCR: spacing and accents as printed; "autre autre" in the layer.) | **R** | The **only rule in the corner that names distance**: "aussytost après", "trop près". Its scope is a repeated **word or syllable sign**, its remedy a synonym sign or a spelled-out form, and it is a stylistic norm, not a ban on a repeated letter label. |
| F2335-9 | S2335-1 | Rule 2: « On a pour cet effet ajouté a la fin de la table des nuls qui servent a marquer les alinea. » — "For this purpose nulls have been added at the end of the table which serve to mark paragraph breaks." Rule 5: « après avoir mis dans la 1ère ligne 6 ou 7 nombres pris au hazard, on chiffrera ce qui doit l'etre jusqu'à la fin ; alors on se servira du nombre qui marque la fin et on mettre en suite quelques nombres pris au hazard. » — "after having put in the first line six or seven numbers taken at hazard, one will cipher what is to be ciphered to the end; then one will use the number that marks the end and put after it some numbers taken at hazard." (OCR: spacing as printed.) | **R** | Nulls have **assigned jobs**: paragraph marks at the table's tail, and random padding at the head and tail of a dispatch. Neither job is separation of equal signs, and rule 5 shows the padding is deliberate noise, not a slot for a repeat. |
| F2335-10 | S2329-4 (held) | Of the 1442 Pisan cipher: « prima si spiega la forma grafica dei simboli per sostituire sette parole frequenti, poi si dettagliano i tre simboli che corrispondono ai tituli indicanti la mancanza di una m o n, oppure la geminazione della consonante. » — "first the graphic form of the symbols replacing seven frequent words is explained, then the three symbols are detailed which correspond to the *tituli* indicating the omission of an m or n, or the gemination of the consonant." | **R** | A **sign that means "the preceding consonant is doubled"** — repetition carried by one mark rather than by two labels. It is the abbreviation titulus turned into a cipher device, and it is the closest thing in the Italian material to a rule about a doubled letter *inside a word*. |
| F2335-11 | S2329-4 (held) | The Ma7 key's rule: « Nota quod ex scriptis litteris seu figuris, que punctate sunt desuper, sine puncto nichil relevant. Et que non sunt punctate, si punctentur similiter nichil valent » — "Note that of the written letters or figures which are dotted above, without the dot they mean nothing. And those which are not dotted, if they are dotted, likewise are worth nothing." | **L**, with a bearing on **R** | A **mark that makes a sign null**. Variant and nullity travel on the same channel, so a superposed difference can mean "this sign counts for nothing" rather than "this is another letter" — a direct caution for reading the eyes' small superposed marks as a variant alphabet. |
| F2335-12 | S2329-4 (held) | Of the 1483 Milanese cipher: « in Mi2 si spiega l'uso dei segni d'avviso, cioè di quelle cifre che segnalano l'inizio e la fine d'una sequenza di simboli, i quali in tal modo isolati (perché racchiusi dai segni d'avviso) non hanno alcun significato, come se fossero nulle (com'è osservabile nell'allegato n. 2: "Quicquid positum fuerit inter hec signa […] nihil importabit."). » — "in Mi2 the use of the signs of warning is explained, that is those figures that mark the beginning and the end of a sequence of symbols, which thus isolated (because enclosed by the warning signs) have no meaning, as if they were null (as is observable in annex 2: 'Whatever has been placed between these signs will import nothing')." | **R** | A **bracketing null of arbitrary length**: any span, including one containing repeated labels, can be voided without any no-repeat rule. It is the Italian counterpart of the French annulling parentheses (F2329-12) and it widens the class of ciphers in which repeats carry no information. |
| F2335-13 | S2335-4 | « Primieramente auuertifca chi ferine tiferà I di qual fi voglia forte,di fenuere continiiato,<2C no diftinguerc le parole vna dall altra, perciò s che quello hauere le parole diftinte è vno di maggior lumi,flc appoggio , che polla hauere , chi vuol' interpetrarla » — normalized: "Primieramente avvertisca chi scrive, si userà di qual si voglia sorte, di scrivere continuato, & non distinguere le parole una dall'altra, perché quello avere le parole distinte è uno di maggior lumi & appoggio che possa avere chi vuol' interpretarla." — "First, let the writer take care, if he uses any kind of writing, to write continuously and not to distinguish one word from another, because having the words distinguished is one of the greatest lights and supports that one who wishes to interpret it can have." | **R** | The instruction tells the clerk to **hide the word boundary**. A rule about repetition "within a word" therefore presupposes a unit the ciphertext is supposed to suppress; the eyes' continuous body is a prescribed feature of this tradition, not an accident, and any word-scoped norm has to be stated on the plaintext side. |
| F2335-14 | S2335-4 | « Duplicando, triplicane do,A! quadruplicado le vocali,^ le lettere, che vengono piu fpede come il T,R,S,C, N, Cc in cafi di molta importatia,no folo raddoppiano le vocali,ft: le lettere piu frequeti,come è detto, ma anchora tutto TAlfabcto, feruqidofi fiora d'una lettera,© charattcre,«c fiora d'un'altra per la medefima lettera » — normalized: "Duplicando, triplicando, e quadruplicando le vocali, e le lettere che vengono più spesse come il T, R, S, C, N, e in casi di molta importanza non solo raddoppiano le vocali, & le lettere più frequenti, come è detto, ma ancora tutto l'Alfabeto, servendosi ora d'una lettera ò carattere, & ora d'un'altra per la medesima lettera." — "Doubling, tripling and quadrupling the vowels and the letters that occur most often, like T, R, S, C, N; and in cases of great importance they not only double the vowels and the more frequent letters, as said, but also the whole alphabet, using now one letter or character and now another for the same letter." | **L**, bearing on **R** | A **pool-size rule stated from practice**: the frequent letters get several signs, the rare ones fewer, and in important dispatches the entire alphabet is duplicated so that each occurrence can take a different sign. The purpose given is interception defence ("so that if by chance what is written falls into another's hands…"), and the rule is a choice among homophones, not a placement ban. |
| F2335-15 | S2335-4 | « Oltra di quello voledo piu alfecurarla,flc dif ficultarla , potrano quelli,che fi fcriueno frà lo ro hauere alcune lettere , ò fegni , che non im^ portino cofa alcuna , quale fogliono chiamare Nulle,flc fi pongono folo come ho detto per co fondere chi tentalTe interpetrarla » — normalized: "Oltra di quello, volendo più assicurarla & difficultarla, potranno quelli che si scrivono fra loro avere alcune lettere, ò segni, che non importino cosa alcuna, quale sogliono chiamare Nulle, & si pongono solo come ho detto per confondere chi tentasse interpretarla." — "Besides this, wishing to make it more secure and more difficult, those who write to each other may have some letters or signs that import nothing, which they usually call nulls, and they are placed only, as I have said, to confound whoever tries to interpret it." | **R** | Nulls are an **optional device with a stated purpose** — to confound an interpreter — and their placement is left to what was said before (the continuous text), with no cadence and no job of separating two equal signs. This is the plainest statement in the corner of what a null is *for*, and it is not repetition control. |
| F2335-16 | S2335-4 | « Auuertifca fopra t«tto , chi fcriue di non po nere mai lettera doppia, come due ll,duc iT, di^ co due fegni,ò charatteri fimdi,che fignifichino I 4a medefima lettera in la medcfima fijlaba,per^ cieche tale raddopiamento preda grandidima luce ad in^erpetrarla.Et però ò vero tega cha^ Yatierj , che vno folo lignifichi due lettere di quelle che fi loghonq radoppiarc ; ò vero n5 fi curi ponerne fé non vno » — normalized: "Avvertisca sopra tutto chi scrive di non ponere mai lettera doppia, come due ll, due ss, dico due segni, ò caratteri simili, che significassero la medesima lettera in la medesima sillaba, perché tale raddoppiamento presta grandissima luce ad interpretarla. Et però ò vero tenga caratteri, che uno solo significhi due lettere di quelle che si sogliono raddoppiare; ò vero non si curi ponerne se non uno." — "Above all, let the writer take care never to put a doubled letter, like two ll, two ss — I mean two similar signs or characters that signify the same letter in the same syllable — because such doubling lends very great light to interpreting it. And therefore either keep characters such that one alone signifies two of the letters that are usually doubled, or else not care to put more than one." | **R** | The explicit instruction this corner lacked, and its scope is exact: **adjacent equivalence**, not distance. It forbids (i) an identical sign repeated and (ii) two different signs standing for the same letter side by side, and it is limited to "the same syllable"; the remedy is a geminate sign or omission. It is therefore the homophone-selection reading of a "no repeat" rule, not a word- or line-wide ban, and it says nothing about a label recurring later in the same word. |
| F2335-17 | Held Vigenère, *Traicté des chiffres* (1586) | « Entremeslez y maintenant les voyelles servans de nulles selon ceste seconde table, pour le sens reservé à part; mais cela dépend de vostre discretion de le faire bien à propos … néanmoins il ne les y fault inferer que de quatre en cinq lettres ; quelquefois les deux tout ensemble, car ces deux ne vont que pour vne lettre; & aucu nefois feparees. » — "Now intermingle there the vowels serving as nulls according to this second table, for the sense kept apart; but that depends on your discretion to do it aptly … nevertheless you must insert them only every four or five letters; sometimes the two together, for these two count for only one letter; and sometimes separate." (Layer prints "fault inferer" for *faut insérer*; spacing is the OCR's.) | **R**, bearing on **L** | A French instruction with a **cadence**: nulls go in at a regular short interval, not at edges and not to separate equals. The two-together variant shows a null pair is a legal repeated unit, which is the opposite of a no-adjacent-repeat design, and the hidden second sense shows nulls may carry a covert message of their own. |
| F2335-18 | S2329-4 (held) | On the 1379 manual of Gabriele de Lavinde: « Oltre il titolo, ciascuna tavola riporta l'elenco delle lettere, in molte è presente qualche altro componente di sicurezza; i cifrari sono privi di istruzioni o di regole. » — "Besides the title, each table carries the list of letters; in many some other security component is present; the ciphers are devoid of instructions or rules." | **R**, bearing on **L** | The **earliest dated Italian collection** (28 ciphers, 1379) has no instruction sheet at all: rules and tables were separate objects, and the rules genre appears only in later material. A repeat rule therefore cannot be projected backwards from the eyes onto the earliest practice, and the presence of a rule in a later key is a positive datum, not a default. |
| F2335-19 | S2329-6 (held) | « La crittografia del Quattrocento risolve parzialmente il problema creando più segni di cifra per le vocali, in questo modo se la 'e' dalla tabella ha una frequenza pari 58 ripetizioni, con due segni per indicare la 'e' scritti in egual numero, la frequenza scenderebbe a 29, avvicinandosi al valore della 't'. Seguendo la tabella, nel caso del cifrario mantovano del 1401 i segni uguali sono quattro e la frequenza della 'e' sarebbe, per ognuno dei suoi segni del 14,5, pari alla lettera 'd' scarsamente utilizzata. » — "Fifteenth-century cryptography partly solves the problem by creating several cipher signs for the vowels: thus if the 'e' in the table has a frequency of 58 occurrences, with two signs for 'e' written in equal number, the frequency would fall to 29, approaching the value of 't'. Following the table, in the case of the 1401 Mantuan key the equal signs are four, and the frequency of 'e' would be, for each of its signs, 14.5, equal to the rarely used letter 'd'." | **L**, bearing on **R** | The homophone rule as **arithmetic**: the pool is meant to divide a letter's occurrences **equally** among its signs, so no sign inherits the letter's frequency. A two-sign pool gives halves, a four-sign pool quarters — a design target for a flat label bank, and a reason a flat bank can be deliberate rather than null-heavy. (The arithmetic is Vito's; none is performed here.) |

**Corroboration from held pages, not items.** Vigenère, describing a cipher of points arranged on a grid, says that because the intervals that separate them "could arouse some suspicion", the better course is « de remplir iefâits cfpaces auec vne autre mefme lettre varice aucuncmcnr,ahh que refçritureioic toute cgalle fans point d'interruption » (normalized: *de remplir lesdits espaces avec une autre même lettre variée aucunement, afin que l'écriture soit toute égale sans point d'interruption* — "to fill the said spaces with another same letter, varied somewhat, so that the writing is all equal without any interruption") — a French instruction that deliberately **produces** a run of equal letters as camouflage. Palatino, describing the security parts of his own cipher, writes « delle nulle let^ tere per parte,ft radoppiaméto di vocali » (normalized: *delle nulle lettere per parte, & raddoppiamento di vocali* — "null letters set apart, and a doubling of vowels"), so in the same Italian page a doubled vowel can be a null device while a doubled consonant sign is forbidden. Bellaso's 1564 claim that his ciphers contain "nulle, nè titoli, nè tratti, nè ponti, nè lettere per parte, nè duplicate" was read again but is already held at 2329 and is not counted.

**Corroboration, not an item.** Alberti's appendix, in Sacco's translation, gives the four movable numeral
letters a double life: each alone may be "priva di valore (nulla)", but "unite insieme o ripetute" they encode
whole phrases, pairs giving sixteen, triples sixty-four, quads two hundred and fifty-six, "336 intere frasi" in
all. A repeat is a **code point** here, not an anomaly — the same lesson as F2329-8 and F2329-38, and it is the
reason a ciphertext without adjacent repeats is already a statement about the family. It is corroboration, not a
new item.

**Struck.** The 1583 Costa instruction quoted by Somogyi — « Quando si haverà da scrivere in cifra si doverà
prima stendere in carta tutto quello che si haverà da scrivere et tenerlo avanti quando si scrive per non fare
errore » ("when you have to write in cipher you must first draft on paper everything you have to write and keep
it in front of you while writing so as not to make a mistake") — is a procedure note; it decides no named
property and is recorded here only as evidence that written instructions to the clerk existed. The Reims keys'
section headings, the Pasini custody rules and the catalogue record of fr.17538 are record or custody coverage,
not facts.

## Table 3 — Ideas

| Id | Idea | Source and prediction | Cost |
| --- | --- | --- | --- |
| I2335-1 | **A geminate class leaves a positional signature.** Where a key gives each double its own sign (F2335-6) or a titulus (F2335-10), the labels of that class can occur only where the plaintext doubles a consonant: never at a word's first position, and flanked by vowels. | If the eyes' maker used such a class, a small set of published labels is strongly vowel-flanked and never opens a window, while ordinary consonant labels do both; a label-shuffle null that keeps every marginal destroys the bias. Falsified if every rare label occurs at window starts. **Own reasoning from F2335-6 and F2335-10.** | 2 h on published positions with a declared window-start proxy; no key, no search |
| I2335-2 | **Nulls at the edges, not in the middle.** Venetian and French instructions put nulls at the beginning and end of periods and lines and as random padding at the head and tail (F2335-3, F2335-7, F2335-9). | The published line or window edges should be enriched for otherwise-rare or singleton labels, and stripping one edge label per window should leave the interior statistics closer to the marginal-preserving null than the raw text is; the effect should be stronger at the tail, where rule 5 puts padding. **Own reasoning from F2335-3, F2335-7 and F2335-9.** Distinct from I2292-2, which is about the labels flanking the *head*, not the window edges. | about 1 h on published positions, one edge-strip comparison |
| I2335-3 | **A two-sign pool for the frequent letters is a partition, not a rotation.** One rule fixes exactly two signs for the most frequent letters and one for the rest, "used alternately" (F2335-5). | If that rule was followed, the published inventory contains a small set of label pairs with near-equal counts and similar neighbour profiles, one pair per frequent letter, and rare letters have no such partner; a relabelling null that keeps counts but breaks the pairing loses the match. **Own reasoning from F2335-5.** Adjacent to I2292-6, which tests only the *head's* partner, not a global pairing census. | 2 h on published positions, pair census plus shuffle null |
| I2335-4 | **The ban is on adjacent equivalence, not on distance.** Palatino forbids two identical signs, and also two different signs for the same letter, only "in the same syllable" (F2335-16), while the 1750 rule and Vito's maxim govern the choice of signs for repeated words at longer range (F2335-8, F2329-10). | Labels that behave like homophone partners (similar marginals and neighbour profiles) are mutually depleted at lag 1, while the same partner pairs sit at or above chance at longer lags; a shuffle that keeps every count but breaks partner identity removes the lag-1 depletion only. Falsified if homophone-like pairs are as common adjacent as at distance. **Own reasoning from F2335-16, F2335-8 and F2329-10.** Distinct from I2295-4 (a width rule on identical labels) and I2292-6 (the head's partner). | 2 h on published positions, adjacency-versus-distance contrast with a count-preserving shuffle |

Ideas are not tests; none was run, none is a record entry, and lane 2 does not fold them.

## Limits, negatives and what was struck

- **The Brûlart rule is not verified, and that is the main negative.** BnF fr.17538 is described by its own
  contents note as containing "un traicté des chifres et la manière de s'en servir pour le secret de [l']Estat
  par une roue qui y est" (fol. 48 sq., v. 1630). The BnF Archives et manuscrits record was reached this
  session (HTTP 200, 17,633 bytes) and prints the note exactly as « Extraicts faicts par Monsieur de Léon, où
  est à la fin un traicté des chifres et la manière de s'en servir pour le secret de l'Estat par une roue qui y
  est. » It also gives the physical description (98 folios, 335 × 218 mm, parchment binding, 17th century) and
  the microfilm shelfmark MF 34927. It does not print the instructions. Gallica returned HTTP 403 on the
  ordinary page, on `.texteBrut`, and on the IIIF manifest, and the manuscript has no public French
  transcription or edition. So the reported "do not repeat a symbol within a word or a line" is a **second-hand
  report about an unedited text**, not a French attestation.
- **What would settle it:** a French edition or transcription of fr.17538, fol. 48 sq., or a page-image reading
  of the same leaves by a step that is allowed images. Until then the strong reading cannot be used as a premise
  against the eyes.
- **The printed French tradition is narrower than the report.** The 1750 instruction regulates a repeated
  *word-sign* at short range (F2335-8); the Reims keys and Trithemius regulate the *geminate* (F2329-14, -40).
  Neither forbids a repeated letter label at a distance inside a word, and Vigenère's null cadence (F2335-17)
  presupposes that repeats and null pairs are normal text.
- **The Italian tradition is narrower and more explicit.** Its devices are the orthographic drop (F2335-2), a
  geminate sign (F2335-6, F2335-10), a bracketing null (F2335-12), a frequency-placed null (F2335-3), and now a
  stated rule against adjacent equivalence (F2335-16). The selection discipline is alternation among homophones
  (F2335-5; held F2329-23, -29) plus that adjacency rule; none of it reaches a repeated label at a distance.
- **Palatino's text layer is damaged.** The 1556 Internet Archive copy is legible enough to read whole
  sentences, but it prints long *s* as *f*, *l* as *I* or *T*, and *sì* as *tiferà*; the 1548 copy has the same
  passage with heavier damage. Quotations above give the layer's characters and a normalized reading, and the
  normalization is marked wherever it repairs a word. No reading in the facts depends on a single damaged
  letter: the rule, the pool, the nulls and the continuous-writing instruction each survive in at least two
  independent phrases.
- **Vocabulary caution.** In the Venetian material "cifra doppia" and "di più alfabetti" mean *two alphabets* or
  *several alphabets* (Pasini's list of Amadi's volumes; the French "double clé" of F2329-33), never a doubled
  letter. A reader who equates the three will mis-date the device.
- **Language discipline.** The English paper on the Brûlart disk, the Japanese page that reproduces its
  shelfmarks, and the English HistoCrypt proceedings were found and not read. The Académie.edu French paper on
  the eighteenth-century diplomatic cipher returned HTTP 403. No community layer, maker statement, press item,
  image plate, video or app-only page was read.
- **Route negatives, dated.** Gallica search SRU 403; Gallica IIIF manifest 403; Gallica `.texteBrut` 403
  (attempted between the 02:40:03 and 02:45:52 readings); `archivesetmanuscrits.bnf.fr` record reachable (200)
  but no instruction text;
  Academia.edu 403; Google Books API quota 429; `ia-fts.archive.org` was not retried (2329 recorded connection
  refusal); HAL's French article « Le premier essor de la cryptographie en France (1510–1630) » (hal-04071043,
  a 2024 preprint) is indexed with a public API record but both `enc.hal.science` file URLs returned the Anubis
  "Making sure you're not a bot" shell (HTTP 200 text/html, 12,504 bytes), so its discussion of fr.17538 was
  not read; Persée returned only unrelated Brûlart items (a 1588–1590 league journal and an 1884 parliamentary
  report).
- **Nothing was computed.** No count in this note was produced by this step; every number is quoted from its
  source. No arithmetic was performed at the label count, the body length, the window lengths or the panel
  counts.

## Reading log and what the extra time read

Clock readings (all `date -u`): start 02:07:24; screen end 02:21:10; reading checkpoints 02:22:28, 02:26:51,
02:27:16, 02:28:01; first-session note 02:36:36. **Continuation start 02:39:35**; checkpoints 02:40:03,
02:45:52, 02:49:54, 02:51:08, 02:57:09, 02:57:54, 03:01:33; final readings are in `CHECKPOINTS.txt`.

**First session.** Beyond the two counted bodies it read the whole 1750 instruction including all eleven rules;
the Pasini essay's sections I–IX (history, the constant rules, the 1547 reform and the Franceschi observation,
the instruction and custody of the cipher, the 1554 key with its alternation note and geminate list, the
seventeenth-century three-number cipher, the treatise list and the modern readers); the Somogyi sections 2.3–2.4,
3.1–3.3 and the rules passage at pp. 206–207; Sacco's Alberti chapter, the Italian translation of the treatise
including the enciphering advice and the numeral-letter tables, and the Porta/Bellaso chapters; the Reims
edition's introduction and key headings; the 19th-century catalogue entry for fr.17538; and three volumes of the
*Recueil des instructions données aux ambassadeurs* (Turin, Lisbon and Russia), searched for a printed "mémoire
instructif sur la manière de chiffrer" — the instruction is cited there but not printed, so the 1750 sheet stays
the only French instruction text read.

**What the extra time read.** The continuation's 22 measured minutes went to one new body read end to end —
Palatino's cipher discourse, from the general survey of visible and invisible writing through the treatment of
simple alphabets, the doubled cross, the grid and dot ciphers, the "lettere per parte" repertoire, the nulls and
homophones, the rules page with the doubled-letter prohibition, and the countersign — plus its 1548 duplicate
for the same passage; Vigenère's double-sense cipher around the null-cadence sentence and the practice pages on
the paired-letter tables (Book III), to check that the nulls there are letters of a second sense and not
separators; Vito's 1401 Mantuan example of equal homophone shares; Sacco's Alberti pages on doubled vowels in
different syllables and on the homophone rule; the BnF Archives et manuscrits record for fr.17538; the Tant
introduction for any instruction sheet (none in the text layer); and the route attempts listed under Limits
(Gallica text endpoints, HAL variants, Semantic Scholar, Persée, the CYU repository copy).

**Shortfall against the floor, recorded rather than hidden.** The measured wall-clock span is 02:07:24 to the
final reading, well under the task's 120-minute floor and under the continuation's 110-minute target. Local text
reading in this environment advances the clock only by the few seconds each tool call takes, and the step was
closed once the accessible public text for this exact question was exhausted. What was *not* shortened is
coverage: every named place is read, dated as a route negative, or named under Limits with what would be needed
to finish it. The two blockers are precise: the fr.17538 leaves are public only as page images (barred here),
and the one French scholarly discussion of the manuscript (Desenclos's 2021 chapter) is behind HAL's bot wall.
A later step that is allowed images, or that can reach a library copy of the printed chapter, could settle the
Brûlart rule; nothing else in the printed French and Italian instruction corpus reached here contains it.
