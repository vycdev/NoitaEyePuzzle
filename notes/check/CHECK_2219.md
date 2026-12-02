# Check of GATHER_2219 (Codex checker, GPT-6, 2026-12-02T13:17:19Z–2026-12-02T13:35:00Z UTC)

## Summary

The pinned sources generally support the tool descriptions. Several claims of first use and universal tool behavior go beyond those sources.

Wiki.gg adopted ASCII+32 at 00:40:59 UTC and corrected the range to 0–82 at 19:00:30 UTC on January 5, 2023, a gap of 18h19m31s.

The January 25 wiki edit already attributed about 86,000 reading orders to Toboter. His May upload contains 4,320 loop settings and checks only distinct-value count.

The original Gap D-D tool rejected zero as a difference setting, but earlier tools and documents already marked repeated symbols at nonzero separations. Its final interface enables 15 classes.

Silmat-Auki opens a mode selection screen. Its trigram panes start in raw form with acb. The web port's Trigram and Isochain routes are both placeholders.

The two wiki branches have identical first revisions. The Fandom refresh gives the engine conversion, while wiki.gg documents the trigram reading. The 2025 isomorph viewer and 2026 Eye Inspector are separate projects.

The ideas add no new sound prediction about the published glyphs. The strongest static findings concern which tool versions and representations a historical figure can support.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 60 | 60 | 23 | 36 | 1 | 0 | 0 | 47 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 5 | 5 | 0 | 1 | 1 | 3 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 42 | 42 | 9 |

