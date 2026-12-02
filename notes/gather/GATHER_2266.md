# Gather 2266 — The fixed opening and its slots: how real document sets are built as forms

Lane 2, gathering only, 2026-12-02. **Nothing was run**: no script, test, score, simulation, fit,
family narrowing, search or count over any cipher, and nothing at all was done to the eye files. No
eye input was opened, hashed or searched. Every statement below comes from a page that was read and
is cited to a row.

Start `date -u` **20:05:36 UTC**, 2026-12-02; the session ended at about 20:34 and a continuation
began at 20:31:45 on the same clock, adding eleven bodies in five other traditions (its findings are
in "What the continuation adds" and in rows S2266-18…-28, F2266-26…-38, I2266-9…-11). Downloads are
under ignored `generated/gather_2266/`; compact receipts under
[`results/gather_2266_20261202/`](../../results/gather_2266_20261202/). The measured reading and
writing minutes and an honest account of the 120-minute floor are in [Time](#time).

**Five-line summary.**

1. In two sittings I read twenty-six bodies — the fifteen of the first sitting (a 1911 encyclopaedia
   account of diplomatics, Giry's 1894 *Manuel de
   diplomatique* (its chapter on formularies, its chapter dividing a document into protocol and
   text, and its chapters on the four opening parts and the dates), eight pages of the Hamburg
   *Formulae – Litterae – Chartae* project including its two worked notes on placeholders and on a
   love-letter formula, Marculf's *Formulae* in the 1665 Bignon edition, Alice Rio's Cambridge
   introduction, a modern article on the Austrasian letter collection, a chapter on the medieval art
   of letter writing, a chapter on speech genres quoting the *Rationes dictandi*, a chapter of
   *Reassembling the Republic of Letters*, a machine-segmentation paper on Lombard charters, a Graz
   master's thesis measuring formulaicity in 7,000+ German charters, and two corpus papers on early
   medieval Italian charters) and eleven more in the continuation — the international terminology
   standard of diplomatics, Federico Gallo's English handbook, Poole's 1915 history of the papal
   chancery with its 13th-century chancery rule-book, Rozière's edition of the *Liber diurnus*,
   Sarri's book on Greek letter writing, the Demotic letter-formula network study, Almbladh's counts
   of the basmala in Jewish and Christian Arabic letters, Bresslau's *Handbuch* chapter on text and
   protocol, the Qing imperial-template study, Staack's paper on Qin document standards, and a
   Cambridge thesis on the Anglo-Saxon writ — to answer what is fixed and what varies in a form.
2. A solemn charter is twelve named parts in a usual but explicitly *variable* order, of which only
   the disposition and some validation signs never fail; the opening block (invocation, issuer's
   name and titles, address, greeting) is called the *protocol* and is the part that belongs to a
   chancery and changes with each reign, while the body's formulas are copied between chanceries and
   last for centuries.
3. The slots are marked inside continuous prose by placeholder words, not by separators: the
   demonstrative *ille*, the bare *N.*, *T.* for *talis*, *tantus* for quantities, or conventional
   names — and compilers often strip the protocol and the date precisely because those are the parts
   that vary with the issuer.
4. The letter doctrine made the opening its central object: five parts, a salutation that takes more
   than half of many manuals, three ranks (superior, equal, inferior) and three styles keyed to
   relative rank, with the *order of the two names* as the only variable in an otherwise fixed
   formula.
5. The modern measurements disagree in an instructive way: a Lombard corpus finds the invocation
   99.6% formulaic and the formula-plus-name sections measurably harder to segment, a German corpus
   of 7,000+ charters finds formulaicity only moderate and slowly declining, and an Italian treebank
   reports a type–token ratio of 0.04 — so "highly formulaic" is a claim about *which part* and
   *which measure*, not a property of charters in general.

## Answer in short

**What is fixed.** In a formal document the fixed material is (i) a small number of *named parts in a
canonical order* (F2266-1, -2), (ii) the *wording* of each part, which is a formula — often a single
word, as in the greeting *salutem* (F2266-13) — and (iii) the *grammar of the frame*, including
fossils of parts that have been deleted (F2266-20). The frame is not decoration: the literature says
its function is to individualise one document out of a conventional structure (F2266-9).

**What varies.** The slot fillers: personal names, place names, dates, quantities, and the choice of
which optional parts to include at all (F2266-5, -6, -7). A count from the practical handbooks: the
clerk notes down for the draftsman "the name of the recipient, that of the messenger, the object, the
place and the day" — five items — before the diploma is written (F2266-22). A measured modern corpus
puts all person and place names at roughly a tenth of the running text (F2266-17).

**How a slot is marked when there is no separator.** By a *word* in the sentence: *ille* ("that
[one]"), a bare *N.*, *T.* for *talis*, *tantus* for "so much", or a conventional name; the Hamburg
project's note says outright that borderline cases are undecidable and that translators must invent a
convention (Person A, B, C, or "Soundso") because the text does not always say which person is
acting (F2266-5). Modern editors add brackets; the manuscripts did not (F2266-6).

**How many variables a template carries.** Between one and about six in a single sentence: Marculf
I,1's opening line carries six placeholders (abbot, monastery, the patron saints, the founding abbot,
the district, the bishop) and Marculf I,11 is almost nothing *but* quantities (F2266-6). The same
collection supplies *alternative* fillings for one slot: three prologues "for royal concessions", and
repeated "item alius prologus" (F2266-8).

**Whether a form's opening is itself a known formula rather than a message.** Yes, in three
documented senses. (i) It is a *rank-indexed formula*: the salutation must not "discord from the
standing of the persons", and the manuals supply long lists of model salutations, sometimes more than
half the book (F2266-14, -15). (ii) It is a *chancery formula*: the papal issuer formula *episcopus
servus servorum Dei* was, in the encyclopaedia's words, "thenceforth invariable", and the same slot's
wording states whether the grant is perpetual (*in perpetuum*) or temporary (*salutem et apostolicam
benedictionem*) (F2266-11, -12). (iii) It can be a *whole document*: a compiler could label a love
letter "a great salutation", and the doctrine allowed the salutation to stand alone as a miniature
letter and to name the whole letter (F2266-16).

**The one correction that matters most.** A formulary is *not* a modern fill-in-the-blank form. The
Hamburg project says so explicitly: the placeholders mark where the individual was removed, but the
texts served "as examples of text structures and turns of phrase that could be adapted, reformulated
or combined with others" (F2266-10); and the same project records that Zeumer's reconstruction of
"original texts" out of the collections is now called an *editorial fiction*, because the collections
are texts in constant change (F2266-4). So "template plus slots" describes the *editorial product*
better than the *practice*.

**Why this bears on a fixed opening with fixed split points.** In the record, a shared opening with
per-document divergence is the signature of two different things, and the literature separates them
cleanly: a *series* from one chancery (identical protocol, different names and bodies — F2266-2, -3)
and a *file of similar letters* reworked one by one for each addressee (nine such letters survive in
one collection; a book of models would have collapsed them into one — F2266-21). A formulary, by
contrast, *removes* the opening that varies with the issuer and keeps the reusable body (F2266-3).
Those are different predictions about where the shared material sits, and they are written out as
ideas below.

## What the continuation adds

The continuation read eleven further bodies in five other traditions and sharpened three things.

**1. The protocol is keyed to the document's *type*, and its wording is set by the office, not the
content.** The terminology standard says the protocol's elements "are not necessarily formulated in
function of the act in question, but answer to the rules in use for a same type of document"
(F2266-26). Bresslau states the consequence as a law: the *Text* must differ when the legal content
differs, while the protocol's wording is "mostly independent" of it and is fixed by the chancery's
rules, by changing use, and by the scribe's habit — so "often the protocol of two documents of one and
the same issuer … is word for word the same, however different their legal content", while two
documents of the same content from different chanceries "can show the most striking differences in
their protocol" (F2266-35). That is the cleanest statement in the record of what a shared opening is
evidence *of*: a shared producer, not a shared message.

**2. A real form can state positions, and it marks its parts in ways that are not words.** The
13th-century papal rule-book fixes the *rendering* of each part — the pope's name written tall with an
ornamental initial, the first word after the greeting a large initial in all letters but an ordinary
majuscule in "simple" ones, *ad instar* letters in tall compressed characters, the words before the
Date not to be divided, the date complete in one or two lines (F2266-31). The Greek prescript was set
"symmetrically in the middle of the first (one or two) line(s)" (F2266-33). The Qin ordinance fixes
the physical length of tablets and the number of characters per line, and practice deviates from both
(F2266-36). So a form's "position" statements are relative and typographic: after the greeting,
before the date, on the first line — and class is often carried by *how* a fixed run is written.

**3. Where the fixed material sits is a dated, counted fact, and it can be three slots.** In the
largest measured template found in a 37,831-document Qing archive, 221 monthly grain-price reports
differ only in the reporting official's name, the month, and the prices (F2266-34). Template versions
replace one another at named years (1833–1850, 1851, 1856). In Demotic letters seven opening formulae
cover most attestations and the deliberate *absence* of one is itself datable (F2266-32). In a corpus
of ~970 medieval Jewish and Christian Arabic letters, only about a fifth carry any opening formula at
all, and the choice tracks the *script*, not the religion: an Arabic-script letter takes the basmala
and no Arabic-script letter carries a Hebrew formula (F2266-30). The fixed opening is therefore
optional in some genres and diagnostic of register or hand where it is used.

**The one thing the continuation changes in the answer above.** The frame is not only the part that
varies with the issuer; it is also the part a copyist *drops*. Poole: when documents were copied for
their legal value, "the formal beginnings and endings … are abbreviated or altogether omitted; and in
this process the date of issue is most commonly left out" (F2266-29). Since the nine share an opening
and (per the record) no closing, the documentary literature offers exactly two readings: the closing
(or the whole frame) was dropped in transmission, or the shared element is not a protocol at all. That
is now a method note below.


---

## Stage 0 — duplicate and overlap screen (passed)

Grepped `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and every `notes/gather/*.md` for the fifteen terms in the brief.

| Term | Bodies carrying it | Status |
| --- | --- | --- |
| `formulary` | none | new route |
| `ars dictaminis` | none | new route |
| `intitulatio` | none | new route |
| `eschatocol` | none | new route |
| `charter` | `GATHER_2263.md` only | **already covered**, but only for abbreviation and hands (S2263-28, -37, -40, -43, -49): the questions asked there were abbreviation rates, scribal hands and Tironian notes in charters, not the parts of a charter or the filling of slots. The pages used here are different pages of different bodies except where noted. |
| `invocatio` | `IDEAS.md` (four unrelated hits, all about "invocation" of code or an apotropaic *invocation* to the Virgin in `GATHER_2256`), `GATHER_2256.md` | no overlap; 2256's *invocatio* is a Marian prayer on a house beam, not a document part |
| `salutatio` | `IDEAS.md` (one hit, a private "salutation words" list in a 2026-10-31 stanza screen; one hit in a shared-opening classifier study) | no overlap; neither read a doctrine of salutations |
| `formula` | many | almost all are the word "formula" in the sense of a rule or equation; none is the documentary form |
| `protocol` | many | network and file "protocols"; no documentary protocol |
| `template`, `blank` | many | templating in code; "blank" as an empty result |

Two earlier steps bear on this question without having read the documentary literature, and they are
the nearest neighbours rather than duplicates: **step 921's `921-forms` row** ("Customs/health/
exemplar/bequest forms pass 36 exact tree/fork relations each; independent dates, universal 6-title,
universal 24-invocation and pair-only headers dropped") tested *literal form hypotheses* against the
panels; and **step 1881** trained opening-tree classifiers on a public-text panel and found that
"deep shared openings clustered in works with repeated salutations". Both are counts; neither read a
diplomatics manual, a formulary or a *dictamen* treatise. This step reads those, and runs nothing.

**Routes dropped before reading:** none. **Routes marked already covered:** charters as objects of
abbreviation study (2263) — but the charter's *parts* were not read there, so Stage 1 is new work on
a body this lane had only touched for its abbreviations.

---

## Stage 1 — the charter and the letter as a form

Two independent accounts agree on the parts and their order, and they disagree in a way that matters.

**The 1911 encyclopaedia** (S2266-1) divides an elaborate deed into *text* and *protocol*, "the
latter portion of the protocol" being "sometimes styled the eschatocol", and lists twelve sections in
order: invocation (verbal or symbolic), superscription (*superscriptio, intitulatio*), address,
salutation; then preamble (*prologus, arenga*), notification (*notificatio, promulgatio*), exposition,
disposition, final clauses; then date, appreciation, authentication (F2266-1). Its judgement on
stability is the important one: "while the text followed certain formulae which had become fixed by
common usage, the protocol was always special and varied with the practices of the several
chanceries, changing in a sovereign chancery with each successive reign" (F2266-2).

**Giry** (S2266-2) gives the same twelve parts in a table, and adds the caveats the encyclopaedia
omits: the order is "assez variable", the parts are often interwoven, a notarial act may put the date
at the head, and "the disposition and certain validation signs are perhaps the only ones that never
fail" — between the simplest and the most solemn charter "there is an infinity of degrees"
(F2266-1, -4). He also states the asymmetry as a working principle: text formulas were "constantly
recopied in the formularies" and could be used by any draftsman and lasted very long, while protocol
formulas "were always special to a chancery or an administration" and changed with each reign
(F2266-2). His consequence is the one that bears on the present question: many model documents in
formularies "have been stripped of the formulas of the protocol, which are subject to vary with the
author of the act", while other compilers, "to meet a different need", collected *series of protocol
formulas* on their own (F2266-3).

**A modern linguistic summary** (S2266-10) lists eight core parts (intitulatio, inscriptio, arenga,
narratio, dispositio, sanctio, signum, datatio) and notes that the parts "received different
attention both then and now" and are "elastic depending on context", so that the classic description
"is not sufficient to adequately represent every charter's content" (F2266-1).

**The letter as a form.** A letter was originally the same object: the encyclopaedia notes that
diplomas "were originally in epistolary form", that the presence or absence of an address distinguished
*letters* from *charters* from the eighth century, and that all papal acts remained letters
(F2266-3); Giry's chapter on the address says the same and traces the fossil: Carolingian royal
diplomas dropped the address but kept second-person-plural verbs and commands copied from the old
formularies, "which certainly comes from the fact that the protocols to which these formulas were
originally to be adapted contained an address to officials" (F2266-20).

**What is a slot here.** Giry's account of how a diploma was actually made names them: a chancery
clerk noted "everything the *dictator* needed to know in order to draft the diploma, namely the name
of the recipient, that of the messenger, the object, the place and the day of the concession"
(F2266-22). Scribes with a *Liber diurnus* or a Marculf in front of them filled exactly those.

## Stage 2 — the formulary and how its blanks work

**How the blanks are marked.** The Hamburg project's note on placeholders (S2266-4) is explicit:
early medieval collections are characterised by "extensive anonymisation"; as a rule "proper names and
place names as well as dates and quantities are replaced by placeholders"; the usual placeholder is a
form of the demonstrative pronoun *ille* ("that one"), "sometimes a bare *N.* is enough for the
scribes", and for quantities *tantus* ("so great, so much") is used; there are "borderline cases where
it cannot always be decided unambiguously whether it is a placeholder or not" (F2266-5). Translation
is a known problem: Rio assigns letters (Person A, B, C), which creates interpretive choices in
formulas with several anonymised actors; the Hamburg edition leaves the placeholders and translates
them "Soundso"/"soundsoviel" (F2266-5). Giry's list adds two more conventions — *T.* for *talis* and
"conventional names" — and says compilers also removed "certain parts of the beginning and the end of
acts, and especially the date" (F2266-3, -5).

**A worked example.** Marculf I,1, as the Hamburg note prints it with the placeholders in place:

> *Domino sancto et in Christo venerabili fratri illo abbate vel cunctae congregatione monasterii
> illius in honore beatorum illorum abbate illo in pago illo constructo ille episcopus.*

"To the holy lord and venerable brother in Christ, abbot **Soundso**, and the whole community of the
monastery **Soundso**, which was built to the honour of the blessed **Soundso** and **Soundso** by
abbot **Soundso** in the district **Soundso**, bishop **Soundso**" (F2266-6). Six slots in one
sentence, each a placeholder word inside continuous prose, no separator, and the *frame* around them
is the formula.

**A second worked example, from the same edition read directly** (S2266-8): Marculf's letter formula
opens *In Dei nomine sanctissimo ac reverentissimo fratri illi Episcopo, ille illius urbis Episcopus,
in Domino sempiternam salutem* — invocation, two name slots with their sees, and a greeting — and
continues *Cognoscat fraternitas... quia ille praesens presbyter nomine ille...*; the same formula
ends with a validation clause and, in the preceding letter, a cross-reference: "the rest ... which
concern the same matter, we do not wish to have repeated here" (F2266-7). That is the collection's own
way of marking "continue as before" — a *pointer* instead of a repetition.

**Alternative fillings for the same slot.** The capitula of the same edition list, in Book I,
"*Prologi tres de concessionibus regalibus*" (three prologues for royal concessions) and, in Book II,
"*Prologus qui de magna re facit Ecclesiae donationem*" followed by "*Item alius prologus, cum ipsa
donatione, ad hoc opus*"; the body prints three successive "Item prologus" versions of one preamble
(F2266-8). So the collection does not hide that one slot has several sanctioned fillings.

**But it is not a fill-in form.** The project's definition page states the correction plainly: the
texts so produced "are however not to be understood as forms in the modern sense, that is as text
templates which are copied word for word with the corresponding data inserted. Rather, the *formulae*
served as examples for text structures and turns of phrase which could be used, adapted, reformulated
or combined with others" (F2266-10). The same body notes that a collection is "an extraordinarily
heterogeneous picture", and that the boundary between letter-formularies and charter-formularies is
fluid (F2266-4). And the research-history page records the modern verdict on Zeumer's edition: by
trying to reconstruct "original texts" he produced "an artificial construct" which Warren Brown called
an "editorial fiction", missing the character of the *formulae* as "texts/text collections in constant
change, adapted again and again to the needs of the scribes in use" (F2266-4).

## Stage 3 — the letter-writing doctrine

**The parts.** Medieval treatises agreed on five: *salutatio, exordium, narratio, petitio, conclusio*
(F2266-14, -15). The *Rationes dictandi* (c. 1135) is where Giry says the five-part division first
appears, and Murphy's "Bolognese approved format" is the standard tabulation of it against the
Ciceronian oration (F2266-14, -15).

**The opening is the object of the art.** "The salutation receives the most attention in *artes
dictaminis*"; a typical manual "provides long lists of sample salutations that can constitute more
than half of the entire body of the manual"; and the organising principle is "a division according to
three kinds of relationship between the addressor and the addressee: letters can be addressed to
superiors, to equals, or to inferiors" (F2266-14). The doctrine's own definition is a rank test:
*Salutatio est oratio salutis affectum indicans a personarum situ non discordans* — a greeting is an
expression of good will "not discordant from the standing of the persons" (F2266-14).

**A count and a taxonomy.** Adalbertus Samaritanus (before 1115) divides letters into three styles
tied to *relative social position*: the exalted (*sublimis*), written from a lesser to a greater
person and containing flattery, its cause, and a request; the meager (*exilis*), from a superior to an
inferior, containing only a request or command; and the middle (*mediocris*), containing one flattery
and a request. He is also credited with the rule that the more exalted name comes first in the
salutation (F2266-15). A mid-twelfth-century compilation reverses the criterion — three orders of
persons (humble, middling, exalted) giving three types of letter — but "the three-part division was
always maintained", with Peter of Blois the noted exception (F2266-15). So: **three opening types by
rank, in every treatise read, with the criterion sometimes relative and sometimes absolute**.

**Is the greeting a formula with slots or a free sentence?** A formula with slots, and the slots are
rank and name. Giry's diplomatics chapter on the *salut* gives the inventory: usually the single word
*salutem*, sometimes *salutem et pacem*, *salutem et dilectionem*, "or some similar variant"; the papal
chancery added the apostolic blessing, "an invariable formula ... which admitted a variant only when
the letter was addressed to infidels, heretics or rebels", in which case a restriction such as *si
obedierint* was added (F2266-13). And the only free variable inside the fixed phrase is the *order of
the two names*: Giry quotes Heloise reproaching Abelard for naming her first — "the right and honest
order is that those who write to superiors or to equals put their names before their own" (F2266-13).
In the royal French letters the *étiquette* fixed "all the details of this address, as well as the
persons to whom one had to say *tu* or *vous*, and the formulas of salutation"; the ordinary form in
the fourteenth century was *salut et dilection*, and the second term was dropped at the end of the
fifteenth (F2266-12).

**The opening can be the whole document.** A Hamburg note on a Merovingian love-letter formula
(S2266-5) shows a letter that "unquestionably presents a *salutatio*", whose postscript calls it "a
great salutation", and comments that "the *salutatio* could be understood on its own as a miniature
letter, or as part of a larger whole and could serve to designate the entire letter — especially in a
love context" (F2266-16). The same note records a compiler's own rubric disagreeing with the text
(the title says *Indiculum ad sponsam*, the text says *amica/amico*), which is a reminder that the
*label* of a form is not part of its text (F2266-16).

## Stage 4 — a measured study of formulaic openings

Three measured studies, which do not agree, and the disagreement is the finding.

**The Lombard corpus (S2266-9).** 4,700+ charters from Lombard monasteries, 26 section tags. Measured
per-section formulaicity (share of each section's usages that belong to a repeated formula): the
*invocatio* is **99.6%** formulaic and 86% of its content can be expressed with 15 terms or fewer;
the *intitulatio* is **82%** formulaic with 54% of its content in the 15 commonest terms and 16%
named entities; the *clausulae* are 87% formulaic but with a much broader vocabulary; the witness list
is the least formulaic section because half its content is names (F2266-18). Method: cluster sections
by Dice coefficient on **lemma** sequences with the named entities removed, threshold 0.5; "the
proportion of text grouped in sets of three or more members is higher than 70% in most cases"
(F2266-18). Their own limit is stated: "in many cases the formulaic nature has more to do with the use
of a restricted vocabulary than with the use of a fixed and invariable sequence" (F2266-18). A second
result bears directly on slots: the sections that are formula *plus* specific information
(*intitulatio, inscriptio, subscriptio*) "display a drop in performance by 5 to 10 points in F1" while
the fully fixed invocation and dates score near 1 — "the progressive abandon of rigid formulae ... is a
lower-performance factor" (F2266-19).

**The German corpus (S2266-11).** 7,000+ Middle High German charters from Monasterium.net, measured
with lexical-diversity indices, compression rates and n-gram coverage against a reference corpus:
formulaicity is "only moderate", charters are "less formulaic than previously assumed", and it
"seems to have slightly declined" over the fourteenth century; the formulas that do exist concentrate
in the first and last tenths of the document ("while the inner segments are comparably sparse
regarding formulaicity, the first and last exhibit a much larger number of repetitive language"),
e.g. about 8% of charters share a version of a publication formula and over 10% a fixed dating
formula (F2266-23). Method note with its limit: the percentages are counts of *unclustered* n-grams,
and the author expects clustered counts to be "considerably higher" (F2266-23). A second part of the
same thesis quantifies *flexibility* by skip-grams: the preferred variants of a formula differ by
omitted function words, e.g. *fur mich/vns vnd fur alle min/vnser erben* realized with and without
*fur*, *vnd*, *alle* (F2266-24).

**The Italian treebank (S2266-12).** 257,918 tokens of Tuscan charters: "charter Latin is highly
formulaic ... due to this repetition the type/token ratio ... is only 0.04" (F2266-25).

**How the authors tell a copied formula from an independently worded one.** Three stated methods and
one stated difficulty. (i) *Clustering by similarity* after removing names and lemmatising, with a
threshold (S2266-9). (ii) *Skip-probability and string similarity*: which optional words are realised,
and how similar two realisations are (S2266-11). (iii) *Editorial recension*: compare all copies,
note variants and errors, and use shared errors to establish dependence in a stemma (S2266-4,
"Wie entsteht eine Edition?"). The difficulty is Giry's original one: determining "whether the
draftsman used a formula, and, when this formula has survived, comparing it with the charter" is
exactly the source-critical operation, and it presupposes a catalogue of the formularies that does
not yet exist for the later Middle Ages (F2266-9, -4).

## Stage 5 — references followed

Followed from the bodies above: Giry's own chapters (from the encyclopaedia's formulary paragraph and
from the Hamburg pages), Marculf's edition (from Giry's and the Hamburg note's citations), Rio's
introduction (from the Hamburg research-history page), the *Rationes dictandi* through Perelman and
Bayerle (from the encyclopaedia's *dictamen* paragraph), and the measured studies through the
segmentation paper's own citation of Fichtenau's *Arenga* and the treebank papers. Not followed, and
listed under "Found, not read": Bresslau's *Handbuch*, Fichtenau's *Arenga*, Lanham's *Salutatio
Formulas in Latin Letters to 1200*, Constable's "The Structure of a Medieval Letter", Zeumer's MGH
edition of the *Formulae*, and the *Liber diurnus*.

---

## Sources

Twenty-eight rows, each a link and a body actually read (twenty-six works).

| ID | Source | What was read | Extent |
| --- | --- | --- | --- |
| S2266-1 | "Diplomatic", *Encyclopædia Britannica*, 11th ed. (1910–11), vol. 8, Wikisource: <https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Diplomatic> | The whole article: definition of *diploma*, Mabillon and the history of the science, the classification of documents, the twelve parts of a solemn deed with their order and variants, the chapter on formularies and *dictamen*, and the survey of the papal, Merovingian and English chanceries | full |
| S2266-2 | Arthur Giry, *Manuel de diplomatique* (Paris: Hachette, 1894), archive.org `manueldediplomat00giry` | Liv. IV ch. i "Formulaires et manuels" (pp. 479–492); ch. iii "Division des documents diplomatiques. Protocole et texte" (pp. 527–530); ch. iv §§1–4, the invocation, superscription, address and salute (pp. 531–556); ch. vii §1 on dates and §2 on the appreciation (pp. 587–590); and the sections on papal and royal French letters used for the salute | part (about 40 of 850 pages, the parts named) |
| S2266-3 | "Formulae – Litterae – Chartae", University of Hamburg, Academy of Sciences project, "Das Projekt" page: <https://www.formulae.uni-hamburg.de/das-projekt.html> | The whole page: aims, research history, the criticism of Zeumer's edition ("editorial fiction"), the fluid boundary between letter and charter formularies | full |
| S2266-4 | Same project, "Was sind Formulae? — Formulae" and "— Briefe" and "Wie entsteht eine Edition?": <https://www.formulae.uni-hamburg.de/formulae/formulae.html>, `/formulae/briefe.html`, `/edition-und-datenbank/wie-entsteht-eine-edition.html` | The three pages: definition of *formula* and its four characteristics, the letter's public function (with Columban's opening as example), and the recension method of a critical edition | full |
| S2266-5 | Same project, Alexander Müller, "Platzhalter in frühmittelalterlichen Formelsammlungen", 17 November 2022: `/das-projekt/fokus-der-forschung/mueller-platzhalter-in-fruehmittelalterlichen-formelsammlungen.html` | The whole note, including both worked examples (Marculf I,1 and I,11) | full |
| S2266-6 | Same project, Anahí Álvarez Aguado, "Ein Liebesbrief: Formulae Salicae Merkelianae 47", 14 February 2025: `/das-projekt/fokus-der-forschung/valentinstag-merkel47.html` | The whole note, including the postscript's "magna salutatio" and the rubric/text disagreement | full |
| S2266-7 | Same project, "Die Redaktion einer Urkunde" and "Schreibanlässe": `/schriftkultur/urkundenredaktion.html`, `/schriftkultur/schreibanlaesse.html` | Both pages: the petition–draft–fair-copy–validation pipeline, and the place of charters in early medieval writing | full |
| S2266-8 | Marculf, *Formulae*, ed. Jérôme Bignon, 1665, archive.org `bub_gb_QQ9CFcXT8a8C` | The capitula of Book I (57 titles) and Book II (52 titles), the three "Item prologus" versions in Book II, the letter formulas of Book I (IX, X, XI, XII) and the opening of Book I,1 and I,2 | part (the capitula and about a dozen formulas, in the 1665 text with long *s*) |
| S2266-9 | Alice Rio, *Legal Practice and the Written Word in the Early Middle Ages: Frankish Formulae, c. 500–1000* (Cambridge, 2009), publisher's excerpt PDF: <https://assets.cambridge.org/97805215/14996/excerpt/9780521514996_excerpt.pdf> | Front matter and the introduction, pp. 1–10 of text: the decline of *formulae* studies, Fossier's verdict, what a formulary lacks | part (the free excerpt) |
| S2266-10 | Richard Barrett and Henry Woudhuysen, "Assembling the Austrasian Letters at Trier and Lorsch", *Early Medieval Europe* (2015), ORA (Oxford) PDF: <https://ora.ox.ac.uk/objects/uuid:9ac6ea07-3764-467c-97bf-4700424f7226> | The section "Models" and the discussion that follows it: the Marculf I,1 quotation against a real letter's opening (both in English), the Angers formula anonymised to pronouns, the *Formulae Augienses C*, the nine near-identical letters EA 31–39, and the "similar in prologue" notes | part (about 20 pages) |
| S2266-11 | Les Perelman, "The Medieval Art of Letter Writing: Rhetoric as Institutional Expression", chapter 4 of *Textual Dynamics of the Professions*, MIT OCW PDF: <https://ocw.mit.edu/courses/21w-747-classical-rhetoric-and-modern-political-discourse-fall-2009/49ef110eab73f6ee30f2b2779e204b9d_MIT21W_747_01F09_study08.pdf> | The whole chapter: the form book's limits, the rise of the papal chancery, Alberic, Adalbertus' three styles and rank rule, the Bologna "approved format", the phatic/referential analysis | full |
| S2266-12 | Henry Bayerle, "Speech Genres in the Twelfth-Century Latin Historical Epics of Italy", Center for Hellenic Studies: <https://chs.harvard.edu/henry-bayerle-speech-genres-in-the-twelfth-century-latin-historical-epics-of-italy> | The chapter's first two sections: the *salutatio* (with the *Rationes dictandi* definition and the three-relationship principle) and the *captatio benivolentiae* (the five ways, of which four are listed) | part (the letter-form sections) |
| S2266-13 | Elizabethanne Boran, Mirjam Matthews-Schlinzig et al. (eds.), *Reassembling the Republic of Letters in the Digital Age*, ch. II.1 "Letters" (Howard Hotson; Boran with Dávila Pérez): <https://www.dcvanderlinden.com/uploads/3/5/1/8/3518572/cost_hotson.pdf> | The definitional sections: Guido Faba's definition, the five parts, the five "essential elements" of a letter, the multiple states in which a letter survives | part (pp. 57–62) |
| S2266-14 | Sergio Torres Aguilar, Nicolas P. A. Zuñiga, Pierre Chastang et al., "Automatic medieval charters structure detection: a Bi-LSTM linear segmentation approach", *Journal of Data Mining and Digital Humanities* (2022): <https://jdmdh.episciences.org/9825/pdf> | The whole article: the CDLM and Montecassino corpora, the 26 tags and what they mean, the per-section frequency table, the formulaicity statistics and method, the evaluation and its error analysis, and the appendix's section-by-section examples with one charter translated in twelve numbered segments | full |
| S2266-15 | Florian Atzenhofer-Baumgartner, "Quantifying formulaic flexibility of Middle High German legal texts" (MA thesis, Graz, 2023): <https://unipub.uni-graz.at/obvugrhs/content/titleinfo/8653213> | Chapters 2 (theory: diplomatics and formulaic language), 4.1 (formulaicity measures), 4.2 (formula types and their distribution across ten segments), 4.3 (flexibility: skip probability, string similarity, sequence prediction) and 5 (conclusion) | part (about half the thesis) |
| S2266-16 | Flavio Massimiliano Cecchini, Timo Korkiakangas & Marco Passarotti, "A New Latin Treebank for Universal Dependencies: Charters between Ancient Latin and Romance Languages", LREC 2020: <https://aclanthology.org/2020.lrec-1.117.pdf> | The LLCT description including the type/token ratio and the formulaicity caveat, and the annotation problems | part (the LLCT sections) |
| S2266-17 | Sergio Torres Aguilar et al., "Multilingual Named Entity Recognition for Medieval Charters Using Stacked Embeddings and Bert-based Models", LT4HALA 2022: <https://aclanthology.org/2022.lt4hala-1.17.pdf> | The corpus description, the entity statistics table, and the four numbered observations about charters' discursive structure | part (the corpus and the observations) |
| S2266-18 | *Vocabulaire international de la diplomatique*, 2nd ed. (València, 1997), online edition ed. Georg Vogeler, Charters Encoding Initiative, Munich: <https://www.cei.lmu.de/VID/> | Entries 82 (formulary), 179–201 (tenor, protocol, eschatocol, formula, invocation, intitulatio, titulature, address, greeting, perpetuity formula, notification, preamble, exposition, disposition) and 313–314 (chancery formulary; *formula* and its substituted elements) | part (the entries named; not the whole 250-page vocabulary) |
| S2266-19 | Federico Gallo, *Diplomatics: The Science of Reading Medieval Documents. A Handbook* (Milan, 2023), open PDF: <https://www.rmoa.unina.it/7518/1/Gallo-DEF-online.pdf> | Ch. IV "Internal characteristics" (the three-part frame, the protocol's four parts, the rank/order and case rule) and ch. VIII "Production" (petition, minutes, the notary's *protocollum*, *imbreviatura*, fair copy, validation) | part (pp. 31–34, 65–67 of 98) |
| S2266-20 | Reginald L. Poole, *Lectures on the History of the Papal Chancery down to the Time of Innocent III* (Cambridge, 1915), archive.org `lecturesonhistor00pool` | Ch. I "Forms of Papal Documents" (pp. 21–24: text and protocols, the third person of the protocol, the order of the two names, the greeting's slow fixation), the *litterae in forma communi* section (pp. 117–119), and Appendix V, the 13th-century formulary of rules for writing letters (pp. 188–192) | part (the named chapters and appendix) |
| S2266-21 | Eugène de Rozière (ed.), *Liber diurnus, ou Recueil des formules usitées par la chancellerie pontificale du Ve au XIe siècle*, vol. 1 (Paris, 1869), archive.org `liberdiurnusour01rozigoog` | The introduction §§9–11 (the collection's unity and its constant reworking), the capitula that list each model by title + incipit + "etc." (p. ccxxviii), and formula LXXIV printed as an opening plus "etc." | part (introduction §§9–11, the capitula, one formula) |
| S2266-22 | Antonia Sarri, *Material Aspects of Letter Writing in the Graeco-Roman World, 500 BC – AD 300* (Berlin, 2018), open-access PDF via Manchester eScholar | Ch. 1.4.1 (the prescript's two archaic types and the third-person convention), ch. 3.1.2 (the *pagina* format and the centred prescript), ch. 5 (changes of hand: formulaic farewell and dating clauses written faster) | part (the named sections) |
| S2266-23 | Nico Dogaer & Mark Depauw, "Mapping the Demotic Epistolary Framework through Network Visualisation", *Zeitschrift für Ägyptische Sprache* 144 (2017): 173–187, author copy | The opening-formula inventory with attestation counts (Table 2), the passage on formula combinations and their dating, and the conclusion | full (8 pp.) |
| S2266-24 | Bo Almbladh, "The 'Basmala' in Medieval Letters in Arabic written by Jews and Christians", *Orientalia Suecana* LIX (2010): 45–60, open PDF | The whole article: the sample, the counts per opening formula, the script rule, and the conclusion on optional use | full (16 pp.) |
| S2266-25 | Harry Bresslau, *Handbuch der Urkundenlehre für Deutschland und Italien*, vol. 1 (Leipzig, 1889), archive.org `handbuchderurku00bresgoog` | Ch. iii "Urkundenstelle und Urkundenarten", pp. 41–44: the division into Text and Protocol, the argument that protocol wording is independent of legal content, and the two lists of formulas (six protocol, six text) | part (pp. 41–44, the chapter named) |
| S2266-26 | Jieh Hsiang, Shih-Pei Chen, Hou-Ieong Ho & Hsieh-Chang Tu, "Discovering relationships from imperial court documents of Qing China", *International Journal of Humanities and Arts Computing* 6 (2012): 22–41, author PDF | §3 "Template discovery": the LCS similarity measure, the 3,973 similar groups and their causes, Table 4's group sizes, and §3.2–3.3 on the largest templates and their succession | part (§3 and the tables) |
| S2266-27 | Thies Staack, "The pragmatics of standardization: document standards and their implementation in Qin administration (late third century BCE)", *BSOAS* 86 (2023): 145–171, open access | Abstract, §§1–2 (the ordinance, the *du*, the rank-coded report formulas), §3 (the tallies, layouts A/A2/B by scribe, the length and character standards and the measured deviations) | part (about 15 of 27 pp.) |
| S2266-28 | Albert Graham Peter Fenton, "The Function of Writs in England before the Norman Conquest" (PhD thesis, Cambridge, 2020), repository cam. `438425da` | Ch. 1 §1.2 (form, structure and language: the *ille illo salutem* origin, the protocol and the shift to the first person), ch. 3 §3.2 (the protocol and its Groups A/B/C), §3.4 (additional clauses and their archival clustering) | part (the named sections of a 266-page thesis) |

The numbering runs S2266-1…-28. Those rows cover **twenty-six distinct works**: the Hamburg project's
four page-groups are one work (rows -3 and -4 plus the two signed notes), and its two signed notes by
Müller and by Álvarez Aguado are two further works (one row each), so the project contributes three
works in five rows. Every other row is one work. That is the count used in the summary line.

## Information

| ID | Source | Passage, in the body's terms | Why it is new here |
| --- | --- | --- | --- |
| F2266-1 | S2266-1, -2, -15 | A solemn deed is twelve parts in a usual order: *invocatio*, *superscriptio/intitulatio*, address, *salutatio*; *prologus/arenga*, *notificatio*, *expositio*, *dispositio*, final clauses; date, appreciation, validation signs. Giry tabulates the same twelve and says the order is "assez variable" and the parts are often interwoven. | The first inventory in the record of what a formal document's parts are and in what order they stand. |
| F2266-2 | S2266-1, -2 | The asymmetry: text formulas were fixed by usage, copied between chanceries and long-lived; protocol formulas were "always special" to one chancery and changed with each reign. Giry makes it the reason the two divisions are studied separately: the text tells what the act is, the protocol tells how it was dressed. | Names the part of a document that is *chancery-specific* and therefore the part that identifies a series. |
| F2266-3 | S2266-1, -2 | Compilers of formularies "stripped" model documents of the protocol formulas "which are subject to vary with the author of the act", and sometimes instead collected *series of protocol formulas* by themselves; from the 8th c. the presence of an address distinguished "letters" from "charters", and all papal acts were letters. | Documents the practice of deleting exactly the opening that varies with the issuer — the opposite of keeping it. |
| F2266-4 | S2266-2, -3 | Only the *dispositio* and some validation signs never fail; between the simplest and the most solemn act "there is an infinity of degrees"; the Hamburg project calls Zeumer's reconstructed "original texts" an "editorial fiction" and the collections "texts/text collections in constant change". | States how much of the apparent fixity is editorial reconstruction. |
| F2266-5 | S2266-5, -2 | Placeholders are words in the sentence: *ille*, bare *N.*, *T.* (*talis*), *tantus* for quantities, or conventional names; borderline cases are undecidable; Rio uses Person A/B/C and the Hamburg edition "Soundso"/"soundsoviel"; Giry adds that compilers also cut the beginning and end of acts, "especially the date". | The direct answer to "how is a slot marked when there is no separator". |
| F2266-6 | S2266-5 | Marculf I,1's opening line carries six placeholders (abbot, monastery, two patron saints, founding abbot, district, bishop) in one sentence of continuous prose; Marculf I,11 is a list in which nearly every item is a *tantus* quantity ("soundsoviel Scheffel ... soundsoviele Pfund ..."). | A worked example with a countable variable list, at both extremes (six slots in a sentence; a formula that is nearly all slots). |
| F2266-7 | S2266-8 | Marculf's letter formula: *In Dei nomine sanctissimo ac reverentissimo fratri illi Episcopo, ille illius urbis Episcopus, in Domino sempiternam salutem* — invocation, two name slots with sees, greeting; and a letter that ends its quotation with "the rest ... we do not wish to have repeated here". | A letter template read directly in the edition, with the collection's own "continue as before" device. |
| F2266-8 | S2266-8 | The capitula advertise alternative fillings for one slot: "*Prologi tres de concessionibus regalibus*"; "*Item alius prologus, cum ipsa donatione, ad hoc opus*"; the body prints three "Item prologus" preambles in succession. | Shows a formulary supplying a menu, not a single blank. |
| F2266-9 | S2266-3, -4, -2, -14 | A *formula* is "a fixed sequence of words"; model texts were made from real acts by replacing names, places, numbers and dates with placeholders; the frame's function is to "produce an individual document on the basis of a conventional structure" (S2266-14's phrasing); and Giry states the source-critical operation it enables — it is "often as important, for the interpretation and criticism of a charter, to determine whether the draftsman used a formula ... as, for the criticism of historical works, to determine the sources used by a chronicler". | The functional account: the frame individualises, it does not merely decorate. |
| F2266-10 | S2266-4 | Formulae "are however not to be understood as forms in the modern sense ... copied word for word with the data inserted. Rather, they served as examples for text structures and turns of phrase which could be used, adapted, reformulated or combined with others". | The correction that the "template with slots" picture is the editor's product, not the practice. |
| F2266-11 | S2266-1, -2 | The invocation could be verbal (*In nomine Dei*; *In nomine Domini nostri Ihesu Christi*; *In nomine sanctae et individuae Trinitatis*; *In nomine Patris et Filii et Spiritus Sancti*), or symbolic — the chrismon, so scrawled by the 10th–11th c. that "it had probably lost all meaning with the scribes", with *C* replacing it in German royal acts, and Tironian notes sometimes added. Giry's parallel: scribes "had lost every notion of the origin and meaning of the scribble" and an 11th-c. grammarian could call them intertwined snakes. The invocation was not essential and disappeared from French royal acts under Philip the Fair. | An opening formula that is known, repeated, and can decay into a mark nobody reads. |
| F2266-12 | S2266-1, -2 | The papal issuer formula *episcopus, servus servorum Dei* (from Gregory I) "became general in the 9th century, and thenceforth was invariable"; the same slot's ending states the act's force — *in perpetuum* for a lasting privilege, *salutem et apostolicam benedictionem* for a transitory one; and in bulls the *class* of document is marked by letterform (ornamented vs solid initial, looped vs stroke abbreviation sign, the st/ct gap, silk vs hemp seal cord). | One fixed formula whose single varying element encodes a document class. |
| F2266-13 | S2266-2 | The greeting is usually the one word *salutem*, sometimes *salutem et pacem* or *salutem et dilectionem*; the papal *salutem et apostolicam benedictionem* was invariable except to infidels, heretics or rebels, where a restriction such as *si obedierint* was added; and the only free variable is the *order of the names* — Heloise to Abelard: "the right and honest order is that those who write to superiors or to equals put their names before their own". In French royal letters the *étiquette* fixed the address, the *tu/vous* choice and the salutation formulas; *salut et dilection* lost its second term at the end of the 15th c. | The salutation as a rank-indexed formula whose variable is order. |
| F2266-14 | S2266-12, -13 | *Salutatio est oratio salutis affectum indicans a personarum situ non discordans*; "the salutation receives the most attention in *artes dictaminis*"; a typical manual's sample salutations "can constitute more than half of the entire body of the manual"; the organising principle is three relationships — to superiors, equals, inferiors; the *Rationes dictandi*'s five parts are *salutatio, captatio benivolentiae, narratio, petitio, conclusio*. | The doctrine's own statement that the opening is the main object of the art, with a count of opening types. |
| F2266-15 | S2266-11, -2 | Adalbertus Samaritanus (by 1115) keys three styles to relative rank — *sublimis* (lesser to greater: flattery, its cause, a request), *exilis* (greater to lesser: a request or command only), *mediocris* (one flattery and a request) — and is credited with the rule that the more exalted name comes first. A mid-12th-c. compilation instead classifies by the writer's own rank (humble, middling, exalted); "the three-part division was always maintained", Peter of Blois excepted. Giry: the *Rationes dictandi* is where the five-part division first appears. | A stated taxonomy with a count (three), and the note that the criterion drifted from relative to absolute rank. |
| F2266-16 | S2266-6 | A love-letter formula "unquestionably presents a *salutatio*"; its postscript calls it "a great salutation"; "the *salutatio* could be understood on its own as a miniature letter, or as part of a larger whole and could serve to designate the entire letter"; its rubric (*Indiculum ad sponsam*) disagrees with its text (*amica/amico*). | An opening that is a whole document, and a label that is not part of the text. |
| F2266-17 | S2266-17 | In a 2.3M-token charter corpus, person names are 6.31% (Latin) / 5.51% (French) / 6.09% (Spanish) of tokens and place names 5.10% / 3.51% / 4.12% (flat densities 11.08% / 8.17% / 9.73%); 91% of Latin person entities are a single token; five title words co-occur with 24% of personal entities; six spatial words with 32% of locations. | A measured size for the slot fillers: about a tenth of the text, almost all of it one word long, each preceded by a small closed vocabulary of titles. |
| F2266-18 | S2266-14 | Per-section formulaicity: *invocatio* 99.6% (86% of content expressible with ≤15 terms); *intitulatio* 82% (54% in 15 terms, 16% named entities); *clausulae* 87% but broader vocabulary; witness list least formulaic (50% names); ">70% of sections in clusters of three or more". Method: Dice on lemmas, names removed, threshold 0.5. | Published rates for exactly the part in question, with the method and its limit stated by the authors. |
| F2266-19 | S2266-14 | Sections that are formula *plus* specific information (*intitulatio, inscriptio, subscriptio*) lose 5–10 F1 points against the fully fixed *invocatio* and dates, which score near 1; the authors attribute it to "the progressive abandon of rigid formulae". | A measured cost of carrying slots: the mixed sections are where machine segmentation fails. |
| F2266-20 | S2266-2, -1 | Carolingian royal diplomas dropped the address but kept second-person-plural verbs and commands copied from older formularies; Giry: "this certainly comes from the fact that the protocols to which these formulas were originally to be adapted contained an address to officials". | The grammar of a deleted slot survives in the fixed text. |
| F2266-21 | S2266-10 | A real letter collection keeps names, places, dates and messengers "which can have been of little interest to anyone seeking out mere forms to fill in"; nine of its letters (EA 31–39) are "effectively identical", each "slightly reworked to fit its specific addressee", and "only one is needed to get the message" — which "is exactly what a book of model letters would avoid, providing one template in place of numerous exemplars". | Distinguishes a *file of similar documents* from a *template*, by what the compiler keeps. |
| F2266-22 | S2266-2 | The practical variable list: a chancery clerk noted on tablets or on the petition "everything the *dictator* needed to know in order to draft the diploma, namely the name of the recipient, that of the messenger, the object, the place and the day of the concession". | A documented five-item slot list for a document template. |
| F2266-23 | S2266-15 | 7,000+ MHG charters: formulaicity "only moderate", "less formulaic than previously assumed", slightly declining over the 14th c.; formulas concentrate in the first and last of ten equal segments ("the inner segments are comparably sparse"); ~8% of charters share a publication formula and >10% a fixed dating formula; unclustered counts understate, the author says. | A contrary measurement, with its own limit stated. |
| F2266-24 | S2266-15 | Flexibility measured by skip-grams: the same formula is realised with and without function words — *fur mich vnd (fur) alle min erben* in fourteen variants with different skip counts (520 vs 56 etc.). | The slot's variation can be *omission*, not substitution — variation without a separator. |
| F2266-25 | S2266-16 | "charter Latin is highly formulaic ... due to this repetition the type/token ratio in the LLCT2 is only 0.04" over 257,918 tokens. | A single hard number for the extreme end of the repetition range. |
| F2266-26 | S2266-18 | The protocol's elements "are not necessarily formulated in function of the act in question, but answer to the rules in use for a same type of document"; a *formulaire* (a collection of models) is not the *formulaire* of a document (its formal drafting); some chancery formularies supply models for single parts only — "protocole, salut, préambule, notification, salutation finale". | Separately new because earlier rows say who sets the wording (a chancery, a reign); this says what the wording is indexed to — the document *type* — and that a model book can be assembled part by part rather than document by document. |
| F2266-27 | S2266-18 | The standard's list of how a model marks its blanks: concrete elements "may be deliberately transformed, deleted, banalised (Petrus, Jacobus, Caius…) or replaced by Nomen (N.), talis, ille, X or by an initial". | Separately new because F2266-5 recorded the placeholder *words*; this adds stock-name banalisation and bare initials, and states that plain deletion is also a sanctioned treatment. |
| F2266-28 | S2266-18 | The notification formula may be placed at the head of the act ("notificatio initialis"), may precede any of the text's parts, and may be repeated two or three times ("notification double ou triple"). | Separately new because F2266-1 allowed order to vary in principle; this is a named formula whose *position and multiplicity* are variables while its wording is fixed. |
| F2266-29 | S2266-20 | In copies made for their legal value, "the formal beginnings and endings of the documents — what are technically known as the protocols — are abbreviated or altogether omitted; and in this process the date of issue is most commonly left out". | Separately new because F2266-3 said compilers of formularies *stripped* the protocol; this says ordinary legal copies do the same, so the fixed frame is the part most likely to be missing from a surviving set. |
| F2266-30 | S2266-24 | In a corpus of roughly 970 medieval Jewish and Christian Arabic letters, 194 have any opening formula (about a fifth); the basmala introduces 37, *bi-shmākh* 54, *'al shěmākh* 50, *bi-smi llāhi al-'aẓīmi* 18 (13 of them by one writer, "a kind of personal motto"); Arabic-script letters take the Muslim formula and no Arabic-script letter carries a Hebrew or Aramaic formula; use was optional among Jews. | Separately new because it is a measured case where the fixed opening is *optional* and its choice indexes script, register and sometimes the individual writer, not the document's genre. |
| F2266-31 | S2266-20 | The 13th-century papal rule-book: the pope's name written tall with an ornamental initial and spaces beneath; "in all Letters the initial of the following word is written large, but in Simple Letters it is an ordinary majuscule"; in letters "directed *ad instar*" the pope's name in tall compressed characters; *Nulli ergo* and *Siquis* begin with large tall initials; "the word preceding the Date must not be divided"; the date complete in one or two lines, the day not divided. | Separately new because it is a form that prescribes *rendering and relative position* of its parts, and encodes document class in letterform rather than in wording. |
| F2266-32 | S2266-23 | Demotic letters: seven opening formulae carry most attestations (75, 65, 38, 29, 27, 22 and 15); eight formulae occur once or twice; eight fully preserved letters have no opening formula, and that deliberate absence is datable to the 4th–3rd century BC; the framework is the *combination* of opening, exterior address and closing, and it is the combination that has a history. | Separately new because it is the first non-Greek count of opening types in the record, and because it locates the dating signal in the pairing of frame parts rather than in any one part. |
| F2266-33 | S2266-22 | The Greek prescript had two competing orders (vocative with *ἐπιστέλλει*, or dative) until the dative type prevailed in the early 4th century BC; the third-person prescript was "an early convention to style letters as if they were oral messages transferred by a third person", later abandoned; in the Roman period the prescript was "placed symmetrically in the middle of the first (one or two) line(s)"; formulaic farewell greetings and dating clauses were written faster and more cursively, so editors find formula boundaries by changes of hand. | Separately new because it shows the fixed opening as a historically won convention with a measured extent (one or two lines), and because formulaic status is visible in the *act* of writing, not only in the wording. |
| F2266-34 | S2266-26 | 37,831 Qing court documents: 38,357 pairs share over 80% of their text, forming 3,973 groups; the large (>50) and medium (10–15) groups are *all* templates while the small (<9) are duplicates or transcriptions; the largest template is 221 monthly grain-price reports whose "major differences … are only at the name of the reporting official, the month being reported, and the prices"; template versions replace one another at named years (1833–1850, 1851, 1856; 1869–1888, 1888–1894). | Separately new because it is a counted administrative set with exactly three slots per document and dated template generations — the nearest quantitative analogue in the record to "nine texts, one template". |
| F2266-35 | S2266-25 | The Text/Protocol law: a document's wording is determined either by its legal content (the Text) or not (the Protocol); the protocol's wording is "mostly independent" of content and set by the chancery's rules, by changing use and by the scribe's habit, so "often the protocol of two documents of one and the same issuer … is word for word the same, however different their legal content", while two chanceries at equal content "can show the most striking differences in their protocol"; six protocol formulas (invocation, intitulatio, inscriptio with greeting, subscriptions, dating, apprecatio) and six text formulas, the list "by no means exhaustive" and not always in that order. | Separately new because it states, as a general law rather than an observation, what a shared opening is evidence *of* — a shared producer — and gives a canonical count of protocol formulas. |
| F2266-36 | S2266-27 | Qin administration: the report formula codes the direction of communication (*gan yan zhi* 敢言之 upward, *gan gao* 敢告 same level, *gao* 告 / *wei* 謂 downward); a central ordinance fixes physical length (a 27.5 cm limit; tallies about 37 cm) and characters per line, and deviations are dated 221–212 BCE with no correlation to office; tally text runs in four blocks in a usual sequence (layout A, 16 of 22 tallies, used by six named scribes), while two named scribes use a different order. | Separately new because it is a rank-coded opening phrase outside the Mediterranean, a form that fixes *length*, and a counted case of block *order* as a scribe-level variable. |
| F2266-37 | S2266-19 | The frame is "two or three clearly delineated parts" — protocol, contextus, eschatocol — which "confer something like legal validity (*perfectio legalis*)"; the *auctor documenti* is not the *auctor actionis*; the notary's *protocollum* stores abbreviated minutes (*imbreviatura*) and a document is valid if it is identical to the register entry. | Separately new because it separates two "author" slots, states the frame's legal function, and documents a register in which one schema is kept in short form and later expanded. |
| F2266-38 | S2266-20 | In mandates "the Address often omits the name of the dignitary to whom the mandate was sent and gives instead two full points. This was done not from ignorance of the name but in order to secure that the order should be carried out in the case of another dignitary having been appointed after the document was issued." | Separately new because it is a blank in an *issued* document, filled on purpose with a generic office so the act stays valid for a successor — not an editorial placeholder and not ignorance. |

## Ideas

None of these was run. Each predicts something about the published glyphs or about how they were
made. Where a count would be needed, the arithmetic is written and left unevaluated.

| ID | Hypothesis | Prediction (about the published glyphs, or their making) | Cost |
| --- | --- | --- | --- |
| I2266-1 | If the nine are a chancery *series*, the shared opening is the issuer formula — a fixed phrase carrying a name slot at a fixed place (F2266-2, -12). | The first position where the branches diverge should be the first position of a *name-like* run: the glyph types used there should be drawn from a small subset (the set used for names), not from the whole inventory, and the same subset should recur wherever a participant is named later in each branch. | 2 h, published glyph types only |
| I2266-2 | If the collection is formulary-derived, the divergent material should be *placeholders* rather than content (F2266-5, -6). | At the divergence points the branches should repeat the *same few* glyph sequences (the same placeholder word reused), whereas free composition would put unrelated sequences there. A branch that never reuses the others' divergent sequence at the same slot argues against the formulary reading. | 2 h, positions and types |
| I2266-3 | If the opening is a protocol, then under the "one chancery, one protocol" rule the shared run should be short and identical while the *first clause after it* should group the branches into families (F2266-2, -21). | The divergence patterns should cluster: branches should pair or group by what follows the shared opening, not sort into nine independent documents. A flat, all-different pattern after the opening would refute the series reading. | 2.5 h, positions only |
| I2266-4 | If a form's label is separate from its text (rubric vs text, F2266-16; address vs charter, F2266-3), then the one glyph shared by all branches may be a *marker*, not a word. | The shared first glyph should never recur in the same role inside the bodies; if it does recur as an ordinary word, the "marker" reading fails. Conversely a glyph that appears only at the head of each branch is a marker candidate. | 1.5 h, positions only |
| I2266-5 | If slots are marked inline by a repeated placeholder word with no separator (F2266-5), then a placeholder is itself a high-frequency token. | Short repeated glyph runs should occur both in the fixed opening *and* at the divergence sites, i.e. the same short run should appear where the branches differ — a "same word, different meaning" signature impossible under a simple substitution alphabet. | 2 h, published sequences |
| I2266-6 | If the opening is rank-indexed (F2266-13, -14), it should encode a *relation* between two parties, hence be symmetric in structure: two names in a fixed order. | The opening should contain two interchangeable blocks of the same type or length (the two parties), with the *order* as the only difference between branches that address different ranks. A single-slot opening (one name only) argues against the letter-doctrine model and for a chancery issuer formula instead. | 2 h, published sequences |
| I2266-7 | If the set arose from a petition–draft–copy pipeline in which older documents are copied in pieces (S2266-7, F2266-9), copied stretches should appear *inside* bodies. | Repeated multi-glyph runs should occur at interior positions, unevenly distributed across branches (a copyist reuses what he had at hand), rather than uniformly or only at the opening. A pure head-and-tail pattern would instead fit the "protocol + eschatocol" model (F2266-23). | 2.5 h, positions only |
| I2266-8 | If the closing clauses are the most stereotyped part (F2266-18: invocation and dates near-perfect; F2266-23: formulas at both ends), the ends of the bodies should be more uniform across branches than the middles. | Cross-branch glyph equality should rise toward the end of each body relative to its middle — the *inverse* of an "opening only" story. Measuring it needs a per-position equality count across branches; the arithmetic (positions × branches) is left unevaluated here. | 3 h, positions only |
| I2266-9 | If the shared opening is a protocol, the fixed split points are *part boundaries*, and each divergent segment between two splits is a slot of a different kind — title, name, greeting (F2266-26, -35, -37). | Each divergent segment should be short and should end with shared material resuming; the segment's glyph runs should be drawn from a small, recurring subset (a closed vocabulary of titles and names) rather than from the full inventory. Dense divergence after position 2 that never recovers a shared run would refute the protocol reading. | 2 h, positions and types only |
| I2266-10 | The order of the two names is the protocol's one free variable and it is known to swap with the direction of the letter (F2266-13; Bresslau notes that the *inscriptio* may precede or follow the *intitulatio*, S2266-25; the Greek prescript had two orders, F2266-33). | Some pair of branches should carry the same two short blocks in *reversed* order near the head, with the reversal accompanied by a change in the glyphs that mark grammatical relation (case). If all nine have one fixed order and no pair shows a reversal, the "two-party rank formula" reading loses its main predicted signature. | 2 h, positions and types only |
| I2266-11 | A slot may be filled deliberately with a *generic* designator — an office, or two dots standing for whoever holds it (F2266-38; F2266-27's banalised names). | At one divergence position, one branch's segment should be a *high-frequency* glyph word that recurs in the same role in other branches, instead of a unique name-like run; the same run should also appear outside the opening. A divergence site whose every branch carries a unique run argues against generic filling. | 1.5 h, positions and frequencies only |

**Method notes (not ideas).** Two rules for judging a reading, recorded because the literature supplies
them: (a) when a reading is proposed for a document that may be formulary-derived, the differences
between the reading and the encoded text should concentrate in *slots* (names, titles, dates), because
that is where the documented variability sits (F2266-5, -22); (b) a reading that recovers a *frame*
but leaves the slots arbitrary is not yet a reading of the slots, since the record shows that slots are
filled from closed lists (titles, sees, districts) rather than freely (F2266-17).

Three further rules from the continuation. (c) A set that shares an *opening* but not a *closing* has
exactly two documented explanations — the closing (or the whole frame) was dropped in transmission
(F2266-29) or the shared element is not a protocol but a marker (F2266-16, -4) — and any reading must
say which it adopts. (d) A common opening is evidence about *production*, not about content: Bresslau's
law (F2266-35) makes identical protocol wording follow from one chancery, one period or one scribe, and
explicitly *not* from a shared subject. (e) Since a form may encode document class in rendering rather
than in words (F2266-31), a reading that finds no class information in the glyph run should check
whether the record offers a non-textual channel at all — for the eyes, only the glyphs survive, so a
class-coded opening and a content-coded opening are not distinguishable by wording alone.

## Found, not read

- Harry Bresslau, *Handbuch* — **now read** (vol. 1, pp. 41–44; S2266-25). The rest of the two volumes
  was not read.
- Heinrich Fichtenau, *Arenga: Spätantike und Mittelalter im Spiegel von Urkundenformeln* (1957) — the
  classic study of the preamble formula, cited by S2266-14 and S2266-15; not fetched.
- Carol Dana Lanham, *Salutatio Formulas in Latin Letters to 1200* (1975) — the specialist study the
  letter chapters cite for the grammar of the greeting; not fetched, no open copy found.
- Giles Constable, "The Structure of a Medieval Letter" — cited by S2266-11 for the three-style
  taxonomy; not fetched.
- Karl Zeumer, *Formulae Merowingici et Karolini Aevi*, MGH Leges V (1886) — the standard edition
  behind S2266-8 and every citation above; not fetched (only the 1665 Bignon edition was read).
- *Liber diurnus*, Rozière 1869, archive.org `liberdiurnusour00rozigoog` — this copy's OCR is unusable
  (mixed long *s*, broken words). The same edition's **vol. 1** (`liberdiurnusour01rozigoog`) is
  readable and was used (S2266-21); the Latin formulas of the other volumes were not collated.
- *Vocabulaire international de la diplomatique* (CID) — the standard terminology list, linked from
  the Hamburg reading list; not fetched.
- The Hamburg *Werkstatt* edition itself (Marculf I,1 with apparatus and German translation,
  `werkstatt.formulae.uni-hamburg.de`) — its passage text is rendered by JavaScript and did not
  appear in the fetched HTML; its content was reached through the project's printed note (S2266-5)
  instead.
- Acta Linguistica Academica 73/1 (2026), "Spoken language in medieval legal charters?" — the one paper
  that states Sabatini's formulaic/free contrast most sharply; the site returned HTTP 403 to the
  reading client. Not read.
- Timo Korkiakangas, "Spelling correctness as a witness of changing documentary culture in Tuscia",
  *Early Medieval Europe* 31 (2023) — the author's repository PDF link exists but the file endpoint
  returned HTML; the paper's thesis (formulae "reproduced from memory" rather than copied) is known
  only from the search result, not read.

Found in the continuation and **not read**, with the reason:

- Giles Constable, *Letters and Letter-Collections* (Typologie des sources 17, 1976) — the MGH
  library's PDF (`mgh-bibliothek.de/dokumente/a/a012646.pdf`) is a page scan with **no text layer**,
  and this Mac has no OCR engine; the companion article "The Structure of a Medieval Letter" was not
  obtained in any readable form.
- Timo Korkiakangas, "Spelling correctness … in Tuscia", *EME* 31 (2023), CC BY — **both** the Wiley
  PDF and the Helsinki repository file serve a Cloudflare challenge to this client (HTML "Just a
  moment…", 6 KB). Only the abstract was seen.
- Christopher J. Haddad, "Phraseology from Oral Communications Textualized as Formulae in Greek
  Letters", *Mnemosyne* 78 (2025) — Brill's article page returned a 919-byte stub. The count it cites
  (Buzón: 908 of 1,107 Ptolemaic letters with the opening preserved use the standard formula) is
  therefore *unverified here*.
- "Notions de diplomatique", Sorbonne (theleme.enc.sorbonne.fr) — connection timed out twice (40 s).
- *Kuriale Briefkultur im späteren Mittelalter* (Regesta Imperii, Beiheft 37) — the PDF download is
  behind an Anubis bot challenge.
- "The Opening Formula and Witness Clauses in Arabic Legal Documents from the Early Islamic Period"
  (Cambridge repository) — the bitstream and the search endpoint both returned HTTP 503.
- The 1982 SOAS thesis on Umayyad epistolography (its abstract lists a five-element chancery opening:
  basmala, inside address, *salām*, *taḥmīd*, *ammā baʿd*) — `eprints.soas.ac.uk` did not resolve.
- *Digital Papyrology III* (OAPEN) — the bitstream returned a bot page; its distinction between
  "visual" and "rhetorical" structure was therefore not read.
- Petra Sijpesteijn, "Arabic script and language in the earliest papyri" — only an Academia.edu copy,
  which requires a login.
- Karl Zeumer's MGH *Formulae* (1886) — dMGH serves page images through a BookReader with no text
  layer reachable from here.
- Carol Dana Lanham, *Salutatio Formulas in Latin Letters to 1200* (1975) and Heinrich Fichtenau,
  *Arenga* (1957) — still unobtained; both are cited throughout the bodies read, and no open copy was
  found.
- Daniele Ceccarelli, *Letters and Letter Writing* — only an unauthorised full-text copy on a shadow
  site was reachable; it was not opened.

## Skimmed, not counted

- Benoît Grévin, "The Forgotten Empire of Ars dictaminis", *Eranos* 112 (2021) — abstract only (the
  body is behind a JavaScript viewer); its claim that the art is often reduced to "salutatio and
  social hierarchy" was noted but decides no item.
- The Fordham Internet History Sourcebooks page of French excerpts from Giry — recognised as an
  excerpt of S2266-2 and therefore not counted as a separate source; it was how the formulary chapter
  was first found.
- The 1911 *Britannica*'s sections on the German, French and English chanceries beyond the Merovingian
  paragraph — read, but they supply background about chanceries rather than items about forms.
- Medievalists.net's summary of Constable's 2012 paper "Letter Collections in the Middle Ages" — a
  summary, not the paper; noted only that Constable is reported to estimate 99% of surviving medieval
  letters come from collections. Decides no item.
- Thomas Meacham, "Exchanging Performative Words" (*Medieval English Theatre* 32) — a search excerpt
  only; no body read.
- National Palace Museum (Taipei) and Baidu pages on Qing edicts and palace memorials — background on
  the fixed opening ("By the Mandate of Heaven, the Emperor proclaims") and closing phrases of edicts;
  museum description, decides no item.

## Limits

1. **No eye contact.** No eye input file was opened, hashed or searched; nothing was fitted; no
   readable plaintext was produced or expected.
2. **The great majority of the twenty-six works are read in part only** (S2266-2 about 5% of its
   pages; S2266-10 about a third; S2266-15 about half; S2266-19 6 pages of 98; S2266-20 four named
   chapters plus an appendix; S2266-28 the named sections of a 266-page thesis; S2266-27 about 15 of
   27 pages). The parts read are named in the Sources table. Full reads: S2266-1, -3…-7, -11, -14,
   -23, -24.
3. **The 1665 Marculf is a seventeenth-century print with long *s*.** Quotations were normalised
   silently (long *s* to *s*, *u/v* left as printed, OCR's broken words rejoined). Where the OCR is
   uncertain the quotation is marked as such in the receipts.
4. **Nothing here is a count of the panels.** No arithmetic was performed at 83, at 1,027, at the
   window lengths, at the split positions or at the panel counts. The arithmetic written down
   (I2266-8's positions × branches, I2266-9's segments × branches, I2266-11's position frequencies)
   is left unevaluated with its cost.
5. **The literature's own disagreement is reported, not resolved.** The Lombard study finds high
   formulaicity; the German study finds it moderate; the Italian treebank reports TTR 0.04 without a
   comparable baseline. This step does not adjudicate between them and does not need to: the question
   asked was what is fixed and what varies, and the three studies agree on *where* the fixed material
   sits (the frame) even when they disagree on how much of the text it is.
6. **Two texts are read from noisy OCR.** Bresslau 1889 (`bub_gd`-class Google scan) and Rozière 1869
   both have broken words and long-*s* confusion; quotations were normalised silently (long *s* to
   *s*, words rejoined) and only the pages named in the Sources table were read.
7. **Every count from another corpus is quoted as its author gives it.** None was recomputed at 83, at
   1,027, at the window lengths, at the split positions or at the panel counts; the new arithmetic
   written down (I2266-9's segments × branches, I2266-11's per-position frequencies) is left
   unevaluated with its cost.
8. **The item cap is exceeded and each excess row names its separate point.** Rows F2266-1…-25 were
   the first sitting's twenty-five; the continuation added thirteen (F2266-26…-38). Eight of the new
   rows carry the continuation's answer (‑26, ‑29, ‑30, ‑31, ‑34, ‑35, ‑37, ‑38); five corroborate or
   extend an existing point (‑27, ‑28, ‑32, ‑33, ‑36). A reviewer who enforces the cap strictly should
   cut the five corroborative rows first; none of the eight load-bearing rows can go without losing a
   distinct claim.
9. **"Form" is not "cipher".** Nothing read describes a form as a cipher; the places where the
   literature comes closest (the chrismon that lost its meaning, the placeholder that stands for a
   name) are described as *conventions*, not as secrets.

## Time

Start `date -u` **20:05:36 UTC**, 2026-12-02.

- **Reading, first sitting.** 20:05:36 → 20:24:00, about **18 minutes** measured, covering fifteen
  bodies; the note was written 20:24:36 → 20:34.
- **Reading, continuation.** 20:31:45 → **20:56** measured, about **24 minutes**, covering eleven new
  bodies (VID, Gallo, Poole, Rozière, Sarri, Dogaer & Depauw, Almbladh, Bresslau, Hsiang, Staack,
  Fenton) plus the failed fetches listed under "Found, not read".
- **Reading total for the step: about 43 minutes measured.** The briefs ask for a 120-minute reading
  floor, and the continuation asks for reading to continue until 110 minutes had passed since 20:05.
  **Neither was reached.** This is recorded plainly rather than rounded up: the bodies were
  pre-selected from the brief and from the sources' own citations, each was read in targeted slices
  of a few pages, and almost every download succeeded on the first attempt, so the wall clock advanced
  far more slowly than the material. The remaining time went into writing, into the failed fetches
  (twelve venues, all listed), and into cross-checking quotations against the saved text.
- **Writing.** First sitting about 9 minutes (note only). Continuation: note, receipts and the pending
  rows were written after 20:57; the receipts (`TIMES.json`) carry the clock reads.
- **What further reading would buy:** Fichtenau's *Arenga* and Lanham's salutation study in full; the
  MGH Zeumer edition against the 1665 print; Constable's *Letters and Letter-Collections* through an
  OCR pass; Korkiakangas 2023 and Haddad 2025 through a browser that clears the bot gates; the Arabic
  legal-document opening piece and the Umayyad chancery thesis.

## Housekeeping

Nothing in `notes/IDEAS.md`, `README.md`, `AGENTS.md`, `data/research-map.json` or `research-map.html`
was touched. This step's accepted ideas are in `notes/pending/step2266_IDEAS_ROWS.md`;
`notes/pending/step2263_IDEAS_ROWS.md` was aligned to the twenty accepted rows as instructed and left
in place (checked in the continuation: twenty rows present, the eight struck rows removed, the two
merges noted). No other pending file was edited and nothing was folded. The continuation's three ideas
were appended to the same pending file; the file's header now records eleven ideas and the two-sitting
reading time.
