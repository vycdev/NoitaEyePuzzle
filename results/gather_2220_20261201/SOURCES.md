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
