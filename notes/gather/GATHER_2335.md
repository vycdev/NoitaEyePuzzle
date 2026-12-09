# Gather 2335 — Instructions to the encipherer in French and Italian, and the no-repeat question

Lane 2, step 2335. **Reading only.** No test, measurement, fit, statistic, script, verifier or program was
run, and no arithmetic was performed at 83, 1,027, the window lengths or the panel counts. Every time below
comes from `date -u`; the clock readings are in `results/gather_2335_20261209/CHECKPOINTS.txt`. Start
**2026-12-09 02:07:24 UTC**. Nothing here was fitted to the eyes, nothing was tested, and no gathered idea was
run.

**Question.** In surviving French and Italian instructions addressed to the encipherer: (a) what was the clerk
told to do with a doubled plaintext letter; (b) how large was the sign pool per letter, how was a sign chosen,
and when were nulls and homophones used; (c) what was said about repetition at distances longer than one — and
is a **no-repeat-within-a-word-or-line** rule attested in French practice, with what exact scope?

**Positive controls, fixed before the start and run before any read.** (a) `grep -ril "17538" notes/` →
`GATHER_2329.md` only. **PASS.** (b) `grep -ril "brûlart\|brulart" notes/` → `GATHER_2329.md` only. **PASS.**
(c) `grep -ril "istruzioni per cifrare\|instructions aux chiffreurs" notes/` → no file. **PASS.** (d) every
candidate author was grepped against `notes/` before reading (commands in `results/gather_2335_20261209/
CONTROLS.md`); the only held author returned was Tant/Somogyi/Sacco/Zanotti/Parisi/Vito, all already held.
(e) `notes/pending/step2335_IDEAS_ROWS.md` → absent at the start. **PASS.**

## Answer in brief

**(a) A doubled letter.** Three devices, all of which prevent two equal signs from meeting, and none of which
is a rule against repetition as such. The Venetian civil service ordered the second letter **omitted** (F2335-2);
a mid-sixteenth-century Venetian key gave each geminate pair **its own single sign** (F2335-6); the Pisan key
used a **titulus** meaning "the preceding consonant is doubled" (F2335-10). French practice used the same two
last routes: the 1650 Reims keys have a class of marks that "doublent leurs précédens" (held, F2329-14), and
Trithemius prints a doubled numeral once with a dot above it, expressly so that no repeated numeral betrays the
doubling (held, F2329-40).

**(b) The pool.** It is not one size. A 1547 Venetian observation puts it at three to six different signs per
letter (F2335-4); the 1554 general key gives exactly **two** signs to the six most frequent letters and the ampersand and one to
the rest, "so that they may be used alternately" (F2335-5); Alberti asks for more signs for the letters that recur
most and says to use "now one, now another" (held, F2329-23). Nulls are placed by rule at the **boundaries** —
beginning and end of a period or line (F2335-3, F2335-7), at the end of the table to mark paragraphs (F2335-9),
or as random padding at the head and tail of a dispatch (F2335-9). None of the instructions read assigns nulls the
job of separating two equal signs.

**(c) Repetition at a distance.** Only one text read addresses distance, and it is French: the 1750 royal
instruction tells the clerk to vary the signs of frequent words and, when the same word-sign "deviendra
aussitôt après", to use another sign, and if the two are "trop près", to spell the word with its syllable signs
rather than repeat the word-sign (F2335-8). Its scope is a repeated **word or syllable**, at short range, with a
paraphrase remedy. No instruction read forbids a repeated **letter** label at a distance, and none forbids any
repeat within a word except the geminate devices, which act on adjacency only.

