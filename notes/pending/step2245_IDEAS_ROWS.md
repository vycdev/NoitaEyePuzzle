<!-- step2245 (lane 3, gather) — pending rows for notes/IDEAS.md. Lane 1 owns the ledger; nothing here is run. -->

# Step 2245 · wiki and repository history: when each claim entered the record, and what was withdrawn

Two-sentence summary for the daily block. I read the full revision history of the wiki page that
is cited for every eye property, both hosts' histories, two archived captures, six Reddit threads,
eight tool repositories and the community export's own dated documents, and dated each structural
claim to the revision that introduced it. The structural content turns out to be a burst of
30 December 2022 to 19 July 2023 by two editors, with two number repairs inside 23 hours of
5 January 2023 and a ninth condition added in July 2023 — so our "eight conditions" is a
2023-01-05 snapshot; F2215-70 and F2215-72 are off by 10 and 6 days and are corrected here.

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2245-A | The wiki's technical turn is 2023-01-05 (F2215-72). | Grep every revision body of `Eye Messages` for `trigram`. | **Compressed by 6 days.** `trigram` ×4, `base5` and "1-125" already in **rev 30258, 2022-12-30T20:26:54Z**, 34 min after the section was created; 30255/30256 (the sampled revisions) precede it. | `notes/gather/GATHER_2245.md` F2245-4; `results/gather_2245_20261202/WIKIGG_TIMELINE.md` |
| 2245-B | The 26→39 row correction came with Vexx32's rework on 2023-01-16 (F2215-70). | Compare revision bodies 30 minutes apart on 2023-01-05. | **Compressed by 10 days.** Rev **30634 (2023-01-05T19:00:30Z, Gonzo)** has 39, "0-82" and "0-124"; the row bound was wrong for ~23 h, not eleven days. | `results/gather_2245_20261202/WIKIGG_TIMELINE.md`; `notes/gather/GATHER_2215.md:145` |
| 2245-C | The community's admission list has eight conditions. | Count items in the 2026-10-09 page and in Toboter's dated document. | **Nine.** The page has nine since rev **47287 (2023-07-19T16:44:34Z)** (isomorph-trigram-sequence condition + internal-state inference), and Toboter's `Progress` document dated 28.12.2025 lists the same nine; the 2026 `hansborr` tool encodes nine. | `notes/gather/GATHER_2245.md` F2245-6; `docs/Noita Eye Glyphs _Progress_.md` at `6dfd9022`, TL;DR |
| 2245-D | The "~86,000 reading orders" is the tested count. | Compare the page's three order counts with the linked script. | **Unreconciled.** 36 orders (Doomke's 6×6, 2021-03-25; on the page 2022-12-30) × 5! relabellings = **4,320**, which is exactly the linked script's loop nest; the "~86,000" entered **2023-01-25**, three months before the link, and is ≈19.9× that with no method. | `notes/gather/GATHER_2245.md` F2245-8; `github.com/ToboterXP/EyeGlyphs/archive/eyeGlyphs-trigram order bruteforce.py` |
| 2245-E | The wiki and Fandom are two copies of one text. | Diff the 2021-04-04 creations and scan both histories for the fork. | **Identical at birth (1,149 chars), forked between 2022-08-15 and 2022-12-29**; revids differ from the start, so revid equality is not identity. Fandom was still the stub on 2023-01-03 (archived). | `results/gather_2245_20261202/FANDOM_TIMELINE.md`; Wayback `20230103224944` |
| 2245-F | The 2026 "West-4 as key" claim was a chat-only episode. | Read the Russian wiki history and the 2026-02-20 Reddit posts. | **Three channels in four days**: Fandom insert 2026-02-18T10:41 → deleted 2026-02-19T09:12 → Russian page created 2026-02-20T07:35 → Reddit 08:27/08:47 (challenged after 9 min, "static image in the files") → Russian rename 02-22T05:34. | `notes/gather/GATHER_2245.md` F2245-12; `results/gather_2245_20261202/REDDIT_READ.md` |
| 2245-G | The distance-4 excess is one published statistic. | Collect every 2026 recount. | **Three withdrawals, three survivors.** trapperl 2026-09-15: z 4.04 → 3.65, tails 9/17 gone; allthemalware 2026-09-28: 26 → 11 dedup, p = 0.16, "duplication artifact", test RETIRED; Korean report (F2229-40): 26 → 16, p = 0.13. All agree the raw claim overstates; they disagree on what survives. | `results/gather_2245_20261202/REPOS.md`; `notes/gather/GATHER_2229.md:311` |
| 2245-H | The swap bound our near-class work inherits is Lymm's ≤5. | Read the export's same-week documents. | **Slid 5 → 4 → 1 in one week**: 2026-07-08 "~5 transpositions" → 2026-07-11 "P(zero events) < 1/300 for k ≥ 2 … at the one-top-swap minimum (sharpens ≤4)" → 2026-07-11 construction: 3 swaps 231 and 5 swaps 210 shared-run chars against 266 real, never reached. | `notes/gather/GATHER_2245.md` F2245-23; `docs/Construction search — session 2026-07-11.md` at `6dfd9022` |
| 2245-I | Our "no adjacent repeats" fact is the community's no-double claim. | Compare units and carriers. | **Different units.** The wikis and 2026 tools count **trigrams** in ASCII+32 ("0/1027 adjacent-equal trigrams, p ≈ 2.0e-4", 2026-06-24); `EYE_FACTS` fact 2 counts single glyphs, and no carrier states the glyph version. | `notes/gather/GATHER_2245.md` F2245-19; `hansborr` CHANGELOG 2026-06-24 |
| 2245-J | The 0–84 range with doubles is a 2026 newcomer's finding. | Date the earliest carrier. | **2023-11-06** (`ComfyFish/eyetests`, horizontal alternating reading: "values between 0 and 84 with no gaps, and occasional double letters"), two years before the 2026-02-16 chat order; the chat episode was the first *withdrawal* of such an order, not the first such reading. | `notes/gather/GATHER_2245.md` F2245-16 area; `github.com/ComfyFish/eyetests` readme |
| 2245-K | The community record credits one transcription. | Count credits across carriers. | **Four**: Ninji + FuryForged's save (2021-03-25), RotBC + ToboterXP (2026-11-30), ngraham20 (2026-06-21), and "150 pairs match the decompiled immediates" (2026-06-24). No canonical attribution exists. | `notes/gather/GATHER_2245.md` F2245-24; `kylegrover/eyeyeye sources.html` |
| 2245-L | The export is a versioned corpus. | Read its commit list and its corpus document. | **Single commit** ("handover", 2026-10-14T14:02:46Z) of a corpus "built 2026-07-11", with **no reply field** in the export config and attachment URLs that expired in 10–22 h; nothing after 2026-07-12 can be cited from it. | `results/gather_2245_20261202/EXPORT_METADATA.md`; `docs/Discord export — corpus.md` |

