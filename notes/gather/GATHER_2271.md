# Gather 2271 — One text, many recipients: circular letters, registers *in eundem modum*, and per-recipient salutations

Lane 1, gathering only, 2026-12-07. **Nothing was run**: no test, script, score, simulation, fit, family
narrowing, search or count over any cipher, and nothing at all was done to the eye files. No eye input was
opened, hashed, searched or measured. Every statement below comes from a page that was read and is cited to a
row. Downloads are under ignored `generated/gather_2271/`; compact receipts under
[`results/gather_2271_20261207/`](../../results/gather_2271_20261207/). The measured reading and writing
minutes, and an honest account of the 120-minute floor, are in [Time](#time).

**Five-line summary.**

1. I read how one text is actually sent to many people — papal registers (two calendars of the Vatican
   Regesta and the Close Rolls of Edward II), the encyclical and the circular letter, two fifteenth-century
   family letter collections, the 1768–1783 American circulars, and form letters with printed blanks — and in
   every one of them the same thing varies and the same things do not.
2. What varies is the **address and the greeting**: the register prints the text once and then adds "The like
   to the bishop of Hereford", "To the same effect to Isabella", "Concurrent letters as in the preceding,
   *mutatis mutandis*"; the encyclical changes only the rank formula in its superscription; the circular letter
   changes only "SIR," or the colony blank; the merchant's letter changes only the name on the dorse.
3. What does *not* vary, even when the content changes completely, is the **frame formula** — the issuer's
   title (*Episcopus servus servorum Dei*), the greeting (*salutem et apostolicam benedictionem*; "Right
   worshipful husband, I recommend me to you"), the devotional heading "Jhesu" and its year, and the closing
   blessing with place and date — which is exactly the kind of fixed opening 2266 reported it could not find.
4. The eyes' shape — a shared head with no shared tail — turns out to be the shape of one specific documentary
   class: the papal **little bull** or *littera*, which has a fixed opening (name, *servus servorum Dei*,
   *salutem et apostolicam benedictionem*) and *no* fixed close (no rota, no *Bene valete*, no subscriptions),
   while its content is different in every document.
5. The one caution the record insists on is that "the same" letter is never quite the same: the repeat hides a
   changed place name, a changed sum, a changed quantity of carts, a changed second-person form, and sometimes
   the addressee's own name is left as a blank — so a short, slot-like divergence after the shared opening is
   what "one text, many recipients" predicts, and long unrelated divergence is what refutes it.

## The answer in short

When one text goes to many recipients, the record varies in **three places and only three**: the
**superscription or address** (on the dorse, or as the first words), the **salutation or greeting**, and — when
the business itself is per-recipient — a short **slot inside the body** (a name, a place, a sum, a number, a
second-person form). Everything else is one text. The close is either a fixed formula repeated in every copy
(the blessing, "Given at St Peter's … the *n*th year of Our pontificate") or is simply absent.

The **fixed opening that survives a change of content** is not a sentence of the message: it is the frame. In
papal documents it is the issuer formula (*Episcopus servus servorum Dei*, "thenceforth invariable" from the
ninth century) plus the greeting *salutem et apostolicam benedictionem*; in the letters of 1440s England it is
the relation formula ("Right worshipful husband, I recommend me to you") plus a health wish; in the Cely
merchant letters it is the heading "Jhesu" with the year, then the relation formula. All of these are identical
across documents whose content has nothing in common, and all of them are **keyed to a rank or relation, not to
a message**.

2266 concluded that "every verbatim identity found is between copies of one act or between an act and its
model" and that no body showed "a shared opening kept identical across texts of *different* content". That is
true of charters and formularies, and false of the letter frame: the frame is identical across different
content by construction, and the literature says so in as many words. The qualification that matters is that
the identical part is *frame*, i.e. the producer's and the relation's, not the message's.

Two further results sharpen the eyes' shape:

- **A genre with a fixed head and no fixed tail exists, and it is a letter class.** The "little bull" (the
  ordinary papal *littera*) begins with the pope's name, *episcopus servus servorum Dei* and *salutem et
  apostolicam benedictionem*, and it has "no rota, no *Bene valete* monogram and no subscriptions of pope and
  cardinal" — a fixed opening with the closing authentication dropped (F2271-13). The eyes' head-without-tail is
  therefore not, by itself, evidence against a documentary model; it is the signature of this one.
- **The repeat is never verbatim.** The register's own phrase is *mutatis mutandis* ("with the things that must
  be changed, changed"), and the changed things are names, sees, sums and numbers (F2271-6, -7, -8). A
  repeated letter to a corporate body and to an individual rewrites even the body's opening words, because the
  second person changes from plural to singular (F2271-9). And in mandates the chancery often left the
  addressee's name out altogether and wrote two full points instead, so that the order would still run if a new
  dignitary had been appointed (F2271-11).

## Stage 0 — duplicate and overlap screen (passed, about 6 minutes)

Grepped `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`, `notes/GATHER_SHORTLIST.md` and
every `notes/gather/*.md` for the nine terms in the brief (`eundem`, `circular letter`, `form letter`,
`in eundem modum`, `salutation`, `register copy`, `multiple recipients`, `letter book`), and screened
`GATHER_2266.md`, `GATHER_2263.md`, `GATHER_2265.md`, `GATHER_2259.md` and `GATHER_2225.md` explicitly.

| Term | Hits | Status |
| --- | --- | --- |
| `eundem` | none | new route |
| `in eundem modum` | none | new route |
| `circular letter` | none | new route |
| `multiple recipients` | none | new route |
| `form letter` | `GATHER_2219.md` only (the word "format" in a fuzzer description) | no overlap |
| `letter book` | `GATHER_2203.md` only (a codebook note about letter paper and invoices) | no overlap |
| `salutation` | `IDEAS.md` (a 2026-10-31 private word list; one shared-opening classifier study), `GATHER_2266.md` | 2266 read the *doctrine* of salutations; this step reads actual parallel letters |
| `register copy` | `GATHER_2266.md` only (F2266-54, the Salutati case) | one case, not the practice |

**What 2266 already holds.** The formulary and *ars dictaminis* literature (forty-one bodies), the parts of a
charter and a letter, the Salutati register copy standing for four letters with address, salutation and petition
varied while the exordium and conclusion stayed (F2266-54), placeholder practice, stock names, pointers
(*et cetera*), and the observation that no body showed a shared opening kept identical across different
content. **What is new here**: the registers' own repetition vocabulary and what it hides; *litterae a pari*;
the encyclical and the "little bull" as a genre with a fixed head and no fixed tail; two letter collections with
per-recipient heads and relation-keyed greetings; the American circulars with a literal blank; and the printed
indulgence form with its hand-filled lines. **Routes dropped before reading**: none. Two named routes were kept
but re-aimed: 2263's charters were read there for abbreviation and hands, so the charter *parts* are not
re-read here; 2266's Salutati case is quoted from its own row, not re-read.

---

## Stage 1 — the papal register practice

Two calendars of the Vatican Regesta were read as text (S2271-1, S2271-2), with Poole's history of the chancery
(S2271-3) for the underlying practice, and the Calendar of Close Rolls for the English parallel (S2271-4).

**The vocabulary of repetition is small and consistent.** In the Calendar of 1198–1304 "the like" occurs 385
times and "to the same effect" twice; in the Calendar of 1417–1431 "the like" occurs 35 times and *mutatis
mutandis* 28; in the Close Rolls of 1307–1313 "the like" occurs 516 times. The forms are interchangeable in
adjacent lines: one entry prints a letter to the king of France, then "The like to the king of England", then
"To the same effect to Isabella, formerly queen of England, countess of La Marche", then "The like to the count
of La Marche" (F2271-1).

**What the calendar prints.** The full text once, then one line per additional recipient. Where the same text
is repeated later in the volume, the incipit is repeated as the identifier and truncated with "etc.": "To all
and singular. Requesting safe-conduct … *Cum dilectus filius.*" then "To all and singular. The like, also during
one year, for Coradus de Albertis … *Cum etc.*" (F2271-2). Where the text is the same as a numbered entry
elsewhere, the entry says so: "Faculty to him … to be consecrated etc. as above, f. 69d, *mutatis mutandis*.
*Cum nos nuper electionem*" (F2271-6); "Concurrent letters as in the preceding, *mutatis mutandis*" (F2271-7).

**What the calendar hides.** Three things, all documented.

1. **A place name inside the body.** "Indult to archbishops, bishops, abbots, and prelates in France … The like
   to the archbishops and others in England" — the body says "in France", and the English copy must read
   "in England", but the "like" does not reprint it (F2271-3).
2. **A sum.** "To the sheriffs of London. Order to arrest goods … to the value of 219*l*. 11*s*. … The like to
   the sheriff of Southampton, to arrest goods of the said merchants to the value of 100*l*., the residue of the
   said sum" (F2271-8).
3. **A quantity and a second-person form.** "The like to: The master of the order of the Temple in England for
   three carts … The prior of … for one … for two" (F2271-5); and a letter to the university of Paris and to the
   duke of Bedford, where the same substance opens *Quia nostrum semper fuit precipuum* for the corporate body
   and *Quia tuam excellentiam* for the duke, because the second person changes (F2271-9).

**The register as a record.** The 1893 preface says plainly that "formal clauses of frequent recurrence have
been omitted" (F2271-4); the Close Rolls preface says that "many Letters Close were worded according to certain
precedents, which were so familiar to the clerks who wrote the Rolls, that they often entered short notes of the
documents issued under the Great Seal without transcribing them *in extenso*" (F2271-10). Poole adds that
documents were "entered in the Register as they stood, without abbreviation of the Protocols or of other formal
parts", that registration was often paid for and therefore incomplete, and that in mandates "the Address often
omits the name of the dignitary … and gives instead two full points … in order to secure that the order should
be carried out in the case of another dignitary having been appointed" (F2271-11).

**The Latin name for the practice.** The 1913 *Catholic Encyclopedia* article "Ecclesiastical Letters" gives it:
"In order to secure such knowledge of the papal laws several copies of the papal letters were occasionally made
and dispatched at the same time. In this way arose the letters *a pari*: *a paribus uniformes*" (F2271-12). This
is the term the brief went looking for; it is not *in eundem modum* in these English calendars, and I did not
find the Latin phrase itself in the two volumes' text (see [Found, not read](#found-not-read)).

**The answer for Stage 1.** The repeated text is abbreviated, not reprinted; the recipients' names are *not* the
only change the record conceals — a place, a sum, a quantity or a grammatical person can change too; and the
variant sits in the address, or in a short slot inside the body. The calendar is a *record of* many letters, and
its own convention is to drop the recurring frame and keep the unique content — the reverse of the eyes, where
the shared part is what survives.

---

## Stage 2 — the circular letter as a genre (encyclical)

Bodies: the 1913 *Catholic Encyclopedia* "Encyclical" (S2271-5), the 1913 "Bulls and Briefs" (S2271-6),
Wikipedia's "Encyclical" and "Papal bull" (S2271-7, -8), the 1911 *Britannica* "Diplomatic" pages on papal
letters (S2271-9), and six papal encyclicals read at head and close (S2271-10 … -15).

**Definition.** "An encyclical … is nothing more than a circular letter. In modern times, usage has confined the
term almost exclusively to certain papal documents … which in their superscription are explicitly addressed to
the patriarchs, primates, archbishops, and bishops of the Universal Church in communion with the Apostolic See.
By exception, encyclicals are also sometimes addressed to the archbishops and bishops of a particular country"
(F2271-14). The 1911 *Britannica* has "an ecclesiastical epistle intended for general circulation"; the 1913
"Bulls and Briefs" has "letters sent to all the bishops of Christendom, or at least to all those of one
particular country".

**The fixed parts, with the text.** The 1913 article prints the head of *Pascendi* in full: "Ad Patriarchas,
Primates, Archiepiscopos, Episcopos aliosque locorum Ordinarios, pacem et communionem cum Apostolica Sede
habentes, Pius PP. X., Venerabiles Fratres, salutem et apostolicam benedictionem. *Pascendi dominici gregis
mandatum* …", and its close: "*Apostolicam Benedictionem vobis, cleris, populisque vestris amantissime
impertimus. Datum Romae, apud Sanctum Petrum, die VIII Septembris MCMVII, Pontificatus Nostri anno quinto. Pius
PP. X.*" (F2271-15). That is: a **rank-class address**, a **fixed greeting**, then the **incipit**, which is also
the document's title; and at the end a **fixed blessing** and a **date with the regnal year**.

**Measured across six encyclicals.** *Immortale Dei* (1885), *Rerum Novarum* (1891), *Providentissimus Deus*
(1893), *Quadragesimo Anno* (1931), *Humani Generis* (1950) and *Pacem in Terris* (1963) — six documents on the
constitution of states, capital and labour, scripture, social reconstruction, false opinions and peace — carry
an address of the same type ("To Our Venerable Brethren the Patriarchs, Primates, Archbishops, Bishops, and
other Ordinaries … in Peace and Communion with the Apostolic See", with small rewording) and the greeting
"Health and Apostolic Benediction"; five of the six print it in that exact shape, and the sixth (*Providentissimus
Deus*) has "Venerable Brethren, Health and Apostolic Benediction". All six close "Given at St. Peter's in Rome,
the … day of …, the … year of Our pontificate", followed by the pope's name (F2271-16). The bodies have nothing
in common.

**The class with a fixed head and no fixed tail.** The 1913 "Bulls and Briefs" distinguishes the "great bull"
(the privilege) from the "little bull" (the ordinary letter): "Although both great and little bulls alike begin
with the pope's name … 'episcopus, servus servorum Dei' — in the little bulls we have no clause of perpetuity,
but instead of it there follows immediately 'salutem et apostolicam benedictionem' … The little bulls have no
rota, no *Bene Valete* monogram and no subscriptions of pope and cardinals" (F2271-13). The 1911 *Britannica*
dates the fixity: Gregory I "was the first to adopt the form *Episcopus, servus servorum Dei*, which became
general in the 9th century, and thenceforth was invariable" (F2271-17). The same article notes that in a bull the
opening line carried "the pope's name, the papal title … and its incipit, i.e., the first few Latin words from
which the bull took its title".

**The answer for Stage 2.** The genre does have a body identical across recipients *by definition* — but only
because the content is one act addressed to a class. Its fixed parts are the address (a rank class, not a name),
the greeting, the incipit-as-title, and the date-and-blessing close. When the content changes, the address and
greeting do not; nothing else is shared. And there is one letter class whose close is *not* a formula at all.

---

## Stage 3 — a letter book or a sent corpus

Bodies: the *Paston Letters* in Gairdner's 1872 edition, volume 1 (S2271-18), and the Camden Society's *Cely
Papers* (S2271-19), read in long stretches of the letters themselves.

**Paston: the frame is written three times and the body once.** A letter from Lord Molyns to the bishop of
Winchester reads: superscription "To the worschypful Fader yn God, and my ryth gode Lord, the Bysshop of
Wynchestyr"; greeting "Worschypful Fader yn God, and my rythe gode Lord, as hertely as y canne, y recomaund me
to your gode Lordschyp"; body; close "And God for hys mercy have you, rythe worschypful Fadyr yn God, and my
rythe gode Lord, yn hys blessyd kepyng"; then place, date and "Vere hartely your, MOLYNS" (F2271-18). The
recipient's titles therefore appear **three times** — address, greeting, closing blessing — and the body is the
only part that carries the message. Margaret Paston's letters to her husband repeat the same three-part frame
with "Right worshipful husband, I recommend me to you" (F2271-19); Sir Roger Chamberlain to Agnes Paston and
William Yelverton to John Paston, different writers and different content, both open "Right worshipful cousin, I
recommend me to you" (F2271-20).

**Measured.** In volume 1 the greeting "I recommend me to you" occurs about 34 times, with spelling variation
only (*recom-*, *-aund-/-aunde-*, *yow/you/zow*); the registers are keyed to relation — husband, cousin, lord,
"sovereign", "trusty and well-beloved friend", "right reverent and worshipful brother" (F2271-19). The address
is written on the dorse and is often the greeting minus the name; a letter whose direction is lost and whose
subscription was omitted when the paper ran out still survives as a letter (letter 67), so the frame is
*optional* while the body is not.

**Cely: a devotional heading, then the relation formula.** Every letter in the collection begins with the word
"Jhesu" and the year in Roman numerals ("Jhesu M°cccclxxix"), then the greeting in the register of the relation
— "I grete you wyll" (father to son), "Whellbelovyd brother I recomend me harttely unto you" (brother to
brother), "Ryght wurshipfull and welbelovyd cosyn" (uncle to nephew), "Right wurshipfull Sir and welbelovyd
Cosyn" — then a health formula ("desyring to here of youre recureng", "informyng you at the makyng of thys our
father and mother … in good heyll"), then an explicit transition ("the cause of my wryttynge ys thys", "please
it you to wete"), then the body, then "no more to you at this time but Jhesu kepe you", place and date, and "per
your brother Rychard Cely"; the address is on the outside, "Unto my ryght whelbelovyd brother George Cely,
merchant of the estaple of Calais" (F2271-21). The editor notes that the pious close "is only the current
language of the day".

**The answer for Stage 3.** In a sent corpus the variants fall exactly where Stage 1 put them: on the outside
(address), at the head (greeting), and — where the business differs — in the body. The *identical* part across
letters of different content is the frame: the heading, the relation formula, the health formula, the blessing
and the place-and-date clause.

---

## Stage 4 — early modern administrative circulars

Bodies: the Massachusetts Circular Letter of 11 February 1768 in the Avalon transcription and in the
Massachusetts Historical Society's transcript of the printed letter (S2271-22, -23); Lord Hillsborough's
circular to the governors of 21 April 1768 (S2271-24); Washington's circular letter to the states of 18 June
1783 (S2271-25); John Jay's circular letter to the constituents of 13 September 1779 (S2271-26); and the
*Journals of the Continental Congress*, volumes 14 and 15 (S2271-27, -28).

**The Massachusetts letter.** The MHS transcript gives the heading that the printed text drops: "A circulatory
Letter, directed to the Speakers of the respective Houses of Representatives and Burgesses on this Continent; a
Copy of which was also sent to Dennis DeBerdt, Esq; their Agent, by Order of the House"; then "Province of the
Massachusetts-Bay, February 11. 1768. SIR, THE House of Representatives of this Province have taken into their
serious consideration the great difficulties that must accrue to themselves and their constituents …" (F2271-22).
The body addresses the recipient only as "your house" and "your assembly": "in the same manner as they would be
glad to receive the sentiments of your or any other house of assembly on the continent" … "The House is fully
satisfied that your assembly is too generous and liberal in sentiment to believe that this letter proceeds from
an ambition of taking the lead" … "shall take it kind in your house to point out to them anything further"
(F2271-23). Twelve assemblies, one text, one generic second person — and a copy to the colony's agent in London
with the same text.

**The answering circular, with a literal blank.** Hillsborough's letter to the governors reads: "The repeated
proofs which have been given by the Assembly of [ ] of their reverence and respect for the laws …" and "prevailing
upon the Assembly of your province to take no notice of it" (F2271-24). The colony's name is a printed blank;
the second person is generic. One text, thirteen governors, and the only variants are the superscription and the
blank.

**Two dated circulars to a whole public.** Jay's letter of 13 September 1779 opens "Friends and Fellow-Citizens:"
and addresses the states collectively ("your respective quotas"); Washington's of 18 June 1783 opens "SIR,—" and
speaks to "your Excellency" (F2271-25, -26). Both are one text to many; both are printed as pamphlets; the
*Journals* record the order to print the 1779 circular "and the resolutions of the 2d and 5th instant … on one
sheet … one hundred copies" (F2271-28), and the resolution of 10 August 1779 "that a committee of three be
appointed to prepare a circular letter to the several states" (F2271-27). The drafted letter begins "Sir: I have
the honor to transmit to your excellency sundry resolutions of Congress … and to request the earliest
communication of them to the legislative authority of your State" — the only per-recipient material is "your
excellency" and "your State" (F2271-28).

**The answer for Stage 4.** The body is identical, the address is a class ("SIR", "Friends and Fellow-Citizens",
"the Speakers of the respective Houses"), and the only per-recipient tokens are the pronoun and, in one printing,
a blank. No *opening formula* survives a change of subject here: the openings of the 1768, 1779 and 1783 letters
are all different in wording and share only the structural move (a duty-to-inform or self-identification
sentence). What is shared across different subjects is the *address*, not the opening sentence.

---

## Stage 5 — form letters with inserted names, and references

Bodies: the 31-line Indulgence of 1454 (S2271-29), the Hamburg lexicon entry on *litterae formatae* (S2271-30),
the Hamburg project's pages on *Formulae* (S2271-31, -32), Wikipedia's "Formulary" (S2271-33) and "Ars
dictaminis" (S2271-34), the Spanish royal *cédula* (S2271-35), and the Wikipedia articles on letters close,
letters patent and the writ (S2271-36, -37) as the English chancery parallel.

**The printed form with a hand-filled blank.** "The year 1454 is printed on the document using movable type, with
a blank space on lines 18 through 21 where the month, day and name of the person who purchased the indulgence is
filled in by hand" (F2271-29). The whole text is fixed; only the date and the buyer's name are inserted. This is
the closest thing in the record to a "form letter with inserted names", and it shows the rule: **the fixed part
survives because the content does not change** — the insertion is a name, not a message.

**Litterae formatae.** These were "Begleitschreiben … die Bischöfe für reisewillige Priester aus ihrer Diözese
ausstellten und mit einer bestimmten Authentifizierungstechnik versahen"; the authentication technique (the
*regula Attici*) was at first written into the letter itself and later dropped for sealing (F2271-30). The
letter therefore carried a **check element computed from the names**, which is a structural fact worth recording
even though it is not a cipher in the eyes' sense.

**Formularies are not fill-in-the-blank forms.** The Hamburg project: "in diesen individuelle Merkmale wie
Namen, Orte, Zahlen oder Daten durch anonyme Platzhalter ersetzt wurden. Die so entstandenen Texte sind jedoch
nicht als Formulare im modernen Sinne zu verstehen … Vielmehr dienten die Formulae als Beispiele für
Textstrukturen und Wendungen, die … angepasst, umformuliert oder auch mit anderen kombiniert werden konnten"
(F2271-31). Wikipedia's "Formulary" adds that the models were taken from real documents "in the transcription of
which the individualizing references were suppressed" (F2271-33) — the suppression is of names and dates, i.e.
the frame is kept and the individual is removed.

**The doctrine's five parts.** "Letter conventions include some form of address …; salutation …; notification
('May it please you to know'); exposition …; disposition …; and valediction" (F2271-34). This is exactly the
structure observed in Stage 3, and it locates the fixed block precisely: address + salutation + notification are
content-free; exposition and disposition carry the message; valediction is a formula again.

**The royal *cédula*.** It opens with "El Rey", names the addressee ("inician con el nombre … o con los cargos o
títulos de las personas a las que se dirige") and closes "Yo, el Rey" (F2271-35) — a frame at both ends with the
addressee at the head.

**The English chancery parallel.** Letters close were folded and sealed, "with the address written on the dorse
(back) of the document (endorsed) for the entrusted deliverers to read" (F2271-36); letters patent are the open
form, "comparable to other kinds of open letter in that their audience is wide" (F2271-37). The writ is a short
command to a named person, and the same writ was sent to many sheriffs with the county generalized ("that
county", "his bailiwick") (F2271-5).

**The answer for Stage 5.** A fixed part survives a change of *recipient* always, and a change of *content*
never, except where the fixed part is a frame that is not about the content at all. The form letter with inserted
names is the limiting case: the text is one text, and the only insertion is a name and a date.

---

## What this changes for the eyes (all deferred, none run)

The record supports one reading of the eyes' shape better than the others, and it is not quite the one 2266
expected. A shared opening that is identical across nine texts of different content is the signature of a
**frame** — an issuer formula, a relation formula, a heading — and frames are keyed to producer and rank, not to
message. The genre with exactly the eyes' shape (fixed head, no fixed tail) is the papal *littera*; the genre
with a shared middle and varying ends is the register copy (F2266-54); the genre with a shared head *and* a
shared tail is the letter (Paston, Cely, the encyclical). So the eyes' lack of a shared close is positive
evidence for the *littera*-type frame and against the letter-type frame, and it is the one thing the 2266
comparison could not supply.

The second consequence is a prediction about the divergence. In every "one text, many recipients" record read
here, the divergence is **short and slot-like** — a name, a see, a place, a sum, a number of carts, a second
person — and the text around it continues. That is a testable shape at the eyes' first divergence (position 66
and the four later splits), but it is a test, and tests are deferred.

## Found, not read

- **British History Online** (the series page and a query for *in eundem modum*): a bot challenge returned
  "Access denied" and a Drupal challenge page; the same content was read from the Internet Archive text of two
  volumes instead.
- **The Magna Carta Project feature "Ten Letters on Anglo-Papal Diplomacy"**: 162 bytes returned; not read.
- **Encyclopaedia Britannica, "Diplomatics" / "The papal chancery"**: 5 KB challenge page; the same material was
  read from the 1911 *Britannica* on Wikisource (S2271-9).
- **Princeton University Library, "Inside the Milberg Gallery: Indulgences"**: HTTP 403.
- **Digital Medievalist, "Documentary Formulae as Text Reuse Templates"**: an Anubis challenge; not read.
- **HathiTrust full-text search** for *in eundem modum*: Cloudflare challenge.
- **Google Books API**: daily quota exceeded.
- **Project Gutenberg search**: 92-byte response; the Paston and Cely volumes were read from the Internet
  Archive instead.
- **Hamburg, "Die Redaktion einer Urkunde"**: HTTP 404 (the page has been renamed).
- **The Latin phrase *in eundem modum* itself**: not found in the text of the two calendars read; the Latin
  term the record does supply is *litterae a pari / a paribus uniformes* (F2271-12) and *mutatis mutandis*
  (F2271-7). Lewis and Short give *in eundem modum* as "in the same manner" (Columella), but a dictionary entry
  is not a body and is not counted.
- **A study of *litterae formatae* with the full formula**: the Hamburg lexicon gives the mechanism but not the
  text; Fabricius and Pokorny were not reachable; the *Epistola Canonica* text read is a canonical letter, not a
  format letter.
- **The *Archiv für Urkundenforschung* PDF** found in a search: a one-page scan, not the article.

## Skimmed, not counted

- Wikipedia "Chancery (medieval office)", "Writ", "Letters patent", "Massachusetts Circular Letter" — read for
  one definition each and folded into rows already counted, or superseded by the primary texts.
- The Hamburg "Urkunden" page — the three-part structure of a charter, already in 2266's record.
- *Quadragesimo Anno* and *Aeterni Patris* — heads read, not used for an item beyond F2271-16.
- The Cely volume's introduction — read for the family's business, not for the letter frame.

---

## Sources (S2271-n)

| ID | Body | Read | Note |
| --- | --- | --- | --- |
| S2271-1 | *Calendar of Entries in the Papal Registers relating to Great Britain and Ireland*, vol. 1, 1198–1304, ed. W. H. Bliss (1893), Internet Archive text: <https://archive.org/details/calendarofentrie01lond> | full text searched and long stretches read (preface, regesta) | the repetition formulas, the preface's omission rule |
| S2271-2 | *Calendar of Entries in the Papal Registers*, vol. 7, 1417–1431, ed. J. A. Twemlow (1906), Internet Archive text: <https://archive.org/details/CalendarOfEntriesInThePapalRegisterV7> | long stretches | "the like", "concurrent letters", *mutatis mutandis*, place-name and second-person changes |
| S2271-3 | Reginald L. Poole, *Lectures on the History of the Papal Chancery down to the Time of Innocent III* (Cambridge, 1915): <https://archive.org/details/lecturesonhistor00pool> | chapters on the registers, the two classes of letters, the criticism of documents, and the chancery in the thirteenth century | register practice, blank addresses, address-by-rank, forgery tests |
| S2271-4 | *Calendar of the Close Rolls … Edward II, 1307–1313* (1892): <https://archive.org/details/CalendarOfCloseRolls_1307-1313> | preface and long stretches of the entries | "the like" lists, quantities, *mutatis mutandis*, the clerk's short note |
| S2271-5 | "Encyclical", *Catholic Encyclopedia* (1913), Wikisource: <https://en.wikisource.org/wiki/Catholic_Encyclopedia_(1913)/Encyclical> | full | definition, the *Pascendi* head and close |
| S2271-6 | "Bulls and Briefs", *Catholic Encyclopedia* (1913), Catholic Answers reprint: <https://www.catholic.com/encyclopedia/bulls-and-briefs> | full | great and little bulls, the fixed opening, the dropped close |
| S2271-7 | "Encyclical", Wikipedia: <https://en.wikipedia.org/wiki/Encyclical> | full | etymology, use, title from incipit |
| S2271-8 | "Papal bull", Wikipedia: <https://en.wikipedia.org/wiki/Papal_bull> | full | the opening line: name, title, incipit |
| S2271-9 | "Diplomatic", *Encyclopædia Britannica*, 11th ed., Wikisource, pp. 317–323: <https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Diplomatic> | pp. 319–322 | protocol and text, *servus servorum Dei* invariable, classes of papal documents |
| S2271-10 | Leo XIII, *Immortale Dei* (1885): <https://www.vatican.va/content/leo-xiii/en/encyclicals/documents/hf_l-xiii_enc_01111885_immortale-dei.html> | head and close | address and *datum* |
| S2271-11 | Leo XIII, *Rerum Novarum* (1891): <https://www.vatican.va/content/leo-xiii/en/encyclicals/documents/hf_l-xiii_enc_15051891_rerum-novarum.html> | head and close | same |
| S2271-12 | Leo XIII, *Providentissimus Deus* (1893): <https://www.vatican.va/content/leo-xiii/en/encyclicals/documents/hf_l-xiii_enc_18111893_providentissimus-deus.html> | head and close | variant greeting |
| S2271-13 | Pius XI, *Quadragesimo Anno* (1931): <https://www.vatican.va/content/pius-xi/en/encyclicals/documents/hf_p-xi_enc_19310515_quadragesimo-anno.html> | head and close | the extended address |
| S2271-14 | Pius XII, *Humani Generis* (1950): <https://www.vatican.va/content/pius-xii/en/encyclicals/documents/hf_p-xii_enc_12081950_humani-generis.html> | head and close | the same formula in 1950 |
| S2271-15 | John XXIII, *Pacem in Terris* (1963): <https://www.vatican.va/content/john-xxiii/en/encyclicals/documents/hf_j-xxiii_enc_11041963_pacem.html> | head and close | the same formula in 1963 |
| S2271-16 | *The Paston Letters, 1422–1509*, ed. James Gairdner, vol. 1 (1872): <https://archive.org/details/pastonletters01arbeiala> | long stretches (about twenty letters and the introduction) | address, greeting, blessing, relation registers |
| S2271-17 | *The Cely Papers*, ed. H. E. Malden, Camden Society (1900): <https://archive.org/details/celypapers00malduoft> | long stretches (about fifteen letters and the introduction) | "Jhesu" heading, relation registers, health formula, close |
| S2271-18 | "Massachusetts Circular Letter to the Colonial Legislatures; February 11, 1768", Avalon Project: <https://avalon.law.yale.edu/18th_century/mass_circ_let_1768.asp> | full | the body and its "your house" slot |
| S2271-19 | Massachusetts Historical Society, "A Circulatory Letter, directed to the Speakers …", transcript: <https://www.masshist.org/database/viewer.php?item_id=258&img_step=1&pid=2&mode=transcript> | full | the heading, "SIR," and the copy to the agent |
| S2271-20 | "Circular Letter to the Governors in America; April 21, 1768", Avalon Project: <https://avalon.law.yale.edu/18th_century/circ_let_gov_1768.asp> | full | the printed blank and "your province" |
| S2271-21 | "A Circular Letter from his Excellency George Washington", 18 June 1783, Wikisource: <https://en.wikisource.org/wiki/A_Circular_Letter_from_his_Excellency_George_Washington> | full | "SIR,—", "your Excellency" |
| S2271-22 | "Circular-Letter from Congress to their Constituents, 13 September 1779" (Jay), PDF: <https://archive.csac.history.wisc.edu/1._Jays_Circular_Letter_1779.pdf> | full (nine pages) | "Friends and Fellow-Citizens:", plural address |
| S2271-23 | *Journals of the Continental Congress*, vol. 14 (1779), Internet Archive: <https://archive.org/details/journals-of-the-continental-congress-1774-1789-vol-14-apr-23-sept-1-1779> | the resolution of 10 August 1779 and its context | the committee to prepare a circular letter |
| S2271-24 | *Journals of the Continental Congress*, vol. 15 (1779), Internet Archive: <https://archive.org/details/journals-of-the-continental-congress-1774-1789-vol-15-sept-2-dec-31-1779> | the September 1779 draft, the printing order and the bibliographic appendix | "your excellency", "your State", one sheet, 100 copies |
| S2271-25 | "31-line Indulgence", Wikipedia: <https://en.wikipedia.org/wiki/31-line_Indulgence> | full | the printed year and the hand-filled lines |
| S2271-26 | Horst Lößlein, "Litterae formatae/Epistola formata", *Formulae–Litterae–Chartae* lexicon (2023), PDF: <https://werkstatt.formulae.uni-hamburg.de/pdf/urn:cts:formulae:elexicon.littera_formata.deu001> | full (one page) | credentials and the authentication technique |
| S2271-27 | "Formulae", Universität Hamburg project page: <https://www.formulae.uni-hamburg.de/formulae/formulae.html> | full | placeholders, and formulae as examples not forms |
| S2271-28 | "Briefe", Universität Hamburg project page: <https://www.formulae.uni-hamburg.de/formulae/briefe.html> | full | the letter as public communication |
| S2271-29 | "Formulary (model document)", Wikipedia: <https://en.wikipedia.org/wiki/Formulary_(model_document)> | full | individualizing references suppressed |
| S2271-30 | "Ars dictaminis", Wikipedia: <https://en.wikipedia.org/wiki/Ars_dictaminis> | full | the five parts of a letter |
| S2271-31 | "Real cédula", Wikipedia (Spanish): <https://es.wikipedia.org/wiki/Real_c%C3%A9dula> | full | "El Rey" … "Yo, el Rey" |
| S2271-32 | "Letters close", Wikipedia: <https://en.wikipedia.org/wiki/Letters_close> | full | address on the dorse |
| S2271-33 | "Letters patent", Wikipedia: <https://en.wikipedia.org/wiki/Letters_patent> | full | the open form and wide audience |

## Information (F2271-n)

| ID | Source | Item | Why it may matter |
| --- | --- | --- | --- |
| F2271-1 | S2271-1 | One letter, four recipients, printed once: "The like to the king of England. To the same effect to Isabella, formerly queen of England, countess of La Marche. The like to the count of La Marche." | Establishes the register's printed form for a repeat and that "the like" and "to the same effect" are synonyms in this edition. |
| F2271-2 | S2271-2 | The repeat keeps the incipit and truncates it: "To all and singular. Requesting safe-conduct … *Cum dilectus filius.*" then "The like … *Cum etc.*" | The incipit, not the addressee, is what identifies the repeated text — a shared opening can be a *name* for the text. |
| F2271-3 | S2271-1 | "Indult to archbishops, bishops, abbots, and prelates in France … The like to the archbishops and others in England." | The repeat hides a changed place name inside the body: "the same" is not identical. |
| F2271-4 | S2271-1 | Preface (1893): "formal clauses of frequent recurrence have been omitted". | The edition's own rule is to drop the recurring frame and keep the unique content — the reverse of the eyes. |
| F2271-5 | S2271-4 | "The like to the keepers of the castles of:" followed by a list of about forty-five castles; and "The like to: … for three carts … for one … for two". | One writ to many keepers, and a per-recipient *quantity* varies — the divergence is a number, not a message. |
| F2271-6 | S2271-2 | "Faculty to him … to be consecrated etc. as above, f. 69d, *mutatis mutandis*. *Cum nos nuper electionem*." | The register's own term for the repeat, and the incipit kept as the identifier. |
| F2271-7 | S2271-2 | "Concurrent letters as in the preceding, *mutatis mutandis*" (and 28 occurrences of *mutatis mutandis* in the volume). | "Concurrent letters" is the class name; the phrase is the practice. |
| F2271-8 | S2271-4 | Order to the sheriffs of London for 219*l*. 11*s*., then "The like to the sheriff of Southampton … to the value of 100*l*., the residue of the said sum". | A sum inside the body changes per recipient and the record does not reprint it. |
| F2271-9 | S2271-2 | A letter to the university of Paris and to the duke of Bedford: "… *Quia nostrum semper fuit precipuum*" and "… *Quia tuam excellentiam*". | The second person changes from plural to singular, so "the same" letter opens differently — a grammatical slot, not a content change. |
| F2271-10 | S2271-4 | Close Rolls preface: letters "worded according to certain precedents … they often entered short notes … without transcribing them *in extenso*". | The short note is a record convention, not a text variant. |
| F2271-11 | S2271-3 | "The Address often omits the name of the dignitary … and gives instead two full points … in order to secure that the order should be carried out in the case of another dignitary having been appointed." | A documented deliberate blank in the address — the only mechanism found for an opening identical across different recipients. |
| F2271-12 | S2271-5 | "several copies of the papal letters were occasionally made and dispatched at the same time. In this way arose the letters *a pari*: *a paribus uniformes*." | The Latin term for one text sent to many, which the brief was looking for. |
| F2271-13 | S2271-6 | "in the little bulls we have no clause of perpetuity, but instead of it there follows immediately 'salutem et apostolicam benedictionem' … The little bulls have no rota, no *Bene Valete* monogram and no subscriptions of pope and cardinals." | A letter class with a fixed opening and *no* fixed close — the eyes' exact shape. |
| F2271-14 | S2271-5 | "an encyclical … is nothing more than a circular letter … explicitly addressed to the patriarchs, primates, archbishops, and bishops … By exception … addressed to the archbishops and bishops of a particular country." | The genre's definition and its one variable: the scope of the address. |
| F2271-15 | S2271-5 | The *Pascendi* head: "Ad Patriarchas … Pius PP. X., Venerabiles Fratres, salutem et apostolicam benedictionem. *Pascendi dominici gregis mandatum*"; close: "*Datum Romae, apud Sanctum Petrum, die VIII Septembris MCMVII, Pontificatus Nostri anno quinto.*" | The complete fixed frame in Latin, with the incipit at the seam. |
| F2271-16 | S2271-10 … -15 | Six encyclicals of 1885–1963 on six different subjects carry an address of one type and the greeting "Health and Apostolic Benediction", and all close "Given at St. Peter's … the … year of Our pontificate". | A measured case of a frame identical across different content, over 78 years. |
| F2271-17 | S2271-9 | Gregory I "was the first to adopt the form *Episcopus, servus servorum Dei*, which became general in the 9th century, and thenceforth was invariable". | The issuer element is the part that never varies. |
| F2271-18 | S2271-16 | Lord Molyns to the bishop of Winchester: address, greeting and closing blessing all carry the same titles; the body is unique. | The frame is written three times; the recipient's rank, not the message, fixes it. |
| F2271-19 | S2271-16 | "I recommend me to you" occurs about 34 times in volume 1 with spelling variation only; the registers vary by relation (husband, cousin, lord, sovereign, friend). | The greeting is a rank/relation formula reproduced with orthographic variation, exactly as 2266's apprentice sheet reproduced a model. |
| F2271-20 | S2271-16 | Sir Roger Chamberlain to Agnes Paston and William Yelverton to John Paston, different writers and contents, both open "Right worshipful cousin, I recommend me to you". | The same opening across different content *and* different writers, because it encodes the relation. |
| F2271-21 | S2271-17 | Every Cely letter begins "Jhesu" and the year, then the relation greeting, health formula, "the cause of my wryttynge ys thys", body, "no more … but Jhesu kepe you", place and date, "per your brother". | A fixed heading and frame across dozens of letters of different content, with the body as the only variable. |
| F2271-22 | S2271-19 | Heading: "A circulatory Letter, directed to the Speakers of the respective Houses …; a Copy of which was also sent to Dennis DeBerdt, Esq; their Agent"; then "Province of the Massachusetts-Bay, February 11. 1768. SIR,". | The address is a class, printed in a heading, and one copy goes to an agent with the same text. |
| F2271-23 | S2271-18 | "in the same manner as they would be glad to receive the sentiments of your or any other house of assembly"; "your assembly"; "your house". | The only per-recipient tokens in the body are the generic second person. |
| F2271-24 | S2271-20 | "The repeated proofs which have been given by the Assembly of [ ] of their reverence …"; "the Assembly of your province". | A literal printed blank where the colony's name goes — a slot in the body. |
| F2271-25 | S2271-23, -24 | Resolution of 10 August 1779: "That a committee of three be appointed to prepare a circular letter to the several states"; the draft: "Sir: I have the honor to transmit to your excellency … your State"; ordered printed "on one sheet … one hundred copies". | The administrative production of a circular: one committee, one text, one printing, many recipients. |
| F2271-26 | S2271-21, -22 | Washington 1783 opens "SIR,—" and addresses "your Excellency"; Jay 1779 opens "Friends and Fellow-Citizens:" and addresses the states collectively. | Two circulars of different subjects share the address *type* but not the opening sentence. |
| F2271-27 | S2271-25 | "The year 1454 is printed … with a blank space on lines 18 through 21 where the month, day and name of the person who purchased the indulgence is filled in by hand." | A form letter with inserted names: the fixed text survives because the content is one text. |
| F2271-28 | S2271-26 | *Litterae formatae*: episcopal credentials for travelling priests, with an authentication technique (*regula Attici*) first written into the letter and later replaced by sealing. | A letter that carries a check element derived from names — a structural analogue, not a cipher claim. |
| F2271-29 | S2271-27 | Formulae replace "Namen, Orte, Zahlen oder Daten" with anonymous placeholders, but are "nicht als Formulare im modernen Sinne" — examples to adapt, not forms to fill. | Rules out the "fill-in-the-blank" reading of a shared frame. |
| F2271-30 | S2271-30 | The doctrine's parts: address, salutation, notification, exposition, disposition, valediction. | Locates the fixed block precisely: the first three are content-free, the last is a formula again. |
| F2271-31 | S2271-31 | The royal *cédula* opens "El Rey", names the addressee in the first position, and closes "Yo, el Rey". | A frame at both ends, with the addressee at the head — the opposite of the eyes' shared head. |
| F2271-32 | S2271-32 | Letters close were folded and sealed "with the address written on the dorse (back) of the document (endorsed)". | The address can live on a different surface from the text — relevant to a display whose "address" may not be in the run of glyphs. |
| F2271-33 | S2271-33 | Letters patent are the open form, "comparable to other kinds of open letter in that their audience is wide". | The open/closed distinction is a genre distinction, not a content one. |
| F2271-34 | S2271-9 | Letters patent have "the address … general, *Universis presentes litteras inspecturis*, &c." | A fixed address formula used on documents of entirely different content, because the recipient is everyone — the cheapest way for an opening to be identical across different texts without being a message. |
| F2271-35 | S2271-6 | At the papal chancery's "Engrossing" office, clerks "transcribed in a large official hand (*in grossam literam*) the copy or copies to be sent to the parties", while a separate office copied some into the Regesta. | One draft, several copies: "one text, many recipients" is a production step, not only a metaphor. |
| F2271-36 | S2271-16 | Lord Scales writes four letters to John Paston, each headed "To my right trusty and (enterly) welbeloved frend, John Paston, Squier", each opening "Right trusty and (enterly) welbeloved frend, I grete you welle", each closing "I pray God have you in hise governance. Writen at Midelton, the … day of …". | The greeting is the superscription minus the name, repeated in four letters of different content: the frame is a relation formula and the name is its only slot. |

## Ideas (I2271-n)

All are unrun, in the reading lane, and name no glyph value. None evaluates a number at 83, at 1,027, at the
window lengths or at the panel counts.

| ID | Hypothesis | Prediction about the published glyphs or their making | Rough cost |
| --- | --- | --- | --- |
| I2271-1 | The nine are one letter issued to nine recipients, so the divergence after the shared opening is per-recipient detail, not new subject matter. | At each split (2, 5, 9, 20, 24 and after 66) the divergent stretch should be short and slot-like — a name, a place, a number — with the surrounding material continuing in a common pattern; clause-length unrelated divergence at the first split refutes it. | 2 h, positions and types only |
| I2271-2 | The shared 66 glyphs are an *incipit*, i.e. the text's name, not its message. | The first divergent glyph should begin the body, and no branch should carry a second "title-like" run; a branch that repeats the shared run in the middle argues for a refrain, not an incipit. | 1.5 h, positions only |
| I2271-3 | The shared 66 glyphs are a frame keyed to the *producer* (issuer formula + greeting), not to the recipient. | The shared stretch should contain no rank or relation variation; if it contains a variable slot filled differently in different branches, it is a recipient frame instead. | 1 h, positions only |
| I2271-4 | The eyes follow the *littera* shape — fixed head, no fixed close — rather than the letter shape, which has both. | There should be no shared run at the tails of the nine, and the material immediately after the last split should be closing-like and short; a shared closing run would move the reading to the letter model and predict a shared address too. | 1 h, positions only |
| I2271-5 | If the chancery habit of leaving the addressee as a blank were used, the same placeholder glyph(s) should recur where names would sit. | One glyph (or a two-glyph run) should recur at the first divergence in all nine branches, with different following material; a different glyph in each branch argues against a placeholder. | 1.5 h, positions only |
| I2271-6 | Since "the like" copies vary in per-recipient quantities (carts, sums), a copy set should show numeric-looking short variants at the divergence. | The divergent stretches should be one to three glyphs long and of one visual type; long divergent stretches of mixed type fit nine different letters, not one letter copied. | 2 h, positions and types |
| I2271-7 | The nine can be tested as a frame plus a small substitution set: each branch's post-66 material should reduce to names/values over a common skeleton. | Aligning the branches after 66 should leave a common skeleton with short substitutions; if the skeletons differ structurally, the set is not one letter many times. | 3 h, deferred |
| I2271-8 | A relation-keyed greeting would give at most a few opening variants across nine recipients, as papal letters give two or three by rank. | Exactly one variant exists, so either all nine recipients are one rank class or the opening is not an address; two or three variants would be the rank-class signature. | 30 min, positions only |

## Time

Start `date -u` **07:53:16 UTC**, 2026-12-07. Checkpoints were taken after each stage by reading the clock, and
the measured totals are below. **The brief's 120-minute reading floor was missed**: the measured reading is
about 55 minutes. Every named place in the brief was read (Stage 1 the papal calendars and Poole; Stage 2 the
encyclical and the *Britannica* papal-letter pages; Stage 3 two letter collections; Stage 4 the Massachusetts,
Hillsborough, Washington and Jay circulars and the *Journals*; Stage 5 the indulgence, *litterae formatae* and
the formularies), and the reading stopped when the named places and the references they yielded were exhausted
and the run's remaining budget had to cover the ledger duty, the note and the checks — not because a page was
skipped for difficulty. What more reading would have bought: a Latin edition of a register with *in eundem
modum* in the original, a full study of *litterae formatae* with the formula, a study of the *formula* of the
general address (*Universis presentes litteras inspecturis*), and one ministerial *circulaire* series with a
printed blank, all listed under [Found, not read](#found-not-read). The same shortfall is recorded in
`results/gather_2271_20261207/RECEIPTS.md` rather than rounded up, as 2266 and 2269 did in their own notes.

| Block | From → to (UTC) | What |
| --- | --- | --- |
| screen | 07:53–07:58 | the five record files and every gather note; nine terms; five notes screened |
| stage 1a | 07:58–08:03 | Calendar vol. 7 text; the repeat vocabulary and the incipit truncation |
| stage 1b | 08:03–08:08 | Calendar vol. 1 preface and regesta; 385 "the like"; the place-name and sum cases |
| stage 1c | 08:08–08:14 | Poole on the registers, the two classes of letters, the blank address and the forgery tests |
| stage 2 | 08:14–08:20 | the two *Catholic Encyclopedia* articles, Wikipedia, the six encyclicals, the *Britannica* pages |
| stage 3a | 08:20–08:26 | Paston letters (about twenty) and the introduction |
| stage 3b | 08:26–08:31 | Cely letters (about fifteen) and the introduction |
| stage 4 | 08:31–08:36 | the four American circulars and the two *Journals* volumes |
| stage 5 | 08:36–08:41 | the indulgence, *litterae formatae*, the Hamburg pages, Formulary, *Ars dictaminis*, *cédula*, letters close |
| supplementary | 08:48–08:58 | the papal chancery's engrossing office, the general address of letters patent, Lord Scales' four letters, more Cely and Paston |

**Measured reading: about 55 minutes** (the screen plus the eight reading blocks and the supplementary sitting).
**Writing the note: about 4 minutes** (a single drafting pass at 08:36); **ledger, pending rows, receipts, map,
budget and the two commits: about 30 minutes** (08:38–09:10). The reading floor is short by about 65 minutes and
is recorded as missed rather than padded.

## Limits

1. The calendars are English abstracts, not the Latin registers; the original *in eundem modum* was not read in
   Latin and is not claimed. The English formulas ("the like", "to the same effect", "concurrent letters …
   *mutatis mutandis*") are the edition's rendering.
2. The sample of encyclicals is six, chosen for spread of date and subject, not at random; the claim is that the
   frame recurs in all six, not that it recurs in every encyclical.
3. The Paston and Cely spellings are the editions' own; the counts of "I recommend me to you" (about 34) are
   over one volume and count OCR variants together.
4. The American circulars were read in transcriptions (Avalon, MHS, Wikisource, a Wisconsin PDF), not in
   manuscript; the printed blank "[ ]" is the transcription's rendering of a space left for the colony's name.
5. No claim is made that the eyes are letters, a register, a circular or a form; the step only records what those
   genres do with a fixed opening and where their variants fall, and writes the tests down unrun.
6. Nothing here was fitted to the eyes; no eye file was opened, hashed, searched or measured.
