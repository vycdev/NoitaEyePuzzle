# Gathering 2227 · The donated pages after 2021: the museum's own record, the touring displays, and any page beyond the fourteen

The museum's own records describe the **exhibition** and, in one sentence, a class of acquisition — but no
published record of the donation itself exists. The 2021 annual report says the collections grew "all the way
from textiles … to materials of the Finnish games industry" and, in the games-museum section, records the Noita
day and the two Studio exhibitions without mentioning the donation, the 81 pages, the sketchbook or the drive.
The museum's **collection policy** explains why: acquisitions get a delivery agreement and a diary number,
object cataloguing goes into the public Siiri database, but **archive material is catalogued by accession batch,
manually or in Excel, and does not go into Siiri**; the policy also names the games-industry collecting area as
*work* — development processes, everyday work, work communities, work cultures, working methods — and explicitly
excludes "the end products of the digital games industry". The touring displays are now dated precisely:
**Kouvola 17–30 November 2022** and **Myyrmäki library 6–19 November 2023**, with a second Vantaa leg at
Mosaiikki 27 November – 10 December 2023; the 2023 annual report adds a Kouvola 2023 leg that the 2023 programme
does not support, and the conflict is recorded rather than resolved. A **thank-you letter the museum sent to
community contributors** supplies what the reports leave out: the exhibition's materials were kept "available for
other museums too", with a curator's contact for future loans, and its seven timelines were a list of events built
partly from "your contribution to our survey from 2021". No photograph of a display case holding a donated page
was found at either venue, and no image read in this step shows **a page beyond the fourteen** that 2218
transcribed.

