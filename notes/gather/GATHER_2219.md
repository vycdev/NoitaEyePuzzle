# Step 2219 — when the eye tools changed how they read, order and default the glyphs, 2021–2024

Five-line summary.

1. This pass dated the tool side of the 2021–2024 record: release bodies, issue threads, READMEs at more than one revision, behaviour-naming commit messages, and the code that fixes each tool's default, for thirty-odd public repositories plus the two wikis' link sets.
2. Four representations were actually available in code in that order: raw direction digits (from 2021), base-5/base-10 trigram values 0–124 (April 2021), an ASCII+32 *display* (October 2021), and a native hex→base-7→base-5 chain — stated publicly on the Fandom wiki on 20 May 2023 and implemented in code in September 2023; a fixed +32 default with no alternative was the 2023 desktop tool's, and switchable 32/33/BASE64 came only in February 2024.
3. Read order was configurable in code from 14 July 2021 (four provider families with per-parity direction flags), then as six intra-trigram permutations defaulting to `acb` from 15 June 2023, then per-pane in the web port from 30 January 2024; the panel pair order East 1, West 1 … East 5 was fixed in the embedded data of every tool inspected and never a dated option.
4. The wiki moved its own value range from “1–83 out of 125” (30 December 2022) to “0–82 out of 0–124” (5 January 2023, 19:00) and adopted “ascii+32” four hours earlier the same day; it linked only three code tools in sixty revisions (Toboter 2023-05-02, Lymm's script via GitLab 2024-01-13, Chillie's web port 2024-01-18) and never linked Silmat-Auki, the pattern scanner, the gap tool or the Eye Inspector; the community's own index carries a thirteen-row tool section that likewise omits those four, and it supplies the earliest dated description of the Lumikki tool (8 November 2024, “convert eyes into an ASCII+32 data set”) and of Toboter's “~86000” reading-order script (2 May 2023).
5. No readable Eye text appeared and nothing was decoded, measured or fitted; every row below is a dated quotation or a dated source line, and the repositories with no prose at all are named.

Reading clock: 2026-12-01 16:09:20 UTC start, note sealed 17:01 UTC — **52 minutes of wall-clock reading, so the requested 120-minute floor was not met**; the named routes were exhausted before the halfway mark (every release body, every issue thread, every exposed README revision and every behaviour-naming commit in the inventory), and the lane-3 continuation items that remain are other steps' subjects. Checkpoints in [CHECKPOINTS](../../results/gather_2219_20261201/CHECKPOINTS.md). Read-only: no tool, repository script, solver or glyph computation was executed, and fetched pages were kept only under ignored `generated/` and deleted at close.

**Method and limits.** Dates are GitHub/GitLab commit *author* dates unless a release, issue or wiki revision is named. A commit date is not proof of public availability: SirCapybar's repository says in a 2021-07-17 message that it was made public that day, and the other repositories' private periods are unknown. Terse commit messages (“Update index.html”, “more”, “fix”) are reported as terse; nothing is inferred from them. Code was read as text only to recover a default value or a named option, never executed. GitLab and GitHub metadata came through the public APIs with the existing read-only client; nothing was posted, starred or cloned.

## Sources

