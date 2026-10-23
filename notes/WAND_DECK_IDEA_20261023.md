# The wand is the deck — October 23, 2026

**No readable Finnish or English and no complete valid Eye message resulted.**
The native deck machinery does not directly supply the83-symbol cipher. An
explicit draw-count sampler can reproduce the requested matching/diverging
pattern through reload resets, but this is a constructed compatibility example.
Its declared literal keys, and an additive wand-stream reading, all fail.

This owner/orchestrator-authorized Tier1 run began at13:57:58 UTC with a cap
of16:57:58 UTC. The finite research finished early; the remaining work is
receipt/documentation checks, commit, push and stop. See [scope](../results/wand_deck_idea_20261023/SCOPE.json),
[protocol](../results/wand_deck_idea_20261023/CIPHER_PROTOCOL.json),
[result](../results/wand_deck_idea_20261023/CIPHER_RESULT.json) and
[manifest](../results/wand_deck_idea_20261023/MANIFEST.json).
There was no game process, Steam login, login-dependent download, external post,
private-fixture access, unknown-key fit or original-key gate change/credit.
Selected game Lua ran only in a standalone headless interpreter with native
callbacks stubbed. All nine Eye messages were already exposed; nothing is
claimed as a fresh held-out prediction.

## Inventory and availability

Both complete local WAK indices were read, followed by gun/perk/item definitions,
their English translations and referenced icons. The archive hashes match the
previous artwork receipt: October2020 SHA256
4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f,
and installed SHA256
c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3.
The separately retrieved October common_new.csv matches its retained
1,011,269-byte/SHA2568400cf5323efce4b12ad4e9d1e8203ed838326f93cb3fac92b157f13479b9524
receipt. The installed common.csv is1,538,604 bytes. Neither CSV has a Finnish
column; Finnish item names below are literals preserved in the English column.
The historical depot signature and installed stock-build authenticity remain
unverified. [Source pins](../results/wand_deck_idea_20261023/SOURCES.json).

Evaluating the declaration tables, rather than counting text in comments,
gives307/422 active spells and75/106 active perks in October/installed data.
The available icons were inspected in ten primary contact sheets and three
secondary/disabled sheets, with close-ups. This covers729 primary icon
instances and176 extra images; all176 extras are byte-identical across builds.
Three obsolete commented references, fly_all.xml, duck_all.xml and sheep_all.xml,
are absent in each archive and cannot be inspected there. They are not active
spell icons. [Inventory and decisions](../results/wand_deck_idea_20261023/INVENTORY.json).

Positions below are **one-based active gun_actions table positions**. Zero-based
positions and exact source-definition lines are retained in the inventory.
All spell icon filenames in this table have prefix data/ui_gfx/gun_actions/.

| Spell / ID | October position | Installed position | Type, October → installed | Icon / availability |
| --- | ---: | ---: | --- | --- |
| Freezing gaze / FREEZING_GAZE |73|93|PROJECTILE → PROJECTILE|freezing_gaze.png; active, fan of blue rays rather than an eyeball |
| All-seeing eye / X_RAY |249|341|UTILITY → UTILITY|x_ray.png; active, head with luminous eye band |
| Blood magic / BLOOD_MAGIC |148|195|MODIFIER → UTILITY|blood_magic.png; active, explicit eyeball and blood drops |
| Circle of seeing / TELEPATHY_FIELD |none|none|STATIC_PROJECTILE|telepathy_field.png; commented out in both versions |
| Blindness / BLINDNESS |none|none|MODIFIER|blindness.png; crossed eye outlines, commented out in both |
| Telepathy / TELEPATHY |none|none|OTHER|telepathy.png; eye-covered head, commented out in both |
| X-ray modifier / X_RAY_MODIFIER |none|none|MODIFIER|x_ray.png; commented out in both |

Circle of Seeing therefore cannot be placed in a normal unmodified wand from
these action tables. Its name/description and artwork survive as unused assets.
Blood Magic is an additional eye-icon spell even though its name/description
contains no eye word. The three active named/core-eye icons are byte-identical
between the two game versions. Freezing Gaze's projectile implementation changes
from one projectile call to twelve beam calls; that remains **one card action**.

