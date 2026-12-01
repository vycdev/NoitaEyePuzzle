# Routes tried, step 2222 (2026-12-01)

All requests used a generic client name (`eye-puzzle-research/1.0`), two at a time at most, with a short
pause between calls. No login, account, form, comment, paywall or certificate bypass.

## Development blog

| Route | Result |
| --- | --- |
| `https://devlog.noitagame.com/` (live) | `SSL: no alternative certificate subject name matches target host name 'devlog.noitagame.com'`; not bypassed, per the task. |
| `http://devlog.noitagame.com/` | 301 to HTTPS; the HTTPS target has the certificate-name mismatch. |
| `https://nollagames.tumblr.com/post/<id>` (live) | Serves a JavaScript "Checking your browser…" shell; no body. |
| Wayback CDX `devlog.noitagame.com*` | 244 URL keys; 49 post IDs individually captured. |
| Wayback `sitemap1.xml` (2022-12-24) | 115 `<loc>` entries, 114 `/post/` URLs; the archive's own scope. |
| Wayback `/`, `/archive`, `/page/2`, `/page/3`, `/rss` | Landing and pagination captures; used for the 2019 post body and the first posts. |
| Wayback root captures 2019-09-26, 2019-12-20, 2020-03-14 | The 2019-09-28 launch-thanks post and its binary string survive in the root captures, not in the post file. |
| 39 archived post pages | Body readable; 10 other captured post IDs are Tumblr shells. |
| 75 remaining posts | No body capture; known only from the sitemap slug. |

## Environmental Station Alpha

| Route | Result |
| --- | --- |
| `steamcommunity.com/sharedfiles/filedetails/?id=455408513` | Full guide body, 367 text lines; posted 2015-06-04. |
| `steamcommunity.com/sharedfiles/filedetails/?id=815227072` | Full guide body, 1,039 text lines; posted 2017-02-13. |
| `steamcommunity.com/sharedfiles/filedetails/?id=432988231` (Alien Language Cypher) | Returned a generic Steam shell with no guide body on this request; the quote and date are taken from the search result and from step 2213's read. Not counted as a new body. |
| `steamcommunity.com/app/350070/discussions/0/357284767246911935` | Opening post plus eight replies, 2016–2025. |
| `steamcommunity.com/app/350070/discussions/0/152393186495609543` | Opening post plus three replies, 2017–2023. |
| `environmental-station-alpha.fandom.com/wiki/Endings` (live) | Cloudflare "Just a moment…" shell. |
| Wayback `.../wiki/Endings` 2023-05-22 | Full page from the archive. |
| Wayback `.../wiki/Mwyah` 2022-12-06 | Full page; no eye/language text. |
| `esa.wiki.gg/wiki/Endings` | `Not authorized - wiki.gg`. |
| `lparchive.org/Environmental-Station-Alpha/` | Index and intro; LP began 2015-12-29. |
| `lparchive.org/Environmental-Station-Alpha/Update%2013/` | Video landing page only, 23 text lines; no transcript. |
| `old.reddit.com/r/metroidvania/comments/golkag/...` | Returned a two-line shell; not read. |
| `en.namu.wiki/w/Environmental%20Station%20Alpha` | Full page, last modified 2026-08-27; completion percentages and endings. |
| `outsidergaming.com/games-with-hidden-post-game-content` | 2025 listicle; ESA entry read. |

## Hempuli's blog

| Route | Result |
| --- | --- |
| `https://www.hempuli.com/blog/` | Index, 10 posts; tags and 67 pagination links. |
| `index.php?page=2..8` | 10 posts per page; titles and dates. |
| `index.php?rule=month&ruleid=2015xx / 2019xx / 2021xx` | Month archives; ESA release posts and 2019 patch post. |
| `index.php?rule=id&ruleid=278,279,280,283,291,312,470,473,654,661` | Bodies read. |
| `index.php?rule=tags&ruleid=ESA` | 10 ESA-tagged posts; no 2021–2025 ESA secret retrospective. |

## Baba Is You and Crayon Physics Deluxe

| Route | Result |
| --- | --- |
| `steamcommunity.com/sharedfiles/filedetails/?id=3279757753` (Baba Is Easy) | Full guide; map-as-level chain; already covered by 2213. |
| `gamedeveloper.com/design/designing-i-baba-is-you-i-s-delightfully-innovative-rule-writing-system` | 2019 Q&A; meta-structure quote already at F2213-26. |
| `gamepilgrim.com/2019/04/06/developer-interview-hempuli-oy/` | 2019 interview; "I semi-intentionally left details vague"; design-habit background. |
| `redbull.com/us-en/baba-is-you-interview` | 2019 interview; eliminating alternative solutions. |
| `gdcvault.com/play/1026628/Reading-the-Rules-of-Baba` | Session description only; talk body behind the Vault. |
| `gamesnow.aalto.fi/arvi-teikari-2023` | 2023 talk abstract only; no body. |
| `crayonphysics.com/` and FAQ | Front page; "old secret key" resender; 70+ levels; editor. |
| `adventuregamers.com/article/puzzling_misadventures_crayon_physics_deluxe_your_doodles_are_bugged` | 2011 article; three flags and Playground. |
| `en.wikipedia.org/wiki/Crayon_Physics_Deluxe` | Release, editor, Playground. |
| `lparchive.org/Crayon-Physics-Deluxe` | 2009 LP; 120-star final island. |
| `en.namu.wiki/w/Crayon%20Physics%20Deluxe` | 2025 revision; three flags, 120-star gate, END level. |

## Stage 4 routes

| Route | Result |
| --- | --- |
| `noita.wiki.gg/wiki/Game_Lore` | Creation myth and water bird; already F2213-48. |
| `noita.wiki.gg/wiki/Lake` | Lake island, effigy, Essence of Spirits; already covered. |
| `vapriikki.fi/nayttelyt/noita-peli-idean-pitka-matka` | 2021 exhibition page; no touring photographs. |
| Kouvola 2022 query (`Pelien Kalevala`, Noita) | Programme and annual-report text only; no display photograph. |
| Myyrmäki 2023 query (Noita näyttely) | No Noita touring page or photograph. |
| Flickr / Instagram | Already closed at F2218-63 (script shell / login wall); not retried. |
