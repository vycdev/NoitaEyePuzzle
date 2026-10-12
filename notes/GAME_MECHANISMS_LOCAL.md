# Local game mechanisms — October 10, 2026

Status: completed bounded source-location pass; no Eye decoding rule found.
Two of the three LOCAL questions in [the triage](UNCLEAR_TRIAGE.md) now have
their named source gap resolved. Their relation to the Eyes remains NEEDS_RULE.
The LC/AP generator remains locally unlocated. No download or Steam login is
needed for these conclusions.

## Inputs and scope

Read-only source inspection by the existing developer-source agent. Root
records the receipt; no source code was executed, no game was launched, and
no new Eye experiment, null test or research-map node was added. This pass used
AGENTS.md, SOLVE_GOAL.md, IDEAS.md, UNCLEAR_TRIAGE.md, LORE_CLUES.md,
the S04 INPUTS receipt, the guarded `wak_index` definition, and the exact
October archive below. Payload access was limited to the three named gameplay
members and the twenty alchemy-name members listed here. Linked/inherited
files, localization and native binaries were not followed.
The 23 unique archive members total 354,864 bytes.

Archive: `results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak`.
Observed 34,614,072 bytes and 12,144 validated index entries; recorded full SHA
`4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f`
was reused, not recomputed. The 654,784-byte header/index was hashed in this pass:
`a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83`.
The original S04 INPUTS receipt is 43,116 bytes, SHA
`61b4707d41d93099284fcdc6333a8b4d81ade51f64c8204de2f661dc6f8676a0`.

## Spell decks: source gap resolved, Eye rule still missing

- `data/scripts/gun/gun.lua`: 14,799 bytes, SHA
  `706b18e8fdf3c6ad2441560690168143babaee058a6ea9d54bfddd141dfc2fbf`.
- `data/scripts/gun/gun_actions.lua`: 282,703 bytes, SHA
  `0d6a49a54a0a74bb747fc9ed22d861a15319facc04abdfb21dd196364aa20f4c`.

The clear operation resets deck, hand and discard. Adding a named action
clones it and assigns its current deck index. A nonshuffling deck is sorted
by that index. The shuffling branch seeds with the current frame number in
both seed arguments, repeatedly draws `Random(1,i)`, removes the chosen card
from the remaining deck and appends it to a new deck. This is removal sampling.

Draws remove the front card. Insufficient mana and exhausted-use cards go to
discard; playable cards enter the hand and run their action. Hand/discard
transfers preserve their traversal order, subject to use/permanent-card and
reload rules. Actions can recursively draw and mutate deck or discard.

Native callers supply the gun configuration and inventory order. The Lua
does not establish their values, the native RNG algorithm or a relation
between frame/seed/card inputs and the Eye messages. The exact requested
`gun_config.lua` member was absent; generated/config imports were not opened.
No individual programmer is credited by this source inspection.

The completed CRC/game-seeded autokey trial uses a **Fisher–Yates** key expansion,
not this removal-sampling spell branch. Its guessed CRC-to-seed rule and
October sampler identity stay unverified; this later source observation does
not change the executed experiment or authenticate it as the game's cipher.

## Sampo: path gap resolved, Eye rule still missing

`data/entities/animals/boss_centipede/sampo_init.lua`: 824 bytes, SHA
`66dda18274d21990cd08d040c3c46b57efbe818303695e09790fd1830c598eb2`.
Lines 3–11 clamp the run's orb count to 0..13 and append the decimal result
to the item-name and item-description localization prefixes. This establishes
fourteen ordered keys. Final localized names were not reconstructed and no
83-symbol book, cipher ordering or Eye progression follows from this selector.

## LC/AP: bounded location check remains inconclusive

The declared filename selector casefolds basenames containing `alchem`,
`precursor` or `concoction`, restricted to Lua/XML/TXT. It found 25 members,
59,992 bytes: all matched `alchem`; none matched the other two words. Before
opening payloads, the bounded pass selected all five Lua members and the first
fifteen XML members in archive order, capped at twenty files and 1 MiB.

