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
the 2026 claims. At that point the note held 57 sources, 43 information items and 18 unrun ideas; the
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

## Third sitting (still step 2245, lane 3)

The third sitting found the carrier the first two never reached: **Lymm's own GitHub wiki**
(`Lymm37/eye-messages.wiki`, created 2025-11-03, 55 pages, 152 commits, all by one author), which
is the "wiki Deck Cipher / Message Starts" that a 2026-12-01 research log cites — so the deck
model's public text dates to 2025-11-04, and neither English wiki ever carried it. That wiki has
zero withdrawal commits and an empty `Timeline` page, disagrees with itself on the affine ruling,
and its author's 2026-07-06 review supplies the record's largest qualification (contiguity was not
pre-registered; "~83 internal states" superseded; the base permutation is unknown for the eyes).
The note now holds **71 sources, 56 information items and 22 unrun ideas**, all recounting from the
tables, and nothing readable appeared.

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2245-R | The "Deck Cipher / Message Starts" text is a wiki.gg section. | Clone and date the wiki the community repository calls "Lymm's wiki". | **It is Lymm's GitHub wiki**, created 2025-11-03; `Deck Cipher` 2025-11-04 22:21 −0800, `Message Starts` the same day, 152 commits all by Lymm. | F2245-44; `results/gather_2245_20261202/THIRD.md` |
| 2245-S | A wiki with 152 commits records its own corrections. | Grep every commit message; read `Timeline`. | **No.** 0 of 152 say remove/fix/correct/retract; `Timeline` has said "I'll fill this out later" since 2025-11-04. | F2245-45 |
| 2245-T | The community holds one affine verdict. | Read both AGL pages of that wiki. | **Two**: "tentatively ruled out … last 3 messages" (2025-12-22) and "have not been completely ruled out" (2025-11-04); the 2026-06-26 "exhaustively excluded" is a later act. | F2245-46; `agl-exclusion.md` §2 |
| 2245-U | The 0–82 contiguity argument stands as published. | Compare the wiki's 2025-11-04 sentence with its author's 2026-07-06 review. | **Qualified**: "not a pre-registered validation criterion … carries a post-hoc selection effect"; the wiki text was never edited. | F2245-47; `lymm-feedback-2026-07-06.md` §2 |
| 2245-V | The "~83 internal states" inference is current. | Same review, §7. | **Superseded** (S₈₃-scale state space); wiki.gg still carries the 2023 line, and the review also retires the "symbol-to-meaning" framing and flags the unknown base permutation. | F2245-48 |
| 2245-W | The wiki's figures are contemporary with its text. | Read `imageinfo` for the four figures. | **The glyph image is 2021-10-18** (StrangeBirdRaevenant); the five-orientation figure is 2022-12-30T18:55:58Z, **57 minutes before** the text. | F2245-49 |
| 2245-X | Edit wars produce page protection somewhere. | `logevents`, both hosts, all types. | **Zero log entries ever** on either host; reverts were editorial only. | F2245-50 |
| 2245-Y | Wikipedia carries the puzzle in a dated place. | Sample the Noita article; read the `List of ciphertexts` window. | **2024-12-20T19:46:30Z** for the "Secrets" section; the list row was added 2025-08-18T00:32:35Z, reverted 01:42:53Z for a link, restored 06:33:10Z. | F2245-51 |
| 2245-Z | Solution claims are a Reddit phenomenon. | Read a Steam thread and two Hacker News items. | **Three carriers**: Steam 2024-09-20 ("pics or it didn't happen" same day); HN 2022-12-10 and 2026-11-29T22:04Z (0 comments each). | F2245-52 |
| 2245-AA | The first public sighting is 2021. | Enumerate r/noita 2021 by title; read the linked earlier thread. | **2020-12-21** (`khcgwz`, 90 score), linked by the 2021-01-25 thread; the 2021 H2 window has no message post. | F2245-53 |
| 2245-AB | The Fandom article is only a duplicate. | Read its 2023-05-20 body. | It carries the **method-or-nothing rule** ("should not be believed") from that date — a policy the Steam thread was dismissed with. | F2245-54 |
| 2245-AC | The property list is stable. | Count items across carriers. | **Nine** (wiki.gg/Toboter 2023-07-19), **ten** (Lymm 2025-11-04), **eight** (our 2023 snapshot); the no-double unit is explicitly the trigram. | F2245-55 |
| 2245-AD | The mystery page's eye sentence is current. | Read its 22 revisions. | It is **2023-10-15**; the newest edit (2026-11-18) documents the game's own Rickroll QR and a live cipher-like HTML comment — a solved-into-a-joke precedent. | F2245-56 |

