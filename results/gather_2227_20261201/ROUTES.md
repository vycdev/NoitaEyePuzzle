# Routes tested, step 2227 (2026-12-01)

One row per route, with the dated outcome. A search page, an index or an API listing is not a source.

| # | Route | Request | Outcome | UTC |
| --- | --- | --- | --- | --- |
| 1 | Vapriikki publications list (current path) | `GET https://www.vapriikki.fi/vieraile/julkaisut/` | 200; lists annual reports **2021 (flipbook+PDF), 2022, 2023** and *Museokello* 2018–2026. No 2024/2025 report. | 19:18 |
| 2 | Vapriikki publications list (older path) | `GET https://www.vapriikki.fi/museo/julkaisut/` | 200; same list. | 19:17 |
| 3 | Museum news search (`Noita`, `lahjoitus`, `kokoelmat`, `kiertue`, `toimintakertomus`) | `GET /wp-json/wp/v2/search?search=…` | 200 each; **0** donation posts; Noita hits are the exhibition page and the temporary-exhibition list. | 19:19–19:33 |
| 4 | Museum "esinekokoelmat" pages and the Siiri link | `GET /museo/esinekokoelmat/`, `/tietoa-esinekokoelmista/` | 200; links to Siiri and to the 2015 collection policy PDF. | 19:26 |
| 5 | Finna.fi root, search UI, public API | 3 requests with browser user-agent | **403** from Cloudflare on all three. Not bypassed. | 19:34 |
| 6 | Siiri (Tampere museums) | root, `public.do`, `search.do?…`, two `displayFolder.do` gallery URIs, `js/kuva.js`, `assets/js/*head.js` | Root 200 (JS shell); `search.do` **500**; `public.do` empty shell; gallery folders are script templates; no machine-readable query found. | 19:22–19:46 |
| 7 | 2021 annual report via the flipbook | `GET …/toimintakertomus-2021/xml/search.xml`, `xml/kuvat.xml`, then the PDF named in the config, plus page image `zkuvat/0015.jpg` | **Success**: 20-page PDF, 41,359 chars; page 16 image matches the extracted text. | 19:44 |
| 8 | 2022 and 2023 annual reports | `GET` the PDFs listed on the publications page | 200; 26 and 32 pp; text extracted and read. | 19:50, 20:12 |
| 9 | Collection policy 2015 | `GET …/e80723ac-kokoelmapoliittinenohjelma16_web.pdf` | 200; 126 pp, 203,860 chars; scope, acquisition, cataloguing, Siiri chapters read. | 19:33–20:30 |
| 10 | *Museokello* 2021–2026 | `GET …/museokello-YYYY/xml/search.xml` for five issues; page images `zkuvat/NNNN.jpg` | 200 each; indexes screened; six page images read; no Noita article. The 2021 desktop page is Flash; the mobile page is a JS shell. | 19:52–20:05 |
| 11 | Museum reopening news (2026) | `GET /uutinen/uudistettu-suomen-pelimuseo-avautuu-yleisolle-lauantaina-10-10-/` | 200; body read. | 20:02 |
| 12 | Vantaa events feed (LinkedEvents) | `GET api.hel.fi/linkedevents/v1/event/?text=pelimuseo`, plus `helmet:269126` and `helmet:269432` with `include=location,image` | 200; two Noita records; **no image** attached to either. | 19:57 |
| 13 | Vantaa city news | `GET vantaa.fi/…/peliviikko-vantaan-kirjastoissa-6-1211` | 200; body read. | 20:50 |
| 14 | Helmet library event page | `GET helmet.fi/…/Noita__Peliidean_pitka_matka_nayttely(269126)` | **403**. Wayback availability API: **no snapshots**. | 19:59, 20:51 |
| 15 | Kyyti (Kouvola libraries) | `GET https://www.kyyti.fi/`, `https://kyyti.fi/?s=noita` | **403** (Cloudflare challenge) on both. | 20:55 |
| 16 | Capital of Game Art | `GET` the Pelien Vapaakaupunki page, the closing account, and two 2022 posts | 200; programme read; two images viewed (a light installation, a 2023 promo collage). | 19:47–20:30 |
| 17 | Xamk press release | `GET epressi.com/…/kouvola-muuttuu-marraskuussa-pelien-vapaakaupungiksi.html` | 200; body read. | 20:48 |
| 18 | Maan Satama visitor report | `GET maansatama.com/2022/12/07/reportaasi-…` and 17 images at `?w=800` | 200; text and contact sheet read. | 19:51 |
| 19 | Yle 2022-11-04 | `GET yle.fi/a/3-12673146` | 200; body read; 0 `Noita`. | 20:56 |
| 20 | AaKoo's Game Lab exhibitions | `GET aakoosgamelab.com/exhibitions/`, the six `noita-06xx` attachment pages, six full-resolution JPEGs | 200; 7,514–8,192 px; cropped and read; labels read. | 19:50–20:25 |
| 21 | ITU keynote | `GET video.itu.dk/video/71884487/…` page and the 1080p MP4 (485,792,937 bytes) | 200; 57:11; 172 frames at 20 s and 50 scene-change frames read. | 19:37–19:41 |
| 22 | Hempuli blog | tag `Noita`, month pages 2021-08…2021-12 | 200; 2 Noita-tagged posts; no exhibition post. | 20:31 |
| 23 | DIGRA 2023 paper | `GET dl.digra.org/…/1938/1937`, 10 embedded images | 200; 13 pp; figures viewed. | 20:38 |
| 24 | Archived English Studio page | `GET web.archive.org/web/20230520142249/https://www.vapriikki.fi/en/pelimuseo/studio/` | 200; English exhibition text. | 21:06 |
| 25 | Wayback CDX: `devlog.noitagame.com/post/*` | `GET web.archive.org/cdx/…&collapse=urlkey&limit=500` | 200; **49 unique post IDs**, all in 2222's `POSTS.tsv`, **0 new**. | 21:10 |
| 26 | Wayback CDX: `vapriikki.fi*` and `helmet.fi…Myyrmaen…` | 2 CDX queries | Intermittently "Internet Archive services are temporarily offline"; one Helmet query answered with no matching capture. Treated as a limit, not a negative. | 19:47–20:51 |
| 27 | SuomiGameHUB event page | `GET suomigamehub.com/tapahtumat/noita-peli-idean-pitka-matka/` | **403** (39-byte body). The search snippet showed a re-written museum description; not counted. | 19:59 |
| 28 | Siiri photo archive and open-photo pages | `GET vapriikki.fi/museo/kuva-arkisto/…` (2216 route) | Not re-queried: 2216's keyword results stand and the interface is the same JS application (route 6). | — |
| 29 | LinkedEvents full-text search | `GET api.hel.fi/linkedevents/v1/search/?text=noita` | **410 Gone** (endpoint retired); the `event/?text=` filter returns several thousand loose matches and the dated window 2023-10-01…2024-01-31 returns 718 events, of which only the two known Noita records. | 20:23 |
| 30 | 2023 annual report, tour list page | `GET …/813d22ed-toimintakertomus2023_pieni.pdf`, p. 24 | 200; introduced by "**Vuonna 2023 seuraavat pelimuseon näyttelyt kiersivät Suomea.**" and naming "Kouvola: Pelien Kalevala, Noita ja Pollen" — conflicts with the 2023 programme (F2227-28). | 20:24 |
| 31 | 2022 annual report, Kouvola paragraph | `GET …/a0cf3bf5-toimintakertomus_2022.pdf`, p. 19 | 200; confirms the 2022 Kouvola series and says nothing of a 2023 leg. | 20:25 |
| 32 | Capital of Game Art 2023 programme, second pass | full page, keywords `Noita` ×2 (`Noita-peli` 2022), `Kalevala` ×0, `Pollen` ×0 | 200; again no Noita exhibition in the 2023 programme. | 20:26 |
| 33 | V2.fi exhibition news (2021-08-31) | `GET v2.fi/uutiset/pelit/34718/…` | 200; press-release reprint naming the curator and two playable builds, no paper. | 20:26 |
| 34 | Aalto ACRIS output record and media clipping | `GET research.aalto.fi/fi/publications/noita-näyttely/`, `…/clippings/palkitun-noita-pelin…/` | 200; output type F2, curator Kultima, publisher Suomen Pelimuseo, 2021-09-04, "Art in coproduction". The portal's search and profile sub-paths return 403. | 20:27 |
| 35 | Community wiki exhibition page | `GET noita.wiki.gg/wiki/Noita_-_The_Long_Journey_of_a_Game_Idea` | 200; an **index** of the known blog, the 175-image album and one new link (the letter album). Earns no source credit. | 20:29 |
| 36 | Museum thank-you letter album | `GET imgur.com/a/AXWkq1v`, image `i.imgur.com/HBLsnhr.jpeg` | 200; 687×812; the museum's letter to community contributors read at full size (F2227-26, F2227-27). | 20:30 |
| 37 | Official city press release (2021-08-31) via Wayback | `GET web.archive.org/web/20210831081817/…/31082021_2.html` (CDX and availability checked first) | 200; full release read: five-person co-production, press images pointed at `noitagame.com/press/` (F2227-30). The live path serves a 1 MB site shell with no release text. | 20:31 |
| 38 | Maker press kit | `GET noitagame.com/press/`; `noitagame.com/presskit/` | 200 / **404**; a standard press-kit template with screenshots, logos and trailers, a `History` nav item with no body, and no note image (F2227-31). Archives not downloaded. | 20:32 |
| 39 | Siiri service info page | `GET siiri.tampere.fi/info.do` | 200; "vain osan museoiden valokuva- ja esinekokoelmista", "Esinekokoelmista on tietokannassa vajaa neljäsosa" (folded into F2227-6). | 20:33 |
| 40 | Finnish web archive (Kansalliskirjasto) | `GET verkkoarkisto.kansalliskirjasto.fi/va/index.php/Search/Results?lookfor=noita` | **403** (Cloudflare challenge). Not bypassed, not counted. | 20:34 |
| 41 | Flickr public tag feeds | `GET flickr.com/services/feeds/photos_public.gne?tags=noita|vapriikki|myyrmäki` | 200; recent uploads only, no archive search, no exhibition photograph. Not a source. | 20:35 |
| 42 | Wayback CDX: `tampere.fi` November 2021 releases and `peliviikko.fi*` | two CDX queries, limit 100 each | 200; lists saturated with unrelated pages before any Noita release; no usable capture identified. A limit, not a negative. | 20:36 |
| 43 | Finnish Wikipedia article and Peliviikko sitemap | `GET fi.wikipedia.org/wiki/Noita_(videopeli)`, `peliviikko.fi/post-sitemap.xml` | 200; the article has **no** museum or exhibition sentence; the sitemap carries 15 posts, none about the tour. | 20:36 |
| 44 | Vantaa Peliviikko news image | `GET vantaa.fi/…/kirjasto-peliviikko-Karkki-Havaste-20231016.jpg` (full size 3200×1800) | 200; a stock photograph of hands holding a PS5 controller, not the exhibition. | 20:37 |
| 45 | YouTube search for a visitor video | `GET youtube.com/results?search_query=noita+näyttely+vapriikki` | 200; 14 results, all other Vapriikki exhibitions or unrelated; no Noita exhibition video. | 20:37 |
| 46 | Museum collection pages (Finnish museum of games) | `GET vapriikki.fi/museo/suomen-pelimuseo/` and `/kokoelmat/` | 200; generic collection and donation pages; **no** games-industry accession list and no Noita mention. | 20:40 |
| 47 | National collection map | `GET museot.fi/kokoelmakartta/` | **404** (the TAKO collection map is not at that path); `kokoelmakartta.fi` does not resolve. Not bypassed. | 20:40 |
| 48 | Exhibition elsewhere (later venues) | web query for Noita + Oodi / Kuopio / Turku / Jyväskylä 2024 | No dated record of any further venue; results are the Tampere page, the Aalto record and the 2023 Vantaa event. A negative over one query, not over all Finnish venues. | 20:41 |
