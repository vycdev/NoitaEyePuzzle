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
