# Routes used and walls met, step 2218

All requests: two at a time, generic client string `eye-research-gather/1.0`, no login, no form, no bypass.

| Route | Result |
| --- | --- |
| `https://imgur.com/a/hCLm0Ed/embed` | 200, 126,798 bytes, 175 image ids parsed in order |
| `https://i.imgur.com/<id>l.jpg` (175) | 200 each, 7.3 MB total |
| `https://i.imgur.com/<id>.jpg` (60) | 200 each, ~190 MB total, deleted after use |
| `https://acris.aalto.fi/.../06_-_Kultima_et_al_-_Noita.pdf` | 200, 4.76 MB, 29 pp.; figures 2, 3, 5, 6 extracted losslessly |
| `https://dl.digra.org/.../1938/1937` | 200, 419 KB, 13 pp.; no sheet figure |
| `https://imgur.com/a/AXWkq1v/embed` | 200, one image (letter + stickers) |
| `https://noita.wiki.gg/wiki/Noita_-_The_Long_Journey_of_a_Game_Idea` | 200, hub page read |
| `https://noita.wiki.gg/wiki/Technical:_File_Formats` | 200, "Encrypted" section read |
| `https://noita.wiki.gg/wiki/Launch_Options` | 200, `-clean_all` list read |
| `https://noita.wiki.gg/api.php?...srsearch=salakieli` | 200, 5 hits; `kuvakirjoitus` 0 hits |
| `https://devlog.noitagame.com/` | 200, Tumblr landing page, 180 text lines, no keyword hits |
| `https://aakoosgamelab.com/2022/02/21/2021-a-very-noita-year/` | 200, 15 image URLs, five inspected |
| `https://www.vapriikki.fi/uploads/sites/81/2024/11/813d22ed-toimintakertomus2023_pieni.pdf` | 200, 2.58 MB, 32 pp.; p. 24 only |
| `https://amara.org/videos/oeoVQnw4NUPd/en/3864866/` | 200 but script-rendered; no subtitle text reachable without the player. Not read. |

Nothing returned 403, a login wall or a paywall. Two dead ends: the Amara subtitle page (script-rendered)
and `https://devlog.noitagame.com/page/2` (and `/page/3`, `/page/4`), which fail TLS with a
certificate-name mismatch (`SSL: no alternative certificate subject name matches target host name`). The
mismatch was not bypassed, so the dev log is read only at its landing page.
| `https://www.vapriikki.fi/vieraile/julkaisut/` | 200; only the 2022 and 2023 annual reports are served as PDFs |
| `https://www.vapriikki.fi/uploads/sites/81/2024/09/a0cf3bf5-toimintakertomus_2022.pdf` | 200, 19.8 MB, 26 pp.; printed p. 19 Noita touring paragraph |

## Second sitting routes (17:20-17:40 UTC, 2026-12-01)

| URL | Result |
| --- | --- |
| `https://aakoosgamelab.com/sitemap.xml` | 200, WordPress.com sitemap, ~60 URLs; only one Noita post (2022-02-21) |
| `https://aakoosgamelab.com/wp-sitemap.xml` | 404 page (WordPress.com serves `sitemap.xml`) |
| `https://aakoosgamelab.com/?s=noita` | 200 but JS-rendered search; one result shell, no archive |
| `https://doi.org/10.26503/todigra.v7i1.2186` | 302 to `https://todigra.org/index.php/todigra/article/view/2186`; one PDF galley, no supplementary block |
| `https://acris.aalto.fi/ws/portalfiles/portal/165507727/06_-_Kultima_et_al_-_Noita.pdf` | 200, 4.76 MB, refetched; eight embedded rasters inventoried and all viewed |
| `https://web.archive.org/web/20220520082240/https://www.tampere.fi/.../31082021_2.html` | 200, press release; one promotional image |
| `https://web.archive.org/.../crop_nostokuva.src_400_250_title_002_stato.jpg` | 200, 400x250 PNG, Noita key art |
| `https://noita.wiki.gg/api.php?...prop=images&page=Noita_-_The_Long_Journey_of_a_Game_Idea` | 200, four files, all credited |
| `https://noita.wiki.gg/api.php?...srsearch=FMOG` | 0 hits; `Long Journey` 5 pages; `exhibition` 3 pages |
| `https://dl.digra.org/index.php/dl/article/download/1938/1937` | 200, 419 KB, 13 pp.; ten embedded rasters (largest 380x213), all extracted and viewed; text extracted |
| `https://www.vapriikki.fi/vieraile/julkaisut/` | 200; only the 2022 and 2023 annual reports are served as PDFs |
| `https://www.vapriikki.fi/uploads/sites/81/2024/09/a0cf3bf5-toimintakertomus_2022.pdf` | 200, 19.8 MB, 26 pp.; printed p. 19 Noita touring paragraph |
| `https://www.flickr.com/search/?text=noita%20vapriikki` | 200 but JS shell, no result list in HTML |
| Instagram (museum posts) | login wall; not fetched further |
