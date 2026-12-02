# GATHER_2254 — community video and audio transcripts: the spoken record

Read-only gathering step, lane 3. Start **2026-12-02 11:33:39Z** (`date -u`), hard stop 14:33Z.
No eye measurement, key fit, scoring, formula evaluation or ciphertext access; no login, account,
post, comment, vote or contact. Transcripts were fetched as text only, never media. Nothing was
written outside this repository.

**Clock.** `date -u` samples were taken at 11:33:39 (start), 11:40:38, 11:49:18, 11:52:08,
12:00:23, 12:06:39 and 12:11:10 (first session), then 12:12:48, 12:20:09, 12:22:34, 12:23:12,
12:23:57, 12:24:54, 12:26:32, 12:27:55, 12:29:03 and 12:30:02 (continuation). The stage
boundaries below are **bracketed between those samples**, not sampled at each stage. Measured
awake span start→last reading sample: **56 minutes** — 37 in the first session, 19 in the
continuation; writing and checking then ran from 12:30 to the commit, reported in the receipt.

Scope: community-made video and audio only. Developer streams, interviews and the official
mini-documentary belong to lane 1 and were not opened.

## What the stages found

| Stage | Bracket (Z, between samples) | Result |
| --- | --- | --- |
| 1 inventory and duplicate screen | 11:33–11:40 | 24+ candidates; 8 already covered, 16 new bodies or descriptions, 6 with no readable transcript. Success (≥10, each marked). |
| 2 the two named videos | 11:40–11:49 | Both read. FuryForged 2021-03-23 transcript (122 segments) whole; `BV1UA411C7q4` page, description, 12 danmaku and 3 comments read. Success. |
| 3 English sweep | 11:49–11:52 | 8 English transcripts fetched before the block (6 read whole, 2 by keyword); 3 claim videos plus 2 debunks among them. Success (≥4 new bodies). |
| 4 Chinese, Korean, Russian | 11:52–12:00 | 2 Bilibili bodies, 1 Korean description, **2 Russian eye videos found**. Success (≥2 new bodies per platform group). |
| 5 podcasts and streams | 12:00–12:06 | 1 public podcast transcript read (99 min, zero eye mentions); 1 stream's chapter list read; transcripts of 2 more refused. Success as a clear negative. |
| 6 consolidate | after 12:06 | Three tables below, duplicates struck, 5-line summary. |
| 3–5 continuation | 12:12–12:30 | Route re-test (six new method families, all refused); **4 new bodies** (S2254-29…-32: two streams and two Russian videos); 5 new information items; Bilibili subtitle, Rutube, Japanese and Bilibili-search sweeps closed; danmaku and comment layers read. |

The single constraint that shaped the step: **YouTube stopped serving transcripts to this IP
from 11:52Z.** `youtube-transcript-api` answered `IpBlocked`; the innertube `player` call answered
`UNPLAYABLE` for the WEB client and `400 Precondition check failed` for ANDROID; the legacy
`video.google.com/timedtext` endpoint answered **429**; one public mirror answered **403**. Caption
*lists* still resolved, so the existence of captions is recorded without the text. Every transcript
read was fetched before the block; everything after it is a dated refusal, not a claim of absence.

**Continuation (12:12–12:30Z).** The second session did not re-open any source in the tables. It
re-tested the transcript route with six more method families, read four new community bodies (two
streams and two Russian videos) with five comment layers and three danmaku layers, and closed the
Bilibili, Rutube and Japanese video routes. Results: `yt-dlp`'s `visionos` player response resolves
full metadata and signed caption URLs for any video, but fetching those URLs answers **429**; five
Invidious instances (list OK on `inv.nadeko.net`, caption body **0 bytes**; `invidious.protokolla.fi`
**CAPTCHA**) and three Piped APIs (**500/502/410**, one `LOGIN_REQUIRED`) fail; four third-party
transcript services answer **401/403/522** and `r.jina.ai` returns the CAPTCHA page. The
`player/v2` subtitle field is `[]` for all four Chinese eye videos. The one channel that did open
up is the public **comment API and the danmaku endpoint**, which are not blocked and which are
where the substantive viewer reasoning sits.

## Sources

Each row is one public body whose text this step read on 2026-12-02, unless the row says the body
was refused. "New" means no earlier note read the body; the description/comment layer of several
FuryForged videos was already held (S2211-4, S2155-7, S2215-18/19/20/29), and those rows say so.