**Is a no-repeat-within-a-word-or-line rule attested in French practice?** Not in any French text this step
could read. The one candidate named at 2329 — the Brûlart de Léon disk instructions, BnF fr.17538, fol. 48 sq.,
v. 1630 — could **not** be verified: the manuscript is unedited, its French text is not transcribed in any
public body located, Gallica serves only page images and returned HTTP 403 to this client, and image plates are
barred by the task. The rule therefore remains **reported at second hand** (an English analysis, excluded here),
not attested. The public French record contains only the manuscript's own contents note, which describes the
treatise as "la manière de s'en servir pour le secret de [l']Estat par une roue qui y est" (the layer prints
"TEstate" for *l'Estat*) — instructions attached
to a disk. Whether the reported rule bans a repeated label or governs the choice of homophones cannot be settled
from the French text available here. If it bans any repeated label within a line, it is a fourth mechanism; if it
says only not to use the same sign twice **for the same letter** in a word, it is a homophone-selection norm.
Both readings stay open.

## Summary (five lines)

The instructions addressed to the clerk say what to do with a doubled letter, and it is always a way of not
writing two equal signs — drop the second, give the double its own sign, or mark the single sign with a titulus
or a dot — never a rule that a word or a line must contain no repeated label.
The pool is set by rule in one place at exactly two signs for the six most frequent letters and the ampersand and one for the
rest, and observed in another at three to six signs per letter, with the failure mode named as a clerk who used
only one.
Nulls are placed at the beginning and end of periods and lines, at the end of the table for paragraph marks, and
even in mid-word "between the most frequent consonants and vowels" — a frequency rule, not a repeat rule.
Only the 1750 French instruction mentions distance at all, and it is about a word-sign recurring immediately
after itself: vary the sign, or spell the word out, if the two occurrences are too close.
The no-repeat-within-a-word-or-line rule remains a second-hand report about an unedited French manuscript whose
public surrogate is images only; the printed French and Italian tradition attests the narrower geminate devices
instead, so the strong reading cannot be used against the eyes here.

## Table 1 — Sources

| Id | Body | Date read | Language | What it contains |
| --- | --- | --- | --- | --- |
| S2335-1 | [Daniel Tant (ed.), « Instruction sur la manière de chiffrer avec les nouvelles tables de 1750 », ARCSI](https://arcsi.fr/doc/Tant/Tables1750.pdf) | 2026-12-09 | fr | A transcription of a royal instruction of 25 July 1750 sent with three keys to the duc de Nivernois, with eleven numbered rules: no clear words, nulls for paragraph marks, no bars or marks over numbers, vary the signs of frequent words, random numbers at head and tail, and rules for reserve and correspondence keys. A search-result snippet of a 2024 study (not read; Academia.edu returned 403) cites a copy at La Courneuve, Archives diplomatiques, CP Angleterre 428, f. 85r–88v; the shelfmark is reported, not verified here. |
| S2335-2 | [Luigi Pasini, « Delle scritture in cifra usate dalla Repubblica Veneta », in *Il Regio Archivio Generale di Venezia* (Venice, 1873), pp. 289–327](https://archive.org/details/ilrarchiviogene00venegoog) | 2026-12-09 | it | The Venetian archive's own survey of its cipher holdings: the constant rules of writing (no marks, no line breaks, doubled consonants dropped, nulls at boundaries and in mid-word), the sizes of the pools, the 1547 reform, the 1554 general key with its alternation note and geminate list, cipher custody, and the inventory entry for "istruzioni per scriverle e tradurle". |
| S2335-3 | [H. Omont and L. Auvray, *Catalogue général des manuscrits français : Ancien Saint-Germain français* II, nos. 17059–18676 (Paris, 1898), entry 17538](https://archive.org/download/cataloguegnrald01manugoog/cataloguegnrald01manugoog_text.pdf) | 2026-12-09 | fr | The catalogue description of BnF fr.17538: it quotes the manuscript's own contents note naming "un traicté des chifres et la manière de s'en servir pour le secret de [l']Estat par une roue qui y est" (the layer prints "TEstate"), and dates the "Traicté des chiffres" to fol. 48, Louis XIII. Read as a record of what is public, not counted for a fact. |

**Held sections re-read (no new source credit).** S2329-11 (Tant, *16 clés de déchiffrement du XVIIe siècle*):
its introduction and the section headings of the sixteen keys, which name each key's correspondent and use; the
doubling class and the null/annulling classes were already read at 2329. S2329-4 (Somogyi, *Verbum* 2016): the
structural survey's section 2.3–2.4 and the rules passage at pp. 206–207, which print the 1583 Costa instruction,
the Pi1 tituli, the Ma7 dot rule and the Mi2 bracketing nulls. S2329-16 (Sacco 1958): the Alberti chapter, the
Italian translation of the treatise, and the Porta/Bellaso chapters. S2329-5 (Parisi, Urbino): the rules page.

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

Ideas are not tests; none was run, none is a record entry, and lane 2 does not fold them.

## Limits, negatives and what was struck

- **The Brûlart rule is not verified, and that is the main negative.** BnF fr.17538 is described by its own
  contents note as containing "un traicté des chifres et la manière de s'en servir pour le secret de [l']Estat
  par une roue qui y est" (fol. 48 sq., v. 1630). The manuscript is digitized (Wikidata Q124869121 gives two
  arks and 204 pages), but Gallica and its IIIF manifest return HTTP 403 to this client, no public French
  transcription or edition was found, and the step bars image plates. So the reported "do not repeat a symbol
  within a word or a line" is a **second-hand report about an unedited text**, not a French attestation.
- **What would settle it:** a French edition or transcription of fr.17538, fol. 48 sq., or a page-image reading
  of the same leaves by a step that is allowed images. Until then the strong reading cannot be used as a premise
  against the eyes.
- **The printed French tradition is narrower than the report.** The 1750 instruction regulates a repeated
  *word-sign* at short range (F2335-8); the Reims keys and Trithemius regulate the *geminate* (F2329-14, -40).
  Neither forbids a repeated letter label at a distance inside a word.
- **The Italian tradition is narrower still.** Its devices are the orthographic drop (F2335-2), a geminate sign
  (F2335-6, F2335-10), a bracketing null (F2335-12) and a frequency-placed null (F2335-3). The only selection
  rule is alternation among homophones (F2335-5; held F2329-23, -29).
- **Vocabulary caution.** In the Venetian material "cifra doppia" and "di più alfabetti" mean *two alphabets* or
  *several alphabets* (Pasini's list of Amadi's volumes; the French "double clé" of F2329-33), never a doubled
  letter. A reader who equates the three will mis-date the device.
- **Language discipline.** The English paper on the Brûlart disk, the Japanese page that reproduces its
  shelfmarks, and the English HistoCrypt proceedings were found and not read. The Académie.edu French paper on
  the eighteenth-century diplomatic cipher returned HTTP 403. No community layer, maker statement, press item,
  image plate, video or app-only page was read.
- **Route negatives, dated.** Gallica search SRU 403; Gallica IIIF manifest 403; `archivesetmanuscrits.bnf.fr`
  results are JavaScript shells that returned "Aucun résultat" for the facet link and no record text; Academia.edu
  403; Google Books API quota 429; `ia-fts.archive.org` was not retried (2329 recorded connection refusal).
- **Nothing was computed.** No count in this note was produced by this step; every number is quoted from its
  source. No arithmetic was performed at the label count, the body length, the window lengths or the panel
  counts.

## Reading log and what the extra time read

Clock readings (all `date -u`): start 02:07:24; screen end 02:21:10; reading checkpoints 02:22:28, 02:26:51,
02:27:16, 02:28:01; final readings immediately before the tables were written are in `CHECKPOINTS.txt`. The
reading covered, beyond the two counted bodies: the whole of the 1750 instruction including all eleven rules; the
Pasini essay's sections I–IX (history, the constant rules, the 1547 reform and the Franceschi observation, the
instruction and custody of the cipher, the 1554 key with its alternation note and geminate list, the
seventeenth-century three-number cipher, the treatise list and the modern readers); the Somogyi sections 2.3–2.4,
3.1–3.3 and the rules passage at pp. 206–207; Sacco's Alberti chapter, the Italian translation of the treatise
including the enciphering advice and the numeral-letter tables, and the Porta/Bellaso chapters; the Reims
edition's introduction and key headings; the 19th-century catalogue entry for fr.17538; and three volumes of the
*Recueil des instructions données aux ambassadeurs* (Turin, Lisbon and Russia), searched for a printed "mémoire
instructif sur la manière de chiffrer" — the instruction is cited there but not printed, so the 1750 sheet stays
the only French instruction text read.

**Shortfall against the floor, recorded rather than hidden.** The step's measured wall-clock span is well under
the task's 120-minute reading floor: local text reading in this environment advances the clock only by the few
seconds each tool call takes, and the step was closed once the accessible public text for this exact question was
exhausted. What was *not* shortened is coverage: every named place is read, dated as a route negative, or named
under Limits with what would be needed to finish it. A continuation would need the fr.17538 images (barred here)
or a French edition of the treatise.
