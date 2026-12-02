# Check of GATHER_2199 (Codex checker, GPT-6, 2026-12-02T14:21:54–14:33:49 UTC)

## Summary

The note is reliable on the Finnish epic, recorded oral variants, and the early game files. I confirmed 64 of its 67 Information rows.
The Harva transcription dates Perttunen’s song to 1843 in one passage and 1834 in two others. The SKVR record gives 1834.
The date 1821 belongs to the underlying Kettuńe record. The digital edition gives no date for the surviving copy.
The runo 50 commentary reads Väinämöinen’s return and the end of the epic allegorically. It gives no specific allegorical reading of the new Sampo.
The build files confirm the early base localization, the orb-indexed English strings, and the underground ending callbacks. They leave the lore sheet’s intended references open.
There are no glyph ideas to score. Three Information rows largely repeat findings made elsewhere in the note.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 67 | 67 | 64 | 3 | 0 | 0 | 0 | 2 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | --- |
| Sources | 49 | 49 | One repeated asset within S2199-21 and two disclosed reuses of earlier source bodies in S2199-4 and S2199-6. All 49 rows had verifiable content. |

## Information items

The source IDs refer to the links in [GATHER_2199](../gather/GATHER_2199.md#sources). **ALREADY KNOWN** marks overlapping claims within a row. The dated archival attestations in those rows add evidence.

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2199-1 | Forging, three mills and roots | CONFIRMED | S2199-1, runo 10, lines 407–432. The smith sees the object taking shape in parallel phrases, including “näki sammon syntyväksi”. The three mills follow at 414–416 and the locks and roots at 425–432. |
| F2199-2 | Removing the Sampo | CONFIRMED | S2199-1, runo 42, lines 25–164. Väinämöinen takes the ox and plough, “sillä kynti sammon juuret”. The poem names all three as they take the Sampo to the boat after the failed negotiation and sleeping spell. |
| F2199-3 | Breakup at sea | CONFIRMED | S2199-1, runo 43, lines 259–300 and 385–399. “siinä sai muruiksi sampo” follows Louhi tipping it into the water. Large pieces sink and Väinämöinen later collects pieces on the shore. |
| F2199-4 | Holmberg’s 1918 interpretation | CONFIRMED | S2199-2, item 9 of the interpretation list, credits Uno Holmberg (1918) with “maailmanpatsas, huipentuen pohjantähteen”. The page credits the 1999 Anttonen–Kuusi volume. |
| F2199-5 | Ateneum’s explanation of the 1896 painting | CONFIRMED | S2199-3, gallery 3.10, captions the 1896 Turku Art Museum work and calls the Sampo or kirjokansi a “taianomainen mylly” in its account of the struggle. |
| F2199-6 | Base text and initializer | CONFIRMED · ALREADY KNOWN | S2199-4, XML lines 2–16 and 30–35 and general CSV rows 164–165, gives the two base strings. The pinned initializer writes the numbered keys when the components exist. The early internal name and orb-based selection were already recorded in [F2170-2](../gather/GATHER_2170.md#information) and [Lore Clues](../LORE_CLUES.md#exact-october-assets). |
| F2199-7 | Pickup and boss activation | CONFIRMED | S2199-4, item XML line 25 and pickup Lua lines 4–56. The callback requests the pickup sound and, after checking the relevant entities, sets `fight_player = true` after the pacifist branch. It enables components and marks the centipede active. |
| F2199-8 | Parpola’s boundary-stone gloss | CONFIRMED | S2199-5, printed pp. 174–175. Parpola gives “sammas, genetiivi sampaan” with the boundary-stone gloss and names earlier world-pillar work. His sky-prop parallels are `taivaanpönkkä` and `taivaantönkkä`. |
| F2199-9 | Underground ending across three builds | CONFIRMED | S2199-6, 2019 lines 30–47, 2020 lines 173–205 and 2021 lines 179–211. All three load `sampo_working.xml` and kill the current entity. The 2020 gold effect is gated by `orb_count ~= 12` and the 2021 effect by `orb_count ~= ORB_COUNT_IN_WORLD`. |
| F2199-10 | 1895 woodcut and 1896 painting | CONFIRMED | S2199-7 gives A I 759:1, “valmistusaika 1895” and “tekniikka: puupiirros”. S2199-3 identifies the 1896 Turku work. |
| F2199-11 | Harva’s sky peg and sky prop | CONFIRMED | S2199-8, section on the pole supporting the sky. “taivaan tappiin asti” is an Ulvila expression in his account of the North Star. He lists `taivaanpönkkä` among idioms he reads as traces of the sky-support image. |
| F2199-12 | Bargain, prosperity and Louhi’s response | CONFIRMED | S2199-1, runo 7 lines 311–329 contains “Taiatko takoa sammon” and Väinämöinen’s offer to send Ilmarinen. Runo 38 around lines 300–311 describes Pohjola’s grinding Sampo. Runo 45 opens with Louhi hearing of Kalevala’s prosperity from the pieces. |
| F2199-13 | Numbered English localization rows | CONFIRMED · ALREADY KNOWN | S2199-9, rows 67 and 70 in September 2019 and 316 and 319 in July 2020, has `item_mcguffin_12,Sampo` and `itemdesc_mcguffin_13,You have completed the Work`. The selection rule and the English slot-13 description were already in [Dev Statements](../DEV_STATEMENTS.md#local-implementation-continuation--october-10), [Ideas](../IDEAS.md) under the October 12 description extraction, and [S2159-70](../gather/GATHER_2159.md#sources). These snapshots date that wording and attest the name at slot 12. |
| F2199-14 | Gold-effect callback chain | CONFIRMED | S2199-10, gold-effect XML lines 108–112 and the `MagicConvertMaterialComponent` definition, plus S2199-4 normal-ending Lua. The removal hook runs the Lua script, which loads `midas_entities.xml` with `convert_entities="1"` and `to_material="gold_b2"`. |
| F2199-15 | Asiasanasto entries for sammas and kirjokansi | CONFIRMED | S2199-11, etymology and meanings. The modified Kotus entry gives “rajakivi; pylväs, patsas, paalu” and a question-marked loan. The separate meaning panel, marked “käännetty englannista”, gives the Sampo and a poetic name for the sky. |
| F2199-16 | SSA entry and competing etymologies | CONFIRMED | S2199-12, “SSA:n sana-artikkeli” and the next etymology table. “rajapyykki, rajakivi” has a southwestern Finnish qualifier, and the proposed loan is question-marked. |
| F2199-17 | Setälä’s gate reading | CONFIRMED | S2199-13, opening argument. In the 1897 article Setälä distinguishes the printed Sampo-as-kirjokansi from his proposed older use as “Pohjolan porttien kertosanana”. |
| F2199-18 | Setälä’s flying-Sammas argument | CONFIRMED | S2199-13 quotes Gottlund’s 1817 account as “Lensipä Sammas pilveen” and argues from it for an older flying creature. That chronology of interpretations belongs to Setälä’s argument. |
| F2199-19 | Harva’s star-setting reading | CONFIRMED | S2199-14, chapters on courtship and sky-forging. Harva reads decorating the cover as “taivaan tähdittämistä” and considers how the forging and courtship material became connected. |
| F2199-20 | Cover versus post in one fragment | CONFIRMED | S2199-14, “Sampo ja kirjokansi ryöstörunossa”, discussion of SKVR VII1 238. Harva expressly doubts whether the original form was “kirjokannen” or “kirjokannan” and compares local forms. |
| F2199-21 | Setälä’s 1921 reconsideration | CONFIRMED | S2199-14, the critique of Setälä’s interpretation, identifies his 1921 book and quotes “ei kuitenkaan todennäköisesti ole hyväksyttävä” about the flying creature. This verifies Harva’s report of the quotation. |
| F2199-22 | Oral ending with fragments going to sea | CONFIRMED | S2199-14 cites Martiska Karjalainen, I1 96, for “maa köyhä, meri pohatta”, then compares other endings. S2199-1, runo 43, has fragments on the shore. |
| F2199-23 | Harva’s account of Gottlund’s source | CONFIRMED | S2199-14, “Sampotarinan varhaisin muistiinpano”, names Maija Henrikintytär Turpeinen or Turpiainen, dates the telling to 30 August 1817 and publication to 1818. The two SKVR headers support the collection and publication distinction. |
| F2199-24 | 1817 Sammas narrative | CONFIRMED | S2199-15, SKVR VII5 Metsäs. 10, ends “Länsi pa Sammas pilvee” followed by the two toes, one to sea and one to land. |
| F2199-25 | 1818 printed Sammas variant | CONFIRMED | S2199-16, SKVR VII5 Metsäs. 10a, titles the record from Gottlund’s 1818 book, retains 1817 in collection metadata and reads “Lensipä Sammas pilwee”. |
| F2199-26 | Forge and plough in the 1825 performance | CONFIRMED | S2199-17, SKVR I1 79, lines 105–106 and 225–232. “Saatatko sampoa takuo” is paired with decorating the cover. The song later has “Sillä kynti sammon juuret”. |
| F2199-27 | Swedish note on the sinking | CONFIRMED | S2199-17, prose after line 322, says “sänkte sedan samppon i sjön” and adds that the water became richer. |
| F2199-28 | Grinding in Perttunen’s 1834 performance | CONFIRMED | S2199-18, SKVR I1 54, lines 165–167 pairs the new Sampo grinding with `Kirjok[ansi]` and reads “Jauho purnon puhtehessa”. |
| F2199-29 | Perttunen’s sword and lid ending | CONFIRMED | S2199-18, lines 383–401. Väinämöinen draws his sword, “Sillon sampuo murotti”, and the pieces reach the shore. Pohjon akka carries off the lid. In S2199-1, runo 43, Louhi spills the object from the boat. |
| F2199-30 | Date of Arhippa Perttunen’s record | PARTLY | The 1843 reading is real in S2199-14’s discussion of grinding. The same transcription gives 1834 in “Sammon takominen” and again in a passage explicitly citing I1 54. S2199-18’s header also gives 1834. This is an inconsistency within the Harva transcription as well as a mismatch with SKVR at one passage. |
| F2199-31 | Earlier vowel in Kannen | CONFIRMED | S2199-18, line 398 and note 16. The note sets off the earlier o with vertical bars and italicizes the replacement e. The displayed verse reads `Kannen`. |
| F2199-32 | Changed word in the forging passage | CONFIRMED | S2199-18, note 7, records the struck or replaced `kannant[aan]` and the resulting `kirjantaan`. The latter appears in the verse with the editorial note attached. |
| F2199-33 | Sampo and cover in Malini’s 1833 performance | CONFIRMED | S2199-19, SKVR I1 79a, lines 273–274, has “Hyvän sam̄on saatuosi” and “Kirjok[annen] tuotuosi”. S2199-14 explicitly discusses that pairing. The 1825 and 1833 headers name the same singer. |
| F2199-34 | Swedish explanation of sämpy | CONFIRMED | S2199-20, SKVR I1 64, prose after line 210. The stone grinds “salt och säd” and Väinämöinen sinks it. The header retains “Petri?” before the surname. |
| F2199-35 | Blue cog-like sprite and working animation | CONFIRMED | S2199-21. The two ordinary PNGs visually match the description and are byte-identical across the two manifests. The 2019 working sprite points to its own image and declares `loop="1"`. |
| F2199-36 | Kettunen’s leading questions | CONFIRMED | S2199-14, discussion of Vilhuinen’s account. Harva quotes Kettunen’s concern about prior questioning and “kysymykseni muoto”, and calls the report “epäluotettava”. |
| F2199-37 | Parpola’s Sanskrit correction | CONFIRMED | S2199-5, printed p. 177. Parpola says the critical apparatus gives `adhiṣṭhāna` for the mountain support and has no `skambha` in the relevant manuscripts, correcting Haavio’s citation. |
| F2199-38 | Apo on sidelined fairy-tale material | CONFIRMED | S2199-22, main text. “Sadut jäivät valitettavasti syrjään” introduces Apo’s critique of Setälä’s resolution. She discusses related scholarship and credits Tarkka with bringing the wonder-mill tale back into the discussion. |
| F2199-39 | Lönnrot’s allegorical interpretation | CONFIRMED | S2199-23, “Esine?” and “Vai sittenkin vertauskuva?” distinguish epic and oral traditions, trace Lönnrot’s early idol proposal, and give the later account of successive livelihoods. |
| F2199-40 | Apo’s chest, starry sky and grain vessel | CONFIRMED | S2199-24, printed p. 98, calls “koristeltuun arkkuun tai tähtitaivaaseen” the usual poetic referents and asks whether the grain-cleaning vessel and the song expression were associated. [Indexed publisher page](https://oa.finlit.fi/books/90/files/68c74a3d-a94e-4a36-aba6-cbedd7c0d266.pdf#page=99) |
| F2199-41 | Two 1899 fresco studies | CONFIRMED | S2199-25 gives D as the pavilion cupola sketch in gouache on paper and E as a full-scale partial composition in other media. Both are dated 1899. The quoted pavilion wording is D’s catalogue title. [A I 654 D](https://www.finna.fi/Record/kansallisgalleria.DE1863C6AD049E7FBC9C5F9B58F1F851) · [A I 654 E](https://www.finna.fi/Record/kansallisgalleria.0B44B86245BC163E2028CBFA4AD52F6A) |
| F2199-42 | Three mills in Europaeus’s 1845 record | CONFIRMED | S2199-26, commentary for lines 409–422, quotes “Laai laitah jauhomylly” from I1 34 and says Lönnrot added the description to the New Kalevala. |
| F2199-43 | Rejected forge products from another song | CONFIRMED | S2199-26, commentary at the forging sequence. It attributes the extended description of other objects and an animal emerging from the fire to the “Kultaneito-runosta”. |
| F2199-44 | Roots borrowed from another Malinen song | CONFIRMED | S2199-27, commentary on lines 1–32. Sykäri says Lönnrot supplemented the roots from a second Ontrei Malinen song and quotes the dead Vipunen’s three roots in I1 412. |
| F2199-45 | Sampo’s capitalization | CONFIRMED | S2199-30, cultural-historical comment on lines 39–42, says “tulkittu yleisnimeksi”, notes common proper-name use, and describes Lönnrot’s lowercase spelling and name index. |
| F2199-46 | The negotiation was added | CONFIRMED | S2199-30, folkloristic comment on lines 25–64. “Lönnrot on lisännyt pitkän dialogin” refers to the negotiation already in the 1833 proto-epic. The commentary contrasts arrival followed by putting Pohjola to sleep in Malinen’s song. |
| F2199-47 | Louhi’s name in epic and sources | CONFIRMED | S2199-31, comment on lines 143–166. Saarelainen says the singers did not use Louhi in their Sampo songs and that the name “esiintyi muissa yhteyksissä”. |
| F2199-48 | Europaeus text and the editorial note | CONFIRMED | S2199-32, SKVR I1 34, has four verse lines and repeats them in normalized form. The transcription prints `L[aai]` and attaches “Sic! Nähtävästi kynänerehdys” to the salt-mill line. |
| F2199-49 | Completion and storage in the Kettuńe record | PARTLY | S2199-33, lines 37–43 and 55–58, confirms the finished Sampo, appeased maiden and storage in and removal from the locked hill. Use “copy of a record dated 23 January 1821” in place of “this 1821 transcription”. Note 1 identifies an unknown copyist and attributes additions and changes to Keckman. |
| F2199-50 | Boat and gate interpretation | CONFIRMED | S2199-34, SKVR VII1 679, embeds Europaeus’s letter of 19 July 1845 in its header. He gives “Sampo = laiva” based also on Sissonen’s explanation and glosses kirjokansi as “portti”. The verse and editorial notes are separately marked. |
| F2199-51 | Nuppi as a finial | CONFIRMED | S2199-35, meanings panel, lists a small rounded protuberance often at the end of an object and uses “lipputangon nuppi” as the example. |
| F2199-52 | Sampo in two 1849 appendices | CONFIRMED | S2199-36, the names index, opens its Sampo entry with references 1:45 and 1:47. S2199-37, the unusual-words index, prints “Sampo 1: 45.” |
| F2199-53 | A new Sampo and the final-runo allegory | PARTLY | S2199-1, runo 50 line 495, does say “uuen sammon saattajaksi”. S2199-38 interprets the promised return through a Christ-figure parallel and reads the ending as a transition to the Christian era. It leaves the new Sampo itself without a specific allegorical gloss. |
| F2199-54 | Different return-voyage singers | CONFIRMED | S2199-40, runo 23, lines 122–137, has Väinämöinen sing, the crane cry out and Pohjola wake. S2199-1, runo 42 around lines 269–310, gives the song to Lemminkäinen, as the S2199-30 comment on 269–292 explains. |
| F2199-55 | Kirjokansi as a chest lid | CONFIRMED | S2199-41, runo 5, lines 182–205, uses “Kimahutti kirjokannen” when a chest is opened and belts and skirts are found. The word appears again in the later request to forge the Sampo. |
| F2199-56 | Kotus on sammas and sammakko | CONFIRMED | S2199-42 distinguishes the mouth-disease word and the word meaning pillar, statue or post. It calls the proposed frog connection “hyvin epävarman” and says the pillar word might derive from Sampo. |
| F2199-57 | The chest of words in Perttunen’s verse | CONFIRMED | S2199-43, SKVR I3 1278, lines 19–22 has “Aukoan sanasen ark[un]”, separate `Kirjo kannen`, and “Ei sampo sanoja puutu”. The supplied ending of the chest word is bracketed. |
| F2199-58 | Oral verses and collector-facing glosses | CONFIRMED | S2199-44, printed p. 146, distinguishes interpretations offered to a collector from the “ambiguous and multifaceted image” in poetic expression and gives differing examples. [Indexed publisher PDF](https://oa.finlit.fi/books/61/files/16552eb5-c783-4f55-8085-6afbb9328fca.pdf#page=146) |
| F2199-59 | Riiko Kallio’s drawing | CONFIRMED | S2199-44, printed pp. 163–164. Tarkka describes the artist showing Kallio sketches and requesting drawings. Figure 1 dates the drawing to 1921 and says the lost original is represented by the Väisänen 1932 reproduction. [Indexed publisher page](https://oa.finlit.fi/books/61/files/16552eb5-c783-4f55-8085-6afbb9328fca.pdf#page=164) |
| F2199-60 | Harva’s pillar and Setälä’s star | CONFIRMED | S2199-45, especially printed p. 175. Anttonen contrasts the pillar and its cult replica with Setälä’s 1932 view that the Sampo was the North Star to which the pillar was attached. [Indexed publisher page](https://oa.finlit.fi/books/61/files/16552eb5-c783-4f55-8085-6afbb9328fca.pdf#page=175) |
| F2199-61 | Thunder-instrument parallel | CONFIRMED | S2199-47, p. 238, says “does not necessarily follow” when discussing whether the thunder-instrument theft supplied a model for the Sampo theft. [Indexed chapter](https://www.academia.edu/3687105/Confluence_Continuity_and_Change_in_the_Evolution_of_Mythology_The_Case_of_the_Finno_Karelian_Sampo_Cycle) |
| F2199-62 | Kantele in the Turku painting | CONFIRMED | S2199-48, printed p. 12, identifies “toinen kertomuksen avainesine” as Väinämöinen’s kantele made from a pike’s jawbone. The same entry captions the 1896 work. |
| F2199-63 | Kirjokansi in a sky context | CONFIRMED | S2199-1, runo 47 around lines 109–111 has the spark pass through nine heavens and six covers. Runo 49 around lines 49–53 sets the proposed lights above the covers. S2199-40, runo 26 lines 54–57, gives the older spark wording. |
| F2199-64 | Fragments and sowing in the 1835 epic | CONFIRMED | S2199-40, runo 24, lines 1–14, begins with the discovery of “sampuen muruja”. Väinämöinen calls on Sampsa Pellerwoinen to go sow. |
| F2199-65 | Dictionary gloss for sampu | CONFIRMED | S2199-49, etymology panel, says “jonka on arveltu merkinneen” before the world pillar and North Star options and lists `sammas` among the variants. |
| F2199-66 | Lönnrot’s 1835 ordering method | CONFIRMED | S2199-41, preface, “Kahta olen järjestäessä nouattanut”. He follows what he observed the best singers doing, then relies on the subjects of the songs when their ordering does not help. |
| F2199-67 | Replacement birch kantele | CONFIRMED | S2199-1, runo 44 identifies the lost instrument as “hauinluista soittoansa” during the failed dredging and later says “koivun soitoksi kuvasi” as he makes the replacement. |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | None | — | The Ideas table contains a placeholder declaring no proposal. | — | — | — |

## Sources spot-check

I checked S2199-1 through S2199-49, opening the cited source content or an indexed copy of that content. Passage matches and the [reading receipt](../../results/gather_2199_20261130/CHECKPOINT.md) make the claimed routes plausible. The receipt cannot verify how closely complete poems or chapters were read.

| Sources | Independent check |
| --- | --- |
| S2199-1–3 | All 18 S2199-1 SKS URLs opened with the expected index or runo titles. S2199-2 had the attributed interpretation list and S2199-3 had the gallery 3.10 label. |
| S2199-4–6 | The pinned README and all three early files and general CSV in S2199-4 opened via GitHub’s raw rendering. The exact Helsinki PDF for S2199-5 opened, including pp. 175 and 177. All three pinned script files opened for S2199-6. S2199-4 explicitly reuses the 2019 general CSV from S2170-2. S2199-6 explicitly extends the passage already credited as S2192-4. |
| S2199-7–10 | S2199-7 returned a direct HTTP 403. The indexed [Finna object record](https://www.finna.fi/Record/kansallisgalleria.07931CC7D0F8DEB4CB276F26683142FC) yielded its accession, year and technique. S2199-8 contained Harva’s idioms and pillar section. Both S2199-9 CSVs and all three S2199-10 XML files opened at the pinned revision. |
| S2199-11–14 | Both S2199-11 dictionary pages and S2199-12’s reproduced SSA entry were accessible. The direct S2199-13 URL served a browser challenge, despite HTTP 200. Its [indexed page body](https://www.salakirjat.net/files/mika_on_sampo.html) had both cited passages. S2199-14 opened with the named chapters and the competing dates in the text. |
| S2199-15–20 | All six exact SKVR API documents opened with the expected records. S2199-17 and S2199-19 name the same singer in separate years. S2199-20 retains the singer’s question mark. |
| S2199-21–23 | Both sprite definitions and both images opened for S2199-21. The two manifest paths serve identical ordinary sprites. S2199-22 and S2199-23 opened with the quoted Sampo scholarship. |
| S2199-24–25 | The SKS PDF and both Finna URLs returned HTTP 403 directly. The publisher’s [indexed PDF passage](https://oa.finlit.fi/books/90/files/68c74a3d-a94e-4a36-aba6-cbedd7c0d266.pdf#page=99) and both actual catalogue records were available via the index. The displayed titles for the two studies differ. |
| S2199-26–31 | Each exact Avoin Kalevala API document opened with the listed poem and author credits. The current content in S2199-27 and S2199-29–31 includes scholarship later than the older publication metadata. |
| S2199-32–35 | The three SKVR API documents opened with the described variants and editorial notes. I counted four verse lines in I1 34 and 98 verse lines and 19 notes in I1 63a. S2199-35 gives the ordinary `nuppi` senses and modified Kotus attribution. |
| S2199-36–39 | Both Avoin Kalevala appendix APIs opened to the matching Sampo entries. S2199-38 had the credited commentary and 2024 citations. S2199-39 gave the curator’s abstract and the 2021 exhibition event dates. |
| S2199-40–43 | Both Gutenberg landing pages returned 503. The two cited GITenberg raw transcriptions opened with the relevant 1835 passages. S2199-42’s byline and metadata gave Ruppel, 11 November 2021 and 21 November 2024. The S2199-43 SKVR API record opened with the lines and their bracketed expansion. |
| S2199-44–47 | Direct requests for the publisher PDF, the Turku PDF and the Academia chapter returned 403. I checked the SKS indexed text for Tarkka and Anttonen, the [Turku indexed text for Hakamies](https://www.utupub.fi/bitstream/handle/10024/158920/Hakamies-Ilmarinen%20and%20Popular%20Techno-Utopian.pdf?isAllowed=y&sequence=1#page=14), and the [indexed Frog chapter](https://www.academia.edu/3687105/Confluence_Continuity_and_Change_in_the_Evolution_of_Mythology_The_Case_of_the_Finno_Karelian_Sampo_Cycle). S2199-44–46 share one publisher PDF URL with different page fragments and are distinct authored chapters. |
| S2199-48–49 | The Turku Art Museum PDF opened with the caption and kantele description at printed p. 12. The Asiasanasto entry opened with its modified Kotus attribution and tentative senses. |

No listed row consisted solely of a search results page. For rows with blocked direct access, the evidence came from the indexed source body or the cited mirror. A reused file or a separate reading range in that file adds no independent source body.

## Padding and counting

The note gives sequential IDs for 49 source rows and 67 Information rows, with no gaps or duplicate IDs and no separate total for those categories. The single Ideas placeholder agrees with zero proposals. The source count is a count of rows and several rows bundle multiple documents.

I counted three Information rows as padded when listed separately. F2199-25 repeats the flying Sammas passage and the 1818 date already covered in F2199-23–24, while identifying the separate printed witness. F2199-48 revisits the same short three-mill witness as F2199-42 and adds chiefly its editorial marks. F2199-52 repeats F2199-45’s name-index finding and adds the unusual-words index. I counted the qualified references to missing sheet provenance as caveats inside rows. The Aalto abstract’s lack of sheet attribution is disclosed outside the numbered Information table.

I merged overlaps in the [111 receipt intervals](../../results/gather_2199_20261130/CHECKPOINT.md) across the UTC date boundary. Their raw sum is 50:50 and their union is 50:23. From 01:01:21 to the 02:03:23 deadline there were 62:02 left, giving an upper bound of 1:52:25, short by 7:35. The earlier checkpoints also reproduce as 20:16 for the first 40 intervals and 46:16 through 00:49:56, with a ceiling of 1:59:43 at that latter checkpoint. These are elapsed intervals that include retrieval and writing.

I checked earlier gathering notes and the pre-2199 versions of Eye Facts, Dev Statements, Ideas, the research map and README for the distinctive names, label strings and script terms. The two marked Information rows contain the overlap found in that record. The separate lore-sheet attribution limits were already in [F2164-20](../gather/GATHER_2164.md#information), [GATHER_2168](../gather/GATHER_2168.md) and [GATHER_2180](../gather/GATHER_2180.md). The shortlist’s latest commit at the audited note’s revision, `79fb1c788`, converts from 2026-12-01 00:24:01 +02:00 to 2026-11-30 22:24:01 UTC, as claimed by calendar date.

CHECK_SUMMARY step=2199 info=67 confirmed=64 partly=3 wrong=0 unreachable=0 notfact=0 known=2 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=3
