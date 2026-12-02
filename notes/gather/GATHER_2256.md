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

**Counts (whole step, three sittings plus a three-minute route check).** 87 sources read as bodies, **35 counted
information items** (several further facts are noted as background and not counted), **17 unrun ideas**, and 25 sources
listed as found but not read. Reading and writing minutes measured from `date -u` are in the clock section. The step was
interrupted twice; the two continuations are recorded below, and nothing already listed was re-read or re-counted.

## Clock (`date -u`)

Start **2026-12-02T13:05:38Z**. Checkpoints are recorded at each stage below and totaled in the clock section at the end.

| interval (UTC) | what | measured |
|---|---|---|
| 13:05:38 – 13:07 | Stage 0 screen over the five record files and every `notes/gather/*.md` | 2 min |
| 13:07 – 13:12 | Stage 1: the four Finnish encyclopedia bodies, two dictionary bodies, three refused dictionary routes | 5 min |
| 13:12 – 13:20 | Stage 2: Museovirasto guide, Sarmela atlas, Konkka, Karsikko, two Yle bodies, Niinipuu, Dahl | 8 min |
| 13:20 – 13:24 | Stage 3: Swedish, Norwegian, Estonian, German, English house/merchant/mason bodies, primstav, runic calendar | 4 min |
| 13:24 – 13:32 | Stage 5: Skånberg's dissertation, Pöyhönen, Oja, Vasa catalogue, Sámi drum | 8 min |
| 13:32 – 13:34 | verification pass: every quotation re-read against its fetched body | 2 min |
| 13:34 – 13:40 | writing: note, receipts, ledger folds, shortlist; first commit at 13:40:54Z | 6 min |
| 13:41 – 14:24 | continuation 1: new bodies (building marks, wards, Karelian kleima, earmarks, timber marks, European house marks, tally sticks, tamga, seals, sacred places) and the Stage 2–4 additions; commit at 14:24:34Z | 43 min (about 30 reading, 13 writing) |
| 14:25 – 14:41 | continuation 2: re-read this note and `git log`; seven new bodies (SKAS 2018, SKAS 2014, SNL, Runstav, SAOB, DRW, Taivaannaula) with quotation checks | 16 min |
| 14:41 – 14:48 | continuation 2 writing: sources, items, ideas, clock correction, receipts, artifact budget, research-map build and tests, commit | 7 min |
| 14:52 – 14:55 | continuation 3: re-read this note and `git log`; two route checks on `Karsikko` (a disambiguation page — the only article is the one already read as S2256-10); clock, receipt, checks, commit | 3 min |

**Correction to the earlier clock record.** The first version of this section totalled the first two sittings as 69
minutes reading and 45 writing and closed at 15:00Z, but its own later rows did not match the commits: the first commit
was at **13:40:54Z** and the continuation commit at **14:24:34Z**. Recomputed from those boundaries and the table above,
the first sitting is 29 reading + 6 writing = 35 minutes; continuation 1 is one 43-minute block, not the 58 reading + 21
writing the old row implied, and its internal reading/writing split was not clocked, so it is given as an estimate.
Continuation 2 adds 16 reading and 7 writing/checking. Whole step: **reading about 75 minutes, writing about 29 minutes,
total about 104 minutes, closing at 14:55Z**, inside the 180-minute limit.

The 120-minute reading floor was **missed by about 45 minutes**, and the reasons are recorded rather than smoothed over:
the first continuation's clock split was inflated as shown above, and the named sources plus their additions were
finished at 101 active minutes; the wall clock closed at 103 minutes, seven minutes before the continuation's 110-minute
point (14:55Z), because there was nothing left in the named list to read and the count was not padded. No clock gap,
sleep or suspend was observed; the only gaps in the step are the commit boundaries 13:40–13:41 and 14:24–14:25.

**Continuation 3** began at 14:52Z, three minutes before the stated 110-minute wall point. It first re-read this note and
`git log -3`, then took the one route still unexamined in the named list: `Karsikko` on fi.wikipedia turns out to be a
disambiguation page whose only article link is `Karsikko (mytologia)`, already read as S2256-10; its other entries are the
Joensuu and Lieksa districts, a Simo headland, a school and a surname. That is a route check, not a body, and it earns no
source row. Everything else named in the task was already read in the three earlier sittings, so no new body was opened
and the reading total stands at about 75 minutes. The step ended at the 110-minute wall point rather than being extended.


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

**The Finnish building record: marks sorted by function, not form (S2256-32, -33).** The 2023 article by Savolainen,
Seppänen, Aalto and Laine surveys marks cut into the timber and brick of Finland's medieval stone churches, and it is the
most directly useful body in this step because it does what the eye question needs: it classifies marks by *function* and
then says how the classification is made. It separates `puumerkit` (timber deliveries, cut per farm into the roof beams),
builder's or maker's marks (pay and signature, one to four per church), `taikamerkit` (the pentagram and the
`hannunvaakuna`), and pictures; and it states the interpretive rule in one sentence: "ainoastaan funktio, ei muoto, erottaa
ne" — only function, not form, separates a maker's mark from a delivery mark, because both are the same kind of cut
figure. The authors call the marks "viestintää, joka on toisaalta yksinkertaisempaa, mutta toisaalta tulkinnanvaraisempaa
kuin kirjoitettu tai puhuttu kieli" — communication simpler, and more ambiguous, than written or spoken language. Their
positive identification rule is the one the panels lack: "paras tapa erottaa tiilentekijämerkit muista kuvioista on
merkkien toistuvuus samassa rakenteessa ja samojen merkkien esiintyminen samanaikaisissa rakennuksissa" — repetition
within one structure, and the same marks in contemporaneous buildings. On that evidence they follow individual
brickmakers from church to church (the key-mark master worked at Karjaa, Pohja, two parts of Turku cathedral, Rusko and
Lieto), date phases (1466: nine distinct marks; the 1470s chapel: at least seven), and read farm delivery obligations at
Keminmaa, where dozens of marks survive on the roof timbers, some half cut away by later working and two cut with unusual
care directly above the altar. Brickmakers' marks number "vajaa 30 erilaista" in the medieval Turku diocese, and the same
mark may appear mirrored "ilman että se on vaikuttanut symbolin merkitykseen". The Finnish wikipedia summary of the same
work adds the material's own formula: simple symbols that depict objects, geometric figures, "proper" house marks or
**rarely letters**, made to count piecework and probably also to sign the work (S2256-33).

**The ward as a placement, not a sentence (S2256-34, -35, -36, -49, -50).** Finnish `taikamerkit` are documented by a
doctoral researcher's essay and by Sirelius's 1921 handbook chapter. Karolina Kouvola's account is precise about how the
mark works: it is drawn above doors, on doorposts, on thresholds and on the bottoms of vessels "suojaamaan rakennusta ja
sen sisältämiä eläimiä tai ihmisiä pahalta magialta"; its sharp angles "ovat toimineet piikkeinä vasten pahaa" and often
point north, the direction evil was thought to come from; it is carved with a knife "niin, ettei puukkoa saanut kertaakaan
nostaa alustasta", and drawn at Easter or Midsummer when evil powers were abroad (S2256-49). Sirelius's chapter is the
period source for the same practice: the `hannunvaakuna` on cheese rings "alkuaan todella lienee toiminut
varausmerkkinä" — a *reservation* mark, claiming the object; in Sweden it protected cattle from witches, in Norway it was
drawn in tar on the Christmas door, and in western Finland milk vessels were reserved by putting sulphur in a recess on
the bottom (S2256-50). The pentagram has the same career: painted in Maaria church in the 1450s–60s, carved on barns and
cattle sheds, drawn on the bell-cow's hoof, and used on weapons for luck (S2256-35, -49). The English material says the
same thing in its own vocabulary and adds the reader: apotropaic marks cluster "next to windows, doorways and fireplaces",
the vulnerable openings; the daisy wheel was thought to trap demons because "if demons saw a line they would follow it,
becoming trapped"; the overlapping VV is read as the abbreviation *Virgo Virginum*, an invocation to the Virgin
(S2256-36). The reader of a ward is the demon or the dead, not a decipherer, and its syntax is placement.

