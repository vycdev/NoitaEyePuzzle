# Routes tried at step 2216 (2026-12-01)

Every route below was tried once, politely, with a generic client name. Nothing was bypassed.

## Worked

| Route | Result |
| --- | --- |
| `web.archive.org/web/20220419203200id_/trepo.tuni.fi/bitstream/handle/10024/103315/978-952-03-0742-4.pdf?sequence=1&isAllowed=y` | 200, 19.1 MB, 183 pages, the publisher's open-access PDF. This is the route that opened Kultima 2018. |
| `dl.digra.org/index.php/dl/article/download/1221/1221` | 200, 715 KB, Garda/Nylund/Sivula/Suominen 2020. |
| `dl.digra.org/index.php/dl/article/download/2311/2308` | 200, 211 KB, Healy/Kultima 2024. |
| `mdpi.com/2076-0752/7/4/103/pdf` | 200, 1.05 MB, Nylund 2018. |
| `api.taylorfrancis.com/.../10.4324/9781003679851-16/type=chapterpdf` | 200, 719 KB, Suominen/Nylund/Reunanen 2026. |
| `vapriikki.fi/nayttelyt/noita-peli-idean-pitka-matka/` | 200, exhibition page text. |
| `vapriikki.fi/museo/julkaisut/`, `/museo/kuva-arkisto/...` | 200, publications and photo-archive pages. |
| `siiri.tampere.fi/search.do` (POST `searchTerm`) | 200, object and photograph searches. |
| `web.archive.org/web/20220520082240/.../31082021_2.html` | 200, the 31.8.2021 press release. |
| `alchemywebsite.com/philal2.html` | 200, the philalethes treatise text. |
| `web.archive.org/web/20261111082758id_/gutenberg.org/files/5186/5186-h/5186-h.htm` | 200, Crawford's Kalevala (needs `--compressed`; the raw capture is gzip). |
| `noita.wiki.gg/wiki/Lake`, `/wiki/Emerald_Tablet` | 200. |

## Blocked, with the wall as it presented itself

| Route | Wall | Note |
| --- | --- | --- |
| `trepo.tuni.fi/handle/10024/103315` and every trepo bitstream URL | Anubis proof-of-work page, "Making sure you're not a bot!" (v1.27.0) | Not a login or paywall; a JS challenge the reader cannot run. Solved instead by the Internet Archive copy above. A later lane with a browser could pass the challenge directly. |
| `journal.fi/ennenjanyt/article/view/108791` (+ `/download/108791/63788`, + `/suomenmuseo/article/download/143057/90440`) | same Anubis page (7,264 bytes of HTML) | OAI-PMH at `journal.fi/ennenjanyt/oai` **does** work and gave the metadata and galley URL; the body is blocked. |
| `dl.acm.org/doi/pdf/10.1145/2818187.2818283` | 403 Cloudflare | Only an Internet Archive capture exists, and it is a 302 with no body. |
| `theseus.fi/discover?query=Noita` | 403 Cloudflare interstitial | Ojanen's thesis route not reached. |
| `core.ac.uk/search?q=...` | 403 | — |
| `api.finna.fi/v1/search` | Cloudflare "Just a moment" | The national library API is behind a challenge from this host. |
| `sacred-texts.com/neu/kveng/kvrune01.htm` | 403 Cloudflare | Kalevala read from Gutenberg via the archive instead. |
| `gutenberg.org/files/5186/...` and `/cache/epub/5186/pg5186.txt` | 503 "Temporarily Down for Maintenance" | Retried once, then the archive copy used. |
| `urn.fi/URN:ISBN:978-952-03-0742-4` | 403 | The URN resolver did not redirect. |
| `e-julkaisu.fi/.../museokello-2021/` and `.../toimintakertomus-2021/mobile.html` | 200 but 3.8 KB / 1.4 KB JS shells, `swfobject.js` / `fjs3-load.js` | Flipbook viewers; no text layer reachable without the viewer. |
| `vapriikki.fi/en/pelimuseo/studio/` and the page's own "English translation" link (`www.www.vapriikki.fi/...`) | 404 | The English exhibition page is broken from the Finnish page. |
| `tampere.fi/.../31082021_2.html` (live) | redirects to the front page | Archive copy used. |

## Not retried, already known dead

- `baba.wiki.gg` API (2213), `en.namu.wiki` (2213), the Fandom wikis (2213), the imgur album API (2213, 429). The album photographs themselves were read at 2204 and are not re-fetched here.
