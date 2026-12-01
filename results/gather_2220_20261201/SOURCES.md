# Gather 2220 — retrieval receipts

Read-only pass, 2026-12-01. Client string `gather-readonly/1.0`; no cookies, no logins, no accounts, nothing posted. Every page below was fetched once (bilibili and the YouTube caption URLs twice at most) and parsed locally under ignored `generated/gather2220/`.

## Wiki and encyclopedia APIs

| Route | Request | Result |
| --- | --- | --- |
| noita.wiki.gg/zh `api.php` | revisions + parse of 眼睛密文 | 8 revisions 2022-04-09T11:51:15Z → 2025-06-10T03:14:01Z; wikitext 1,161 characters; first revision 2,082 bytes and wholly in English |
| noita.wiki.gg/ja `api.php` | revisions + parse of 目のメッセージ | 2 revisions, both 2026-10-09 (11:42:32Z, 11:46:52Z), 15,086/15,080 bytes; wikitext 7,455 characters |
| noita.wiki.gg/ko `api.php` | revisions + parse of 눈 메시지 | 5 revisions 2026-05-13T07:00:42Z → 2026-10-09T11:45:29Z; wikitext 7,520 characters |
| noita.wiki.gg `api.php` | `prop=langlinks` on Eye Messages | ja, ko only |
| noita.wiki.gg `api.php` | `list=search&srsearch=ADFGX` | 0 hits |
| noita.wiki.gg `api.php` | last ten revisions of the English Eye Messages | 2024-12-15T18:55:33Z → 2026-10-09T11:45:07Z (Nsfisis) |
| noita.wiki.gg `api.php` | `meta=siteinfo&siprop=interwikimap` | prefixes en, fr, ja, ko, mw, tr, w, wikipedia, zh; `/fr/` and `/tr/` answer 302 |
| noita.fandom.com/ru `api.php` | revisions, parse of Eye Messages, move log | 6 revisions 2026-02-20T07:35:22Z → 2026-07-18T17:25:50Z; wikitext 7,892 characters; move Buried Eye → Eye Messages at 2026-02-22T05:35:57Z |
| noita.fandom.com/zh `api.php` | revisions of 眼睛密文 | 6 revisions 2022-04-09 → 2022-08-09 |
| noita.fandom.com `api.php` | `list=search&srsearch=ADFGX`; `Buried Eye` revisions and parse | 0 hits; Buried Eye created 2020-11-19 by FlyMolo1337 |
| noita.fandom.com/{de,fr,es,pl,pt-br,it,ko,tr,zh,ja,ru} `api.php` | `meta=siteinfo` | only tr, zh, ja, ru exist (404 elsewhere) |
| wiki.biligame.com/noita `api.php` | parse + revisions of 眼睛密文 | 1 revision, 2024-10-29T10:51:34Z, “原站同步,尝试清除外链” |
| fi.wikipedia `api.php` | parse + revisions of Noita (videopeli); talk page | 6 revisions 2021-01-02T16:15:10Z → 2023-07-11T03:33:12Z; talk page missing |
| de.wikipedia `api.php` | parse of Noita (Computerspiel) | 8,052 characters, no puzzle vocabulary |
| ru.wikipedia `api.php` | parse + revisions of Noita (игра) | 11,655 characters, 30 revisions 2020-10-17T12:06:35Z → 2024-01-09T20:50:51Z |
| zh.wikipedia `api.php` | parse + revisions of Noita | 8,196 characters, 8 revisions 2023-03-27T16:47:37Z → 2026-11-30T10:54:19Z |
| ja.wikipedia `api.php` | `list=search&srsearch=Noita` | no Noita article |

## Articles, blogs, videos, forums

| Route | Result |
| --- | --- |
| scienceblogs.de Cipherbrain, German post of 2021-08-07 | 121,705 bytes; `article:published_time` 2021-08-07T20:18:16+00:00; 8 comments read whole |
| scienceblogs.de Cipherbrain, English twin | 101,608 bytes; `article:published_time` 2021-08-07T20:17:54+00:00; no reader comments on this copy |
| scienceblogs.de Cipherbrain, German follow-up of 2022-12-20 | 3 comments read whole; `article:published_time` 2022-12-20T23:02:55+00:00 |
| scienceblogs.de site search `?s=Noita` | exactly two Noita posts |
| steamcommunity.com discussion search: Auge / глаз / 眼 / silmä | 4 / 4 / 0 / 70 entries |
| t.me-style and forum routes | see BLOCKS.md |
| youtube.com search result pages (ru, ja, zh, de) | Russian queries returned 18 distinct videos, of which two were new to this repository |
| youtube.com/watch?owBhrUw7ZUs, ?2qJlhRvHk54 | descriptions and upload dates recovered; `captionTracks` lists `ru`/`asr` but `timedtext` returned 0 bytes in XML, `fmt=json3` and `fmt=vtt` |
| youtube.com/watch?9cbJOP-dYmM, ?nCOzdB5LmkY | descriptions only; no caption track exposed |
| youtube.com upload pages for `hmOzG9dkPJQ` (Italian-looking hit), `owBhrUw7ZUs`, `2qJlhRvHk54` | one English original under an auto-localised title, two genuinely Russian uploads |
| atwiki noita front page | JSON-LD `dateModified` 2019-12-03T14:49:12+09:00 |
| Qiita `api/v2/items?query=Noita` | 9 items, none on the Eyes |
| arctic-shift.photon-reddit.com `posts/ids` | titles recovered for l72o6c, jzhm81, ub5hmk |
| arctic-shift.photon-reddit.com `comments/search?link_id=l72o6c` | `{"data":null,"error":"Timeout"}` on the one attempt |

