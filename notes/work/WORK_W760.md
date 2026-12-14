# W760 — Can the two-reader swap rule carry the repeated passages? (Claude Opus agent, claude-opus-5-5, 15:20–16:04 UTC)

## Result

**The two-reader swap tape cannot carry all the repeated passages as copied text: with E4/E5's copies added, all
43,955 remaining starts are rejected.** Each rejection has a proof that an independent checker replayed. The rule
already fails at the root with E4/E5 c38..40 alone. With only E1/W1's copies (c29..32, c37..49), one verified witness
exists, at W745's own start. Native and independent Python replays reproduce all nine panels with equal readers at
all 17 copied positions. So the full copy premise is excluded within W745's menu, together with W745's 51,427 earlier
exclusions. The E1/W1-only premise stays compatible, and W745N shows compatibility with this rule is generic. A
post-hoc check finds the same rejection when equal readers are imposed at c38..40 on E4/W4 or W4/E5, where the glyphs
differ. So the exclusion comes from the rule's structure, not from anything special in the eyes' equal glyphs. No
plaintext, letter names or count table were produced.

## Test as fixed before running

Written at 15:30 UTC, before any copy-constrained decision on Eye data. Tier 1 Boolean decision; no language, no
names, no retained count table, reader string or witness; no fitted recovery, no gate.

**Model (unchanged from W745).** Full deal D from identity, seed 234899046, p=2^31-1, rounding draws; c0 (and 66,5 in
the c3 frame) external; frames c1/c3; untreated or "preceding frame card to slot zero" preload; every panel reset;
the 82 recorded swaps replayed forward or reversed as a tape (self-swaps and skipped swaps with zero cost a tick);
common unrolled start phase in [0, 367,688); 37-slot banks {1+((lo-1+i*step) mod 82)}, lo 1..82, step 1..40; emit at
reader r in the bank, exchange r with slot zero, then spend 0..82 ticks given by ONE function of the ordered pair
(previous reader, current reader), previous reader 0 at the first glyph; no advance after a panel's last glyph.

**Inputs and recheck.** Rebuild W745's split with its own code (W724 rebuild/pair/paircheck, W700 history) under
local paths. Require 198 blocks / 95,382 shared-history starts, 51,427 prior exclusions (51,036 group + 391 singleton), 43,955
unresolved starts in 1,062 intervals, and the W745 SHA-256 of `order` and `phases`
(88893127…, 92bdd7a5…). Only the 43,955 unresolved starts are decided; the 51,427 stay excluded a fortiori (adding
constraints cannot revive them).

**Copy premise (the only new constraint).** If the eyes' repeated passages are copied plaintext, the same letter,
hence the same bank reader, is read in both panels at every copied position (raw indices include c0):
- Tier 1 (E1/W1): reader(E1,c_k) = reader(W1,c_k) for k = 29..32 and 37..49 (17 equalities).
- Tier 2 (stronger): Tier 1 plus reader(E4,c_k) = reader(E5,c_k) for k = 25..27, 29..31, 38..40 (9 more).
No equality is imposed at the first glyph after a fork other than these, and nothing about the count spent at the
first copied reader of a run (its preceding reader differs). From the second copied reader on, the pair is shared, so
the counts and the unrolled time difference between the two panels are implied by the pair function itself.

**Method.** Copy W745's joint solver (`joint.hpp`) into `scripts/work/W760/joint760.hpp` and add: (a) reader-equality
propagation between each copied node pair on the shared trie (intersect the sets of readers still supported at the two
nodes; delete rows with other readers; re-queue both nodes' edges), queued together with W745's edge revisions;
(b) in the candidate path, if no pair conflict remains but some copied pair reads different readers, split on the
reader of one copied node (that reader versus all others) — a partition of all solutions; (c) negative proofs record
both pair cuts and node-reader cuts. All other W745 logic (interval rows, forced-pair domain restriction,
conflict-directed restarts with the same seed/priority rules, 200,000-split cap) unchanged.
Order: the W745-witness interval (block 24, phase 338,790) first, then W745's `order` (shortest interval first, then
block, then low end), skipping that one. Each interval: Tier 2 first. Tier 2 verified existence implies Tier 1
existence. If Tier 2 is rejected, decide Tier 1 on the same interval. Stop each tier at its first verified existence
(once Tier 1 exists, later intervals are not needed for it; Tier 2 continues until its own existence).
**Budget:** 200,000 splits per interval and tier; 1,800 s per implementation (native decision incl. its physical proof
replay, measured by wall clock as a conservative bound for CPU; the Python replay separately). Unvisited or capped
intervals are UNKNOWN.

