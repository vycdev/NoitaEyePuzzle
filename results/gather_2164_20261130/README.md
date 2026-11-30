# Gathering 2164 receipts

The [report](../../notes/gather/GATHER_2164.md) assigns source and finding IDs. These receipts retain the locators and scope needed to reproduce the dated observations.

- [TRAILERS.tsv](TRAILERS.tsv) records YouTube publication fields, one-second frame intervals, archived description bodies and the foundation photograph. Trailer frame coverage uses the highest-resolution timed storyboards advertised in the three original player responses. Press kits are dated Wayback page bodies. Their visible Video sections supply the named trailers. The commented-out alternative Reveal embed earns zero credit.
- [SHOWCASE_BUILD.png](SHOWCASE_BUILD.png) records the pause menu's August 7 label at 0:20 in Nolla's September 13, 2019 showcase. The crop excludes neighboring seed text. It is enlarged with contrast raised for legibility.
- [PRESS.tsv](PRESS.tsv) separates the recording's evidence of play date, the player's build stamp and the video's publication date. [PRESS_BUILD.png](PRESS_BUILD.png) shows the lower-left labels or window title and selected original Nolla notes. The crops enlarge the public frames for legibility. The October 8 and 10 entries can each be read under their respective heading in a single frame of Clifford part 1.
- [LATE_SOURCES.tsv](LATE_SOURCES.tsv) records confirmed and negative body coverage for the maker follow-ups, versions and overlaps. [MUSEUM.tsv](MUSEUM.tsv) gives the later interview ranges and identifies uncertain material. The Finnish drafts were made with `pywhispercpp`, the multilingual Whisper small Q5_1 model and 16 kHz mono PCM from the museum's public upload. Most later windows start fresh every six minutes. The receipt flags the short range that uses the base model and uses paraphrases for the Finnish speech.
- [CLOCK.tsv](CLOCK.tsv) records UTC and process-independent monotonic elapsed awake time for stage starts and checkpoints.

Public footage and text required no account. Parsing and speech recognition ran locally with one decoding thread per job. Compact evidence omits the original media, machine transcripts, package and model caches, and interim frames.
