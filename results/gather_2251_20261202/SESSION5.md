# Step 2251, session 5 — the 2021 comment set finished, two venues closed

Gathering only. No test, no fit, no glyph count, no Eye input read. Times UTC from `date -u`,
2026-12-02. Fetched artefacts are in the ignored `generated/gather2251/`; hashes below are over
the bytes as served, from `shasum -a 256`.

## What was read first

`notes/gather/GATHER_2251.md` (822 lines, whole), `SESSION4.md`, `CLOCK.md`, `git log -3`.
Nothing listed in the note was re-read.

## Routes

| Route | Status | Bytes | Note |
| --- | --- | --- | --- |
| `wiki.biligame.com/noita/讨论:眼睛密文` | 404 | 32,188 | no such talk page |
| `wiki.biligame.com/noita/api.php?action=query&list=allpages&apnamespace=1` | 200 | 44 | `allpages: []` — the edition has **no** talk pages |
| `steamcommunity.com/sharedfiles/filedetails/?id=2095726259` | 200 | 53,577 | screenshot page, 2,477 chars of chrome, 0 eye terms |
| `api.bilibili.com/x/v2/reply/main?type=12&oid=10245623&mode=3&next=1` | 200 | 212,000 | `code 0`, 19 roots, `all_count 120` |
| `…&next=2/3/4` with `pagination_str` offset | 200 | — | 20 / 16 / 0 roots |
| `api.bilibili.com/x/web-interface/view?bvid=BV1UA411C7q4` | **412** | 3,400 | risk control, one attempt, not retried |
| `html.duckduckgo.com/html/?q="眼睛密文" noita` | **202** | 15,126 | anti-bot page, no results |

Artefact hashes:

```
b9ffc0c9b2e6b5d82d8d7f3cabd439b888b10dab87dc795c948ebecd9c9da90b  bili_pages.json
db16121f0eb6d48b28cf2af4c0c9f48d6390aee6ff1e151fbc2f00c87557e17c  bili_comments.txt
387354481dacf54cc6e2296815e53800430c8852dd27664a6cd5bc581b84535c  bili_subs.txt
38435ef9befbc6292b1c27ebc26430f4c80c44ff4e6b3ac2161a85b2e277bd58  bwiki_ns1.json
49f81f25f0e15d0268c6c640fae5834509c6929f9dc811328c8a53057229b8c8  steam_guide_2095726259.html
26bf74dc5d504bb6ff3e81f84fcb24e57ed8020b05cf0e200782f8fd3e4c11b1  cb1b87eb.json
```

## The comment set, counted

Deduplicated by `rpid` over the three served pages: **55 roots + 35 inline sub-replies = 90** of
the **120** the endpoint reports. Range **2021-03-12 → 2026-11-12**. Per year: 2021 24, 2022 4,
2023 7, 2024 32, 2025 12, 2026 11. Highest like count 242 (roacher, 2021-03-12, the overlay
suggestion). The author `黑羽夜风` replies 8 times.

The eight author replies, in date order (verbatim, as served):

| date | Chinese | English |
| --- | --- | --- |
| 2021-03-22 | 重复的部分搞出来了 | the repeated parts have been produced |
| 2021-03-22 | 尾部两行长度不同的，差了1个数字 | the trailing two rows differ in length, by one digit |
| 2021-03-22 | 我发了共享文档链接在文章里，可以把你的想法放进去，注上名字 | the shared document link is in the article; put your idea in it with your name |
| 2021-03-28 | 二次密码？ | a second cipher? |
| 2022-03-24 | 不清楚，在线文档里有文章未说明的进展，每个图案所在的平行世界都是固定的 | not sure; the online document holds progress the article does not state; the parallel world each glyph sits in is fixed |
| 2023-02-28 | 待我去问问游戏开发人员 | let me go and ask the game developers |
| 2024-01-24 | 分析后已确定不可能为答案 | after analysis it is determined not to be the answer |
| 2024-02-15 | 感觉这个推论挺合理的，能否在在线文档里仔细阐述一下 | this inference seems quite reasonable; could you set it out carefully in the online document |

Reader claims kept as information rows: the 2021-03-22 permutation count
(`125种可能排列共出现了105种`), the 2024-10-25 centre-eye absence claim plus the pillar-as-codebook
proposal, the 2026-10-25 Kalevala correction (Runo 43, not Runo 1), and the 2022-08-04
"centre is a delimiter restarting coordinates at (0,0)" proposal.

## Note on the earlier session's figure

Session 2 recorded 16 of 120 and wrote the rest into "found, not read" because `reply/main` had
answered −352. The same endpoint answered 0 on this session with the article `Referer` header and
`type=12`; the difference is not attributable to anything else observed, and no second
interpretation is offered. The note now carries 90 of 120 and the remaining 30 are listed as
unserved with the reason (hot ordering stops after three pages; `mode=2` untried).
