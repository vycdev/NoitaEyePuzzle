# Step 2251 receipts — routes, statuses, dates

All requests from this Mac on **2026-12-02**, anonymous (no login, no account, no post, no
vote). User agent, where one was sent, was a plain browser string; nothing was done to
defeat a bot challenge.

## wiki.gg

| route | status | note |
| --- | --- | --- |
| `https://noita.wiki.gg/api.php?action=parse&page=Eye_Messages&prop=wikitext` | 403 | 580,259-byte "Blocked - wiki.gg" page, reference ID `a63959841b4de4b6` ("You have automatically been blocked") |

Wayback (all 200 unless noted):

| capture | object |
| --- | --- |
| 20260901204837 | `ko/wiki/미스터리와_여러_이상한_것들`, `oldid=32311` |
| 20260704024629 | `ko/wiki/눈_메시지` |
| 20250616132800 | `ko/wiki/토론:Noita_Wiki`, `oldid=3534` |
| 20251221194136 | `ja/wiki/トーク:呪文`, `oldid=12217` |
| 20260901204833 | `wiki/Eye_Messages`, `oldid=84130` |
| 20260901204825 | `wiki/Mysteries_and_Oddities` |
| CDX `ko/wiki/미스터리` | 1 result (above) |
| CDX `ko/wiki/토론:` | 4 results, only `토론:Noita_Wiki` is a 200 |
| CDX `ja/wiki/トーク:` | 7 results, all 呪文 / Noita_Wiki / redlink edit views |
| CDX `ja/wiki/目のメッセージ` | `[]` (no capture) |
| CDX `ko/wiki/트레일러` and `ko/wiki/제단` | `[]` (no capture) |

## Fandom

| route | status |
| --- | --- |
| `/wiki/Eye_Messages`, `/ru/wiki/…`, `/zh/wiki/眼睛密文` | 403 Cloudflare (`<title>Just a moment...`) |
| same with full Chrome UA + Accept + Accept-Language | 403, identical |
| `/index.php?title=Eye_Messages&action=raw` | 403 |
| `/index.php?title=Special:RecentChanges` | 403 |
| `api.php?action=query&meta=siteinfo` | 200 (MediaWiki 1.43.10), `wgCityId` 2294385 |
| `api.php` `prop=info` on the eye/cauldron/talk titles | 200, six `missing` |
| `wikia.php?controller=ArticleComments&method=getComments&page=Eye_Messages` | 404 `ControllerNotFoundException` |
| same with `ArticleCommentController`, `CommentsController`, `ArticleComments`, `Comments` | 404, same error |
| `services.fandom.com/articlecomments/2294385/4725` | 404, 0 bytes |
| `services.fandom.com/article-comments/2294385/4725` | 404, 0 bytes |
| `services.fandom.com/wiki-article-comments/…`, `/articleComments`, `/wiki/comments`, `/wikis/2294385/article-comments`, `/comments/article/2294385/4725` | 404, 0 bytes |
| `services.fandom.com/discussion/2294385/posts` | 404, `instance: /2294385/posts` |
| `services.fandom.com/discussion/noita_gamepedia_en/posts` | 404, `instance: /noita_gamepedia_en/posts` |
| `discussions.fandom.com/api/v1/noita_gamepedia_en/posts` | 403 Cloudflare |
| `archive.ph/newest/…` | 200, archive.today frame only |
| Wayback 20220119160156 `id_/…/Eye_Messages` | 200, 257,942 bytes, no comment markup |
| Wayback 20220119161549 `id_/…/Noita_Wiki` | 200, 273,028 bytes, no comment markup (calibration) |

## Other

| route | status | note |
| --- | --- | --- |
| `docs.qq.com/sheet/DY1lIQUtaUmRKWkdL` | 200 | 296,817 bytes; title 神秘眼睛密文彩蛋研究; no cell data |
| Wayback CDX `docs.qq.com/sheet/DY1lIQUtaUmRKWkdL` | `[]` | no captures |
| `www.reddit.com/r/noita/search.json?q="eye messages"` | 403 | "Blocked" |
| `www.reddit.com/r/noita/search.rss?…` | 403 | "Blocked" |
| `jachinshen.github.io/…/Noita-眼睛谜题.html` | 200 | 52,484 bytes; comment layer is Disqus |
| `api.github.com/repos/Neontree0720/lumencrypt-research/issues` | 200 | `[]` |
| `api.github.com/repos/Neontree0720/lumencrypt-research/discussions` | 410 | Discussions disabled |
| `api.github.com/repos/CptButtocks/NoitaEyes/issues` | 200 | `[]` |
| `docs.google.com/document/d/1yyc5edJ…` (Repetition Distances) | 404 | "Pagina nu a fost găsită" |
| `docs.google.com/document/d/1yufBv-W…` (desert diamond hint) | 404 | "Pagina nu a fost găsită" |
| Google Docs exports (Toboter, codewarrior0, Lymm, Capybar) | 200 with `-L` | 307 redirect without |

## API timestamps used in the note

- `Neontree0720/lumencrypt-research` commits: `1339bb5` 2026-12-01T09:52:11Z; `a82cc26`
  2026-12-02T08:52:14Z; `8a86674` 2026-12-02T09:21:19Z.
- `CptButtocks/NoitaEyes` commits: `7d7cfc6` 2026-02-04T12:12:53+01:00; `682b6d5`
  2026-02-05T13:37:42+01:00; `1ebb59c` 2026-02-09T14:09:26+01:00.
- Fandom en `Eye Messages`: pageid 4725, lastrev 33102, touched 2026-02-22T05:34:27Z.
- Fandom zh `眼睛密文`: pageid 3585, last revision 2022-08-09T19:04:56Z.
- Fandom zh `坩埚房间`: last revision 2022-08-08T05:08:11Z.
- Fandom ru `Eye Messages`: pageid 717, lastrev 1847, content timestamp 2026-07-18T17:25:50Z.
