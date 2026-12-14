# W776 — Can any count schedule let the deal's swap tape copy E4/E5's last rejoin? (Claude Opus agent, claude-opus-5-5, 21:13–22:05 UTC)

## Result

**No count schedule lets the deal's swap tape copy plaintext across E4/E5's last rejoin (c38..40).** The count was
left free at every node of the coordinate trie (W700's whole-prefix dependence), and the only added requirement was
equal readers in E4 and E5 at c38, c39 and c40. Under that requirement all 95,382 shared-history starts are rejected
by an exact decision. A separate 2-D checker agrees on all 1,315 windows. Planted copies pass at their true start
(8/8), and so do 93% of their other shared starts. The conflict sits at c39 alone. In every block E4 and E5 request
the same hold-only coordinate at c38 and c40, and those readers can always be matched. Glyph 54 at c39 sits at two
different coordinates, after the c36 split that W760 described, and the two coordinates never reach a common bank
slot at any reachable time. The result is about the rule, not the eyes. The false copies E4/W4 and W4/E5 are
rejected at every start too, and so is every start of 8 of the 16 null packets. So the rejection does not single
out the eyes, and it does not show that the repeated passages are not copies under some other cipher. No plaintext,
names or count table were produced.

## Test as fixed before running

Written at 21:30 UTC, before any copy-constrained decision on Eye data (only the raw glyphs E4/W4/E5 c18..c43 were
looked at, to confirm the run positions). Tier 1 Boolean decision; no language, no names, no retained count table,
reader string or witness; no fitted recovery, no gate.

**Model.** W745's swap tape with W700's whole-prefix count dependence (W700 follow-up 9, the "shared history"
relaxation). Full deal D from identity, seed 234899046, p = 2^31-1, rounding draws; every panel reset to D, warm-up
from tape time 0 to the common start phase s; frames c1/c3 (c0, and 66,5 in c3, external); untreated or
"preceding frame card to slot zero" preload; the 82 recorded swaps replayed forward or reversed as a tape (self-swaps
and skipped zero swaps cost a tick); 37-slot banks {1+((lo-1+i*step) mod 82)}, lo 1..82, step 1..40; emit at reader
r in the bank, exchange r with slot zero, then spend 0..82 ticks. **The count is free at every node of the
coordinate-prefix trie** (panels with the same requested-coordinate history share it; different histories are
independent). This is exactly W700/W724's shared-history test, whose feasible set is the 198 blocks / 95,382
starts. No pair function, no other constraint.

**Copy premise (the only new constraint).** reader(E4, c_k) = reader(E5, c_k) for raw k = 38, 39, 40 (depth =
raw − frame start, as W760's copies.hpp). Nothing else is imposed (no E1/W1 copies, no other E4/E5 runs).

**Method (exact, no search).** In hold-only coordinates the reader of coordinate x at absolute tape time t is P(t)(x),
so every node has a feasible time set and the trie decides by backward dynamic programming (W700 evaluate). E4 and E5
leave their lowest common trie node L, and all children of a node share its count, so their first private nodes sit at
one common time u. The copy constraint couples only the two private chains. Exact decomposition: u is feasible for
the pair iff for some reader triple (r38, r39, r40) both chains, started at u, can read exactly that triple at
c38..40 and complete their subtrees. Primary implementation (`decide776.cpp`): for each block, per window of
starts, build for each panel the triple-specific time masks at c40, c39, c38 by restricting the node mask to times
where the coordinate sits at the given slot, back them up to depth L+1 through the chain (intersecting off-chain
children), intersect E4's and E5's masks per common triple, union over triples to get U, then re-evaluate the trie
from L to the root with U in place of the two chains. The resulting root mask (subset of the 95,382) is the set of
surviving starts.

**Independent checker** (`check776.cpp`, separate code path for everything copy-specific): a 2-D bit-matrix dynamic
program over pairs (t_E4, t_E5) per window: the equal-reader relation at c38..40 from slot trajectories obtained by
physically applying the tape swaps to a card array (not via the primary's change list), box dilation [0,82]^2 per
level down to depth L+1, diagonal at u. It must agree with the primary on every one of the 95,382 starts (both the
rejections and the survivors). A disagreement makes that start UNKNOWN. Single-panel node masks come from W700's
evaluate, already cross-checked against W700's independent whole-turn recurrence by `checked()` (re-asserted here on
the root mask of every block, and the 198 / 95,382 totals must reproduce).

**Survivors.** For every surviving start the primary extracts a count for every trie node and a native physical
replay (card array, direct swaps, card lookup by search; no coordinates or masks) must reproduce all nine panels
including frames, every reader in the bank, and equal readers at E4/E5 c38..40. For the first survivor of every block
an independent Python replay (fed the counts through an in-memory pipe) must do the same. Nothing of a witness is
written to disk.

**Controls (run before the Eye decision; failure of C1 or C2 stops the Eye run).**
- C1 tiny exhaustive core check: random two-chain instances on the real tape (both directions, random bank,
  common parent time, chains of 4 nodes each with random coordinates, copy on the last three nodes, optional
  continuation mask). Brute force enumerates every count path (83^3 per chain) and the reader triples it reads. Both
  the primary core and the 2-D checker core must match brute force on every instance; both feasible and infeasible
  (must-fail) instances must occur, at least 100 of each.
- C2 full-size copy plants: 8 nine-panel plants (both directions x both frames x both preloads), physical encryption
  with random per-node counts (shared prefixes share counts, as the model requires), random bank, Kalevala EN27 and
  FI30 text with the eyes' opening tree (panels 0-2 share 24 letters after the frame, panels 6-8 share 20), panel 8
  copying panel 6's letters at raw c38..40 after a different stretch. The planted start must survive in both
  implementations, and its block must be found by the shared-history rebuild.
- C3 false copies (diagnostic, the analogue of W760's): impose equal readers at c38..40 on E4/W4 and on W4/E5,
  where the glyphs differ, and report rejection shares on the 95,382 starts.
- C4 nulls: the batch 47 header's 8 relabelled-glyph packets (one random bijection of glyph values on every body
  glyph from c1 on, c0 kept; Random(7760001)) and W745N's family b, the first 8 random deals (Random(7450002),
  period filter as W745N). Each null is rebuilt from scratch through the same code (its own shared-history start set)
  and decided under the same E4/E5 c38..40 constraint; report blocks, starts and survivors.

**Decision rule (fixed now).**
- NOTHING (the swap tape cannot copy plaintext across E4/E5's last rejoin under any count rule) if every one of the
  95,382 eye starts is rejected, with both implementations agreeing, and C1/C2 pass.
- If any start survives (with a verified physical replay): UNCLEAR. Report the survivor count against the 16 nulls;
  the survival is generic if at least half of the resolved nulls (those with a nonempty shared-history start set)
  also have survivors.
- Structural: if the eye pair is rejected and the false copies (C3) are rejected on the same starts, the rejection
  is a property of the rule, not of the eyes' equal glyphs.
- Caps: 60 minutes wall for the eye decision and 60 for the checker; unvisited or disagreeing starts are UNKNOWN.
- Fork length: X_4 on planted text under random whole-prefix counts (Kalevala, 20-letter burn-in, edit k = 1..4
  letters at offset 20, continuation shared, both languages), reported descriptively.

## What was run

All runs were local on Windows 11, with clang 21.1.8 `-O3 -std=c++17` and Python 3.12. At most two heavy processes ran
at once, and none were left running. The scripts are in `scripts/work/W776/`. `build.sh` copies W700's `fast.hpp`,
`phase.hpp` and `history.cpp` and turns three constants (seed, turn period, null flag) into macros, as W745N's
patch.sh did. No algorithmic line was changed.

- `core776.hpp`: the primary triple decomposition (`coupledU`) and the 2-D pair-matrix checker (`coupled2D`).
- `decide776.cpp`: loops over every setting like W724's rebuild (W700's `independent` prefilter, trie `evaluate`,
  all node masks). It cuts each block's starts into windows of up to 1,024 phases and couples the E4/E5 chains below
  their lowest common node L (raw c20 in every block). It re-evaluates from L to the root, extracts a witness for
  every survivor, and replays that witness physically. In `check` mode it also runs the checker with slot paths
  taken from a physical card array; it asserts that both slot methods agree, and it compares U over each window's
  exact range.
- `replay776.py` drives every run. It replays one witness per surviving block from the deal alone: card lists,
  direct swaps, `index` lookups, the bank, equal copied readers, and equal advances wherever hold-only coordinate
  prefixes are equal. Witnesses pass only in memory.
- `test776.cpp` is C1, `plants776.py` is C2, `payload776.py` makes the eye, relabel and deal inputs, and
  `nulls776.sh` runs the nulls. `fork776.py` measures fork length. `diag776.cpp` is a post-hoc diagnostic; its
  `#ifndef W776_NO_MAIN` guard in decide776.cpp was added after the Eye runs and changes no code.
  `replayneg776.py` is a replay sanity check, and `summarize776.py` writes the receipts.
- Order: C1, then C2, then the Eye decision with the checker (226 s), the false copies E4/W4 (174 s) and W4/E5
  (176 s), the 16 nulls, the diagnostic and the fork lengths.
- Nulls: relabelled packets use Random(7760001), as the note fixed before running; W745N's family b uses
  Random(7450002). Deal seeds and turn periods: 1678073675/1040, 156302629/3416, 321782457/588, 1017654644/630,
  508839941/270, 2121769323/462, 1629820056/210, 971779499/396.

## Results

**Controls** (`results/work/W776/c1_tiny.txt`, `c2_plants.txt`, `plants.jsonl`, `replay_negative.txt`).
- C1: 12,000 tiny decisions (1,000 random two-chain instances on the real tape, 12 start times each). Brute force
  over every count path gives 291 feasible and 11,709 infeasible cases. The primary and the checker match it on all
  12,000. Passed.
- C2: 8 plants (4 EN27, 4 FI30; both directions, frames and preloads). Every true start lies in the shared-history
  set and survives. The checker matches on all 88 windows. All 2,274 survivors (of 2,437 shared starts in those
  blocks) replay physically. In the Python replay, the witnesses of plants 0 and 5 pass, and declaring E4/W4 as the
  copied pair is refused. Passed.
  - Only 8 of the 24 planted copied positions have equal glyphs. Under this rule, copied text normally does not
    repeat the ciphertext.
- Python replay sanity: changing a single advance by +1 was refused in 26 of 54 cases. The accepted changes still
  encrypt the panels exactly, so they are themselves legal schedules.

**Eye decision** (`runs.json`, `blocks_eye_68.csv`).

| Copied pair at c38..40 | Glyphs there | Blocks / shared starts | Surviving starts | Blocks with a common reader triple |
|---|---|---|---|---|
| **E4/E5** | equal | 198 / 95,382 | **0** (checker: 1,315 windows, 0 mismatches) | **0** |
| E4/W4 (false copy) | different | 198 / 95,382 | 0 | 119 |
| W4/E5 (false copy) | different | 198 / 95,382 | 0 | 0 |

The rebuild reproduces W724/W700's 198 blocks and 95,382 starts. W700's independent recurrence (`checked`) agrees on
every block's root mask.

**Where E4/E5 fails** (post hoc, `diag_e4e5.txt`). Across all 1,315 windows the two chains share at least one
possible reader at c38 and at c40 in every window, and a common (c38, c40) pair in every window. They never share a
reader at c39, in any window. The c38 and c40 requests are the same hold-only coordinate in all 198 blocks; c39 is
a different coordinate in all 198. The E4/W4 false copy fails differently: it has common triples in 693 windows,
but timing back to the fork kills them.

**Nulls** (same code, each rebuilt from scratch). The shared-history start set was nonempty for all 16 nulls, so all
16 are resolved.

| Packets | Blocks / shared starts | Packets with survivors | Surviving starts |
|---|---|---|---|
| 8 relabelled glyphs | 1,906 / 1,147,258 | 5 (r0, r1, r3, r6, r7) | 87,758 |
| 8 random deals | 2,810 / 771,969 | 3 (d0, d3, d5) | 2,697 |

Every null survivor replayed physically (0 bad). Seven nulls, like the eyes, have no common triple in any block.
Unplanted pairs are therefore rejected often: both false copies, and 8 of 16 nulls, at every start.

**Fork length on plants** (`fork_x4.json`; 2,000 trials per cell, random settings, starts and per-prefix counts):
median X_4 = 40 (censored) in all eight cells. Share with X_4 ≤ 4: EN27 11.6/6.9/5.2/2.7% and FI30
10.9/6.2/4.6/2.8% for k = 1..4; censored 78-86%. After an edit, whole-prefix counts move the two panels to different
tape times, and the glyphs agree again only by chance. That is far slower than the eyes' 4, 4, 4, 1. This is
descriptive only (W758F).

## Limits

- **Scope.** The result covers W745/W700's menu only: full D, both frames and preloads, both tape directions,
  37-slot banks with lo 1..82 and step 1..40, all phases and charged ticks. Counts 0..82 are free per coordinate-trie
  node, which is the most general count rule in this family.
  - Under the copy premise, copied letters mean the same bank reader, as in W760.
  - Other reader sets, emission rules, multi-swap actions and other ciphers are not covered.
- **Proof.** It is an exact dynamic program with no search, so there are no proof trees. The rejection rests on two
  independent copy-coupling methods agreeing on every window: per-triple 1-D masks, and the 2-D pair matrix with
  physically simulated slot paths.
  - Both methods share W700's single-panel node masks and the reduce step from L to the root; W700's own
    independent recurrence checks the root masks.
  - C1 checks both methods exhaustively on small instances only.
- **Structural reading.** The c39 conflict is post hoc. The diagnostic counts common reader values per window; it
  does not prove why two coordinates never meet.
- **Generic rejection.** Rejection is common for unplanted pairs (half the nulls). So it does not show that the eyes
  differ from random packets. It shows only that this rule cannot carry the E4/E5 copy.
- **Other.** Witness checks for survivors were run on plants and nulls only, because the eyes had none. Times are wall
  clock. No language, plaintext, fitted recovery or gate.

## Next

- Close the swap tape for copies in all hold-based emission rules: run the same exact triple decomposition on W679's
  ring/near-class and other hold rules, and ask whether E4/E5's c39 coordinate split is ever bridgeable. About 60
  minutes, because the code here generalises directly.
- Turn the c39 observation into a proof. For this tape, show which pairs of hold-only coordinates can share a bank
  slot at times reachable from a common node within 19 steps, and why E4/E5's pair cannot. About 45 minutes.

WORK_SUMMARY id=W776 verdict=NOTHING readable=no gate=none eye_data=yes minutes=52
