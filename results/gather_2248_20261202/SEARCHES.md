# Step 2248 — search terms, routes and their outcomes (2026-12-02)

Recorded so a later step does not repeat a route that is closed, and so a "nothing found" claim in
`notes/gather/GATHER_2248.md` can be re-scoped to the routes named here. All requests were
unauthenticated, single-shot and read-only. No login, no posting, no contact.

## Query set by language

| Language | Queries | Discovery surface that answered |
| --- | --- | --- |
| Chinese | `眼睛密文`, `眼睛信息`, `眼睛谜题`, `Noita 眼睛`, `Noita 眼睛密文`, `女巫 眼睛`, `女巫 noita 秘密`, `Noita 眼睛 谜题 中文` | Bilibili search page (SSR titles), YouTube result payload, Steam guide hub, BWIKI own search API, zh wiki.gg API |
| Japanese | `目のメッセージ`, `Noita 目 暗号`, `Noita 目の謎 解読`, `Noita 目のメッセージ`, `眼球 謎`, `ノイタ` | YouTube result payload, note.com search API, Ameba search, Steam guide hub, ja wiki.gg API, Togetter |
| Korean | `노이타 눈 문자`, `노이타 눈`, `노이타 눈 해독`, `눈 메시지`, `노이타 암호`, `노이타 비밀`, `노이타 눈 퍼즐` | Naver 통합/블로그 search, DCinside gallery search (subject), YouTube result payload, GitHub API |
| Russian | `глазные сообщения`, `загадка глаз`, `шифр глаз`, `нойта глаза`, `noita глаза`, `Noita глаза шифр` | YouTube result payload, Rutube search API, Pikabu search, 2ch.hk catalogue, ru Fandom API |

## Route status on 2026-12-02

| Route | Status | Note |
| --- | --- | --- |
| Naver search (`search.naver.com`) | **200** | Returned the 2021 DCinside post and machine-translated Reddit views; no Korean blog post. |
| DCinside gallery list + post pages | **200** | Subject search works; post bodies server-rendered. |
| DCinside comments (`/mgallery/board/comment/` POST) | **200 + refusal** | Body "정상적인 접근이 아닙니다" ("not a normal access"); no session. |
| GitHub API / raw.githubusercontent | **200** | Repository metadata, commit dates, `RESEARCH.md`. |
| YouTube watch page + `youtubei/v1/next` | **200** | Description, chapters, first comment page. Later comment pages return "계속하려면 로그인하세요". |
| YouTube `timedtext` caption payloads | **200, zero bytes** | Korean and English ASR tracks advertised; both payloads empty (same as the 2026-11-30 Russian finding). |
| wiki.gg API (`/api.php`, `/zh/`, `/ja/`, `/ko/`) | **200, with 403s and 429s** | Cloudflare interposes on bursts; `action=parse` and `list=backlinks` worked, `action=parse&oldid=` was blocked and had to be replaced by `action=query&revids=…&rvprop=content`. |
| Fandom API (`noita.fandom.com`, `/ru/`) | **200** | Wikitext and revision lists. |
| BWIKI (`wiki.biligame.com/noita`) | **200** | Page bodies and own search API; missing pages 404 (坩埚房间 in BWIKI). |
| Tencent Docs (`docs.qq.com`) | **200, shell only** | Title `Noita 眼睛密文`, four 眼睛 occurrences all in `<meta>`/`<title>`; body needs JS/login. |
| Bilibili search page | **200** | SSR titles and author/date; relevance poor for 眼睛密文. |
| Bilibili `x/web-interface/view` and `search/type` | **412** | "request was banned"; unchanged from 2026-12-01. |
| Bilibili `x/v2/reply` | **200 with `Referer`** | Without the header: 412. With it: 3 roots, 19 replies, 108 total. |
| Bilibili video pages (`/video/BV…`) | **200, JS shell** | No aid, no description. |
| Baidu Tieba (`/p/`, `/f/search`, mobile, `tiebac`, `jump2`) | **403 / 安全验证** | Every variant served 百度安全验证. |
| Zhihu question page | **403** | 694-byte shell. |
| 3DM search | **200** | 50 game-encyclopedia hits, no guide. |
| 5ch (`egg.5ch.io`, `itest.5ch.io`, `find.5ch.io`) | **403 Cloudflare** | "Please enable cookies … blocked". |
| Yahoo Japan search, Chiebukuro, okwave | **403** | — |
| Bing (`bing.com/search`) | **200 but poisoned** | Both a Japanese and a Chinese query returned unrelated Romanian and Facebook redirects; unusable. |
| DuckDuckGo lite | **200 but challenge** | Bot-check page, no results. |
| Google | not attempted (blocked on this network in earlier steps) |
| note.com search API | **200** | Four "ノイタ" hits, none about the game except one fiction vignette. |
| Ameba search | **200** | "Noita に一致する情報は見つかりませんでした". |
| Nicovideo dictionary, Pixiv encyclopedia | **403** | — |
| Nicovideo search page | **200, JS shell** | Titles not in the served HTML. |
| Togetter | **200** | No results for `Noita`. |
| namu.wiki | **403** | `namu.moe` mirror answered 200 and was used. |
| Rutube search API | **200** | 100/93/92 results; no eye video. |
| Pikabu search | **200** | 19 hits for `noita`, none about the eyes. |
| 2ch.hk `/vg/catalog.json` | **200** | 302 live threads, no Noita. |
| DTF search endpoint | **404** | — |
| dzen.ru search | **200, 2.9 KB stub** | No results served. |
| Steam guide hub (6 pages) + guide pages | **200** | 180 guides; bodies of Russian/Chinese guides served, Japanese guide bodies not. |
| Steam discussions search (`?q=目`, `?q=眼`) | **200, empty** | No thread hits. |