The full [icon table](../results/wand_deck_idea_20261023/ICON_ROWS.md) lists every
reviewed eye/face/socket candidate with ID, English name, position, type and
exact file. Beyond the core eye art, definite active creature faces/skull sockets
occur on EXPLODING_DEER, PIERCING_SHOT, NECROMANCY, POLYMORPH_FIELD, TINY_GHOST
and ADD_DEATH_TRIGGER in both versions. Installed additions are EXPLODING_DUCKS,
MASS_POLYMORPH, VACUUM_ENTITIES, HITFX_PETRIFY, CURSE and the four
CURSE_WITHER_* spells. This gives8/17 definite active eye/face/socket icons,
without treating ordinary creature eyes as special cipher clues. Commented
SKULL, DAMAGE_FRIENDLY, POLYMORPH, DUCK, MISFIRE and MISFIRE_CRITICAL also show
faces/sockets. Fish and worm pixels remain explicitly ambiguous. Horizontal
Path's oval, Homing's reticle, flame crosses and orb stars are recorded rather
than silently assigned anatomical-eye meanings.

| Perk or item | October → installed status/order | Definition / icon |
| --- | --- | --- |
| All-Seeing Eye / REMOVE_FOG_OF_WAR |active perk19 →18|data/scripts/perks/perk_list.lua; data/ui_gfx/perk_icons/remove_fog_of_war.png and data/items_gfx/perks/remove_fog_of_war.png; REMOVE_FOG_OF_WAR effect |
| Better Vision / VISION |commented out in both|perk_list.lua; no icon declared in those commented records |
| Telepathic Presence / TELEPATHIC_VISION |commented out in both|perk_list.lua; no icon declared in those commented records |
| Paha Silmä / evil_eye |absent from October WAK; current physics pickup|data/entities/items/pickup/evil_eye.xml; data/ui_gfx/items/evil_eye.png, data/items_gfx/evil_eye.png and evil_eye_iris.png |
| Auringonsiemen / sunseed |associated current vision item, not eye-named text|data/entities/items/pickup/sun/sunseed.xml; data/ui_gfx/items/sunseed.png; held item grants REMOVE_FOG_OF_WAR |

Paha Silmä's English description explicitly calls it an eye-shaped artefact
with a malevolent glare. Its state script toggles magic_eye_platform entities
within200 units; its beam script handles orientation/emission. Neither inspected
item script reads Eye-message ciphertext. This is a narrow Lua observation,
not a new native-engine proof that every possible interaction is absent.
The sunseed and perk share an effect ID, so stacking them is not independent
cipher evidence. Pinpointer's sightline and the books' seeing/mind's-eye phrases
are retained as lexical near-matches in INVENTORY.json; Book of Guidance is
vision-related hidden-object lore, not an eye-shaped artefact. The book icon
references are preserved in INVENTORY_TEXT.json.

## What the pinned community record says

All96 corpus/threads files at lamia-zamia/Noita_eyes commit
6dfd9022505e73b46e5481450cea65f2b9b0ef7f were verified against both SHA256 and
Git blob hashes. Five declared searches find374 named-eye,62 wand-mechanism,
121 additional-experiment, zero Freezing-Gaze and seven Blood-Magic hit lines;
menus overlap and include emojis. All seven Blood Magic contexts were read;
six are emoji mentions, one is a substantive clue proposal. Physical newline
counts are used for the GitHub locators. [Queries, pins and reviewed cases](../results/wand_deck_idea_20261023/COMMUNITY.json).

| Date / record | What was actually documented |
| --- | --- |
| [April7,2025](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L7037) | Bringing Evil Eye and fungal shifting beside the glyphs were answered as already tried. No exact setup or successful effect accompanies that reply. |
| [July10,2025](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L17442) | Bringing Evil Eye to the messages/room or sacrificing it was answered as already tried. Sdlwdr additionally reports trying to eat one at the eyes in a mirror world. No successful change reported. |
| [October15–16,2025](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L44666) | Holding Evil Eye to reveal/alter the glyphs gets a negative reply. Stronger claims of non-interactivity cite decompilation; this run does not independently certify that native-code claim. |
| [March12,2025](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L10897) | All-Seeing Eye perk+spell+sunseed together was asked about. Nearby34-orb discussion is not a completed three-effect experiment report. |
| [May24,2026](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L67498) | Casting All-Seeing Eye in the glyph directions at one/all message sites was proposed. A reply assumes it has been tried, without a firsthand settings/result record. |
| [July28,2025](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L23745), [November24,2025](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L56933) | Frame-seeded wand shuffling was inspected. Lymm reports trying the game PRNG/shuffle algorithm as per-letter deck actions and failing to obtain the shared sections consistently. That finite report does not exclude every wand-derived cipher. |
| [January18](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L79535), [January28](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L81188), [April12,2026](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L93735) |26-slot modifiers, wrapping and hand/discard were proposed; Tuska reports using Lua wand mechanisms for attacks. No reproducible Eye decoder is supplied in these comments. |
| [July3,2026](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L107533) | Blood Magic's eye icon, letters shared with the altar proposal,4 damage and alleged83 blood pixels were already raised as coincidences. No cast-at-message result is given. |

