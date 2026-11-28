# Resumable Separator16 guess runner · Step 1991

**The English plant returned a verified key at rank 7. The Finnish plant capped at its true rank 11, so the two-deck rehearsal missed its read requirement.** The solver’s returned letter labels failed the frozen readability check. [Panel](../results/eyeharness_1991_20261128/STAGE2.json) · [Output seal](../results/eyeharness_1991_20261128/OUTPUT_SEAL.json)

| K18 synthetic trial | Completed | Refuted | Capped | Verified reads |
| --- | ---: | ---: | ---: | ---: |
| English | 80/80 | 63 | 16 | 1 |
| Finnish | 80/80 | 8 | 72 | 0 |
| English shuffle | 80/80 | 80 | 0 | 0 |
| Finnish shuffle | 80/80 | 63 | 17 | 0 |
| W4 | 80/80 | 12 | 68 | 0 |

The English key used 12.68 CPU seconds and re-encrypted all nine bodies. One answer-assisted renaming aligned 1,027/1,027 characters. The raw output matched 193. Each control used its parent’s exact guess stream. The figures above count legal physical replays before applying the original step 917 **A27 v3** readability check. It was used with its frozen English model and thresholds for the normalized A27 alphabet, including the Finnish diagnostic. [Practice packets](../results/eyeharness_1991_20261128/PRACTICE_INPUTS.json) · [Readability rule](../results/small_key_longjob_20261102/READABILITY_V3.md)

**The restart test passed.** At 300.14 awake seconds, the Finnish controller was killed with 6 verdicts committed. The restart retried only the unfinished seventh rank. Its seven-verdict SHA-256 matched the uninterrupted replay. That prefix consisted of capped guesses.

Across 158 wrong guesses on the two plants, the median was 45.09 CPU seconds and the 90th percentile was 45.11. 87 guesses capped (55.1%). The 27.96-second mean projects to 28.1 and 346.1 CPU hours for the frozen Finnish K12 lists of 3,621 and 44,559 guesses. These are **supplied-move ceiling measurements at K18 extrapolated to K12 list sizes**. Using only Finnish practice timings raises the projections to 41.0 and 504.1 CPU hours. The rehearsal reader requires a move unavailable for the Eyes. [Rank counts](OPENSCHED_20261128.md)

## Reader interface

Provide a fixed executable and argument list in the configuration. The runner appends the following arguments.

```text
--packet PATH --guess PATH --cpu-cap SECONDS --verdict PATH --key PATH
```

The packet contains nine arrays of body glyphs plus the deck size, alphabet size and move width. The guess contains the rank, depth, zero-based space offsets per body and forced cross-body character equalities. Return a complete JSON verdict with `status` set to `refuted`, `read` or `capped`. Only `read` carries a JSON key with `q` (reset slot to glyph), `sites` (character to reader site), `separator_row` (destination to source after advancing) and the nine named `plaintext` arrays. The last character rank means space. Use one process and the provided output paths. [Runner](../scripts/eh1991_run.py) · [Rehearsal configuration](../results/eyeharness_1991_20261128/CONFIG.json)

The existing launcher sets the 5 GiB private-memory limit and hard CPU limit before execution. The runner uses one reader at a time, syncs every completed rank to the journal and publishes progress every 30 seconds while the reader runs. On restart it resumes the next rank and rebuilds the verdict hash and candidate list from the journal. The long-job runner performs no Git operations.

## Handoff

The archived English 18-cell key replayed in 11.84 CPU seconds. The first ten Finnish K18 ranks matched the archived generator byte for byte. Three toy decks matched 36 exhaustive verdicts, including three reads with two oracle keys each. The runner and configuration were pushed as `2fe7f3cf3` before generating the practice decks. [Intake](../results/eyeharness_1991_20261128/STAGE0.json) · [Toy oracle](../results/eyeharness_1991_20261128/STAGE1.json) · [Freeze](../results/eyeharness_1991_20261128/ORIGIN_FREEZE.json)

The frame-stripped Eye packet matches the committed glyph blob and the step 1967 openings. It received zero reader calls. The ignored outputs retain both practice decks, the two matched shuffles, the W4 deck, the Eye packet and the replay files. The tracked launch template requires a move-withheld reader to pass the owner gate on fresh sealed plants and matched nulls before one authorized Eye run. The request was never submitted. Step 1991 started at 05:45:56 UTC and reached the closeout checkpoint after 109.0 awake minutes. [Eye packet hash](../results/eyeharness_1991_20261128/EYE_PACKET.json) · [Launch template](../results/eyeharness_1991_20261128/LAUNCH_TEMPLATE.json)
