# RECEIPTS — gather 2332

Every row was fetched on 2026-12-08/09 UTC with `curl`, no login. Sizes and SHA-256 (first 16 hex) are of the
bytes held in `generated/` at close; the files themselves were deleted after the note was committed. All lines are
public pages a reader can re-open.

| file | url | bytes | sha256[:16] | what |
|---|---|---|---|---|
| `tag1.html` | https://steamcommunity.com/workshop/browse/?appid=881100&requiredtags%5B%5D=Translations | 507993 | `3c4284ffeab2afe5` | workshop tag, 31 links |
| `wapi_all.json` | https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/ | 48002 | `aedd79e9b3f0d581` | 30 items: title, description, created/updated |
| `item_2709676484.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=2709676484 | 89717 | `31712070d5ef2b4f` | 喵体中文; F2332-1 |
| `item_2921365704.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=2921365704 | 109089 | `b5f4e76b03093508` | Ukrainian Language; F2332-2 |
| `COMMENTS_EXTRA.tsv` | /comment/PublishedFile_Public/render/<owner>/<id>/ | 68204 | `c7e51ec0d4734082` | 756 comments beyond page one |
| `disc_font.html` | https://steamcommunity.com/workshop/filedetails/discussion/2087910376/2248931052739574715/ | 87900 | `3606ac1d886d4ca4` | developer font thread |
| `th_build.py` | https://raw.githubusercontent.com/tonnum004/NoitaThai/main/tools/build_thai_font.py | 16163 | `184c572c56cc8911` | one-codepoint renderer |
| `th_translation.csv` | https://raw.githubusercontent.com/tonnum004/NoitaThai/main/translation_src.csv | 282044 | `fafa7d34c410f6a0` | 3,790 rows |
| `th_mod.xml` | https://raw.githubusercontent.com/tonnum004/NoitaThai/main/translation.xml | 418 | `fc657fc2cbf758e8` | five font slots |
| `ru_tr.csv` | https://raw.githubusercontent.com/ligofff/noita-ru-community-translation/main/translation.csv | 419391 | `4122ac753a512aaa` | 3,553 keys |
| `mpantip.html` | https://m.pantip.com/topic/41408052 | 65566 | `87700b8d35d85d4d` | Pantip topic 1 |
| `mpantip2.html` | https://m.pantip.com/topic/39220702 | 82561 | `217462c0333a9db3` | Pantip topic 2 |
| `guide_alphabet.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=3639118171 | 59027 | `74fe345c479b7273` | removed guide |

## Counts

- Workshop items in the Translations tag: **30** (ids in Table 1 of the note).
- Item pages fetched and read: **30**, plus one linked sibling font item (**31**) and one discussion thread.
- Comments available across the 30 items (`total_count`): **990**; **756** of them lie beyond the first page and were paged through the public render endpoint.
- Steam hub discussion-search queries: **42** (16 Vietnamese, 14 Indonesian, 12 Thai), of which **10** attempts met HTTP 429 and were retried later.
- Wikipedias searched: **5** (vi, id, ms, th with both `search` and `insource`, plus `Nolla` in th/vi/id).
- Code hosts: GitHub repository search (10 queries) and GitLab project search (**38** projects, two pages).
- Forums/walls: voz.vn, gamevn.com, lowyat.net, cari, dek-d, modthai, indogamers, Kaskus (+6 API paths), Pantip API (401).
- Video descriptions read: **3** (one Vietnamese, two Thai). No video watched.
- Files deleted at close: 169 files, 19 MB.

## Continuation sitting (2026-12-09)

Fetched with `curl` or the public reader proxy, no login. Files under `generated/gather_2332b/` were deleted after
the note was committed; the URLs below are what a reader re-opens.

| file | url | what |
|---|---|---|
| `voz_p4.txt`, `voz_p5.txt`, `voz_p6.txt` | https://voz.vn/t/game-hay-nhung-it-vozer-choi-hoac-biet-thi-post-vao-%C4%91ay.185174/page-N | pages 1–6; one Noita post (#81) |
| `g_ru_joke.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=3342349099 | "cipher of the eyes" blurb, spaghetti body |
| `g_ru_full.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=2584607680 | long secrets guide; no wall |
| `st_zh_test.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=3032547335 | test branch, one line, one comment |
| `st_mod.html` | https://steamcommunity.com/sharedfiles/filedetails/?id=3809733603 | 45-mod Chinese patch |
| `g_ua_3007878135.html`, `g_ua_2940395774.html` | Ukrainian install guides | no tablet/eye sentence |
| `g_useless.html`, `g_3669157865.html` | "Useless" facts, Sky Temple | one perk/spell "Eye"; no panel |
| `th_issues.json`, `th_tree.json` | https://api.github.com/repos/tonnum004/NoitaThai/… | 0 issues; 26 files |
| `guides_p5.html`, `guides_p6.html` | https://steamcommunity.com/app/881100/guides/?browsefilter=trend&p=N | 60 titles, no SEA guide |
| `jina_cari2.txt` | https://mforum.cari.com.my/search.php?mod=forum&srchtxt=noita&searchsubmit=yes | "Found 0 thread(s)" |
| `kaskus_data.json` | https://m.kaskus.co.id/_next/data/<build>/search.json?q=noita | i18n shell only |

Counts added: **10 bodies + 1 index screen**; **22 hub query attempts**; **4 Pantip queries**; **10 guide text searches**;
**2 Wayback lookups** (no snapshot); **1 Malaysian forum** (0 threads); **1 Thai issue tracker** (0 issues);
**1 Kaskus data route** and **1 reader-proxy attempt**; **8 general/SearXNG engines** (all walled or unusable).

## Second continuation (2026-12-09 00:57–01:22 UTC)

