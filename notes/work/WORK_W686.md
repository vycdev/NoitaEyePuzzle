# W686 — Make one candidate world predict the other eight panels (Claude Opus agent, claude-opus-5-5, 07:25–07:43 UTC)

## Result
- **The item's premise fails.** Seeding each message's body key at its own Eye position in one world gives nine
  unrelated keys. Then the shared openings agree only by chance. Over all 222 worlds where W674 found 234899046 (268
  world-and-mask tuples, plus the two exact direct-seed worlds), the decoded letters agree on about 1.3 of the 109
  opening equalities, the same as
  wrong-world and shifted-slot controls. No setting agrees on even the first two symbols in all nine messages. None
  stays legal past 9 symbols.
- **Two of W686's three reading rules fail for every possible deck.** Keeping the deck fixed allows at most 31 different
  symbols per body, and the eye bodies use 55-68. Moving each used card to the back forbids any repeat within 54
  symbols, and the bodies repeat at gaps of 2-4.
- **The surviving variant also gives nothing.** That variant uses one common body key from a second Eye position in the
  same world, which W679 allows. None of its 45,120 settings gets past 11 symbols of E1, the same as for wrong worlds.
  The common deck D, or the unshuffled deck, with the body stream started anywhere from 234899046 to 1,082 steps later,
  fails at the first body symbol.
- **In Nolla's public poro engine, no "world" is needed.** Poro's code of 2012-03-21 to 2014-09-15 deals all nine
  exactly as `SetRandomSeeds(234899046)` followed by a hand-written loop of `ceng::Random(0, i)` swaps. That code seeds
  directly, has no warm-up and rounds. Poro's own `VectorShuffle` (2017) floors and gets 8 of 9. Coordinate seeding
  exists only in Noita, whose integer `Random` floors, and W674 finds no excess of world matches.
- **Not shown:** what key the bodies use. The exchange-with-a-stream-slot rule stays open for other keys. So do all
  unknown per-letter-action models.

## Test as fixed before running
Written at 07:31 UTC, before any decoder ran on the eye bodies. Already looked at (data only, no decoding): the
bodies use 55-68 distinct symbols each (from c1 or c3), and every body repeats a symbol at a gap of 2-4 positions
(32-55 repeats per body at gaps under 54).

**Premise check first.** W686 gives each panel its own body key, seeded at that panel's own Eye position in one world.
W679 showed that independently keyed body starts cannot reproduce the shared openings (109 equalities, about 1/83 each).
If this applies to W686's rules, the item's premise is refuted and the time goes to the surviving variant below.