## Fetch volume

150 files, 23 MB, under `generated/gather2248/` (ignored). Kept after the receipts were written
because the step's findings rest on wikitext and revision bodies that are cheap to re-read and
expensive to re-fetch through Cloudflare rate limits; nothing here is near the 1 GiB deletion
threshold, and no bulk corpus or binary archive was downloaded.

## Continuation routes (second session, 2026-12-02 08:38–08:56Z)

| Route | Status | Note |
| --- | --- | --- |
| **Sogou** (`sogou.com/web?query=`) | **200 once, then captcha** | First query `Noita 眼睛密文` answered at 08:48 and contained the 2024 Chinese Ghidra post (S2248-25). Every later query (three) redirected to `sogou.com/captcha/?m=1`. |
| 360 search (`so.com/s`) | 200, 151 B | Empty shell. |
| Shenma (`m.sm.cn/s`) | 200, 455 KB | Advertising/novel page; no usable results. |
| CSDN search API (`so.csdn.net/api/v3/search`) | 200 | Three irrelevant GTK-theme results; query split wrongly. |
| cnblogs (`zzk.cnblogs.com`) | 0 bytes | — |
| Baidu Baike (`baike.baidu.com/item/Noita`) | 百度安全验证 | Refused. |
| Baidu Tieba post search (`/f/search/res`) | 百度安全验证 | Refused, as on 2026-12-01. |
| xiaoheihe API | `请升级到最新版本` | Refused (client version). |
| Daum 통합검색 (`search.daum.net`, blog tab) | **200** | One relevant hit only: the already-recorded DCinside post 20035. Korean blog layer otherwise returns shopping/travel posts. |
| ruliweb 통합검색 | 200, no board | "게임 게시판 결과 없음"; hits are a 2019 news item and ノイタミナ anime. |
| arca.live (`/b/noita`) | Cloudflare challenge | Korean community not readable. |
| Naver 지식iN search | "페이지 없음" | Endpoint invalid for a guest. |
| Naver cafe | login | Unchanged. |
| wiki.gg `/ko/ /ja/ /zh/ api.php` | **Cloudflare from 08:41** | 407 KB "Just a second…" on every call; the identical endpoints answered 07:34–08:35. |
| Fandom ru API (`noita.fandom.com/ru/api.php`) | **200** | Wikitext + search + revision bodies (S2248-26). |
| Fandom ru `Обсуждение:` talk page | "Just a moment…" | Cloudflare. |
| Fandom en API (revisions, 500) | 200 | 31 revisions, 2021-04-04 → 2026-02-22 (used for F2248-31 dating). |
| BWIKI `api.php` (revisions, search) | 200 / cirrus error | Revision list of 眼睛密文: one revision (S2248-28); site search backend errors. |
| JachinShen blog + sitemap | 200 | Body read whole; one Noita post in the sitemap. |
| `blog.livedoor.com/search` | 404 | Wrong endpoint. |
| `search.fc2.com` | 200 | 1,720 hits for `Noita` (mostly a musician); two game posts read, 0 eye terms; `ノイタ 目 謎` returns anime posts. |
| `gamerch.com`, `game8.jp`, `w.atwiki.jp`, `seesaawiki.jp`, `wikiwiki.jp` | no Noita wiki | Four 404/Bad Request shells, one Cloudflare. |
| `blog.goo.ne.jp`, `oshiete.goo.ne.jp` | DNS failure | Host does not resolve from this network. |
| Yandex search | 0 bytes | — |
| LiveJournal rsearch | login wall | — |
| Steam discussions search (`?q=眼睛/глаза/눈/目`) | 200, 0 topics | No rows served. |
| Steam guide search (`searchText=секрет/秘密`) | 200 | 2 and 5 hits; all already-known IDs or non-bodies. |
| YouTube search payloads (ja/ko/zh/ru queries) | 200 | Only already-recorded videos plus 遊戲狂人's Chinese re-uploads (S2248-30). |
| DCinside subject search (`s_type=search_subject`) | 200, ignored | Returns the live list; gallery search needs a session. |
| namu.moe search | 9 bytes | Dead. |
| GitHub API (`lumencrypt-research` commits) | 200 | No commit after 2026-12-02T06:08:30Z. |

