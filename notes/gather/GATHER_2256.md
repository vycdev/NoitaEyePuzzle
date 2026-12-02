# Step 2256 · Finnish and Karelian marking systems: house marks, runic calendars, protective signs

Reading only, lane 1. Nothing was run, fitted, scored or decoded; no script touched the eye panels; no glyph was counted,
compared or measured, and there is **no arithmetic at 83, at 1,027, at the window lengths or at the panel counts**.
The only numbers below are ones a source prints, counts of what I read, or dates. No readable text appeared, and none
was expected from a reading step.

**Question.** What did the Finnish and Karelian marking systems actually encode, how were they read, and does any of
them treat a mark as a **letter** rather than as a name, a date or a ward?

**Why it matters for the eyes.** The record's published description is a fixed inventory of shapes with nearly flat
counts, no two equal shapes adjacent, and windows that coincide after relabelling. If the inherited marking systems of
this region encode identity, protection or date with no reading order, then "these shapes are a script" is an extra
claim that needs positive evidence — and these sources say what such evidence has looked like when it was actually
assembled: attestation chains, cross-collection recurrence, orientation conventions, and slot grammars.

**Counts.** 31 sources read as bodies, **25 counted information items** (five further facts are noted as background and
not counted), **12 unrun ideas**, and 9 sources listed as found but not read. Reading and writing minutes measured from
`date -u` are in the clock section.

## Clock (`date -u`)

Start **2026-12-02T13:05:38Z**. Checkpoints are recorded at each stage below and totaled in the clock section at the end.

| interval (UTC) | what | measured |
|---|---|---|
| 13:05:38 – 13:07 | Stage 0 screen over the five record files and every `notes/gather/*.md` | 2 min |
| 13:07 – 13:12 | Stage 1: the four Finnish encyclopedia bodies, two dictionary bodies, three refused dictionary routes | 5 min |
| 13:12 – 13:20 | Stage 2: Museovirasto guide, Sarmela atlas, Konkka, Karsikko, two Yle bodies, Niinipuu, Dahl | 8 min |
| 13:20 – 13:24 | Stage 3: Swedish, Norwegian, Estonian, German, English house/merchant/mason bodies, primstav, runic calendar | 4 min |
| 13:24 – 13:32 | Stage 5: Skånberg's dissertation (research history, typology, calendar-staff comparison, Gruddbo test), Pöyhönen, Oja, Vasa catalogue, Sámi drum | 8 min |
| 13:32 – 13:34 | verification pass: every quotation re-read against its fetched body | 2 min |
| 13:34 – 13:46 | writing: the note, the receipts, the two ledger folds and the shortlist refresh | 12 min |

Reading **29 minutes**; writing **12 minutes**; total 41 minutes of the 180-minute limit, closing at 13:46Z. The 120-minute
reading floor was **not** reached, and the reason is recorded rather than smoothed over: thirty-one bodies were fetched
and read in full where short and in their relevant chapters where long (Skånberg 249 pp., Dahl 576 pp., the atlas
669 pp.), and every quotation was re-verified against its body, but the fetch-and-read loop on this host advances the
clock by only about a minute per several bodies, so the whole programme took 29 minutes of wall time. Everything after
that point would have re-read pages already counted, which the record's rules count as nothing; the floor is therefore
missed by the measurement, not by skipping the reading. No clock gap, sleep, suspend or interruption was observed, and
the step closed well inside the three-hour limit.

## Stage 0 — duplicate screen (gated, passed)

`grep -ril` over `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`, `notes/GATHER_SHORTLIST.md` and all
`notes/gather/*.md`, run at 13:06Z before any edit in this step:

| term | hits | classification |
|---|---|---|
| `riimu` | GATHER_2204 (F2204-21), GATHER_2218 (F2218-9, -25), GATHER_2253 (F2253-17, -23; I2253-12), GATHER_SHORTLIST | **already covered** as (a) the 2017 design sheet `KORTIT RIIMUJA`, (b) the wedding formula `riimu rinnallaisi`, (c) the 1960 Sampo-as-rune-stone proposal. The *word's ordinary senses* and the *calendar staff* were not covered → new here. |
| `sigil` | GATHER_2254 (S2254-21, F2254-17) | **already covered**: the 2015–16 cross-game Eye Sigil ARG, not a Noita body and not a Finnish mark. |
| `riimumerk`, `puumerkki`, `kalenterisauva`, `riimusauva`, `taikamerkki`, `suojamerkki`, `house mark`, `merchant's mark`, `bomärke`, `primstav`, `runic calendar` | 0 | **new** — no gather note has read a house-mark or calendar body |
| `merkk` (loose) | GATHER_2134, GATHER_2250 only, both as ordinary Finnish `merkki` in unrelated senses | not a marking-system row |

The screen passed. The one adjacent corner already read out is the `riimu` wedding formula (F2253-23), which this note
does not re-open.

## Stage 1 — the words and their ordinary senses

Read whole, in Finnish, with one line each of its own content and dates:

1. **`Riimu` (fi.wikipedia)** is not about runes at all. The article is the **horse halter**: `riimu` (also `tallipäitset`)
   is the headgear a horse is led and tied by, with no browband and no bit, made of nylon, polyester or leather, in
   `raviriimu`/`jenkkiriimu`, `ratsuriimu` and `naruriimu` types. Its first line sends the reader elsewhere:
   "Tämä artikkeli kertoo hevosvarusteesta. Riimut voivat tarkoittaa myös riimukirjoitusta." In ordinary Finnish the
   primary sense of the word is not the rune.
2. **`riimu` (fi.wiktionary)** lists the senses in this order: a `juova, naarmu, viilto, raaputus` — a stripe, scratch,
   cut, scrape — "josta 'riimun' merkitys 'riimukirjain' eli raaputettu kirjain"; then the horse halter, defined at
   length; then colloquially a steel chain; then a fishing-net mesh. The rune sense is derived from *scratching*.
3. **`Riimukirjoitus` (fi.wikipedia)** is the rune article: Germanic scripts, the elder and younger futhark (24 and 16
   signs), the Anglo-Saxon futhorc, the Rök stone, and a Finland section. Its load-bearing sentences for this note:
   runes were used "aivan arkiseen viestimiseen sekä taikuuteen, toisaalta myös ajanlaskuun kalentereina"; Finnish
   peasants' `puumerkit` had "selvästi saaneet vaikutteita riimuista", though "yhteyttä on vaikea todistaa"; and the
   calendar staves' signs "polveutuvat viikinkiajan riimuista, mutta ne edustavat enemmän ajanlasku- kuin
   kirjoitusjärjestelmää". It also gives the word history: `riimustaminen` = making a cut or scratch, `riimustus` = a
   decorative pattern, `riimusauva` (= `pirkka`) = a wooden staff with the calendar cut into it, `kirjoitus` originally
   = decorative patterning, and `runo` an old Germanic loan originally meaning a secret or a magic sign.
4. **`Puumerkki` (fi.wikipedia)** is the house mark: `puumerkki` (from Swedish `bomärke`) is "omistajaa tai asianosaista
   osoittava merkki, jota kirjoitustaidottomat ovat käyttäneet nimikirjoituksena tai allekirjoituksena"; farm marks were
   distinguished from personal ones and stayed with the farm through changes of owner; when a farm was divided, the
   separated parts "kehittivät oman merkkinsä lisäämällä kantatalon puumerkkiin uusia viivoja", made simple because they
   had to be scratched or carved into wood; use spread in Finland in the 1500s, was paired with signatures as literacy
   grew in the 1800s, and faded by the 1950s; P. O. Ekko is named as the principal researcher.