| ID | Source | Status |
| --- | --- | --- |
| S2254-1 | FuryForged, [We need help solving Noita's biggest mystery!](https://www.youtube.com/watch?v=4lSPZWmmoS8), 2021-03-23T08:30−07:00, 4:10, 107,562 views | **new**: full transcript, 122 segments 0:00–4:00, and description. The video the Chinese Fandom embeds; description already S2211-4, comments S2215-20. |
| S2254-2 | FuryForged, [The Unsolved Noita Eye Mystery: An Update](https://www.youtube.com/watch?v=ctmmguuF1e8), 2024-02-17T12:26:56−08:00, 5:05, 151,725 views | **new**: transcript, 123 segments. Description and 40 comments already S2215-29. |
| S2254-3 | FuryForged, [[Debunked] PAM5…](https://www.youtube.com/watch?v=TdHYTu99GZ4), 2022-12-09T12:53:45−08:00, 5:08, 182,567 views | **new**: transcript, 125 segments. Description S2155-7, comments S2215-19. |
| S2254-4 | FuryForged, [[Debunked] Could these mysterious emails…](https://www.youtube.com/watch?v=hXEzoSyQlU4), 2023-01-11T14:46:01−08:00, 12:25, 72,106 views | **new**: transcript, 295 segments. Description S2215-18. |
| S2254-5 | GLoWhNo, [The Eyes: Noita's Strangest Unsolved Mystery](https://www.youtube.com/watch?v=q4o8Q252450), 2024-07-07T11:00:28−07:00, 36:52, 205,948 views | **new**: full transcript, 857 segments. Chapter list already S2135-336; the Letaali and "Striped" crops already F2202-13/-14. |
| S2254-6 | Heav, [noita eye glyphs solved real, not clickbait, etc.](https://www.youtube.com/watch?v=gCX8f16U_AY), 2023-02-16T09:52:12−08:00, 0:43, 12,965 views | **new**: transcript, 13 segments (the whole video). |
| S2254-7 | Not Albino, [The problem with Noitas secrets](https://www.youtube.com/watch?v=evJsquy_1KU), 2020-11-16T05:36:50−08:00, 10:44, 1,151,442 views | **new**: transcript, 367 segments, read whole. Negative body. |
| S2254-8 | FuryForged, [The Evil Eye and the Ghosts of Noita](https://www.youtube.com/watch?v=fH0S5UXqy7w), 2021-02-17T17:03:40−08:00, 4:40, 105,759 views | **new**: transcript, 131 segments (item content; title collision). |
| S2254-9 | FuryForged, [SEEKING TRUTH, THE WISE FIND INSTEAD ITS PROFOUND ABSENCE](https://www.youtube.com/watch?v=EowPFSc_jqI), 2024-04-26T15:56:09−07:00, 10:45, 136,080 views | **new**: transcript, 228 segments, key passages read. Cessation cipher, not the eyes. |
| S2254-10 | 凉拌青团, [【Noita】眼睛密码已破解？](https://www.bilibili.com/video/BV1UA411C7q4/), published **2023-02-28T13:36:31Z**, 0:49, 51,300 views, 1,244 likes, 12 danmaku, aid 310169669, cid 1031726223 | **new**: page, description, pagelist, 12 public danmaku, 3 guest-served root comments. No subtitle track (`player/v2` → `subtitles: []`). |
| S2254-11 | FuryForged, [Noita: Taste the Rainbow](https://www.youtube.com/watch?v=nMVHHvAGzeY), 2021-02-18T16:12:40−08:00, 3:01, 54,357 views | **new**: description only; its eye mention at 2:00 is the community timeline's claim (F2215-50), not re-verified from captions. |
| S2254-12 | Tedanor, [Местонахождение богов и шифр из глаз](https://www.youtube.com/watch?v=JOt2vCug3vY), 2021-12-10T01:26:36−08:00, 8:47, 282,066 views | **new**: title, Russian description, caption list (`ru`, auto). Transcript refused. |
| S2254-13 | Nota Hero, [Noita: Загадка с глазами — Почему пазл так и не был разгадан?](https://www.youtube.com/watch?v=2qJlhRvHk54), 2023-06-20T10:39:56−07:00, 2:14, 7,312 views | **new**: Russian description. Transcript refused. |
| S2254-14 | 차대오, [수천 명이 모였지만 6년째 해결 안 되는 게임 사건](https://www.youtube.com/watch?v=xxjr5yX4cK4), 2026-11-25T01:00:16−08:00, 39,782 views | new read of the **description and chapter list**; the description and first comment page were already S2248-3. Transcript refused. |
| S2254-15 | Let's Suffer Together, [The Rise And Fall Of The Noita Eye Mystery ARG](https://www.youtube.com/watch?v=hmOzG9dkPJQ), 2023-01-18T10:19:14−08:00, 42:00, 10,416 views | **new**: description; captions exist. Transcript refused. |
| S2254-16 | The Diary of Dunk, [SEARCHING for Noita's GREATEST UNSOLVED SECRET](https://www.youtube.com/watch?v=lazcb7CiQW4), 2025-11-26T07:01:27−08:00, 3:19:10, 9,985 views | **new**: full chapter list (33 chapters). Transcript refused. |
| S2254-17 | Grogpod (Going Rogue podcast), [Noita episode transcript](https://github.com/ScottBurger/going_rogue_podcast/blob/master/docs/transcripts/noita.txt), 1:39:28 | **new**: public transcript, 1,386 lines, read across the episode. Clear negative. |
| S2254-18 | 凉拌青团, [【Noita实况】坩埚房间——未解之谜的猜测与探索](https://www.bilibili.com/video/BV1aLfdBdERM/), 2026-02-04T05:20:59Z, 78:19, 7,534 views, 47 comments | **new**: page, description, 3 guest-served comments, 53 public danmaku (`dm/list.so`, cid 35810117338). |
| S2254-19 | [Noita : 花钱买游戏，作者还送你几道自制的谜题？](https://www.bilibili.com/video/BV1DH4y1g7V5/), 2024-05-12T17:29:31Z | **new**: description (Chinese Cessation cipher, pastebin and a fan-made generator), 3 guest-served comments, 265 public danmaku (cid 1542885825). This is the b23 item GATHER_2251 listed as unread. |
| S2254-20 | [\[双语/游戏\] Noita的未解之谜：眼睛、大锅与隐藏的炼金术](https://www.bilibili.com/video/BV1uU3c6UEj1/), 2026-07-27T14:17:58Z, 29,561 views | **new**: page metadata and 71 public danmaku (cid 40352154125). A re-upload of `RI9DDwTVcBI`. |
| S2254-21 | [【中译】玩家追查眼睛符号两年…](https://www.bilibili.com/video/BV19mGo6SE8a/), 2026-06-08T13:30:00Z, 22,235 views | **new**: page metadata and chapter list; source credited as GLoWhNo `YyD7-Z1Mb_s`, [The Strangest ARG You've Never Heard of — The Eye Sigil ARG](https://www.youtube.com/watch?v=YyD7-Z1Mb_s) (2026-02-14, 65:27). Not a Noita body. |
| S2254-22 | wiki.gg [Eye Messages](https://noita.wiki.gg/wiki/Eye_Messages) raw wikitext (current), and the Korean ([눈 메시지](https://noita.wiki.gg/ko/wiki/%EB%88%88_%EB%A9%94%EC%8B%9C%EC%A7%80)) and Japanese ([目のメッセージ](https://noita.wiki.gg/ja/wiki/%E7%9B%AE%E3%81%AE%E3%83%A1%E3%83%83%E3%82%BB%E3%83%BC%E3%82%B8)) translations | metadata read; both translations embed exactly the two English FuryForged videos. Page body already S2245-57. |
| S2254-23 | Fandom [Eye Messages](https://noita.fandom.com/wiki/Eye_Messages) wikitext, creation revision 2021-04-04T20:47:37Z (1,149 B), the [full 31-revision list](https://noita.fandom.com/wiki/Eye_Messages?action=history), and the 2024-02-04 revision | **new**: creation body and revision history. |
| S2254-24 | Fandom ru [Eye Messages](https://noita.fandom.com/ru/wiki/Eye_Messages), wikitext (7,892 chars) + [6-revision list](https://noita.fandom.com/ru/wiki/Eye_Messages?action=history) | **new**: Russian page, zero video ids. |
| S2254-25 | BWIKI (bilibili wiki) [眼睛密文](https://wiki.biligame.com/noita/%E7%9C%BC%E7%9D%9B%E5%AF%86%E6%96%87), wikitext 1,141 chars, wiki created 2024-10-28 by 幽狐HOFOX | **mirror**: the text is the zh wiki.gg page verbatim (same Tencent *doc* id `DRmtIWkRHRU9TQkpi`, same gallery, same video), so it is not an independent Chinese body. A computed diff was refused (wiki.gg 403 to this client); the comparison is visual. |
| S2254-26 | wiki.gg [Spark Bolt](https://noita.wiki.gg/wiki/Spark_Bolt) raw wikitext, description field | manual check (labelled): the spell's own text is "A weak but enchanting sparkling projectile". |
| S2254-27 | Fandom zh [眼睛密文](https://noita.fandom.com/zh/wiki/%E7%9C%BC%E7%9D%9B%E5%AF%86%E6%96%87), wikitext + [6-revision list](https://noita.fandom.com/zh/wiki/%E7%9C%BC%E7%9D%9B%E5%AF%86%E6%96%87?action=history) with per-revision content | **new**: the video embed appears, disappears and returns inside one day in April 2022 (see F2254-6). |
| S2254-28 | FuryForged, [Noita, The Unsolved Mystery of the Cauldron Room](https://www.youtube.com/watch?v=1yvFbiBRssA) (2021-06-23, 4:05, 160,212 views) and [Mysteries of Noita: Little-Known Mechanics](https://www.youtube.com/watch?v=2L41EQ75XPQ) (2023-12-11, 12:19, 238,843 views) | descriptions only (transcripts refused); **0** occurrences of "eye" in either. The 2021 description cites `pastebin.com/jgmrAcuT`, the same cauldron calendar the Chinese 2024 video cites. |
| S2254-29 | Let's Suffer Together, [The Entire Noita EYE MYSTERY CRYPTIC FILES:... So Far!!! HUGE Eye Info Dump and Discussion](https://www.youtube.com/watch?v=I5tQQyFMWk8), 2023-01-13, 2:13:36, 4,890 views, 112 likes, 46 comments | **new**: page metadata, 15-chapter list, the public comment API's 33 comments, and one indexed transcript passage (labelled). Transcript itself refused by every route. Description is byte-identical to S2254-15's, the 42-minute cut posted five days later. |
| S2254-30 | Let's Suffer Together, [Noita: Angry EarthQuake MegaGamba \| Inc. A New Eye Mystery Philosophy Is Needed!](https://www.youtube.com/watch?v=sih8icl682s), 2023-09-22, 1:12:20, 1,594 views, 68 likes, 18 comments | **new**: description, 10-chapter list, 9 public comments. Chapter "The eye puzzle theory" at 1:26; transcript refused. |
| S2254-31 | Nota Hero, [Сможет ли chat gpt решить noita eye secret](https://www.youtube.com/watch?v=owBhrUw7ZUs) ("Can ChatGPT solve the noita eye secret"), 2023-04-10, 4:46, 13,533 views, 507 likes, 38 comments | **new**: description, page metadata, all 20 public comments. Transcript refused. Same channel as S2254-13. |
| S2254-32 | Nota Hero, [Я попытался сам решить загадку с глазами в Noita](https://www.youtube.com/watch?v=Scs8SMHBfGU) ("I tried to solve the eye puzzle myself in Noita"), 2023-06-06, 10:29, 8,533 views, 370 likes, 50 comments | **new**: description, all 25 public comments. Transcript refused. The channel's 39 uploads contain exactly three eye videos, the third being S2254-13. |

## Information

| ID | Claim | Where it comes from |
| --- | --- | --- |
| F2254-1 | **The 2023 "ChatGPT solution" is a 49-second vertical upload, and its description carries both the claimed Finnish plaintext and the uploader's own disclaimer.** 凉拌青团, `BV1UA411C7q4`, published 2023-02-28T13:36:31Z; description opens "AI可能是乱编的）每次问它结果都不一样" ("the AI is probably making it up; it gives a different result every time you ask") and then gives a short Finnish passage ending "Taikasana on \"lumous\". Muista, ettei taika ole koskaan ilmaista." ("the magic word is 'lumous'; remember that magic is never free"). No subtitle track is published; the part title inside the player spells 眼镜 (glasses) where the page spells 眼睛 (eyes). | S2254-10 |
| F2254-2 | **The BV↔aid link GATHER_2248 could not verify resolves: `BV1UA411C7q4` = aid 310169669, cid 1031726223.** The comment thread already read as S2162-2/F2162-1 is this video's thread, and 2023-02-28 is the comment date the column quoted. The Bilibili `view` API still answers **412**; the page HTML, `player/pagelist`, `player/v2`, `reply` and `dm/list.so` all answer **200** with a `Referer`. | S2254-10 |
| F2254-3 | **The 49-second video's public danmaku show an intro joke and a punchline reaction, not a method.** 12 danmaku: at 1.3 s "《轻度肉鸽》" and at 3.1 s a definition of "heavy roguelike"; at 31.2 s "GPT3.5调用GPT2……"; at 40.8–43.6 s "草？？？/6666/给大佬跪了/卧槽"; at 44.6 s "荧光闪烁？" (the Chinese name of the Harry Potter spell *Lumos*). | S2254-10 |
| F2254-4 | **The comment layer reads the claim as in-fiction confabulation, and the "magic word" is in-game vocabulary.** Top comment (340 likes) identifies "lumous" with Spark Bolt (火花弹), "one of the spells in the starting wand", and jokes that the designer "thought of that"; the 313-like reply says "shouldn't you verify it yourself — ChatGPT may be making it up"; the author's own 294-like comment (2023-02-28) links a follow-up short link (`b23.tv/LXutmGo`, unresolved) and frames the upload as news ("two years undeciphered… new progress"), not as his own solve. Spark Bolt's published description is "A weak but enchanting sparkling projectile", and the Grogpod hosts read that sentence aloud at 18:15. | S2254-10, S2254-17, S2254-26 |
| F2254-5 | **The first Eye wiki article is a paste of the 2021-03-23 video's description, video embed included.** Fandom `Eye Messages` was created 2021-04-04T20:47:37Z by Quiddity-wp at 1,149 bytes with the edit summary "create basic from/using FuryForged's video", the line "All information below is from FuryForged's video description", `{{Youtube\|4lSPZWmmoS8}}`, and the description's own sentences. That description carries seed 1249563923 and all nine coordinates; the earlier 2021-02-18 "Taste the Rainbow" description carries neither, so the March description is the only candidate between the two uploads and the page's creation twelve days later. | S2254-23, S2254-1, S2254-11 |
| F2254-6 | **The Chinese Fandom added the same video at creation, removed it twenty-one minutes later, and restored it four months on.** Revisions of `眼睛密文`: 2022-04-09T11:51 (2,082 B, English copy) contains `{{Youtube\|4lSPZWmmoS8}}`; 2022-04-09T12:12 does not; 2022-08-08T05:10 does again; the 2022-08-09 revision that stands today does. | S2254-27 |
| F2254-7 | **One video is the whole video layer of four non-English wiki texts.** The Korean and Japanese wiki.gg translations, the Chinese Fandom page and the Chinese wiki.gg page all embed exactly `4lSPZWmmoS8` (the Chinese and Japanese pages also `ctmmguuF1e8`); none embeds a video in its own language. The BWIKI page is a verbatim mirror of the Chinese wiki.gg text, and the Russian Fandom page embeds **none**. The Chinese wiki pages link the Tencent **doc** id `DRmtIWkRHRU9TQkpi`, while the 2021 Bilibili column links a Tencent **sheet** id `DY1lIQUtaUmRKWkdL` — two different items. | S2254-22, S2254-24, S2254-25 |
| F2254-8 | **"Pre-encrypted by Petri" is the community's inference from the engine, not a developer statement.** The 2024 update says "we already know the function that spawns the eyes… they are never decrypted in the engine, the engine places them already encrypted… pre-encrypted by Petri the developer commonly associated with these"; the same video separately reports the developers "have confirmed that the eyes do contain a message". The two claims are different in kind and the video does not distinguish them. | S2254-2 |
| F2254-9 | **GLoWhNo's video carries a dated October-2020 developer answer that the record's statement list does not hold.** In its spoken timeline, days after the first sighting, a player ("ever Fades") asks Arvi (RV) whether the eyes are a bug; Arvi answers that he "didn't implement the eye decorations" and that "the individual responsible must have been co-developer Petri". The same timeline dates: 2020-10-18 Letaali; 2020-10-20 "Striped"; 2021-02-06 xkeeper document; 2021-03-23 FuryForged; 2022-08-31 Gonzo's tablet; 2022-12-09 Cipherpunk; 2023-01-11 emails; 2023-01-17 Q&A. The Arvi answer is attributed to an unnamed Discord post and is not independently verifiable here. | S2254-5 |
| F2254-10 | **The Hidden Secret episode had exactly one concrete method claim, and it is a run recipe.** GLoWhNo reads the "required run" as: fresh file, pacifist run to make the sun, seed-zero orbs, avoid parallel worlds, never load the eye panels, bring the seed above the surface, hold a flask, die to the sun, crash the game, and read the crash log for a pastebin link. The same video dates the site's "Dawn of the Final Day" update, the fifth-eye document and the 2023-01-17 Q&A. | S2254-5 |
| F2254-11 | **Two title collisions that a keyword inventory will hit.** Heav's 43-second "solved" video is a visual joke: it "takes West 2, sort of just puts it there", "moves West 4" and says "oh wow, what's this, a message, incredible" — no method, no transcription. FuryForged's February 2021 "The Evil Eye and the Ghosts of Noita" is about the Paha Silmä item and its uses, not the messages. | S2254-6, S2254-8 |
| F2254-12 | **The largest early Noita critique never mentions the eye messages.** Not Albino's 2020-11-16 video (1,151,442 views) argues at length that Noita's puzzles are too opaque, names the lava-lake contraption and the anvil room, and never mentions the eyes, the glyphs or a cipher. Three weeks after the first sighting, the biggest English-language critique of the game's secrets does not know they exist. | S2254-7 |
| F2254-13 | **Two Russian-language eye videos exist on YouTube, four years before the Russian wiki page.** Tedanor `JOt2vCug3vY` (2021-12-10, 8:47, 282,066 views, title "The Location of the Gods and the Cipher from the Eyes") and Nota Hero `2qJlhRvHk54` (2023-06-20, 2:14, 7,312 views, "why the puzzle was never solved"). Both have Russian caption tracks; neither transcript could be fetched. The Russian Fandom page (2026) links neither. F2248-19's Russian negative covered Rutube/Pikabu/2ch, not this host, so it stands as written and is extended, not contradicted. | S2254-12, S2254-13, S2254-24 |
| F2254-14 | **The 2026 Korean video's five sources are English and Russian, and one of them is not an eye source.** Description lists FuryForged, Captain Freefall, Nolla Games, GLoWhNo and Tedanor; chapters are "6년째 읽히지 않는 문장 / 노이타 / 평행세계의 벽 / 125가지 조합과 83개의 기호 / 다표식 암호와 충돌 / 증명 없는 성공은 받지 않는다 / 아직 읽히지 않은 문장". Captain Freefall's two Noita videos are "Restoring the World" and "Destroying The World", with no eye content in either description. | S2254-14 |
| F2254-15 | **A 99-minute community podcast on Noita never mentions the eyes.** The Grogpod episode's public transcript (1,386 lines) discusses secrets, the rune tablets, the intro myth, orbs, endings, wand logic and ratings; it contains no occurrence of "eye", "glyph" or "cipher" about the messages — the only "eye" is the idiom "keep an eye out" in the sign-off. | S2254-17 |
| F2254-16 | **A 2025 community stream read the community eye document on air.** The Diary of Dunk's 3:19:10 highlights carry chapters "13:41 Dunk explains Finding the Eyes challenge" and "14:56 looking through Noita Eye Glyph Messages google doc", then a 22:31 "challenge begins"; the run visits the mines to the vault and the first east parallel world. This is the only community stream located that works on the eyes directly. | S2254-16 |
| F2254-17 | **Two 2026 Chinese uploads are duplicates or mislabels, not new bodies.** `BV1uU3c6UEj1` (2026-07-27) re-uploads FuryForged's 2026 video — its meta description still carries the source file name "The Unsolved Mysteries of Noita (1920x1080_60f_av01.0.09M.08-mp4a.40.2)_studio_b"; `BV19mGo6SE8a` (2026-06-08) is a translation of GLoWhNo's 65-minute **Eye Sigil ARG** video, whose subject is a 2015–16 cross-game sigil hunt (the Game Detectives wiki dates it 2016-01-23 → 2016-11-15 and never mentions Noita), tagged in Chinese with "眼睛符号" (eye symbols). | S2254-20, S2254-21 |
| F2254-18 | **The Russian wiki page exists because a Russian editor pasted Russian into the English page.** Neon Fox77 added 384 bytes of Russian to Fandom's English `Eye Messages` on 2026-02-18; on 2026-02-19 AvgRus answered "Дорогой друг, ты попутал язык вики, тебе сюда …/ru/wiki/" and reverted on 2026-02-22; the ru page was created 2026-02-20T07:35 (14,020 B, same editor) and renamed from "Buried Eye" on 2026-02-22. It has no video and mentions none, and its "do not believe those who claim a solution without a method" sentence translates the English Fandom line added 2023-05-20. | S2254-24, S2254-23 |
| F2254-19 | **The Chinese Cessation video's phrase circulates as a standalone quotation, and the pastebin it cites is a 2021 English artefact.** `BV1DH4y1g7V5` (2024-05-12) cites `pastebin.com/jgmrAcuT` (the cauldron contents per day of 2021), the steganography document and a fan-made Cessation generator; the same pastebin is cited in FuryForged's 2021-06-23 cauldron video, so the Chinese video's reference chain runs back to English 2021 material. Its top comment (527 likes) argues the translation of "profound absence", and the same rendering ("找寻真理，智者却发现其深刻缺失") appears in the comments of 凉拌青团's 2026-02-04 cauldron stream. | S2254-19, S2254-28, S2254-18 |
| F2254-20 | **The 42-minute "Rise and Fall" is the cut of a 2h14m stream posted five days earlier, and only the long form is chaptered.** The long upload (2023-01-13, 2:13:36) carries 15 chapters — including "The eyes and trigram theory" 5:31, "HS message and community" 13:37, "Deciphering the fifth key" 19:20, "Save files and game logic" 25:00, "Pacifism and the sampo" 33:20 and "Cryptic emails and riddles" 1:15:00; the 42-minute version (2023-01-18, 2,520 s) has no chapters and the identical description. The cut therefore keeps roughly a third of the material, but which third is not recorded publicly. | S2254-29, S2254-15 |
| F2254-21 | **The community's own model of the 2023 campaign was five bearers, not one solver.** In the indexed passage of the long stream, the author describes the "five eyes" as "five questions that Fury was allowed to ask or five other people that were given secrets that they could later reveal after a certain amount of time", and says HS wrote to "several other people" besides Fury. This is the streamer's reading of the emails, not a document; it frames the campaign as a timed multi-bearer reveal. | S2254-29 |
| F2254-22 | **The public comment and danmaku layers, not the videos, carry the falsification and the specifics.** Under the ARG post-mortem the verdict is unanimous and reasoned: top comments (47 and 31 likes) argue the "help" never helped and that a previously dismissed theorist had the motive, and one (5 likes) names the mechanic the whole layer depends on — turning mods on "kills" the game code that draws the eyes. Under the 2021 call-to-action video the pinned comment is the operational one (Discord invite, xkeeper document, "example seed and coordinates for all 9"), one viewer complains that the community document never mentions the Paha Silmä, and another counts **83** spells under a stated exclusion rule; under the 2026 Korean video a comment states the range exactly ("of the 125 base-5 trigrams, exactly 0–82 appear"). The Chinese danmaku say the same in miniature: one proposes audio ("play it with the game's note spells"), one an image ("maybe it conveys image data"), one answers that a hidden mechanic "would have been found in the code", and the 2024 Cessation thread coins the reading of the update's line as "the absence of an answer is also an answer". | S2254-29, S2254-15, S2254-1, S2254-14, S2254-18, S2254-19 |
| F2254-23 | **Viewers read the HS e-mail riddles as a run recipe, one base-game mechanic per line.** Under the long stream's comments: the extra Sampo "Green Lion" and the Sampo taken from Kolmi, the Sun Quest as "a flag", salt and the End of Everything ("the salt holds"), the diamond's cubic structure, and Pacifism as an unbroken condition. Under the 2023-09-22 stream the reading is fish: the fish added to pools per orb and the fish given at the Holy Mountain, with one viewer answering that the source contains no in-game event that would fire. No comment in either thread proposes a cipher step. | S2254-29, S2254-30 |
| F2254-24 | **The Chinese video layer has no machine-readable spoken text at all, and the timestamped Russian one is only reachable as a search-index fragment.** `player/v2` returns `subtitles: []` for all four Bilibili bodies (cids 35810117338, 1542885825, 40352154125, 38608372911), so no danmaku-scraped method exists there either; and the only Russian eye-transcript text readable today is one ASR sentence from S2254-12, in which the speaker says players got past the mod check by editing the world state outside the game so the game would not notice cheats, and that the cipher came with the new trailer — the Cessation route, not the eyes. A title sweep of Rutube's 100 Noita uploads (five API pages, 2026-12-02), of YouTube's Japanese query results, and of Bilibili's own search API (`search/type`, 2 pages of 20, 1,000 reported results for "noita 眼睛") found **no** additional eye-cipher video; Rutube's one "secrets" title is a Twitch-restream placeholder, and the per-video Bilibili `view` API answers **412** while the page HTML route still works. | S2254-10, -18, -19, -20, S2254-12 |
| F2254-25 | **"Ask an AI" is a cross-language genre in this record, and the Russian version deliberately withheld the ciphertext.** Nota Hero's April 2023 video says only "I ask ChatGPT to solve the eye puzzle in Noita"; the top comment (176 likes) jokes that the devs gave players an eye exercise, and the substantive critique (8 likes) is that he "just asked about a solution" instead of feeding the glyph table — two viewers then propose exactly that (map the five directions to 0–4/1–5 and ask for regularity), and one pastes a fabricated "chest and iron ball" walkthrough as if it were ChatGPT's answer. His June 2023 follow-up says he tried himself and failed, is an unedited monologue, and its own commenters report the visuals are missing; their substantive comments supply the claims instead (a "rubedo" reading of the three eyes on the WASD teaching post, the three eye altars and Kolmi's three eyes, and a claim that several puzzles need external software). Korean comments under S2254-14 show the same hope in 2026 — several ask why AI has not solved it, one says he has been running it through a model since the previous day. | S2254-31, -32, S2254-14 |

## Ideas

All unrun. Each names its prediction and cost; none was started. Costs are estimates, not measurements.

| ID | Idea | Prediction if true | Cost |
| --- | --- | --- | --- |
| I2254-1 | **Re-encrypt the 2023 Finnish claim.** Formula: for a candidate naming π from the 83 observed values onto the 28-letter Finnish alphabet plus space, and any stated per-letter action, the nine ciphertexts must decrypt to exactly the claimed passage; admissibility requires the claim to be the *only* output of that key. | No legal π under any classical action reproduces the passage together with the observed coverage property; the passage is not a decode. | 1–2 h, own freeze |
| I2254-2 | **Danmaku as a content index.** For every Bilibili eye video, pull `dm/list.so` and timestamp the moments viewers name or react to a method. | Reactions cluster at a reveal card in the last 20% of each short video, and no danmaku names a step that the description omits. | 1 h, read-only |
| I2254-3 | **Test the "required run" against the game's flags.** Read archived captures of `eyesofnoita.com` for 2023-01-13…22 and list every step as a testable game state (fresh file, orbs, parallel worlds, panel load, flask, sun death, crash log). | The site's last text names no step that is not already in the five-eye documents; the recipe is not a decoder. | 1–2 h |
| I2254-4 | **Date the Arvi answer independently.** Search the public wiki revisions and Reddit for any 2020 text quoting "didn't implement the eye decorations". | No pre-2024 text exists; the quote is single-sourced to the 2024 video. | 45 min |
| I2254-5 | **Build a claim table of every "solution" carrier** (Heav 2023, Chinese AI 2023, HS 2023, PAM5 2022) with date, method class and one falsifiable prediction each. | Only PAM5 states a rule precise enough to test; the other three state no prediction. | 1 h |
| I2254-6 | **Test whether any wiki absorbed a video claim.** Diff each wiki edition's eye page against each video's description and chapter list. | The only verbatim overlap is the 2021 description on the English Fandom page; no wiki borrows a later video's claim. | 30–45 min |
| I2254-7 | **In-game vocabulary test.** Count how many of the AI claim's Finnish words appear in the game's published spell/material descriptions (starting with "lumous" ↔ "enchanting"). | Most content words are in-game vocabulary, which is what the top comment implies. | 30 min |
| I2254-8 | **Podcast sweep.** Check RoguePod LiteCast's Noita episode and any other public Noita podcast for an eye segment. | None discusses the eyes; the podcast layer is silent in English as it is in Chinese. | 1 h |
| I2254-9 | **Diff the cut against the stream.** Formula: align the 42-minute version's timestamps to the 2h14m chapter list and count which chapters are retained; report the fraction of runtime kept and the list of dropped chapters. | The cut keeps the ARG narrative (chapters 1–3 and 6) and drops the mechanics, save-file, pacifism and closing chapters; nothing in the dropped part is a method for the eyes. | 2 h, needs transcripts |
| I2254-10 | **Chapter-title census of the eye-video layer.** Formula: for every eye video with public chapters, tabulate title → topic class (history / claim / theory / mechanics); count titles that name a decoding step. | Across the layer, no chapter title names a decoding step; the two exceptions are S2254-30's "The eye puzzle theory" and S2254-29's "Deciphering the fifth key", and neither states a rule in its title. | 45 min |
| I2254-11 | **Riddle-to-mechanic table.** Formula: take each HS riddle line quoted in the videos, pair it with the base-game object a comment maps it to, and score coverage = mapped lines / total lines. | Coverage reaches most lines, but the mapping is one-to-one onto game mechanics (sampo, sun, salt, diamond, kolmi, fish) and leaves no residual that requires a cipher. | 1 h |

## Found, not read

| Target | Why |
| --- | --- |
| `hmOzG9dkPJQ`, Let's Suffer Together's 42-minute ARG post-mortem (2023-01-18) | captions exist; fetch refused from 11:52Z (`IpBlocked`, then `UNPLAYABLE`). Description read. |
| `I5tQQyFMWk8` and `sih8icl682s`, Let's Suffer Together (2023-01-13 and 2023-09-22) | captions exist; every route refused on 2026-12-02: signed timedtext URL **429**, five Invidious hosts (0 bytes / CAPTCHA), three Piped hosts (500/502/410), four transcript sites (401/403/522), `r.jina.ai` CAPTCHA. Metadata, chapters and comments read. |
| `owBhrUw7ZUs` and `Scs8SMHBfGU`, Nota Hero (2023-04-10 and 2023-06-06) | Russian auto-captions exist; same refusal. Descriptions and all public comments read. |
| LST's Twitch channel and Priskip's Twitch (named in S2254-29's description) | live/VOD only, no public transcript, and no route that does not need an account. |
| `xxjr5yX4cK4` Korean, `JOt2vCug3vY` and `2qJlhRvHk54` Russian, `lazcb7CiQW4` 3:19 stream | same refusal; descriptions/chapters read. |
| `RI9DDwTVcBI` FuryForged 2026 | not re-read: already read whole at step 2216 (FURY_VIDEO_ACCESS_20261016). |
| `zySZoSEmIwQ` "Noita has Insane Secrets…" (2025-11-03, 1:54:56) | description and 12 chapters read; no eye chapter. |
| `sN8YfVJcojQ` Captain Freefall, "Behind the Scenes" (2026-06-01, 4:42:27) | description read; no eye mention. |
| `b23.tv/LXutmGo` | short link from the author's own comment; the redirect body is 38 bytes and does not resolve without JS. |
| `nMVHHvAGzeY` transcript | description read only; the 2:00 eye mention is the community's claim. |
| Korean/Japanese **Fandom** editions | API answers `missing`/`parse` error; the translations live on wiki.gg. |
| `namu.wiki/w/Noita` | **403** to a plain client on 2026-12-02; the body was read at step 2248. |
| RoguePod LiteCast Noita page | page serves no transcript text. |
| Bilibili `view` API for every BV above | **412** risk control throughout; the page HTML route worked instead. |
| Guest-visible comments beyond page 1 | Bilibili serves **3** root comments to a guest whatever the counter says (47 on the 2026 stream, 236 on the 2024 Cessation video). |
| `docs.qq.com/doc/DRmtIWkRHRU9TQkpi`, the "Noita 眼睛密文" document the Chinese wikis link | answers 200 with a 552 KB JS app titled 眼睛密文; no article text and **no video ids** in the served HTML. Same closure GATHER_2251 recorded for the sheet id. |

## Limits

- **The 120-minute reading floor was not met, and the 110-minute continuation floor was not met
  either: reading ran 11:33:39–12:30:02Z, 56 minutes measured (37 + 19).** The blocker is external
  and named: YouTube refused every transcript request from 11:52Z (IP block, then `UNPLAYABLE`,
  then `429` on a signed URL that the same client had just been issued), and the in-scope unread
  bodies that remained were exactly those refused videos. What could still be read was read to the
  end of its public layer — 4 new bodies, 5 full comment layers, 3 full danmaku layers and 3
  platform title sweeps in the continuation — and the step did not pad its total with re-reads.
- Eight English transcripts were fetched; six were read whole (S2254-1…-7) and two by keyword
  (S2254-8, -9). The count of "videos read" in stage 3 is therefore 8, of which 6 are full reads.
  The four bodies added in the continuation (S2254-29…-32) are read at the level of metadata,
  chapter list, description and comment layer, not transcript, and the tables say so per row.
- **The one indexed transcript passage used (F2254-21) is a search-engine rendering of automatic
  captions, not the served transcript**: it can carry ASR errors, it is not timestamped, and it is
  one extract out of a 2h14m body. It is labelled in the row and is not used to support any
  numerical claim.
- No video frame was watched and no media was downloaded. The 49-second video's content is
  inferred from its description, its danmaku and its comments, and the note says so where it does.
- Sources' printed numbers (297/309/354, 83/125, 1036, 39, the hex example) are recorded **as
  printed**; none was recomputed. The one hand check made was textual: the `4lSPZWmmoS8` template is
  present in the 2021-04-04 creation revision and absent from the 2021-02-18 description.
- Every candidate claim was searched against `notes/IDEAS.md`, `notes/EYE_FACTS.md`,
  `notes/DEV_STATEMENTS.md` and `notes/gather/GATHER_22{15,45,48,51}.md` before being called new;
  eight rows were struck as already covered (the FuryForged description/comment layer, the GLoWhNo
  chapter list, the Korean description, the PAM5 and e-mail episodes, the wiki.gg page body, the
  Letaali/Striped crops). The continuation added no duplicate: neither new body appears in any
  earlier note, and the 42-minute cut they relate to keeps its own row.
- Counting: 32 sources, 25 information items, 11 ideas. The instruction's "at most about 25" is
  read as applying to the information items, and the table sits exactly at 25.
- Nothing was measured on the eyes: no glyph count, no window length, no panel count, no formula at
  83 or 1,027. I2254-1 writes its formula and stops.

## Five-line summary

1. This step read community-made videos and podcasts about Noita's eye messages, not developer material.
2. The 2023 Chinese "ChatGPT solution" turns out to be a 49-second upload whose own description says the AI probably invented the Finnish text it prints.
3. The wiki video layer is one 2021 FuryForged video copied onto four non-English wiki texts, and the first wiki article was literally that video's description.
4. Four Russian eye videos exist on YouTube — Tedanor's 2021 survey and a three-part Nota Hero series — and the Russian wiki cites none of them.
5. A 99-minute community podcast never mentions the eyes, the 42-minute ARG post-mortem is a cut of a twice-longer stream, "ask an AI" turns out to be a cross-language genre, and no readable Eye text appeared anywhere in this step.