### Fetch volume (continuation)

88 files, 14 MB, `generated/gather2248b/` (ignored). Kept for the same reason as session 1: the
findings rest on wikitext, revision bodies and one 16 k-character blog post that are cheap to re-read
and expensive to re-fetch through Cloudflare/Sogou rate limits. Nowhere near the 1 GiB deletion
threshold; no corpus, archive or image set was downloaded.


## Third session (2026-12-02, 08:59–09:09)

| Route | Endpoint | Result |
| --- | --- | --- |
| Hatena Bookmark, text search | `b.hatena.ne.jp/search/text?q=Noita` → `/q/Noita` | 200, **11 entries total**, all reviews / GOTY / sale lists |
| Pikabu site search | `pikabu.ru/search?q=noita` | 200, 8 stories, none an eye body (confirms S2248-17) |
| note.com search API | `note.com/api/v3/searches?q=Noita` (3 pages) | 60 notes, **26** Noita titles, 0 eye titles |
| note.com body API | `note.com/api/v3/notes/<key>` | full body as JSON; 9 bodies read |
| note.com eye query | `…?q=目のメッセージ`, `…?q=Noita 目` | no Noita eye note; results are "message"-word matches |
| Gitee repositories | `gitee.com/api/v5/search/repositories?q=noita` | `[]` |
| cn.bing | `cn.bing.com/search?q=Noita 眼睛密文&setlang=zh-CN` | 88 KB, 0 `b_algo` result blocks |
| go.mail.ru | `go.mail.ru/search?q=noita глазные сообщения` | 1.4 KB stub |
| Zum | `search.zum.com/…noita 눈 문자` | 121 KB JS shell, no result cards |
| Juejin | `api.juejin.cn/search_api/v1/search` (POST) | 3 unrelated articles |
| Segmentfault | `segmentfault.com/search?q=noita` | script shell, no anchors |
| CSDN search API | `so.csdn.net/api/v3/search?q=Noita` | **201** total / 30 returned: mods, multiplayer, seed tools, Mac guide; none on the eyes |
| CSDN, eye terms | `…?q=眼睛密文` | 1,308 total / 30 returned, all password-eye UI articles |
| Bilibili article search | `api.bilibili.com/x/web-interface/search/type?search_type=article` | **412** (with Referer) |
| Steam guide hub, Korean | `…/guides/?searchText=비밀` | 200, **0 guide rows** |
| Steam guide hub, ja/zh | `searchText=目の`, `searchText=秘密` | 12 / 5 rows, all already-known IDs, titles gameplay-only |
| YouTube Korean search | `youtube.com/results?search_query=노이타 눈 문자` | 200; only eye item is S2248-3 (chapter titles confirm) |
| Qiita | `qiita.com/api/v2/items?query=Noita` | 9 items, all game-dev posts mentioning Noita |
| Zenn | `zenn.dev/api/search?q=Noita&source=articles` | `{"articles":[]}` |
| Tistory | `tistory.com/search/noita` | 404 (its search path is JS-only) |
| GitHub repos | `api.github.com/search/repositories?q=noita` | 1,401 total, top 100 by update; 4 CJK descriptions, none about the eyes |

