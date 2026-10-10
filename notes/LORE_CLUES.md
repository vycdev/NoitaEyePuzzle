# Lore and authored design clues

October 10, 2026 source screen: **UNCLEAR**, with **0 Eye transformations,
0 null comparisons and 0 SIGNAL claims**. These are bounded candidates for
the idea ledger, not cipher constraints. No external posts or game execution.

## Exact October assets

All paths below are archive members of the pinned October WAK:
`results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak`.
SHA-256 `4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f`;
34,614,072 bytes, 12,144 members. Individual asset authoring dates are unknown.

| Clue | Exact source | Finding and testable use |
| --- | --- | --- |
| Kolmisilmä: three/eight | `data/entities/animals/boss_centipede/body.png`, `body.xml` | Direct sprite inspection: eight total socket-like patches, three magenta eyes and five dark patches; XML has 96×96 frames. No authored numbering or Eye mapping. Three of eight gives 56 combinations, and concatenating counts into 83 is an interpretation. |
| Authored tablet selections | `data/scripts/biomes/orbrooms/orb_plan.txt` | Shipped design plan assigns quotations to orb locations/spells and names Hermetic Museum, Philalethes and a [Turba Philosophorum transcription](https://archive.org/stream/turbaphilosophor00gratiala/turbaphilosophor00gratiala_djvu.txt). Orb order 7,3,0,1,4,10,8,9,6,5,2; unexplained pair 10479,16048. A concrete text-order candidate, not an Eye selector. |
| Material-triggered glyph texts | `data/scripts/biomes/orbrooms/orbroom_02.lua`, `orbroom_05.lua`, `orbroom_07.lua`, `orbroom_09.lua`, `orbroom_10.lua`, `orbroom_shared.lua` | Literal material/message links include blood→07_01, sand→07_03, slime→05_02 and chaotic polymorph→09_02. Room 10 uses oil on the left and radioactive liquid on the right. This shows designed environmental instructions. |
| Different glyph designs | `data/particles/image_emitters/orbrooms/07_01.png`, `data/buildings_gfx/runes.png` | Visually distinct. No complete alphabet transcription key found in the inspected archive members; book XML refers to localization keys. |
| Five-note Kantele secrets | `data/scripts/magic/kantele.lua` | Portal a/dis/e/g; bomb g/d/e/d; worm d/e/a/e/dis. Exactly five notes across these three motifs. Test all 120 direction/note assignments and the menu maximum against common-label controls. Alchemy uses other notes and alt_notes, outside this five-note screen. |
| Sampo names | `data/entities/animals/boss_centipede/sampo_init.lua` | Internal Sampo name; 14 ordered display-key slots selected by clamped orb count. Neither localized names nor an 83-character codebook follow from this alone. |

Selected asset SHA-256 hashes: body.png
`6f30a045a31ef93c29b6db83bebdd75ce566a91606bf8274247a13197a2f630a`;
orb_plan.txt `bfc5c909e541600b186baee1347c7c5b22dc9574ba17d71449e067d8a8def5a7`;
kantele.lua `510ab2555a65ab6497bada27947f92440465472b0628999c3ffa71e4a4fdf6a3`.

## External context and limits

- [Official Feast Update](https://nollagames.itch.io/noita/devlog/141630/noita-feast-update),
  April 28, 2020, names the boss and announces its rework. It does not explain
  the sockets as an Eye clue.
- [Nolla's AMA](https://www.reddit.com/r/Games/comments/d7cqjz), September 21,
  2019, identifies Noita as Finnish for witch. No verified statement selecting
  Kalevala as Eye plaintext was found.
- [Crawford's Kalevala](https://www.gutenberg.org/files/5186/5186-h/5186-h.htm),
  1888, Runo I, describes six golden eggs and a seventh iron egg. A community
  comparison involving three eggs does not match this edition.
- The [community runes page](https://noita.wiki.gg/wiki/Runes) distinguishes
  Finnish creation glyphs and common English/tablet glyphs. This is community
  decipherment, accessed October 10, not developer testimony or an Eye key.
- Arvi's [direct authorship post](https://forums.somethingawful.com/showthread.php?goto=post&postid=537966622#post537966622),
  February 23, 2024, describes independently added secrets and differing C++
  access. See [DEV_STATEMENTS.md](DEV_STATEMENTS.md); one common mechanism for
  all secrets is not established.
- The historical map already excludes strict 3×8 rune-coordinate packing
  into one trigram: 24 labels cannot cover the observed 83. Do not repeat it.
- [Nolla's official2019 devlog post](https://devlog.noitagame.com/post/188006360798/huge-thanks-to-all-of-you-for-your-support-and-the)
  uses five-bit integers1..26 to spell BACKGROUND. This is a concrete authored
  encoding example, but the post does not mention the Eyes. Attribution/date,
  source receipt and the missing zero rule are in [DEV_STATEMENTS.md](DEV_STATEMENTS.md).
- The same post's current embedded poster shows glyph-bearing stone panels;
  this is a plausible referent for BACKGROUND, with intended/historical context
  unverified. No Eye key or shared-secret mechanism follows from it.
- Purho's [original March 13, 2019 interview](https://www.gamedeveloper.com/game-platforms/road-to-the-igf-nolla-games-i-noita-i-)
  identifies Herringbone Wang Tiles as a world-generation tool. A65 checks only
  source-defined October template sets and orders; generation tooling alone
  is not an Eye instruction. Attribution/limits are in DEV_STATEMENTS.md.