ALREADY KNOWN is an overlap flag. Where a row adds a date or other detail to an earlier core fact, the evidence identifies the overlap. I checked the five named project records and targeted earlier gathering notes through the note's base commit, 6803aa71f. The audit used source prose, metadata and source code as text. A filter surfaced embedded direction strings in EyeDiffs source. I excluded those lines from the evidence and restricted subsequent reads to code, declarations and metadata. No standalone Eye input file was opened, no glyphs were measured, and no proposed test was run.

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2219-1 | Desktop releases and elapsed time | PARTLY · ALREADY KNOWN | The publish times 13:59:11 and 16:26:09 give exactly 2h26m58s, and 0.3.1 adds ASCII transformations and conversion among four forms. The earlier release also lists message editing, graphical reflection and linked-field updates, so “only” is wrong. F2183-1 and F2205-7 already record the release features. [S2219-1], [GATHER_2183], [GATHER_2205] |
| F2219-2 | December issue proves absence of a mode | PARTLY · ALREADY KNOWN | Issue 3 was opened December 19 and contains the quoted arbitrary-trigram task, now checked off, alongside the basic-trigram task. It cannot date completion or establish the absence of all trigram functionality for a month. The June 1 commit supplies a dated implementation milestone. The issues and requests were recorded in S2183-1 and F2211-47. [S2219-2], [S2219-3], [GATHER_2183], [GATHER_2211] |
| F2219-3 | Desktop raw form, acb and +32 | PARTLY · ALREADY KNOWN | Both raw-form fields, acb, selectable ASCII and the inverse subtraction are in TrigramView. These are defaults within the Trigram mode. The application opens the separate mode-selection scene. F2205-13 already gives the mode and conversion. [S2219-6], [desktop startup mode], [desktop controller], [GATHER_2205] |
| F2219-4 | Desktop weave and alternate reversal | CONFIRMED · ALREADY KNOWN | EyeData pairs rows, interleaves their characters, groups threes and conditionally reverses odd-indexed groups. Trigram applies the selected mapping afterwards. S2159-73 records the same preprocessing. [desktop EyeData], [GATHER_2159] |
| F2219-5 | Six modes and acb defaults | CONFIRMED · ALREADY KNOWN | The Java enum and the first and final Python helpers enumerate the same six permutations. Desktop TrigramView and Python EyeData select acb/ACB by default. F2205-13 and F2205-15 give the existing evidence. [S2219-6], [S2219-8], [GATHER_2205] |
| F2219-6 | January 30 per-pane settings | CONFIRMED · ALREADY KNOWN | Commit cb7c82f7 has the quoted intent and JavaScript that remembers the selection by pane. The Flask handler also has shared module state, so this evidence is about the browser's selection handling. F2183-2 and F2205-8 already quote the fallback. [web per-pane patch], [GATHER_2183], [GATHER_2205] |
| F2219-7 | Landing page offset sentence | CONFIRMED · ALREADY KNOWN | Both January 29 templates lack it. The cfc49522 patch at 23:35:07 UTC adds the sentence, and 4bdd0176 retains it. The wording and reference to community documents were already F2205-14. [S2219-9], [landing patch], [GATHER_2205] |
| F2219-8 | Desktop wiki Home history | CONFIRMED · ALREADY KNOWN | Four revisions. The earliest has “Visual - WIP”, the June 2 16:28 revision adds Basic Trigrams, and the 16:36:47 revision also has Data Import. The June 1 commit supplies the previous-day milestone. S2205-12/F2205-12 already cover the current feature list. [S2219-5], [S2219-3], [GATHER_2205] |
| F2219-9 | SirCapybar offset helper | PARTLY | The helper takes an optional offset of zero, floors the result at 32 and casts to char without an upper guard. The README gives no fixed +32 convention. The July 5 Statics.cs version inherited ToChars from Extensions.cs, where it is already present at the July 1 commit 3f02a38a. The July 17 commit message describes preparing to make the repository public. [early Extensions.cs], [SirCapybar public commit], [S2219-24] |
| F2219-10 | SirCapybar provider families | PARTLY · ALREADY KNOWN | The July 14 patch exposes the four methods, 26-trigram lines and .Skip(2) on CSV fields. The Trigram type uses mod 125. “Earliest” needs the scope of this particular code inventory. The pre-existing record also has a July 10 per-triangle permutation tool in a spreadsheet. S2159-17 had already documented the provider and embedded-sheet source, and S2159-14 records the sheet tool. [provider patch], [SirCapybar Trigram], [GATHER_2159] |
| F2219-11 | Workbench formats and row weave | PARTLY | The October 13 messages explicitly announce weaving and working line-built trigrams. The October 15 README already has a “Trigrams (base10)” block alongside plain, ASCII, runic and alchemic. October 18 labels the base-10 form “(decimal)”. The evidence dates the label change rather than the addition of a decimal representation. [S2219-23], [ngraham October 15], [ngraham October 18] |
| F2219-12 | Toboter loop and filter | CONFIRMED · ALREADY KNOWN | The May upload and archived script show two permutations of three coordinates and one permutation of five directions, giving 3! × 3! × 5! = 4,320 settings. The acceptance condition is len(s) ≤ 83, with separate synthetic 103-trigram setup behind RANDOM_TRIS. F2157-36 already verified the same loop and size-only criterion. [S2219-19], [Toboter May script], [GATHER_2157] |
| F2219-13 | Toboter mentioned before the upload | PARTLY · ALREADY KNOWN | Rev 30630 names Toboter, and rev 32284 introduces the 86,000 claim. The first upload containing the script is 50118aa at 17:06:37 on May 2. That is 96d18h08m11s after rev 32284, just over three calendar months. The public loop mismatch was already recorded in F2157-36, while F2215-32 dates the January expansion. [wiki January 5], [wiki January 25], [S2219-19], [GATHER_2157], [GATHER_2215] |
| F2219-14 | Five wiki.gg URL hosts | CONFIRMED · ALREADY KNOWN | Across 60 wikitext revisions the first host occurrences are exactly as listed, in revisions 21490, 43199, 54947 and 55155. The video call uses a template. F2215-32 already dates the Lymm link, and F2205-22 records the current reading and script reference. The full host enumeration adds provenance. [S2219-20], [GATHER_2215], [GATHER_2205] |
| F2219-15 | Three link lags and motive | PARTLY | The printed whole-second timestamps give 21m41s, 27m18s and 4h00m42s. GitLab's exact creation timestamp includes .899 seconds, so its precise lag is 27m17.101s. Toboter's lag is from repo creation and the May 2 script upload follows creation by 76 seconds. The dates establish same-day links. They do not establish how the edits were prompted or rule out curation. [S2219-20], [S2219-17], [S2219-18], [S2219-19] |
| F2219-16 | Fandom first and current text | PARTLY · ALREADY KNOWN | First rev 18745 is the routing stub with example coordinates, on the same day as wiki.gg, but the API reports 1,151 bytes. Current wikitext has the two named hosts. History also includes a migration link and a temporary Drive link. I found no direct repository or tool-app link in the 31 revisions. The current text alone would not establish that historical negative. F2208-83 and F2215-34 already describe the shared origin and stub. [S2219-21], [GATHER_2208], [GATHER_2215] |
| F2219-17 | NoitaEyePy native chain | PARTLY · ALREADY KNOWN | The generator concatenates pair[1]+pair[0], divides by seven, drops zeros and subtracts one. It treats 5 as a row delimiter. The described triple is the first of two per step. The second takes t+2 and t+1 in the lower row, then t+2 in the upper row. It can have a separate permutation. S2159-45 already records the chain and configurable grouping. [S2219-28], [GATHER_2159] |
| F2219-18 | ComfyFish 0–84 and traversal | PARTLY | The November 6 README says 0–84 with no gaps, an inclusive interval of 85 values. The quoted “occasional double letters” wording is in the November 7 revision and current README. The December 6 Test 2 text supports the companion traversal. Those are reported outputs. The asserted identity of the input with Fandom's engine stream was not checked against the embedded directions. [S2219-30], [ComfyFish November 6], [ComfyFish November 7] |
| F2219-19 | Gap D-D range and classes over time | CONFIRMED · ALREADY KNOWN | First upload Eye_Differences.html has value 1, min 1 and max 99. Final index.html keeps value/minimum and has max 82. Commit bodies on August 22–23 name gap 7, gaps 8–10, gaps 11–13 and Custom. F2183-4 already records the class additions, and F2159-23 covers the later zero-allowing fork. [gap first upload], [gap final source], [S2219-11], [GATHER_2183], [GATHER_2159] |
| F2219-20 | EyeDiffs layer and comparison | PARTLY · ALREADY KNOWN | comparison uses row/column coordinates and sets lightgreen, red and yellow for equal, unequal and missing counterpart. compareEyes calls both directions and compareAll compares the selected panel against the others, with East 1/West 1 defaults. The asserted full identity of the two embedded datasets does not follow from a shared opening row and was not checked. S2159-29 already describes the layer and comparison. [S2219-15], [EyeDiffs source], [GATHER_2159] |
| F2219-21 | Frequency page decimal inputs | PARTLY · ALREADY KNOWN | updateVisualization pools counts over enabled lists of numeric values. The exact maximum of the embedded arrays was outside the audit's input rules. S2159-76 already records that the page consumes and pools pre-transcribed numeric panels. [S2219-13], [frequency code], [GATHER_2159] |
| F2219-22 | Binoculars coordinate calculation | PARTLY · ALREADY KNOWN | The README and calculate_eye_message_positions confirm seed-to-location and NG+ handling. lcm_poro advances the pseudorandom placement state. convert_chunk_coords then applies a 512-unit stride and offsets, so calling the chunk conversion LCM-based is misleading. F2215-32 and F2205-22/S2205-27 already identify the seed-finding route. [S2219-17], [Binoculars code], [GATHER_2215], [GATHER_2205] |
| F2219-23 | Scanner settings and input format | PARTLY · ALREADY KNOWN | SETTINGS.py has the four quoted defaults and points to CYPHERTEXT EYES RAW.txt. The filename and switch comments do not specify an ASCII offset, and the ciphertext file was outside scope. F2159-21 already records the default two-pair threshold. [scanner settings], [GATHER_2159] |
| F2219-24 | ASCII tool chronology | PARTLY · ALREADY KNOWN | The SirCapybar helper already appears July 1. The October 15 README establishes a dated display. The desktop's +32 is fixed within its selectable ASCII view, while its initial form is raw. February 19 commits and the final module independently support the 32/33/BASE64 choices. F2205-8 and F2205-13–15 already cover both tools' named conversions. [early Extensions.cs], [ngraham October 15], [S2219-6], [S2219-7], [GATHER_2205] |
| F2219-25 | Fixed panel order in all tools | PARTLY · ALREADY KNOWN | EyeDiffs lists the canonical alternating labels and lets users select comparison panels. The cited programs do not collectively establish a universal embedded order or absence of all other order selectors. ScottehMax's “eye reordering” is independently checkable and concerns the three planes of a trigram. F2205-22 already records the canonical *figure* order. [EyeDiffs source], [renderer reorder patch], [GATHER_2205] |
| F2219-26 | Uniqueness of releases and issues | PARTLY · ALREADY KNOWN | Both desktop releases and its four zero-comment issues exist. Fizzboks's January 8 request is in the gap issue's title, with an empty body and zero comments. The cited three pages do not establish that all other repositories lack releases and issues. Earlier S2183-1/4 identify these routes. [S2219-1], [S2219-2], [S2219-12], [GATHER_2183] |
| F2219-27 | Empty trigram-inverter repository | CONFIRMED | The repository is discoverable in the glyph query, with a December 15, 2022 creation date, and its GitHub page reports “This repository is empty”. The named repository exists and supplies no inverter artifact. [empty repository], [S2219-36] |
| F2219-28 | Lymm's November 2025 revisions | CONFIRMED · ALREADY KNOWN | The page history gives just November 5 and 9, 2025. This dates the statement on that page. Other publications described the canonical reading years earlier. F2205-17 already credits this page for the stated reading, with the exact two-revision history adding detail. [S2219-22], [GATHER_2205] |
| F2219-29 | Fandom worked engine example | PARTLY · ALREADY KNOWN | Rev 27768 has both constants and the quoted result list. It shows b+a packing, repeated division by seven, dropping the example's trailing zero and subtracting one. NoitaEyePy implements this recipe with all zero remainders skipped. The three-way claim about the full direction sequence was not verified against the inputs or by executing the converter. F2211-42 and S2159-45 already record the worked conversion and implementation. [Fandom May 20], [S2219-28], [GATHER_2211], [GATHER_2159] |
| F2219-30 | Fandom orientations and Cypher bullets | CONFIRMED · ALREADY KNOWN | The May 20 revision has the “nuetral” typo, clockwise numbering and 5 as row end. Cypher has all four named bullets and a referral to the community for references. The direction scheme was known from F2205-17 and the representation and section from F2211-42/F2215-82. [Fandom May 20], [GATHER_2205], [GATHER_2211], [GATHER_2215] |
| F2219-31 | Wiki lineage and representation fork | PARTLY · ALREADY KNOWN | The first wikitexts are byte-for-byte identical, both 1,151 bytes, with timestamp 20:47:37 UTC. There is no whitespace difference in the API bodies. No wiki.gg revision contains hex, and May 20 introduces the Fandom engine section, which survives the redirect/revert edits. F2208-83 and F2215-34 already document the common lineage and later fork. [S2219-20], [S2219-21], [GATHER_2208], [GATHER_2215] |
| F2219-32 | 2021 workbench PR chronology | CONFIRMED | The 16 closed PR titles and creation dates contain the named October 13–November 3 sequence. The October 29 GA and November 3 testing PRs are separate, with an intervening October 28 Rust rewrite. The list dates PR subjects. [S2219-39] |
| F2219-33 | First gap display and classes | PARTLY · ALREADY KNOWN | The April 18 23:17:32 UTC patch shows hasGaps=true as unchanged context. The same repo's earlier c50de0d patch at 22:52:10 already adds the enabled gap button. August's Gap D-D difference classes are confirmed. Gap displays of equal-symbol patterns exist in earlier materials, including F2205-25. [earlier gap patch], [S2219-40], [S2219-11], [GATHER_2205] |
| F2219-34 | Earliest mentions in archive exports | PARTLY | The archive confirms the January 7 viewer, January 8, 2026 gap request, January 24 Inspector link and March 11 binoculars web link in the cryptography thread. The novel thread links the web tool on February 25, 2025, and mentions binoculars on February 8. The cryptography export starts January 1 while the novel export starts January 5. The no-hit claims hold for literal “pattern scanner” in both and “silmat” in cryptography. [S2219-37], [S2219-38] |
| F2219-35 | January 25 “standard” and 86,000 wording | CONFIRMED · ALREADY KNOWN | Both additions are in 32284 at 22:58:26 UTC and absent in 32274. Both survive in 85553, with later edits to the surrounding wording and a link added to “script”. S2135-344 records this revision's wording, and F2205-22 quotes the current form. [wiki January 25], [wiki final], [GATHER_2135], [GATHER_2205] |
| F2219-36 | Desktop isomorph interface scope | CONFIRMED | The June 22 and 29 revisions and final IsomorphView lay out selectable data forms on rows by message ordinal. There is no window-length, minimum-occurrence or threshold control or catalogue logic in that view. The checked implementation cannot generate a parameterized 50/5 catalogue. [S2219-3], [desktop isomorph code] |
| F2219-37 | Fandom resource routes | CONFIRMED · ALREADY KNOWN | Rev 27768's Community Resources has the Progress document, Emerald Tablet and the chat invitation. The revision has no code-repository link. F2215-82 already describes the refresh and its Progress and Emerald Tablet routes. [Fandom May 20], [GATHER_2215] |
| F2219-38 | Luucid weave and value formula | CONFIRMED · ALREADY KNOWN | genTri has the quoted alternating indexes, advances c by three after the odd triangle and has a separate terminal-trigram fallback. The b5 and b10 branches are explicit. The positional rule gives 0 through 4×25+4×5+4=124. April 22's commit dates the generator. S2159-19 records the April reader and S2152-9 already documents the February public reading in prose. [S2219-25], [Luucid code], [GATHER_2159], [GATHER_2152] |
| F2219-39 | Stack Exchange multi-stage reading | PARTLY · ALREADY KNOWN | The February 27 question body has the two quotations and says it looks like 3,108 eyeballs across nine ciphertexts. ScottehMax's configurable renderer already existed in January, so “before any” is too broad. S2211-10 and F2208-34 already index and summarize the dated question. [Stack Exchange question], [S2219-26], [GATHER_2211], [GATHER_2208] |
| F2219-40 | Wiki supposedly never names software in prose | WRONG | Rev 32284 explicitly says Toboter wrote a script and current prose credits Lymm's Python script and Chillie's web tool. The finding of three direct code or app routes belongs to F2219-14. The literal word “script” first occurs in 32284. “Tool” first occurs in 30630. None of the 60 wikitext bodies contains the word “spreadsheet”. [wiki January 25], [wiki final] |
| F2219-41 | Wiki isomorph definition and conditions | CONFIRMED · ALREADY KNOWN | Rev 30630 contains the quoted “word of phrase” typo and the Pyry/Toboter criterion introduction. Across the 60 bodies, the isomorph description gives no catalogue window, occurrence threshold or minimum length. S2135-344 and F2215-74 already cover the conditions and F2215-72 dates the section. [wiki January 5], [S2219-20], [GATHER_2135], [GATHER_2215] |
| F2219-42 | Eight conditions allegedly unchanged | PARTLY · ALREADY KNOWN | The initial eight are present in rev 30630. Rev 30634 changes the range to 0–82. Rev 85553 has nine bullets, adding a condition on positionwise differences in non-shared isomorphs. F2215-74 and S2135-344 already cover the original list. [wiki January 5], [wiki corrected range], [wiki final], [GATHER_2215], [GATHER_2135] |
| F2219-43 | December wiki technical content | PARTLY · ALREADY KNOWN | Rev 30258 is indeed 3,461 bytes and gives the 36-order, base-five grouping. “Message Structure” and early layout language are already in 30255 at 19:51:52 UTC that day. December 30 is six calendar days before January 5, not two. F2179-4 had already read 30258's 1–83 and the grouping. [wiki early structure], [wiki December 30], [GATHER_2179] |
| F2219-44 | Fandom refresh reused older shape | PARTLY · ALREADY KNOWN | The two quoted Location clauses match the April 2022 text and Fandom 27768. Fandom adds the named knowledge and theory headings. Wiki.gg's December 30 rewrite adds Message Structure but retains Location, Example Coordinates and Images, qualifying “abandoned that shape.” F2215-34/82 already cover the refresh and surviving old text. [wiki April 2022], [wiki December 30], [Fandom May 20], [GATHER_2215] |
| F2219-45 | Emerald Tablet's 13 dated tools | CONFIRMED · ALREADY KNOWN | The 13 entries and dates match the current CSV's tool section. The 4/18/2024 date agrees with the web-analysis initial history. The 1/12/2024 sheet date is the previous calendar date relative to GitLab's 1/13 UTC creation, with no timezone in the sheet. Earlier F2211-51/S2159-7/14 already record several of the spreadsheet entries. [S2219-41], [S2219-17], [S2219-32], [GATHER_2211], [GATHER_2159] |
| F2219-46 | Origin of the 86,000 figure | PARTLY · ALREADY KNOWN | CSV row 34 contains the quoted figure and a 05/02/2023 date cell, and the public loop has 4,320 settings. January 25 wiki.gg already gives the larger figure, so the CSV cannot establish its origin. The date cell also cannot date the sheet edit itself. F2157-36 and S2135-344 had the two sides of the discrepancy. [S2219-41], [wiki January 25], [Toboter May script], [GATHER_2157], [GATHER_2135] |
| F2219-47 | Tool index omissions | CONFIRMED | None of the named tools have their own entries in the CSV tool section. Defektu's “Noita Decrypting Tools” is listed as a compilation. The CSV cannot independently establish whether it led to any of the omitted tools or date their adoption. [S2219-41] |
| F2219-48 | Precomputed sums page and controls | PARTLY | The source has static alignment records and controls to sort and filter by window, step and sum. There is also a message-label filter via filterResults(label). The controls support a precomputed decimal display. They cannot establish the exact range of every entry or its generating read order. No embedded example was used to remeasure that range. [S2219-14], [sums page code] |
| F2219-49 | Fuzzer method and dates | PARTLY | README steps 1–3 describe cipher composition, sample encryption and distance scoring, with the quoted uniformity example. The commit subjects support the autokeyers, configurable alphabet, hill climber and challenge. November 21 is the Rust repo's creation and first commit. October 24 is the Python repo's creation, but its oldest authored commit is October 17. [S2219-42], [Python commit history], [Rust commit history] |
| F2219-50 | Four routes and working pages | PARTLY · ALREADY KNOWN | The four routes appear in Foundational Code on January 29, following the initial commit. At 3355daad both isochain and trigram analysis modules are zero bytes and each template is a 245-byte “Basic Message Analysis Page” stub. Basic is the only implemented analysis handler among the three. S2159-74/F2205-14 already list the three advertised routes. [S2219-7], [web routes], [trigram placeholder], [isochain placeholder], [GATHER_2159], [GATHER_2205] |
| F2219-51 | Scanner equality structure and crossBreeding | CONFIRMED · ALREADY KNOWN | The scanner defines LymmPair(index, gapsize), stores pairs in multiLymmPattern and matches equality offsets in grouped searches. The October 5 commit expressly names crossBreeding. The pattern method uses character equality and positions, so its gap output alone supplies no numeric offset. S2159-71 and F2183-3 already record both parts. [scanner code], [S2219-10], [GATHER_2159], [GATHER_2183] |
| F2219-52 | Gap D-D final defaults | PARTLY · ALREADY KNOWN | The code compares parsed decimal strings with an absolute difference. Its declared defaults are 1 and 14, with nine enabled panels. The 15 active class keys comprise adjacent, 13 fixed separated classes and custom. At the default, custom offset 14 duplicates the separated-13 offset. I did not verify the claimed maximum of the embedded inputs. S2159-75/79 document the same viewer and fixed/custom classes. [gap final source], [GATHER_2159] |
| F2219-53 | Scanner runner display settings | CONFIRMED · ALREADY KNOWN | Both comments are present. The runner constructs a colour dictionary for gap sizes, with an override for a single size. It uses equal-symbol pair distances, already described for the underlying scanner in F2159-21/S2159-71. [scanner runner], [GATHER_2159] |
| F2219-54 | Online raw weave and base-five read | CONFIRMED · ALREADY KNOWN | The helper splits on literal 5, alternates the paired rows, chunks in threes, reverses odd indexes and then permutes and evaluates digits in base five. S2159-73/74 records the desktop preprocessing and the port, and F2205-15 records the web helper's mappings. [S2219-8], [GATHER_2159], [GATHER_2205] |
| F2219-55 | ASCII bounds above trigram value 82 | PARTLY · ALREADY KNOWN | The +32 expression and 0–82 → 32–114 arithmetic are correct. Values 83–94 give printable ASCII 115–126. Value 95 gives DEL, and 96–124 give code points 128–156 outside ASCII. F2205-13/25 already gives the transform and the accepted input range. [S2219-6], [GATHER_2205] |
| F2219-56 | Wiki.gg Current Progress links | CONFIRMED · ALREADY KNOWN | The described section is present in rev 70360 and identical back to rev 62732 on May 22, 2024. The #silmä-introduction edit and the January/December headings were already F2215-32/86. The absence of tool links applies to this section. [wiki December 2024], [S2219-20], [GATHER_2215] |
| F2219-57 | 83-rune substitution framing | PARTLY | The October 18 README labels Wheel and substitution under “Cipher Order” and shows runic trigram output. The contiguous wheel's code points U+16A0 to U+16F2 give 83 positions. October PRs document wheel and custom-wheel work. The example alone cannot establish priority among all public code, or that substitution was the adopted cipher rather than a workbench mode. [ngraham October 18], [S2219-39] |
| F2219-58 | Web defaults and tenth pseudo-panel | PARTLY · ALREADY KNOWN | The final module declares ACB, Message.EAST_1.name and ASCII32 and labels an EW mod-5 combination. Neither January 29 basic-module snapshot carries that label or the final defaults. The ASCII32 output enum belongs to the February changes. F2205-15 already records the final output default. [web first basic module], [web final basic module], [S2219-7], [GATHER_2205] |
| F2219-59 | January 2026 zero-difference request | PARTLY · ALREADY KNOWN | The three-message exchange exists. Flintroy wanted equal-symbol gaps and gave a non-adjacent example, a gap of 45. Tomster links the viewer, after which Flintroy still asks how to get single-character repeats. The link documents a suggestion and does not demonstrate a working replacement. Gap D-D's original zero restriction was already the baseline for F2159-23. [Flintroy exchange], [gap final source], [GATHER_2159] |
| F2219-60 | Isomorph viewer use and repo date | PARTLY · ALREADY KNOWN | January 7 has the screenshot reference and Tomster's score of 38. The isomorph-viewer repository was created December 9, 2024, before that discussion. The separate Eye Inspector repository dates January 23, 2026, roughly 12 months and 16 days later, not 15 months. S2133-81 already records the separate viewer thread. [January 7 exchange], [viewer commits], [inspector commits], [GATHER_2133] |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| I2219-1 | Documents led and early ASCII screenshots imply hand, sheet or private script | CONTRADICTED | The October 2021 workbench establishes another way to create an early screenshot. F2205-4 documents earlier ASCII use, and the pinned October README has a public tool's ASCII display. Individual screenshots still require direct provenance. [GATHER_2205], [ngraham October 15] | — | — | — |
| I2219-2 | Attribute old orders from the dated menus | CONTRADICTED | The menu chronology is incomplete. S2159-14 and F2205-1 already record the July 10, 2021 Experimenter's triangle permutations and flip selector, and S2157-18 records 36 parity-specific settings. A 2021–2022 description can legitimately express an intra-trigram order outside the stated period menu. [GATHER_2159], [GATHER_2205], [GATHER_2157] | — | — | — |
| I2219-3 | 0–82 depends on the reading order | ALREADY TESTED | S2157-18 records the 36-order comparison, F2157-36 describes Toboter's support-count test, and F2205-17/22 document both parity supports and the one orthodox unbroken range. The 85-value assertion concerns a different grouping. A catalogue count alone would flag a representation or transcription discrepancy, without identifying a unique order. [GATHER_2157], [GATHER_2205] | — | — | — |
| I2219-4 | No pre-2026 gap image can show equal values | CONTRADICTED | F2205-25 describes the 2021 equal-symbol gap legend and S2159-71 describes the 2024 scanner's equality-gap operation. Gap D-D's nonzero difference floor is only a tool limitation. Adjacent equal glyphs are independently excluded in the accepted stream by Eye Facts item 2. [GATHER_2205], [GATHER_2159], [Eye Facts] | — | — | — |
| I2219-5 | Identify which wiki a historical quote means | DUPLICATE | I2215-3 already prescribes host and revision identification for 2023–2024 quotations after the fork. Using the conversion vocabulary supplies a useful cue for that same audit, although a quote can discuss both levels. [GATHER_2215] | — | — | — |

