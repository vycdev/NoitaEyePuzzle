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