The Blood Magic icon contains80 nontransparent pixels,60 red-dominant, in both
versions. The two named blood emitters use count ranges1..1 and1..2, not a literal
83-particle setting. This does **not** test how much blood native gameplay
might create in a particular cast. [Named effect sources and pixel counts](../results/wand_deck_idea_20261023/EYE_EFFECTS.json).

No firsthand Freezing Gaze/Blood Magic cast-at-message protocol was located.
That means undocumented in this incomplete export, not never tried. The Buried
Eye spell room, music-platform eye features, sun altars and the nine Eye Messages
must not be conflated.

Mvelzel's [procedural-wand audit](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/procedural-wand-architecture.md)
and its two cited audit scripts were read at0ba8ca9, together with the local
README and the selector helper. The audit correctly distinguishes the0..82
modifier rolls from83..100 draw-many rolls: **these are random-roll ranges,
not spell counts or emitted labels**. Five branch nodes and nine leaves would
execute14 card nodes;5+13=18 counts nodes plus edges, not cards. Its local
checksum/control-count mismatch is retained. Its179 modifier definitions count
includes commented text: its [helper](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/wand_selector.py)
uses an unfiltered regex. On this installed source that reproduces179 lexical
assignments, versus143 active modifiers. October has99 active modifiers and13
draw-many spells; installed has143 and14. Neither supplies an83-card inventory.

The repository had already confirmed the83/101 branch in its May2020 cache;
there is no new chronology discovery here. Its [retained receipt](../results/historical_wand_selector_v1/RESULT.json)
therefore supersedes the public audit's earliest-timestamped-copy limitation
for this repository's evidence. The26 clamp is conditional and special wands
can exceed it. Mvelzel's earlier gun-name and row-reset negatives were read,
not rerun. The selected sources do not establish a link between Eye rendering and wand
generation; native rendering was not newly reverse-engineered.

## Source-checked headless engine

The [Python port](../scripts/wand_engine.py) implements ordered deck/hand/discard,
immediate recursive draw-many calls, empty-deck wrapping from discarded cards
while excluding the current hand, mana/uses skips, use consumption and reload.
Nonshuffle reload sorts by original deck_index. Shuffle reload calls
SetRandomSeed(frame,frame), then repeatedly picks an inclusive index1..n,
removes that card and appends it to a new deck. The last singleton draw consumes
an RNG step. It is not replaced by Python's shuffle.

The port is compared with unmodified October and installed gun.lua and actual
selected action functions in standalone Lua5.1. Tests observe deck/hand/discard,
physical card identities, mana/uses/identification, events, draw attempts and
RNG choices after explicit exported API calls. There are260 cases and5,008
matching state snapshots, including100 sampled casts for each version/shuffle
combination. First27/30 trigger mappings and the three active eye spells are
covered. The extended controls caught missing heavy/bouncy trigger draws and
a black-hole arity before release; initial failure traces remain ignored.
[Validation](../results/wand_deck_idea_20261023/ENGINE_VALIDATION.json).

Both sides share the [existing source-derived RNG port](../scripts/noita_native_rng.py),
which separately passes27/27 retained public-provider vector groups. This is
not an independent native-engine RNG test. C++ projectile/effect callbacks are
stubbed. The explicit cast API sequence, timing/frame schedule and end-of-cast
handling are model assumptions checked against Lua, not a certification of the
native scheduler. Physics, every advanced Greek/random/copy action, simultaneous
wand behavior and live/October gameplay remain outside the simulator's claim.

## Declared readings and outcomes