Inputs. `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, replayed from
`data/derived/trigrams.csv`; c0 is the dealt card and stays outside the key. W674 had not been pushed at 07:25 UTC. Its
coupled-world hit lists were copied from worker 5's checkout on the Mac, with sha256 recorded below:
`results/work/W674/{coupled_pilot,coupled,part_0_96,part_96_128}.json`. Target 0 = 234899046. Targets 1-9 are W674's
random control states from Python `Random(67420261214)`. Placement masks: Binoculars `map_ng` plus the recorded
deltas, both hashes checked. The placement code was reimplemented here from W674's description and must reproduce all
108 rows of `results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv`. Seeding: `scripts/noita_native_rng.py`
`seed_state`.

Tuples. For each target-0 hit (world w, slot k at (x, y), delay d), use each mask in which (x, y) is an Eye slot.
Place all nine slots of w under that mask and set the panel state to sigma_j = 16807^d * seed_state(w, x_j, y_j) mod p.
Check that sigma_k = 234899046 and that world 44541219, E3 (20528, 10304), d = 0 reproduces it. Identical nine-state
tuples are counted once, with duplicates reported. Slot ids 0..8 = E1 W1 E2 W2 E3 W3 E4 W4 E5 (even ids east, odd
west). Extra low-prior row: the two exact direct-path worlds at d = 0 from W674 (world 234899046 by direct seeding and
world 1055879349 by the placement stream), placed under both masks.

Readings (W686's menu, one convention for all nine panels).
- Key deck K = descending Fisher-Yates of the identity, or of a copy of D, from the state, using R(i) = round(i*s/p) or
  F(i) = floor((i+1)*s/p), with one step before each draw. The stream continues from the state after the shuffle.
- Start at c1 (previous label c0) or at c3 (previous label 5).
- At each step, delete the previous emitted label from the current deck. The rank r is the observed card's index in
  the remaining 82-card list.
- Update after each step: U1 keep the full deck unchanged; U2 move the emitted card last; U3 exchange the emitted card
  with the card at slot R(83) of the next stream draw.
- Legal means every rank r < A, with A = 27 (EN) or 30 (FI). Space first or last changes only the naming.

Universal arguments, fixed now and checked on the data and on plants:
- U1 is a static deck, so r < A forces every body symbol into the first A+1 deck positions. That allows at most 31
  distinct symbols per body. Every body has at least 55, so U1 fails for every deck, per-panel or common, in any world.
- Under U2, a card emitted at step t sits in position 83-g at step t+g. Every card emitted in between came from a rank
  below A and therefore lay in front of it. Its rank is then 83-g, so re-emission needs g >= 84-A (54 for FI, 57 for
  EN). Every body repeats a symbol at gap 2-4, so U2 fails for every deck.
- U3 has no such bound. It is the only W686 rule that must be tested key by key.

Test 1 (the premise: per-panel keys). Panel j decodes with K_j built from sigma_j. Metric (a) is the number of
independent opening equalities whose decoded ranks agree: 109 from c1, 93 from c3, each counted as W679 counts them
(per position, group size minus one). W686's "first two ranks agree" is the c1-c2 subset (16 equalities). Metric (b)
is full legality of all nine bodies, plus each panel's longest legal prefix. Rule: the premise survives on this menu
only if some tuple and setting reproduces every opening equality and is fully legal. W679 predicts about 109/82 = 1.3
agreements. Nulls: the same metrics on the control-target worlds (targets 1-9, same machinery), and on target-0 tuples
with the slot-to-panel assignment cyclically shifted.

Test 2 (the surviving variant: one world, one common body key). A common start is the only class W679 leaves open. The
dealt state S arises at slot k of world w, and the bodies use one common key from a second initializer of the same
world: each other slot's sigma_j, used for all nine panels and reset per panel. Slot k itself gives K from
234899046, which W672/W679 already cover. It is counted as an alias with no new credit. Same readings. U1/U2 are run
anyway, only to confirm the universal bounds (expected 0 legal). Opening agreement holds by construction; this is
checked. Success: one setting legal in all nine bodies, rendered with fixed frequency-rank naming (EN/FI, from the
Kalevala texts) and read by me. Readable means sustained English or Finnish, plus exact re-encryption of all nine
messages by an independent forward encoder that tracks positions with an inverse map. Otherwise the result is NOTHING
for this menu.

Controls. (1) Placement must match all 108 example rows, and seeding must match W674's recorded pre-delay state for
every hit. (2) Bilingual plants: 4 EN + 4 FI plaintext packets from the Kalevala texts, at the eyes' body lengths with
the eyes' opening prefix tree. Each is encrypted under per-panel keys and under a common key for every rule. The
decoder must recover every plant exactly and call it legal. Under common keys the planted ciphertext must reproduce the
whole opening tree; under per-panel keys, report the fraction reproduced. Under U2 the planted ciphertext must show no
repeat below gap 84-A. (3) Wrong-world and permuted-slot nulls as above.

**Correction found while running (07:33, rule unchanged).** "Opening agreement holds by construction" for a common key
is true only for the c3 start. With the c1 start the previous label is the dealt card, which differs between messages.
A common deck can therefore disagree at c1. The plants show this: under common keys the full tree is reproduced in 96 of
96 c3-start plants but only 48 of 96 c1-start plants. Test 2's verdict depends only on legality, so nothing else changes.

**Additions fixed after Tests 1-2 and before running them (07:36-07:39 UTC).** These came from reading the poro source
for the "one seed" question the orchestrator raised.
- Poro replay. Use poro's own double arithmetic: Schrage step and `seed*4.656612875e-10`. Rounded `Random` as in the
  2012 source; floor `Random` plus the one-step warm-up and the loop down to i=0 as in `VectorShuffle` (2017).
- Test 3a. Common decks from 234899046: identity or D, each reshuffled by R or F. Rule U3, with the body stream started
  k = 0..1000 extra draws after the shuffle (k = 1 is a loop written down to i = 0).
- Test 3b. The fixed identity deck or D, with the U3 stream started k = 0..1082 steps after 234899046. k = 0 is a
  program that re-seeds 234899046 for every message; k = 82 is H.
- Both use the same legality rule. The null is 30 random start states with the same decks and offsets.
- Descriptive only: backward states k = 0..1000 that read as Unix timestamps in poro's rounding era (2006-03-14 to
  2014-09-15), against the chance rate.

## What was run
Python 3 standard library, no installs. Scripts are in `scripts/work/W686/`. Run them from one folder holding
`messages.json`, `trigrams.csv`, `MAP_AND_COMMUNITY.json`, `EXAMPLE_LOCATIONS.csv` (from the repository paths above),
`noita_native_rng.py` (`scripts/`), and the two Kalevala texts. Also needed: `w674/` with W674's four hit files plus
`lymmsbinoculars.py` (W674's pinned public Binoculars copy), and `poro/` with the four poro files named in `poro.json`.

```
python -I w686_tuples.py      # placement + seeding checks, 2,353 distinct nine-state tuples (all ten targets)
python -I w686_run.py         # plants, Test 1 (eye, shifted, wrong-world), Test 2 (eye, wrong-world)   ~50 s
python -I w686_poro.py        # poro-era replays and the timestamp count
python -I w686_offsets.py     # Test 3a
python -I w686_offsets2.py    # Test 3b
python -I w686_summary.py     # compact summary
```

Input hashes are in `results/work/W686/summary.json`. The four W674 hit files copied from the Mac are byte-identical to
those later published on origin/main (commit 05ca2b1). Compact results are in `results/work/W686/`: `summary.json`
(Tests 1-2, plants, body facts), `tuples_target0.json` (all 272 target-0 tuples with the nine Eye positions and
states), `poro.json`, `offsets.json` and `offsets_from_S.json`. Bulk per-setting outputs (77 MB) are not committed;
the commands rebuild them.

Overlap. The alias key (slot k's own state = 234899046, deck D, stream H) is the W672/W676/W679 key; its 24 Test 2
settings get no new credit. W674 owns world search and attribution. This item reuses its hits and does not sweep
worlds. W681 owns lore-word hashes. The timestamp count is descriptive and is not a seed search.

## Results

### Checks and controls
- Placement reimplementation: all 108 published example rows match. Seeding: all 1,965 W674 hits reproduce their
  recorded pre-delay state and target. Anchor: world 44541219 puts E3 at (20528, 10304) and gives 234899046 at d = 0.
- Tuples: 1,965 hits × usable masks give 2,353 distinct nine-state tuples, 268 of them for 234899046. A further 1,339
  copies were identical because both masks placed the whole world the same way. The two direct-path worlds add 4.
- Plants: all 384 planted packets (EN and FI, both starts, all 24 readings, common and per-panel keys) decrypt exactly
  and are legal. The independent list-based encoder reproduces every plant. It also re-encrypts 600 randomly chosen
  full eye decodes exactly.
- Universal bounds hold on plants. Under U1 a planted body uses at most 26 distinct symbols. Under U2 the closest planted
  repeat is at gap 54, which is exactly the 84-A bound for A = 30.
- Per-panel keys reproduce 0.1% of the planted opening tree (0 of 192 plants complete), against 92% for common keys. This
  is the planted version of W679's argument.

### Test 1: per-panel keys from one world (the premise)
| Opening equalities that agree (mean / max) | U1 c1 (of 109) | U1 c3 (of 93) | U2 c1 | U2 c3 | U3 c1 | U3 c3 |
|---|---:|---:|---:|---:|---:|---:|
| 234899046 worlds (272 tuples) | 1.37 / 6 | 1.15 / 5 | 13.3 / 18 | 9.1 / 14 | 1.36 / 6 | 1.18 / 6 |
| Same tuples, slots shifted by one | 1.28 / 6 | 1.08 / 6 | 13.3 / 19 | 9.1 / 13 | 1.37 / 6 | 1.06 / 5 |
| Wrong worlds (2,085 tuples, targets 1-9) | 1.35 / 10 | 1.16 / 10 | 13.3 / 20 | 9.2 / 17 | 1.37 / 10 | 1.16 / 8 |

- U1 and U3 agree at the chance rate W679 predicts (109/82 = 1.33). U2 agrees more often for every key, real or
  control: under move-to-back a card repeated inside a shared run gets the same rank whatever the deck.
- First two symbols (16 equalities): mean 0.21, maximum 3; no setting agrees on all 16. Wrong worlds: 0.20, maximum 4.
- Legality: 0 of 6,528 eye settings, 0 of 6,432 shifted and 0 of 50,040 wrong-world settings are legal in all nine
  bodies. The longest legal run in any single panel is 9 symbols (shifted 11, wrong worlds 15).
- Verdict under the fixed rule: the premise fails. No tuple reproduces the openings; the real worlds behave like
  random ones.

### Test 2: one common key from another Eye position in the same world (surviving variant)
- 1,880 distinct key states (the nine slots of every target-0 tuple), 24 readings each: 45,120 settings, with 13,632
  repeated settings skipped. None is legal. Not one gets past E1, the first panel tested. E1's longest legal run is 11
  symbols under U1, 10 under U2 and 10 under U3, with a mean of about 0.57.
- Wrong-world keys (14,554 states, 349,296 settings): also none legal. E1's longest legal run is 14 / 11 / 13. The real
  worlds do no better.
- No output reached the readability screen, so nothing was rendered or read.

### Test 3: one common seed, the body stream at any offset
- 3a. Decks from 234899046 under the U3 stream, offsets 0..1000: 8,008 settings, none legal, longest E1 run 6.
  The null of 30 random states (240,240 settings) gives longest 9.
- 3b. With the identity deck or D, every reading fails at the very first body symbol, whatever the stream. In E1, c1 =
  66 has rank 65 (identity) or 54 (D), and c3 has rank 47 or 49. The 2 × 1,083 × 2 settings and their null confirm
  this. The stream only acts after the first read.

### Poro: what "one seed" means in the attested toolkit
- **Rounded integer draws in poro are dated.** The `gummikana/poro` source of 2012-03-21 (commit b18bd50) has
  `SetRandomSeeds(int)`, which sets the global Park-Miller state directly, with no warm-up. Its `Random(low, high)` is
  `low + (int)((high-low)*Next() + 0.5)`. Commit fd625d3 (2014-09-15) changed it to `low + (int)((high-low+1)*Next())`.
- **That pre-2014 code reproduces the deal exactly.** `SetRandomSeeds(234899046)` followed by `for i = 82..1:
  swap(deck[i], deck[Random(0, i)])` gives D bit for bit in poro's arithmetic (Schrage step, scale 4.656612875e-10). The
  state afterwards is 278659395, or 1914101305 if the loop runs down to i = 0.
- **Poro's own shuffle cannot make the deal.** `VectorShuffle` arrived on 2017-12-01 (commit 1036cad). It seeds a local
  `CLGMRandom`, which has called `Next()` once on seeding since 2016-02-10 (d6b5388). It loops i = n-1..0 with floor
  `Random(0, i)`. From the seed whose warmed state is 234899046 it deals 51 80 36 76 63 34 27 77 33, so 8 of 9. W677's
  count shows that no state deals all nine under floor draws.
- **Consequence for the world idea.** In poro the shuffle seed is simply the number passed in, so "one seed" means the
  literal state 234899046. Poro's random module (2012 and current master) has no coordinate seeding. The world story
  needs Noita's `SetRandomSeed(ws, x, y)` combined with a hand-rounded shuffle, and no public source shows that
  combination. W674 (now on origin/main) finds no excess of such worlds after correction: 19 of 1,999 fresh targets did
  as well, giving 0.20 after its 20 comparisons.
- **Default time seed.** Poro seeds the global generator with `time(NULL)` when the program does not set a seed.
  Read as a timestamp, 234899046 is 1977-06-11, so a time-seeded run would need earlier draws. Among the 1,001
  backward states, 143 fall in the 2006-2014 window against 125 expected by chance. This carries no information.

## Limits
- Tier 1, exposed data, finite menus. No fitted key, no gate, no SIGNAL. The universal U1/U2 bounds cover only W686's
  rank reading (delete the previous label, rank below A). Homophonic or multi-symbol letter codes are outside them.
- The premise refutation is the W679 argument applied to W686's readings. A designed ciphertext, where the author picked
  different plaintexts that collide under different keys, stays outside it. Test 1 only shows that the real worlds do
  no better than random ones.
- The world tuples rely on W674's coupled search: both static masks, open gates, the 1,000-attempt limit and d = 0..9.
  Worlds or delays outside it are not covered. W674 reports no excess of hits.
- U3 was tested only on the listed keys. It cannot be closed universally: with an unknown stream any front card can be
  replaced at each step.
- The poro statements cover the files and commits read: random.h/.cpp at b18bd50 and master, the five dated commits and
  `VectorShuffle` as added in 1036cad. They show what the code could produce, not what the author ran.

## Next
1. **Run the stream-driven decoders with the extra draw (about 30 minutes).** A loop written down to i = 0 leaves the
   generator at 1914101305 instead of 278659395. Repeat W675's further-shuffle actions and W679's stream-driven updates
   (U12-U15) from 1914101305 and from 234899046 itself (a per-message re-seed). The menus stay unchanged; only the start
   state moves.
2. **Search for the author's poro-era tools (about 45 minutes).** Look for any public Nolla or Purho program from
   2012-2014 that calls `ceng::Random(0, i)` in a swap loop (poro history, CardCreator, other gummikana repositories).
   Such a program would pin the shuffle code and what it draws next.

WORK_SUMMARY id=W686 verdict=NOTHING readable=no gate=none eye_data=yes minutes=18