**Karelian `kleima` (S2256-53, -54).** The Karelian and White-Sea material is the closest analogue in the region to a
mark *system*: family and clan signs cut into trees to mark a hunting path and its snares, the boundary of a family's
hunting ground, campsites, the neighbourhood of a fishing hut, and later timber floated downriver. Konkka's 2022 article
follows the marks along paths at Korabelnaya Bay and Peleka: marks at the start of a path and then at intervals along it,
the same rhombus-based figures recurring, and the same figures also cut beside a "comb" on trees in a chapel grove. He
lists the published corpora — 85 Sámi marks (Haruzin 1890), 340 Sámi marks (Komšilov 1926), 136 Russian marks from
Pomor'ye, Kholmogory and Shenkursk, 31 Sámi and 106 Karelian marks from volost court decisions and contract books
(Efimenko 1874) — and says the rhombus is rare outside the Karelian material (S2256-54). Zolotarev's 1924 survey, read in
full, gives the functional catalogue: marks for ownership, first occupation, trade, boundaries and persons; brands on
cattle; trees marked for beekeeping, tar-burning, hunting and forest trade; marks on timber and firewood at floating; on
meadows at division; on tools, household goods and herring barrels; on tally sticks where a debtor marked the sum with
notches or crosses and added his sign; and as signatures for the illiterate. He states that Karelian marks are
overwhelmingly rectilinear, that letter marks occur (family marks with one initial, personal marks with two or even three
initials when a village has many men of the same surname), that the signs have no names beyond `клеймо`, `рубец` and
`крест`, and that a mark belongs to a *house*, passing to heirs and even to a buyer of the farm; on division, the old mark
is kept and "видоизменяется путем присоединения к нему дополнительных рубцов" (S2256-53). Both authors are explicit that
the mark alone does not say which of several things it means: Konkka writes that whether a given tree mark is the start of
a path, a clan's land, a boundary or a fishing spot "нам не удастся узнать ранее, чем в архивах найдутся документы" —
it will not be known until documents are found in the archives. A Kizhi Museum survey of sacred trees adds two details the
others leave out: the karsikko's *shape* is itself part of the mark — the top is cut so that two or three new tops grow —
and the carvings can include a human face or a bird as well as marks and initials; the tree is placed at caps, islands,
shores, forest edges, crossroads, cemeteries, sacrifice groves and springs, and is explicitly a mediator between worlds
(S2256-75). The same logic extends to places that are marked by their own unusual form: a Sámi `seita` is a sacred
offering place identified by an unusual rock, a stone pile or an erected post, and a `pyhä lehto` is a protected grove used
for worship; in both, the *place* is the sign and the meaning is a relationship of offering and luck, not a text
(S2256-79, -80).

**Earmarks and timber marks: the grammars of identity (S2256-46, -47, -48, -57, -58, -59, -61, -69).** The strongest
"slot grammar" in the region is not a script but the reindeer earmark. The Paliskunnat pages state the rule: the mark is
cut into the edges and tip of the ears, "merkki luetaan kärjestä tyveen ja oikealta vasemmalle. Ensin kerrotaan valtateot
ja sen jälkeen muut teot" — read from tip to base and from right to left, the main cuts first and then the others; the
cuts are named (`pistel`, `pykälä`, `hanka`, `poikki`, `haara`, `halki`, `vita`, `terotus`, `ketunkanto`, `vastahanka`,
`reikä`, `reiästä halki`, `linnunvarvas`, `tiili`, `rappuhanka` and more), combined into unique marks, and about 12,000 are
in use (S2256-46, -47). The encyclopedia adds the spoken form: cuts are divided into `valtasanat` at the tip and `pikkusanat` at
the sides, read "katsoen poroa takaapäin", and a mark is recited, for example, "Oikea alta hanka, päältä vita, vasen
halki, kaks pykälää päällä" (S2256-48). The general form of the system is wider than reindeer: livestock earmarks show
ownership, year of birth or sex, are registered with the owner's brand, and use different ears and slots for different
fields, though the earmark alone "does not necessarily constitute proof of ownership" (S2256-77). The Icelandic sheep earmark is the same design at another scale: 63 legally valid
patterns with their own names, read "like you are looking on the back of the sheep's head", starting with the overmark of
the right ear and then the undercuts front and back, right ear then left; a register existed from the early 1800s and was
printed in 1855; "obvious marks" are readable at a distance (S2256-69). Norway's reindeer marks are now a national
register: unique marks approved by a regional committee, in traditional ear cuts, with local guidelines on which cuts may
be used and how close a new mark may come to an existing one (S2256-63). Finland's floating timber had the same
structure: the association's board approved each owner's `uittomerkki` so that logs could be sorted to their owners at the
lower sorting sites, and the marks were stamped on the ends of the logs (S2256-59, -61); the forest museum's mark tables
show the pictorial range — a six-pointed star, a heart, a gingerbread, a sausage — and the association reports carried
lists of the marks in use (S2256-60). The anthropologist's summary of the Russian material states the point in one
sentence: the practice of making and reading ear- and fur-marks "is highly situated and workable only when embedded in a
wider web of social communication", and formalising it made it "unworkable without reference to special databases and
useless for reindeer herders" (S2256-62).

## Stage 3 — the comparison that matters

Five contrasts, each in the source's own words, with the link:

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
non-human reader — the dead, or misfortune — and to the community that must recognise the boundary. A consecration cross
is the same kind of mark in a liturgical register: twelve crosses inside and twelve outside mark the places the bishop
anointed, and the mark is read as an indelible consecration rather than as a statement (S2256-76).

**(d) The one place a mark becomes a letter.** The only system read here in which a mark functions *as a letter* is the
calendar staff's use of **acrophony**: Skånberg shows that on the staves the m-rune stood for Marian feast days because
its letter value is m, for Maria, and that a cross-shaped mark could simultaneously be the runic monogram M+A; further,
on the staves the first rune of the futhark could stand at once "för såväl siffran 1, som bokstaven a, som veckodagen
söndag" — for the numeral 1, the letter a, and Sunday — disambiguated by the row it sits in ([Skånberg 2003](https://lup.lub.lu.se/search/files/4864212/1472234.pdf),
pp. 103–104, 120). This is the crucial negative result: even here the letter enters as the **initial of a name** in a
fixed slot, and the same shape means a numeral or a weekday in another slot. The mark is never a letter in a stream. For
contrast, what actual runic writing in this tradition looks like is a runestone: mostly a memorial that names the sponsor
and the dead, states their relationship, and sometimes commemorates a bridge or the sponsor's own life, with the text
carried in a serpent band (S2256-78). That is name-and-relation prose, not a flat inventory of uninterpreted shapes.