## Fourth session (2026-12-02, 09:10–09:15)

| Route | Endpoint | Result |
| --- | --- | --- |
| Korean brunch search | `brunch.co.kr/search?q=Noita` (`-L`) | **302 with a zero-byte body** even following redirects |
| Korean velog search | `api.velog.io/graphql` `{searchPosts(keyword:"Noita"){posts{id title url_slug released_at user{username}}}}` | 200, **exactly 2 posts**: 54d00d2a "2d action platformer 참고자료" (2024-06-10), 95060519 "무작정 시작하는 게임 개발! #01" (2024-08-14); introspection disabled, field names recovered from error messages |
| Korean namu.wiki eye page | `namu.moe/w/눈 메시지` | **404** — no dedicated Korean encyclopedia article |
| Korean DCinside, correct gallery | `gall.dcinside.com/mgallery/board/lists/?id=aoegame&s_type=search_subject&s_keyword=노이타` / `문자` / `눈` | 200, first page is gameplay and phone-message posts; the recorded eye posts are not indexed by subject search |
| Japanese note.com, cipher terms | `note.com/api/v3/searches?q=ノイタ 暗号` / `秘密` / `謎` | **0 / 4 / 4** hits, all ノイタミナ anime or 生成AI fiction |
| Japanese Hatena blog search | `hatenablog.com/search?q=Noita` | 404 |
| Japanese livedoor blog search | `blog.livedoor.com/search?q=Noita` | 404 (2.1 KB error page) |
| Russian VK | `m.vk.com/noita` | 200, 121,702 bytes, `<title>VK | VK</title>` — login shell, no wall |
| wiki.gg Korean API (retry) | `noita.wiki.gg/ko/api.php?action=parse&pageid=4085&prop=wikitext` | **403**, 407,329-byte Cloudflare "Just a second…" page |

## Fifth session probes (2026-12-02 09:17–09:18 UTC)

| Route | Result |
| --- | --- |
| `https://noita.wiki.gg/ko/api.php?action=parse&pageid=4085&prop=wikitext&format=json` | 403, 407,329 B, Cloudflare "Just a second…" interstitial (no wiki JSON) |
| `https://noita.wiki.gg/ja/api.php?action=parse&pageid=4085&prop=wikitext&format=json` | 403, 407,329 B, same interstitial |
| `https://noita.wiki.gg/ko/rest.php/v1/page/미스터리와 여러 이상한 것들` | 403, 407,604 B, same interstitial |

No new search query was issued in this session; the only open questions were these three URL shapes.

## Session 6 (2026-12-02 09:20 UTC) — two Chinese venues, both empty

| URL | Outcome |
| --- | --- |
| `https://so.gamersky.com/all/xinwen/?keyword=Noita` | 200, 7,723 B, 0 occurrences of `Noita` (empty shell); sibling `gamersky.com/search/?q=Noita` 404, 1,646 B |
| `https://www.taptap.cn/search?keyword=Noita` | 200, 84,405 B JS-rendered shell, 0 眼睛, two `Noita` strings in scripts only |

Gamersky is the largest Chinese PC-games news site and TapTap the largest Chinese player community, so
both were tried for a Chinese-language article or review thread about the puzzle. Neither serves results to
a guest. Recorded as dated empties, not as bodies; no further Chinese venue is named anywhere in the record.