| Selected member | Bytes |
| --- | ---: |
| data/scripts/animals/enlightened_alchemist_init.lua | 3929 |
| data/scripts/animals/failed_alchemist_b_death.lua | 411 |
| data/scripts/biomes/alchemist_secret.lua | 1201 |
| data/scripts/buildings/failed_alchemist_orb.lua | 464 |
| data/scripts/buildings/failed_alchemist_orb_death.lua | 744 |
| data/biome/alchemist_secret.xml | 4176 |
| data/buildings_gfx/failed_alchemist_orb.xml | 347 |
| data/enemies_gfx/alchemist.xml | 6638 |
| data/enemies_gfx/enlightened_alchemist.xml | 2061 |
| data/enemies_gfx/failed_alchemist.xml | 3721 |
| data/enemies_gfx/failed_alchemist_b.xml | 1330 |
| data/entities/animals/alchemist.xml | 3092 |
| data/entities/animals/enlightened_alchemist.xml | 3370 |
| data/entities/animals/failed_alchemist.xml | 3199 |
| data/entities/animals/failed_alchemist_b.xml | 5354 |
| data/entities/animals/boss_alchemist/boss_alchemist.xml | 5804 |
| data/entities/animals/boss_alchemist/boss_alchemist_sprite.xml | 2076 |
| data/entities/animals/boss_alchemist/enlightened_alchemist_boss.xml | 2086 |
| data/entities/animals/crypt/enlightened_alchemist.xml | 3341 |
| data/entities/animals/crypt/failed_alchemist.xml | 3194 |

These twenty payloads total 56,538 bytes. Their raw concatenation in the
listed archive order, without separators, has SHA
`5bd6be2401709e07db1b4d43ada3f6a7dac258a5c046acbfe0c6b88994a6e0ea`.
The Lua files concern enemies, deaths, an orb and biome spawning; XML members
are biome, sprite, animal and related assets. No LC/AP generator or literal
`precursor`/`concoction` was found in this selection. Six XML members failed
strict parsing; unchanged text was inspected and errors were retained.

| Strict XML parse failure | Error |
| --- | --- |
| data/entities/animals/alchemist.xml | invalid token, line 22 column 3 |
| data/entities/animals/enlightened_alchemist.xml | duplicate attribute, line 22 column 3 |
| data/entities/animals/failed_alchemist.xml | duplicate attribute, line 59 column 3 |
| data/entities/animals/boss_alchemist/boss_alchemist.xml | duplicate attribute, line 22 column 3 |
| data/entities/animals/crypt/enlightened_alchemist.xml | duplicate attribute, line 22 column 3 |
| data/entities/animals/crypt/failed_alchemist.xml | duplicate attribute, line 59 column 3 |

Uninspected candidates: `data/entities/buildings/failed_alchemist_orb.xml`
and four `data/particles/enlightened_alchemist_halo_{dark,elec,fire,light}.xml`
members. They were not replaced with output-selected candidates. Linked bases
and native code remain outside scope. This establishes neither archive-wide
absence nor native implementation of the recipe generator.

The remaining LOCAL question is source location, followed by a separate
Eye-to-recipe rule if a generator is found. No gameplay recording or another
download is currently evidenced as necessary.

### October 11 completion of the five capped XML assets

The [source-only receipt](../results/source_remaining_alchemy_20261011/RESULT.json)
and [portable locator](../scripts/local_alchemy_locator_completion.py) record
the exact five names above before payload access. Their3,454 bytes were read
without following any links. All five parse strictly; no `precursor`,
`concoction` or `lively` literal occurs. The orb entity defines its sprite,
hitbox, damage, particles, audio and the two already-known orb Lua links.
The other four XMLs are single-frame42×38 halo sprite definitions.

The filename-selected25 alchemy assets are therefore fully covered:
59,992 bytes total, with the six earlier strict XML errors retained. This
continuation did not rerun or repair the earlier20-file pass. It read0 Eye
inputs, executed0 cipher trials and ran no game/downloaded source.
All five extracted payloads and the executed script are ignored with committed
size/SHA manifests. The inherited full archive SHA was not recomputed; the
complete header/index pin and selected raw bytes were checked.

The LC/AP generator remains locally unlocated. Completing these five names
does not prove archive-wide absence or native implementation; linked bases,
other filenames and native code remain outside this source check. No necessary
recording, login or additional download has been evidenced.

### October 11 literal dependency continuation

The [linked source receipt](../results/tier1_alchemy_linked_locator_20261011/RESULT.json),
[semantic findings](../results/tier1_alchemy_linked_locator_20261011/FINDINGS.md)
and [portable locator](../scripts/tier1_alchemy_linked_locator.py) extend the
bounded scope by69 text members/183,035 bytes, additional to the25 alchemy-name
members. Each exact target and originating source line was recorded before
access. Previously covered roots were reopened only for dependency extraction;
their content audit was not repeated. No game/Lua/native code was executed.