**Verification.** Negative: each rejected interval's full proof tree is replayed by a second implementation
(`physical760.hpp`, from W745 `physical_check.hpp`: turn-sized bit sets, physical card lookup per tick, no intervals,
no candidate paths) extended with the same copy equalities and node cuts; every leaf must become empty from the
initial interval and explicit cuts only, and the tree must be a complete binary cover. Unverified = UNKNOWN.
Positive: (1) native forward replay (W745 `forward.hpp`) plus a check that the copied positions read equal readers;
(2) an independent Python replay (W745 `decision.py` verify(), extended with the copy equalities) fed the anonymous
advances through an in-memory pipe; both must reproduce all nine panels including frames, with every repeated pair
equal. Nothing of a witness is written to disk.

**Controls (run before the Eye decision; failure stops the Eye run).**
- C1 tiny exhaustive: W745's toy (4 cards, 3-swap tape, period 9, slots 1..2 usable, counts 0..3, two lines of four
  visits, both directions, nine phases, all 4,096 pair functions). Oracle = physical enumeration of all (function,
  line pair) with the copy constraint "line 0 and line 1 read equal readers at visits {2,3}" (and separately {1,2,3}).
  The copy solver must match the oracle on every (output pair, phase, direction). This exhaustively includes glyph
  matches with unequal readers and unequal glyphs with equal readers.
- C2 full-size bilingual copy plants: 8 nine-panel plants (both directions x both frames x both preloads; EN27 and
  FI30 Kalevala as W745; keyed alphabets; random pair functions from Python Random(760)) where panel 1 copies panel 0's
  plaintext at E1/W1's copied raw positions and panel 8 copies panel 6's at E4/E5's, with different text before, so
  the copies start at different tape phases. Supplied path must satisfy the copy-constrained propagation (no
  rejection); the unsupplied solver must find a verified witness on the short versions (through raw c40/c49 so every
  copy run is included); full-length unsupplied attempts are counted separately (capped = UNKNOWN, not a failure).
  Delayed agreement: in half the plants the declared copy constraints are imposed only from the second copied position
  of each run (sub-runs), and must still be found. Glyph matches with unequal readers: reported as a diagnostic in C1.

**Decision rule.** Tier X verified existence on some start: UNCLEAR (the copy premise is compatible with the rule;
report the witness's anonymous structure as one example, not as forced). Every one of the 43,955 starts rejected with
verified proofs at Tier 1: NOTHING — under the copy premise the two-reader swap tape (this menu) cannot produce the
eyes; Tier 2 rejection alone (Tier 1 open) closes only Tier 2. Any capped/unvisited start leaves that tier UNKNOWN
(partial) for those starts. A rejection applies only under its copy premise.

*Implementation note (no rule change).* A copy constraint needs state rows at both nodes, and W745's trie keeps rows
only at nonterminal visits. C1 therefore used copy sets among the three nonterminal visits: {2}, {1,2}, {0,1,2} and
{0,2}, all exhaustive. The Eye copies all sit at nonterminal visits.

### Follow-up 1 — fixed at 15:37 UTC after the controls, before any Eye decision

C1 passed (all 472,392 tiny decisions match the copy oracle). C2: all 8 supplied paths survive the copy-constrained
propagation and replay, but with W745's split order only 6/8 short versions were found within 200,000 splits (plants 1
and 7, both delayed variants, capped), so the C2 rule as written FAILED. A copy-first candidate order (split a copy
conflict before any pair conflict; otherwise identical) passes C1 with fewer splits and finds 7/8 short versions
(plant 3 capped; plants 1 and 7 now found). No order passes all eight. Amended rule: the Eye run uses the copy-first
order; the C2 positive-power shortfall is reported; it does not affect negatives, which are accepted only with a
complete proof replayed by the separate physical checker; caps stay UNKNOWN and a cap is no evidence either way.
Added diagnostics (no effect on verdicts): whether W745's copy-free joint propagation alone rejects each interval, and,
for one-leaf copy proofs that need the copies, that the physical checker refuses the same proof with the copy
equalities removed. Python copy replay was checked on all 8 plants (8,352 events) and refused 8/8 wrongly declared
copies.

## What was run

Everything ran locally on Windows 11, clang 21.1.8 `-O3 -std=c++17` and Python 3.12. At most two processes ran at
once. Wall-clock time is reported, and it bounds CPU time. The scripts are in `scripts/work/W760/`; `reproduce.sh`
lists the steps.

