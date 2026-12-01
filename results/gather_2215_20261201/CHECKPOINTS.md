# Step 2215 — reading clock

Wall clock only (`date -u`), as the task requires. Each line is a checkpoint taken before or after a stage; later lines record reading done while the enumeration retry ran.

| UTC | Stage | What had been read by then |
| --- | --- | --- |
| 2026-12-01 14:04:31 | start | Clock noted; prior gather notes (2211, 2208, 2202, 2200, 2157) opened to build the already-covered list. |
| 2026-12-01 14:05:03 | stage 1 begins | Arctic Shift post search probed; `query=` and unsorted `after/before` windows time out, `sort=asc` with `title=` works. A polite 48-request background enumeration launched at 14:09:54. |
| 2026-12-01 14:11 | stage 1, 2021 | 2021 H1 title list read; `m0o3kx`, `mgy3kj`, `mp4jov`, `ledvuk`, `lxgs6w`, `l4fm92` bodies and comment trees read. |
| 2026-12-01 14:20 | stage 2, wikis | wiki.gg 60-revision list and talk-page history read (bodies of three revisions then blocked by Cloudflare); Fandom 31-revision list read. |
| 2026-12-01 14:24 | stage 2, Steam | Steam discussion search parsed; three 2021–2024 thread bodies read; the 2024 guide dated. |
| 2026-12-01 14:29 | stage 3, videos | The three FuryForged videos' comment threads fetched and read (39–40 comments each); the 2023 e-mail episode's primary documents read (`defektu` compilation, H.S. Q&A, `eyesofnoita.com` captures). |
| 2026-12-01 14:33 | stage 3, forums | Something Awful pages 148–218 at two-page steps fetched and parsed; the 2023 and 2024 remarks extracted. |
| 2026-12-01 14:39 | stage 1, 2023–2024 | 2023 H1 and 2024 H1 title lists read; the 2023 posts, the 2022–2024 sightings, the March 2024 Claude-3 attempt and the February 2024 update video read. |
| 2026-12-01 14:46 | stage 1, retry pass | First enumeration finished at 14:44:21 with 26 of 48 windows errored; a 45-second-spaced retry pass launched at 14:40:45. |
| 2026-12-01 14:56 | stage 3, 2020 threads | The four 2020 threads re-read for later replies; Raven_Reverie's 2021-03-16 "33 orb run" report and the three-thread copypasta found. |
| 2026-12-01 15:02 | stage 2 unblocked | `action=parse` stayed blocked but `action=query&prop=revisions&rvprop=content` answered; the 2021, 2023 and 2024 wiki bodies were then read and diffed. |
| 2026-12-01 15:08 | stage 1, trigram origin | Xkeeper's February 2021 document thread read whole: The_Duck1's 2021-02-07 trigram derivation found, 23 months before the wiki documented it. |
| 2026-12-01 15:12 | stage 2, Fandom | The Fandom page's 2023-05-20 import read whole: the Knowledge/Theories split and the theory census. |
| 2026-12-01 15:15 | stage 3, forum backfill | Something Awful pages 126–149 scanned for 2021 content: no eye-panel remark on any of the nine pages. |
| 2026-12-01 15:22 | stage 1, retry result | Retry had recovered 2021-01 eye, 2021-01 glyph and 2022-01 cipher and 2022-01 rune; 2022-01 eye/eyes/decode and 2021-01 rune failed three attempts each. |
| 2026-12-01 15:41 | stage 1, 2024 H2 | The retry recovered the 2024 second-half `eye` window (34 titles): the September 2024 transcription wave and the December posts read. |
| 2026-12-01 15:55 | close of reading | 38 source rows, 96 fact rows and 7 idea rows written; the retry had recovered 2024-07 `eye`, `eyes` and 2024-01 `glyph`/`rune`/`decode` and still had `eyes`/`glyph`/`rune` for 2024-07 and several 2021–2022 terms outstanding. |
| 2026-12-01 15:48 | retry finished | `RETRYDONE`. 35 of 48 windows ended with data; 13 remain timed out (`2021-01-01 rune`, `2021-07-01 cipher`, `2021-07-01 decode`, `2022-01-01 decode/eye/eyes/glyph`, `2022-07-01 eye`, `2023-01-01 rune`, `2023-07-01 eye`, `2024-01-01 eyes`, `2024-07-01 cipher/glyph`). |