| ID | Repository or document, what this step read, and its dates |
| --- | --- |
| S2219-1 | [Muddykat-tech/Silmat-Auki releases](https://github.com/Muddykat-tech/Silmat-Auki/releases): both release bodies whole — `development-version` (0.3, published 2023-06-15T13:59:11Z) and `dev-0.3.1` (published 2023-06-15T16:26:09Z). |
| S2219-2 | [Silmat-Auki issues](https://github.com/Muddykat-tech/Silmat-Auki/issues?q=is%3Aissue) #1–#4, bodies whole, all four opened 2022-12-17…19 by the author, zero comments in every thread. |
| S2219-3 | Silmat-Auki commit messages and author dates, all 25, from the initial commit 2022-12-17T13:31:26Z to 2023-12-27T03:53:26Z. |
| S2219-4 | Silmat-Auki `README.md` at three of its five revisions: `a352032c` (2022-12-17), `b9404d2f` (2023-06-02), `5837d92d` (2023-12-27, current). |
| S2219-5 | [Silmat-Auki wiki Home history](https://github.com/Muddykat-tech/Silmat-Auki/wiki/Home/_history): all four revisions (2022-12-17 ×2, 2023-06-02 ×2) and the body of the first and last, compared. |
| S2219-6 | Silmat-Auki desktop source as text: `TrigramReadMode.java`, `TrigramView.java`, `EyeData.java`, `EyeMessages.java`, `ApplicationMode.java` at `a55d33e7`. |
| S2219-7 | [Silmat-Auki-Online commits](https://github.com/Muddykat-tech/Silmat-Auki-Online/commits/main), all 11 (2024-01-29T09:07…2024-02-19T10:43), plus `commits?path=` histories for `app.py`, `modules/trigram_message_analysis.py`, `static/python/trigram_helper.py`, `templates/html-pages/index.html`. |
| S2219-8 | Online `static/python/trigram_helper.py` at two revisions: `cb7c82f7` (2024-01-30, first version) and `3355daad` (2024-02-19, current). |
| S2219-9 | Online landing template `templates/html-pages/index.html` at `714e144c`, `49c530fa` and `4bdd0176` (offset sentence present/absent test). |
| S2219-10 | [Janoxigen/LymmPatternScanner commits](https://github.com/Janoxigen/LymmPatternScanner/commits/main) (12, 2024-02-29…2024-10-05), `SETTINGS.py` whole, and the first two lines of `input/CYPHERTEXT EYES RAW.txt`. |
| S2219-11 | [SaltyOutcome/Eye_Gap_D-D commits](https://github.com/SaltyOutcome/Eye_Gap_D-D/commits/main) (13, all on 2024-08-22/24), and `index.html` at the first upload `f47d531a` and at HEAD `b3556c56`. |
| S2219-12 | [Eye_Gap_D-D issue #1](https://github.com/SaltyOutcome/Eye_Gap_D-D/issues/1) body whole (2026-01-08, Fizzboks, no comments); the 2026 fork's change is already S2159-79. |
| S2219-13 | [SaltyOutcome/EyeFrequencyGroups- commits](https://github.com/SaltyOutcome/EyeFrequencyGroups-/commits/main) (6, all 2024-05-18) and the `const eyes = [...]` arrays in `index.html`. |
| S2219-14 | [SaltyOutcome/Eye-Sum-Alignments commits](https://github.com/SaltyOutcome/Eye-Sum-Alignments/commits/main) (2: 2024-04-27 upload, 2024-08-22 rename) and the page's headings and controls. |
| S2219-15 | [defektu/Noita-EyeDiffs commits](https://github.com/defektu/Noita-EyeDiffs/commits/main) (13, 2024-03-03T17:40…21:02) and `eye-vis.js` whole (data arrays, `compareEyes`, `compareAll`, `init`). |
| S2219-16 | `defektu/noita-early-access-data`: repository metadata only (created 2022-10-02, `readme` → 404). Negative row. |
| S2219-17 | [GitLab realgonzogames/lymms-binoculars](https://gitlab.com/realgonzogames/lymms-binoculars): project record (created 2024-01-13T02:41:36Z), all 6 commits, README whole, `lymmsbinoculars.py` function list. |
| S2219-18 | [chillie-ilya/lymms-binoculars-web commits](https://github.com/chillie-ilya/lymms-binoculars-web/commits/main) (12, 2024-01-18…2024-11-18), README at HEAD and at its 2024-02-26 revision. |
| S2219-19 | [ToboterXP/EyeGlyphs commits](https://github.com/ToboterXP/EyeGlyphs/commits/main) (5, 2023-05-02…2024-08-02), root tree, and `archive/eyeGlyphs-trigram order bruteforce.py` whole. |
| S2219-20 | Noita Wiki (wiki.gg) `Eye Messages` **wikitext of all 60 revisions**, fetched once through `action=query&prop=revisions&rvprop=content` (two requests, 2021-04-04…2026-10-09) and scanned locally for link hosts and dated sentences. |
| S2219-21 | Noita Fandom wiki `Eye Messages`: revision list (31 revisions, 2021-04-04…2026-02-22), the body of the 2023-05-20 refresh (rev 27768, 8,194 bytes) whole, and the current wikitext through `action=parse`. |
| S2219-37 | Pinned silmä-cryptography archive, [`silmä-cryptography-817530812454010910.md`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md) (108,166 lines, 5.35 MB), downloaded once to ignored storage and machine-scanned for the tool names Silmat-Auki, pattern scanner, Eye Inspector, gap page, binoculars, Lumikki, with the first dated message per name read in context. |
| S2219-38 | The same scan of [`silmä-novel`](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md) (3.37 MB): 1 “silmat” hit, 25 “binoculars”, 0 “pattern scanner”, 0 “eye inspector”. |
| S2219-39 | [ngraham20 pull-request list](https://github.com/ngraham20/NoitaCryptographyResearch/pulls?q=is%3Apr), all 16 titles and dates (2021-10-13…2021-11-03), subjects only — the PR discussions were not opened. |
| S2219-40 | `tomster12/web-analysis` commit `ea76963e` patch (2024-04-18/19, “Better spacing and gap button”), read for the `hasGaps` default. |
| S2219-41 | [The Emerald Tablet document index](https://docs.google.com/spreadsheets/d/1Aih_3v9BMbVI-MQQgWP51HTTplgRwXi2jRKYgyhPMao/export?format=csv) (5,906 bytes, 85 rows, dated M/D/YYYY), re-read this step for its tool section “Eye Messages - Code, Data Sets, Tools” (13 rows, rows 21–38) rather than for its document dates, which remain S2211-50/F2211-51. |
| S2219-42 | [Azertinv/cipher_fuzzer](https://github.com/Azertinv/cipher_fuzzer) and [cipher_bruteforcer](https://github.com/Azertinv/cipher_bruteforcer): repository records, all commit messages (2022-10-24…2022-11-27) and the fuzzer README whole. |
| S2219-22 | [Lymm37/eye-messages wiki, Reading Orders history](https://github.com/Lymm37/eye-messages/wiki/Reading-Orders/_history): two revisions, 2025-11-05 and 2025-11-09 (body already S2205-17). |
| S2219-23 | [ngraham20/NoitaCryptographyResearch](https://github.com/ngraham20/NoitaCryptographyResearch): all 78 commit messages (2021-10-06…2021-11-03) and `README.md` at six of its seven revisions, `1c9b15f8` (2021-10-13) through `07029837` (2021-10-18). |
| S2219-24 | [SirCapybar/NoitaEyeGlyphResearch](https://github.com/SirCapybar/NoitaEyeGlyphResearch): commit messages (2021-07-03…2023-09-01), `TrigramProvider.cs`, `Trigram.cs`, `Statics.cs` at all five of its revisions, README at `dc6d45e2` and HEAD. |
| S2219-25 | [Luucid/noitaEyes](https://github.com/Luucid/noitaEyes): all 7 commit messages (2021-04-14…23) and README whole. |
| S2219-26 | [ScottehMax/noita-eye-renderer](https://github.com/ScottehMax/noita-eye-renderer/commits/main) commit messages (2023-01-14…18). |
| S2219-27 | [SamuelWhittle/noita-eye-patterns](https://github.com/SamuelWhittle/noita-eye-patterns/commits/main) commit messages (2023-05-29…06-19). |
| S2219-28 | [FortunesFavored/NoitaEyePy](https://github.com/FortunesFavored/NoitaEyePy): all 5 commit messages (2023-09-12…17), `src/README.md`, `src/EyeGenerator/eyeSource.py` whole. |
| S2219-29 | [greystorm101/NoitaEyeCipherTools](https://github.com/greystorm101/NoitaEyeCipherTools): all 7 commit messages (2022-12-22…24), README whole, first line of `cipher_data/single_char_strings/east1` and of `cipher_data/interleaved/east1`. |
| S2219-30 | [ComfyFish/eyetests README](https://github.com/ComfyFish/eyetests) whole (11 commits, 2023-11-06…2023-12-06). |
| S2219-31 | [lastCoyotes/eyeGlyphs](https://github.com/lastCoyotes/eyeGlyphs) commit messages (7, 2022-12-12…15). |
| S2219-32 | [tomster12/web-analysis](https://github.com/tomster12/web-analysis): commit messages (2024-04-18…2026-01-23) and the patches of `be4f90cc` and `dcccf0d2`. |
| S2219-33 | [codewarrior0/noita-eye-glyph-analyses](https://github.com/codewarrior0/noita-eye-glyph-analyses): all commit messages (2021-11-25…12-20) and the one-line README. |
| S2219-34 | [ThomasElvangMoeller/NoitaEyes `Program.cs`](https://github.com/ThomasElvangMoeller/NoitaEyes) (single commit 2024-02-19T20:11:13Z). |
| S2219-35 | Inventory-only reads (repository metadata, release and issue counts, commit subjects only, no body): `gamma-delta/kilpikonna`, `luna-niemitalo/NoitaEyeMystery`, `ChrisMzz/noita-math-models`, `RoKrama/Noita_eyes`, `dshebib/noita-eyes-vectorized`, `linusmartensson/noitafun`, `awpr/noita-silma-plots`, `jpalacios84/noita-eye-puzzle`, `FortunesFavored` ×3, `otbshs/Maples-…-trigram-Inverter` (empty), `ThePhoenix78/Noita_Eyes_Tool`, `Lymm37/Eye_Gap_D-D`, `tomster12/eye-inspector`. |
| S2219-36 | GitHub repository search `noita eye` / `noita glyph`, sorted by creation (52 + 12 hits), for inventory completeness against S2159's list. |

## Inventory (stage 1)

Evidence available per repository. “No README” is the `readme` endpoint returning 404. GitHub metadata read 2026-12-01.

| Repository | First–last public date in the window | What exists |
| --- | --- | --- |
| Muddykat-tech/Silmat-Auki | 2022-12-17 → 2023-12-27 | **2 releases**, 4 issues, 25 commits, README ×5 revisions, 4 wiki revisions, code |
| Muddykat-tech/Silmat-Auki-Online | 2024-01-29 → 2024-02-19 | 11 commits, README ×1, code |
| Janoxigen/LymmPatternScanner | 2024-02-29 → 2024-10-05 | 12 commits, no README, `SETTINGS.py` |
| SaltyOutcome/Eye_Gap_D-D | 2024-08-22 → 2024-08-24 | 13 commits, no README, 1 issue (2026) |
| SaltyOutcome/EyeFrequencyGroups- | 2024-05-18 | 6 commits, no README |
| SaltyOutcome/Eye-Sum-Alignments | 2024-04-27 → 2024-08-22 | 2 commits, no README |
| defektu/Noita-EyeDiffs | 2024-03-03 | 13 commits, no README |
| defektu/noita-early-access-data | 2022-10-02 | no README, data only |
| realgonzogames/lymms-binoculars (GitLab) | 2024-01-13 → 2024-09-27 | 6 commits, README, script |
| chillie-ilya/lymms-binoculars-web | 2024-01-18 → 2024-11-18 | 12 commits, README ×3 |
| ToboterXP/EyeGlyphs | 2023-05-02 → 2024-08-02 | 5 commits, no README |
| ngraham20/NoitaCryptographyResearch | 2021-10-06 → 2021-11-03 | 78 commits, 16 PRs, README ×7 revisions |
| SirCapybar/NoitaEyeGlyphResearch | 2021-07-03 → 2023-09-01 | ~25 commits, README ×2 |
| Luucid/noitaEyes | 2021-04-14 → 2021-04-23 | 7 commits, README ×3 |
| codewarrior0/noita-eye-glyph-analyses | 2021-11-25 → 2021-12-20 | ~10 commits, one-line README |
| greystorm101/NoitaEyeCipherTools | 2022-12-21 → 2022-12-24 | 7 commits, README (stub) |
| FortunesFavored/NoitaEyePy | 2023-09-12 → 2023-09-17 | 5 commits, nested README |
| ComfyFish/eyetests | 2023-11-06 → 2023-12-06 | 11 commits, README whole |
| Azertinv/cipher_bruteforcer, /cipher_fuzzer | 2022-10-24 → 2022-11-27 | commits, README (fuzzer), earlier Python prototype |
| lastCoyotes/eyeGlyphs | 2022-12-12 → 2022-12-15 | 7 commits, empty README |
| otbshs/Maples-…-trigram-Inverter | 2022-12-15 | **empty repository**, dead route |
| ChrisMzz/noita-math-models | 2023-01-19 → 2023-05-03 | PDF document only |
| ThePhoenix78/Noita_Eyes_Tool | 2024-12-08 → 2024-12-10 | 22 commits, all “Add files via upload” |
| tomster12/web-analysis | 2024-04-18 → 2026-01-23 | commits with defaults, three-line README ×3 revisions |
| Others (S2219-35) | 2021-06 → 2026 | metadata/commit subjects only, no prose read |

## Dated change table (stage 2)

Only changes with a quotation or an explicit source line.

| Date (UTC) | Tool / body | Change | Evidence |
| --- | --- | --- | --- |
| 2021-04-22 | Luucid/noitaEyes | trigram values in **base 10 and base 5** both generated | “added: tragramGenerator both base10 and base5.” (S2219-25) |
| 2021-07-05 | SirCapybar `Statics.cs` | ASCII conversion helper with a **caller-supplied offset**, default 0, clamped at 32 | `public static char[] ToChars(this int[] base10, int offset = 0)`; present in the file's first revision; repository public 2021-07-17 (S2219-24) |
| 2021-07-14 (public 07-17) | SirCapybar `TrigramProvider` | **four read families**: standard, reversed, vertical left-to-right, vertical right-to-left, each vertical one with two parity flags | “Reworked trigram reading by adding TrigramProvider - trigrams can now be read vertically, horizontally, however we want.”; `GetVerticalLeftToRight(bool readOddDown, bool readEvenDown)` (S2219-24) |
| 2021-10-13 | ngraham20 | trigrams built by **weaving two rows** | “need to redo trigrams to 'weave' two lines together in trigram pattern”, then “trigrams build from lines now” (S2219-23) |
| 2021-10-15 16:49 | ngraham20 | same message displayed as **plain, ASCII+32, runic (83 glyphs), alchemic (83 glyphs)**; a decimal block joins by 2021-10-18 | README at `e40b00bf` shows “Trigrams (plain)/(ascii)/(runic)/(alchemic)”; `50 → R`, `5 → %` ⇒ +32; absent from the 2021-10-13 README (S2219-23) |
| 2021-10-28 | ngraham20 | doubles added to the chi-squared view | “added doubles to chi squared” (S2219-23) |
| 2022-12-12 | lastCoyotes/eyeGlyphs | PAM-5 trellis/sublattice material, three days after the PAM-5 video | “WIP Text file explaining 3D-PAM5 sublattices for trellis code generation” (S2219-31) |
| 2022-12-22 | greystorm101 | trigram grouping stage added to a statistics tool | “Trigram analysis beging” (S2219-29) |
| 2022-12-30 | wiki.gg | value range stated as **1–83 out of 1–125** | “a total possible range from 1-125 … an unbroken range of base10 characters from 1-83” (S2219-20, rev 30258) |
| 2023-01-05 00:40 | wiki.gg | **ascii+32** adopted as the legibility rendering | “For sake of legibility all nine messages can be converted into ascii+32 as shown in the Alignments and Gap Patterns image.” (rev 30630) |
| 2023-01-05 19:00 | wiki.gg | range **corrected to 0–82 out of 0–124** | “from 0-124 … an unbroken range of base10 characters from 0-82” (rev 30634) |
| 2023-01-25 22:58 | wiki.gg | one edit adds “**standard** reading orders” and credits Toboter's script with “~86,000 reading order possibilities”; both survive to 2026-10-09 | quote in S2219-20, rev 32284; F2219-35 |
| 2023-01-15 19:58 | ScottehMax renderer | **eye reordering** option added | “Add eye reordering”; “Add adjustment of spacing, and pi-aligned rotation” 19:45 (S2219-26) |
| 2023-05-02 17:05 | ToboterXP/EyeGlyphs | public upload containing a **trigram-order brute force** | repo created 17:05:21; wiki links `archive/eyeGlyphs-trigram order bruteforce.py` at 17:27:02 (S2219-19, S2219-20) |
| 2023-05-20 19:52 | Fandom wiki (refresh) | publishes the **hex → base-7 → minus-one** engine rule with a worked pair, direction numbering 0=neutral…4=left and 5=end of line | “The eye messages are written originally in Hexadecimal, and through an algorithm converted into values from 0-5 … base7List = [3, 1, 2, 1, …] … each value in the list is subtracted by 1” (S2219-21); no wiki.gg revision ever contains the word “hex” (0 of 60) |
| 2023-05-02 (script logic) | Toboter script | enumerates **6 × 6 × 120 = 4,320** maps (even order, odd order, digit relabelling) and prints those giving ≤83 distinct values | `for t1o in permutations(range(3)): for t2o … for eyeMap in permutations(range(5))` (S2219-19) |
| 2023-06-01 17:36 | Silmat-Auki | first trigram conversion in the desktop app | “Basic Trigram Implementation … the calculation behind it has been completed” (S2219-3) |
| 2023-06-02 16:28 | Silmat-Auki wiki | “Basic Trigrams – WIP” and “Data Import – NYI” appear; the 2022-12-17 page listed only “Visual – WIP” | wiki Home revisions (S2219-5) |
| 2023-06-15 13:59 | Silmat-Auki 0.3 | **different reading orders for trigrams** announced in a release | “Allows different reading orders for Trigrams” (S2219-1) |
| 2023-06-15 16:17 | Silmat-Auki | **ASCII conversion**; six modes `abc…cba`, default `acb`, fixed +32 | release 0.3.1 “raw messages, raw trigram values, trigram values, ascii based on trigram values”; `selectedMode = TrigramReadMode.acb`; `(char)(Integer.parseInt(value) + 32)` (S2219-1, S2219-6) |
| 2023-06-22 12:05 | Silmat-Auki | isomorph view added | “Implemented Isomorph View and Improved UI” (S2219-3) |
| 2023-09-12/16 | FortunesFavored NoitaEyePy | **hex → base 7 → base 5** chain, window-order default `[0,1,2]`, then ASCII+32 generation | `Base7FromHex`, `Base5FromBase7`, `getEyeGroups(..., readingOrder1: list = [0,1,2])`, `hexString[::direction]`; commit “build out ascii+32 generation” 2023-09-16 (S2219-28) |
| 2023-11-06 / 12-06 | ComfyFish | a **rival order declared to give 0–84** and a traversal variant | “This produces base-10 values between 0 and 84 with no gaps, and occasional double letters”; “all right-side up triangles are read first, then the upside down ones starting from the end” (S2219-30) |
| 2024-01-13 03:08 | wiki.gg | second code link ever: Lymm's script via GitLab (repo created 02:41:36 that day) | wikitext link scan (S2219-20, S2219-17) |
| 2024-01-18 14:58 | wiki.gg | third and last code link: Chillie's web port (repo created 10:57:39 that day) | same scan (S2219-21 shows the Fandom copy carries none) |
| 2024-01-30 03:04 | Silmat-Auki-Online | **per-pane read-mode switching**, default `acb`, six modes | “Implemented Switching of Trigram Read Ordering … it'll use the default readmode”; `selected_mode=TrigramReadMode.ACB` (S2219-7, S2219-8) |
| 2024-02-17 23:35 | Silmat-Auki-Online | landing page states the **+32 offset** and ties it to the documents | “Do note that the ASCII output has been shifted by 32, as was done in the community documents as well.” (added at `cfc49522`, absent on 01-29) (S2219-9) |
| 2024-02-19 08:11 / 10:43 | Silmat-Auki-Online | **BASE64** output, then **ASCII+33 with a switch to 32** | “Quick Implementation of BASE64 output support”; “now has access to 33 and the ability to switch to 32” (S2219-7, S2219-8) |
| 2024-02-19 | ThomasElvangMoeller | ASCII+32 **and** a Braille rendering of the same values, with several trigram mappings | `Convert.ToChar(e + 32)`, `brailleMap … + 0x2800`, `GetTrigramMappings()` (S2219-34) |
| 2024-03-03 | defektu EyeDiffs | compares **raw direction digits**; default pair East 1 vs West 1; “All” mode | `let comp1 = "East 1"; let comp2 = "West 1"`, `compareAll`, `comparison(a,b); comparison(b,a);` (S2219-15) |
| 2024-04-18/19 | tomster12/web-analysis | first dated **gap display**: a spacing toggle, on by default | `this.hasGaps = true;` and the `use-gaps` class in `ea76963e` (S2219-40) |
| 2024-04-27 | SaltyOutcome sums | precomputed **sum alignments** with window/step/sum filters | page headings and controls (S2219-14) |
| 2024-05-18 | EyeFrequencyGroups | consumes **decimal 0–82** arrays | `const eyes = [[50,66,5,48,…]]`, maximum value 82 (S2219-13) |
| 2024-08-22 12:07 | Eye_Gap_D-D | difference default **1**, range 1–99 | `id="difference-input" value="1" min="1" max="99"` at first upload (S2219-11) |
| 2024-08-22/23 | Eye_Gap_D-D | gap classes grow 7 → 8–10 → 11–13 → custom; range later tightened to 1–82 | “Added gap distances of 7.”, “Added Gaps of 8, 9 and 10”, “Added gaps of 11 to 13”, “Added Custom gap.”; HEAD `max="82"` (S2219-11) |
| 2024-09-29/30 | tomster12/web-analysis | two UI defaults flipped | `toggleSpacingButton` false→true; `footerButton` true→false (S2219-32) |
| 2024-04-18 | Emerald Tablet index | “Eye Analysis Webtool” entered by tomster12, the same day his repository appears | index row (S2219-41) |
| 2024-11-08 | Emerald Tablet index | “Lumikki tool for eyes … convert eyes into an ASCII+32 data set” entered a month before the repository | index row (S2219-41) |
| 2024-12-08 | ThePhoenix78/Noita_Eyes_Tool | Lumikki tool uploaded, no prose | 22 commits, all “Add files via upload” (S2219-35) |
| 2025-11-05/09 | Lymm37 wiki | the canonical order statement published (outside the window) | two revisions (S2219-22) |

**Repositories with no readable prose at all.** Janoxigen, Toboter, defektu (both), RoKrama, ThomasElvangMoeller, dshebib, SamuelWhittle, all three SaltyOutcome repositories, lastCoyotes, ThePhoenix78, otbshs (empty): no README, no release, no issue thread — commit subjects only, and several of those are “Update index.html” or “Add files via upload”.

## Practice table (stage 3)

Each tool change against a dated community statement; “could not have produced” means no dated tool at that date had the option.

| Dated statement | First dated tool that supports it | Verdict |
| --- | --- | --- |
| 2021-02-07 trigram reading derived in a Reddit comment (S2215-6, F2215 phase 1) | none until 2021-04-22 (base 5/10 generation) | **unsupported at the date** — the derivation was by hand or in a sheet |
| 2021-03-25 Xkeeper document uses base-10 trigrams and calls ASCII+32 strings “more or less meaningless” (F2205-4) | ASCII+32 display 2021-10-15 (ngraham20) | **unsupported at the date** — documents only |
| 2021-09-17 Lymm alignments document: “Messages are written out in ASCII+32 for compactness” (F2205-25) | 2021-10-15 | **unsupported at the date** by 28 days; supported from mid-October 2021 |
| 2022-12-30 wiki: 36 orders, one gives an unbroken **1–83** | Toboter's script public 2023-05-02; its own enumeration is 4,320 maps | **unknown** — private circulation is possible, the public copy does not match the count |
| 2023-01-05 wiki adopts ascii+32 for legibility | 2023-06-15 Silmat-Auki 0.3.1 | **unsupported at the date**; documents only |
| 2023-01-25 wiki credits “~86,000” reading orders to Toboter | that script enumerates 4,320 | **mismatch**, recorded not resolved |
| 2023-01-05 19:00 wiki values 0–82 | 2021-04-22 base-10 generation already allowed it | **supported** (tool earlier than the wiki) |
| any 2023–2024 reading claiming an ASCII+32 view after 2023-06-15 | Silmat-Auki desktop / NoitaEyePy | **supported** |
| 2024-02-17 “shifted by 32 … as was done in the community documents” | the same day's code | **supported** and self-dating |
| 2023-05-20 Fandom engine-value statement (hex → base 7) | NoitaEyePy code 2023-09-16; no earlier code found | **unsupported at the date** — document only, and the other wiki never says “hex” |
| any pre-2026 claim of a zero-difference gap class | tool minimum 1 until the 2026 fork; forum request 2026-01-08 | **unsupported** (mismatch, S2219-12) |
| 2026-01-08 request for a gap-pattern view (S2219-37) | gap display 2024-04-18, difference classes 2024-08-22 | **supported** — the tool existed, the requested mode did not |
| any citation of “~86,000 reading orders” | index description 2023-05-02; the public script enumerates 4,320 | **mismatch** — cite the number only with that caveat |
| any 2023–2024 tool screenshot offered as evidence about “no doubles” | no reader in this inventory computes it (`double` appears in none of the desktop, web-helper, EyeDiffs or scanner sources); the only dated double counts are ngraham20's chi-squared term (2021-10-28) and ComfyFish's observation (2023-11-06) | **partially supported** — check the tool before citing its figure |
| any 2024 claim of an ASCII+33 view | 2024-02-19 only | **unsupported before 19 February 2024** |
| any 2024 gap-class claim using a zero difference | tool minimum 1 until the 2026 fork | **unsupported** by the 2024 tool (mismatch with the 2026 request in S2219-12) |
| any 2024 claim of “value differences” illustrated with EyeDiffs | EyeDiffs compares raw 0–4 digits | **unsupported** — different stage, do not read those images as 0–82 differences |
| Lymm's 2025 canonical-order statement (S2205-17) | n/a in window | **unknown** for 2021–2024 practice |

## Information

| ID | Information, quotation and date read |
| --- | --- |
| F2219-1 | Release 0.3 announced only “Allows different reading orders for Trigrams”; release 0.3.1, 2h26m58s later the same day, added “conversion of data between, raw messages, raw trigram values, trigram values, ascii based on trigram values” and “Implemented Ascii Character Transformations, based on the trigram values calculated.” [S2219-1, 2023-06-15] |
| F2219-2 | On 2022-12-19 the desktop author's own issue #3 still listed “Allow Arbitrary trigrams to be defined (needs more research)”, so the tool's first month had no trigram mode at all. [S2219-2] |
| F2219-3 | The desktop's opening state is a raw-message view with `dataAform = dataBform = DataForm.rawMsg` and `selectedMode = TrigramReadMode.acb`; ASCII is a selectable view, not the default, and only +32 exists (the inverse subtracts 32). [S2219-6, current at 2023-12-27] |
| F2219-4 | The desktop's own trigram builder interleaves two rows, chunks three digits, and reverses every second trigram before the read mode is applied: `i % 2 == 0 ? trigrams[i] : reverseString(trigrams[i])`. [S2219-6, `EyeData.calculateTrigramsFromRaw`] |
| F2219-5 | Six intra-trigram permutations are the whole read-order menu in both Muddykat builds (`abc, acb, bac, bca, cab, cba`), and `acb` is the default in each. [S2219-6, S2219-8] |
| F2219-6 | The web port's read modes are per-pane: “This is also designed to allow different read modes to be viewed at the same time without causing 'bleedover' … (if it fails to find the latest, it'll use the default readmode)”. [S2219-7, 2024-01-30] |
| F2219-7 | The offset sentence on the web landing page dates to the 2024-02-17 redesign, not to the 2024-01-29 first version, and it cites the community documents as the reason for +32. [S2219-9] |
| F2219-8 | The Silmat-Auki wiki Home has not been edited since 2023-06-02T16:36:47Z; its 2022-12-17 first revision lists only “Visual – WIP”, and “Basic Trigrams – WIP” plus “Data Import – NYI” appear on 2023-06-02, the day after the desktop's first trigram commit. [S2219-5, S2219-3] |
| F2219-9 | SirCapybar's converter takes the offset from the caller (`ToChars(int[] base10, int offset = 0)`), clamps below 32 and does not verify above; the README never mentions ASCII, so its use of +32 is unverified. [S2219-24, 2021-07-05 file, public 2021-07-17] |
| F2219-10 | SirCapybar's four provider families are the earliest dated multi-order reader found: `GetStandard()` (“Until messing around with weird trigram reading orders, you would usually use this”), `GetReversed()` (reverses the trigram *sequence*), `GetVerticalLeftToRight(bool readOddDown, bool readEvenDown)` and `GetVerticalRightToLeft(...)` — i.e. sequence and column direction, not intra-trigram permutation — with `TRIGRAMS_PER_LINE = 26`, values mod 125, and a bundled `data.csv` whose first two columns are skipped. [S2219-24, authored 2021-07-14, public 2021-07-17] |
| F2219-11 | ngraham20's README on 2021-10-15T16:49 already shows “Trigrams (plain)”, “(ascii)”, “(runic)” and “(alchemic)” blocks, and a “(decimal)” block joins by 2021-10-18; the 2021-10-13 README shows none of them, and the 2021-10-13 commit implements the “weave” of two rows. [S2219-23] |
| F2219-12 | Toboter's public order search permutes the even-triangle order, the odd-triangle order and a relabelling of the five directions (6 × 6 × 120 = 4,320 maps) and prints those yielding ≤83 distinct values; it applies no language or statistical test and has a `RANDOM_TRIS` switch for synthetic 103-trigram messages. [S2219-19] |
| F2219-13 | The wiki names Toboter from 2023-01-05 (in “Pyry's Conditions” and the isomorph section) and credits his script with “~86,000 reading order possibilities” on 2023-01-25, nearly four months before the only dated public copy of that script (2023-05-02); the number does not match the published loop counts (4,320). [S2219-20, S2219-19] |
| F2219-14 | Across all 60 revisions of the wiki.gg page the URL hosts written in the wikitext are exactly discord.com and docs.google.com from 2021-04-04, github.com from 2023-05-02T17:27:02Z, gitlab.com from 2024-01-13T03:08:54Z and chillie-ilya.github.io from 2024-01-18T14:58:21Z; no other tool host ever appears (the video is embedded through a template, not a URL). [S2219-20] |
| F2219-15 | The three wiki link dates follow the corresponding repository by 21m41s (Toboter: repo 17:05:21Z, link 17:27:02Z), 27m18s (Lymm’s script: GitLab project 02:41:36Z, link 03:08:54Z) and 4h00m42s (Chillie: repo 10:57:39Z, link 14:58:21Z) — the wiki was following same-day announcements, not curating. [S2219-20, S2219-17, S2219-18] |
| F2219-16 | The Fandom page's first revision (2021-04-04, 1,149 bytes, the same day as the wiki.gg page's) is a stub that routes readers to the Discord “eye room” and to xkeeper's document and gives example coordinates; it states no representation, and the copy's current wikitext contains only discord.com and docs.google.com hosts, so it has never carried a code link. [S2219-21] |
| F2219-17 | NoitaEyePy implements the native chain literally: swap the hex pair, parse hex, emit base-7 digits, drop zeros, subtract 1 for eye values with 5 as newline, and take each trigram as `[row_i[t], row_i[t+1], row_{i+1}[t]]` with a configurable order defaulting to `[0,1,2]`. [S2219-28, 2023-09-12…17] |
| F2219-18 | ComfyFish's “horizontal trigrams” are declared to give “base-10 values between 0 and 84 with no gaps, and occasional double letters”, i.e. a rival grouping with 85 values, dated 2023-11-06; the test starts from the same engine-derived direction sequence as the Fandom rule (EAST 1 begins 2,0,1,0,1,3,2,2,3,3,0,4,…) and regroups it, and a 2023-12-06 companion keeps “the accepted trigram values but all right-side up triangles are read first, then the upside down ones starting from the end”. [S2219-30, S2219-21] |
| F2219-19 | The gap tool's difference control has had default 1 and minimum 1 since its first upload; only the maximum moved (99 → 82) and the class list grew (7, then 8–10, then 11–13, then custom). [S2219-11] |
| F2219-20 | EyeDiffs ships raw 0–4 direction strings identical to the desktop tool's embedded rows (both begin `201013223304041130232114313033004024000`) and compares two messages cell by cell at the same row and column — green equal, red different, yellow when one message has no cell there (`data1[i][j] != data2[i][j]`) — in both directions, with default East 1 / West 1 and an “All” mode against the other eight. It computes no value difference and no gap. [S2219-15, S2219-6] |
| F2219-21 | The frequency-group page pools counts from decimal arrays whose maximum is 82, so that 2024 tool consumes the post-orthodox 0–82 stage rather than ASCII. [S2219-13] |
| F2219-22 | Lymm's own script is a seed→coordinate finder: `calculate_eye_message_positions(seed, current_pw, …, ngplus=False)` with an LCM-based world-chunk conversion; it reads no glyphs. [S2219-17] |
| F2219-23 | The scanner's `SETTINGS.py` documents its defaults in comments: `MINIMUM_PATTERN_SIZE=2` (“minimum amount of Gaps that a pattern consists of”), `ALIGN_ISOMORPHS=True`, `MINIMUM_GROUPSIZE=2`, `REMOVE_SPACEBARS=False`, and its selected raw input is a printable ASCII+32 file. [S2219-10, current at 2024-10-05] |
| F2219-24 | The earliest dated code ASCII conversion found in this inventory is 2021-07-05 and the earliest dated ASCII *display* is 2021-10-15; the first fixed +32 default is 2023-06-15, and the first switchable 32/33/BASE64 set is 2024-02-19. [S2219-24, S2219-23, S2219-6, S2219-7] |
| F2219-25 | No dated tool in the window reads the panels in a configurable *panel* order: the nine messages are embedded in fixed East 1, West 1 … East 5 order in every tool whose source was read, and “read order” means either sequence/column direction (2021) or the six intra-trigram permutations (2023–2024), never the order of panels. [S2219-6, S2219-15, S2219-11, S2219-19, S2219-24] |
| F2219-26 | The only dated repository with releases is Silmat-Auki (two, both 2023-06-15); the only issue threads are its four (comment-less) and the 2026 gap request, which asks for difference 0 and has no reply. [S2219-1, S2219-2, S2219-12] |
| F2219-27 | otbshs/Maples-Noita-Eye-Glyph-trigram-Inverter was created 2022-12-15 and is empty; the repository search returns it as a “trigram inverter” route that does not exist. [S2219-35, S2219-36] |
| F2219-28 | Lymm's Reading Orders wiki page has exactly two revisions, 2025-11-05 and 2025-11-09; the canonical-order statement therefore has no in-window publication date. [S2219-22] |
| F2219-29 | The Fandom refresh of 2023-05-20 publishes the engine rule with worked constants: pair `'a': '5634505c'`, `'b': 'acf68674'`, concatenated as `'b'+'a'`, divided repeatedly by 7, zero dropped, each value minus 1, giving `EyePositionNumeric = [2, 0, 1, 0, 1, 3, 2, 2, 3, 3, 0, 4, 0, 4, 1, 1, 3, 0, 2, 3, 2, 1]` — the same sequence NoitaEyePy later computes and ComfyFish prints. [S2219-21, S2219-28] |
| F2219-30 | The same Fandom page numbers the directions “0-nuetral, 1-up, 2-right, 3-down, and 4-left” with “5 represents end of line”, and its Cypher section is four bullets (83 trigrams, isomorphisms, Vigenère, frequency) with no references and an invitation to ask the community. [S2219-21] |
| F2219-31 | The two wikis share one lineage — both list a first revision at 2021-04-04T20:47:37Z with the same text (1,151 and 1,149 bytes; only trailing whitespace differs) — and fork after the migration: the word “hex” occurs in none of the 60 wiki.gg revisions, while the Fandom branch has carried the engine hex/base-7 section since its 2023-05-20 refresh. A 2023–2024 citation that says only “the wiki” therefore names one of two different representations. [S2219-20, S2219-21] |
| F2219-32 | ngraham20's pull requests date the 2021 workbench: “Feat message trigrams” 2021-10-13, Python rewrite 10-15, “Feat wheels” 10-16, “Feat alberti cipher” 10-19, frequency analysis and custom wheel 10-20, statistics 10-22, genetic algorithms 10-22, GA/testing 10-29…11-03. [S2219-39] |
| F2219-33 | The first dated gap *display* is tomster's spacing toggle, on by default, 2024-04-18/19; the first gap *difference class* tool is SaltyOutcome's, 2024-08-22. [S2219-40, S2219-11] |
| F2219-34 | The pinned archive starts 2025-01-01, so it cannot date in-window tool use; its first mentions are the isomorph viewer 2025-01-07, the binoculars web page 2025-03-11, the Eye Inspector link 2026-01-24 (one day after its repository) and the gap-page request 2026-01-08. Neither archive thread contains “pattern scanner” and the cryptography thread contains no “silmat”. [S2219-37, S2219-38] |
| F2219-35 | The wiki's present wording — “Out of the 36 possible **standard** reading orders, only one order produces an unbroken range of base 10 values, from 0-82”, together with the sentence crediting Toboter's script with “~86,000 reading order possibilities” — entered in a single edit on 2023-01-25T22:58:26Z (rev 32284) and is still present in the last revision read, 2026-10-09. [S2219-20, current text also F2205-22] |
| F2219-36 | The desktop's isomorph module (commit 2023-06-22, an update 2023-06-29) exposes no window size, minimum-occurrence or threshold parameter: `IsomorphView.java` renders each message's chosen data form as a grid row by message ordinal, so a 2023 “isomorph” view cannot be a 50/5 or any-parameter catalogue. [S2219-6, S2219-3] |
| F2219-37 | The Fandom page's own “Community Resources” section (2023-05-20) routes readers to exactly two documents — Toboter's “Progress” and the Emerald Tablet sheet — and to the community chat; no repository is named anywhere on the page. [S2219-21] |
| F2219-38 | Luucid's April 2021 code is the earliest dated source found that fixes both the weave and the value formula: even triangles take `[above[c-1], above[c], below[c-1]]`, odd triangles take `[below[c+1], below[c], above[c+1]]` with `c += 3`, and the value is `v0*25 + v1*5 + v2`, i.e. base 5 to base 10 over 0–124, exposed as `genTri(msg, base='b5'/'b10')`. [S2219-25, `eyeArrays.py` at HEAD; the repository's last commit is 2021-04-23] |
| F2219-39 | A Puzzling Stack Exchange question of 2023-02-27 states that the community document “Noita Eye Data contains the eye glyphs in numerical form at every stage between raw eyeballs and trigrams”, that the trigram interpretation “has so far proven correct”, and that the nine messages hold 3,108 eyeballs — a dated statement of the accepted multi-stage representation made before any of the 2023–2024 readers existed. [S2211-10, body re-read this step] |
| F2219-40 | The wiki.gg page never names a software tool in prose: its first “tool” and “spreadsheet” words arrive on 2023-01-05 and mean a method (“Identifying isomorphs is an important tool”) and a document, the only “script” word is inside the 2021 FuryForged description, and the page’s entire code-pointing set is the three URLs of F2219-14. [S2219-20] |
| F2219-41 | The 2023-01-05 revision defines isomorphs only qualitatively (“when the same or similar word of phrase occurs at different positions”) with no window, occurrence count or minimum-length parameter, and adds “Pyry's Conditions” for theories that “deviate from trigrams read in the orthodox manner” — the wiki never publishes a parameterised isomorph definition in any of the 60 revisions. [S2219-20, rev 30630 onwards] |
| F2219-42 | The 2023-01-05 revision also publishes Pyry and Toboter's eight conditions for any non-orthodox theory: random letter distribution, “the unbroken set of 1-83 letters”, alignments/shared sections, gap patterns/isomorphs, shared sections after the varying first character, isomorphs with slightly differing composition, the first-trigram/ second-trigram asymmetry, and “the complete absence of double trigrams” — the same list still stands in the 2026-10-09 revision. [S2219-20] |
| F2219-43 | The wiki's first technical content is dated 2022-12-30, not January 2023: rev 30258 (3,461 bytes) adds a “Message Structure” section with the five orientations, the trigram reading and the “36 possible reading orders” sentence, two days before the expansion that step 2215 dated to the week of 5–16 January. [S2219-20; extension of F2215] |
| F2219-44 | The Fandom refresh of 2023-05-20 reuses the wiki.gg page's 2022-04-01 wording — “with one exception that has no western counterpart”, “do not generate if mods have been enabled at any point during the run” — under headings Location / Example coordinates / Images, and then adds Pair Generation, Engine Value Generation, Theories, Cypher, Symbology, 3D Projection and Community Resources; the wiki.gg page had abandoned that shape on 2022-12-30. [S2219-20, S2219-21] |
| F2219-45 | The community index has a dedicated section “Eye Messages - Code, Data Sets, Tools” with 13 dated rows: “Lumikki tool for eyes” — “A tool where you can edit variables and convert eyes into an ASCII+32 data set”, Phnx, 11/8/2024; “Eye Analysis Webtool”, tomster12, 4/18/2024 (same day as that repository); “Lymm's Eye Message Finder Script”, Lymm, 1/12/2024 (one day before the GitLab repository); “Lymm's Binoculars web tool”, Chillie, 1/18/2024; three Toboter rows, 05/02/2023; “Noita Decrypting Tools”, defektu, 12/1/2022; the two datamined-function pastes, 12/11/2022; “Raw Eye Messages Data”, 2/6/2021; “Kopie von Eye Values”, 11/9/2021; “Noita Eye Data Experimenter”, 7/10/2021. [S2219-41] |
| F2219-46 | The “~86,000 reading orders” figure has a dated origin: the same index describes the “Reading Order Bruteforce Script” as “The script Toboter used to test ~86000 unique reading orders for significance”, entered 05/02/2023, the day the repository appeared, while that script's published loops enumerate 4,320 maps. [S2219-41, S2219-19, S2219-20] |
| F2219-47 | The index's tool section does not list Silmat-Auki or its web port, LymmPatternScanner, defektu's EyeDiffs, any of SaltyOutcome's three pages, or the Eye Inspector, so the community's own census of tools is partial and cannot be used to date those tools' adoption. [S2219-41] |
| F2219-48 | The April 2024 sums page is a precomputed table, not a reader: each row carries a target `sum`, the message label and the window’s values with the contributing cells highlighted (`sum: 71`, `E4: 27 66 5 49 …`), and the page only sorts or filters by window size, step size and sum. It therefore reports alignments over the decimal 0–82 stage and fixes no order of its own. [S2219-14] |
| F2219-49 | The 2022 fuzzer dates a different design habit: it generates random compositions of known ciphers, encrypts a sample plaintext and scores the ciphertext against the eye glyphs’ measured properties — “the eye glyphs exhibit a uniform letter distribution (ignoring shared sections)” — with an “arbitrary size CT_ALPHABET”, a `CtAutoKeyer`/`PtAutoKeyer`, an `ioc_hillclimber`, and a solved “challenge from codewarrior”; the Python prototype dates from 2022-10-24 and the Rust rewrite from 2022-11-21. [S2219-42] |
| F2219-50 | The web port exposes four routes from 2024-01-29 — landing, `/basic_analysis`, `/trigram_analysis`, `/isochain_analysis` — but the isochain page is a placeholder: its module `isochain_message_analysis.py` is zero bytes and its 245-byte template is headed “Basic Message Analysis Page”. The port therefore had two working analysis pages, not three. [S2219-7, repository contents at `3355daad`] |
| F2219-51 | The scanner works on gap structure, not on values: its unit is `LymmPair(index, gapsize)` inside a `multiLymmPattern`, it searches `find_all_LymmPattern_nGroups(desired_groupsize, …)` and gained the `crossBreeding` variant on 2024-10-05. It converts nothing — the ASCII+32 form is only the paste format, so a scan result says nothing about which trigram values produced the text. [S2219-10, `Pattern_scanner.py`] |
| F2219-52 | The gap tool reads nine comma-separated decimal strings `E1 … E5` whose maximum is 82, so its “difference” is a difference of accepted values, not of raw digits (unlike EyeDiffs). Its default state is unusually wide: fourteen separation classes — `adjacent`, `separated` (1 gap) through `separated-13`, and `separated-custom` — all enabled, all nine messages enabled, `differenceAmount = 1`, `customGapAmount = 14`. [S2219-11, `index.html` at `b3556c56`] |
| F2219-53 | Janoxigen's runner documents the tool's own display dimensions: `useFewerGapColorings` “will remove all GapColors for Gaps >11” and `onlyMarkThisGapSize` marks one gap size alone — so its “gap size” is the distance between repeated symbols, a structural dimension with no value arithmetic at all. [S2219-10, `RUNNER.py`] |
| F2219-54 | The web port's raw stage is the 0–5 vocabulary: `EyeData` splits the input on the literal character `5` into rows, alternates one character from each of two rows to weave them, chunks the result in threes, reverses every second trigram, and only then applies the read mode; `get_trigram_value` parses the permuted digits as base 5. [S2219-8] |
| F2219-55 | The desktop's ASCII view is `value + 32` on the 0–124 base-5 value, so only values ≤ 82 give the printable 32–114 range the community convention assumes; a mode whose values exceed 82 necessarily produces control or extended characters, which is a property of the arithmetic, not of the cipher. [S2219-6, `convertDecimalToAscii`] |
| F2219-56 | The wiki's “Current Progress” section, unchanged through 2024-12-15, lists the Progress document, the Emerald Tablet index, the Discord server and the “#silmä-introduction” channel — no code tool — and says progress on the cipher “has been documented here”, i.e. in the documents. [S2219-20, rev 70360] |
| F2219-57 | ngraham20's 2021 tool is the earliest dated 83-letter substitution framing in code: it prints the trigram values as 83 distinct runes, names “Cipher Order: substitution”, and lists an 83-rune “Wheel” that later commits make selectable and customisable. [S2219-23, README and PR list] |
| F2219-58 | The online module's module-level defaults are `selected_mode = TrigramReadMode.ACB`, `selected_output = TrigramOutput.ASCII32` and `selected_message = EAST_1`, and it ships a tenth pseudo-message “EAST 1 + WEST 1 Modulo 5, Keeping East1 Line Breaks” — a mod-5 combination of two panels, dated with the first commit (2024-01-29). [S2219-7, `modules/basic_message_analysis.py`] |
| F2219-59 | The need for a zero difference is documented on 2026-01-08: Flintroy asks for a page “that works like the salty outcome eye gap difference analysis page, but would let me just see gap patterns (if setting difference amount to 0 would work)”, is pointed to tomster12's `isomorph-viewer`, and then asks how to see “simple one character repeats” with min values 1 — the 2024 gap tool could not express adjacent equality, and the replacement is an isomorph viewer with its own thresholds. [S2219-37] |
| F2219-60 | On 2025-01-07 a participant illustrated a misleading-isomorph argument with “a screenshot from tomster12's isomorph viewer” and tomster12 replied that “the eyes best isomorph scored 38”, so a scored isomorph viewer was in public use fifteen months before its repository (2026-01-23) — the 2025 record dates a tool the repository cannot. [S2219-37, S2219-35] |

## Ideas

| ID | Idea and what would test it |
| --- | --- |
| I2219-1 | **The documents led, the tools followed.** ASCII+32 appears in a document (2021-03) and a display (2021-10) before any default (2023-06), and a 2024 author says so explicitly. Prediction: any 2021–early-2023 screenshot of legible ASCII Eye text was produced by hand, a sheet or a private script. Test: collect dated 2021–2023 ASCII images and check their glyph spacing and line breaks against the sheet's page layout rather than a tool's. |
| I2219-2 | **Order claims can be typed by which order menu existed.** Three menus existed in sequence — four provider families (2021-07), six intra-trigram permutations (2023-06), per-pane six modes (2024-01) — plus the fixed interleave-and-reverse pre-step. Test: take any unattributed claimed read order in the 2021–2022 record and check whether it is expressible in the dated menu of its year. |
| I2219-3 | **The 0–82 range is a property of the order, not of the ciphertext.** A rival order is reported to give 0–84 with doubles (2023-11). Prediction: catalogues reporting 85 distinct values were built on a non-orthodox order. Test: count distinct values in each published catalogue and list which order each implies. |
| I2219-4 | **A gap image cannot show a zero-difference class before 2026.** The 2024 tool's minimum difference was 1. Test: any 2024–2025 gap figure claimed to illustrate adjacent equal values should be re-derived, not cited. |
| I2219-5 | **“The wiki” names two different representations.** From 2023-05-20 the Fandom copy publishes engine-side hex/base-7 values and the wiki.gg page publishes reading-side base-5/0–82 with ascii+32; a later citation that says only “the wiki” is ambiguous. Test: for each 2023–2024 quotation that uses “the wiki”, check whether it speaks of engine values (0–5, 5 = end of line) or reading values (0–82, ascii+32) and assign the carrier accordingly. |

## Found, not read

- Release bodies of any other repository: none exist (S2219-36 confirmed zero releases outside Silmat-Auki).
- `ChrisMzz/noita-math-models` PDF (2023-01-19, 414 kB) — a document, not a tool; left closed.
- The Lumikki tool's Python and graphics files beyond S2159-7's read; its 22 commits carry no prose.
- `ThePhoenix78` repository assets, `SaltyOutcome/Eye-Sum-Alignments` 1.99 MB embedded array body beyond its headings, and the Eye_Gap_D-D arrays beyond the control block.
- `ngraham20`'s 16 pull-request threads (2012-10…) — subjects only; the PR discussions were not opened.
- The remaining 2021–2022 workbook and archive prose in lane 3's continuation list (search-scope appendices behind step 2200, interior-alignment windows behind 2162/2195, early replay gaps from 2202) — deferred; the continuation actually taken was the archive scan for tool names (S2219-37/38), because that is the only public body that dates a tool's *use*.
- Tencent and 5ch: not retried, still blocked without a login.

## Already covered (pointer only)

- The release and issue prose for Muddykat, Janoxigen and SaltyOutcome sampled earlier: S2183-1…S2183-4; this step adds the second release body, the four issue bodies, the README and wiki revisions, and the code defaults.
- Workbook and guide statements about representation and defaults: S2205-1…S2205-35 (F2205-2/4/13–15/22/25 are used above as dated statements, not re-read).
- The wiki revision chain, the 2021–2024 community phases and the tool inventory: S2215-21/23 and F2215, S2159-1…S2159-83, S2211-50/51.

## Clock

| Mark | UTC | Note |
| --- | --- | --- |
| start | 16:09:20 | clean clone at `6803aa71f` |
| inventory closed | 16:19 | 28 repository rows, then 22 more from the repository search |
| release/issue/README pass closed | 16:21 | quotes above |
| note written | 17:01 | 52 minutes of reading; no execution of any tool |