* **Rebuild.** W745's `prepare745.split()` uses W724's rebuild, pair and paircheck plus W700's history code without
  changes. It gave 1,192 / 2,943,537 independent-history blocks and starts, and 198 / 95,382 shared-history ones.
  The pair filter rejected 51,036 groups and 391 singletons, 51,427 starts in all; physical paircheck confirmed all
  of them. That leaves 43,955 starts in 1,062 intervals, the widest 179. The `order` and `phases` files match W745's
  SHA-256 (88893127…, 92bdd7a5…) after CRLF→LF normalisation, because Windows writes text files with CRLF. Times:
  rebuild 184 s, pair 285 s, paircheck 25 s.
* **Solver.** `joint760.hpp` is W745's `joint.hpp` plus three things. It propagates reader equality between copied
  node pairs. It splits on a node's reader when a candidate path breaks a copy. It records node cuts in the proof.
  `physical760.hpp` is W745's bit-set checker plus the same equalities and node cuts. It finds copied nodes
  independently, by walking each panel to the depth on the physical tree. `forward760.hpp` exposes the physically
  recovered reader slots. `decide760.cpp` runs the Eye decision, and `decision760.py` drives it. The driver also runs
  W745's `verify()`, extended to check copy equality, on any witness. The witness's advances pass in memory only.
* **Controls.** `test760.cpp` runs C1 (tiny exhaustive) and C2 (plants generated by `controls760.py`, Random(760)).
  `decision760.py plants` replays the plants in Python.
* **Eye decision.** One run of `decision760.py decision`, copy-first order, 177 s. I meant to run a 3-interval smoke
  test first, but the interval limit went in as the wrong argument. So this first call ran the complete fixed decision
  over all 1,062 intervals. It is the only Eye decision run and is reported as is.
* **Post hoc, after the Eye decision; no effect on the verdict.** `diag760.cpp forced` counts the readers and counts
  forced at the root of the Tier-1 witness interval. `diag760.cpp diag` tests each run alone, and "false copies" at
  the same positions in panel pairs whose glyphs differ there. It uses root propagation only, without search, and the
  physical checker replays every rejection. `receipts760.py` writes the compact receipts.

## Results

**Controls** (`results/work/W760/controls.json`).

| Control | W745 split order | Copy-first order (used on the Eyes) |
|---|---|---|
| C1: 472,392 tiny cases (4 copy sets × 118,098) matching the exhaustive oracle | all | all |
| C1: total splits / node-reader splits | 99,444 / 51,471 | 79,803 / 56,202 |
| C2: supplied path survives copy propagation and replays with equal readers | 8/8 | 8/8 |
| C2: short version (through raw c52) found and verified, unsupplied | 6/8 (plants 1, 7 capped) | 7/8 (plant 3 capped) |
| C2: full version found within 30 s, unsupplied | 6/8 | 5/8 (others timed out) |

* C1: 174,288 cases are feasible without copies and 78,828 with them. Root propagation alone rejects 76,404. 25,056
  copy-infeasible cases need branching, and all are proved. 132 cases have equal requested coordinates at the copied
  visits and are feasible without copies but not with them: glyph matches that cannot have equal readers.
* C2: only 11 of 188 truly copied positions produce equal glyphs. Copying plaintext under this rule normally does not
  repeat the ciphertext, because the two panels' decks and tape times differ. The Python copy replay passed on all 8
  plants (8,352 events) and refused 8 of 8 deliberately misdeclared copies.

**Eye decision** (`results/work/W760/decision.json`, `intervals.csv`).

| Tier | Copied positions | Starts rejected (verified proof) | Verified existence | Capped / unvisited |
|---|---|---|---|---|
| 2 | E1/W1 c29..32, c37..49 + E4/E5 c25..27, c29..31, c38..40 | **43,955 / 43,955** (1,062 intervals) | none | 0 / 0 |
| 1 | E1/W1 c29..32, c37..49 | (stopped at the first existence) | **yes**, first interval | — |

* **Tier 2.** Every interval is rejected by root propagation with 0 splits. All 1,062 one-leaf proofs were replayed
  by the physical checker with 81,225,294 physical interval audits, and all were confirmed.
  - W745's copy-free propagation alone already rejects 10,443 of these starts, which W745 had not visited. The other
    33,512 need the copies.
  - Checker sanity: all 789 one-leaf proofs that need the copies were refused when the copies were removed.
  - Adding the 51,427 earlier exclusions and the starts excluded by history, **no start in W745's menu satisfies the
    Tier-2 copy premise.**
