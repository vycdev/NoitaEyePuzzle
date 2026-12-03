# W029 — Test whether one source pair overwrites earlier state (Codex worker, GPT-6.2 Sol, 2026-12-03 08:43:29–08:51:09 UTC)

## Result

The alternating-pair test passed on all eight overwrite plants and found a
held-out contradiction in all eight persistent-deck controls.
Neither Eye passage had a held-out glyph with a known same-role partner.
The two passages already admit whole-window relabellings by construction.
Eye transfer is UNCLEAR and gives no evidence about the encoder's memory.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:46:34Z before synthetic generation or Eye
CSV access. This is I2136-1 in [the gathering note](../gather/GATHER_2136.md#ideas)
as narrowed by [W029](IDEA_QUEUE.md#w029--test-whether-one-source-pair-overwrites-earlier-state).
Targeted searches of [the idea ledger](../IDEAS.md) and
[the research map](../../data/research-map.json) found the gathered prediction,
the step 1071 copy-integrity calibration, and related copy-transport work.
The older direct83 digraph screen in the idea ledger used ciphertext feedback
and known cribs. Step 1071 trimmed window ends to estimate plaintext-copy
integrity. Neither tested the specified held-out alternation by output role.

If the two messages share an encoder whose only carried state is the previous
plaintext pair, the first complete common pair puts them in the same state.
Subsequent complete common pairs then give identical latent outputs. With
fixed bijective display charts, the second chart composed with the inverse of
the first therefore gives one fixed glyph map per role. This implication
assumes a genuine source copy, equal pair phase, and common latent rules.

- Use the original zero-based, half-open body slices in
  [Copy cores](../COPY_CORES_20261105.md#one-diagnostic-eye-application).
  Passage 6 is E3[62:90] → W4[74:102]. Passage 7 is E3[62:90] → E5[72:100].
  They get separate maps. Use only `data/derived/trigrams.csv` for the
  Eye glyph values, in the canonical E1,W1,E2,W2,E3,W3,E4,W4,E5 order.
  Remove the initial frame value 66. Pair starts are even body clocks on
  both sides. Require equal start phase, use only complete contained pairs,
  and drop the first such pair. The first, third, and subsequent odd-numbered
  remaining pairs in one-based order train. The second, fourth, and subsequent
  even-numbered pairs are held out in full. Freeze phase, split, windows,
  and chart assignment. No second setting, cropping arm, or added Eye passage.
- Build the role-specific forward and inverse training relations. A training
  edge gives a definite prediction when each endpoint has only the other as
  its training partner. Record ambiguous training relations separately. At a
  withheld alignment count at most one prediction, when its source or target
  has a definite training partner. A forward or inverse mismatch rejects the
  alignment. Count attempted positions, directions, distinct trained labels
  that recur, matches, conflicts, and coverage by role. Only held-out
  conflicts contribute to qualification and the Eye decision.
- Generate eight matched packet pairs with Python `random.Random(290000+i)`,
  i=0…7. Each consists of two 272-glyph source bodies with values in 0…12.
  Draw each body's filler independently and uniformly. At left starts
  `8+33*j`, j=0…7, and right starts two clocks later, copy a 28-glyph
  segment verbatim. Each segment cycles three distinct ordered source pairs
  sampled uniformly without replacement from 13² pairs, lexicographically
  indexed, and is truncated to 28 glyphs. Both arms use the same source
  bodies, windows, and two fixed charts. Draw each message chart as a
  26-glyph ordered sample from 0…82 with disjoint 13-glyph banks by role.
  For the overwrite plant, latent emissions are
  `(p0+2*a+b, p1+a+2*b) mod 13` for current pair `(p0,p1)` and
  previous pair `(a,b)`, starting from (0,0). For the persistent control,
  use the shared Chaocipher dual-deck update over 13 slots, nadir 6, with
  independently shuffled initial left and right decks shared by the two
  bodies. Update after every glyph, across windows and gaps. Apply the same
  chart banks to its latent outputs by role. The disjoint banks force zero
  adjacent doubles in both arms. Use the same split and score each known
  copy separately, then sum held-out predictions within the packet.
- Calibration qualifies only if every one of the eight plants has at least
  12 predictions and zero held-out conflicts and at least seven of eight
  persistent controls have at least 12 predictions and a held-out conflict.
  Otherwise leave the Eye CSV unopened and grade UNCLEAR. For each Eye
  passage, require at least four predicted alignments and at least one per
  role. A conflict at that coverage contradicts the stated pair-memory
  reading conditional on genuine copies and constant charts. With coverage
  and zero conflicts the screen finds no contradiction. If neither passage
  reaches coverage, grade Eye transfer UNCLEAR. No readable-text or recovery
  gate claim is part of this test.

The two original Eye windows were selected for a full-window bijection. Every
subset of an exactly bijective alignment inherits the bijection, including
each role in the training and test split. Thus a verified whole-window
isomorph guarantees zero held-out conflicts within that window. Verify
whole-window equality patterns as provenance bookkeeping, and report how
many synthetic windows satisfy the same equality property. The persistent
controls use known copies without filtering on wire isomorphs. Their power
cannot transfer to the two isomorph-selected Eye windows. A covered Eye
pass with zero conflicts is a scoped NOTHING result and carries no evidence
for one-pair memory. A coverage shortfall stays UNCLEAR. The menu is one
role-split rule on two preassigned Eye passages and 128 synthetic windows.
Counts are calibration and exact consistency checks, with no p-value.

## What was run

At 2026-12-03T08:49:03Z, before either Eye window was scored, the input
check was corrected. Raw index 0 is the per-message frame and raw index 1
is the common value 66. The first Eye invocation stopped at the mistaken
assertion that raw index 0 held 66. The corrected loader still drops only
raw index 0, as required by the published 1,027-glyph body convention.
All windows, body clocks, scoring, and decision rules are unchanged.

- Ran `python3 -B scripts/work/W029/pair_overwrite.py calibrate` and
  `python3 -B scripts/work/W029/pair_overwrite.py eye`, sequentially with
  Python 3.9.6. The final calibration took 0.100 s and the Eye run took
  0.012 s, measured by the script. The calibration reproduced all 16
  pre-correction packet records exactly before the Eye retry.
- The calibration processed 128 known-copy windows and 8,704 synthetic
  glyphs across the two arms. The persistent-deck controls reused the
  repository's Chaocipher encoder. Its inverse and separate deck-update
  implementation agreed on all 4,352 control glyphs. Both arms had zero
  adjacent doubles. For the Eye result, a separate CSV clock recount
  confirmed both full-window bijections and all 24 held-out cells.
- The receipts contain the protocol and source hashes, seed-level
  counts, split clocks, and conflict witnesses. They total 274,866 bytes.
  [Calibration](../../results/work/W029/calibrate.json) ·
  [Eye passage results](../../results/work/W029/eye.json) ·
  [Script](../../scripts/work/W029/pair_overwrite.py)

## Results

| Synthetic arm | Packets meeting rule | Predicted cells by role (0 / 1) | Held-out conflicts by role (0 / 1) | Whole-window isomorphs |
|---|---:|---:|---:|---:|
| Overwrite | 8/8 | 384/384 / 384/384 | 0 / 0 | 19/64 |
| Persistent deck | 8/8 | 122/384 / 129/384 | 119 / 127 | 0/64 |

Each overwrite packet gave 96 predictions. Persistent packets gave 24–38
predictions and 23–37 conflicts each. Of 251 predicted persistent cells,
137 had a forward prediction and 144 had an inverse prediction, with
30 counted in both directions. For example, seed 290000 in window 0,
role 0, learned glyph 31 → 69 from left clock 18 and right clock 20.
At held-out clocks 32 and 34 it instead observed 31 → 26.

| Eye passage | Complete pairs before drop | Train / held-out pairs | Definite training edges by role (0 / 1) | Predicted cells by role (0 / 1) | Conflicts | Coverage rule |
|---|---:|---:|---:|---:|---:|---|
| 6, E3 → W4 | 14 | 7 / 6 | 6 / 7 | 0/6 / 0/6 | 0 | Miss |
| 7, E3 → E5 | 14 | 7 / 6 | 6 / 7 | 0/6 / 0/6 | 0 | Miss |

Both shifts, +12 and +10 body cells, preserve pair phase. In both tests
the whole-window isomorph was confirmed. Forward and inverse held-out
coverage were each zero, with zero distinct recurring labels across the
split in either role. No text was generated or read.

## Limits

Neither passage reaches four predictions with both roles represented, so
zero conflicts has no evidential weight. Even with greater coverage, a
split inside either preselected isomorph could only reproduce its
whole-window relabelling. The controlled deck contrasts show sensitivity on
these repeat-rich known copies before selection on glyph equality. They
give no estimate of sensitivity after that selection. Step 1071 also
dropped both passages under its prior copy-core trim, leaving true source
equality unestablished. One-pair overwrite, persistent memory, and other
framings remain unresolved for the Eyes. The test did not fit a decryptor
or invoke the recovery gate.

## Next

- Train on a copy core and test fixed, phase-aligned flank pairs whose
  inclusion does not depend on their glyph equality. Use the same
  core-selection step in known-copy plants and persistent-deck controls,
  and measure how often the flanks are true copies before interpreting an
  Eye conflict. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W029 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=8