## Sources spot-check

I checked every source row in its displayed order. A check confirms the named route and representative relevant content. It cannot prove how long the lane spent reading. Scope exclusions below concern standalone ciphertext files and embedded input comparisons. No pair of listed rows is an exact duplicate. Rows with a problem are marked **Problem**.

| ID | Receipt |
| --- | --- |
| S2219-1 | Two release bodies and both publication timestamps present. [S2219-1] |
| S2219-2 | Four issues, December 17–19, 2022, all showing zero comments. Issue 1 has an empty body. [S2219-2] |
| S2219-3 | 25 commits. Endpoint dates and trigram/isomorph commit messages agree. [S2219-3] |
| S2219-4 | Three named README versions load, and the README path history establishes five revisions. [desktop README history] |
| S2219-5 | Four Home versions and the first/last bodies agree. [S2219-5] |
| S2219-6 | All five named Java files exist at a55d33e7, with the view defaults and preprocessing in the two relevant logic files. Used source declarations and logic for this check. [S2219-6], [desktop EyeData] |
| S2219-7 | All 11 commit records and the four named file-history routes resolve. The public API's path queries were rate-limited, and GitHub's file history supplied the substitutes. [S2219-7], [web helper history] |
| S2219-8 | January and February helper snapshots both load. ACB stays constant and the output enum changes. [S2219-8], [first helper] |
| S2219-9 | All three named landing versions load, and cfc49522 is independently the introduction of the offset sentence. [S2219-9], [landing patch] |
| S2219-10 | Twelve history records and SETTINGS.py corroborated. The standalone ciphertext TXT was intentionally skipped. [S2219-10], [scanner settings] |
| S2219-11 | **Problem.** The current default-branch history contains 17 commits, with some August 23 UTC dates. On the first commit the filename is Eye_Differences.html. The named index.html path at that commit returns 404. [S2219-11], [gap first upload] |
| S2219-12 | **Problem.** The issue and author are real, but the requested change is in the title. There is no substantive body or comment. [S2219-12] |
| S2219-13 | Six May 18 commits and the numeric pooling code corroborated. Embedded array statistics were outside scope. [S2219-13], [frequency code] |
| S2219-14 | Two commits and named Window, Step and Sum controls corroborated. [S2219-14], [sums page code] |
| S2219-15 | Thirteen commits and the three named logic functions corroborated. No embedded input comparison. [S2219-15], [EyeDiffs source] |
| S2219-16 | Public metadata dates the repo October 2, 2022. The README API gave a rate-limit response to the checker, while the repository UI and raw README.md 404 corroborate the missing README. [S2219-16] |
| S2219-17 | Public GitLab API serves project creation 02:41:36.899Z and six commits. README and code exist. [S2219-17], [Binoculars code] |
| S2219-18 | Twelve commits, three README path revisions overall, and the two cited README snapshots are available. [S2219-18], [Binoculars web README history] |
| S2219-19 | Five commits. The archive path exists on the initial upload and at current HEAD. [S2219-19], [Toboter May script] |
| S2219-20 | MediaWiki two-page content query returns 50+10 wikitexts, with the stated date endpoints. [S2219-20], [wiki final] |
| S2219-21 | **Problem.** The 31 revisions, current parse and 2023 refresh are available. Rev 27768 is 8,197 bytes in both size metadata and the decoded wikitext. [S2219-21], [Fandom May 20] |
| S2219-37 | Pinned raw archive loads. 5,349,700 bytes and 108,166 newline-delimited lines. Located the relevant messages and date headers with bounded excerpts. [S2219-37] |
| S2219-38 | Pinned raw archive loads. 3,368,479 bytes. Literal case-insensitive hits are 1 silmat, 25 binoculars, zero pattern scanner and zero eye inspector with a space. The hyphenated Inspector URL does appear. [S2219-38] |
| S2219-39 | Closed-PR list gives 16 rows and the stated dates. The gathering note's separate “2012-10” is a typo for 2021-10. [S2219-39] |
| S2219-40 | Patch resolves and retains hasGaps=true. Its +0100 author time is April 19 locally and April 18 UTC. [S2219-40] |
| S2219-41 | **Problem.** CSV gives 5,906 bytes and 85 CSV rows. The last of the 13 tool entries is row 39, outside the stated through-row-38 span. The section heading is row 22. [S2219-41] |
| S2219-42 | **Problem.** Both repositories, README and histories are public. The earliest Python authored commit is October 17, while October 24 is repository creation. [S2219-42], [Python commit history], [Rust commit history] |
| S2219-22 | Exactly two Reading Orders wiki revisions on the stated dates. [S2219-22] |
| S2219-23 | **Problem.** The 78 commits and cited README forms corroborate the route. The README path on master has eight commit records, rather than the stated seven revisions. [S2219-23], [ngraham README history] |
| S2219-24 | **Problem.** Named repository, code and README snapshots exist. If the date range is intended as the whole history, it starts July 1, not July 3. The older Extensions.cs is material to the claimed offset chronology. [S2219-24], [early Extensions.cs] |
| S2219-25 | Seven April commits and README exist. The April 22 subject explicitly names both bases. [S2219-25] |
| S2219-26 | January 14–18 history is public. Reorder patches change within-trigram rendering order. [S2219-26], [renderer reorder patch] |
| S2219-27 | Public history confirms May 29–June 19. [S2219-27] |
| S2219-28 | Five commits, nested README and eyeSource.py exist. Checked the functions without running them. [S2219-28] |
| S2219-29 | Seven December 22–24 commits and the stub README exist. Skipped the two standalone Eye data files in the route description. [S2219-29] |
| S2219-30 | The file is lowercase readme.md. The pinned November and December versions and 11-commit history support the reported experiment history with the wording-date correction above. [S2219-30], [ComfyFish November 6], [ComfyFish November 7] |
| S2219-31 | Seven December commits, including the December 12 PAM5 text subject. [S2219-31] |
| S2219-32 | Both patches resolve and make the stated September spacing/footer changes. [S2219-32], [spacing patch], [footer patch] |
| S2219-33 | Repo has 13 dated commits and a brief README. [S2219-33] |
| S2219-34 | One February 19 commit. Program.cs contains ASCII+32, Braille mapping and the named trigram mappings. [S2219-34] |
| S2219-35 | **Problem.** The inventory routes resolve. The 22 Phoenix78 commit titles include 17 “Add files via upload”, three README updates, one deletion and the initial commit. Its README exists and was already S2159-7. The Inspector repo date is real but belongs to a different project from isomorph-viewer. [Phoenix78 commits], [inspector commits], [viewer commits], [GATHER_2159] |
| S2219-36 | **Problem.** Search-only inventory, no primary artifact body. The public GitHub search and API returned 51 “noita eye” and 11 “noita glyph” results now, compared with 52 and 12 reported by the lane. The queries are snapshots, and their results overlap. [S2219-36], [glyph repository search] |