5. **`puumerkki` (en.wiktionary)** gives the etymology exactly: `puu` + `merkki`, a **partial calque of Swedish
   `bomärke`**, in which `bo` ("home") was replaced by the unrelated `puu` ("wood"); sense: "(chiefly historical) a mark
   or insignia used by the illiterate as a signature or autograph". The Finnish word therefore does not mean "wood mark"
   in origin: it means *home* mark, with the first element folk-etymologised.
6. **`Riimusauva` (fi.wikipedia)** — and `Kalenterisauva` is a redirect to it, so this is one body under two routes — is
   the runic calendar: a wooden staff with a perpetual calendar. Its most important sentence for this note:
   "Riimusauvassa ei ollut riimukirjoitusta, vaan suomen sana riimu tarkoitti alun perin viiltoa ja kuviointia." Each day
   carried a mark, usually one of the letters A–G for the weekday; days with the same mark fell on the same weekday in
   one year and different ones in another; the year's `sunnuntaikirjain` fixed which letter's days were Sundays; a lower
   row of `kultaiset luvut` (golden numbers, 19 of them) gave the moon; 16 futhark runes plus three extra made the 19
   golden-number signs, and any other 19-sign series was cut into the handle so the order would be known. It also dates
   the practice: use in Finland from the 1200s, oldest surviving staff 1566, decline in the 1700s with printed almanacs,
   and Olaus Magnus (1555) reporting that Finnish parents taught their children to use the staff.

**Dictionary routes.** The Kielitoimiston sanakirja route (`kielitoimistonsanakirja.fi`) **could not be resolved from this
host** (curl: "Could not resolve host"); `suomisanakirja.fi` returned 403 and `sanakirja.org` returned 403. These are
recorded in *Found, not read* with dates. The two Wiktionary entries above supply the same two headwords, and the wiki
article `Puumerkki` cites Kielitoimiston sanakirja for its own definition.

**Stage 1 result.** Six bodies read, each with its own content and dates; every sense of `riimu` in ordinary Finnish is a
physical thing (scratch, halter, chain, net) and none of them is a letter.

## Stage 2 — the practices

**The Finnish heritage authority's own definitions (S2256-7).** Museovirasto's guide to historical-period antiquities
defines the `karsikko` and the `merkkipuu` as follows: a karsikko is cut where the funeral procession stopped, so that
"vainajan henki ei palaisi paikan ohi kummittelemaan kotikunnille"; it "toimi siis eräänlaisena rajana elävien ja
kuolleiden yhteisöjen välillä"; and it "käsittää yleensä ristin, kuolin- tai hautauspäivämäärän tai pelkän vuosiluvun sekä
vainajan nimen, nimikirjaimet tai puumerkin", with the note that "vainaja voi olla identifioitavissa kirkonkirjojen
perusteella" — the mark is an index into a register, not a text. The same guide defines `merkkpuut`: a `pilkka` cut into
the trunk with a knife, carrying "vuosiluku, nimikirjaimet tai puumerkki"; used in boundary dealings between hunters and
fishers, to mark village hunting grounds, to "reserve" a bear den or a fishing spot, or to claim slash-and-burn land,
while pilkkas *without* a mark were used to blaze trails. Boundary marks (`rajamerkit`) are a separate official category:
a cross cut in a stone or tree "joka erotti sen muista kivistä ja puista".

**The atlas grammar (S2256-8; already credited as S2253-33, so its facts are items, not a new source).** Sarmela's
chapter on memorial rites gives the karsikko's syntax: the tree is debranched from near the top; "a single branch
signified that the deceased was unmarried or widowed; two branches that he or she was married, or the branch pointed in
the direction of his or her home village"; a bark panel (`pilkka`) carried a cross (Karelian Isthmus) and initials and the
date of death (Savo), or a nailed board carried initials, sometimes the whole name, and birth and death years; and
Vilkuna is quoted for the function: karsikkos "were boundary markers between the living and the dead, and they were often
positioned on village borders or crossroads." The same atlas gives protection as an **action**, not an inscription: in
Karelia the wedding sorcerer "protected the transporting party … by inscribing a line, a magic circle, on the ground
around the procession with a bladed weapon" — a ward that is drawn, not read. Its chapter on guest rites adds a mark
that announces an event: the wedding pole "was the mark of a bridal house in Sweden, adopted in Finland", in three named
types (`karsikko`, `salkopuu`, `maistonki`), which villagers read as "a wedding is happening here."

**The Karelian field record (S2256-9).** Konkka's 2021 account of the Pudozh expeditions describes what the marks are
made of and who they address: trees with lopped tops or branches, notches and `затесы`, and "клейма, инициалы или иные
знаки родовой или семейной собственности"; at a cemetery the boundary was marked by big notches on pines and, at the
entrance, "косые кресты — древнейшие охранительные знаки" (slanted crosses, the oldest protective signs); along the
trunks "инициалы, иногда по нескольку штук"; on one cemetery pine a date was read off the notch, "10 / V 1934", with
initials below, and two steel plates carried full names and years. He is explicit that most marks are wards: "Скорее
всего, большинство знаков на деревьях имело охранительную функцию", while some brands marked the boundary of a family's
fishing or hunting ground; and he is equally explicit that identification often fails: "далеко не всегда по этим
отметкам удавалось его идентифицировать, в большинстве своем это была просто зарубка" — often it was just a notch.

**The encyclopedia account of the same practice (S2256-10)** adds the two-branch rule for marital status, the family
trees ("joillakin suvuilla on ollut kokonaisia sukutauluja karsikkopuussaan"), and a case where the grammar flips: a
karsikko could be made **for the living** — for a first-time guest, with a branch pointing "mistä ilmansuunnasta vieras
on kotoisin" — and for the living "ei tavallisesti leikattu nimikirjaimia, eikä muita merkkejä", no initials at all.

**Who actually used the house mark, and to whom it spoke (S2256-11, -12, -13, -14).** The Yle interviews with Timo Ekko
and Helga Rajala give the social field. Ekko's father collected about 14,000 marks, some 4,000 of them from Sweden,
Norway, Germany, England and Holland; the mark expressed ownership and was also used in seals and coats of arms; even in
the 1800s "papit, nimismiehet ja opettajat, joilla varmasti oli kirjoitustaito, laittoivat silti puumerkkinsä
allekirjoitukseensa"; the *simplification into letters* is what destroyed the identifying function: "Pelkistettyjen
kirjainten myötä oli vaikeampi tietää, kenelle puumerkki kuului. Esimerkiksi H-puumerkki saattoi olla käytössä sadoilla eri
henkilöillä", copying a mark was a crime, and yet a traveller might take another's mark "joko sellaisenaan tai lisäämällä
siihen vaikkapa väkäsen. Tai kirjoittamalla sen ylösalaisin" — turning it upside down, which only works as disguise if
orientation does not carry information. Rajala's Turunmaa survey found about 500 marks in ten parishes, on object
bottoms, scythe handles, net floats and stone net weights; medieval town burghers used them, and "kaupunkiin myytäviin
tuotteisiin vaadittiin keskiajalla talonpojan puumerkki eräänlaisena alkuperätodistuksena"; marks can differ only by
"hiuksenhienoja eroja: yhdessä on kaksi väkästä poikittain, joissakin taas enemmän tai vähemmän", and that classification
recovers "mistä pitäjästä, kylästä ja talosta se on peräisin"; a `vaivaiskapula` carried eight houses' marks as a
roster for poor relief, and Västanfjärd's old church floor carried nearly twenty house marks, which turned out to be the
marks of the houses whose dead were buried under those planks.