* **Tier 1** is compatible at block 24, phase 338,790. The setting is reverse tape, frame c3, preload 5, lo 49,
  step 25. It took 275 splits, 2 of them node splits.
  - The witness has 1,009 emitted and 27 external glyphs and 1,000 advances. It uses 684 distinct pair cells (W745:
    679). All 316 repeated uses agree.
  - Native forward replay with the copy check passed, and so did the independent Python replay.
  - What the copies force at the root of that interval, true for every solution: 20 of the 34 copied nodes have a
    single possible reader (13 without the copies). Only 2 pair counts are fixed, the same 2 as without the copies.
    So the copies fix readers but no additional count. The witness itself was not kept, and no letters were
    inferred.

**Post-hoc diagnostics** (`diag.json`): root rejections of the 43,955 starts, each replayed by the physical checker.

| Equal readers imposed at | Glyphs there | Starts rejected at root |
|---|---|---|
| E4/E5 c25..27, c29..31, c38..40 (all three) | equal | 43,955 |
| E4/E5 c25..27 | equal | 16,535 |
| E4/E5 c29..31 | equal | 15,592 |
| **E4/E5 c38..40** | equal | **43,955** |
| E1/W1 c29..32 | equal | 17,906 |
| E1/W1 c37..49 | equal | 33,214 (10,741 survive the root) |
| E4/W4 c38..40; W4/E5 c38..40 (false copies) | different | 43,955; 43,955 |
| E1/E2 c37..49; W1/E2 c37..49 (false copies) | different | 43,955; 43,955 |

* **Why c38..40 fails.** In the hold-only coordinates, E4/E5 c39 (glyph 54) sits at different coordinates in all four
  frame/preload settings. Both panels read 54 at c35, and different c36 glyphs (79 and 5) put it down in different
  places.
  - With the same reader at the same tape time, the two panels would emit different cards at c39. So the panels must
    be at different tape times at c39 and c40.
  - From c39 on the pair is shared, so that time offset cannot change. Within W745's menu no start allows it.
* **Why E1/W1 survives.** At E1/W1 all 17 copied glyphs share coordinates in 3 of 4 settings (c1 with preload: c43,
  c45, c48 differ). Equal readers can then come from equal tape times.
* **False copies.** Unequal glyphs at the same positions are rejected everywhere, for c37..49 as well. The rule cannot
  read the same letters in two panels where the glyphs differ. It can do so only where the glyphs and coordinates
  agree, as in E1/W1.

## Limits

* **Scope.** The exclusion holds only under the copy premise: copied plaintext means the same bank reader. It covers
  only W745's menu: full D, both frames and preloads, both tape directions, 37-slot banks with lo 1..82 and step
  1..40, all phases, charged ticks, and one pair function with counts 0..82.
  - It says nothing about other reader sets, three-reader or longer-history count rules, or other ciphers.
  - It does not show that the eyes' repeated passages are copies.
* **Proofs.** Negative proofs rest on two implementations of the same propagation semantics. Copied-node placement is
  shared through `copies.hpp`: depth = raw index − frame start.
  - C1 checks the copy logic exhaustively only on the tiny model.
  - The full-size checker was validated only by the refusal test and by the plants not being rejected.
* **Search power.** The C2 positive-power rule as written failed: no order found all 8 short plants. On the Eyes this
  only matters for Tier 1. Tier 1 was stopped at its first witness, and Tier 2 needed no search.
* **Other.** Diagnostics are post hoc and use root propagation only. I measured wall time, not CPU time. No language
  or plaintext, no fitted recovery and no gate.

## Next

* **Does the c38..40 exclusion hold for any count rule on this tape?** Drop the pair function, letting each trie
  node's count be free (W700's whole-prefix dependence), keep only the E4/E5 c38..40 equal readers, and decide all
  95,382 shared-history starts with physical proofs. If this is also empty, then no count schedule lets the swap tape
  copy plaintext across E4/E5's last rejoin. About 45 minutes.
* **Does E4/E5 c39 refute every hold-based emission rule under the copy premise?** In those rules (W679 ring and
  near-class, W700 moving key), reading a card moves it into slot zero. The c39 case is 54 read at c35 in both panels
  and put down differently at c36. Ask which of these rules need an independent clock offset to copy it, using the
  same false-copy control. About 60 minutes.

WORK_SUMMARY id=W760 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=44
