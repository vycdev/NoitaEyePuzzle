# Receipts · step 2238 (gather): the makers' spoken record

Reading-only step. No code was run beyond caption-to-text conversion (`scripts/gather2238_caps.py`, a
json3→lines formatter) and word counts by `grep -c` over those text files. No Eye input file was read or
hashed; no glyph was counted; nothing was fitted; no audio was downloaded, transcribed or played; no test was
run.

Repo state at start: `git status --porcelain` empty; head `a725baa7a`.
Clock: start 2026-12-02 00:54:22 UTC (hard stop 03:54:22 UTC).

## Fetch log (public caption tracks and pages only; nothing behind a login)

| Source | URL | HTTP | bytes / events | sha256 (first 16) |
| --- | --- | --- | --- | --- |
| S2238-1 | https://www.youtube.com/watch?v=Mr3E_voEG8Y (auto `en-orig`) | 200 | 1,719,098 B, 2,169 events to 7,251.83 s | `ffb6f5c64c6c0b58` |
| S2238-2 | https://www.youtube.com/watch?v=kZsMZjzT0ZM (auto `en-orig`) | 200 | 1,502,272 B, 1,914 events to 6,597.07 s | `250e621f53c83d42` |
| S2238-4 | https://www.youtube.com/watch?v=1pUItG5RUTM (auto `en-orig`) | 200 | 1,876,051 B, 2,427 events to 8,364.82 s | `cedb33787a322dac` |
| S2238-5 | https://www.youtube.com/watch?v=8eTFea_UZcc (auto `en-orig`) | 200 | 1,074,257 B, 1,352 lines | `1f5152f656deb76e` |
| S2238-6 | https://www.youtube.com/watch?v=cmYlCRt460U (auto `en-orig`) | 200 | 974,501 B, 1,285 lines | `2ab11e3da93b3f7c` |
| S2238-7 | https://www.youtube.com/watch?v=tNTxiLfnh1E (auto `en-orig`) | 200 | 496,775 B, 811 lines | `cff7ccf14880545b` |
| S2238-8 | https://www.youtube.com/watch?v=WjuEnEuF9xI (auto `en-orig`) | 200 | 402,422 B, 611 lines | `7d630ab5e59b6204` |
| S2238-9 | https://www.youtube.com/watch?v=Gvw81L5zJJU (auto `en-orig`) | 200 | 65,636 B, 94 lines | `abf2de7dcef3232a` |
| S2238-10 | https://www.youtube.com/watch?v=5T_DBlXL0YQ (auto `en-orig`) | 200 | 924,040 B, 1,426 lines to 3,425.52 s | `171ac80e6bb73eee` |
| S2238-12 | https://www.youtube.com/watch?v=suva68zSroM (auto `en-orig`) | 200 | 5,723,860 B, 8,707 lines | `a2782cfbe9d3e30e` |
| S2238-12 | https://www.youtube.com/watch?v=mZPqByuhq3Y (auto `en-orig`) | 200 | 5,541,536 B, 8,332 lines | `1b19782f869b0c19` |
| S2238-15 | https://www.youtube.com/watch?v=0MPixfTPt-8 (Freeplay 2009 keynote 1/6) | 200 | 96,960 B, 157 lines | `0254a34c1235398b` |
| S2238-15 | https://www.youtube.com/watch?v=MR5zVD9-n_Q (2/6) | 200 | 143,017 B, 205 lines | `4e279aa035f5cea1` |
| S2238-15 | https://www.youtube.com/watch?v=PZL6OUPTL3Y (3/6) | 200 | 148,943 B, 194 lines | `5302fcce68f516c6` |
| S2238-15 | https://www.youtube.com/watch?v=081qZ9RqEs8 (4/6) | 200 | 164,503 B, 235 lines | `17dd9a71f6bf7558` |
| S2238-15 | https://www.youtube.com/watch?v=e4Tfbk0fU_M (5/6) | 200 | 112,074 B, 175 lines | `99d3571d282614ba` |
| S2238-15 | https://www.youtube.com/watch?v=Y-TCoKwwamI (6/6) | 200 | 147,326 B, 207 lines | `1900b9d44e564bfd` |
| — | https://www.youtube.com/watch?v=Fy0aCDmgnxg (auto `en-orig`) | 200 | 263,598 B, 361 lines | `15bb93bf8e0e24c2` |
| — | https://www.youtube.com/watch?v=j8PapSJrsxE (auto `en-orig`) | 200 | 153,015 B, 226 lines | `c4bbc585e44cc3cb` |

Two independent byte checks tie this step to step 2232: `Mr3E_voEG8Y` hashes to `ffb6f5c6…` and
`kZsMZjzT0ZM` to `250e621f…`, matching S2232-49 and S2232-48 exactly. The two caption tracks are therefore the
same bytes this lane already held; what is new is the line-by-line read, not the capture.

## Dated negatives (refusals and absences, not oversights)

- **noita.wiki.gg**: the "Official Interviews and Videos" page returns HTTP 200 with a JavaScript challenge
  body and no article text; both `/api.php` forms return a challenge page or a blocked document to a normal
  user agent on 2026-12-02. The catalogue was used by step 2232 and could not be re-read here.
- **Wayback CDX**, 2026-12-02: `fantasticarcade.com` has one 2018–2019 capture (2018-01-23, HTTP 301);
  `egx.net` and `paxsite.com` return **no** archived URL whose path contains "noita".
- **Roguelike Celebration** channel `UCKv_QzXft4mD6TXmQBZtzIA`: 311 videos enumerated; no Q&A recording, no
  2021 day-stream archive (longest video 7,257 s). The complete Q&A behind the published eye-decorations clip
  is not there.
- **Nolla Games** channel `UCOW-sQkfqvRU0Yn0aB9pS7g`: 32 videos 2017–2024; no launch-day stream and no
  anniversary stream. `@nollagames` has no videos tab; the channel has **no streams tab** and **no shorts tab**
  (both answer "this channel does not have …"), and one playlist (soundtrack A-side). The 2019-09-13 stream is a
  regular upload, not an archived live event.
- **Not approached at all**, per the task's own rules: GDC Vault pages requiring purchase or login (only the
  free session record already held at F2232-6 was referenced); the EDGE April 2018 print; the audio-only
  podcast parts; anything needing ASR or audio download.

## Method notes

- Captions were fetched with `yt-dlp` from `~/eyeloop/venv` (2026.11.23), `--skip-download
  --write-auto-subs --sub-langs en-orig --sub-format json3`, no cookies and no account. Automatic captions,
  so an ASR-mangled phrase is a real limit on every quotation; each quotation in the note is marked [ASR]
  where the text is visibly garbled.
- Word counts are `grep -ic` over the deduplicated line file produced by `scripts/gather2238_caps.py`
  (consecutive duplicate caption events dropped, which is why line counts are below event counts).
- Reading is measured by the wall clock between checkpoints, not by tokens; `CHECKPOINTS.md` records each.

## Files kept

The note (this step's deliverable), `CHECKPOINTS.md`, `QUOTES.tsv` and this file are committed. The caption
JSON and the derived text files stay under this result's ignored `generated/` and were deleted at close-out
after the quotations below were copied out; the source bytes are re-fetchable with the command above and are
identical to the two hashes recorded by step 2232.