Ideas added by the third sitting (unrun): first use of "deck cipher" outside Lymm's wiki (1 h);
whether the 2026-07-06 corrections ever reached a wiki (45 min); a four-carrier solution-claim
latency table (2 h); the reverted `List of ciphertexts` row diff (45 min).

## Fourth sitting (still step 2245, lane 3, 2026-12-02 06:58–07:14)

This sitting read the record's **early tooling and its late small carriers**: four 2021 repositories
cloned and dated from their own commit logs, the canonical document's live and exported copies, the
2023 r/noita year (never enumerated before), the Steam guide, and the wiki's smallest pages. The
canonical document is a living text — both copies carry The_Duck1's trigram section under a header
that still says 2021-03-25 — the trigram tooling runs from 2021-04-22, and the autokey/isomorph
programme is dated 2021-11-25 to 12-20, ending with "Cicada 3301 isomorph analysis (not
significant)". The note now holds **86 sources, 69 information items and 28 unrun ideas**, all
recounting from the tables, and nothing readable appeared.

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2245-AE | The 2021-03-25 document has no trigram or 83. | Read the live Google Doc and the export copy side by side. | **Wrong for both copies**: each carries "Possible decoding methods → Trigrams", The_Duck1's attribution and "83 unique results (out of a possible 125)", under a header dated 2021-03-25; the claim holds only before 2021-02-09. | F2245-57 (corrects F2245-1); `docs/Noita Eye Glyph Messages.md` |
| 2245-AF | The wiki text is the first trigram carrier. | Date the early trigram tools. | **Tooling is 20 months earlier**: generator 2021-04-22 (Luucid), four-way reader 2021-07-14 (SirCapybar), row "weave" 2021-10-12 (ngraham20); the wiki sentence is 2022-12-30. | F2245-58 |
| 2245-AG | The autokey/isomorph work starts with the 2025 wiki. | Read codewarrior0's repository log. | **2021-11-25 → 12-20**: autokey superimposition, autokey decryption, polyalphabetic positionality, then "Cicada 3301 isomorph analysis (not significant)". | F2245-59 |
| 2245-AH | Search-based attacks are a 2026 development. | Read ngraham20's 78-commit log. | **2021-10**: chi-square on multigrams, "added doubles to chi squared", and "ga works, but doesn't help" (2021-10-29) for a genetic algorithm. | F2245-60 |
| 2245-AI | The 0–82 argument was first made on the wiki. | Read Capybar#6875's journal, public with the repo on 2021-07-17. | The argument and its own reversal are there ("very unlikely to be a coincidence"; "I decided against reordering the trigrams"), with the diamond cipher "nowhere". | F2245-61 |
| 2245-AJ | The record's claims only became fast-moving in 2026. | Enumerate and read the 2023 posts. | **2023 has the same shape**: a 163-score menu-scroll "discovery" was called a UI bug within the hour; ChatGPT help met same-day scepticism; the 83-of-125 summary crossed to r/Decoders on 2023-01-22 with 0 replies. | F2245-62, F2245-64 area |
| 2245-AK | The wiki records the mod-suppression fact when players learn it. | Date `Mod Restrictions` and its eye item. | **2025-02-26T00:00:54Z**, 21 months after the 2023-05-05 Reddit observation; the page existed from 2024-03-25 with no eye text. | F2245-67 |
| 2245-AL | The Wikipedia list row had an earlier insertion that was reverted. | Read the last pre-2025-08-18 revision. | **No insertion before 2025-08-18**: 2024-05-23, 2025-05-25, 2025-07-03 all lack "Noita"; the whole episode is one day. | F2245-65 |
| 2245-AM | Platform carriers are Reddit and Wikipedia. | Read a Steam guide and the 2026 puzzle catalogue. | A Steam guide (posted 2024-07-03) calls the eyes "the biggest unsolved mystery" and routes to Discord; a 2026 catalogue still edits itself, newest "decouple Pyry conditions" (2026-11-11). | F2245-68, F2245-69 |