The protocol was saved before synthetic or actual evaluation. Small plaintext
alphabets are exactly A–Z then SPACE, or A–Z then ÅÄÖ then SPACE. Card-state
size83 is separate from those27/30 text symbols.

| Reading | Exact rule and synthetic result | Eye verdict |
| --- | --- | --- |
| W1: text spells |Each letter selects the corresponding first27/30 active source-order spell; place cards in text order, play ordered or native-shuffled, emit played spell IDs by source rank modulo83. Trigger draws are included. |**NOTHING for this rule.** No operation invents new spell IDs; support is at most27/30, below even a single message's57..68 distinct labels. Eight synthetic traces use15 labels and allow repeated neighbours. |
| W2: fixed eye wand |FREEZING_GAZE,X_RAY or FREEZING_GAZE,BLOOD_MAGIC,X_RAY, in source order; emit every played ID. Natural uses and an unlimited extension, ordered/shuffled,120 casts. |**NOTHING for this rule.** All16 traces have at most2/3 labels. Natural uses exhaust the eye spells; draw-many changes grouping, not the available identity alphabet. |
| W3: raw83-card stream |Hypothesize83 unique terminal labelled cards, one draw per cast, unlimited resources; emit identities. Test ordered and native-shuffled clocks. |**NOTHING for the declared reset readings.** Every first83-draw cycle is a permutation, but all27 message/framing checks contain repeats: only49..56 distinct labels. Short gaps alone would not suffice because they can cross a cycle boundary. |
| W4: additive stream |Take W3's emitted label k and set c=(p+sign*k) mod83, sign±1. Same initial state/clock resets for each message. |**NOTHING for the finite literal menu.** Can reach83 labels and copies any imposed same-position plaintext equality mask, but does not guarantee no doubles. This cipher wrapper is invented, not found in gun.lua. |
| W5: draw-count sampler |A plaintext index p chooses draw_shot(create_shot(p+1),true). Emit only the final drawn card; finish/discard/reload exactly as the declared Lua helper sequence. Inversion looks for the observed card within the next27/30 draws. |**UNCLEAR structurally; NOTHING for the literal menu.** Source wrap/reset can reproduce the full requested mask, but the selected keys decode no complete message. This plaintext-to-count sampling rule is an extra hypothesis. |

For W5, one explicit EN27 control uses left counts3 repeated32 times, then
20 four times, then3 thirteen times. The right replaces positions25..28 with
2,2,2,7 and positions33..36 with19,19,19,25. The resulting label mask is exactly
24 equal,4 different,4 equal,4 different,13 equal, with no adjacent doubles in
either49-character output. Both divergent blocks end in reload resets. This
constructs compatibility with a known target; it supplies no language or chance
significance. A separate counts1 repeated82 times, then2,1 produces a0,0 ending:
even the native hand/discard mechanism does not universally prevent repeats
under this reading. [Synthetic controls](../results/wand_deck_idea_20261023/SYNTHETIC.json).

Three3,000-character random-text samples reach all83 labels under W4 and W5.
W5 has12/15/11 adjacent repeats and W4 has98/33/45, versus36/38/33 in uniform
label controls. These are descriptive controls, not a calibrated exclusion or
promotion. The separate256 native frame-pair shuffles have a maximum initial
match of1 and maximum equal run2, versus1/1 for256 uniform-permutation pairs;
zero matches the prescribed49-position mask in either menu. This corroborates
the limited difficulty with independent full shuffles, not a universal theorem.
Neither wrapper explains the mod101 closures or independently chooses83 cards.

## Literal-key screen and reading

After288 successful known-key encode/decode/re-encode controls, W4/W5 were
released on the already exposed data/derived/messages.json, SHA256
b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Controls use supplied keys and earn no unknown-original-key recovery credit.

The16 predeclared keys comprise13 exact strings in CIPHER_PROTOCOL.json
(active/unused eye-spell IDs, English names, Paha Silmä and the speculative
A BAD MAGIC CARD TRICK), an unkeyed order, and two source-position eye decks.
A string supplies stable-unique UTF8 byte residues modulo83 followed by unused
labels; its CRC32 is the world seed. Source-position keys use explicit zero-based
positions modulo83 and worldseed1. No key was fitted or expanded after outputs.
Ordered, frame=t and frame=60*t modes combine with both alphabets and resets
at c0, c1 or c16. Omitted markers/headers receive no decoding credit.