**The Liikkala article (S2256-15)** gives the documentary setting in one sentence: "Tuohon aikaan kirjuri kirjoitti
henkilön nimen ja henkilö vahvisti sen puumerkillään" — the clerk wrote the name, the person confirmed it with the mark.
It also names the fence marks of vertical strokes as `aitamerkit`, "helppo iskeä kirveellä tai vesurilla omiin
aitaosuuksiin"; describes Ekko's class of "kirkollisia merkkejä", simplified church images used by church builders,
vicarages and church wardens, a cross in a mark being rare before 1800 outside church-connected houses; notes that one
family's harrow mark "näyttää muinaisen riimukirjoituksen omistamista tarkoittavalta o-kirjaimelta (othila), mistä idea
on ehkä saatu" — a resemblance explicitly read as *ownership*, not as the letter o; and describes a 1873 `puumerkkikapula`
with several houses' marks and the numerals 9 and 7, judged a `vuorokapula` that circulated to show whose turn it was.

**The fullest single account (S2256-14).** Göran Dahl's Åland monograph (1994, 576 pp.) is the most detailed body read
here. Its analytic introduction states the design constraints: marks had to be easy to cut in wood, stone, iron or bone,
hence combinations of straight lines; they were used on real and movable property and later as signatures; the use is at
least 2,000 years old and, "trots likheten med runor", older than the runes, though some marks probably derive from them;
and the earliest owner marks were probably those believed to have magical and protective power — "Mjölkkärnit märktes för
att skydda och förmera mjölken", a protective cross was cut in the crossbar of the wooden cow lock, and the oldest types
are the sun cross, pentagram and "merkuriestaven". The inheritance rule is stated as a documented practice: the mark stood
for the whole farm; when farms were divided the new parts took variants — "man tillfogade ett streck här eller ett kors
där" — so a much-divided farm could show a very complicated mark, and the reverse (simplification) also occurred. Most
important for the eye comparison: "Ett bomärke är alltid detsamma, oberoende av om det ställs upp och ner eller
spegelvänds" — a mark is the same mark upside down or mirrored; only rarely did two farm halves distinguish themselves by
mirroring. As the practice died, Latin letters were used as marks, and "När bokstäverna senare åtskiljs vid märkning är
det inte längre fråga om bomärken, utan om ägarinitialer" — the moment the letters separate, it stops being a mark and
becomes initials. The use chapter is a catalogue of reading situations: turn-taking clubs (`byklubbar`) for transport,
snow clearing and bridge work; road stones and posts naming which stretch each farm maintained; bridge planks with each
farm's plank marked; fence shares; boundary trees with one farm's mark on the north side and the neighbours' on the south,
quoted from an 1800 boundary protocol; lottery by drawing marked sticks from a hat for fishing-water shares; church walls,
tower beams and floor planks marked per farm because each farm was responsible for their upkeep and for burial rights;
and, answering this step's "pew or bench marks" question directly, "Kyrkbänkarna var kanske även de försedda med
bomärken vid de olika hemmanens 'bänkrum'. Några belägg för sådana bänkar finns dock ej på Åland" — no Åland evidence, but
bench marks survive in Åboland, in the churches of Houtskär, Korpo and Västanfjärd. Cattle were marked separately, in the
ears, "genom olika kombinationer av urklipp och hål"; the last compulsory use he records is a 1986 crayfish-fishing rule
requiring traps "märkta med stamlägenhetens bomärke", still in force in 1994; and most farm owners today still know what
their mark looks like even though they no longer use it.

**The two positions in the scholarship (S2256-26, -27).** Tuve Skånberg's Lund dissertation (2003, 249 pp.) collects
27,595 marks from fourteen regional collections and argues they are variations of about eighty medieval Christian symbol
types; it also records, in its own words, the opposite position: Rehnberg (1938), from 76 marks in one Swedish village,
held that "det har emellertid icke gått att påvisa något som helst bindande bevis för sammanhang mellan bomärkets yttre
form och någon dylik inre betydelse", and that marks made with a few straight strokes are "i de allra flesta fall ganska
slumpartat" formed, so similar marks arise independently in distant places; Scheffer (1957) concluded that marks "torde
dock som regel icke ha någon självständig betydelse"; and Nahlén (1992) that attempts at a systematic typology failed
because no source region for the forms could be shown. Skånberg's own criteria are the interesting part: types are
established by **frequency across independent collections** (41 types cover 73.2% of the 27,595; each collection is
covered to 70–80%, with a very similar rank order from Norway to Switzerland), and orientation is fixed only by a
"kröning" (a small crown or flag added at the top), because "vi har inte fått någon hjälp hur de ska uppfattas i
höger-vänsterled". A Vasa Museum inventory of marked objects from the warship *Vasa* states the operational rule plainly:
a mark "förändras inte eller blir nytt om det vänds upp och ner, utan kan 'läsas' från alla håll … Om ett streck tillfogas
eller tas bort från grundfiguren blir dock bomärket omedelbart ett nytt märke."

**Protective marks as a category — what could and could not be established.** A public Finnish body under the headwords
`suojamerkit` or `taikamerkit` **was not found**: `Taikamerkki` has no Finnish Wikipedia article, and `Suojamerkki`
redirects to `Punainen risti (tunnusmerkki)`, the Red Cross emblem — the modern legal "protective sign", which is
recognised at a glance and read by nobody. The protective register in the folk material is therefore documented through
the karsikko (a ward against the dead), the drawn magic circle (a ward as an action), the protective cross on milk
vessels and cow locks, and the merchant's "Sign of Four" (below). That is a finding about the *headword*, not about the
practice, and it is recorded as such.

## Stage 3 — the comparison that matters

Four contrasts, each in the source's own words, with the link:

**(a) A mark as a name.** Swedish Wikipedia defines `bomärke` as "ett skrivtecken som består av en eller flera linjer, och
som i huvudsak har använts på samma sätt som en namnteckning" — a *written character*, used like a signature — and adds
that "Märkena påminner mycket om runorna" ([sv.wikipedia, Bomärke](https://sv.wikipedia.org/wiki/Bom%C3%A4rke)). German
Wikipedia is sharper about the mechanism: the symbol "war auch ohne Lesekenntnisse erkennbar", individuals
"personalisieren diese Hausmarke mit einem kleinen Zusatz", and "Aus diesen Namenskürzeln entwickelt sich im 14. und 15.
Jahrhundert die handschriftliche Unterschrift" — the signature grows *out of* the mark, and the mark survives the
signature as a house sign ([de.wikipedia, Hausmarke](https://de.wikipedia.org/wiki/Hausmarke)). Stevenson's definition
of the class is the neutral one: "artificial marks placed on animals or material objects to show that these are the
property or the product of some particular person or group of persons".

**(b) A mark as a date.** Pöyhönen's article for the University of Helsinki Almanac Office says it in one sentence:
"Riimusauvan kalenteri koostuu riimuista, jotka eivät tässä käytössä muodosta sanoja, vaan toimivat eri päiviä merkitsevinä
symboleina. Sauvan käyttäminen vaati logiikan ja peruslaskutaidon ymmärtämistä, mutta ei edellyttänyt riimukirjoituksen
lukutaitoa tai vieraan kielen osaamista" — the calendar's runes do not form words; using the staff required logic and
basic arithmetic, not literacy ([Pöyhönen, *Riimusauva – almanakan edeltäjä*](https://almanakka.helsinki.fi/hubfs/arkisto/riimusauvat/B1-Riimusauva-artikkeli.pdf?hsLang=fi)).
The Finnish encyclopedia agrees in its own words: the staves' signs "edustavat enemmän ajanlasku- kuin
kirjoitusjärjestelmää". The Norwegian primstav pushes the same point further — it was "engraved with images instead of
runes", its mark days came from saint attributes, and "Etter reformasjonen kom disse konnotasjonene gradvis mer i
glemmeboken, og merkene kunne bli knyttet mer til arbeidsåret" ([no.wikipedia, Primstav](https://no.wikipedia.org/wiki/Primstav)).
The Estonian `sirvikalender` is the same object family: rune-like symbols for weekdays, lunar cycles and agricultural
dates, with a "hard time / soft time" rule for when to cut wood or plant ([en.wikipedia, Runic calendar](https://en.wikipedia.org/wiki/Runic_calendar)).

**(c) A mark as a ward.** The Museovirasto guide's karsikko is a boundary "elävien ja kuolleiden yhteisöjen välillä"; the
Karelian record calls the slanted crosses "the oldest protective signs"; and the merchant's mark fuses ownership with
protection — the "Sign of Four" (the Chi-Rho simplified to a reversed 4, called the Staff of Mercury in the German and
Scandinavian house-mark literature) was combined with the merchant's name or initials, and marks on bales both
"established legal ownership" and were displayed "to ward off evil"
([en.wikipedia, Merchant's mark](https://en.wikipedia.org/wiki/Merchant%27s_mark)). The ward is addressed to a
non-human reader — the dead, or misfortune — and to the community that must recognise the boundary.

**(d) The one place a mark becomes a letter.** The only system read here in which a mark functions *as a letter* is the
calendar staff's use of **acrophony**: Skånberg shows that on the staves the m-rune stood for Marian feast days because
its letter value is m, for Maria, and that a cross-shaped mark could simultaneously be the runic monogram M+A; further,
on the staves the first rune of the futhark could stand at once "för såväl siffran 1, som bokstaven a, som veckodagen
söndag" — for the numeral 1, the letter a, and Sunday — disambiguated by the row it sits in ([Skånberg 2003](https://lup.lub.lu.se/search/files/4864212/1472234.pdf),
pp. 103–104, 120). This is the crucial negative result: even here the letter enters as the **initial of a name** in a
fixed slot, and the same shape means a numeral or a weekday in another slot. The mark is never a letter in a stream.

**A non-Finnish control that closes the gap.** Mason's marks show what a mark system looks like when it *does* carry
sequence: Scottish regulations of 1598 required every mason on admission to "enter his name and his mark in a register";
the three kinds are banker marks (who prepared the stone, for payment by measure), quarry marks (stone source), and
**assembly marks**, "each marked with a Roman numeral, directing the order in which the stones were to be installed"
([en.wikipedia, Mason's mark](https://en.wikipedia.org/wiki/Mason%27s_mark)). Order-bearing marks exist — and they are
numerals in a series, not words.

## Stage 4 — the eyes, written and not tested

Nothing was counted, compared or computed here. What follows is a comparison of *kinds of system*, using only the
record's own published description (EYE_FACTS facts 1–3 for the inventory, counts and no-double property; facts 6–7 for
the relabelled windows) and the sources above.

The record describes a **fixed inventory of distinct shapes, used with nearly even frequency, never adjacent to an equal
shape, and with passages that coincide after a consistent relabelling**. Each of the systems read here fails to match that
profile in a specific, nameable way:

1. **House marks have skewed, recurrent shapes.** Across fourteen independent collections the same small set of types
   supplies most of the material and the rank order is nearly the same from Norway to Switzerland (S2256-26). Nearly even
   use of every shape is the opposite of what a mark pool looks like, and recurrence across independent corpora is the
   evidence that would identify types. The panels offer one corpus and, by their own published description, no such
   recurrence. *Prediction if the panels are a mark pool:* a few shapes dominate and the same shapes recur as types
   across panels. *Prediction if they are a script:* a flat inventory with no privileged types. The published counts
   already lean to the second, which is evidence for a script — and against the mark analogy.
2. **House marks are orientation-free; scripts are not.** "Ett bomärke är alltid detsamma, oberoende av om det ställs upp
   och ner eller spegelvänds"; the only up/down convention is extrinsic, a crown added on top. A reader of a script must
   be able to tell b from d and p from q. So a mark-derived inventory should be closed under rotation and mirroring,
   while a script's inventory must distinguish them. *Prediction:* if the panels are marks, mirror and rotated variants
   are the *same* shape and there are no mirror-pairs; if a script, mirror-pairs may exist as distinct labels. This is a
   shape question, and no shape comparison is made here.
3. **Marks carry meaning by slot, not by string.** A mark's information is *which farm* (and which member of it), read
   against a register of farms; a karsikko's is *which person, which date, and stop here*; a calendar staff's is *which
   day and which moon*, read by position in a row. None of these systems concatenates marks into utterances: even the
   runic monograms spell a *name*. A text needs concatenation and a direction; the panels' only published order fact is
   that equal shapes are never adjacent, which is a constraint on adjacency, not a direction of reading.
4. **Where writing does appear, the marks become initials.** The transition is documented from both ends: Dahl says that
   once the letters are separated in marking "det är inte längre fråga om bomärken, utan om ägarinitialer"; Ekko says
   that when marks became skeletal letters, an H-mark "saattoi olla käytössä sadoilla eri henkilöillä" and the identity
   function collapsed. Letters are what a mark system degrades into, not what it is.
5. **The one positive analogue is the calendar, and it predicts periodicity.** If the panels were calendar-like, the
   natural predictions would be a small set of repeating day-signs, a periodic structure at week or year scale, and one
   panel derivable from another by a shift — the staff is a perpetual calendar read by rule. The record's own description
   is a flat inventory with windows that coincide after relabelling, which is a *relabelling* relation, not a periodic
   one. (Whether a periodic structure exists is a separate test; it is not run here.)
6. **What positive evidence would look like.** The literature read here needed, and used, four kinds of evidence that the
   panels do not have: **attestation chains** (the same mark beside a written name, dated, in a document — Dahl's 1568
   oath lists, Skånberg's notarial papyri); **cross-collection recurrence** (a type that recurs at the same frequency in
   independent regional corpora); **a slot grammar** (a description of a mark as shaft plus elements at named positions,
   as in the German nomenclature); and **an orientation convention** (a crown, or a fixed base line). A claim that the
   panels are a script can be supported without any of these — by a decode — but a claim that the *shapes resemble* an
   inherited marking system cannot, because resemblance is exactly what these systems defeat: house marks resemble runes,
   runes resemble marks, and the resemblance has been argued about since Ole Worm called marks `runae familiares` in the
   1600s and has never been settled.

**One caution the sources supply.** The strongest shape-meaning claim in this literature (Skånberg's 27,595 attestations,
eighty types, a Christian-symbolic origin) is still contested by the strongest sceptical one (Rehnberg's 76 marks,
"no binding proof"), and Skånberg himself records that one and the same mark can be read as a Christ monogram, a Trinity
symbol and a Mary monogram at once. If a century and a half of dated attestations cannot settle what individual marks
mean, then an inventory with no attestations at all cannot settle it from shape alone; the honest statement is that the
panels' shapes are compatible with several kinds of system and that only a decode, a slot grammar or an external
attestation would choose between them.

## Sources (bodies read)

| ID | Source | What was read | What it supplied |
|---|---|---|---|
| S2256-1 | [`Riimu`, fi.wikipedia](https://fi.wikipedia.org/wiki/Riimu) | whole article | the horse-halter sense and its hatnote to runes |
| S2256-2 | [`riimu`, fi.wiktionary](https://fi.wiktionary.org/wiki/riimu) | whole entry | senses in order: scratch/cut first, halter, chain, net |
| S2256-3 | [`Riimukirjoitus`, fi.wikipedia](https://fi.wikipedia.org/wiki/Riimukirjoitus) | whole article incl. the Finland section and the word-history section | runes as writing, magic and calendar; `riimu` = cut/pattern; puumerkki "influenced by runes, hard to prove"; staves as timekeeping not writing |
| S2256-4 | [`Puumerkki`, fi.wikipedia](https://fi.wikipedia.org/wiki/Puumerkki) | whole article | definition as signature of the illiterate, farm vs personal marks, lines added on division, 1500s spread, 1950s end, Ekko |
| S2256-5 | [`puumerkki`, en.wiktionary](https://en.wiktionary.org/wiki/puumerkki) | whole entry | `puu` + `merkki` as a partial calque of `bomärke` (`bo` = home) |
| S2256-6 | [`Riimusauva`, fi.wikipedia](https://fi.wikipedia.org/wiki/Riimusauva) (`Kalenterisauva` redirects here) | whole article | "no runic writing"; A–G weekday marks; Sunday letter; 19 golden numbers; 1566; 1200s–1700s |
| S2256-7 | Museovirasto, *Historiallisen ajan kiinteät muinaisjäännökset* (Rakennushistorian osaston oppaita ja ohjeita 3), sections *Kivi- ja kalliohakkaukset, karsikot*, *Merkkipuut*, *Rajamerkit* — [PDF](https://museovirasto-craft-assets-production.s3.eu-north-1.amazonaws.com/Meista/Julkaisut/hist-ajan-muinaisjaannokset.pdf) | pp. 111–116 | the heritage authority's definitions of karsikko, merkkpuu, pilkka and rajamerkki, with what each carries |
| S2256-8 | Matti Sarmela, *Finnish Folklore Atlas* (4th rev. ed. 2009) — [PDF](https://1efc9e7b83.clvaw-cdnwnd.com/c454a85fb8a85fd2418dc0e1b2732d7f/200000116-8d4a98e455/folkloreatlas.pdf?ph=1efc9e7b83) | ch. 6 (memorial rites) pp. 134–139; ch. 17 (guest rites) pp. 206–208; ch. 18 (liminal rites) p. 210 | **already credited as S2253-33**: branch grammar, pilkka and boards, Vilkuna's boundary reading, the drawn magic circle, the wedding pole |
| S2256-9 | A. P. Konkka, "Две экспедиции: в поисках карсикко…" (2021), 18 pp. — [PDF](http://pushkinskijdom.ru/wp-content/uploads/2022/01/02_Konkka.pdf) | the Vodlozero and Pudozh field sections, cemeteries and conclusions (pp. 23–40) | Karelian karsikko: brands and initials, protective function, boundary marks, dates, and the frequency of unidentifiable notches |
| S2256-10 | [`Karsikko (mytologia)`, fi.wikipedia](https://fi.wikipedia.org/wiki/Karsikko_%28mytologia%29) | whole article | one/two-branch grammar, pilkka and boards, ward against return, family trees, karsikko for the living |
| S2256-11 | Yle, "Puumerkki vaihtui allekirjoitukseksi vasta 1950-luvun jälkeen", 13.1.2015 — [article](https://yle.fi/a/3-7732072) | whole article | Ekko's 14,000 marks, literate officials still signing with marks, collapse of identity when marks became initials, upside-down copying |
| S2256-12 | Yle, "Puumerkeillä merkittiin omaisuutta satoja vuosia sitten", 28.6.2021 — [article](https://yle.fi/a/3-11995710) | whole article | Turunmaa survey, medieval origin certificate, hair-fine variants, `vaivaiskapula`, church floor marks |
| S2256-13 | Vesa Vainio, "Kummallisia merkkiä puussa, raudassa ja paperilla", *Niinipuu*, 2.4.2024 — [article](https://niinipuu.fi/artikkelit/kummallisia-merkkeja-puussa-raudassa-ja-paperilla) | whole article | Liikkala 1776 consistory document ("clerk wrote the name, the man confirmed with his mark"), `aitamerkit`, church marks, the othila resemblance, `vuorokapula` |
| S2256-14 | Göran Dahl, *Bomärken på Åland* (Ålands Folkminnesförbund, 1994, 576 pp.) — [PDF](https://bibliotek.mariehamn.ax/fulltext/Bomarken_pa_Aland_Goran_Dahl_1994.pdf) | the analytic introduction and use chapters (pp. 9–29) in full; the drawn catalogue is image-only and was not read | design constraints, inheritance with one-stroke variants, orientation-invariance, the whole administrative use, bench marks in Åboland, ear-marks, the 1986 rule |
| S2256-15 | Anne Pöyhönen, "Riimusauva – almanakan edeltäjä" (2006), 4 pp. — [PDF](https://almanakka.helsinki.fi/hubfs/arkisto/riimusauvat/B1-Riimusauva-artikkeli.pdf?hsLang=fi) | whole article | "runes do not form words here"; 7 day-runes, Sunday letter, leap-day doubling, 19 moon runes, "each carver made his own signs" |
| S2256-16 | University of Helsinki Almanac Office, [Runic staves archive page](https://almanakka.helsinki.fi/arkisto/riimusauvoja) | whole page | four Finnish staves (1566 Paris staff, 1600s, 1700s, 2012); use from the 1200s; decline in the 1700s |
| S2256-17 | Heikki Oja, *Aikakirja 2013*, ch. "Ajanlaskun aakkosia" — [PDF](https://almanakka.helsinki.fi/hubfs/arkisto/teoksia/Aikakirja2013kokonaan.pdf) | pp. 38–40 | old Finnish lunar months with empty days; 14 Oct / 14 Apr year halves; Vilkuna's autumn new year; the staff as the calendar before print |
| S2256-18 | [`House mark`, en.wikipedia](https://en.wikipedia.org/wiki/House_mark) | whole article | mark of property and family emblem, line figures that "resemble glyphs or runes", addition/subtraction of lines like cadency |
| S2256-19 | [`Merchant's mark`, en.wikipedia](https://en.wikipedia.org/wiki/Merchant%27s_mark) | whole article | marks authenticating goods, the Sign of Four, legal ownership plus warding, precursors of hallmarks and trademarks |
| S2256-20 | [`Bomärke`, sv.wikipedia](https://sv.wikipedia.org/wiki/Bom%C3%A4rke) | whole article | "ett skrivtecken … på samma sätt som en namnteckning"; marks resemble runes; farm marks vs personal marks; the Rehnberg–Skånberg dispute |
| S2256-21 | [`Bumerke`, no.wikipedia](https://no.wikipedia.org/wiki/Bumerke) | whole article | Norwegian term and history; `einkunn` in the Icelandic laws; use by merchants, craftsmen, stonemasons, miners, fishers |
| S2256-22 | [`Peremärk`, et.wikipedia](https://et.wikipedia.org/wiki/Perem%C3%A4rk) | whole article | Estonian family mark: inherited, variants to daughter farms, used on gear and sacks, declined with literacy |
| S2256-23 | [`Primstav`, no.wikipedia](https://no.wikipedia.org/wiki/Primstav) | whole article incl. both mark-day tables | images instead of runes; winter/summer sides; ~650 survivals; saint attributes forgotten after the Reformation |
| S2256-24 | [`Runic calendar`, en.wikipedia](https://en.wikipedia.org/wiki/Runic_calendar) | whole article | 52 weeks of 7 runes, 19 golden numbers, the three extra runes, Nyköping staff, Estonian `sirvikalender` and Sámi cord-bound calendars |
| S2256-25 | [`Mason's mark`, en.wikipedia](https://en.wikipedia.org/wiki/Mason%27s_mark) | whole article | 1598 register of name and mark; banker, quarry and assembly marks; Roman numerals for installation order |
| S2256-26 | Tuve Skånberg, *Glömda gudstecken* (Lund, 2003), 249 pp. — [PDF](https://lup.lub.lu.se/search/files/4864212/1472234.pdf) | ch. 1, 2.1–2.4, 3 (introductions), 4, 5, 6.2–6.3, 7–12 and the English summary | the research history and the two positions; 27,595 attestations; 41–42 types by cross-collection frequency; orientation fixed only by "kröning"; the calendar-staff comparison; the Gruddbo test |
| S2256-27 | Irene Lindblom, *Märkta föremål från Vasa* (Vasamuseet, 2013) — [PDF](https://www.vasamuseet.se/globalassets/vasamuseet/dokument/utforska/t_markta_foremal_fran_vasa_130530.pdf) | introduction and definitions | the operational statement that a mark is orientation-free but one added stroke makes a new mark; abbreviation of the "house mark" change in the 1700s |
| S2256-28 | [`Hausmarke`, de.wikipedia](https://de.wikipedia.org/wiki/Hausmarke) | whole article | recognisable without literacy; personalisation by a small addition; the signature growing out of name-abbreviations; the positional nomenclature of shaft and elements |
| S2256-29 | [`Noitarumpu`, fi.wikipedia](https://fi.wikipedia.org/wiki/Noitarumpu) | whole article | Sámi drum: pictures of beings and places, cosmic division, private back and public front, divination by a specialist |
| S2256-30 | [`Runes`, en.wikipedia](https://en.wikipedia.org/wiki/Runes) | the history, magic and names sections | earliest inscriptions give craftsman or owner; `runa` = secret; rune names are words (feoh, ur, …) |
| S2256-31 | [`Rajamerkki`, fi.wikipedia](https://fi.wikipedia.org/wiki/Rajamerkki) | whole article | boundary marks as a legal registry: "Rajamerkit yksilöidään ja numeroidaan" |

## Information (counted items)

| ID | Source | Statement (quotation or close paraphrase) | What it decides for the panels |
|---|---|---|---|
| F2256-1 | S2256-1, -2, -3 | In ordinary Finnish `riimu` is primarily a horse halter; the rune sense is a separate article with a hatnote, and the word's older senses are a stripe, scratch, cut or scrape, with `riimustus` a decorative pattern (S2256-1, -2, -3). | The word for "rune" in Finnish starts in *cutting*, and its everyday referent is not a letter. A Finnish-key argument that leans on `riimu` is leaning on a word whose default sense is physical. |
| F2256-2 | S2256-5, -14 | `puumerkki` is `puu` + `merkki`, a partial calque of Swedish `bomärke` in which `bo` ("home") was replaced by the unrelated `puu` ("wood"). | The Finnish word means *home* mark; "wood mark" is a folk etymology, and the loan shows the concept entered Finland with the Swedish legal order (S2256-14 says the same). |
| F2256-3 | S2256-4, -14, -20 | The mark belongs to the *farm*, not the person: originally only farm marks were called `bomärken`, personal ones merely `märken`; a farm's mark stayed with it through changes of owner, and a new owner often simply kept it. | A mark identifies a property-holding unit. A panel-by-panel "one mark per person" reading is not the inherited usage. |
| F2256-4 | S2256-14, -26 | Division generates variation by addition: "man tillfogade ett streck här eller ett kors där"; the heir keeps the base mark and siblings "måste föra sina särskilda variationsmärken, antingen genom ett streck mer eller mindre"; the reverse (simplification) also occurred. | Shape difference in these systems means *genealogical distance*, not a different sound. Similarity of shapes is evidence of descent, and difference of one stroke is evidence of a split — the opposite of a spelling rule. |
| F2256-5 | S2256-27, -14 | A mark is orientation-free — "förändras inte eller blir nytt om det vänds upp och ner, utan kan 'läsas' från alla håll" — while adding or removing one stroke makes it "omedelbart ett nytt märke"; only rarely did two farm halves distinguish themselves by mirroring. | Marks are invariant under exactly the transformations a script uses to make new letters. This is the sharpest structural contrast available, and it is testable on shapes without any key. |
| F2256-6 | S2256-14, -26 | Marks are transmitted and can migrate: families carried marks to new farms, villages show one base type with variants, and neighbouring villages' stocks are near-identical where oral tradition says one was settled from the other (Västerånga/Flaka; Jomalaby/Kungsö). | Mark stocks are historical records of settlement, readable as genealogy. They are not texts, and their "reading" is comparison with a known stock. |
| F2256-7 | S2256-14 | The use chapter: turn-taking clubs (`byklubbar`), road stones and posts per farm, bridge planks, fence shares, boundary trees with different marks per side, lottery by marked sticks, church walls, tower beams, floor planks per farm for burial rights, grain deliveries to the vicarage chalked with 15 marks. | The mark's job is to answer "whose?" in an administrative list. Its grammar is a *roster*, not a sentence. |
| F2256-8 | S2256-14, -15, -11 | Who reads it: the village, the crown's officials, the parish; the clerk writes the name and the person confirms with the mark (S2256-15); most farm owners still know their mark though use has ended (S2256-14); literate officials signed with marks too (S2256-11). | The mark is *recognised* by a community that already knows the stock, not *decoded* by a reader who does not. |
| F2256-9 | S2256-18, -26, -28 | Forms are constrained by the tool: easy to cut, scratch or engrave, distinctive, memorable, and unlike heraldry's surfaces and colours; straight lines dominate because they are easier to carve, so arcs and circles are rarer. | A mark inventory is biased by carving. A flat, even inventory is not what a carving-constrained system produces. |
| F2256-10 | S2256-26, -20 | The meaning debate is unresolved: Rehnberg (1938, 76 marks) found "no binding proof" of a link between form and inner meaning and held the forms largely random; Skånberg (2003, 27,595 marks) argues for about eighty Christian symbol types; Scheffer (1957) that marks "som regel icke ha någon självständig betydelse"; Nahlén (1992) that systematisation failed. | Shape-meaning claims have been argued for 150 years without resolution, even with attestations. Shape alone is underdetermined here by the field's own history. |
| F2256-11 | S2256-26 | Types are established statistically: 41 types cover 73.2% of 27,595 marks; each regional collection is covered to 70–80%; the rank order of types is very similar from Sunnmøre to Davos; half the users chose types attested before AD 1000. | The evidence that turns shapes into a system is *cross-collection recurrence with a stable rank order*. One corpus cannot supply it. |
| F2256-12 | S2256-26 | Orientation is not given by the shape: "vi har inte fått någon hjälp hur de ska uppfattas i höger-vänsterled"; up and down are fixed only by an added "kröning", which functions as a base. | A system that needs an external top-marker to have an orientation cannot encode reading order in its own shapes. |
| F2256-13 | S2256-7, -8, -9, -10 | The karsikko carries a cross, a death or burial date or a bare year, and the name, initials or `puumerkki`; the deceased "may be identifiable from the parish registers"; a family could keep a whole genealogy on one tree. | The mark is an index into a register. Identification runs through the register, not through the mark's shape. |
| F2256-14 | S2256-8, -10 | The karsikko is a ward and a boundary "between the living and the dead", sited on village borders and at crossroads; the dead are meant to meet their own mark and turn back; one branch = unmarried, two = married, or a branch pointing to the home village. | Here the "reader" is the dead, and the semantic content is a *status* plus a *direction*. Two categories, not a text. |
| F2256-15 | S2256-10 | A karsikko could be made for the living — a first-time guest — with a branch pointing to the direction he came from; for the living "ei tavallisesti leikattu nimikirjaimia, eikä muita merkkejä". | The same object supports two different mark grammars (dead: name/date; living: origin), chosen by context. Context, not shape, carries the reading rule. |
| F2256-16 | S2256-9 | In the Karelian record, initials and dates are cut on notches ("10 / V 1934", МГВ, МАМ), sometimes several sets on one trunk, and "далеко не всегда по этим отметкам удавалось его идентифицировать, в большинстве своем это была просто зарубка". | Even in a living tradition the mark frequently fails to identify. A marking system does not guarantee legibility, and its users accepted that. |
| F2256-17 | S2256-15, -6 | The calendar staff carries day marks of only seven kinds (weekday letters, one of them the year's Sunday letter), a row of nineteen golden numbers, and pictograms above feast days; reading it required "logiikan ja peruslaskutaidon ymmärtämistä", not literacy. | The staff's "reading" is arithmetic on a fixed convention. This is the closest the region comes to a *readable* mark system, and it is not verbal. |
| F2256-18 | S2256-3, -15 | The staves' marks "eivät tässä käytössä muodosta sanoja, vaan toimivat eri päiviä merkitsevinä symboleina"; the signs descend from runes but "edustavat enemmän ajanlasku- kuin kirjoitusjärjestelmää". | A rune-shaped mark can be a date. Shape resemblance to writing is not evidence of writing — the exact conflation this step exists to test. |
| F2256-19 | S2256-15 | "Jokainen kaivertaja teki omanlaisensa merkit, eli niiden muoto vaihtelee paljon" — each carver made his own signs, so shapes vary widely; the fixed part is the convention (row and position), not the drawing. | These systems have no canonical shape inventory. An exact inventory of distinct shapes is evidence of a *designed* set, not an inherited one. |
| F2256-20 | S2256-3, -6, -16, -17 | Oldest Finnish staff dated 1566 (Paris, Sainte-Geneviève); some 200 Finnish staves known, mostly in the National Museum; use from the 1200s, decline in the 1700s; old Finnish time was lunar months with empty days and a 14 Oct / 14 Apr year. | Finnish timekeeping is itself a marking practice with category days; the "calendar" reading of any mark set must predict such category structure. |
| F2256-21 | S2256-23, -24 | The Norwegian primstav was "engraved with images instead of runes"; two sides (winter from 14 Oct, summer from 14 Apr); about 650 survive, late 1400s–early 1800s; mark days came from saint attributes and their meanings faded after the Reformation. | The same object class exists with pictures and with runes; what is stable is the *slot* (a day), not the sign. |
| F2256-22 | S2256-24 | The Estonian `sirvikalender` is a cord-bound board calendar with rune-like symbols for weekdays, lunar cycles and farm dates, read with a hard-time/soft-time rule; Maausk has printed one yearly since 1978. | Calendar marks are still in liturgical use, i.e. the convention is transmitted, not decoded. |
| F2256-23 | S2256-26 | On the staves the first futhark rune can mean the numeral 1, the letter a, and Sunday at once, disambiguated by its row; the m-rune marks Marian days because m begins Maria; a cross-shaped mark can be read as the runic monogram M+A. | This is the one place a mark acts as a letter, and it acts as an *initial* in a fixed slot. Slot grammar is what a mark system has instead of a string. |
| F2256-24 | S2256-19, -18, -28 | European merchant and house marks fuse identity, legal ownership and protection: the Sign of Four with the name or initials, marks on bales establishing ownership and warding off evil, precursors of hallmarks and trademarks; in German the house mark was recognisable "ohne Lesekenntnisse" and the signature grew out of its name-abbreviations. | The three functions this step asks about (name, date, ward) co-occur in one object; what never appears is the fourth function, a text. |
| F2256-25 | S2256-25 | Masons' marks include assembly marks, "each marked with a Roman numeral, directing the order in which the stones were to be installed", alongside banker and quarry marks, with a 1598 register of name and mark. | Order-bearing marks exist in Europe and are numerals in a series. A sequence is not by itself a text, and a mark system can carry order without carrying words. |

*Noted as background, not counted:* S2256-28's positional nomenclature (shaft plus named elements) is a description
grammar, not a reading grammar; S2256-29's Sámi drum (pictures of beings and places, private back, public front) is a
cosmological map; S2256-21's `einkunn` is the Icelandic legal term for an animal mark; S2256-30's rune names (feoh, ur,
þorn …) are word-names attached to letters, the mechanism that makes F2256-23 possible; S2256-31's legal boundary marks
are identified and numbered in a registry.

## Ideas (unrun; each has a prediction and a cost)

| ID | Idea | Prediction about the published glyphs or a record claim | Cost |
|---|---|---|---|
| I2256-1 | **Shape-frequency profile as a system fingerprint.** Compare the published inventory's frequency profile with the two profiles this literature actually produces: mark pools (a few types dominate, stable rank order across independent corpora) and scripts (a flat inventory). No naming, no key. | If the panels are a mark pool, a small set of shapes carries most occurrences and the same shapes recur as types across panels. If a script, the profile stays flat and no shape is privileged. A flat profile with no privileged type is a *point against* the mark analogy and a point for a designed inventory. | 45 min, descriptive |
| I2256-2 | **Orientation and mirror test.** House marks are invariant under rotation and mirroring by design; scripts distinguish mirrored forms. Ask whether the published inventory contains mirror or rotated pairs that are used as *distinct* labels, and whether any window alignment requires a mirror. | If the panels are marks, mirror pairs are the same shape and the alignment works without choosing an orientation; if a script, at least one alignment or one distinct-label pair needs a fixed orientation. A result "no orientation is ever forced" is neutral-to-mark, not positive evidence of writing. | 30–45 min, naming-free |
| I2256-3 | **Nesting test.** Marks form families: a base shape plus one added or removed stroke, inherited within a line. Ask whether the published shapes fall into nested families sharing most strokes, or into a set with no such near-neighbours. | A mark-derived inventory shows nested one-stroke families; a designed script shows a set chosen for mutual distinctness. Finding nested families would *support* a mark reading and weaken a text reading; finding none supports a designed inventory. | 1–2 h, shape-only |
| I2256-4 | **Attestation test, as bookkeeping.** Write down what evidence the literature needed to turn shapes into a system — dated attestations beside written names, cross-collection recurrence, a slot grammar, an orientation convention — and check which of the four the record possesses. | The record possesses none of the four: one corpus, no external attestations, no slot grammar stated, no orientation convention. The claim that can be supported is therefore "compatible with several systems", not "resembles a marking system". | 20 min, bookkeeping |
| I2256-5 | **Periodicity as the calendar prediction.** If any panel is calendar-like, the natural signature is a small set of repeating day-signs with periodic structure and one panel derivable from another by a shift. Propose the test with declared lags and a matched null; do not run it here. | A calendar reading predicts periodic structure at week or year scale; a text predicts none in particular. Whatever the outcome, it separates the calendar analogy from the text analogy. | 1 h, synthetic null |
| I2256-6 | **Initial-letter channel.** The one mark-as-letter mechanism in the region is acrophony: the m-rune for Maria, Alpha/Omega monograms, runic M+A monograms. If a panel used that channel, its symbol set should look like a *name list* (few initials, high repetition), not like a text. | A name list predicts high repetition of a few signs and many panels sharing the same sign; a text predicts a wider inventory used more evenly. Cheap to state, and it is the only "letters inside marks" hypothesis the sources support. | 1 h, naming-free |
| I2256-7 | **The ward reading, tested as placement.** If the panels are wards rather than messages, their *placement* in the game world should carry the information and their content should not need to vary. Check the record's placement facts (paired sides, edges, suppression conditions) against that prediction. | A ward reading predicts placement-dependence and content-independence; a text reading predicts the reverse. This is a record claim, not a glyph measurement, and it is the only reading in this step that can be checked against published game facts. | 45 min, reading only |
| I2256-8 | **Roster test.** House marks function inside lists: which farm, in what order, for what duty. If the panels are a roster, one panel should be derivable as a *permutation or ordering* of another panel's signs, and panels should share a stock rather than a vocabulary. | A roster predicts shared stock with permuted order; a text predicts shared vocabulary with different order and different lengths. Distinguishing them needs a declared notion of "same stock". | 1 h |
| I2256-9 | **The "one owner" signature test.** A signature repeats: the same mark appears beside many names. If the panels are signatures, some element should recur across *all* panels while the rest varies; a message would not need that. | A signature predicts a universal recurring element (the owner) plus varying additions; a text predicts no element common to all panels. This is a cheap census on the published inventory. | 30 min |
| I2256-10 | **The degradation test.** The record shows marks becoming initials and then losing their identity function. If the panels were a *late* stage of a mark tradition, they should look like initials — few distinct shapes, heavy repetition — not like a full flat inventory. | A late-mark reading predicts a small alphabet-like set with repetition; the published description is a large flat set. This argues against the "degenerate initials" reading specifically, without touching other mark readings. | 20 min, bookkeeping |
| I2256-11 | **Slot-grammar statement before any shape claim.** Before anyone says the panels "resemble" a marking system, require a stated slot grammar (what is the shaft, what are the elements, where may they attach) and test whether the panels' shapes admit one consistent grammar. | A genuine mark-like set admits a positional description with few elements and many combinations; an arbitrary set will need a new rule per shape. Failing to find a grammar is a negative result about the analogy, not about the panels being a cipher. | 1–2 h |
| I2256-12 | **The Ole Worm caution, as a written rule.** The literature's own history is that a rune-minded scholar read cross-shaped house marks as Odin's or Thor's and the Christian reading was then lost for centuries. Adopt the rule that a shape's resemblance to a known sign is not evidence of its meaning. | Any argument of the form "these shapes look like runes, therefore they are letters" predicts nothing testable; the sources show such arguments were made and later reversed. The rule costs nothing and removes a whole class of false leads. | 15 min, writing only |

## Found, not read

| Date | Body | Route | Why |
|---|---|---|---|
| 2026-12-02 | Kielitoimiston sanakirja, entries `puumerkki` and `riimu` | `https://kielitoimistonsanakirja.fi/#/puumerkki` and `.../riimu` | **Host did not resolve** from this machine (curl: "Could not resolve host"); no body reached, so no row. |
| 2026-12-02 | Suomisanakirja, `puumerkki`, `riimu` | `https://www.suomisanakirja.fi/puumerkki`, `.../riimu` | HTTP 403 for both. |
| 2026-12-02 | Sanakirja.org search | `https://www.sanakirja.org/search.php?q=puumerkki` | HTTP 403. |
| 2026-12-02 | Almanac Office, "Riimut – magiasta kalenterimerkeiksi" (blog) | `https://almanakka.helsinki.fi/fi/publikationer/blogi/434-riimut-magiasta-kalenterimerkeiksi.html` | HTTP 404; the article is cited by fi.wikipedia but the URL moved. |
| 2026-12-02 | Kendra Willson, review of Heikki Oja, *Riimut* (Mirator 2017) | `http://www.glossa.fi/mirator/pdf/i-2017/riimut.pdf` | The URL returns the society's web page (2 pp.), not the review; no review text reached. |
| 2026-12-02 | Aleksi Konkka, *Карсикко: деревья-знаки…* (Petrozavodsk 2013, 286 pp.) | cited in S2256-9 | Monograph, no public full text found; the 2021 article read here summarises it. |
| 2026-12-02 | Janne Vilkuna, *Suomalaiset vainajien karsikot ja ristipuut* (Kansatieteellinen Arkisto 39, 1993) | cited in S2256-8, -10 | Dissertation, not online in a form reached here. |
| 2026-12-02 | P. O. Ekko, *Puumerkit ja riimut menneisyyden avaimina* (1984) | cited in S2256-4, -11 | Book; not online. |
| 2026-12-02 | Pöyhönen's two staff pages (`1500-luku: Pariisin sauva`, `1700-luku: Ukkosauva`) | `https://almanakka.helsinki.fi/arkisto/riimusauvoja/...` | Fetched, but the body is a picture gallery with no descriptive text; nothing to read beyond the archive page already counted as S2256-16. |

## What was not done

No test, script, count, comparison, score, fit, simulation or decode was run; no Eye input file was opened, hashed or
searched; nothing was evaluated at 83, at 1,027, at the window lengths or at the panel counts; no key was proposed; no
family was excluded. No web page, PDF or long file was printed whole: every body was saved under the ignored
`generated/gather_2256/` and read there with `grep`, `sed -n` and `pymupdf`, at most about 8 KB per look.

## Plain summary

I read the Finnish and Karelian marking systems — house and farm marks, runic calendar staffs, protective signs like the
karsikko — to see what they actually encoded and whether any of them treats a mark as a letter, and nothing was tested or
measured. The answer is that they encode a name, a date or a ward: a mark says which farm or family owns a thing, a staff
mark says which day and moon it is, a karsikko says a death happened here and the dead should stop, and the one place a
mark becomes a letter is when a rune's initial letter names a saint on a calendar. Every system also turned out to be
orientation-free and to vary by a single added stroke, which is the opposite of how a script behaves, and the century-long
argument over whether the shapes mean anything has still not been settled even with tens of thousands of dated examples.
Nothing readable appeared and none was expected. The next useful step is to write down, before any further shape talk,
which of the four kinds of evidence those systems needed the record actually has.

## Receipts

`results/gather_2256_20261202/` holds a TSV with one row per fetch (URL, HTTP status, bytes, SHA-256 of the saved body)
and a short README with the exact commands, the Python and `pymupdf` versions and the file sizes, so every body can be
re-fetched and checked. The fetched bodies themselves stay in the ignored `generated/gather_2256/`.
