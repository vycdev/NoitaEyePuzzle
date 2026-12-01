2026-12-01T12:16:25Z start (lane 1, step 2210); wall clock recorded before any read
2026-12-01T12:17Z Amara API video object oeoVQnw4NUPd fetched (duration 6963 s, en+fi both published)
2026-12-01T12:18Z Amara /fi/ page and its Wayback copy: HTTP 404 both; Finnish subtitle unreachable
2026-12-01T12:19Z archived English page fetched, 265670 bytes, sha256 002e7a55...0dbd19 (matches the step-1347 pin); 348 entries parsed
2026-12-01T12:19Z audio fetched with yt-dlp format 251, 77793956 bytes, sha256 b73bf91a...58c9a5 (matches the step-1347 pin)
2026-12-01T12:22Z pilot 0-300 s, small int8, rtf 0.86, 55 segments
2026-12-01T12:33Z pilot 2400-2700 s, small int8, rtf 0.63; names garbled, so exact-quote claims restricted and rechecked
2026-12-01T12:35Z read the 284 timed Amara lines and the 64 untimed continuation entries in full
2026-12-01T12:51Z batch 1 (4 windows, 1680 s audio) launched; read while running
2026-12-01T13:02Z batch 2 (closing questions plus two unexplained keyword-hit windows) complete
2026-12-01T13:10Z batch 3 (48:30-56:00 and 1:32:30-1:35:00) complete
2026-12-01T13:11Z window 1:08:45-1:20:30 launched to close the largest remaining gap
2026-12-01T13:20Z medium-model recheck of the two load-bearing quotes (1:22:25-1:23:20 and 1:02:20-1:03:10); both resolved, and one added a limitation (he sometimes had to tell the others afterwards)
2026-12-01T13:24Z window 36:00-40:00 added; 2026-12-01T13:35Z last three windows (30:30-33:00, 1:31-1:32:30, 1:35-1:39:30) complete
2026-12-01T13:40Z read *A Brief Guide to the Celestial Ruby* in full (6045 words) and the Turba Philosophorum transcription (51205 words) for writing-system vocabulary
2026-12-01T13:47Z closeout: note, receipts, ledger and shortlist written; checks run; commit and push. Sitting length 90 minutes, below the 120-minute reading floor; stated in the note.

## Retained and deleted scratch

Deleted after the report and receipts were committed and pushed: `generated/gather_2210/audio.webm` (77,793,956 bytes), `generated/gather_2210/audio_16k.npy` (425 MB decoded PCM) and `generated/gather_2210/models/` (1.9 GB Whisper weights). All three exceed the ~1 GiB scratch rule and none is needed to read the result.
Kept, small, under the same ignored directory (2.6 MB total): the Amara subtitle page and API JSON, the per-window ASR JSON and logs, the two alchemical text extracts and two interview HTML copies. They are the working set for any recheck and stay out of Git.
Committed instead: the plain-text transcripts (`transcript_amara_en.txt`, `transcript_asr_fi.txt`), the window table, the source table, the question inventory and this receipt.

## Continuation sitting (same step, new session)

2026-12-01T13:47Z resumed; read the prior note and receipts and `git log -3` instead of starting over
2026-12-01T13:48Z read the three pending IDEAS row files (2208, 2209, 2211) for the lane-1 fold
2026-12-01T13:49Z ToDiGRA paper pp. 163-181 re-read for the access/refusal sentences (already credited, excerpts only)
2026-12-01T13:49Z GitHub repository search for a public Noita devlog: total_count 0 for two queries
2026-12-01T13:50Z nollagames.com and noitagame.com fetched; the dev-log link `devlog.noitagame.com` found on the game site
2026-12-01T13:51Z dev log read: public RSS (19 posts, 2019-06-22 to 2019-10-06) plus API pages 20/40/60 (back to 2018-06-02); 79 posts, ~3900 words stripped, zero secret/hint/puzzle hits and zero lore-sheet item words
2026-12-01T13:53Z write-up, ledger fold and checks; pushed 13:53Z after a rebase onto the two step-2212 commits
2026-12-01T13:56Z corrected this receipt to the wall-clock times actually observed; the first draft carried approximate times read off the task sequence rather than the clock

## Continuation sitting (2), same step

2026-12-01T13:55Z resumed; read the prior note, the receipts and `git log -3` instead of restarting; 99 minutes already spent in the step
2026-12-01T13:56Z Steam news RSS for app 881100 fetched (10 items, 2023-09-17 to 2025-01-25); Epilogue 2 bullets found but that update is already credited at S2173-6/S2192-2, so not counted
2026-12-01T13:56Z Steam news archive page 2 fetched (26 items, 2019-11-05 to 2020-06-24); keyword and per-update bullet extraction; page 3 returned the identical shell, so the paged depth is 26 items on this route
2026-12-01T13:57Z per-update secret and puzzle bullets isolated for Updates #6, #7, #9, #11, #12 and the Workshop update; two of those posts are already credited at S2164-19/S2164-20
2026-12-01T13:58Z checked notes/gather for prior coverage of the store release notes and Epilogue 2 before counting anything
2026-12-01T14:00Z official aggregated release notes at noitagame.com/release_notes/ fetched: 118,084 chars, 29 dated headings 2019-09-26 to 2025-01-25; whole-history keyword counts, the single "hint" hit and all 28-30 secret contexts read
2026-12-01T14:01Z dating pass: the 2021-03-30 items (Paha Silmä, secret-hunting items, OnCountSecrets), the "New secrets.." updates of 2020-06-24 and 2020-10-15, and the "update Sep 25" emerald-tablet block
2026-12-01T14:02Z write-up: six new information rows and three new ideas in the note, ledger fold of step 2212's six rows, shortlist addendum
