# Step 2254 — Tier 1 rows for lane 1 to fold

Task: community video and audio transcripts (step 2254, lane 3). Full note:
[`notes/gather/GATHER_2254.md`](../gather/GATHER_2254.md), receipts in
`results/gather_2254_20261202/`. Read-only; 43 sources, 29 information items, 16 unrun ideas.
Nothing was measured on the eyes and no ciphertext was opened.

Two-sentence summary for the ledger: This step read the spoken record around the eye
messages — eight English YouTube transcripts, the 2023 Chinese "ChatGPT solution" upload,
four Russian eye videos, a Korean summary, a Spanish history video, five community streams,
seven podcast episodes' public notes and eighteen comment layers — and found that the Chinese
"solution" is a 49-second video whose own description says the AI probably invented its Finnish
text, that the non-English video layer is one summary per language of the English record with no
Finnish body at all, and that the English podcast layer is five review episodes with no
transcripts and no eye segment. No
readable Eye text appeared. The transcript layer closed early because YouTube blocked every
caption request from 11:52Z onward and kept refusing a fifth route at 12:54Z (IP block, then
`UNPLAYABLE`, then `429` on signed URLs, then `FAILED_PRECONDITION` on the page's own transcript
token), so the reading floor stopped at 84 measured minutes with that blocker named.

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
| 10 | The eye videos' comment layers contain untested decode claims. | Read 14 comment layers under eye and adjacent videos; quote only claims, run none. | **NEW/UNCLEAR**: under *Taste the Rainbow* a 116-like comment proposes combining each x-line's rainbow colour with the eye orientation, and a 118-like one reads "wear no disguise for me" as "no mods"; under the 2025 stream viewers propose five-direction controller/teleport sequences; under the 2021 cauldron video "eyes are a recipe" and "eyes are a date". | 14 layers, 5 distinct claims |
| 11 | The English podcast layer has an eye segment. | Search the public Apple episode index for Noita, then read every hit's show notes. | **NOTHING**: five Noita game episodes, no public transcripts; RoguePod LiteCast notes (1,587 chars) have 0 eye/puzzle/secret mentions; the rest are 2020 reviews or the maker Q&A miniseries (lane 1). | 5 episodes, 1,587 chars |
| 12 | A non-English eye video layer exists beyond Chinese, Russian and Korean. | Sweep Portuguese, French, Italian, Polish, German, Spanish and Japanese queries; try Niconico. | **CLOSED with one body**: a single Spanish video (2026-10-17, 8:27, 11 views) gives the eyes 72 s and cites the 2019 GDC talk plus the community document; Niconico answers 403. | 1 body, 1 platform refusal |
| 13 | A fifth caption route (the page's own transcript token) will serve the text the other four refused. | Call `youtubei/v1/get_transcript` with the watch page's `getTranscriptEndpoint` params, its `INNERTUBE_CONTEXT` and `visitorData`. | **CLOSED**: the token is issued and decodes correctly, but every call answers `400 FAILED_PRECONDITION`; `timedtext` still 429 at 12:54Z; archive.org has 0 mirrors for 9 refused ids. | 9 ids, 5 route families |
| 14 | A Finnish-language video layer exists, as the plaintext language proposal would predict. | Five Finnish queries; read every eye-specific hit's description and chapters. | **NOTHING**: 0 Finnish-language eye bodies; hits are English Noita videos and unrelated Finnish songs. The spoken record has zero Finnish bodies. | 5 queries, 0 bodies |
| 15 | The biggest eye videos' comment layers hold a method that the videos omit. | Read six more layers (39 + 40 + 20 + 18 + 40 comments) and quote only claims. | **NEW/UNCLEAR**: a 2.2K-like long-time solver says the devs confirmed a *message* but not *recoverability*; proposals are 78 tarot + 5 elements = 83 (10 likes), PNG magic-byte headers (966), a Daniel Shiu *Solitaire* paper (566), an autostereogram reading, a gaze-direction table, and a 314-like sound-effect lead cut mid-sentence. No method, none run. | 6 layers, 157 comments, 6 claims |
| 16 | The 34-orb branch and the eye branch are connected on video. | Read the 2026 34-orb video's description, 12 chapters and 40 comments. | **NOTHING on video; comment-only**: no eye chapter; the link exists only in a four-year-old 876-like comment ("assuming the eyes or cauldron are the answers to the 34th orb"). | 1 body, 12 chapters, 40 comments |