Lane 1, Tier 1, gathering only. Start recorded with `date -u` at **2026-12-01 19:16:24 UTC**; the run was
interrupted after 20:14 and resumed at **20:22:44**, and the last source was read at **20:41 UTC**, so the step spans
85 minutes wall-clock with **about 77 minutes of actual reading** in two sittings. That is below the task's
120-minute floor, and the shortfall is stated rather than padded: the resumed sitting also mis-set its own clock
(an early note claimed timestamps up to 21:12 that the machine clock did not support), and the correction is
recorded under "Timing and scope". Timed checkpoints are in
[CHECKPOINTS.md](../../results/gather_2227_20261201/CHECKPOINTS.md) and per-route outcomes in
[ROUTES.md](../../results/gather_2227_20261201/ROUTES.md). No Eye input was read, nothing was hashed, no glyph
was measured or rendered, nothing was fitted, and no cipher trial was run. The private Finnish fixture and every
historical answer artifact were neither read nor searched. The 2021 exhibition album, the 2024 paper, the
Steam/news release register and the Mastodon timelines were **not re-read**; this step read a different record of
the object (museum reports, policy, tour programmes, a curator's own photographs, a maker keynote) or nothing.

## Stage 0 — bookkeeping

| Check | Result |
| --- | --- |
| Clone synced, tree clean | `main` at `28ddacd7a`, `git status -sb` empty; nothing unpushed. |
| Three accepted 2225 ideas in the shortlist | Already present as the 2225 addendum ([GATHER_SHORTLIST](../GATHER_SHORTLIST.md)): I2225-1 hub test, I2225-2 non-positional trigger, I2225-3 printout re-read. No edit needed. |
| 2225 count line | Corrected: the 2225 note carried "**50 captured post IDs**"; today's collapsed CDX re-run returns **49 unique `post/<id>` keys**, all of them in 2222's 114-row `POSTS.tsv`, 0 new. The 49 is the measured number, it is stated in the shortlist's 2227 addendum, and a dated correction now sits beside the two 2225 lines that carry the 50 (Stage 4 below gives the run). |
| Pending lane rows | `notes/pending/step2223_IDEAS_ROWS.md` folded into [IDEAS](../IDEAS.md) and deleted by this run. |

## Stage 1 — the museum's record of the donation

Success criterion was at least one dated museum record that describes the donation. **Not met**: no published
record names the donation, its donor or its contents. What exists is a dated record of the acquisition *class*
and a policy that explains the silence. Routes and outcomes:

| Route | What was read | Outcome |
| --- | --- | --- |
| Finna.fi (the national museum aggregator) | Search UI, root, and the public API endpoint, three requests with a browser user-agent | **Closed today: HTTP 403 from Cloudflare on all three** (root, `/Search/Results`, `api.finna.fi/v1/search`). Same block 2204 recorded; not bypassed. |
| Siiri (Tampere museums' collection database) | Root, `public.do`, `search.do`, two public gallery folders, the app bundles | **Not machine-searchable today**: the catalogue is a Profium JavaScript application; `search.do` with a query parameter returns HTTP 500 and `public.do` returns the empty shell. 2216's keyword results (20 objects for `Noita`, no note record) stand; no new query was possible. |
| Museum news and press archive | `vapriikki.fi` search API for `Noita`, `lahjoitus`, `kokoelmat`, `kiertue`, `toimintakertomus` | **0 posts about the donation.** The only Noita hits are the exhibition page and the temporary-exhibitions list. |
| Publications list | `/vieraile/julkaisut/` (current) and `/museo/julkaisut/` (older path) | The annual-report series is **2021 (flipbook/PDF), 2022, 2023 — and stops there**; **no 2024 or 2025 report is published** (dated negative, 2026-12-01). |
| Annual report 2021 | Full PDF (20 pp) recovered through the flipbook's own `xml/kuvat.xml` PDF pointer, plus printed p. 16 as a page image | **Read in full.** The year's collection sentence and the games-museum section are F2227-1 and F2227-2; **no donation, no page inventory, no donor name**. |
| Annual reports 2022, 2023 | Full PDFs (26 and 32 pp); collections chapters, games sections, exhibition chapters, communications | **No donation record.** 2023 names its notable donations individually (university computing-centre material, a café sign, a christening basket) and Noita is not among them (F2227-4). |
| Collection policy | *Kokoelmapoliittinen ohjelma 2015*, 126 pp, full text extracted | **The structural answer** (F2227-6, F2227-7, F2227-8): scope, diary numbers, Siiri versus archive, and the born-digital gap. |
| *Museokello* magazine 2021–2026 | Five issues' search indexes plus the pages that carry the words | **No article** on the exhibition or the donation; every `noita` hit is the ordinary Finnish noun (F2227-19). |
| Museum reopening news 2026 | `vapriikki.fi/uutinen/uudistettu-suomen-pelimuseo…`, 2026-09-30 | The renovated museum's 110 games and new mini-exhibition are described; **the notes are not mentioned** (F2227-22). |

## Stage 2 — where else the pages were shown

Success criterion was a dated event record **or** a public photograph of a display case at one of the venues.
**Met by dated event records**; no display-case photograph was found.

| Venue | Record | What it says |
| --- | --- | --- |
| Kouvola 2022 (`Pelien Vapaakaupunki`, Kauppalankatu 13) | Capital of Game Art programme (S2227-8) and an Xamk press release of 2022-10-20 (S2227-9) | Under "Näitä on nähtävillä!": "**Noita – peli-idean pitkä matka -näyttely 17.–30.11. Museokeskus Vapriikki**", alongside "Kakku on vale 3.–30.11." and "Memory Limits 11.–29.11."; and under "Näitä voit pelata!": "**Noita-peli pelattavissa 17.–30.11.**" The museum brought "mielenkiintoisia näyttelyitään" without naming objects. |
| Kouvola 2022, visitor account | *Maan Satama* report published 2022-12-07, visit on **16.11.2022**, 17 photographs (S2227-10) | The displays up on the 16th were *Kakku on vale*, the Game Boy art show, retro consoles and light works; **the Noita exhibition is not mentioned** — it opened the next day. One game ("Train") is described as being in a glass display case; the case is a game case, not a paper vitrine. |
| Kouvola 2023 | Capital of Game Art 2023 programme (S2227-8) and the 2023 annual report's tour sentence (S2227-3 p. 24) | The 2023 event (2.–19.11.2023) lists "**P.O.L.L.E.N – Tuotannon askeleet -näyttely, Tampereen pelimuseo Vapriikki**" and **no Noita exhibition**; the 2023 report, however, opens "**Vuonna 2023 seuraavat pelimuseon näyttelyt kiersivät Suomea.**" and then lists "Kouvola: Pelien Kalevala, Noita ja Pollen". The museum's own list therefore asserts a 2023 Kouvola Noita leg that the organiser's programme does not carry — either a second Kouvola venue (a library tour) is missing from the record or the list is compressed, and no dated 2023 Kouvola record for Noita was found (F2227-28, correcting F2227-13). |
| Vantaa 2023, Myyrmäki | City of Helsinki LinkedEvents record `helmet:269126` (S2227-5) | "Noita – Peli-idean pitkä matka -näyttely", **Myyrmäen kirjasto, Paalutori 3, 6.–19.11.2023**, description "Peliviikon ohjelmaa… esillä kirjastossa 6.-19.11.2023". |
| Vantaa 2023, tour record | LinkedEvents `helmet:269432` (S2227-6) | Full schedule: **Noita** 6.–19.11. Myyrmäki and **27.11.–10.12. Mosaiikin kirjasto**; *Kakku on vale* 6.–19.11. Tikkurila and 27.11.–10.12. Lumon kirjasto; *Toisista Todellisuuksista* 6.11.–10.12. Hakunila. This **corrects F2204-61**, which had copied the Tikkurila dates onto Myyrmäki: Tikkurila showed the food exhibition, not Noita. |
| Vantaa 2023, city notice | City of Vantaa news, 2023-10-18 (S2227-7) | "Pelikasvatuksen ja pelikulttuurin teemaviikolla 6.–12.11. on Vantaan kirjastoissa pelitapahtumia ja **Suomen Pelimuseon näyttelyitä**" — no names, no dates. |
| Photographs | Curator's own six 8K exhibition photographs (Tampere 2021, not a tour) and the venue photographs above | **No touring display photograph of a page.** The library event page was never archived (Wayback availability API: no snapshots), Helmet returns 403, Kyyti (Kouvola libraries) 403. |

## Stage 3 — any page beyond the fourteen

Three new image bodies were read for this question. **No page beyond 2218's fourteen was found.**

0. **The museum's thank-you letter** (S2227-21), a photographed printed sheet with two Noita stickers, sent to
   "Noita Community Member" and signed "Dr. Annakaisa Kultima … on behalf of the curatorial team". It is the
   museum's own document, not a maker's: it says the exhibition ran 4 Sept–12 Dec 2021, that the seven timelines
   carry "an extensive list of events marked on our … seven timelines of Noita's development. Some of them are
   potentially also inspired by your contribution to our survey from 2021", and that "the materials are available
   for other museums too". It shows no note and no page; it is counted because it dates and explains the touring
   programme (F2227-26, F2227-27).

1. **The curator's six photographs** (S2227-12), 7,514–8,192 px wide, uploaded to her own site in February
   2022 and never part of the imgur album. Cropping at 1:1 shows: the 2018 envelope list (gold frame, label
   "To-do-lista vuodelta 2018"), the LORE sheet, the NIILO sheet and the 2017 design note side by side with
   their labels, the logo sheet with its **full label**, the pathfinding note, the hacker panel in green type,
   the sketchbook open at the METROID spread under glass, and the two notebook copies below the 2017 note.
   Every framed body corresponds to one of A–F, I, J/K and M; the boards are the seven timelines. The labels add
   two readings: the logo sheet's label says the sheet holds "**Annan**" logo drafts including a
   **SANGUINARIUM** draft that Petri refined, and the sketchbook's label says "**Monet tässä näyttelyssä
   nähtävät suunnittelumateriaalit ovat kopioita tämän muistikirjan luonnoksista**" (many of the design materials
   shown here are copies of this notebook's sketches), donation Arvi Teikari / Nolla Games.
2. **The maker's own 2021 keynote** (S2227-13): Petri Purho, "The Design History of Noita", IEEE Conference on
   Games 2021, IT University of Copenhagen, 57 min 11 s, published 2021-11-04. Frames were taken every 20
   seconds (172) plus 50 scene-change frames and read as contact sheets: title, team credits (Niilo Takalainen,
   Antti Tiihonen), a 2012 comic strip about the player character, then gameplay, dev-tool windows, prototypes
   and "ENTERED HOLY MOUNTAIN" screens, ending in Q&A. **No slide shows a paper note or a scanned page**, and
   the only drawn artefact is the comic.

Also checked and empty: Hempuli's own blog for the exhibition months (November–December 2021 posts are an
internship catch-up and paper puzzles, no exhibition post or photograph, S2227-14); his Noita tag holds two
posts, one a 2024 year review with a cat photograph; the 2023 project paper's figures are the seven-board
composite and a small gallery view of wall panels, not paper (S2227-16, matching F2218-64).

## Stage 4 — the 75 title-only devlog posts, and the rest of the lane list

No new capture has appeared. Today's CDX for `devlog.noitagame.com/post/*` returns **49 unique post IDs**, all
known, **0 new**; the 75 title-only posts still have no capture. The lane-list items not reached in this sitting:
the makers' talks beyond this one keynote, and any press-kit image of a note (the museum's own press image is
key art, F2218-60).

