# Second reshuffle at the reset forks · Step 2117

**The reset-fork test gave no second-mover constraint on any of ten planted sheets.** The two movers fired at the same fork in just two sheets, both at one-based clock 3. Neither produced the required glyph matches. Both power bars missed, so the deck-link hand-off and the Eye reading stayed closed. No readable puzzle text appeared.

## What the fork can certify

At a fork, siblings start the clock with the same deck. A glyph read from slot *r* at the fork advances to slot *r* − 1 modulo 83. That slot lies outside the separated reader bank. A child that reads this glyph one clock later must have moved the card into a reader slot. Two forced children emitted different fork glyphs, so they used different letters. Under the two-mover law one was space and one was the second mover. At least one of the two full sets of advanced origin slots must belong to the second support. If both children immediately rejoin on the same glyph from a third sibling, that card belongs to both supports. The implication is local to the fork and gives no lower bound on the first firing time.

The 83-card hand check had bodies `4 1 5`, `4 3 5` and `4 5 2`. At clock 2, the 16-card space move took glyph 5 from advanced slot 3 to slot 6. The four-card second move took the same glyph from slot 3 to slot 8 in its sibling deck. The clock-3 rejoin therefore forced slot 3 into the second support. The clause left 16,474,716,423,144 of 115,797,922,116,948 size-4–12 subsets. All 225 small exhaustive count checks agreed. [Frozen rule](../results/secondfire_2117_20261130/FREEZE.json) · [Toy and count checks](../results/secondfire_2117_20261130/STAGE0.json)

## Pilot

The pinned step-2073 generator supplied five English and five Finnish sheets, split evenly between early and late first firing. The two-mover and one-mover sheets shared prose, reset, readers and the exact same 16-card space action. Each shuffle kept the literal fork prefixes, lengths, per-body glyph counts and zero doubles.

| Frozen decision | Result | Bar |
| --- | ---: | ---: |
| Correct second-support constraint | 0/10 | ≥8/10 |
| Narrower than the paired shuffle | 0/10 | ≥8/10 |
| Confident second-support constraint on Separator16 | 0/10 | ≤2/10 |
| Confident second-support constraint on shuffles | 0/10 | ≤2/10 |

Neither planted arm marked any branch across 50 forks. One shuffle marked a single branch, which a space move can explain. The known-key control round-tripped all 1,027 glyphs. Replay verified the toy, retained hashes and all 30 scores. The run used 208.17 CPU seconds for the freeze, pilot and replay. The frozen Python detector, 30 pilot sheets, round-trip sheet and four pinned public books were retained. The ignored files total 3,357,762 bytes. [Pilot](../results/secondfire_2117_20261130/STAGE1.json) · [Retention and replay commands](../results/secondfire_2117_20261130/RETAINED.json)

NEXT: Test on synthetic sheets whether cancelling known space updates lets later same-clock rejoins eliminate second-move supports.