The direct chain reaches potion_aggressive.lua and potion.xml:46 -> potion.lua.
The aggressive initializer chooses among14 material entries. The ordinary
initializer chooses ready-made contents from11 standard/12 magic entries,
with rare regeneration-liquid/purifying-powder identifiers, storage/date
overrides and a1000-unit fill. This selects finished materials, not the
ingredients or recipes that produce them. Its sole exact import, utilities.lua,
was already followed. Neither this observation nor its NOTE(Petri) override
comment establishes LC/AP authorship, native RNG identity or an Eye relation.

The initial80-member boundary stopped the next whole frontier before access.
The authorized direct potion dependency brought coverage from68 to69;53
unrelated third-layer text targets/122,664 bytes remain unexamined. Two dynamic
paths, the incomplete nightmare-override path, image links, unlinked files,
native code and May/current payloads remain outside scope. Five new strict XML
errors were retained alongside the six historical errors; no repairs were made.

**UNCLEAR:** the LC/AP ingredient generator remains unlocated, with no absence
or native-implementation claim. This continuation adds0 Eye inputs/0 cipher
trials.73 ignored artifacts have size/SHA manifests; the receipt preserves both
payload-execution source revisions and the later finalization-only portability
correction. That correction reread no payload. The five portable regeneration
commands reproduce source extraction; semantic read credit requires inspection.
No recording, login, new download or external post was needed.

## Tablet key sources — October 11 continuation

The [source-only receipt](../results/tier1_final_tablet_keys_20261011/RESULT.json)
rechecked the complete October index before reading sixteen named book entity
XMLs. They contain 64 title/description reference occurrences pointing to 28
distinct localization keys. The October archive has no translation-named
member or `data/translations/common.csv`; its final wording remains unlocated.
No linked script, sprite, executable or runtime payload was inspected.

The exact current CSV already pinned by A18 resolves all 28 keys in its English
column. Its 28 normalized whole fields are distinct from the original 1,176
literal keys; there is no Finnish column. These are **current local English
strings with October XML reference provenance**, not authenticated October
wording. Fifteen fit the unchanged complete82 inventory. Thirteen descriptions
retain 78 literal backslash+n sequences, with no other backslash form.

A separate [text-key packet](../results/tier1_tablet_localization_keys_20261011/RESULT.json)
declares one hypothesis: replace those literal backslash+n sequences with line
breaks before the existing NFC/uppercase/whitespace normalization. It makes no
claim about the game's runtime escape handling. All resulting fields fit the
inventory; three descriptions exactly duplicate prior draft keys K1169, K0989
and K1088 and are skipped, leaving 25 new normalized keys. Whole fields stay
whole: no word tokens, field concatenations or offset choices were added.
The raw packet and its origin/escape receipts remain unchanged.

Both preparation steps read zero Eye inputs and execute zero cipher trials;
READY means usable source material, not SIGNAL. Scripts, named source pins and
portable regeneration commands are linked by those receipts. No new download,
Steam login, game execution or external post was required. These strings add
key candidates without establishing a preferred developer cipher style.

## October12 loose-localization locator

The [exact administrative locator](OCTOBER_LOCALIZATION_ACCESS_20261012.md)
documents manifest2326595580679356504's October15,2020 lineage; the receipt
explicitly leaves manifest-signature verification false. Its three-file cache
does not contain the exact proposed loose common.csv sibling. No full-depot
absence claim, new localization payload read or new download follows.

The user's93-character finding rules out the current English localization
file as an exactly83 alphabet; its phrases remain eligible cribs when labeled
current/unverified-October. Existing SOC wording retains that limit. No new
crib packet was prepared, and no source/cipher preference was inferred.

## October12 source-defined Sampo descriptions

The [completed bounded source packet](SAMPO_DESCRIPTION_CRIBS_20261012.md)
verifies the October selector's $itemdesc_mcguffin_ prefix and0..13 range, then
reads only those exact current English declarations. All14 match once;0..12
say "This has been said to complete the Work" and13 says "You have completed
the Work". Current wording is unverified-October. Names and out-of-selector
14/33 fields were not substituted. No individual author/cipher-style claim.

Original/uppercase variants produce8 new group-prefix hypotheses (48 duplicate
origins retained). The fixed30 inventories remain unchanged. The one new
body-reset Hutton/Sampo test rejects all112 eligible prefixes; no plaintext
or relationship between Sampo and Eyes is established.
