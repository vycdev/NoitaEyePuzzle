# Step 2245 receipts — tool repositories, commit histories

Read 2026-12-02 05:33–06:05 UTC with the anonymous GitHub REST API
(`/repos`, `/commits`, `/git/trees`, `raw.githubusercontent.com`). No clone, no fork, no
issue, no star. Azertinv's `cipher_fuzzer` was excluded by the task.
Repository discovery: `search/repositories?q=noita+eye` → 51 repositories.

| repo | created | last push | history read | dated claim or withdrawal |
| --- | --- | --- | --- | --- |
| `ToboterXP/EyeGlyphs` | 2023-05-02T17:05Z | 2024-08-02 | 5 commits: initial commit and "Initial Upload" both 2023-05-02, then 2023-08-28, 2024-01-11 "Better chaining", 2024-08-02 "more"; 311-entry tree | the file the wiki links (`archive/eyeGlyphs-trigram order bruteforce.py`) is in the 2023-05-02 upload, **the same day the wiki added the link**; its loop nest is 3!·3!·5! = 4,320 orderings, and 36·120 = 4,320, so the wiki's "36 standard orders" and this script are the same space; the wiki's "**~86,000**" (in the page since 2023-01-25, before the link) is ≈19.9× that and unexplained |
| `ComfyFish/eyetests` | 2023-11-06 | 2023-12-06 | 11 commits, 2 files (`eyetests.py`, `readme.md` 34,525 B) | 2023-11-06 "New reading order test" publishes a **horizontal** trigram reading and states it "produces base-10 values **between 0 and 84 with no gaps, and occasional double letters**"; 2023-12-06 adds "Test 2 – Different Reading Order" and the same day commits "**Fixed mistake messing up some numbers**" |
| `FrobtheBuilder/eye-cipher-field-notes` | 2026-10-17T04:27Z | 2026-10-17T11:51Z | 5 commits in 7 h | 08:09 "Add crib-length calibration (entry 11)"; **08:18 "Correct letter count in entry 11 (about 160 distinct letters, not 270)"**; 08:43 "Add entry 12: ciphertext-only model check is **inconclusive**" (a self-downgrade); 11:50 "entry 13 (language-guided search falls short)"; 11:50 also fixes a **`--timeout` that was ignored** because "CaDiCaL holds the interpreter lock, so the timer thread never ran" |
| `trapperl/noita-eye-puzzle` | 2026-09-15T16:58Z | 2026-09-15T17:45Z | 7 commits in 47 min | 17:27 "family re-match capped near 0.4 regardless of layout" → **17:32 "Perturbation test …; retract the re-match cap"**, five minutes later, with `FINDINGS.md` §4.2 "Correction: the re-match cap does not exclude the family" (P = 0.48/0.50, 0.23/0.22, 0.21/0.19 for 1/2/4-letter changes) |
| `rafern/noita-eye-messages` | 2025-11-18 | 2026-01-10 | 50 commits in 7 weeks, Rust search harness ("Validate ARX round count", "Allow both encryption and decryption for search") | 2025-12-26 two corrections in one day: "Fix performance issue" and "**Undo swap of decrypt and encrypt (whoops)**" |
| `ThePhoenix78/Noita_Eyes_Tool` | 2024-12-08 | 2024-12-10 | 22 commits, 8 of them "Add files via upload" on 2024-12-08 | no claim in the history; dated negative for a measurement |

Repository histories that are already in the record and were **not** re-read for credit:
`Macuyiko/noita-eyes` (witness set, S2229-31), `lamia-zamia/Noita_eyes` (the export,
S2229-23/2231), `Null-H3x/Eyes`, `Lymm37/eye-messages`, `kylegrover/eyeyeye`.

Cross-check of the one arithmetic used: the wiki's "~86,000" is ~19.9× the linked script's
4,320. The script has three nested loops over `permutations(range(3))`,
`permutations(range(3))` and `permutations(range(5))`; 6·6·120 = 4,320. The wiki text gives
no script, no count method and no date for the figure. 86,400 = 720·120 would correspond to
adding a 6-fold loop; none is present in that file. This is arithmetic on published code
only; nothing here was measured on the eyes.
