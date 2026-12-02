# Step 2251, second session — routes, statuses, quotes (2026-12-02, from 10:05Z)

Anonymous throughout (no login, no account, no post, no vote). UA was a plain Chrome
string. Nothing was done to defeat a bot challenge. Byte counts are `curl -w` sizes.

## Routes

| route | status | note |
| --- | --- | --- |
| `steamcommunity.com/app/881100/discussions/search/?q=eyes` | 200, 62,360 B | 10 threads returned; 3 about the eyes (all already in the record), 7 about game mechanics |
| `…/discussions/0/4700161534027181070/` (Perseus) | 200, 152,651 B | 15 comments; already S2162-11 / F2162-4 |
| `…/discussions/0/3826412582667042696/` (mb3) | 200, 56,055 B | already S2162-12 |
| `steamcommunity.com/sharedfiles/filedetails/?id=2961180299` | **500** twice (also with `&l=english`) | title "Steam Workshop", no body — Found, not read |
| `api.bilibili.com/x/v2/reply?type=12&oid=10245623&sort=2&ps=20&pn=1` | 200, 72,304 B | `"count":120`; **3** top-level replies served |
| `…/x/v2/reply/reply?type=12&oid=10245623&root=<rpid>&ps=49` | 200 | 2 + 8 + 3 replies for the three roots = 13 |
| `…/x/v2/reply/main?type=12&oid=10245623&mode=3` | **−352** | risk control |
| `…/x/v2/reply?…&sort=0` | 200, 0 replies | time order not served |
| `drive.google.com/uc?export=download&id=1ltJ091YyGf9tmOaSg7GpDDrO-2OmreUl` | 200, 65,861 B | the Colab `.ipynb`: 14 cells (7 code / 7 markdown), 1,701 B prose |
| `docs.google.com/document/d/1EwnCgP4…/export?format=txt` | 200, 257,308 B | Ciderhelm, *Noita Eye Disc Cipher & Map*, 13,777 lines, 18 parts |
| `docs.google.com/document/d/1QeagH8…/export?format=html` | 200, 894,928 B | used only to recover the Overview's link list |
| `docs.qq.com/doc/DRmtIWkRHRU9TQkpi` | 200, 552,384 B | title "Noita 眼睛密文"; **page 1 renders as SVG `<text>`** (23 nodes, 526 chars), later pages absent |
| `docs.qq.com/sheet/DY1lIQUtaUmRKWkdL` | (session 1) | title only, no payload |
| `noita.fandom.com/ja/api.php?action=query&titles=目のメッセージ` | 200 | `missing` |
| `noita.fandom.com/tr/api.php?action=query&list=search&srsearch=göz` | 200 | 2 rows, front page only |
| `noita.fandom.com/api.php?action=query&prop=langlinks&titles=Eye Messages` | 200 | **one** langlink: `ru` |
| `wiki.biligame.com/noita/密文` | **404** | only `眼睛密文` exists |
| `docs.google.com/document/d/1H3dpTLw…` (Why 83?), `…/1gJjTnz7…` (Progressive-Alphabet), `…/1s6gxrc1…` (Xkeeper) | 200 / 16,395 B, 22,017 B, 14,736 B | all already credited (S2211-33, -32, -17); read only to check novelty |
| `api.github.com/repos/codewarrior0/noita-eye-glyph-analyses/…` | 200 | tree: 13 files, `docs/repeats_out.html` 4,491 B and `docs/repeats_decr_out.html` 4,622 B (token-index lists, no text) |
| `old.reddit.com/r/noita/search?q=master+statues…` | 200 but an interstitial | "Welcome to Reddit" shell (342,969 B), no results — Reddit stays closed |
| `api.github.com/repos/Neontree0720/lumencrypt-research/commits` | 200 | HEAD `8a86674`, 2026-12-02T09:21:19Z — unchanged at 10:09:49Z and later |

## Quotes used in the note (exact strings)

Ciderhelm (S2251-13):

- "The Eye Messages specifically are a set of instructions on how to turn gears."
- "It wasn't until I noticed the What You Deser in the Eye Room…"
- "…showed a connection to BDMAGICK, a 17 letter sequence, and occupies 26 characters. It suggests an alphabet at least."
- "the Tear in the Eye has removed the V and E from the rune message written above the structure we place the Sampo in"
- "The innermost ring consists of 24 characters, repeating MAGICK. The outermost ring consists of 32 characters, repeating MGICK."
- "The prominent symbol in the center of the disc is the number 3 in Eastern Arabic."
- "Upward Trigrams have 83 unique values, while Downward Trigrams have their own 83 unique values"
- "1/3rd overlap, 2/3rds own"
- "9 specific trigrams that are guaranteed to appear once in all 9 eye messages"
- "12 cases of a Start of Line and End of Line having a 1:1 direct match in another place"
- "the order the game gives us hints for is an exact reflection of 83 Order"
- "Center Center Center only ever appears a single time in any message." / "Left Left Left literally never appears"
- "There is a specific behavior going on with both Left and Down eyes that prevents them from ever appearing on opposite sides of each other."
- "My confidence level that the Master rules are applied through the use of Eye Messages in a way similar to what I'm describing here: 60%" … "there has been no validation point"
- "we're trying not to get sucked into… 83" (Part 12 opening)

Lymm wiki (S2245-81):

- "East 1: First at trigram 41, distance 28 between them"
- "West 1: First at trigram 41 (same position and CT as East 1), distance 30"
- "East 2: First at trigram 46, distance 35"
- "1036 - 9 × 9 = 955 opportunities in the ciphertext for this pattern to occur, and it occurs 6 times"
- "about 3 × 10^-20"
- "74%" (`D_166`), "98.73%" (`C_83 ⋊ C_41`), "98.78%" (`AGL(1, 83)`)
- "37.5% seems to be the smallest chance among all non-commutative groups."

Bilibili comments (S2251-14):

- roacher, 2021-03-12: "…应该都是几十个到一百多个单词的一段话…把每一篇眼睛画复制两张，在Photoshop里调调透明度叠在一起，然后上下左右挪动，看看有没有大范围的重合图案"
- 吃人说萌, 2021-03-17: "332041002222431 出现了2次。可能是个常用单词"
- 吃人说萌, 2021-03-18: "这个重复的内容在5号和9号的相同位置。都是第二行开头"
- 黑羽夜风, 2021-03-17: "全篇一共3108个数字…1036个字母…200个单词左右"

Tencent doc (S2251-16):

- "Noita眼睛密文：综述 / TeaAlsoGood翻译/编辑：日期：2022/08/09"
- 注2: "最近一位开发者（Hempuli）也确认了眼睛消息的确包含某些信息，而不是bug什么的。"
- 注3: "本文改编自 NoitaEyeGlyphMessages / NoitaEyeGlyphs:AnalyticalOverview，有及删改。"

## Hashes of the fetched artefacts kept under `generated/gather2251/s2/`

Run `shasum -a 256` on the paths named above; sizes are in the table. The artefacts are
ignored, not committed, and total under 20 MiB.