Ideas, none run (full text in `notes/gather/GATHER_2245.md`, table I2245):

1. Date the first appearance of "83" as a label count across all carriers (1 h) — decides whether 83 is an observation or a reading product.
2. Audit every "~NN,000" count against its code (2 h) — the only cited number on the page fails by 19.9×.
3. Run I2219-3 (the 0–84 catalogue comparison) using ComfyFish's published arrays (2 h) — the row-bound carrier is now dated.
4. Count citations per structural claim on both wikis (1 h) — tests whether any wiki number has a measurement behind it.
5. Interlanguage diff of the Japanese path-based page against the English text at its date (1.5 h).

## Continuation sitting (still step 2245, lane 3)

The second sitting added the record's *aftermath*: the pages in other languages, the hoaxes, and
the 2026 claims. The note now holds 57 sources, 43 information items and 18 unrun ideas; the
counts recount from the tables and every new row names a source read on 2026-12-02.

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2245-M | The wiki text still evolves. | Diff every revision after 2024-12-15. | **Frozen.** The only later edits are `flex`→`Gallery` (2025-06-12, 2025-10-31) and the `[[ko:]]` (2026-05-13) and `[[ja:]]` (2026-10-09) links; today 12,080 chars. | `notes/gather/GATHER_2245.md` F2245-26; `CONTINUATION.md` |
| 2245-N | The "Deck Cipher / Message Starts" reading lives on the wiki (as a 2026-12-01 log states). | Count `deck` in all 60 wiki.gg bodies; search both wikis. | **Never.** 0/60 bodies, 0 Fandom, 0 search hits for `deck cipher` and `"message starts"`; the 41 `deck` hits are spell and perk pages. | F2245-29; `CONTINUATION.md` |
| 2245-O | The record's "solved" claims are rare and recent. | Enumerate r/noita 2022 and 2026 by title; read each claim's thread. | **One is a 2022 Rickroll** (1,064 score, 96 comments, `dQw4w9WgXcQ`) and the 2026 set fell within days: "42", a never-opened hash commitment, and a Hermetic partial plaintext met with "assume fake/hallucinated" and a Gutenberg null. | F2245-31, F2245-36 |
| 2245-P | Lymm's pattern entered the wiki after Lymm's tool. | Date `lymm`/`alignment` in the revision bodies; date the tool. | **Reversed.** Both enter 2023-01-05T00:40:59Z; the tool is 2024-01-18. | F2245-30; `github.com/chillie-ilya/lymms-binoculars-web` |
| 2245-Q | Distance-4 is a three-way disagreement. | Add any 2026 recount not yet read. | **Four** now: 26 raw; 11 dedup (p=0.16); 16 inside copies (p=0.13); 17 raw / 9.7 normalised, z 1.35–2.3, "mostly a counting artefact" (2026-11-08). | F2245-39; `EtienneMarec/NoitaEyeMessageResearch` REPORT §5.1 |

Ideas added by the continuation (unrun, full text in the note): first date for "83" outside the
wiki (2 h); locate the "Deck Cipher" text the Korean log cites (1.5 h); track the four 2026
solution claims for a method disclosure (1 h); compare the 2022 PAM5 challenge with its 2024
restatement (45 min); tabulate the four translation-based claims for word-level alignment (2 h);
date the "Alignments and Lymm's Patterns" section against the tool (1.5 h).
