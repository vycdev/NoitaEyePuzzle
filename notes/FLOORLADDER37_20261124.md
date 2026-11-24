# 37-card practice puzzle floor ladder · Step 1714

**English read at 600 supplied letters and Finnish missed at 720. No shared rung qualified for a sealed panel.**

Started at 2026-11-24T01:56:16+00:00 with 147 GiB free. All inputs were synthetic. Four known-key cases passed. The step 1711 Finnish 750-letter replay matched all 16 start scores, the selected key and all 1,027 letters. [Preflight](../results/floorladder37_1714_20261124/fl1714_stage0.json)

| Supplied | Language | Supplied replay | Correct / 1,027 | Wrong pins (planted rank) | Route | CPU s | Miss |
| ---: | --- | ---: | ---: | --- | --- | ---: | --- |
| 720 | EN | 720/720 | 1027 | 0 | M / P8 | 548.9 | — |
| 720 | FI | 720/720 | 989 | 0 | M / P8 | 911.1 | no qualifying ending in the enumerated neighborhood |
| 660 | EN | 660/660 | 1027 | 0 | M / P8 | 590.3 | — |
| 600 | EN | 598/600 | 1027 | 0 | M / P8 | 1297.3 | — |

Opened matched shuffles at the lowest attempted counts were EN 600 exhausted (1058.3 CPU s), FI 720 exhausted (421.0 CPU s). Each qualifying alternative re-encrypted exactly on all nine messages. [Opened receipts](../results/floorladder37_1714_20261124/fl1714_stage1.json)

The FI 720 ending search fixed a reset that differed from the planted reset at 8 positions. It checked 35,760 distinct readings and found zero qualifying ones. The planted text scored 193.970 log₂ units higher than the selected text. [Ending audit](../results/floorladder37_1714_20261124/fl1714_ending_audit.json)

The first source lookup exceeded the thread guard. It finished on retry with a process-local proxy setting, before packet generation. The Finnish ending diagnostic resumed from the saved decision after a temporary-path error. [Recovery](../results/floorladder37_1714_20261124/fl1714_fi720_recovery.json)

Children used 5,597.8 CPU seconds and peaked at 1,418 MiB. Kept the packets, answers, selected replay keys and their dependencies for verification (613.4 MiB). Run `python -B scripts/fl1714_replay.py opened` to regenerate the packets from the retained seeds and verify the replay keys. [Retention](../results/floorladder37_1714_20261124/fl1714_closeout.json)

Opened editions. [Raquel of the ranch country](https://www.gutenberg.org/ebooks/76708) · [Otava eli suomalaisia huvituksia - 2. osa](https://urn.fi/URN:NBN:fi-fd2010-00000612) · [Source audit](../results/floorladder37_1714_20261124/fl1714_opened_sources.json)

NEXT: Test an answer-free reset-neighborhood extension on fresh bilingual 720-letter practice puzzles.