**(e) The same figure is a letter, a ward and a reservation mark.** The sharpest single source for the eye question is
Sirelius's 1921 chapter, because it puts the whole polysemy in one place: the swastika was used "varauskeinona" against animal
disease in ancient India, a protective mark in Finland painted on the Nousiainen church wall, and in parts of Asia "rajattomuutta, siunausta y.m.s. merkitsevänä kirjaimena" — a letter meaning boundlessness or blessing (S2256-50). The
pentagram was Ishtar's star, a five-day-week diagram with the planets marked as dots and joined, a protective mark on
Finnish barns and a painted figure in Maaria church; its tips could carry the Greek letters υ-γ-ε-ι-α, but "tämä merkintä
kuitenkin alkoi vaihdellen milloin mistäkin kärjestä, ja myös kiertosuunta … vaihteli" — the starting point and the
direction varied (S2256-35). The Liechtenstein lexicon and the Westphalian museum blog supply the same point from the
opposite direction: house signs are "gut einkerbbare, einfache Zeichen zur Kennzeichnung des Eigentums", inherited and
extended, used on milk vessels, tools, hay frames, cattle bells, as a "Haarmal" cut into the animal's hair, as ear signs
on sheep, goats and pigs, on boundary posts, and on documents "den Schreibunkundigen als Zeichen der Willenserklärung"
(S2256-56); the Westphalian marks are "das Zeichen schlechthin für eine Familie und ihren Besitz", and the museum says
outright that they are *not* runes and *not* letters (S2256-52, -55). The 1905 *Nordisk familjebok* article says the same
in one sentence and adds the register: "i byn eller i socknens kyrka fanns det mången gång en sammanställning af dem, som
voro gällande" — the valid marks were collected in the village or the parish church — and the same article notes that the
practice still cut the herd owner's mark into Lapland reindeer ears and Gotland sheep, and marked floated timber in the
Norrland rivers (S2256-51). The Karelian and Russian material repeats the pattern with its own materials: the same rhombus
is an embroidery motif, a wind-board ornament, a grave-post finial and a property mark (S2256-54), and Zolotarev warns
that names like "window", "swastika" or "pitchfork" for such figures "будут наши названия и наши измышления" — our names
and our inventions, foreign to the people who used them (S2256-53). Skånberg's statistical chapter closes the loop: 28 of
his house-mark types occur as symbols for feast days on medieval calendar staves, including the m-rune for Marian days
because its *sound value* is m, and he notes that many symbols carried more than one Christian meaning "uppenbarligen inte
sällan samtidigt" — evidently often at the same time (S2256-26). Two further comparisons put the same point outside Europe.
A *tamga* is an abstract clan brand used on livestock, coins, seals and administrative stamps across the Eurasian steppe,
and its study works by comparing collections to map relations between families, not by reading the brand (S2256-71). The
Pennsylvania Dutch "hex sign" is a designed barn inventory of stars, compass roses, distelfinks, hearts and tulips; two
schools read it as talismanic and as purely decorative, and the very name "hex sign" was coined only after 1924, so the
semantic frame is later than the practice (S2256-72). Livestock brands and seals complete the picture: a brand is read at a
distance to find an owner, and rustlers alter it with a running iron (S2256-73); a seal authenticates a document through
the recognition of its matrix, and the script it carries is a name that reverses in the impression (S2256-74). The
consecration rite adds the limiting case: it wrote the Greek and Roman alphabets on the church floor, so a set of letters
could function as a *symbol of consecration* without spelling a message (S2256-76).

 Mason's marks show what a mark system looks like when it *does* carry
