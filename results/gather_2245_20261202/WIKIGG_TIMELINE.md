# Step 2245 receipts — wiki.gg `Eye Messages` revision timeline

Read 2026-12-02 05:28–05:55 UTC through `noita.wiki.gg/api.php` (`prop=revisions`,
`rvprop=ids|timestamp|user|comment|size|content`), 60 revisions, two requests of 50 + 10.
Revision list as read: `WIKIGG_REVISIONS.tsv`. Claims tested by grepping the stored text of
all 60 revision bodies; "first" and "last" below are first/last revision that contains the
phrase (a phrase present from revision A to the page end means "still says it").

| date (UTC) | rev | editor | what changed | still on page? |
| --- | --- | --- | --- | --- |
| 2021-04-04 20:47 | 21490 | Quiddity-wp | page created from FuryForged's video; no glyph claim at all, only "All information below is from FuryForged's video description" and links | removed 2022-12-30 |
| 2021-10-29 20:00–20:05 | 21498–21500 | IP 84.145.99.176 | adds the "All progress" Google-Doc link; "All progress"→"A lot of progress" | yes (link moved) |
| 2022-08-14 09:07 | 21505 | IP 122.148.144.148 | first "Location": **9 messages, 4 West + 5 East, each with a counterpart "with one exception that has no western counterpart"**, spawn only after reaching a parallel world, suppress if mods ever on | yes |
| 2022-12-30 19:51–20:26 | 30255–30258 | Gonzo | 19:52 "Message Structure": **five orientations**, "**26** glyphs at most in each row", offset rows, "count divisible by three"; then 20:26 the same evening adds **trigrams**, base-5 000–444 and the base-10 range "**1–125**" | 26 → 39 on 2023-01-05 |
| 2023-01-04 18:45 | 30625 | Gonzo | restates the base-5 text, "1–125" unchanged | superseded next day |
| 2023-01-05 00:40 | 30630 | Gonzo | **"Pyry's Conditions": eight numbered requirements**, incl. "complete absence of double trigrams"; Toboter's three conclusions; CodeWarrior0's nine bullets incl. "**No ciphertext letter appears twice in a row**" and "**Ciphertext letters appear twice at a distance of 4, at nearly double the expected rate**"; letter set written as "**1-83**" | 8 conditions; distance-4 and no-double lines unchanged to 2026-10-09 |
| 2023-01-05 19:00 | 30634 | Gonzo | same-day correction: "26"→"**39**" twice; "**1-83**"→"**0-82**"; base-10 range "1-125"→"**0-124**" | yes |
| 2023-01-09 18:11 | 30969 | Gonzo | adds **Pyry's autokey Alberti demonstration** ("rings rotate by an amount that depends on the previous plaintext character", isomorph pattern `a.....ba.b`, plaintext not on word boundaries) | yes |
| 2023-01-16 18:00 | 31675 | Gonzo | adds the improbability argument **`(83/125)^1036 = 5.8362007929568295·10^-185`** and Xeoran's sand analogy ("pick the same grain 11 times") | yes |
| 2023-01-16 22:15 | 31681 | Vexx32 | rework; adds spawn-background claim "**only spawn in locations which have the background: background_cave_02.png**"; moves Location above Message Structure | yes |
| 2023-01-25 22:58 | 32284 | Gonzo | adds "user Toboter wrote a script that tested **~86,000** reading order possibilities and found no other …", **without a link**, and changes "two secrets"→"two major secrets" the same day (32274, DexterCD) | yes |
| 2023-05-02 17:27 | 43200 | Gonzo | links Toboter's script `github.com/ToboterXP/EyeGlyphs` for that claim (the repository was created that afternoon) | yes |
| 2023-07-19 16:44 | 47287 | Gonzo | "changes based on Toboter's doc changes/recent observations": adds the **ninth** condition ("All isomorphs that aren't part of shared sections have different trigram sequences, and also never share the same trigram value at the same relative position") and Toboter's **internal-state inference** ("no fewer than 20 … probably at least around 88, so it is likely 83 internal states") | yes |
| 2024-05-22 23:51 | 62732 | DJMoffinz | adds the #silmä-introduction channel link | yes |
| 2024-12-15 18:55 | 70360 | Gonzo | "**Chillie found a thing!**": rewrites the spawn condition to per-side, per-session ("resets when the player closes the game"); last substantive technical edit | yes |
| 2025-10-31, 2026-05-13, 2026-10-09 | 79861, 84130, 85553 | ZZStoner, Tensama0415, Nsfisis | gallery reformat, `[[ko:]]`, `[[ja:]]` interwiki links only | yes |

Dated negatives from the same read:

- No dedicated glyph, alphabet or trigram article exists on wiki.gg: `Trigram` and
  `Eye glyph` are missing pages, `Glyph` and `Alphabet` redirect to `Game Lore`, and the
  only near page is a disambiguation `Eye` (created 2024-05-06 by Heinermann, 2 revisions).
- `Talk:Eye Messages` has exactly one revision (2026-07-22, Dmide), a note that the glyphs
  resemble the Cyrillic Multiocular O; no structural claim was ever raised on it.
- The page carries no citation for the "~86,000" figure; the figure itself entered on
  **2023-01-25T22:58:26Z** (rev 32284, Gonzo) three months before the script link
  (2023-05-02). The linked script's own loop nest is 3!·3!·5! = **4,320** orderings
  (*arithmetic*, from `archive/eyeGlyphs-trigram order bruteforce.py`).
- **The page's own two counts reconcile, and the third does not.** The page states "**36**
  possible standard reading orders" (said since 2022-12-30 20:26) and "~86,000" tested.
  The script's space is the 36 triangle orientations times the 5! glyph relabellings:
  36 · 120 = **4,320** exactly (*arithmetic*). 86,000 is ≈19.9× that; no published loop,
  formula or date explains it, and the page gives none.

## Two corrections to our own record, from the revision bodies

1. **F2215-72** dates the wiki's technical turn to revision 30630 (2023-01-05): "the word
   *trigram* does not occur in the page at all until revision 30630". It does: revision
   **30258, 2022-12-30T20:26:54Z**, Gonzo, 34 minutes after the section was created, has
   `trigram` ×4, `base5` ×1 and "1-125". The earlier sample in that row used 30255/30256,
   which are the two revisions immediately before it.
2. **F2215-70** says the "26 glyphs per row" bound was corrected "eleven days later, in
   Vexx32's rework" (31681, 2023-01-16). It was corrected **2023-01-05T19:00:30Z by Gonzo
   (rev 30634)**, about 23 hours after it was written, in the same edit that changed
   "1-83" to "0-82" and "1-125" to "0-124". Vexx32's rework is ten days later and only
   keeps 39.
