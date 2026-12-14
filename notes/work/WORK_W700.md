# W700 — Reuse the deal’s swap sequence as a moving key (Codex worker, GPT-6, 2026-12-14 09:08:39–10:08:42 UTC)

## Result

**NOTHING.** Every one of the 128 specified rules used all 82 readable slots across the nine messages.
Every panel needed at least 51 distinct slots, ruling out any fixed reading with one slot per letter and at most 37 letters.
All 36 requested CANON82 panels re-encrypted exactly. None read as sustained English or Finnish.
The same small-alphabet obstruction survived shorter tapes, affine swap counts and unlimited warm-up under the stated rules.
Some relaxed timing tests allow more possibilities. They do not identify a working encoder or explain the bodies.

## Test as fixed before running

Fixed 2026-12-14 09:09:16 UTC before reading either derived input or decoding. Only [W700, batch 36](IDEA_QUEUE.md#batch-36-2026-12-14t082503z-ranking-job-by-worker-2). The deal and shared openings are known. This is a literal inverse and deterministic alphabet test, with no fitting, recovery gate, statistical discovery claim or held-out data.

* Take the 82 ordered pairs (82−t, j[t]) and D from `results/work/W671/deck.json`, t=0..81. Check all draws and decks independently from 234899046, multiplying by 16807 modulo p=2147483647 before each draw, j=floor((i·s+floor(p/2))/p). Check D9 and D stops (1465118639, 278659395) and deal c0 from slots 74..82 in both. Use `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Independently rebuild from `data/derived/trigrams.csv` digits. Index from c0. Reset to D for every panel at c1 or c3, keeping prior fields verbatim. Start with the preceding frame card swapped to zero, or leave D unchanged with slot zero reserved.
* At every event invert the current card to its slot r, fail on zero. Use the resulting rank 1..82 as the token. Run r or 83−r consecutive tape instructions. Start with index 0 or 9 forward, 81 or 8 backward. Wrap modulo 82. Carry the cursor or restart at this same origin every event, always retaining the live deck. Hold-last means execute the swaps, then locate the output anew and swap it to zero. Hold-first means swap it to zero before execution, skipping pairs involving slot zero but still charging them. Self-swaps cost a step. Thus 2 frames × 2 starts × 4 directed origins × 2 counts × 2 cursors × 2 holds = **128 settings** (see count correction below).
* Report per-panel and packet distinct r, first zero, first 38th distinct and first r>A for A=27,30. More than 37 distinct ranks rules out every fixed injective alphabet up to that size for that path. Fewer alone does not establish language. Record identical inverse paths separately from nominal counts. Read ranks 1..A for A–Z (EN), A–ZÅÄÖ (FI), space first and last, wherever complete. Also display ranks 1..82 in sorted CANON82 from `scripts/tier1_game_seeded_keyword_autokey.py` for the four advancing forward origin-zero r-count hold-last settings. Read every complete literal panel. Arbitrary numerical paths have no assigned text. Stop widening and flag sustained English or Finnish in even one panel. Require one rule, readable bodies on all nine and independent exact forward replay including framing for a solution. Otherwise a complete miss is NOTHING for this menu only. Failures of controls, disagreement and incomplete runs stay UNKNOWN.
* Compare physical inversion to composition of interval permutations, independently forward-encrypt all complete rank paths and literal readings. Before target decoding plant both prose languages (Python Random(700) draws windows from uppercase `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`, collapsing runs outside respective letters to a single space), repeated ranks across wraps, self-swaps, held cards moved by the tape, and illegal doubles. Check skipped zero pairs, full-turn counts, both resets and directions. Check forced faults independently.
* Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for the states, deal swaps, shuffle history, swap tapes, Fisher–Yates and cursors found no exact test. IDEAS 397d uses eight-swap actions. The keyword script supplies only a display. [W671](WORK_W671.md) verifies the deal, [W672](WORK_W672.md) tries clock-driven swaps, [W675](WORK_W675.md) generates action rows and [W679](WORK_W679.md) tests shared starts. Here the original array of deal instructions itself is reused, and the rank prescribes the distance.

Correction before inspecting any target output. I originally wrote 64 for the product above and corrected it to **128**. The first run completed the loops but failed its final row-count assertion before printing or saving any readings. Only the expected count in the assertion changed. All factors, methods and criteria stayed fixed.

### Follow-up 1 — every contiguous part of the shuffle

Fixed after primary inspection. Does the implementation cycle a shorter portion, e.g. just the nine deal instructions or the remaining 73? Use every nonempty linear interval [lo,hi) within the 82-pair log as its own cyclic tape, every index in the interval as the first instruction and both directions. The original slot labels stay fixed. Preserve the 32 combinations of frame, preload, count (still r or 83−r even on a short loop), carry/restart and hold. Enumerate 3,403 intervals, 95,284 interval/origin pairs, 6,098,176 nominal rules including the primary 128. No multiplicity claim. Count duplicate schedules such as direction on loops of length 1–2 nominally and identify aliases separately. No alphabet fitting.

For every panel count until the first zero or 38th distinct slot, retaining first EN/FI failures and exact support on survivors. A failure is an exact certificate for the ≤37 test regardless of the remaining suffix. Use two representations, independently built cyclic permutation products and physical swaps, verify every inverse decision or the equivalent interval and hold maps, replay the limiting witnesses and any survivors in Python. Require full independent forward replay and the primary batch rule for complete alphabet readings. No extra CANON82 names. Control with synthetic short loops including length one, wrap past either end, ignored instructions, planted language, and compare the embedded primary cells. No exclusion on any unverified or unfinished slice.

Also derive a schedule-independent necessary bound for partial tapes. Connect active slot pairs by undirected edges. A card initially outside the zero component stays in its component until first emitted, since a hold moves only the output and a card from slot zero. Thus each nonzero component containing such a requested card needs at least one distinct read slot. Count the resulting packet bound with the actual frame/start cases and audit on small exhaustive examples. This covers arbitrary omissions and count laws when the bound exceeds 37. Weaker bounds are inconclusive.

### Follow-up 2 — how long must a letter move?

Fixed while the interval scan ran. With D and either preload, the first rank is 54 at c1 or 49 for the first three panels at c3. These reject both literal alphabets before any swap. The six remaining c3 panels begin at rank 6. Can *any* movement count rescue those literal readings?

* Relax the full-log rule to independently varying 0..82 swaps per event. Test both holds, either preload, either direction and any origin. For carry the first two intervals are consecutive. For reset they start at the same origin. On the common three-symbol c3 prefix of those six panels, record the exact smallest attainable maximum rank for lengths 1..3 and survivor counts at 27,30,37. Enumerate the two lengths even for prefixes that fail early. Check all rank triples via independent physical and composed permutations. Also allow each of the two intervals its own origin and direction, as a still weaker constraint. No continuation inference from a legal triple.
* For a full-panel test allowing every rank-to-length table of the form 1+((a(r−1)+b) mod 82), a,b=0..81, include nonunits and constants. Keep the 82-pair log with all 164 directed origins, both holds, both cursor policies, starts and frames, 17,643,776 nominal rules. Both original counts are included. No name or action fitting. Require a ≤37 alphabet for E1 as a necessary condition on the packet. Stop E1 at the 38th distinct slot, and only for survivors test the remaining panels and union of ranks. Check EN27/FI30 in every panel to first out-of-range rank independently of packet failure (a proved impossible prefix suffices). Use the same reading and exact replay rules. Audit actions against direct interval products, test both languages and limiting witnesses, compare original counts on matching full-log cells. Count duplicated settings nominally. A failure only closes these count laws. Incomplete cases remain UNKNOWN.

### Follow-up 3 — any schedule of advances on the full tape

Fixed after the legal triples. Keep the 82-pair log, either direction, all origins, D and either preload, and **carry** the cursor. Relax each advance independently to any integer in [0,82], including zero. This removes even the requirement of a deterministic count law. Test only feasibility of slots 1..A for A=27,30,37. No paths, key tables, plaintext output or fitting. Count first failed indices per panel and allow different starts on every panel. The first ranks already settle c1 and the first c3 triple. Test the six remaining c3 lines completely. This is a restriction on physical slots, not the previous arbitrary 37-slot bound.

For hold-first use coordinates of cards on a copy of the tape that ignores holds but skips zero pairs. Its slot zero never moves. Holding simply swaps the observed glyph and the last held glyph in these coordinates, independent of all clock choices. Thus every requested coordinate is predetermined. At cumulative times t, keep it only if its current slot is legal. Expand the surviving times by [0,82] between requests. An empty set proves impossibility, and a nonempty terminal set is only compatibility with this relaxed timing.

For hold-last use a necessary test. An unrequested card cannot depart from its unheld trajectory until an earlier reachable endpoint puts that trajectory in slot zero. At each first occurrence enforce the trajectory slot if there was no such endpoint strictly before that event (times may tie). Otherwise relax it. Ignore repeats. Empty reachable times still exclude. Survival is inconclusive. Verify these first-failure bounds by independently applying interval unions versus Boolean propagation and direct slot movement versus prefix products. Compare both filters with exhaustive tiny timing schedules (exact for hold-first, no false rejections for hold-last), plus full-size bilingual plants. Test no new literal naming. Distinguish the two levels of evidence.

### Follow-up 4 — unlimited warm-up on the deal tape

Fixed after the interval and affine results. They retain the same initial deck, which forces the first ranks. Instead allow any number of pre-body instructions from D at the start of the log, continuing from the resulting phase or reversing direction. Forward and backward points on the orbit coincide because each elementary move is its own inverse. Include three policies. (i) Apply ordinary pairs then reserve the current top. (ii) Apply ordinary pairs then swap the preceding frame card to zero. (iii) Preload the frame card, then skip all pairs touching zero throughout warm-up. In each case reset the warmed cursor to that phase per panel. Test carry and restart at this phase, both holds and both original counts. Forwards at phase t start with t and backwards with t−1 mod 82. The c0 deal is always external. Covers D, D9 and identity at corresponding phases of the ordinary orbit.

Find the periods by exact cycle decomposition of the turn and verify by repeated physical deck equality. Enumerate all residues, not a sampled warm-up budget. Check each panel for zero, first 38th rank and EN/FI failures, replay all survivors independently including the initial orbit and read every legal literal output. Report nominal phase states (self-swaps and skipped instructions are charged), no statistical interpretation. Check planted texts, interval actions and phase returns including a backward traversal. A miss excludes this larger set of initial conditions only.

### Follow-up 5 — track cards displaced at zero

Fixed after 460 and 598 hold-last panel cases survived the necessary test at 27/30. Keep follow-up 3's unrestricted 0..82 carry schedules and all its starts. Tighten **only** the survivors, including the 37-slot diagnostic. Track for each future label a set of possible original coordinates at each time. Filter the requested glyph to slots in 1..A, propagate forced singletons, and merge predecessor coordinate sets by union over the allowed clock window. At the endpoint force the emitted glyph to the unheld coordinate of slot zero. Each other glyph can retain any of its coordinates outside this one and, if it could have been at zero, inherit any previous possible coordinate of the emitted glyph other than the zero coordinate. Retain all possibilities even if their histories are inconsistent. Stop on empty states. This is a one-sided proof only.

Check on exhaustive small cases, on plants, and require independent replay of any new exclusion by a second set-propagation implementation or provably tighter or equal trace. Use an overall 600-second native budget per implementation for this refinement. Unreplayed, surviving or unfinished cells stay UNKNOWN. No fitting or reading of latent schedules.

### Follow-up 6 — does a shifted alphabet rescue the carried hold-first clock?

Fixed after the exact hold-first result. Allow the 27, 30 or 37 slots to be **any cyclically contiguous block** on 1..82. Combine this with an arbitrary advance of 0..82 between emissions, and an unlimited warm-up with zero pairs skipped, beginning at D (ordinary reserved or preloaded) at tape index 0. Keep one common initial clock residue and direction, one frame and one block across all panels. Independent timings per panel are a relaxation of any actual deterministic rank law. Use both directions of the same orbit and c1/c3, for 82 × 2 × 2 × 2 = 656 cells per width. These are compatibility counts, not significance tests. Do not select or report paths or candidate texts.

Apply the fixed-coordinate argument of follow-up 3. Precompute membership at every residue of the full period. Propagate feasible terminal times backwards over the periodic clock by the union of 83 shifts, then intersect initial residues over panels. Count compatible blocks, initial clocks and maximum number of panels that pass at one phase. Find the exact minimum common width by monotone search for each frame, direction and preload (including the boundary and one less). Check boundary results by an independent interval recurrence, and test finite tiny orbits and full-length planted packets including wrap and both languages. A miss excludes the entire relaxed timing family for that width under these starting assumptions, while success demonstrates only a necessary condition.

### Follow-up 7 — equally spaced reader slots

Fixed after the forward width threshold of 39. Is contiguity essential? Keep follow-up 6's carried hold-first relaxation, arbitrary warm-up, one direction, one shared phase and 0..82 advances. Use every distinct step up to reversal, 1..40 modulo 82, and all 82 starts. Step 41 has period two and cannot supply these distinct slots. All other nonzero steps have period ≥41. Test widths 37, 30 and 27, using monotonicity of nested initial segments to skip smaller widths after an impossibility. Count packet-compatible blocks and total block/phase pairs across 26,240 nominal cells per width. The score is feasibility only. No path, inferred count law, plain letters, selected clock or recovered key.

Require exact agreement with follow-up 6 on step one, check independently generated slot masks, verify planted dispersed alphabets, replay every surviving block with a second period recurrence, and independently verify the rejection boundary for any universal negative. A compatible dispersed set refutes extending the contiguous bound to all sets in the relaxed model. It earns no credit for deterministic count laws. Incomplete cells stay UNKNOWN.

### Follow-up 8 — arbitrary advances with a restarting cursor

Fixed after testing carried clocks. The carried timing argument does not apply when the tape rewinds per event. Use D, either preload, every directed origin on the full tape, both holds and independently variable 0..82 swaps between emissions. As before c1 and the first c3 group fail literal slots at once. For the six other c3 lines test literal 1..27 and 1..30 by exact reachability on the first 12 encrypted symbols (c3 through c14), with a second tier through c18 for surviving prefixes. This tests each panel separately. No counts, keys, plaintexts or paths inferred from surviving states.

A state records only positions of the requested cards in the remaining test prefix. A transition reads the current position, rejects an invalid slot, then moves each retained position by the common prefix permutation and hold. Identical projected states at the same depth have identical futures. Prune a state if a future card cannot reach a legal slot by its next request even on a trajectory ignoring holds, crediting any earlier visit to zero as an unconditional escape. Check reachability with direct physical instruction updates and precomputed images, exhaustive tiny cases and planted bilingual prefixes. Allow at most 50,000 expanded projected states per case per tier, 450 seconds total native time. Unfinished cases remain UNKNOWN. A terminal state only means prefix compatibility under free counts, even when both implementations agree. No added literal displays.

### Follow-up 9 — one deterministic timing rule through shared prefixes

Fixed after 655 forward dispersed cells admitted some common phase at width 37 (none at 30). On follow-up 7's relaxed hold-first schedules, enforce the implications of one deterministic rule. Two panels that have requested the same sequence of original coordinates must have received the same ranks and advances so far if the number of swaps is a function of rank history alone, initialized identically. At the first different coordinate their ranks differ because the common phase is a permutation. Consequently a shared coordinate-prefix trie suffices for this relaxation, including when the preload card differs. No function or recovered text will be output.

For a trie node, intersect the feasible times of all child requests **before** backing up by 0..82, because the advance following the current rank must be the same at every copy. Then apply the current coordinate condition. Intersect the first-request sets without advancing. Compare with two controls, independent advances after the common start as in follow-up 7, and one shared time per absolute index even across different requests. The latter is a stronger clock-only restriction. Preserve frames, preloads, directions, start positions and steps. For each width 37 down to 27 count common blocks and block/time pairs. Stop a cell at the first infeasible independent width, since all its narrower sets are subsets. This bounds widths without recovering a table. Require exact agreement at 27,30,37 with follow-up 7, independently replay shared timing and test exhaustive tiny branches, including identical prefixes with incompatible successors and full-size plants. A surviving trie is compatibility with an arbitrary history-dependent schedule only, with no evidence for a fixed function of the current rank.

### Follow-up 10 — check restart contradictions by depth-first enumeration

Fixed after the projected breadth-first run capped, including on 19 planted controls. Keep the 12/16 tests, and replace the frontier by a depth-first Boolean decision over full physical decks with a cache of unsuccessful future-slot projections. Try prefixes of the tape in descending length. Prune a first use only when forward reachable slots of the undisturbed card cannot reach a reader, allowing a visit to zero to escape. Recompute the same panels including all 276 breadth-first contradictions, with priority to the contradictions. Require agreement on every joint decision, exhaustive small comparisons and separate decisions on the planted prefixes. Allow 100,000 distinct state expansions per tier and case, 300 seconds native total. Stop at an existence bit. No path recording or deterministic table, no extra literal reading. Preserve all prior cap labels, mark any unresolved second-run cells UNKNOWN and give a coverage reconciliation. If the second test misses a planted case by contradiction or disagrees, give the disputed screen no exclusion credit.

### Follow-up 11 — can a restarting prefix reach the end?

Fixed after the depth-first method decided all 7,872 short cells in under five native seconds. All 6,324 legal length-12 cases survived to 16. Test the same free advances to each panel end. Use forward distance pruning and the same descending Boolean recursion. Cache the positions of all remaining requested glyphs without truncating the key at 16. No path, text or table. Check every existing length-16 decision before extension. Check long plants from both books and compare cached suffix feasibility to exhaustive tiny cases. Give priority to testing every panel/hold/direction/width before the next origin. Cap each long search at 5,000 expanded states and the overall native extension at 360 seconds. Recheck any newly proved long contradiction by an independent complete-deck search with no projection merging, within 10,000 states per case. Count only verified negatives. All capped or unpaired cases remain UNKNOWN. A terminal branch supports the relaxation alone.

## What was run

Reproduce from the root with `sh scripts/work/W700/replay.sh`. This is a serial recipe. I ran the same stages with at most two heavy processes. Python on PATH was `python3` 3.9.6. Standard library only, Apple clang++ 21, C++17 -O3 with assertions. Native products went to `generated/work_W700/`. [Receipts](../../results/work/W700/) contain input hashes, settings or aggregate histograms, exceptions and replay checks. Seconds below are measured inner runs, excluding compilation and Python supervision, except for Python-only stages. They overlap. Each panel starts afresh. Time-limited extensions can reach different numbers of cells on another machine. The recorded caps apply only to those extensions. The 17 compact receipts total 839,175 bytes, largest 199,581 bytes. The staged budget check had no staged files. I checked the W700 files separately. The unit-step phase runs were also replayed after factoring out `phase.hpp` (105.11 and 98.36 seconds). All non-timing outputs matched. `audit.py` cross-checks the receipts and artifact sizes.

| Stage in [scripts/work/W700](../../scripts/work/W700/) | Receipt | Seconds |
|---|---|---:|
| `tape.py`, `summarize.py` | `primary.json` | 25.49 controls + 16.44 target |
| `intervals.py 1 82`, `intervals.cpp` | `intervals_1_82.json` | 229.97 |
| `components.py` | `components.json` | 25.12 |
| `input.py` into `triples.cpp` | `triples.txt` | 0.65 |
| `affine.py`, `affine.cpp` | `affine.json` | 174.72 |
| `clocks.py`, `clocks.cpp` | `clocks.json` | 72.56 |
| `warm.py`, `warm.cpp` | `warm.json` | 414.15 |
| `sets.py`, `sets.cpp` | `sets.json` | 600.37 + 600.10 |
| `phase.py ±1`, `phase.cpp` | `phase_1.json`, `phase_-1.json` | 95.10 + 88.86 |
| `stride.py ±1`, `stride.cpp` | `stride_1.json`, `stride_-1.json` | 424.35 + 312.07 |
| `reset.py`, `reset.cpp` | `reset.json` | 450.12 |
| `history.py ±1`, `history.cpp` | `history_1.json`, `history_-1.json` | 430.10 + 378.28 |
| `depth.py`, `depth.cpp` | `depth.json` | 4.82 |
| `long.py`, `long.cpp` | `long.json` | 360.04 |

## Results

### Primary

The 82 draw states, all indices and D matched the W671 receipt by W672's integer port and an independent Schrage update with remainder comparison. Both decks dealt **50 80 36 76 63 34 27 77 33**. The only self-swap is instruction 77, (5,5). Instructions 80 and 81 are (2,0) and (1,0). W672's data reader and a separate digit-by-digit CSV reconstruction agreed on all 1,036 glyphs.

A permutation gives exactly one slot for each observed card. After a successful event the emitted card is at zero, so a following double fails. Otherwise the rank fixes the number of instructions and the next cursor, including wrap. Induction from the known deck gives a unique path or a definite first rejection. Reserving D[0] without preloading forbids card 70 at the first event, which need not be the frame glyph. The no-double guarantee then applies within the encrypted string.

| Start | Paths | Ranks checked | Distinct per panel | Distinct per packet | First 38th distinct | First >27 and >30 |
|---|---:|---:|---:|---:|---|---|
| c1 | 576 | 65,728 | 51–74 | 82 | c41–c67 | c1 on all 576 |
| c3 | 576 | 64,576 | 51–73 | 82 | c42–c67 | c3 on 192, c4 on 240, c5 on 144 |

All 1,152 paths reached the end without slot zero. **Every panel by itself rules out every fixed injective reading of at most 37 ranks.** The shortest direct contradiction is D[54]=66 at c1. For c3 the first three require D[49]=48, the other six D[6]=49. Neither preload changes those ranks. No literal EN27 or FI30 panel completed under either space placement. All 128 packets of numerical paths differ. Within panel and frame there are 1,136 different paths, with 16 paired aliases differing only in hold timing for forward origin-zero restart. The receipt gives the exact pairs and first failures.

I read all 36 complete CANON82 panels, stored verbatim in `primary.json` under `readings`. None is sustained English or Finnish. For example, E1 begins `dqfP(n=lÖVj:2NO-` at c1 and `Y4rMT15pvByAnÅ8"` at c3 with D unchanged. All rank paths and displays re-encrypted exactly including the copied fields. The second implementation maps card positions through the inverse prefix gather at the interval end composed with the gather at its start, on two copies of the directed log. It agrees at every rank, cursor and post-event deck with direct swaps, including the final event.

The 512 prose controls (128 per language/order) and 128 mixed controls passed. They exercised repeated full turns, all ranks, 57,186 self-swaps, 57,230 skipped zero pairs, 36,491 displaced emissions, including 908 already at zero when held. All 640 injected doubles and 128 initial reserved-card faults failed at the exact position. No heuristic scores were used.

### Follow-up 1 results

All **54,883,584** nominal panel trials exceeded 37 distinct ranks, without a zero, over 2,844,523,808 decisions. First contradictions were c38–c82 at c1 and c40–c81 at c3. The latest first >27 was c14 and latest >30 was c15. The c82 witness is E1, interval [56,82), backwards from 63, D, r, restart, hold-last. Reversal duplicates at least 7,808 rules on length-one and length-two loops. Identical effects from skipped instructions or unread parts of an interval need not be different ciphers. These are coverage counts.

The shared `fast.hpp` checks each product built by physical swaps against prefix products on original slots, then checks every slot of each held action against the independent hold formula. The vectorized implementation is checked against scalar images. Python replays all 54 reported extrema, and the 1,152 overlapping primary panel failures match. All 64 interval controls passed. In development a test expected one extra output beyond the 38th distinct rank because it had already included 82. I truncated that control at the specified rejection, then reran the scan.

**A bound independent of movement counts.** Every initial slot contains a requested card in at least one panel under each frame/start pair. If at most k distinct nontrivial pairs are available across the packet, the slot graph has at least 83−k components. The first-emission argument above forces at least 82−k different readers outside the component containing zero. Thus even arbitrary order, repeated execution and arbitrary skips cannot rescue **k ≤ 44** under a shared ≤37-slot alphabet. This applies to any subset of the tape. Each nontrivial edge goes from a distinct higher slot to a smaller one, so a cycle would need two edges descending from its largest vertex. For contiguous intervals alone this bound suffices for 2,667/3,403 hold-last and 2,670/3,403 hold-first intervals. Exhaustive checks spanned all 64 simple four-slot graphs, all initial permutations, both holds and all nonempty reader subsets for four events (21,504 cases, 6,362,640 transitions).

### Follow-up 2 results

For the common c3–c5 triple 49,75,54, the smallest attainable maximum rank is 6, then 14, then 14. For either preload, each carry/hold combination has 45,833 legal triples at either A=27 or 30 among 1,129,796 choices. With restart it is 35,678 hold-last or 35,724 hold-first. Allowing independent origins and directions gives 185,286,544 choices per start/hold, also with many survivors. `triples.txt` reports total then (minimum maximum, ≤27, ≤30, ≤37) at each depth. The 15 possible pairs of remaining positions after the first event were sufficient to count every second transition. Direct marker decks independently checked each projected position.

All **17,643,776** affine rules fail E1 alone by c81 (c1) or c85 (c3), in 896,393,002 E1 decisions. No literal panel among 158,793,984 nominal rule/panel pairs completed. The latest first EN failure is c17, FI c19. All 48 controls passed, as did direct comparisons for all 5,248 E1 cases with the two original counts across 164 directed origins. Constant counts and short-period maps are included, without deduplication.

### Follow-up 3 results

For each hold and A the six initially viable c3 panels give 1,968 cases. Of these, hold-first admits **0, 0, 415** complete time sets at A=27,30,37. Every EN case fails by c53, every FI case by c54. Even with fully variable timing no single panel works in the first 30 slots under this carried hold-first rule. At 37, a feasible schedule on one panel need not apply to another.

The weaker hold-last filter leaves 460, 598 and 1,314 cases respectively. It rejects W2 at both 27 and 30 by c22. The two propagation routes agree. Exhausting 4,608 tiny cases (all four-glyph inputs on four slots, three tapes, three widths, both holds) found exact hold-first timing counts. The hold-last filter gave a different failure index or survival in 664 cases, always in the conservative direction. All 32 full-size language plants passed.

### Follow-up 4 results

One ordinary turn has cycles 79 and 4, so the deck and cursor repeat after 316 × 82 = 25,912 instructions. Skipping zero pairs gives cycles 59, 19, 4 and 1, hence 4,484 × 82 = 367,688 instructions. Physical traversal in both directions and powers of the turn agree. Rewinding 73 instructions from D yields D9 and rewinding 82 yields identity. These are alternative body starts after checking the original external deal.

| Policy | Panel trials | Illegal initial zero | First 38th distinct at latest |
|---|---:|---:|---|
| Ordinary, reserve top | 7,462,656 | 94,464 | c82 |
| Ordinary, preload after | 7,462,656 | 0 | c82 |
| Preload before, skip zero | 105,894,144 | 0 | c89 |

The 13,424,384 rules gave 120,819,456 panel trials and 6,120,363,176 decisions. All 120,724,992 paths without an initial rejection exceeded 37 slots. No literal panel completed. EN failed by c17 and FI by c19. All 60 controls and 162 extremum replays passed.

### Follow-up 5 results

The two refinements completed 1,790 and 1,883 of 2,372 previously unresolved cells, respectively, in 600.37 and 600.10 seconds including finishing the current cell. One gathers all active predecessor intervals at each change of the domain. The other scatters intervals onto a partition of the time axis. Both propagate the singleton of the demanded glyph when forced. Every paired failure index, terminal count and maximum number of intervals agreed. The 2,304 exhaustive tiny and 16 full-size hold-last controls per implementation had no false rejections.

| Slots | Initial unresolved | New verified contradictions | Paired survivors | Without both checks |
|---|---:|---:|---:|---:|
| 1..27 | 460 | 381 | 79 | 0 |
| 1..30 | 598 | 358 | 240 | 0 |
| 1..37 | 1,314 | 29 | 703 | 582 |

All 582 unpaired cases are **UNKNOWN**, including 93 reached only by the second implementation. Survivors at 27 were E3 / W4 / E5 (2 / 22 / 55). At 30 they were E3 / E4 / W4 / E5 (54 / 11 / 38 / 137). These are upper bounds on remaining possibilities. Merging domains discards correlations.

### Follow-up 6 results

Let G(x) be the current slot of original coordinate x under tape swaps alone. Since G fixes zero for hold-first, moving the observed card to zero exchanges that card's original coordinate with the previous held card's. No advance choices enter this exchange. With one membership bit per time residue, a request passes at t if G at t maps its coordinate to a permitted slot and the next request can pass somewhere from t through t+82. The last request needs only membership. A time on the cycle always lifts to an actual nonnegative warm-up and a feasible successor modulo the period lifts to an allowed step. Thus this recursion is exact for free counts.

No contiguous block at 27, 30 or 37 worked across the packet, among **241,203,328** nominal block/phase/settings per width. The best common phase at 27 accommodates zero panels, at 30 one, at 37 eight. The exact nine-panel minimum is **39** except for reverse c3 where it is **40**.

| Direction and start | Minimum width | Passing blocks at minimum, D / preload | Passing block and initial phase pairs, D / preload |
|---|---:|---:|---:|
| Forward c1 | 39 | 2 / 3 | 2,568 / 3,268 |
| Forward c3 | 39 | 2 / 2 | 399 / 877 |
| Backward c1 | 39 | 2 / 2 | 856 / 434 |
| Backward c3 | 40 | 4 / 4 | 5,290 / 5,903 |

The first implementation propagates 64-bit groups with cyclic padding. The second follows each slot through complete turns. Within a turn, possible preceding times are the prefix through the last feasible time in that turn and the suffix from the first feasible offset in the next turn. Intersect with the current permitted times. Every phase bit on the two sides of each minimum matched. Exhaustive three-event controls covered 729 tiny tape/block/request combinations. All 72 bilingual planted lines passed at their supplied residues. An initial plant generator selected the wrong language for one alphabet and stopped on an absent character before any phase test. The corpus index was corrected.

### Follow-up 7 results

Contiguity matters. At 37 slots the forward direction admits 655 of 13,120 blocks/settings, across 32 of 40 step sizes, with 1,423,714 common block/phase pairs. Backwards admits 537 across 34 steps, with 1,519,823 pairs. At 30 slots **none** of those 1,192 cases works. The other 25,048 already failed at 37. By nesting, no 27-slot case can work either. The 40 positive steps cover all orientations up to reversal of a finite arithmetic progression. The tests concern membership, so reversing the order of its readers does not affect the result.

The original generator uses modular multiplication. The replay builds the same sets by repeated addition, uses a turn-based slot trajectory and checks every phase bit through the last panel needed for a contradiction. Both directions reproduce the unit-step counts. All 72 dispersed language plants passed. The larger sets passed only a free-advance feasibility test. No language result follows.

### Follow-up 8 results

There are 7,872 restart panel/width cells. The 450.12-second breadth-first run reached 3,851 in enumeration order. All 4,608 tiny comparisons passed. Of 32 language plants, 13 reached a terminal state and 19 hit the frontier limit. The limit was also applied if the next frontier itself exceeded the full-tier capacity of 50,000 states. No closed claim rests on this run alone.

| Slots | Reached | 12 impossible | 12 capped | 12 feasible | Of feasible, 16 feasible / capped |
|---|---:|---:|---:|---:|---:|
| 1..27 | 1,926 | 160 | 36 | 1,730 | 392 / 1,338 |
| 1..30 | 1,925 | 116 | 42 | 1,767 | 354 / 1,413 |

The remaining 4,021 cells were not reached. Caps are UNKNOWN, including the 19 controls. The positions of the cards requested by the suffix suffice to simulate all future actions on it. Discarding earlier coordinates therefore merges equivalent prefixes without making an impossible transition legal. The extra pruning step grants immediate success to any individual future card that could reach zero before it is needed, a deliberately optimistic test.

### Follow-up 9 results

For a fixed prefix, all copies must use the same next advance. That requires a common next time among the possible continuations, within 82 steps. Taking an earlier-time union separately for each child would permit different advances before the fork. I used an explicit trie and independently grouped sorted request sequences by common prefix for the replay. The stricter clock-only test instead groups all requests at the same index.

| Width | Independent blocks | Independent block/phase pairs | Shared-prefix blocks | Shared-prefix block/phase pairs | Clock-only blocks |
|---|---:|---:|---:|---:|---:|
| 27–33, each | 0 | 0 | 0 | 0 | 0 |
| 34 | 42 | 12,361 | 1 | 125 | 0 |
| 35 | 169 | 220,282 | 18 | 4,708 | 0 |
| 36 | 491 | 749,993 | 52 | 16,925 | 0 |
| 37 | 1,192 | 2,943,537 | 198 | 95,382 | 0 |

The only shared-history block at width 34 uses forward motion. No common **index-only** clock works even with 37 equally spaced readers and the full warm-up orbit in this carried hold-first model. Every tested shared-timing phase bit matched its replay. The remaining cases already failed independent timing. The independent counts agreed with follow-up 7. Of 2,187 exhaustive tiny two-panel tests, 480 distinguish separate choices from shared advances. All 16 full-size nine-line controls using common clocks passed. Existence for a rule depending on the entire history says nothing about whether one count per rank works.

### Follow-up 10 results

The depth-first implementation finished all 7,872 short cells in 4.82 seconds. On the 4,519 jointly decided tiers it agreed exactly, including all 276 earlier failures. It passed all 4,608 tiny cases and all 32 planted prefixes. The previous run's caps remain recorded separately. At 27 slots, 872 cases failed by length 12 and 3,064 survived through 16. At 30 the counts were 676 and 3,260. No additional rejection appeared at the second tier. The second method can return on a first feasible branch instead of storing an entire frontier, which matters on these short, frequently compatible prefixes.

### Follow-up 11 results

All 7,872 short decisions repeated. Both implementations passed all 4,608 tiny controls and 16 full-size language plants with full-turn advances. Of 6,324 cases reaching the long tier, the run visited 3,943 before its time limit. There were **no new proved contradictions**. The first implementation returned feasibility for 770 cells spanning all six tested panels at both widths. These are single-panel Boolean results only. There was no new rejection to submit for independent exclusion verification.

| Slots | Compatible with free advances | State cap | Not reached by time limit |
|---|---:|---:|---:|
| 1..27 | 231 | 1,693 | 1,140 |
| 1..30 | 539 | 1,480 | 1,241 |

The 5,554 unfinished long tests remain UNKNOWN. The freedom to choose advances independently can keep some inputs in range. No fixed count law, text or key was selected by this feasibility check.

## Limits

The direct obstruction uses one fixed physical slot per letter. Multiple slots for one letter, changing letter-to-slot assignments, a different initial shuffle, other frame handling or a different move law remain open. I tested the count, interval and warm-up extensions separately. Their nominal counts overlap. A 38th distinct slot is a contradiction even before a panel ends, while a legal prefix alone says little. No statistical test of the already published deal, fitted unknown-key recovery or planted recovery gate was run. All timing relaxations report compatibility or contradictions only. Time and state caps remain UNKNOWN.

## Next

* For the 198 width-37 shared-history cases, propagate the necessary equality of advances when the **same rank** recurs after different prefixes. Test feasibility only, with no table reconstruction. Estimated cost 45–75 minutes. This would test the difference between arbitrary prefix memory and a single permanent count per rank.

WORK_SUMMARY id=W700 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