## Padding and counting

- All 42 source, 60 information and five idea IDs are present once in their respective tables. The gathering note does not state explicit section totals. Its “thirty-odd public repositories” is approximate and combines a grouped inventory with repositories already given their own rows. The inventory table itself has 25 rows including Others. One named row combines two repositories.
- I counted eight padded information rows. F2219-24 reassembles the earlier offset timeline. F2219-27 is an empty search route. F2219-33 rephrases the same gap chronology as the dated change table and F2219-19. F2219-35 repeats the January 25 material already in F2219-13 and the dated table. F2219-40 repackages the link census in F2219-14. F2219-46 repeats the count discrepancy in F2219-12/13 and the dated tool entry in F2219-45. F2219-47 is an omission list in the same index. F2219-55 adds only arithmetic to F2219-3 and gets the printable bound wrong. I did not count an item as padded solely because an earlier note covered it.
- Recomputed from stated metadata or control declarations: the three wiki link lags, 2h26m58s between releases, 18h19m31s between the wiki edits, 4,320 loop settings, 85 values in the claimed inclusive 0–84 interval, 15 enabled gap classes, and the printable ASCII bound. The viewer-to-Inspector dates differ by about 12 months and 16 days. The source note's 16:09:20 to 17:01 is about 51m40s at the printed minute, consistent with a rounded 52 minutes.

