# Gather 2220 — blocked and empty routes

Each was tried once unless noted; all are recorded as negative reads, not as evidence of absence in that language.

| Route | Response | What it means |
| --- | --- | --- |
| `noita.huijiwiki.com` (HTML and `api.php`) | 403 | the second Chinese wiki farm is Cloudflare-walled to this client; its Eye page, if any, is unread |
| `tieba.baidu.com` (board and search) | 403 | the Chinese forum route is closed to this client |
| `bbs.nga.cn/thread.php?key=noita` | 200 but “ERROR 2048 / 请登录” | guest reading disabled; login required and not attempted |
| `api.bilibili.com/x/article/view?id=10245623` | `-509` (rate limit) twice, 20 s apart | the Chinese column cited by JachinShen's 2024 post is unread |
| `www.bilibili.com/read/cv10245623/` | 3,326-byte shell | no server-rendered article body |
| `docs.qq.com/doc/DRmtIWkRHRU9TQkpi` | already blocked at step 2162/2165 | not retried, as instructed |
| 5ch Parts 55 and 56 | blocked without an account | not retried, as instructed |
| `w.atwiki.jp/noita/` through the plain client | 403 | readable only through a rendering client; no Eye page exists there either way |
| Steam guide browser, language filter | no URL parameter exposed | guides could only be searched by title/description text |
| YouTube `timedtext` for `owBhrUw7ZUs` and `2qJlhRvHk54` | 0 bytes, three formats | Russian ASR tracks are advertised but not downloadable without a session |
| Reddit `.json` endpoints | HTML shell (blocked) | Arctic Shift used instead |
| Arctic Shift `comments/search?link_id=l72o6c` | `{"data":null,"error":"Timeout"}` | the surviving reply on the January 28 2021 post was not re-read |
| `www.twitch.tv/videos/901816679` | 200, title “VOD - Twitch” | the October 2020 replay remains unverifiable |

| `html.duckduckgo.com/html/` | empty result pages from 17:52 UTC after ~28 queries | later discovery used direct site URLs and site APIs only |
| `www.mojeek.com/search`, `www.bing.com/search` | 5 kB page with no results; unrelated cached page | no third engine available |
| `www.zhihu.com/question/347662352` | 694-byte shell | Chinese Q&A unread |
| `baike.baidu.com`, `tieba.baidu.com/p/8864668989` | 百度安全验证 | Baike entry and the “eyes east of the lake” Tieba thread unread |
| `api.bilibili.com/x/web-interface/view?bvid=BV1HECUB2Edx` | code −412 “request was banned” | the “Noita Apotheosis” puzzle series cannot be dated or quoted |
| `namu.wiki/w/Noita` | Cloudflare “Attention Required!” | Namu wiki article unread; the gg Korean wiki is the edition the community recommends |
| `dic.nicovideo.jp/a/noita` | 403 (CloudFront) | Japanese encyclopedia article unread |
| `wiki.biligame.com` comment block | “请先登陆后发表评论” | no guest view of biligame comments |
| `gall.dcinside.com` search endpoint (`s_type=search_subject_memo`) | returns the default board list for a guest | DCinside reached through a public index only; post comments load by script and were not read |
| `www.pelaaja.fi/?s=Noita`, `pelit.fi/?s=Noita` | no results for the query | Finnish site search yields nothing |
| `muropaketti.com` comment block | not server-rendered | Finnish comment threads unread |

No login, account, form, e-mail or contact was used anywhere in this pass.