Ideas added by the fourth sitting (unrun): date each trigram generator against The_Duck1's wrapping
order (1.5 h); read the doc's 2021-02-09 capture to date the "83 unique" sentence (45 min); compare
the 2021 autokey/isomorph scripts with the 2025 wiki pages (2 h); trace the first search-based
negative into the 2026 AGL closure (1 h); audit the 2023 claims for firstness (1.5 h); tabulate the
"Pyry conditions" count and the 2026-11-11 decoupling (1 h).

## Fifth sitting (still step 2245, lane 3, 2026-12-02 07:16–07:23)

This sitting read the **silences** in the record: the talk pages of the pages that carry the
pairing claim and the rune key, the two creators' earliest revisions (both hosts), the surviving
forum threads' comment counts, and one February 2026 private repository that stops mid-investigation.
The pairing claim turns out to be older than either Eye page and to name its source ("details from
Mich and Metal and others in discord", 2021-03-22), no wiki talk page has ever discussed a
structural claim, and two numbers that circulate (the "57/100" key score and the 26/37 operation
tables) are disclaimed by the person who published them. The note now holds **94 sources, 75
information items and 31 unrun ideas**, all recounting from the tables; nothing readable appeared.

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2245-AN | The "two secrets" pairing starts on the Eye page. | Read the Fandom `Cauldron Room` creation revision. | **It starts 13 days earlier**: created 2021-03-22T04:24:09Z by Quiddity-wp with the Eye Messages named, summary "details from Mich and Metal and others in discord"; the Eye page's 1,149-char creation (2021-04-04T20:47:37Z) mirrors it and already lists all nine coordinates for seed 1249563923. | F2245-70; S2245-91 |
| 2245-AO | Wiki talk pages are where claims get challenged. | Probe both hosts' talk pages for the eyes. | **Never used**: Fandom `Talk:Eye Messages` never created; `Talk:Eye` and `Talk:Mysteries and Oddities` never created; wiki.gg `Talk:Eye Messages` one typographic post (2026-07-22); `Talk:Cauldron Room` one (2026-11-28); `Talk:Game Lore` two (2020-07-11, 2021-09-22), neither naming the eyes. | F2245-71; S2245-87, S2245-88 |
| 2245-AP | The Fandom article is anonymous. | Read its 31-revision list and creation body. | **One author, 2023-05-20**: `FortunesFavored01` (8,197 chars), whose repository starts 2023-04-22; before it a 2021-10-29 anonymous progress-doc link and a 2023-03-03 `Wikiggdirect` insert (fork advertising) reverted 2023-03-09. | F2245-72; S2245-91 |
| 2245-AQ | The 26/37-operation witnesses have a recorded author. | Read the 2026-11-30 disclaimer wording. | **No author**: "the 26/37 tables were supplied by the community; their authorship and original construction procedure are not established"; and "57/100" is "a score against our older anchor template, not an isomorph count" (2/42 default groups, 4/100 cores). | F2245-73; S2245-92 |
| 2245-AR | A February 2026 investigation left a conclusion. | Read the plans, the 64-file experiment list and the commit log. | **It stops silently**: three commits (2026-02-04 → 02-09); bins lift Jaccard 0.478 → 0.544/0.567 but "reduce coverage" (86/19); same-day pivot to digits (98/53, 110/51; baseline 114/24); no closing note. | F2245-75; S2245-94 |

Ideas added by the fifth sitting (unrun): date the removal of Macuyiko's root README (20 min);
sweep the nine backlink pages' talk histories for structural challenges (30 min); extract every
coverage/accuracy pair from the 64 February experiment files and test the four plans' headline
numbers against the files they cite (60 min, read-only).