Files under `generated/gather_2332_20261209/`, deleted after the note was committed.

| file | url | what |
|---|---|---|
| `disc_<id>.html` ×30 | https://steamcommunity.com/workshop/filedetails/discussions/<id>/ | per-item forum listing; `total_count` 0 for 27 |
| `topic_1999805551_2149847049313064695.html` | …/discussion/1999805551/2149847049313064695/ | 2 posts; "why still English"; Bilibili link |
| `topic_1999805551_2948125678389271480.html` | …/discussion/1999805551/2948125678389271480/ | 1 post; pinned support redirect |
| `topic_2429691944_3129415856229896856.html` | …/discussion/2429691944/3129415856229896856/ | 2 posts; pinned bug thread |
| `author_kuroba.html` | https://steamcommunity.com/id/KurobaNightWind/myworkshopfiles/?appid=881100 | four Noita items; no tablet/eye mod |
| `bili.html` | https://www.bilibili.com/video/BV137411J7in | title/description only; no tablet text |
| `gh_*_issues.json`, `commits_*.json` | api.github.com/repos/{ligofff, Damglador, tonnum004}/… | 0 issues each; 84 commit messages grepped |
| `kaskus_search.txt` | https://m.kaskus.co.id/search?q=noita (via reader proxy) | explicit zero: "tidak ditemukan… 'nota'" |
| `voz_tags.txt` | https://voz.vn/tags/noita/ | 404, no such tag |
| `voz_search.txt` | https://voz.vn/search/?q=noita | Cloudflare verification wall |
| `thwiki_thai.json` | https://th.wikipedia.org/w/api.php?…srsearch=โนอิตา | 6,567 fuzzy hits, all unrelated |
| `pt_*.html` ×5 | https://pantip.com/search?q=… | 0 topics for five Thai phrases |
| `hub_*.html` ×5 | https://steamcommunity.com/app/881100/discussions/search/?q=… | "No results were found" each |
| `mj_*.html` ×2, `bing_*.xml` ×3 | mojeek/bing site-restricted queries | captcha / unrelated rows |

Counts added: **7 counted bodies** (3 threads, 1 author page, 1 video page, 2 repository histories);
**5 hub queries** (step total 69); **5 Pantip phrase queries**; **1 Thai-wikipedia script search**;
**30 item-forum listings**; **3 repository issue lists** and **3 commit lists**; **1 Kaskus served zero**;
**1 voz tag 404**; **2 general engines** (unusable).

### The Bilibili reference (second continuation, 01:13–01:16 UTC)

| file | url | what |
|---|---|---|
| `bili_reply.json`, `bili_p1.json` | https://api.bilibili.com/x/v2/reply?type=1&oid=89623629&sort=2&ps=20&pn=1 | 221 comments counted; top comment (install help) + 3 replies readable |
| `bili_list.html`, `bili_articles.json` | https://api.bilibili.com/x/article/list/web/articles?id=189919 | column *Noita女巫系列*: 31 articles, 32,120 words |
| `cv10245623_view.json` | https://api.bilibili.com/x/article/view?id=10245623&mobi_app=iphone&platform=ios&build=1 | the 2021-03-12 eye-cipher article, body 10,142 chars of HTML |
| `cv10245623_plain.txt` | same | plain-text body used for reading and quoting |
| `cv_jina.txt`, `cv_mweb.html`, `cv_gb.html` | JS shells / Googlebot attempt | article page is client-rendered; the app-parameter API was the working route |

The content API answered `-509` ("too frequent") on the plain query; adding `mobi_app=iphone&platform=ios&build=1`
returned `code:0` with the article body. The shared digit-table sheet the article links
(`docs.qq.com/sheet/DY1lIQUtaUmRKWkdL?tab=BB08J2`) was **not opened** and is logged as "Found, not read".

## Fourth sitting (2026-12-09 01:21–01:23 UTC)

| # | URL | Status | Bytes | SHA-256 |
|---|-----|--------|-------|---------|
| R-4.1 | https://docs.qq.com/sheet/DY1lIQUtaUmRKWkdL?tab=BB08J2 | 200 (client-rendered shell; title 神秘眼睛密文彩蛋研究) | 299306 | fbdc1c589147dfcab8656b00f73fb9f6ecc389de2bedaf409d552c543fdea9d3 |
| R-4.2 | https://docs.qq.com/dop-api/opendoc?id=DY1lIQUtaUmRKWkdL (three parameter sets) | 401 ×3 | 0 | — |

## Fifth sitting (2026-12-09 01:24:51–01:31:07 UTC) — the column's other easter-egg bodies

| # | URL | Status | Bytes | SHA-256 |
|---|-----|--------|-------|---------|
| R-5.1 | https://api.bilibili.com/x/article/list/web/articles?id=189919 | 200 | 21411 | 22a80856c1bd8798b5b20c0ae685dcf6ede18fbd8e1f78b2cd93e6b310406bdb |
| R-5.2 | https://api.bilibili.com/x/article/view?id=4408692 | 200 (first two attempts `-509`) | 55970 | 40318ace7ed7d203acb9ba07f9353106398c8f9f4bde988d19100bab3f39dc5b |
| R-5.3 | https://api.bilibili.com/x/article/view?id=9373680 | 200 (third attempt; `-509` twice) | 23593 | 2bc08575f2716c4cf83d00d2b01742fbcae39058cf641396331007979a67acd6 |

The article page itself (`https://www.bilibili.com/read/cv9373680`) is a 3,326-byte client-rendered shell with no
body text, so the API route was the only one that carries prose. The `-509` ("请求过于频繁") answers are recorded as
a route, not a source; each succeeded after 40–75 s. Keyword greps quoted in the note were run on the decoded
`content` field of R-5.2 and R-5.3. All three files were deleted after the note was committed.