sequence: Scottish regulations of 1598 required every mason on admission to "enter his name and his mark in a register";
the three kinds are banker marks (who prepared the stone, for payment by measure), quarry marks (stone source), and
**assembly marks**, "each marked with a Roman numeral, directing the order in which the stones were to be installed"
([en.wikipedia, Mason's mark](https://en.wikipedia.org/wiki/Mason%27s_mark)). Order-bearing marks exist — and they are
numerals in a series, not words.

## Continuation 2 — further bodies

**The Keminmaa roof marks (S2256-81).** The 2018 field inventory of the old church of Keminmaa found about thirty
`puumerkkejä` in the roof structures, the ceiling boards and the floor, and the article's own heading poses the question
this note keeps meeting: "identiteetin ilmaisuja vai työvelvollisuuden merkintöjä?" The marks were cut into the timber
before the structure was assembled, several are oblique and one is upside down, others are hidden under later framing or
cut away; the authors read them as probable proof that a farm had delivered its share of timber and day-work to the
common site, citing a West Finnish `pitäjäntukki` divided into columns per farm and an eighteenth-century Kokemäki
instruction to mark delivered stone loads with the farms' marks to prevent theft and confusion. Only one mark, a
`hannunvaakuna` on a ceiling beam, is thought possibly ritual. The same church therefore yields a broad type range
(monograms, object marks and plain figures) whose meaning is decided by where the piece sat and what obligation it
recorded — not by the figure.

**A brickmakers' corpus and its frequencies (S2256-82).** The Aboa Vetus brick study classifies marks in four groups
(figurative symbols, crosses and crosslets, numbers and letters, other grooves) and finds five motifs on six bricks: an
axe on two, a key, a saltire, a pentagram and one unidentified fragment. It then compares them with Paavo O. Ekko's
collected corpus of about 13,000 Finnish and Scandinavian marks: key 0.36%, axe 0.14%, pentagon 0.53%, various crosses
11.30%, and — the fact that matters most here — **Latin letters and monograms make up 62% of Ekko's whole corpus**. That
is a mark corpus at the end of its history, and it is dominated by initials, not by pictorial types.

**The two national calendar reference works (S2256-83, -84).** *Store norske leksikon* describes the primstav as the
Norwegian calendar from about the 1300s to the 1800s: every day a notch or stroke, every seventh day an extra mark, about
55 symbol days per staff in a survey of 319 staves, each symbol the attribute of a saint (Olav's axe, Peter's key, a tree
for Marian days), read by knowing the year's golden number and Sunday letter; the Gregorian shift of 1700 in Denmark–Norway
put the staff out of step with the work year, and later symbols were reinterpreted as farm tasks ("Knut with the scythe"
for the hay harvest). The Swedish *Runstav* article gives the same object with runes: three rows, the sixteen younger
runes plus three added ones, the seven day-runes repeated fifty-two times, symbols for feast days, and the reader's two
pieces of knowledge (the year's golden number and Sunday letter). It also records the transmission: a 1630 royal memorial
had the staves counted parish by parish (14 in Fresta, 22 in Hammarby, 55 in Kalmar county), a 1690 booklet taught the
reading, and the 1753 calendar reform made the old staves unusable. The Norwegian primstav has only notches, no runes;
Ole Worm's 1626 claim that the staff was a Danish invention is noted as a priority dispute, not as evidence.

**The legal dictionary's definition (S2256-85).** The *Deutsches Rechtswörterbuch* defines `Hausmarke` as "ein bestimmtes
Zeichen für Haus und Hofstelle, das sich auch beim Wechsel des Besitzers nicht ändert", and its dated citations show the
mark doing legal work: Leiden 1583 requires fire equipment to carry the household's mark; Kulm 1594 requires every piece
to be marked by the master who made it; Brandenburg 1608 has a document sealed with seals, signed in person and marked
with house marks; Trier 1713 says that a person unable to write confirms the act with the house mark. The mark is a legal
person's signature that inheres in the house, and the dictionary's own citations supply the attestation chain this note's
Stage 4 asks about.

**The sacred-tree book (S2256-86).** The 188-page *Esivanhempien puu* treats the karsikko as a tree, a whole grove or a
board on a wall: a strong pine has its dry branches cut and its lower fresh branch sacrificed at a death; when the tree is
bare the bark is stripped and the dead person's name and birth and death years are carved; the carved piece can be cut out
and nailed to the wall of a cold room and still be called the karsikko. In Karelia the funeral-road tree is a `ristipetäjä`
or `ristikoivu`, and a cross is carved for each funeral that passes; the religious point is that the returning soul sees
the cross-tree, understands that it is dead and goes back to the grave. An "ancestors' tree" receives cloth strips and the
name boards; K. H. Hornborg thought each clan had its own karsikko, and offerings of the first portion of food were made
there. The record is kept by **accretion** — one cross per death, one board per name — and the tree is an addressed place,
not a surface to be read in order.



## Stage 4 — the eyes, written and not tested

Nothing was counted, compared or computed here. What follows is a comparison of *kinds of system*, using only the
record's own published description (EYE_FACTS facts 1–3 for the inventory, counts and no-double property; facts 6–7 for
the relabelled windows) and the sources above.

The record describes a **fixed inventory of distinct shapes, used with nearly even frequency, never adjacent to an equal
shape, and with passages that coincide after a consistent relabelling**. The systems read here differ from that profile in
specific, nameable ways:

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
7. **Meaning is assigned by function and placement, not carried by form.** The Finnish building record states the rule in
   so many words: only function, not form, separates one kind of mark from another, and the same mark can be a delivery
   mark, a maker's signature or a ward depending on where it sits (S2256-32). The karsikko became a memorial when the
   board was moved from the funeral route to the yard wall (S2256-41); the apotropaic marks cluster at openings and are
   read by the demon, not by a decipherer (S2256-36); the Karelian tree mark may be a path start, a clan boundary, a
   fishing spot or a grave sign, and only the archives decide which (S2256-54). The record's published description fixes no
   placement semantics at all: the panels are treated as a sequence of shapes, and no source read here would license
   reading a sequence of shapes as a text without first stating what each position does.
8. **Letters enter marks only as abbreviations, monograms or initials in a slot.** Rune elements can spell the owner's
   name or initials inside a Norwegian mark (S2256-39); the Mercurius staff, cross, arrow, hook, hourglass and triangle are
   the "fixed types" of Danish marks, with Latin letters added as components (S2256-39, -38); a woman without a mark of her
   own could use a Jesus monogram (S2256-39); the overlapping VV is read as *Virgo Virginum* (S2256-36); the pentagram's
   tips can carry υγιεια in any order and either direction (S2256-35); the m-rune names Maria because m is its sound
   (S2256-26). In every case the letter is an *index* — one initial, one word, one name — not a character in a stream, and
   the mark's identity survives changes in the letter's order or direction. The record's published inventory could contain
   such a channel; the sources say what it would look like, and it does not look like a text.
9. **A grammar can be complete and still not be writing.** The reindeer earmark has named cuts, a fixed reading direction,
   a distinction between main and minor cuts, a spoken recitation, a register and about 12,000 combinations (S2256-46,
   -47, -48); the Icelandic sheep mark has 63 named patterns, a reading order from behind the animal and printed registers
   (S2256-69). Both encode *who owns the animal*, and neither is a text. So the presence of a slot grammar in the panels
   would be evidence of an identity system, not of writing; only a decode, or an attested reading convention, would turn a
   grammar into a script.

 Continuation 2 adds two checks on that reasoning. A single well-provenanced church roof yields about thirty marks whose
own editors cannot decide between identity and work-duty, with one possible ward among them (S2256-81): dates,
provenance and placement do not by themselves settle a mark's function. And the largest Finnish corpus is 62% initials,
with a heavily skewed pictorial remainder (S2256-82), while the calendars pair a bounded inventory of about 55 symbol
days with an explicit slot rule (S2256-83, -84). None of these resembles a flat inventory of uninterpreted shapes, and
none becomes a text without the convention that says what each slot is.

The strongest shape-meaning claim in this literature (Skånberg's 27,595 attestations,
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

| S2256-32 | P. Savolainen, L. Seppänen, I. Aalto & L. Laine, "Viestejä nimettömiltä rakentajilta", in *Kirkko, papisto ja yhteiskunta 1600–1800* (SKS, 2023), pp. 127–162 — [PDF](https://livady.fi/wp-content/uploads/Viesteja_nimettomilta_rakentajilta_Keskiaikaisten_kivikirkkojen_rakenteiden_merkinnat_ja_niiden_tulkinta_Savolainen_Seppanen_Aal.pdf) | the whole article: research history, method, the four mark categories, Keminmaa, Pernaja, brickmakers, conclusions | function-not-form rule; repetition within and across buildings as the identification test; 30 brickmarks in 11 churches; mirror invariance; taikamerkit |
| S2256-33 | [`Tiilentekijän merkki`, fi.wikipedia](https://fi.wikipedia.org/wiki/Tiilentekij%C3%A4n_merkki) | whole article | simple symbols, objects, geometric figures, house marks, rarely letters; piecework and signature |
| S2256-34 | [`Hannunvaakuna`, fi.wikipedia](https://fi.wikipedia.org/wiki/Hannunvaakuna) | whole article | painted on houses and barns to protect inhabitants from bad luck and evil spirits; oldest Finnish example on a ski; later a road-sign symbol |
| S2256-35 | [`Pentagrammi`, fi.wikipedia](https://fi.wikipedia.org/wiki/Pentagrammi) | the Finnish folk and Christian sections | barn and cattle-shed protection, church paintings, the Greek letters at the tips with variable start and direction |
| S2256-36 | National Trust, "Warding off evil with witch marks" — [page](https://www.nationaltrust.org.uk/discover/history/warding-off-evil-with-witch-marks) | whole page | apotropaic marks at openings; daisy wheel, overlapping Vs, pentagons, mazes, crosses, burn marks; the demon follows a line and is trapped; VV = *Virgo Virginum* |
| S2256-37 | *Förvaltningshistorisk ordbok* (SLS), `bomärke` — [entry](https://fho.sls.fi/uppslagsord/8201/bomarke/) | whole entry | personal mark, usually owner's mark, also confirming documents for people without seals, also on goods; known in Finland from the 1400s |
| S2256-38 | [`Bumerke`, snl.no](https://snl.no/bumerke) (Hans Cappelen) | whole article | personal mark, may follow farm or family with small changes; may contain runes, letters, numbers, crosses, stars, tools; used as signature; seals with initials |
| S2256-39 | [`Bomærke`, lex.dk](https://lex.dk/bom%C3%A6rke) (Allan Tønnesen) | whole article | straight lines in fixed types (four, cross, arrow, hook, hourglass, triangle); rune elements making the owner's name or initials; farm mark fixed through owners; sons' small changes; women's Jesus monogram |
| S2256-40 | [`Tally stick`, en.wikipedia](https://en.wikipedia.org/wiki/Tally_stick) | the single/split tally and Exchequer sections | notches whose width encodes amounts; split halves as legal proof; physical fit as verification |
| S2256-41 | Konneveden museo, "Karsikkopuu" — [page](https://konnevedenmuseo.fi/karsikkopuu/) | whole page | the marks stopped the dead and proved to the dead that they were dead; boards moved to the yard wall changed the mark into a memorial |
| S2256-42 | Heraldik.se, "Badge och bomärke" — [page](https://heraldik.se/heraldik-for-nyborjare/badge-och-bomarke/) | whole page | mark has form only, no colour; never two members of a family with the same mark; mark inherited by all descendants, arms only by the male line |
| S2256-43 | June Pelo, "Bomärken – Owner's Marks Nedervetil", SFHS — [page](https://www.swedishfinnhistoricalsociety.org/2014/10/28/bomarken-owners-marks-nedervetil/) | whole page | one farm's marks dated 1759, 1840 and 1892, inherited with changes |
| S2256-44 | DigitaltMuseum, Norsk Folkemuseum record NF.1903-0048 "Primstav" — [record](https://digitaltmuseum.no/011023128311/primstav) | the object record | "Primstav med 53 tegn", birch, inscription IES 1668 |
| S2256-45 | [`riimu`, en.wiktionary](https://en.wiktionary.org/wiki/riimu) | the Finnish entry | borrowed from Old Swedish *grīma* "halter; (dialectal) mark in wood"; senses scratch, rune, chain, halter, mesh |
| S2256-46 | Paliskuntain yhdistys, "Poromerkki" — [page](https://paliskunnat.fi/poro/poronhoito/menetelmia/poromerkki/) | whole page | cut into ear edges and tip; read tip to base, right to left; main cuts then others; named cuts; ~12,000 marks; register; one mark per owner |
| S2256-47 | Paliskuntain yhdistys, "Poromerkit ja pilttarekisterit" — [page](https://paliskunnat.fi/py/neuvonta/poromerkit-ja-pilttarekisterit/) | whole page | reading starts at the right ear, tip to base; marks described both as drawings and as words; ~12,000 in use |
| S2256-48 | [`Poromerkki`, fi.wikipedia](https://fi.wikipedia.org/wiki/Poromerkki) | whole article | `valtasanat` at the tip and `pikkusanat` at the sides; read from behind the animal; the recitation example |
| S2256-49 | Karolina Kouvola, "Magian historiaa: taikamerkit", Katsomukset.fi — [page](https://katsomukset.fi/2020/03/10/magian-historiaa-taikamerkit/) | whole article | ward above doors and on thresholds; sharp angles as spikes, often pointing north; knife never lifted; feast days; pentagram in Maaria church; magic mark becoming house mark; 1800s shift to Latin monograms; literate priests used marks too |
| S2256-50 | U. T. Sirelius, *Suomen kansanomaista kulttuuria* (1919–1921), ch. "Taikamerkit ja varausmerkit" — [Wayback copy](https://web.archive.org/web/20251210141451/https://www.salakirjat.net/files/suomen_kansanomaista_kulttuuria_taikamerkit_ja_varausmerkit.html) | whole chapter | `varausmerkki`; hannunvaakuna on cheese rings; Sweden/Norway uses; milk-vessel sulphur; pentagram history and church painting; swastika as letter in Asia; `mursunsydän` |
| S2256-51 | *Nordisk familjebok* (1905), "Bomärke" — [Runeberg](https://runeberg.org/nfbc/0572.html) | whole entry | mark used instead of a signature; farm vs personal; the collection of valid marks in the village or parish church; staff with `kännestreck`; rune resemblance; initials replace marks; living reindeer and timber use |
| S2256-52 | LWL, "Zeichen für Haus und Besitz" — [blog](https://www.alltagskultur.lwl.org/de/blog/zeichen-fuer-haus-und-besitz/) | whole article | marks remembered better than a string of letters; simple forms, generational variation; expressly *not* runes; "speaking" marks; shooting plaques with names as the key; end in the later 1700s |
| S2256-53 | D. A. Zolotarev, "Карельские клейма" (1924) — [full text](https://www.kirjazh.spb.ru/biblio/kleima/kl.htm) | whole article | functional catalogue; rectilinear forms plus letter marks; house marks inherited and sold; division by added notches; no names beyond `клеймо`/`рубец`/`крест`; naming caution; Sámi, Finnish, Mordvin, Ostyak comparisons |
| S2256-54 | A. P. Konkka, "Беломорские клейма", *Вестник антропологии* 2022/1, 150–160 — [PDF](https://journals.iea.ras.ru/vestantrop/article/download/800/920/1805) | whole article | Karelian tree marks along paths and at camps; rhombus family; published corpora 85/340/136/31/106; ornament and embroidery parallels; archives needed to decide meaning |
| S2256-55 | Ammerländer Bauernhaus audio guide, "Die Hausmarken (Handteken)" — [page](https://www.museum.com/audioguide/447/id/6178/lang/DE/next) | whole station text | "they remind of runes, but are not letters, but property and identity marks"; carved in church pews; wills, contracts, IOUs; Sandstede's parish collection |
| S2256-56 | *Historisches Lexikon* (Liechtenstein), "Hauszeichen" — [entry](https://historisches-lexikon.li/Hauszeichen) | whole entry | simple incisable marks; inherited with additions; on dairy vessels, tools, hay frames, cattle bells, as hair mark and ear sign; boundary posts; documents for the illiterate |
| S2256-57 | *Mittelalter-Lexikon*, "Handelsmarken" — [entry](https://www.mittelalter-lexikon.de/wiki/Handelsmarken) | whole entry | merchant marks from the 13th c.; bales, barrels, boxes, account books, seals; reclaiming stolen goods; official control of goods |
| S2256-58 | [`Hofzeichen`, de.wikipedia](https://de.wikipedia.org/wiki/Hofzeichen) | whole article | farm marks from the 16th c.; registers displayed on `Hofzeichentafeln`; retained on change of owner; lucky signs on house and stable |
| S2256-59 | "Uittoperinne", Elävän perinnön wikiluettelo — [page](https://wiki.aineetonkulttuuriperinto.fi/wiki/Uittoperinne) | the practice sections | at sorting sites each floater got the logs bearing his mark; marks stamped on log ends |
| S2256-60 | Metsämiesten Säätiö / Lusto, "Uittoleimataulukoita…" — [page](https://www.mmsaatio.fi/apurahahankkeiden-tiedotteet/uittoleimataulukoita-ja-paljon-muita-painotuotteita-luston-kokoelmista.html) | the article text | pictorial timber marks (star, heart, gingerbread, sausage); mark tables and association reports with mark lists; digitisation |
| S2256-61 | [`Uittoyhdistys`, fi.wikipedia](https://fi.wikipedia.org/wiki/Uittoyhdistys) | whole article | board approved members' floating marks; marks had to be distinguishable |
| S2256-62 | K. Istomin, "From a Cut to a Tag" (2024), ULapland record — [record](https://research.ulapland.fi/en/publications/from-a-cut-to-a-tag-formalization-of-reindeer-marking-practice-by/) | the abstract | marking is "highly situated", workable only inside a web of social communication; formalisation made it database-dependent and useless to herders |
| S2256-63 | Statsforvalteren i Trøndelag, "Reinmerker" — [page](https://www.statsforvalteren.no/nb/trondelag/naringorganisasjon/reindrift/reinmerker/) | whole page | unique marks approved by a regional committee; national register; traditional ear cuts; local guidelines on cuts and on how close a new mark may be |
| S2256-64 | Landbruksdirektoratet, "'Mearka', nytt digitalt merkeregister" — [page](https://www.landbruksdirektoratet.no/nb/nyhetsrom/nyhetsarkiv/mearka-nytt-digitalt-merkeregister-for-reinsdyr) | whole page | the Sámi earmark register as an app (2022); marks inherited for generations |
| S2256-65 | Rantapohja, "Talonpojan taikamerkit kansanuskon ajalta" (23.4.2026) — [page](https://www.rantapohja.fi/kiiminki/talonpojan-taikamerkit-kansanuskon-ajalta/) | whole article | marks on door frames and thresholds, ownership or magic; sharp angles; Turku cathedral brick; protection from demons |
| S2256-66 | Suomen Luonto, "Pyhien puiden rauhassa" — [article](https://suomenluonto.fi/artikkelit/pyhien-puiden-rauhassa/) | the karsikko sections | death dates and event marks (bear kill, catch, peace); the dead sees his initials and remembers; karsikko forests |
| S2256-67 | Erkkilän suku, "Puumerkki" — [page](https://www.erkkilansuku.fi/index.php/puumerkki/) | whole page | one farm's mark in court records 1663–1787; division ~1800 into three farms, each adding a line; the "flax bench" name as inherited tradition |
| S2256-68 | [`Hakaristi Suomessa`, fi.wikipedia](https://fi.wikipedia.org/wiki/Hakaristi_Suomessa) | the decoration and magic-mark sections | magic mark and ornament for centuries; luck sign, embroidery, house mark; Iron-Age finds; church doors |
| S2256-69 | Lifandi hefðir, "Earmarks or sheepmarks" — [page](https://lifandihefdir.is/lifandi-hefdir/earmarks-or-sheepmarks/) | whole page | 63 legally valid named patterns; read from behind the sheep, overmark then undercuts, right ear then left; "obvious marks" read at a distance; registers from the early 1800s, printed 1855 |
| S2256-70 | Paliskuntain yhdistys, "Earmark" (English) — [page](https://paliskunnat.fi/reindeer/reindeer-herding/methods/earmark/) | whole page | English list of the cut names; one mark per herder; association keeps the registry |

| S2256-71 | [`Tamga`, en.wikipedia](https://en.wikipedia.org/wiki/Tamga) | whole article | abstract clan/family brand of the Eurasian nomads; livestock, coins, seals, administrative stamps; systematic comparison maps relations between families |
| S2256-72 | [`Hex sign`, en.wikipedia](https://en.wikipedia.org/wiki/Hex_sign) | whole article | Pennsylvania Dutch barn "stars in circles"; repertoire of stars, compass roses, distelfinks, hearts, tulips; two schools, talismanic vs purely decorative; the name "hex sign" coined only after 1924 |
| S2256-73 | [`Livestock branding`, en.wikipedia](https://en.wikipedia.org/wiki/Livestock_branding) | the history and identification sections | brand identifies the owner; rustlers alter brands with running irons; identification difficult on long-haired animals; military brands carried unit and number |
| S2256-74 | [`Seal (emblem)`, en.wikipedia](https://en.wikipedia.org/wiki/Seal_(emblem)) | the purpose and design sections | a seal authenticates a document or closes a container; script is common and reverses in the impression; the authority is the matrix and its recognition |

| S2256-75 | "Сакральный статус деревьев в традиционной культуре", Рябининские чтения 2023 (Kizhi) — [page](https://site.kizhi.karelia.ru/library/ryabininskie-chteniya---2023-materialyi-ix-konferentsii-po-izucheniyu-i-aktualizatsii-t/2225.html) | the karsikko and sacred-tree sections | karsikko has its top cut so two or three tops grow; clan marks, initials, dates, faces or birds cut into it; it marks caps, islands, shores, forest edges, crossroads, cemeteries, sacrifice groves and springs; a mediator between worlds |



| S2256-76 | [`Consecration cross`, en.wikipedia](https://en.wikipedia.org/wiki/Consecration_cross) | whole article | twelve interior and twelve exterior crosses where the bishop anointed the church; candle sconces; the mark signifies an indelible consecration; Greek and Roman alphabets written on the church floor in the rite |

| S2256-77 | [`Earmark (agriculture)`, en.wikipedia](https://en.wikipedia.org/wiki/Earmark_(agriculture)) | whole article | ear cuts show ownership, year of birth or sex; registered with the livestock brand, with rules; right ear for ewes, other ear for the year; cattle earmarks "do not necessarily constitute proof of ownership"; ear tags convey more information |

| S2256-78 | [`Riimukivi`, fi.wikipedia](https://fi.wikipedia.org/wiki/Riimukivi) | the function, formula and Finland sections | runestones are mostly memorials to the dead; they name the sponsor and the dead and state relationships; some commemorate a bridge or a man's own life; the text runs in a serpent band |

| S2256-79 | [`Seita`, fi.wikipedia](https://fi.wikipedia.org/wiki/Seita) | whole article | Sámi sacred offering place: unusual rock formations, stone piles, big stones or erected posts; offerings for livelihood luck; a reciprocal relation with punishment |
| S2256-80 | [`Pyhä lehto`, fi.wikipedia](https://fi.wikipedia.org/wiki/Pyhä_lehto) | whole article | sacred grove / offering place, called `hiisi` in Finland and `hiis` in Estonia; protected from clearing, agriculture and hunting; used for worship and festivals |

| S2256-81 | P. Savolainen, L. Laine, E. Wirkkala, L. Saarinen & M. Huttunen, "Historiallisen arkeologian näkökulma keskiajan ja uuden ajan alun kivikirkkoon: tapaus­tutkimus Keminmaan vanhasta kirkosta", *SKAS* 2/2018, 40–58 — [PDF](https://www.skas.fi/wp-content/uploads/2019/08/SKAS_2_2018.pdf) | the Keminmaa article in full (pp. 40–58), including the inventory discussion and conclusions | ~30 roof/ceiling/floor marks; cut before assembly; oblique and upside down; read as work-duty deliveries, with one possible `hannunvaakuna` ward; broad type range |
| S2256-82 | Ilari Aalto, "Avain, kirves, risti ja tähti – Tiilentekijöiden merkkejä keskiajan Turusta", *SKAS* 3–4/2014, 3–10 — [PDF](https://www.skas.fi/wp-content/uploads/2018/01/skas3_4_2014.pdf) | whole article | four-class scheme; five motifs on six bricks; Ekko's ~13,000-mark corpus with type frequencies and 62% letters/monograms |
| S2256-83 | Audun Dybdahl & Eivind Falk, [`primstav`, Store norske leksikon](https://snl.no/primstav) | whole entry incl. the mark-day table | notch per day, extra every seventh; ~55 symbol days; 319-staff survey; saint attributes; golden number + Sunday letter; 1300s–1800s; 1700 calendar shift |
| S2256-84 | [`Runstav`, sv.wikipedia](https://sv.wikipedia.org/wiki/Runstav) | whole article | three rows; 16+3 runes; 7 day-runes × 52; feast symbols; the reader's two rules; 1630 parish survey; 1690 teaching; 1753 end; Norwegian notches-only primstav; Worm's 1626 claim |
| S2256-85 | [`Hausmarke`, Deutsches Rechtswörterbuch](https://drw-www.adw.uni-heidelberg.de/drw-cgi/zeige?index=lemmata&term=Hausmarke) | whole entry incl. dated citations | "Zeichen für Haus und Hofstelle" unchanged through owners; citations 1583–1713 for equipment, masters' pieces, sealed acts and illiterate confirmation |
| S2256-86 | *Esivanhempien puu* (Taivaannaula), 188 pp. — [PDF](https://www.taivaannaula.org/esivanhempien_puu.pdf) | the karsikko and sacred-tree chapters (pp. 88–92 and neighbouring sections) | karsikko as tree/grove/board; cross per funeral; name and years carved when bare; board moved to a wall; clan karsikko (Hornborg); offerings |
| S2256-87 | [`bomärke`, Svenska Akademiens ordbok](https://www.saob.se/artikel/?unik=B_3723-0176.4f1X&pz=3) (published 1918) | whole entry | farm vs personal marks; 1531–1916 citations; illiterate signature and confirmation; eldest brother takes the father's mark on division; rune and occupational derivation noted |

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

| F2256-26 | S2256-32, -41, -36, -54, -53 | Meaning is fixed by function and placement, not by form: "ainoastaan funktio, ei muoto, erottaa" a maker's mark from a delivery mark (S2256-32); a karsikko became a memorial when its board moved from the funeral route to the yard wall (S2256-41); apotropaic marks sit at openings and are read by the demon (S2256-36); a Karelian tree mark can be a path start, a clan boundary, a fishing spot or a grave sign, and only documents decide which (S2256-54, -53). | A shape inventory cannot determine a reading. Any "these shapes are a system" claim must state what each placement means; the record states none. |
| F2256-27 | S2256-39, -38, -35, -36, -26, -50 | Letters and numbers enter marks only as components or abbreviations: rune elements spelling the owner's name or initials (S2256-39); Latin letters, numbers, crosses and stars as fixed mark types (S2256-38, -39); VV read as *Virgo Virginum* (S2256-36); υγιεια on the pentagram's tips in any order and either direction (S2256-35); the m-rune naming Maria by its sound value (S2256-26); the swastika as a "letter" only in another script (S2256-50). | A mark can contain letters without being a text. The record's shapes could hide an abbreviation channel; that channel would be initials or a fixed word, not a stream. |
| F2256-28 | S2256-46, -47, -48, -69, -63, -62 | The reindeer earmark has named cuts, a fixed reading order (right ear, tip to base; main cuts then minor), a spoken recitation, a register and about 12,000 combinations; the Icelandic sheep mark has 63 named patterns read from behind the animal; Norway registers unique marks approved by a regional committee. The anthropologist's summary: the practice is "highly situated" and formalising it made it database-dependent and useless to herders (S2256-62). | A complete slot grammar is compatible with identity marking alone. A grammar in the panels would be evidence of an identity system, not of writing; only a decode or an attested reading convention makes it a script. |
| F2256-29 | S2256-81 | About thirty marks survive in the Keminmaa church roof, ceiling and floor; they were cut before assembly, several sit oblique and one upside down, others are hidden or cut away; the authors read them as probable work-duty delivery marks and find only one possible ritual `hannunvaakuna`. Their heading asks whether they express identity or work duty, and the article does not close the question. | A well-provenanced, dated, placed corpus can still leave a mark's function open. Provenance and placement narrow the reading but do not replace the lost convention. |
| F2256-30 | S2256-82 | Ekko's corpus of about 13,000 marks is 62% Latin letters and monograms; the pictorial types are heavily skewed (key 0.36%, axe 0.14%, pentagon 0.53%, crosses 11.30%), and the six Aboa Vetus brick marks carry five motifs. | The largest Finnish corpus is dominated by initials and has a skewed type profile — the end-state of a mark tradition, not a flat inventory. Frequency shape is therefore a usable discriminator (I2256-1). |
| F2256-31 | S2256-83 | The primstav marks every day with a notch or stroke and every seventh day with an extra mark; a survey of 319 staves found about 55 symbol days per staff, each an attribute of a saint; reading requires the year's golden number and Sunday letter; Norwegian use runs from about 1300 to 1800, and the 1700 calendar shift made the staff hard to use. | A calendar is a bounded inventory of roughly a few dozen signs, each bound to a recurring slot, with an explicit rule for the extra/leap case. That is the opposite of an evenly used, unbound inventory. |
| F2256-32 | S2256-84 | The Swedish rune staff has three rows: sixteen younger runes plus three added ones for the golden numbers, the seven day-runes repeated fifty-two times, and feast-day symbols; a 1630 royal memorial counted staves parish by parish (14, 22 and 55 in the named cases), a 1690 booklet taught the reading, and the 1753 reform ended it. Norwegian staves carry notches without runes; Ole Worm's 1626 claim of Danish origin is a priority dispute. | The convention is transmitted by teaching, survey and register; the object survives only while the rule is taught. A rune-shaped object can carry no runes at all and still be the same instrument. |
| F2256-33 | S2256-85 | The legal dictionary defines `Hausmarke` as a fixed sign of house and homestead that does not change when the owner changes, and cites 1583 Leiden (fire equipment marked with the household mark), 1594 Kulm (each master marks his piece), 1608 Brandenburg (sealed, signed and marked) and 1713 Trier (an illiterate person confirms with the house mark). | The mark is a legal person's signature that inheres in the house; its attestation chain is documentary and dated, exactly the kind of evidence the panels lack. |
| F2256-34 | S2256-86 | The karsikko may be a tree, a grove or a board: a cross is carved for each funeral, the dead person's name and years are carved when the tree is bare, and the carved board can be moved to a wall and still be called the karsikko; Karelian funeral-road trees are `ristipetäjiä`; Hornborg held that each clan had its own karsikko, and offerings were made there. | This is a record kept by accretion, one entry per death, addressed to the returning dead. Accretion gives order by time of addition, not a reading direction, and the place carries the address. |
| F2256-35 | S2256-87 | SAOB's 1918 entry gives the same rule over four centuries of citations: `bomärke` is the sign of a farm or of a person's property, used by an illiterate instead of a name or to confirm another's writing and by a literate person beside the name; when a `bo` is divided "tar vanligen äldste brodern faderns bomärke"; forms are often derived "dels från runorna, dels från yrken eller lokala egenheter". | The dictionary's own dated citations (1531–1916) show a name-substitute with an inheritance rule; the rune resemblance is a derived form, not evidence of reading. |

*Extensions to earlier rows from this continuation, each with its source added rather than a new row:* F2256-1 also
rests on S2256-45 (the Old Swedish *grīma* etymology, "halter; mark in wood"); F2256-3 and F2256-4 on S2256-39, -51, -56
and -67 (farm mark fixed through owners; sons add a stroke; the Erkkilä farm's three-way division and its 1663–1787 court
record); F2256-6 and F2256-8 on S2256-43, -51 and -67 (the Pelo marks dated 1759/1840/1892; the parish collection of valid
marks; the Erkkilä court record); F2256-7 on S2256-32, -59 and -61 (Keminmaa timber deliveries; floating marks approved
by the association's board and read at sorting); F2256-9 on S2256-32 and -33 (few strokes, repeated across buildings,
rarely letters); F2256-11 and F2256-12 on S2256-26, -39 and -51 (fixed types and rank order; orientation fixed by a crown
or a base, not by the figure); F2256-19 on S2256-32 and -53 (each carver's `kuvio` varies; the signs have no names beyond
"mark", "notch", "cross"); F2256-24 on S2256-37, -52, -55 and -57 (owner's mark, seal substitute, merchant mark for goods
and documents); F2256-25 on S2256-40 and -32 (tally notches encode amounts; Danish roof numerations give order and
position); F2256-18 on S2256-50 (the same figure is a letter in one culture and a reservation mark in another). These
extensions were checked against the bodies and do not change the earlier wording. F2256-19 additionally rests on S2256-72
(the name "hex sign" is a 20th-century coinage laid over an older painted repertoire, which is the clearest case read here
of an outsider's name inventing a semantic frame) and on S2256-71 (tamgas are studied by comparing collections, not by
reading them).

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

| I2256-13 | **Placement semantics before shape semantics.** The Finnish building record says only function, not form, separates mark kinds, and the same figure changes function when moved (a karsikko board becomes a memorial on the yard wall). Ask whether the record's published placement facts (paired sides, edges, openings, suppression conditions) can carry the meaning that the shapes are being asked to carry. | A mark reading requires at least one shape whose function changes with placement; a text reading requires meaning to be position-independent for the same symbol. Finding no placement semantics is a negative result about the mark analogy, not about the panels being a cipher. | 1 h, reading only |
| I2256-14 | **Contained-letter census.** In every system read here, letters inside a mark are initials, a monogram or a fixed word, and their order or direction may vary without changing the mark. If the panels use that channel, a small subset of shapes should behave like initials: recurring in short fixed groups, order-free, with the group's identity surviving reordering. | An abbreviation channel predicts short recurrent groups and no long-range positional order; a text predicts long-range positional regularities and a wider inventory. A null is needed for "short group". | 1–2 h, naming-free |
| I2256-15 | **The split-record (tally) test.** A split tally is verified by physical fit, not by reading; its two halves are the same record and any difference is material noise. The panels' aligned windows are the only published relation of that kind. Ask whether the aligned pairs' differences are unsystematic (tally) or systematic (text). | A tally reading predicts the aligned pairs' differences to be noise; a text predicts them to be meaningful. Needs a declared null and a stated direction; do not run here. | 1 h, with null |
| I2256-16 | **Bounded-inventory calendar census.** A calendar staff is not a flat inventory: it has a bounded set of symbol days (about 55 in the Norwegian survey), each tied to a recurring slot, with an explicit rule for the extra or leap case. Ask whether the published inventory has that shape: a few dozen types, each bound to a slot, with one sign per slot. | Calendar-like predicts a bounded inventory with slot-bound reuse and a rule for the extra day; a text predicts a wider, more even inventory with no one-sign-per-slot constraint. A mismatch is a negative about the calendar analogy, not about the panels being a cipher. | 1 h, reading/desk only |
| I2256-17 | **Transmission-trace bookkeeping.** Every inherited system read here is transmitted by something external: a parish survey (1630), a teaching booklet (1690), a legal formula with dated citations (DRW 1583–1713), a parish collection of valid marks, or a living community that still recognises the stock. Ask which of these traces the record has. | If the panels are an inherited marking system, there should be a register, a survey, a teaching text or a community that recognises the stock; absent all four, the inherited-system claim loses its usual support and a designed set becomes the simpler hypothesis. | 30 min, bookkeeping |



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

| 2026-12-02 | Kielitoimiston sanakirja, entries `puumerkki`, `riimu` | `https://www.kielitoimistonsanakirja.fi/puumerkki`, `.../riimu`; API `.../api/search/api/v1/search?keyword=…` | The site is a JS app; the API answered **401 Authentication Error** for every endpoint tried. No anonymous session was created, because the record forbids logins. The Wiktionary bodies (S2256-2, -5, -45) stand in. **Retried 14:26Z:** the host now resolves and the page returns a 3,173-byte app shell, but the API still returns 401; no body. |
| 2026-12-02 | fi.wiktionary `puumerkki` | `https://fi.wiktionary.org/wiki/puumerkki` | **No such page** (404); only `Puumerkki`/`PUUMERKKI` suggestions. |
| 2026-12-02 | Historic England, "What are witches' marks?" and "Types of marks" | `https://historicengland.org.uk/whats-new/features/discovering-witches-marks/…` | **403** to this client; the National Trust body (S2256-36) was read instead. |
| 2026-12-02 | *The Guardian*, "No evidence for 'witches' marks' claims…" (9.7.2026) | `https://www.theguardian.com/culture/2026/jul/09/…` | **403**; the sceptical position is documented from Skånberg's own summary of Rehnberg (S2256-26). |
| 2026-12-02 | Ilari Aalto, "A key, an axe and a gridiron" (2018) | academia.edu record | **403**; the 2023 article (S2256-32) summarises the same brickmark work with counts. |
| 2026-12-02 | Aalto's dissertation *Shattered and scattered pasts* | `utupub.fi/bitstreams/…/download` | **403**; not read. |
| 2026-12-02 | British Museum, runic calendar object H_1869-0828-1 | `britishmuseum.org/collection/object/…` | **403**; the Norwegian primstav body (S2256-23) and the object record (S2256-44) cover the class. |
| 2026-12-02 | *Norwegian American*, "The calendar that once ruled Norway" | `norwegianamerican.com/…` | **403** ("Access Denied"); not read. |
| 2026-12-02 | Sulo Haltsonen, *Suomalaisista taikamerkeistä* (1936) | `fennougrica.kansalliskirjasto.fi/handle/10024/89795` | **403**; the 1921 Sirelius chapter (S2256-50) and Kouvola's essay (S2256-49) cover the practice. |
| 2026-12-02 | Salakirjat, live copy of "Taikamerkit ja varausmerkit" | `salakirjat.net/files/…` | JS client challenge; read through the Wayback copy (S2256-50). |
| 2026-12-02 | Finlex, *Poronhoitoasetus* 883/1990 | `finlex.fi/fi/lainsaadanto/saadoskokoelma/1990/883` | JS shell, no statute text in the body; the Paliskunnat pages quote the decree's cut list and register rules (S2256-46, -47). |
| 2026-12-02 | *Medievalists.net*, "Primstav and Apocalypse" (thesis abstract) | `medievalists.net/2014/05/…` | Abstract only; the thesis itself was not reached, so nothing is counted. |
| 2026-12-02 | Karelian Wikipedia `Karsikko`; Karjalan kulttuuri search | `krl.wikipedia.org`, `karjalankulttuuri.fi` | Host did not resolve / no page; not read. |
| 2026-12-02 | Kotus dialect and Old Written Finnish dictionaries, `puumerkki` / `riimu` | `https://sms.kotus.fi/?s=puumerkki`, `https://vks.kotus.fi/?s=puumerkki`, `https://kaino.kotus.fi/sms/` | The two Kotus subdomains **did not resolve**; `kaino.kotus.fi` returned **403** to this client. No body reached, so no row. |
| 2026-12-02 | Journal.fi (Suomen Museo, SKAS) article search for `puumerkki` | `journal.fi/suomenmuseo/search`, `journal.fi/skas/search` | Bot wall ("Making sure you're not a bot"); no article list reached. The two SKAS articles were reached directly from the society's own PDF uploads (S2256-81, -82). |
| 2026-12-02 | fi.wikipedia `Karsikko` (continuation 3) | `https://fi.wikipedia.org/wiki/Karsikko` | **Disambiguation page**, not a body: its only article link is `Karsikko (mytologia)`, already read as S2256-10; the rest are place names and a surname. Nothing new to read. |



## What was not done

No test, script, count, comparison, score, fit, simulation or decode was run; no Eye input file was opened, hashed or
searched; nothing was evaluated at 83, at 1,027, at the window lengths or at the panel counts; no key was proposed; no
family was excluded. No web page, PDF or long file was printed whole: every body was saved under the ignored
`generated/gather_2256/` and read there with `grep`, `sed -n` and `pymupdf`, at most about 8 KB per look.

## Plain summary

I read the Finnish and Karelian marking systems — farm and house marks, runic calendar staffs, protective signs, reindeer
earmarks and floating-timber marks — to see what a mark actually encoded and whether any of these traditions treats a mark
as a letter, and nothing was decrypted, scored or measured. The answer is that the marks encode a name, a date, a ward or
an owner: a house mark says which farm owns a thing, a staff mark says which day and moon it is, a karsikko says a death
happened here and the dead should stop, and an earmark says whose reindeer it is, while the only place a mark acts as a
letter is when a rune's initial or a Latin abbreviation names a saint or a phrase inside a fixed slot. Four findings
sharpen this: meaning is fixed by where a mark sits and what job it does, not by its shape — the same cut figure can be a
delivery mark, a signature or a ward — a parish's own roof marks can still be read two ways by their editors, even a full
grammar with named cuts, a fixed reading order and a register still spells an owner rather than a text, and the largest
Finnish corpus ends as 62% initials. Every system also turned out to be orientation-free, or orientation-fixed only by
an external convention, and to vary by a single added stroke, which is the opposite of how a script behaves, and the
argument over whether the shapes carry meaning has stayed unresolved for a century and a half even with tens of thousands
of dated examples. Nothing readable appeared, and none was expected; the next useful step is to write down, before any
further shape talk, which of the four kinds of evidence those systems needed the record actually has.

## Receipts

`results/gather_2256_20261202/` holds `fetches.tsv` (the first sitting, 52 rows), `fetches_cont.tsv` (continuation 1, 67
rows), `fetches_cont2.tsv` (continuation 2, 7 rows) and `fetches_cont3.tsv` (continuation 3, 2 route checks), one row per
fetch with URL, HTTP status, bytes and SHA-256 of the saved body, plus a README with the exact commands, the Python and
`pymupdf` versions and the file sizes, so every body can be re-fetched and checked. The fetched bodies themselves stay in
the ignored `generated/gather_2256/` (about 145 MB after continuation 2). Rows with 403/401/404/000 are kept deliberately:
they are the refusals listed under "Found, not read", and their saved bodies are the provider's error page. No PDF or page
was printed whole into the conversation; every body was read from the saved copy with `grep`, `sed -n` and `pymupdf`, at
most about 8 KB per look.
