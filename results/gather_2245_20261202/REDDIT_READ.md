# Step 2245 receipts — r/noita threads read for a first-report date or a retraction

Read 2026-12-02 05:36–06:20 UTC through the public Arctic Shift API
(`/api/posts/ids`, `/api/posts/search?title=`, `/api/comments/search?link_id=`).
Live Reddit JSON and three Redlib mirrors were tried first and refused (see the dated
negative at the end). Bodies and comment trees only; no vote, reply or account.

| thread | date (UTC) | author | claim as posted | challenge in the comments |
| --- | --- | --- | --- | --- |
| [`kde1gu`](https://www.reddit.com/r/noita/comments/kde1gu/) | 2020-12-15 03:45 | [deleted] | "Eyes within the starting cavern related to eye runes in parallel worlds?" | author's own update: above the arms are "symbols that look like notes … they do not resemble the notes that the ocarina or kantele play" |
| [`kdx9iq`](https://www.reddit.com/r/noita/comments/kdx9iq/) | 2020-12-15 23:31 | Monkeydp81 | same claim restated as a discussion: the starting-cavern runes "have something to do with the eye runes in the parallel worlds" | prsn828: "I spent a few hours trying to find any information on this in the game files and came up with **absolutely nothing. I literally couldn't find the image files that would be used to generate the eyes**"; Monkeydp81 concedes many world symbols "don't map to any of the decoded runes" |
| [`1r9pvni`](https://www.reddit.com/r/noita/comments/1r9pvni/) | 2026-02-20 08:27 | Efficient_Fig_5883 | "[SOLVED] … In-Game Alchemy Calculator: The 25-Symbol Offset (**Neon_Fox Method**)": skip the first 25 symbols, use **West-4 as the Vigenère key**, subtract, read Finnish; reported words SYVÄ / MAA / VESI | 9 min later Soul-Burn: "Completely debunked because the messages **don't change with the seed** — they are a static image in the files"; azuranc: "why is 5 and 25 sacred?" |
| [`1r9q6b1`](https://www.reddit.com/r/noita/comments/1r9q6b1/) | 2026-02-20 08:47 | same author | "[FINAL PROOF] … (The Neon_Fox Protocol)" — second post, 20 minutes after the first | post body removed by the time of reading (`[removed]`), 0 comments |
| [`1t2b0a5`](https://www.reddit.com/r/noita/comments/1t2b0a5/) | 2026-05-03 04:06 | danj707 | "Can we officially give up on the cauldron room and the eye puzzle?" | Redbulldildo and BlueEyedBendy: "Cauldron was for cessation, it's solved"; BlueEyedBendy restates the dev claim that they "weren't sure if anyone would be able to solve em" |
| [`1rxiozl`](https://www.reddit.com/r/noita/comments/1rxiozl/) | 2026-03-18 22:36 | legomann97 | eye message "floating in midair" above the first East parallel-world Lake, image post, 52 comments | the thread's "decode" is a joke ("Haista paska"); no measurement offered |

Two further 2026 sighting threads were opened and discarded as claim-free: `1tlhwwu`
(2026-05-23, a tattoo joke) and `1true1b` (2026-05-30, an ordinary parallel-world find).

What the pair `1r9pvni` + the Fandom edits fixes: the West-4-as-key claim has a **wiki
first report 2026-02-18** (Fandom rev 33100, Neon Fox77), a **Reddit restatement
2026-02-20 08:27** with a **9-minute challenge**, and a **wiki deletion 2026-02-22**. The
record held the wiki insertion and the 2026-03-02 chat version (F2226-16/17) but not the
Reddit posts.

## Dated negative — live Reddit routes, 2026-12-02 05:36–05:44 UTC

`www.reddit.com/r/noita/comments/<id>/.json` and `api.reddit.com/...` returned the site's
anti-bot HTML shell instead of JSON (16,366 B and 16,357 B, no `{}` body). Three public
Redlib front-ends refused: `redlib.catsarch.com` HTTP 429, `safereddit.com` "Reddit
blocked this request (403)", `redlib.perennialte.ch` HTTP 410. Arctic Shift's full-text
`query=` and one unfiltered window returned `{"data":null,"error":"Timeout. Maybe slow
down a bit"}` at 05:32–05:35, then answered normally at 05:37. All r/noita reading in this
step used the `title=` and `ids` endpoints, which stayed up.
