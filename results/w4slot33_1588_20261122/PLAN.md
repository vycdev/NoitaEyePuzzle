# W4SLOT33 frozen search plan

Use the open step 1584 practice plants with the supplied floor readers, nine-body geometry and full text. There are no copy ties. Stage 0 pins the English and Finnish plant, key and shuffle at each size. The 29-card dependency resolves to exact open step 1581 files, including the hashed source packets used to materialize the two shuffles. Start the 3.5-hour clock at the instant in START.json and measure macOS awake seconds.

## Exact encoding

A reset permutation maps physical slots to observed glyph IDs. A one-hot row and column at reset gives a bijection, with binary glyph words linked to those reset literals. Names remain in the eager formula's physical anchor convention. Each letter has between zero and four selected physical endpoints in strictly increasing order. Exactly one table entry selects identity, swap, 3-cycle, or a derangement on all four endpoints. Both orientations of the 3-cycle, the three pairs of swaps and all six 4-cycles are present.

The state is the glyph word at each position before emission. One trie node shares this state across the same supplied plaintext prefix. The given glyph fixes the reader word. At a transition the source is first advanced cyclically. An unselected endpoint copies its glyph word directly. At a selected endpoint the formula copies the advanced source glyph according to the chosen pull permutation. This gives the eager W4 transition exactly. Every legal row picks one sorted endpoint tuple and one pattern. Each legal key and replay extends to a model, and every model projects to a legal key that gives the supplied replay. The final transition of a body does not affect its emissions.

Both variants add implications of adjacent and repeated glyph observations. Two-step equalities link the unique outgoing arc at the first anchor with the unique incoming arc at the second anchor. For repeat gaps of three through five, one-bit glyph indicators pass through the intervening moves. Straight paths from an emitted glyph require a moved endpoint when the pure advance first disagrees with an observation. Exactly one touched endpoint along a straight path cannot both divert the glyph and return it. All these clauses follow from the deck transitions.

- **Route** gathers each selected source word. Key-only selectors combine the pattern and physical endpoints before scattering that word back to its selected destination.
- **Split** gathers before and after words with the same physical endpoint selectors. Each transition links the gathered words through the chosen four-slot pattern.

Both have O(N log N) transport clauses per step and O(N log N) binary state variables per step. The reset bijection and cached concrete-arc clauses are separate key costs. The 5-, 6- and 7-card controls enumerate all row permutations and compare projected message keys against brute force and eager W4, including impossible observations. All twelve English and Finnish formula/variant combinations at 29, 33 and 37 must accept the supplied key as SAT. Count both variants at all six sizes and fit log-log slopes over the English formulas.

## Ordered runs and stops

| Stage | Awake allocation | Actions |
| --- | ---: | --- |
| 0 | 900 s | Check disk and memory, pin all inputs and independently replay the retained 1586 English certificate. Stop on a failure. |
| 1 | 3,600 s | Run toy checks, supplied-key checks and counts. Stop on a counterexample. Commit this plan and the tested encoder before free search. |
| 2 | 1,500 s | Route 29 English at 600 s, eager 29 English seed-a at 300 s on the same machine load, route 29 Finnish at 600 s. Compare with 1586 English 44.984753 CPU s and the 1584/1581 Finnish 103.10 CPU s. If neither slot search certifies, go directly to scaling. |
| 3 | 3,000 s | Route then split on 33 English, nominally 1,200 s each. Stop on first certified plant. Always reserve 600 s for its triggered same-variant shuffle. Then run the same variant on 33 Finnish at 1,200 s if the stage can accommodate the full cap. |
| 4 | 1,810 s | After a 33 English certificate, run its variant on 37 English at 1,200 s and reserve 600 s for a triggered shuffle. |
| 5 | 1,800 s | Keyed SAT and load measurement at 43 and 57 English with the winning variant, or route by default. Project 83 load from the larger observed bytes per literal times 83 literals, plus 35% and 64 MiB. If the projection is below 5 GiB, load and check 83 English with its key assumed. |

Every free-search certificate must replay all nine bodies in both directions and match every emission-relevant entry of the planted rows. Check against the planted answer only after the search has returned. A SAT matched shuffle triggers a soundness stop. When time forces omissions, drop 37 first, then 33 Finnish, then the second 33 variant. Preserve the scaling reserve and any triggered shuffle. Poll one single-thread child at a time, launch above the specified 6 GiB disk and 7 GiB free-plus-inactive floors, and reap at its cap or the 6 GiB RSS watchdog. Native counters in a killed child's last snapshot are lower bounds. Every run reports system plus user CPU time.

Use SLOT-READS-37 or SLOT-READS-33 if the matching English practice certificate passes. Report the Finnish outcome when applicable. Use SLOT-FITS-83 for a keyed 83-card fit without a 33 English certificate. Use SLOT-SLOWER for the bounded search stop if there is no 83 fit. Input or replay pin failure gives STAGE0-FAIL. A legal-key mismatch with the exactness oracles, a planted key rejected by the formula or a shuffle soundness alarm gives SLOT-FAIL. Resource and time caps leave uncompleted searches unresolved. These are whole-text controls on synthetic data with no Eye run and no recovery-gate credit.