## What was kept

Nothing above about 1 GiB. The fetched HTML/JSON bodies (about 6 MB in total) were deleted at close; only this receipt file and the note remain. No bulk text, no images, no captions, no audio.

## Second session (17:38:33–18:42 UTC)

Client string `Mozilla/5.0 (research-read)`; two requests per site at most, one second apart, no cookies. Bodies kept under ignored `generated/gather2220b/`.

| Route | Request | Result |
| --- | --- | --- |
| `html.duckduckgo.com/html/` | 28 POST queries in ru/ja/zh/fi/ko/es through 17:52 UTC | working until 17:52, then empty result pages; not retried |
| `www.mojeek.com`, `www.bing.com` | one query each | 5 kB of nothing; an unrelated cached page |
| `habr.com/ru/rss/search/?q=Noita` | RSS | 10 posts, 2020-04-24 → 2026-11-30 |
| `pikabu.ru/search?q=Noita` | cp1251 HTML | tag/list page; the word *noita* is a demonstrative in Russian, all hits unrelated |
| `dtf.ru/games/3199461…`, `dtf.ru/games/3704667…` | two long reads | 154,827 and 188,436 characters; *глаз* 0 in both |
| `igromania.ru/search/?q=Noita` | site search | 8 Noita items, all release/update news |
| `steamcommunity.com/app/881100/guides/?browsefilter=toprated&p=1..6` | six hub pages | ~180 guides, ~60 non-Latin titles in seven languages |
| `steamcommunity.com/sharedfiles/filedetails/?id=…` | 2584607680, 3342349099, 3016917426, 3381416324, 2825828138 | added 2021-08-28, 2024-10-03, 2023-08-08, 2024-12-12, 2022-06-25 |
| `gall.dcinside.com/mgallery/board/view/?id=noita&no=…` | 20035, 20025, 18043, 17337 | 2026-11-26, 2026-11-22, 2025-07-04, 2025-01-08 |
| `noita.fandom.com/ja/api.php` | `list=search` (目のメッセージ, 暗号, 眼球, 謎), `parse` of Noita神話 and クリアへのヒント, `prop=revisions`, `siteinfo` | 537 articles / 3,172 edits; Noita神話 2022-03-20 → 2022-08-30 |
| `noita.wiki.gg/ja/api.php` | `parse` of パズル and 埋もれた目, `prop=revisions` | パズル created 2025-02-22; 埋もれた目 created 2023-11-15 |
| `noita.fandom.com/tr/api.php` | `list=search&srsearch=göz`, `siteinfo` | 163 articles; no content page |
| `zh.moegirl.org.cn/Noita` | page | 43,092 characters of text; 眼 only for 三眼 |
| `www.gcores.com/articles/{193573,115428,132675}` | three pages | no 眼睛, no 谜 in served HTML |
| `baike.baidu.com/item/Noita/54147954`, `tieba.baidu.com/p/8864668989` | two pages | 百度安全验证 (Baidu security check) |
| `api.bilibili.com/x/web-interface/view?bvid=BV1HECUB2Edx` | API | code −412 “request was banned”; watch page a JS shell |
| `wiki.biligame.com/noita/眼睛密文` | page | comment box requires login |
| `namu.wiki/w/Noita` | page | Cloudflare “Attention Required!” |
| `dic.nicovideo.jp/a/noita` | page | 403 CloudFront |
| `www.zhihu.com/question/347662352` | page | 694-byte shell |
| `muropaketti.com/…suomalaistudion-noita…` | page | published 2017-07-26; 84,904 characters; no *silmä*/*salais* |
| `pelaaja.fi/?s=Noita`, `pelit.fi/?s=Noita`, `www.v2.fi/haku/?q=Noita` | site searches | no Noita items |
| `ru.wikipedia.org`, `zh.wikipedia.org`, `fi.wikipedia.org`, `de.wikipedia.org` `api.php` | `prop=revisions` and `parse` of the four talk pages | ru talk exists (2020-10-17, banners only); zh talk banners only; fi and de missing |
| `www.youtube.com/results` for 目のメッセージ and 眼睛密文 | two search pages | 19 and 16 video renderers; only English or unrelated Japanese items, plus the two Traditional-Chinese re-uploads already logged |
| `www.youtube.com/watch?v=n87Owj8PF1Y` | page | 2020-02-23, about the pyramid; no 眼睛 |

## What was kept (second session)

Nothing above 1 GiB. The fetched HTML/JSON bodies (about 8 MB) were deleted at close; only this receipt file and the note remain.