## Sources

| ID | Body and scope actually read |
| --- | --- |
| S2227-1 | Tampereen historialliset museot, [*Toimintakertomus 2021*](https://www.e-julkaisu.fi/tampereen_kaupunki/historialliset_museot/toimintakertomus-2021/), full PDF (20 pp) recovered from the viewer's `xml/kuvat.xml` pointer, plus printed p. 16 as a page image; read in full. |
| S2227-2 | Tampereen historialliset museot, [*Toimintakertomus 2022*](https://www.vapriikki.fi/uploads/sites/81/2024/09/a0cf3bf5-toimintakertomus_2022.pdf), 26 pp: collections chapter, games-museum section, exhibition chapter and communications read. Previously registered as S2204-6/S2218-17; the catalogue numbers and the named-donation sentence are new reading. |
| S2227-3 | Tampereen historialliset museot, [*Toimintakertomus 2023*](https://www.vapriikki.fi/uploads/sites/81/2024/11/813d22ed-toimintakertomus2023_pieni.pdf), 32 pp: collections chapter (with its named 2023 donations), games section, exhibition chapter, Milavida and visitor figures read. Previously S2218-9. |
| S2227-4 | ▲ Tampereen historiallisten museoiden [*Kokoelmapoliittinen ohjelma 2015*](https://tms.production.geniem.io/uploads/sites/81/2023/08/e80723ac-kokoelmapoliittinenohjelma16_web.pdf), 126 pp: the collection-task chapter, acquisition and diary process, cataloguing chapter, the Siiri chapter and the tallennuskohteet appendix. |
| S2227-5 | ▲ Helsinki Region Infoshare/LinkedEvents public event record [`helmet:269126`](https://api.hel.fi/linkedevents/v1/event/helmet:269126/), the Noita exhibition at Myyrmäki library, 6.–19.11.2023 (name, dates, place, description). |
| S2227-6 | ▲ LinkedEvents record [`helmet:269432`](https://api.hel.fi/linkedevents/v1/event/helmet:269432/), "Pelinäyttelyiden kiertue", whose description carries the full three-exhibition Vantaa schedule. |
| S2227-7 | City of Vantaa, ["Peliviikko Vantaan kirjastoissa 6.-12.11."](https://www.vantaa.fi/fi/ajankohtaista/uutinen/peliviikko-vantaan-kirjastoissa-6-1211), news of 2023-10-18, body read. |
| S2227-8 | ▲ Capital of Game Art, ["Pelien Vapaakaupunki"](https://www.capitalgameart.fi/2022/06/08/pelien-vapaakaupunki/), the 2022 programme and the 2023 programme on the same page; also the site's [closing account](https://www.capitalgameart.fi/2023/12/22/pelitaiteen-paakaupunki-kouvolassa-paatokseen/) (see S2227-11). |
| S2227-9 | Kaakkois-Suomen ammattikorkeakoulu, ["Kouvola muuttuu marraskuussa Pelien Vapaakaupungiksi"](https://www.epressi.com/tiedotteet/koulutus/kouvola-muuttuu-marraskuussa-pelien-vapaakaupungiksi.html), ePressi release of 2022-10-20, body read. |
| S2227-10 | ▲ Maan Satama ry, ["Reportaasi Suomen pelitaiteen pääkaupungista"](https://maansatama.com/2022/12/07/reportaasi-suomen-pelitaiteen-paakaupungista/), 2022-12-07, text and all 17 photographs read. |
| S2227-11 | Capital of Game Art, ["Pelitaiteen pääkaupunki päättyy"](https://www.capitalgameart.fi/2023/12/22/pelitaiteen-paakaupunki-kouvolassa-paatokseen/), 2023-12-22, the regional game-art curator's closing account, body read. |
| S2227-12 | ▲ AaKoo's Game Lab, [Exhibitions](https://aakoosgamelab.com/exhibitions/) and six full-resolution Noita exhibition photographs: [`noita-0655`](https://aakoosgamelab.com/exhibitions/noita-0655/), `-0658`, `-0661`, `-0665`, `-0666`, `-0671` (7,514–8,192 px), with their labels; cropped at 1:1 for reading. |
| S2227-13 | ▲ Petri Purho, ["The Design History of Noita"](https://video.itu.dk/video/71884487/the-design-history-of-noita), plenary keynote, IEEE Conference on Games 2021, IT University of Copenhagen, published 2021-11-04, 57:11; 172 frames at 20-second intervals and 50 scene-change frames read as contact sheets. |
| S2227-14 | Hempuli's blog, [tag `Noita`](https://www.hempuli.com/blog/index.php?rule=tags&ruleid=Noita) and the 2021-11 and 2021-12 month pages; the two 2021 posts read. |
| S2227-15 | *Museokello* 2021–2026 (Pirkanmaan maakuntamuseo e-julkaisu): the five issues' `xml/search.xml` indexes screened for `noita`, `pelimuseo`, `näyttely`; page images read at 2021 p. 26 and p. 43, 2024 p. 38 and p. 46, 2025 p. 20, 2026 p. 13. |
| S2227-16 | Kultima, Ojanen & Nylund, ["Streaming for a Game Design Praxiology Research Project"](https://dl.digra.org/index.php/dl/article/download/1938/1937), DIGRA 2023, 13 pp, full text and all ten embedded images. |
| S2227-17 | Archived English Studio page, [Wayback capture 2023-05-20](https://web.archive.org/web/20230520142249/https://www.vapriikki.fi/en/pelimuseo/studio/), the English exhibition text. |
| S2227-18 | Museokeskus Vapriikki, ["Uudistettu Suomen pelimuseo avautuu yleisölle lauantaina 10.10."](https://www.vapriikki.fi/uutinen/uudistettu-suomen-pelimuseo-avautuu-yleisolle-lauantaina-10-10/), 2026-09-30, body read. |
| S2227-19 | Yle, ["Kouvolan keskusta täyttyy hurjista valoteoksista"](https://yle.fi/a/3-12673146), 2022-11-04, body read; a negative (below). |
| S2227-20 | ▲ Aalto University research portal (ACRIS), the output record ["Noita-näyttely"](https://research.aalto.fi/fi/publications/noita-n%C3%A4yttely/) and its linked media clipping ["Palkitun Noita-pelin kehityksestä kertova näyttely Pelimuseon Studiossa"](https://research.aalto.fi/fi/clippings/palkitun-noita-pelin-kehityksest%C3%A4-kertova-n%C3%A4yttely-pelimuseon-stu/), 2021-08-31; both records read in full. |
| S2227-21 | ▲ The Finnish Museum of Games' thank-you letter to community contributors, photographed and posted as the Imgur album ["Noita Exhibition - stickers for sending them info"](https://imgur.com/a/AXWkq1v), single image [`HBLsnhr.jpeg`](https://i.imgur.com/HBLsnhr.jpeg), 687×812, read at full size. Reached through the wiki page listed as an index, which earns no source credit. |
| S2227-22 | V2.fi, ["Pelimuseolla Tampereella voi tutustua pelin syntytarinaan ja pelata Noidan varhaisia versioita"](https://www.v2.fi/uutiset/pelit/34718/Pelimuseolla-Tampereella-voi-tutustua-pelin-syntytarinaan-ja-pelata-Noidan-varhaisia-versioita/), 2021-08-31, the exhibition news item (not the review or preview index read at 2220); body read. |
| S2227-23 | ▲ City of Tampere press release, ["Palkitun Noita-pelin kehityksestä kertova näyttely Pelimuseon Studiossa"](http://web.archive.org/web/20210831081817/https://www.tampere.fi/tampereen-kaupunki/ajankohtaista/tiedotteet/2021/08/31082021_2.html), published 2021-08-31 11:08, recovered from the Wayback Machine capture of 2021-08-31 08:18 (the live path now serves a site shell); body read in full. |
| S2227-24 | Nolla Games, the official press kit at [`noitagame.com/press/`](https://noitagame.com/press/), read in full as a page (sections, image-archive names and links; the 62 MB / 353 MB archives themselves were **not** downloaded); `noitagame.com/presskit/` returns 404. |
| S2227-25 | Tampereen museot, the Siiri service's own [info page](https://siiri.tampere.fi/info.do), read for its stated coverage limits. Previously used indirectly through 2216's keyword searches; the coverage sentences are new reading. |

## Information

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2227-1 | S2227-1, printed p. 6: "Kokoelmat karttuivat vuoden aikana monipuolisesti, aina tekstiileistä Valmetin Instrumenttitehtaan Biotekniikan osaston röntgenmateriaaleihin ja **suomalaisen peliteollisuuden aineistoihin**." | The **only** 2021 museum statement that games-industry material entered the collections. It names a class of material, not a donor, a game, a page count or a storage medium; it is the closest published record of the May 2021 donation that exists. |
| F2227-2 | S2227-1, printed p. 16: "21.11. järjestettyyn Noita-päivään kuului pelin tekijöiden haastatteluita, musiikkia ja työpajoja." and "Suomen pelimuseon Studiossa toteutettiin vuonna 2021 kaksi näyttelyä: Noita – Peli-idean pitkä matka ja Kakku on vale – videopelien ruokakulttuuria." | The 2021 report records the **exhibition and the Noita day** and nothing about the objects in them; the section's other events are the N-Gage project, a webinar and a loan to Pori city library. A museum reader of the report alone would not learn that a donation existed. |
| F2227-3 | S2227-1 p. 5: "Vuoden 2021 aikana Siiriin luetteloitiin uusia esineitä kaikkiaan 3 788 kappaletta … 46 102 kappaletta" at year end; S2227-2 p. 5: "Vuoden 2022 aikana … 2 159 kappaletta … 127 168 kappaletta"; S2227-3 p. 7: "Vuoden 2023 aikana Siiriin luetteloitiin 1 851 uutta esinettä … 129 019 kappaletta", with that page's named donations: "Tampereen yliopiston tietokonekeskuksen toiminnasta kertova laaja aineistolahjoitus, Siilinkarin kahvilan kyltti ja teekkaareiden vanha kastekori". | The **cataloguing numbers across the three years**, and the one place the museum names donations. 2021: ~3.8k new records and 46k public; 2022: 2.2k new records but 127k public — a **bulk publication** of existing records, not 81k acquisitions; 2023: 1.9k new and 129k public. So "not visible in Siiri" means "not published", not "not held"; and 2023's individually named donations, with Noita absent, are consistent with a 2021 acquisition. No page inventory anywhere. |
| F2227-4 | S2227-4, tallennuskohteet appendix, "4: Ohjelmistoteollisuus > Digitaalinen peliteollisuus": "Pelikehittämisen prosessit / Peliteollisuuden arki / Peliteollisuuden työyhteisöt / Peliteollisuuden työkulttuuri / Peliteollisuuden työskentelytavat" and "**Ei-tallennettavia teemoja: digitaalisen peliteollisuuden lopputuotteet**". | The museum's own collecting doctrine for this area is **the work, not the games**. A donation of notes, a work diary, builds and prototype movies is exactly the doctrine's target, which is why the object's value to the museum is documentary — and why a public object-catalogue entry was never the likely outcome. |
| F2227-5 | S2227-4, acquisition process: "Kaikista kokoelmahankinnoista tehdään luovutussopimus … Kokoelmiin liittämisen seuraava vaihe on diaariointi … kokoelma saa diaarionumeron". | Every acquisition leaves a **delivery agreement and a diary number** before anything else. That record is administrative and internal; no public interface publishes it. |
| F2227-6 | S2227-4, cataloguing chapter: "Kaikki luettelointi tehdään digitaalisesti … Siiri-kokoelmajärjestelmään"; and "**Arkistoaineistot on luetteloitu pääasiassa saantierittäin. Luettelointi on manuaalisessa muodossa tai joissakin tapauksissa erillisessä Excel-tiedostossa**", kept in the collection unit's archive. | **The decisive structural fact for stage 1**: paper and archive material is catalogued by accession batch, on paper or in spreadsheets, *outside* the public database. The absence of a Siiri record for 81 loose pages is therefore expected and is not evidence about whether they were donated. The service's own info page states the limit exactly: "Siiri-tietopalvelu sisältää vain osan museoiden valokuva- ja esinekokoelmista" and "Esinekokoelmista on tietokannassa vajaa neljäsosa" (S2227-25), so a public search can never enumerate the collection and absence there is weak evidence at best. |
| F2227-7 | S2227-4, Siiri chapter: "osa siihen tallennettuista tiedoista ja esikuvista on haettavissa … Objekteja luetteloidessa niiden tietoihin määritellään 'saa julkaista internetissä'". | Publication in the public Siiri is a **per-object decision** subject to privacy and copyright. Even a catalogued object can be withheld from the public view, so a public search cannot enumerate the collection. |
| F2227-8 | S2227-4, p. 11: "**Digitaaliset objektit ovat oma lukunsa.** Miten niitä tallennetaan kokoelmiin ja miten varmistetaan, että digitaalinen tallenne on toistettavissa vielä vuosikymmenten kuluttuakin?" | The 2015 policy itself treats born-digital material as an **open problem with no procedure**. The donated drive (23 prototypes, 181 builds, an HTML work log, 157 gifs and movies, 82k screenshots) therefore had no settled cataloguing route in 2021, which is consistent with every public silence found here. |
| F2227-9 | S2227-5: `"name": "Noita – Peli-idean pitkä matka -näyttely"`, place `Myyrmäen kirjasto, Paalutori 3`, `start_time 2023-11-06T08:00Z`, `end_time 2023-11-19T14:00Z`, short description "Peliviikon ohjelmaa: Noita - peli-idean pitkä matka -näyttely esillä kirjastossa 6.-19.11.2023." | A **dated, library-side event record** for the Vantaa display at Myyrmäki, with venue address: the first precise machine-readable record any step has had for a touring venue. It carries no object list and no image. |
| F2227-10 | S2227-6, description, one paragraph per line: "Aikataulu:" then "Noita – Peli-idean pitkä matka" / "6.-19.11.2023 Myyrmäen kirjasto" / "**27.11.–10.12.2023 Mosaiikin kirjasto**" / "Kakku on vale – videopelien ruokakulttuuria" / "6.-19.11.2023 Tikkurilan kirjasto" / "27.11.–10.12.2023 Lumon kirjasto" / "Toisista Todellisuuksista – Tuomas Puikkonen larp-valokuvaajana 2010–2020" / "6.11–10.12.2023 Hakunilan kirjasto". | Resolves the Vantaa schedule and **corrects F2204-61**: the 6–19.11 leg was Myyrmäki, Tikkurila showed the food exhibition, and the second Noita leg was Mosaiikki 27.11–10.12. The tour record's own dates (6–19.11) are the *first* leg's, so the record is a programme, not a fixed exhibition period. |
| F2227-11 | S2227-7: "Pelikasvatuksen ja pelikulttuurin teemaviikolla 6.–12.11. on Vantaan kirjastoissa pelitapahtumia ja **Suomen Pelimuseon näyttelyitä**." | The hosting city's own notice announces the museum's exhibitions for Peliviikko but names none; the museum-side detail is only in the library event feed. A dated record of the tour's existence, not of its contents. |
| F2227-12 | S2227-8, 2022 programme under "Näitä on nähtävillä!": "**Noita – peli-idean pitkä matka -näyttely 17.–30.11. Museokeskus Vapriikki**"; under "Näitä voit pelata!": "**Noita-peli pelattavissa 17.–30.11.**"; and "Memory Limits – Game Boy -näyttely 11.–29.11. Museokeskus Vapriikki". | The **Kouvola 2022 display dates**: the touring exhibition was up 17–30 November 2022, exactly the three-exhibition series the museum's 2022 report describes (F2218-67). It is the first exact date range for any touring leg. |
| F2227-13 | S2227-8, 2023 section: "Koko 2.11.-19.11. välisenä aikana esillä: … **P.O.L.L.E.N – Tuotannon askeleet -näyttely, Tampereen pelimuseo Vapriikki**". | The **Kouvola 2023** programme lists the games museum's P.O.L.L.E.N exhibition and **no Noita**. This reading stands, but the inference drawn from it in the earlier sitting — that the 2023 report's "Kouvola: Pelien Kalevala, Noita ja Pollen" must be a compressed multi-year summary — is **superseded by F2227-28**, which quotes the report's year framing. |
| F2227-14 | S2227-9: "Tampereella sijaitseva Suomen pelimuseo tuo tapahtumaan **mielenkiintoisia näyttelyitään**"; the same release lists Lux Like Kouvola (3.–6.11.), Pelipoikilo and workshops. | The organiser's press release announces the museum's participation without naming an exhibition, a date or an object; the specific programme is only on the event page (F2227-12). |
| F2227-15 | S2227-10: "Käyntipäivänä **16.11.** … Visiittimme aikana esillä oli näyttely videopeliruuasta, sarja vanhoille konsoleille itsetehtyjä pelejä, Gameboy-konsolille tehtyjä graafisia esityksiä, valotaideteoksia ja paljon muutakin." and "… muutamaa päivää lukuun ottamatta peli on **lasivitriinissä**." | An **independent visitor account of the Kouvola venue one day before the Noita display opened**, with 17 photographs: the food exhibition, the Game Boy art show, light works and consoles, and no Noita; the one glass case held a playable game, not paper. With F2227-12 it fixes the venue's changing programme and the 17.11. opening, and it is the closest thing found to a display-case photograph at a tour. |
| F2227-16 | S2227-11: "2022 ja 2023 järjestetyssä tapahtumassa esiteltiin yhteensä **kuutisenkymmentä teosta**, tekoa ja toimintaa, joita kävi ihastelemassa … noin **5000 kävijää**"; the account has **0** occurrences of `Noita` and **0** of `pelimuseo`. | The regional game-art curator's own retrospective of two years of programming does not mention the Noita exhibition or the museum at all — the touring display was a minor line inside a larger festival, not a headline. It also quantifies the audience (≈60 works, ≈5,000 visits). |
| F2227-17 | S2227-12, the six photographs at 1:1: gold-framed envelope list with label "To-do-lista vuodelta 2018"; LORE sheet; NIILO sheet and 2017 note side by side with labels; logo sheet with full label; pathfinding note; hacker panel in green type; the sketchbook open at the METROID spread; two notebook copies under the 2017 note. | **No page beyond the fourteen.** Every framed body read here is one of 2218's A–F, I, J/K or M; the remaining walls are the seven timelines and framed game screenshots. The photographs are a *different record* (the curator's own, February 2022) and confirm the inventory rather than extending it. |
| F2227-18 | S2227-12, logo-sheet label, read in full: "Tällä aukeamalla on Petrin kumppanin **Annan** tekemiä logo-luonnoksia Noita-pelille … Annan oma ehdotus oli kuvassa vasemmalla ylhäällä oleva **SANGUINARIUM**-aihio, jota Petri kehitti hieman puhtaampaan muotoon. Samaan paperiarkille on hahmoteltu myös pelin verkkosivuille tulevia mainostekstejä. Lahjoitus: Petri Purho / Nolla Games." | Adds the label's full wording to 2218's one-line label reading: the logo sheet is a **shared artefact by a non-maker co-designer ("Anna")**, and the SANGUINARIUM draft is hers. It is a donation-side fact about who contributed paper, not about the Eyes. |
| F2227-19 | S2227-12, sketchbook label: "Arvin luonnosvihko — **Monet tässä näyttelyssä nähtävät suunnittelumateriaalit ovat kopioita tämän muistikirjan luonnoksista.** Lahjoitus: Arvi Teikari / Nolla Games." | The museum states in its own label that the displayed design sheets of that group are **copies of the notebook**, which formalises what 2218 inferred from the objects (J, K, L as copies) and means a "page beyond the fourteen" could only come from the 146-page notebook itself, not from another loose copy on display. |
| F2227-20 | S2227-13 (keynote frames: title slide, credits naming Niilo Takalainen and Antti Tiihonen, a 2012 comic strip, gameplay, dev-console windows and "ENTERED HOLY MOUNTAIN" screens, ending in Q&A) and S2227-14 (Hempuli's blog: November–December 2021 posts are "Nodeloop", "Corner meeting + what's going on" and two paper-puzzle posts) | The two maker-side media of the exhibition months: a 57-minute design-history keynote shown from builds and gameplay, and a blog with **no exhibition post and no photograph of the display**. Together they close the "maker's own talk slides or blog images" route to the paper for 2021; the only drawn artefact on screen is the comic. |
| F2227-22 | S2227-15 (*Museokello* 2021–2026: every `noita` hit is the ordinary Finnish noun), S2227-18 (the museum's 2026 reopening news: 110 games and a new mini-exhibition, no mention of the notes) and S2227-19 (Yle's 2022 Kouvola coverage: 0 occurrences of `Noita`) | One point from three later public records: **nor the museum's own magazine, nor its 2026 renovation news, nor the regional broadcaster's report on the festival that hosted the show mentions the exhibition objects or the Eyes**. Negatives over three outlets and six years, not over Finnish press as a whole. |
| F2227-23 | S2227-16, p. 5: "The focal point of the exhibition were seven timeline images … The exhibition also featured **multiple objects and two playable versions of the game**"; S2227-17, the archived English page of 2023-05-20: "Noita – The Long Journey of a Game Idea 4.9. – 12.12.2021" with the full English text | The research team's own paper and the museum's English page both keep the objects unspecified; the English page **did exist and was captured**, so F2216-20's live 404 is a current condition, not an absence. Neither text names a sheet. |
| F2227-26 | S2227-21, the letter: "The exhibition was a success, and we are happy how involved the community of Noita players and content creators was with our exhibition project. **Now the materials are available for other museums too**, so it might very well one day land on a place dear/near to you! If you want to know more about the future possibilities of our exhibition … please contact **Niklas Nylund** … from the Finnish Museum of Games." | The museum's own statement that the 2021 exhibition was kept as a **loanable package for other museums**, with a named curator as the loan contact. It is the missing institutional link between the Tampere show and the 2022–2023 tours, and it predicts that further loan venues can exist that no Finnish programme page lists. It says nothing about which objects travel; the letter's own sheet is printed and undated. |
| F2227-27 | S2227-21, the same letter: "we had an extensive list of events marked on our **seven timelines of Noita's development**. Some of them are potentially also inspired by **your contribution to our survey from 2021**." | The seven timeline boards are a **synthesis of an events list, fed partly by a 2021 community survey**, not a set of archival documents. That makes any date read off a timeline a survey-derived claim rather than a maker's own record — directly relevant to dating the LORE sheet by elimination (I2213-4, owner note 00b item 1), because the survey, not the museum's archive, is where a line's period came from. It also names a lost artefact: the survey itself. |
| F2227-28 | S2227-3, p. 24, in full: "**Vuonna 2023 seuraavat pelimuseon näyttelyt kiersivät Suomea.** Zoo-party, Orivesi: Pixeled Years – Suomalainen C64-pikseligrafiikka **Kouvola: Pelien Kalevala, Noita ja Pollen** Vantaalla: Noita – peli-idean pitkä matka, Toisista todellisuuksista – Tuomas Puikkonen larp-valokuvaajana 2010–2020, Kakku on Vale". | The 2023 report's tour list **is framed as 2023** and names Noita among three Kouvola exhibitions, while the 2023 Capital of Game Art programme (F2227-13) lists only P.O.L.L.E.N. So either a 2023 Kouvola leg existed outside that programme (a library or second venue) or the report's run-together list is inexact. The conflict is now explicit and unresolvable from public pages read so far; it **corrects the earlier inference** that the sentence was a compressed multi-year summary. |
| F2227-29 | S2227-20: the Aalto research portal records the exhibition as an artistic output, type "F2 Taiteellisen teoksen tai esityksen osatoteutus", "Art in coproduction", curator Annakaisa Kultima, publisher "Suomen Pelimuseo", original language English, dated 4 Sept 2021, under "Professorship Hämäläinen Perttu"; S2227-22: "Näyttelystä saa käsityksen Noidan pitkästä kehityshistoriasta, mutta siinä pääsee myös pelaamaan **kahta eri Noita-pelin kehitysversiota** vuosien varrelta … tehty tiiviissä yhteistyössä … Arvi Teikarin, Olli Harjolan ja Petri Purhon kanssa". | The university's record of the show is a **research-output entry**, and the official 2021 press description inventories **two playable development builds**, not papers. Neither record lists any design sheet, note or sketchbook — consistent with the museum's catalogue silence and a small negative for the idea that the 2021 public descriptions ever counted the paper. |
| F2227-30 | S2227-23, official release of 2021-08-31 11:08: "Noita-näyttelyn ovat toteuttaneet yhdessä Suomen pelimuseo, Aalto-yliopiston tutkijatohtori Annakaisa Kultima, kiitetyn Kakku on vale! -näyttelyn kuratoinut projektitutkija Riina Ojanen, sekä Nolla Gamesin Arvi Teikari, Olli Harjola ja Petri Purho." and "Lisätietoja: Noita-pelin tiedotuskuvia: http://noitagame.com/press/" | The museum's own release names the show as a **five-person co-production** — the museum, Kultima, Ojanen and the three developers — and points press to the makers' own image bank. Since the makers co-authored the display, the choice of which sheets were framed and which labels were written is not the museum's alone, which bears directly on any provenance argument that treats the labels as neutral museum text (I2227-1, I2227-5). |
| F2227-31 | S2227-24, the press kit page at `noitagame.com/press/`: sections Description, Factsheet (Early Access 2019-09-24, 1.0 2020-10-15), Features, Awards, Images (a 62 MB screenshot zip and a 353 MB "images + gifs + trailer" zip), Gifs, Logo, Videos, Team; the `History` nav item has **no text body**; the `presskit/` path is 404 | The makers' own press material contains **no development history and no image of a note, sketch or page** — it is a standard press-kit template of screenshots, logos and trailers. The lane-1 lead "a press-kit image of a note" is therefore closed for this kit; the note-bearing images of the exhibition come only from the museum, the curator and the 2021 album. |

## Ideas

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2227-1 | F2227-19, F2227-17 | **Copy-versus-original split.** If the displayed design sheets of the notebook group are museum copies, then the fourteen bodies divide into originals on their own paper (A–H, M, N) and enlargements from one 146-page book (I–L). Test: match paper edges, punch holes and stroke enlargement between J/K/L and the open notebook in `noita-0671`; a copy shows the book's gutter shadow or page edge, an original does not. | **None about values.** It bounds provenance: a mark on J/K/L belongs to Teikari's notebook, so its vocabulary cannot be assigned to whoever wrote the LORE sheet. | ~1.5 h, existing photographs. |
| I2227-2 | F2227-12, F2227-9, F2227-10 | **Touring-window filter.** The Noita display existed at Kouvola for 14 days (17–30.11.2022), Myyrmäki for 14 (6–19.11.2023) and Mosaiikki for 14 (27.11–10.12.2023). Test: date every candidate visitor photograph of those venues and discard any taken outside the windows before asking what is in it. | **None.** It prevents false positives (a photograph of another exhibition being read as the Noita display), which matters because the venues changed programmes weekly. | ~1 h, public photo sets only. |
| I2227-3 | F2227-15, F2204-58 (roll-ups) | **Roll-up-only prediction.** The touring version substitutes printed roll-ups for the foam boards and, per the curator, differs slightly; if the framed objects did not travel, then no touring photograph can show a framed sheet. Test: classify every frame seen in a Vantaa/Kouvola photograph as board, roll-up, screenshot or framed paper; a single framed sheet would falsify the roll-up-only reading. | **None.** It converts "no touring photograph found" into a prediction that can be checked as soon as one appears. | ~1 h. |
| I2227-4 | F2227-4, F2227-6 | **Collection-scope test.** If the museum collects the games industry's *work* and not its products, the donation should appear in the accession/archive trail and not in the object catalogue. Test: when the public Siiri interface or Finna is reachable by a normal browser, query the 2021 accession years and the donor names; absence there would confirm the archive route rather than a lost donation. | **None.** It decides where a future request would have to go, and stops "not in Siiri" being read as "not held". | ~1 h, but **blocked today** (403/JS). |
| I2227-5 | F2227-18, F2218-46, I2216-3 | **Two-hand vocabulary test with a glyph consequence.** The LORE sheet is donor-credited but unnamed as a writer; the notebook copies are Teikari's. Test: list the design vocabulary that appears on both sides (frame shapes, eye or altar motifs, the word `SALAKIELI`), and ask whether the Eye panels' own drawing conventions — an outline frame, a repeated eye-like mark — occur in Teikari's notebook copies but not in Purho's sheets. | **Indirect**: if the panels' drawing conventions match the notebook group and not the LORE group, the panels' authorship leans to Teikari, which is a provenance claim independent of any value. A match on both sides predicts nothing. | ~2 h, published photographs only. |
| I2227-6 | F2227-26, I2227-2, I2227-3 | **Loan-register prediction.** If the show was a loanable package with a named contact and no fixed second venue list, there should be at least one further Noita display that no Finnish programme page names — most cheaply a 2023 Kouvola leg (F2227-28) or a venue between 2024 and 2026. Test: for each Finnish library region, query its event feed and local-paper archive for the exact exhibition title and its variants, accepting only dated hits inside a plausible loan window; then apply I2227-2's date filter to any photograph found. | **None.** It is an inventory prediction, and a negative across the library networks would bound the "one more display case" hope that any touring-photograph idea depends on. | ~2 h, feeds and archives only. |
| I2227-7 | F2227-27, I2213-4, owner note 00b item 1 | **Survey-dated timeline test.** If the seven timelines came partly from a 2021 community survey of development events, then dates on the LORE sheet's lines should match what a *player* could date (release, patch-notes, announcement) rather than what only a maker could know. Test: for each LORE line, list the earliest public date at which a player could have named that idea, and check whether the sheet's own grouping follows public chronology; a line datable only from internal knowledge argues against survey provenance for that line. | **Indirect but glyph-facing**: if the sheet's order is public chronology, the sheet is a late 2019–2021 summary rather than a period working note, which changes what any Eye-like mark on it can mean. It cannot read values either way. | ~3 h, no new images needed. |

## Found, not read

- **The accession itself.** The delivery agreement and diary number for the May 2021 donation are internal records; the policy says they exist (F2227-5) and says archive material is catalogued outside Siiri (F2227-6), but no public interface exposes them. Finna is 403 and Siiri is a JavaScript application (Stage 1 table).
- **The 81 loose pages and the 146-page notebook beyond the photographed fourteen.** Only copies of selected spreads were shown; the notebook in `noita-0671` is open at one spread and closed elsewhere.
- **One frame in `noita-0658`** behind the "Enter the Vault" board: a white sheet with blue handwriting, shot at a steep angle, no caption in frame. It matches no label I could read and is not identifiable at this resolution; recorded as an open item rather than counted as a new body.
- **The touring venues' own event pages.** Helmet's Myyrmäki page returns 403 and was never archived; Kyyti (Kouvola libraries) returns 403; the Vantaa calendar body is script-rendered (only its feed record was read).
- **The 2024 and 2025 annual reports**, if they exist at all: not in the museum's publication list.
- **The Noita day stream and the museum's Twitch channel**: no VOD route found; not attempted beyond the programme text.
- **The 2021 community survey** that fed the timelines (F2227-27): the letter names it, the museum's papers describe the researcher's survey work but not where its answers live, and no questionnaire, results sheet or respondent list is public. Not searched beyond the museum's own pages.
- **The 2023 Kouvola Noita leg** (F2227-28): the museum's report asserts it, the 2023 Capital of Game Art programme omits it, and no Kouvola library, city or press page read in this pass carries it. A dated negative for the programme venue only, not for the city.
- **`suomigamehub.com`'s event page**, which quotes a rewritten museum description: 403 (39 bytes) both sittings; the search snippet was not counted.
- **The original `tampere.fi` press release** of 2021-08-31: the old path now serves the current city-site shell (1 MB, no release text), so the release was read through the V2.fi reprint (S2227-22) instead.

## Five-line summary

The museum's own annual reports record the 2021 Noita exhibition and the Noita day, and one sentence says the
collections grew to include "materials of the Finnish games industry", but no published museum record names the
donation, the 81 pages, the sketchbook or the drive. Its 2015 collection policy explains the silence: paper and
archive material is catalogued by accession batch, on paper or in spreadsheets, outside the public Siiri
database, and born-digital material is called "a chapter of its own" with no procedure yet. A photographed
thank-you letter that the museum sent to community contributors adds the missing institutional fact — the show's
materials were kept "available for other museums too", with a curator's contact for loans, and its seven timelines
were built from an events list fed partly by a 2021 community survey — which is why displays turn up outside the
museum's own programme pages. The touring displays are dated as precisely as the records allow — Kouvola 17–30
November 2022, Myyrmäki library 6–19 November 2023 and Mosaiikki 27 November–10 December 2023, plus a 2023 Kouvola
Noita leg that the museum's report asserts and the organiser's programme omits — with no photograph of a display
case holding a donated page at either city. Six full-resolution photographs from the curator's own site and a
57-minute maker keynote added no page beyond the fourteen that 2218 transcribed; the photographs' labels did
supply the logo sheet's full text and the museum's statement that the displayed notebook-group sheets are copies
of Arvi Teikari's notebook.

## Timing and scope

Start 19:16:24 UTC (`date -u`). First sitting, 19:16–20:14: stage 0 bookkeeping 19:16–19:22; stage 1 (museum
news and publication routes, the 2021 report recovered through the flipbook XML, Finna and Siiri probes, the
collection policy, 2022 and 2023 reports, *Museokello* indexes) 19:22–19:52; stage 2 (Capital of Game Art
programme and closing account, Xamk release, LinkedEvents records, Vantaa city notice, the Maan Satama visit and
its 17 photographs, Yle) 19:45–20:00; stage 3 (curator's six 8K photographs with crops and labels; the ITU
keynote downloaded, 172 fixed-interval and 50 scene-change frames read as contact sheets; Hempuli's 2021 posts;
the 2023 paper's figures) 19:36–20:08; stage 4 (devlog CDX re-run against `POSTS.tsv`) 20:08–20:09; the last
source of the sitting (the archived English page) read at 20:10, cross-checks against GATHER_2218, GATHER_2204,
GATHER_2216 and DEV_STATEMENTS 20:10–20:14. The sitting then ended unfinished.

Second sitting, resumed 20:22:44 with the continuation instruction to read new bodies and not to re-read anything
already in the note. What was actually read, in clock order: 20:23–20:25 Helmet LinkedEvents queried for any
further Noita record (the full-text endpoint is retired, HTTP 410; no new venue) and the 2022 and 2023 annual
reports re-fetched, p. 24 of the 2023 report read in full for the exact year framing of its tour list (F2227-28)
and the 2022 report's Kouvola paragraph compared; 20:25–20:28 the 2023 Capital of Game Art programme re-checked
(no Noita), the V2.fi 2021 news item and the Aalto ACRIS output record and media clipping read (S2227-20,
S2227-22); 20:28–20:31 the community wiki's exhibition page read as an index, the museum's thank-you letter
located, downloaded (687×812) and read at full size (S2227-21); 20:31–20:34 the official city press release of
2021-08-31 recovered from the Wayback Machine (S2227-23), the maker's press kit read (S2227-24) and the Siiri
service page read for its coverage limits (S2227-25); 20:34–20:37 closed negatives: the legacy `tampere.fi` path
(now a site shell), Kouvolan Sanomat and Vantaan Sanomat sweeps, the Finnish web archive (Cloudflare 403), Flickr's
public tag feeds (untargeted recent uploads only), two Wayback CDX lists, the Finnish Wikipedia article, the
Peliviikko sitemap and the city's Peliviikko news image (a stock controller photograph, not the show); 20:40–20:41 the
museum's collection pages and the national `museot.fi` collection map were opened (both empty for this question). Last
source read 20:41.

**Measured reading span: 19:16–20:14 (58 min) plus 20:22–20:41 (19 min) = about 77 minutes of reading across 85
minutes of wall clock**, 47 minutes short of the task's 120-minute floor. Two things are stated plainly rather
than hidden: the resumed sitting is short because it started at 20:22, not near 21:00 as the note first assumed,
and an early draft of this section and of the checkpoint file carried timestamps up to 21:12 that the machine
clock contradicts — those lines were wrong and are corrected here and in the receipts. No body was re-read to
fill the clock, and every route tried in either sitting is listed in
[ROUTES.md](../../results/gather_2227_20261201/ROUTES.md) with its outcome, including the ones that closed.

Retrieval was polite: one or two requests at a time with a generic client name and pauses; no login, account,
form, paywall or challenge bypass. Finna, Helmet, Kyyti and SuomiGameHUB answered 403 and were left alone; the
Internet Archive's CDX endpoint was intermittently offline and the run took the failures as negatives rather than
retrying hard. All fetched pages, the video and the frame sets went to `results/gather_2227_20261201/generated/`
(ignored) and were deleted after the counts and quotations were written; what is kept is
[ROUTES.md](../../results/gather_2227_20261201/ROUTES.md),
[CHECKPOINTS.md](../../results/gather_2227_20261201/CHECKPOINTS.md) and
[QUOTES.tsv](../../results/gather_2227_20261201/QUOTES.tsv).

**Honest count for the whole step: 25 sources (S2227-1 … S2227-25), 28 information items and 7 ideas (I2227-1 …
I2227-7).** The item IDs run 1–20, 22, 23 and 26–31: three numbers (21, 24, 25) were retired when the two sittings'
thinner rows were merged into F2227-20 and F2227-22 rather than double-counted, and the merged rows state which
bodies each now covers. Seven sources (S2227-20 … S2227-25 and the re-read annual report), seven items and no new
ideas came from the resumed sitting; F2227-13 was amended rather than replaced, and no body, page or negative from
the first sitting was re-read to inflate the count. Four things read this sitting earned no credit and are listed
as negatives: the community wiki exhibition page (an index), two local-paper sweeps (search listings), the Flickr
tag feeds and the Finnish web archive (a public feed of recent uploads only; a Cloudflare block). Nothing readable
about the Eyes appeared; the step read no Eye input, fitted nothing, measured no glyph and ran no test.
