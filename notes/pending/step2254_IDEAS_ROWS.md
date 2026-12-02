# Step 2254 — Tier 1 rows for lane 1 to fold

Task: community video and audio transcripts (step 2254, lane 3). Full note:
[`notes/gather/GATHER_2254.md`](../gather/GATHER_2254.md), receipts in
`results/gather_2254_20261202/`. Read-only; 32 sources, 25 information items, 11 unrun ideas.
Nothing was measured on the eyes and no ciphertext was opened.

Two-sentence summary for the ledger: This step read the spoken record around the eye
messages — eight English YouTube transcripts, the 2023 Chinese "ChatGPT solution" upload,
four Russian eye videos, a Korean summary, two community streams, a 99-minute podcast and
five public comment layers — and found that the Chinese "solution" is a 49-second video whose
own description says the AI probably invented its Finnish text, while the entire non-English
wiki video layer is one 2021
FuryForged video copied onto five pages. No readable Eye text appeared.

| # | Idea | Test | Result | Number |
| --- | --- | --- | --- | --- |
| 1 | The 2023 Chinese ChatGPT upload is a transcript of a decoding run. | Read the page, player metadata, description, danmaku and comments; check for a subtitle track. | **NOTHING for a method; source dated**: 49 s, 2023-02-28T13:36:31Z, no subtitles, description carries a Finnish passage plus "AI可能是乱编的）每次问它结果都不一样" (the AI is probably making it up; different every time). | 1 video, 12 danmaku, 3 guest comments |
| 2 | The BV↔aid gap left by 2248 blocks identifying the 2023 video's comment thread. | Resolve `BV1UA411C7q4` through the page HTML and `player/pagelist`. | **CLOSED**: aid 310169669, cid 1031726223 — the thread already read as S2162-2/F2162-1 is this video's. | 1 id pair resolved |
| 3 | The first Eye wiki article copied the video, not a document. | Read Fandom's creation revision and the 2021-02-18/2021-03-23 descriptions. | **CONFIRMED**: 2021-04-04 creation (1,149 B) pastes the March description and embeds `4lSPZWmmoS8`; the February description has no seed and no eye mention. | 1 creation revision, 2 descriptions |
| 4 | A Russian-language eye video layer exists. | Search the host and read titles/descriptions/caption lists. | **UNCLEAR/new bodies**: Tedanor 2021-12-10 (8:47, 282,066 views) and Nota Hero 2023-06-20 (2:14, 7,312); transcripts refused. The Russian wiki page links neither. | 2 videos, 0 transcripts |
| 5 | Community podcasts discuss the eyes. | Read the public Grogpod Noita transcript (1:39:28). | **NOTHING**: 0 mentions of eye/glyph/cipher about the messages; the only "eye" is "keep an eye out" in the sign-off. | 1 transcript, 1,386 lines |
| 6 | The 42-minute ARG post-mortem is a standalone video. | Compare metadata of `hmOzG9dkPJQ` with the channel's earlier uploads. | **NEW SOURCE**: it is the cut of `I5tQQyFMWk8` (2023-01-13, 2:13:36, 15 chapters); the cut has no chapters and the same description. | 2 uploads, 15 chapters |
| 7 | The 2023 campaign had one claimed solver. | Read the long stream's indexed passage and its comments. | **UNCLEAR/new**: the streamer reads the "five eyes" as five questions/secrets held by five people with a timed reveal; commenters call the campaign a hoax and map its riddles to base-game objects (sampo, sun, salt, diamond, kolmi). | 1 passage, 63 comments |
| 8 | "Ask an AI" is only a Chinese episode. | Sweep Russian Noita videos and read descriptions/comments. | **NEW**: Nota Hero's `owBhrUw7ZUs` (2023-04-10) asks ChatGPT and never supplies the ciphertext; commenters say so and propose 0–4/1–5 encoding. 2026 Korean comments still ask why AI has not solved it. | 3 Russian videos, 45 comments |
| 9 | The Chinese video layer has subtitles that could be read. | Query `player/v2` for all four BVs with the right cid. | **CLOSED**: `subtitles: []` on all four; no machine-readable Chinese spoken text exists. | 4 cids |