There are576 W4 and288 W5 settings,7,776 message trials, and **zero complete
valid messages**. Counts include aliases and are not independent-test counts.
All32 rule/key pairs have [individual compact rows](../results/wand_deck_idea_20261023/PAIR_ROWS.md).
W4 preserves every invalid value/position; middle dots are display markers, not
repairs. W5 stops at the first unsupported draw and leaves the rest undecoded.
The longest W4 run contains10 valid symbols, not a word; the longest W5 prefix
has8 characters. All24 ranked W4 outputs and24 W5 prefixes were read; none is
sustained Finnish/English. There were no complete valid outputs to promote.
[Inspection](../results/wand_deck_idea_20261023/INSPECTION.json).

The [structural correction](../results/wand_deck_idea_20261023/STRUCTURE_CORRECTION.json)
preserves the initial execution source/receipt and replaces an insufficient
whole-message short-gap argument with first-cycle uniqueness. It changes no
key, decoder, selected text or trial count; no second actual cipher batch ran.
Committed receipts use LF line endings. Earlier execution-time cross-receipt
hashes resolve to preserved raw byte copies listed in [hash conventions](../results/wand_deck_idea_20261023/HASH_CONVENTION.json); JSON meaning is unchanged and no experiment reran.
These finite negatives do not close other plaintext samplers, advanced action
models, clock/key mappings or a general wand-inspired cipher.

## Concrete owner experiments

No completed version of these exact protocols was found in the pinned export.
The basic Evil Eye and All-Seeing Eye ideas are old; the controls/combinations
below should not be advertised as never tried by anyone. No game was launched
for this run.

1. **Validate the wrap fingerprint first.** Use a nonshuffle wand, casts1,
   ample mana, and exactly FREEZING_GAZE → X_RAY → BLOOD_MAGIC. From a fresh
   deck, the explicit headless API predicts casts: Gaze; All-Seeing; Blood Magic
   plus Gaze; Gaze again. Record four casts away from the messages, then from a
   fresh equivalent deck at one message. A reproducible different native trace
   would expose a missing scheduler/hand rule and require fixing the simulator.
   Matching traces would validate this limited mechanic, not decode the Eyes.

2. **Controlled eye-spell combination.** At one fixed message/camera position,
   record a baseline, each active eye spell separately, then a nonshuffle
   casts1 deck BURST_2 → FREEZING_GAZE → BLOOD_MAGIC → X_RAY, with adequate mana.
   Repeat on a nearby ordinary wall. A meaningful result is a persistent,
   repeatable change to specific glyph cells or new text that survives removal
   of projectile effects and is absent at the control wall. A brighter screen,
   blood sprite or frozen terrain alone is ordinary spell behavior.

3. **Finish the previously unanswered vision stack with receipts.** Record
   perk alone, perk+active X_RAY, then those with sunseed held, using the same
   camera/exposure and a normal-wall control. In a separate condition swap to
   held Paha Silmä; both pickups cannot occupy the player's hand at once.
   Confirm Paha's platform-reveal function at a known platform as a positive
   control. Meaningful evidence would be a new cell-specific overlay or glyph
   change beyond normal fog removal; record a negative matrix too. The triple
   vision proposal already exists, but this completed controlled outcome was
   not located in the export.

The single best next task is the owner's four-cast wrap validation, because
our strongest mechanical limitation is the native API/scheduler assumption.
It does not require guessing another key or restarting a fitted campaign.

## Reproduction and stop

Use Python3.12, lupa2.6 and Pillow12.0.0. Full commands, source pins, control
seed20261023, exact frames and bulk SHA256/size index are in MANIFEST.json.
The main sequence is:

~~~powershell
python scripts/wand_deck_audit.py --extract --inventory --effects --views
python scripts/wand_engine_validate.py
python scripts/wand_cipher_screen.py --synthetic
python scripts/wand_cipher_screen.py --actual
python scripts/wand_deck_finalize.py --receipts --manifest
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
~~~

The normal command helper could not initialize; Node provided local file/process
access, and the approved network-enabled runner installed only the public Lua
package. No game binary, native game library, Steam session or external posting
was used. Full Lua/assets, downloaded source, images, traces and transcripts
remain in this task's ignored generated/ folder. Historical receipts and the
original-key gate are unchanged. Finish documentation/map/artifact checks,
commit, push and stop; a further research run requires new owner direction.