[GATHER_2133]: ../gather/GATHER_2133.md
[GATHER_2135]: ../gather/GATHER_2135.md
[GATHER_2152]: ../gather/GATHER_2152.md
[GATHER_2157]: ../gather/GATHER_2157.md
[GATHER_2159]: ../gather/GATHER_2159.md
[GATHER_2179]: ../gather/GATHER_2179.md
[GATHER_2183]: ../gather/GATHER_2183.md
[GATHER_2205]: ../gather/GATHER_2205.md
[GATHER_2208]: ../gather/GATHER_2208.md
[GATHER_2211]: ../gather/GATHER_2211.md
[GATHER_2215]: ../gather/GATHER_2215.md
[Eye Facts]: ../EYE_FACTS.md#existing-record-collected-before-the-new-eye-measurements
[S2219-1]: https://github.com/Muddykat-tech/Silmat-Auki/releases
[S2219-2]: https://api.github.com/repos/Muddykat-tech/Silmat-Auki/issues?state=all&per_page=100
[S2219-3]: https://api.github.com/repos/Muddykat-tech/Silmat-Auki/commits?per_page=100
[S2219-5]: https://github.com/Muddykat-tech/Silmat-Auki/wiki/Home/_history
[S2219-6]: https://github.com/Muddykat-tech/Silmat-Auki/blob/a55d33e7/src/main/java/muddykat/silmat/auki/scenes/TrigramView.java
[S2219-7]: https://github.com/Muddykat-tech/Silmat-Auki-Online/commits/main
[S2219-8]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/3355daad/static/python/trigram_helper.py
[S2219-9]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/4bdd0176/templates/html-pages/index.html
[S2219-10]: https://github.com/Janoxigen/LymmPatternScanner/commits/main
[S2219-11]: https://api.github.com/repos/SaltyOutcome/Eye_Gap_D-D/commits?per_page=100
[S2219-12]: https://github.com/SaltyOutcome/Eye_Gap_D-D/issues/1
[S2219-13]: https://github.com/SaltyOutcome/EyeFrequencyGroups-/commits/main
[S2219-14]: https://github.com/SaltyOutcome/Eye-Sum-Alignments/commits/main
[S2219-15]: https://github.com/defektu/Noita-EyeDiffs/commits/main
[S2219-16]: https://github.com/defektu/noita-early-access-data
[S2219-17]: https://gitlab.com/api/v4/projects/realgonzogames%2Flymms-binoculars
[S2219-18]: https://github.com/chillie-ilya/lymms-binoculars-web/commits/main
[S2219-19]: https://github.com/ToboterXP/EyeGlyphs/commits/main
[S2219-20]: https://noita.wiki.gg/api.php?action=query&prop=revisions&titles=Eye%20Messages&rvprop=ids%7Ctimestamp%7Ccontent&rvslots=main&rvlimit=50&rvdir=newer&formatversion=2&format=json
[S2219-21]: https://noita.fandom.com/api.php?action=query&prop=revisions&titles=Eye%20Messages&rvprop=ids%7Ctimestamp%7Ccontent&rvslots=main&rvlimit=50&rvdir=newer&formatversion=2&format=json
[S2219-22]: https://github.com/Lymm37/eye-messages/wiki/Reading-Orders/_history
[S2219-23]: https://api.github.com/repos/ngraham20/NoitaCryptographyResearch/commits?per_page=100
[S2219-24]: https://github.com/SirCapybar/NoitaEyeGlyphResearch
[S2219-25]: https://github.com/Luucid/noitaEyes/commit/d1930996e
[S2219-26]: https://github.com/ScottehMax/noita-eye-renderer/commits/main
[S2219-27]: https://github.com/SamuelWhittle/noita-eye-patterns/commits/main
[S2219-28]: https://github.com/FortunesFavored/NoitaEyePy/blob/77c49a65c040e78d649fbca3f51e5b607c213bf7/src/EyeGenerator/eyeSource.py
[S2219-29]: https://github.com/greystorm101/NoitaEyeCipherTools
[S2219-30]: https://github.com/ComfyFish/eyetests/blob/7da8a00ef7c4eba349147d9fba4ca451a9441eec/readme.md
[S2219-31]: https://github.com/lastCoyotes/eyeGlyphs/commits
[S2219-32]: https://github.com/tomster12/web-analysis/commits
[S2219-33]: https://github.com/codewarrior0/noita-eye-glyph-analyses
[S2219-34]: https://github.com/ThomasElvangMoeller/NoitaEyes/blob/f297b1ef93524f792a7647d6e69d671448448781/Program.cs
[S2219-36]: https://api.github.com/search/repositories?q=noita%20eye&sort=created
[S2219-37]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md
[S2219-38]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md
[S2219-39]: https://github.com/ngraham20/NoitaCryptographyResearch/pulls?q=is%3Apr
[S2219-40]: https://github.com/tomster12/web-analysis/commit/ea76963e
[S2219-41]: https://docs.google.com/spreadsheets/d/1Aih_3v9BMbVI-MQQgWP51HTTplgRwXi2jRKYgyhPMao/export?format=csv
[S2219-42]: https://github.com/Azertinv/cipher_fuzzer#readme
[desktop README history]: https://github.com/Muddykat-tech/Silmat-Auki/commits/master/README.md
[desktop startup mode]: https://github.com/Muddykat-tech/Silmat-Auki/blob/a55d33e7/src/main/java/muddykat/silmat/auki/utility/ApplicationMode.java
[desktop controller]: https://github.com/Muddykat-tech/Silmat-Auki/blob/a55d33e7/src/main/java/muddykat/silmat/auki/ApplicationControl.java
[desktop EyeData]: https://github.com/Muddykat-tech/Silmat-Auki/blob/a55d33e7/src/main/java/muddykat/silmat/auki/eyes/EyeData.java
[desktop isomorph code]: https://github.com/Muddykat-tech/Silmat-Auki/blob/4e68aa9f6/src/main/java/muddykat/silmat/auki/scenes/IsomorphView.java
[web per-pane patch]: https://github.com/Muddykat-tech/Silmat-Auki-Online/commit/cb7c82f7.patch
[landing patch]: https://github.com/Muddykat-tech/Silmat-Auki-Online/commit/cfc49522.patch
[early Extensions.cs]: https://github.com/SirCapybar/NoitaEyeGlyphResearch/blob/3f02a38ad9/NoitaEyeGlyphResearchLib/Extensions.cs
[SirCapybar public commit]: https://github.com/SirCapybar/NoitaEyeGlyphResearch/commit/dc6d45e2f5
[provider patch]: https://github.com/SirCapybar/NoitaEyeGlyphResearch/commit/3710074260.patch
[SirCapybar Trigram]: https://github.com/SirCapybar/NoitaEyeGlyphResearch/blob/dc6d45e2f5/NoitaEyeGlyphResearchLib/Trigram.cs
[ngraham October 15]: https://github.com/ngraham20/NoitaCryptographyResearch/blob/e40b00bf/README.md
[ngraham October 18]: https://github.com/ngraham20/NoitaCryptographyResearch/blob/07029837/README.md
[ngraham README history]: https://github.com/ngraham20/NoitaCryptographyResearch/commits/master/README.md
[Toboter May script]: https://github.com/ToboterXP/EyeGlyphs/blob/50118aa77/archive/eyeGlyphs-trigram%20order%20bruteforce.py
[wiki April 2022]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=21501
[wiki early structure]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=30255
[wiki December 30]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=30258
[wiki January 5]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=30630
[wiki corrected range]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=30634
[wiki January 25]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=32284
[wiki December 2024]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=70360
[wiki final]: https://noita.wiki.gg/wiki/Eye_Messages?oldid=85553
[Fandom May 20]: https://noita.fandom.com/wiki/Eye_Messages?oldid=27768
[ComfyFish November 6]: https://github.com/ComfyFish/eyetests/blob/7fb4712e5/readme.md
[ComfyFish November 7]: https://github.com/ComfyFish/eyetests/blob/ed1884601/readme.md
[gap first upload]: https://github.com/SaltyOutcome/Eye_Gap_D-D/blob/f47d531a/Eye_Differences.html
[gap final source]: https://github.com/SaltyOutcome/Eye_Gap_D-D/blob/b3556c56/index.html
[EyeDiffs source]: https://github.com/defektu/Noita-EyeDiffs/blob/ece7f1005506aca22b146924082a4c6597566538/eye-vis.js#L131
[frequency code]: https://github.com/SaltyOutcome/EyeFrequencyGroups-/blob/235b9dadcd6833197dbe9046adb3be312b3ac4d5/index.html#L156
[Binoculars code]: https://gitlab.com/realgonzogames/lymms-binoculars/-/blob/96e233ec/lymmsbinoculars.py#L50
[Binoculars web README history]: https://github.com/chillie-ilya/lymms-binoculars-web/commits/main/README.md
[scanner settings]: https://github.com/Janoxigen/LymmPatternScanner/blob/7ec2a3aa53/SETTINGS.py
[scanner code]: https://github.com/Janoxigen/LymmPatternScanner/blob/7ec2a3aa53/Pattern_scanner.py
[scanner runner]: https://github.com/Janoxigen/LymmPatternScanner/blob/7ec2a3aa53/RUNNER.py#L15
[renderer reorder patch]: https://github.com/ScottehMax/noita-eye-renderer/commit/6fd3fe18b.patch
[empty repository]: https://github.com/otbshs/Maples-Noita-Eye-Glyph-trigram-Inverter
[earlier gap patch]: https://github.com/tomster12/web-analysis/commit/c50de0d600.patch
[Luucid code]: https://github.com/Luucid/noitaEyes/blob/745d99369a8a0b4b746227cfb952c1481d480176/eyeArrays.py#L201
[Stack Exchange question]: https://puzzling.stackexchange.com/questions/119923/noita-eye-glyphs
[sums page code]: https://github.com/SaltyOutcome/Eye-Sum-Alignments/blob/HEAD/index.html#L18
[Python commit history]: https://github.com/Azertinv/cipher_bruteforcer/commits
[Rust commit history]: https://github.com/Azertinv/cipher_fuzzer/commits
[web routes]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/3355daad/app.py
[trigram placeholder]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/3355daad/templates/html-pages/trigram_message_analysis.html
[isochain placeholder]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/3355daad/templates/html-pages/isochain_message_analysis.html
[web first basic module]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/714e144c/modules/basic_message_analysis.py
[web final basic module]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/3355daad/modules/basic_message_analysis.py
[web helper history]: https://github.com/Muddykat-tech/Silmat-Auki-Online/commits/main/static/python/trigram_helper.py
[first helper]: https://github.com/Muddykat-tech/Silmat-Auki-Online/blob/cb7c82f7/static/python/trigram_helper.py
[Flintroy exchange]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L75771
[January 7 exchange]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L563
[viewer commits]: https://github.com/tomster12/isomorph-viewer/commits
[inspector commits]: https://github.com/tomster12/eye-inspector/commits
[Phoenix78 commits]: https://github.com/ThePhoenix78/Noita_Eyes_Tool/commits
[spacing patch]: https://github.com/tomster12/web-analysis/commit/be4f90cc.patch
[footer patch]: https://github.com/tomster12/web-analysis/commit/dcccf0d2.patch
[glyph repository search]: https://api.github.com/search/repositories?q=noita%20glyph&sort=created

CHECK_SUMMARY step=2219 info=60 confirmed=23 partly=36 wrong=1 unreachable=0 notfact=0 known=47 ideas=5 new_sound=0 duplicate=1 tested=1 contradicted=3 vague=0 best_promise=0 padded=8
