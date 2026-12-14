# W675 — Build per-letter deck actions from the same generator and decode (Codex worker 6, GPT-6, 2026-12-14 06:21:06–07:31:47 UTC)

## Result

The shuffle reproduced the nine dealt cards. Card 66 must come next, but none of the next 30 shuffles moves it to the top of D.
No fixed key completed even one message across 515,868,336 nominal message trials. The longest literal prefix was 18 symbols.
Even choosing any 30 of the first 83 action rows cannot rescue the declared fixed-slot continuation.
Some paths survive when a reader may use different actions on different visits. Those paths supply no fixed-key decode, and the puzzle remains open.

## Test as fixed before running

Fixed before opening either derived input, 2026-12-14. Only W675. The known deal and the shared 66,5 were already supplied. No held-out claim. The worker owns this note, `scripts/work/W675/`, `results/work/W675/` and ignored `generated/work_W675/`. Data allowlist is `data/derived/messages.json` (primary) and `data/derived/trigrams.csv` (independent replay). Use natural E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Require lengths 99,103,118,102,137,124,119,120,114 and the advertised deal. No reads across resets.

The targeted ledger/map searches found no occurrence of either numeric state. Related work includes the [October seeded screen](../RNG_SEEDED_DECKS_20261024.md), ledger rows under RNG-seeded decks and letter-CRC XGAK, and the map's full-XGAK work. The seeded screen uses other adapters, numeric seed ranges and a six-opening test. CRC keys use removal sampling. Here use the posted raw state and rounded descending loop, test *each* entire message independently, and retain every colliding path. Conventions come from `scripts/rng_seeded_decks_20261024.py` (oracle_key/encode), `scripts/class_xgak.py`, `scripts/tier1_game_seeded_xgak.py`, `scripts/tier1_letter_crc_xgak.py` and [the near-class definition](../NEAR_CLASS_HYBRID_20261025.md). Position-conditioned gathers implement the same state update as the materialized GAK view. No new static substitution or stream-offset test.

- From B=234899046 shuffle 0..82 with p=2147483647, for i=82 down to 1 advance s=16807s mod p then swap i and floor((is+floor(p/2))/p). Check D against all 83 queue entries and final state H=278659395. Each subsequent shuffle starts with a fresh sorted list, same rule. Row index t starts at 0.
- 17 row schedules. The primary is continuing from H without gaps. Also for b=B,H and k=t,t+1 start each row at b+k or b·16807^k mod p, and at `scripts/noita_native_rng.seed_state(b,k,0)` or `seed_state(b,0,k)`. The coordinate schedules are explicit SetRandomSeed-style hypotheses using the local port. No W674 note was available here at declaration. Always use posted rounding after seeding. Shorter shuffles use length minus one draws. If a reader shuffle precedes action rows, it counts as a row.
- EN A–Z and FI A–ZÅÄÖ, each with space first and last. Let A be the alphabet size. Reset to D or identity on each message. Frames are skip c0 as dealt nonce, include c0 as the first encrypted character, or read c0 as initial top after swapping or cutting that card to the front, then process c1 onward. Every non-nonce symbol including the opening must match. In nonce modes verify the dealt value separately.
- A row q means new deck[j] = old deck[q[j]]. For each letter a=0..A−1, try these 14 constructions. (1–5) Raw rows 0..A−1, read top **after** the update (primary), or read **before** at a, a+1, D[a] or row A[a]. (6–8) Held top. Swap a+1 into row a's first slot, or first shuffle 1..82 for distinct sites and force those into the following A rows, or prefix a+1 to a shuffled list of all other slots. Read new top. (9–12) Rows 0..2 are shared class actions, row 3 supplies distinct readers before update. Class by index mod 3, consecutive equal thirds, or the two class_xgak altar partitions with space and extra letters in group 3. (13–14) Common S=row 0, readers from row 1, perturbation T swaps the first two slots listed in row 2+a, always or only if that row's third value <41. Read before applying S composed with T. This raw construction permits doubles. Test universal no-double versions separately.
- Enumerate all consistent strings, with no merging of coincident paths. Count valid prefix depth, local multiple-choice nodes, number of messages encountering ambiguity and full-path multiplicity. Limit 100,000 attempted prefix states per setting/message, count any truncation as UNKNOWN. For all complete decodes require exact ordinary replay, read all in full, stop widening for credible sustained English or Finnish in even one message and independently check it. Distinguish such a lead from the strong prediction of unique readable messages across all nine. A finite miss closes only those keys and frames. No scores, significance claims, fitted keys, or recovery gate.
- Controls before release include forward encodings at both lengths of alphabet, all constructors and frames, exhaustive tiny collisions with and without a continuation, deliberate impossible symbols and an expansion cap. Independently reconstruct the generator and replay the Eye trials by a second state representation. Frequency order and swapped read timing will be separate follow-ups with rules recorded first.

## What was run

### Follow-up 1 — Reader position, timing and letter order

Fixed after primary replay, before these trials. Same inputs, frames, key-only criterion, 100,000 state cap and stop rule as above. Treat a pre-update top read literally, including the unobserved last action. Count immediate ambiguity even if resolved by the next observation. Besides replacing an entire letter by another name, test changing only the map from letter to reader.

Use EN `ETAOINSHRDLCUMWFGYPBVKJXQZ` and FI `AINTESLOKÄUMVRJHYPDÖGFBWCÅQXZ` as fixed approximate frequency orders with space first and last. No frequency data from the puzzle. A change to the names of whole (reader,action) pairs is exactly path-preserving, even with collisions. Report that case by bijection for all orders. For the name-dependent altar partitions also regenerate the groups under the four frequency books.

For raw rows from all 17 schedules use four update banks, the printed gather, its inverse (scatter convention), and cumulative gathers obtained by shuffling the same array repeatedly starting at identity or D. Try reading before and after the action, (i) at every one of 83 constant slots, (ii) at **every** fixed arithmetic progression of distinct reader slots (start 0..82, stride 1..82 mod 83) in action order, and (iii) at the letter's rank in the other book when the actions are alphabetical and readers frequency-ordered or vice versa, both space placements and both rank origins 0,1. For (iii) also map ranks through D or the next full shuffle. Keep these separate as nominal settings even if they overlap (ii). Neither the slots nor any other key part is estimated from observations. Count through failure separately for every body. Use the same decks and frames.

Also exchange timing on primary per-letter site rules (rank0, rank1, rankD, rankNext, class and near). Held-top emission before the update at its designated slot is already exactly the new top. The literal before-top version for held rules is additional. Test with the same four frequency books on the two altar rules at both timings. Controls include planted strings for both timings, a non-injective example whose later observations disambiguate, an impossible read and independent replay against the physical deck. Keep counts of nominal tests separate from unique evidence. If the wider test exhausts all paths, no statistical interpretation attaches to the maximum prefix.

### Follow-up 2 — Build no-repeat keys with the posted shuffle

Fixed before testing this family. Raw actions can send the same symbol twice. Here condition **only on the key**, never on a message. Reproduce the constructors in `scripts/anomaly_scan_20261025.cjs` (full_xgak), `scripts/related_text_models_20261025.cjs` (shared) and `scripts/near_class_hybrid_20261025.cjs` (near), substituting the posted generator. Use all 17 schedules. Count each shuffled list or single random choice as one row. For continuation consume exactly the actual number of draws, including the class shuffle even for a single class. Each test uses EN27 and FI30 (space last, all complete renamings equivalent), both initial decks, all four frames and the primary terminal rules.

1. For held top, shuffle 1..82 and prefix each selected site to its separately shuffled complement. Also try retaining successive whole shuffles only when the new top site is nonzero and unused, or fixing such conflicts by swapping the first eligible entry into the top. Test both gather and inverse interpretation before this rejection or repair.
2. For C=1,2,3,5,A classes shuffle the 83 sites to pick distinct readers R. Assign class a mod C either directly or after shuffling that list. Per class, shuffle sites excluding that class's readers, take the first A as images on R in reader order, and fill remaining slots in slot order with a shuffled complement of the images. Emit before update.
3. For each of the two C=1 bases extend by the 12 hybrid menu entries, one/two/three disjoint swaps, a 3/4-cycle or a nonzero cut per active letter. Consume one activity draw per letter (below half or always). Use the first needed entries of a full shuffle as endpoints, or 1+round(81u) for cut. Compose S after the perturbation and redraw an active perturbation if any reader maps to the emitting site. Maximum 10,000 attempts for a rejection loop, exhaustion UNKNOWN.

Certify injectivity and every ordered pair for each bank, verify the controls and both decoder implementations. The additional question is whether building in the known lack of repeats rescues the literal key hypothesis, with the same readability requirement.

### Follow-up 3 — Can a different choice of letter rows help?

Fixed after the two literal extensions, before running this necessary-condition test. A developer might generate one row per **card**, then use only certain rows as the alphabet. Test a key-independent obstruction within each fully supplied 83-row table. This is an over-approximation with an 83-token alphabet. Do not select or infer any subset, letter mapping, key or text.

Use the same 17 row schedules to generate **83** successive full shuffles in each of the four orientations of Follow-up 1. For each fixed reader slot 0..82, before and after timing, and both decks and all four frames, count possible row-token paths. Also do this for all 6,806 start/stride readers associated with the row number for the continuing stream from H, in all four orientations. The slot associated with row i is (start + stride·i) mod 83. The first 27 or 30 rows need not be privileged.

A complete literal plaintext with at most A distinct letters can invoke at most A distinct rows. Test the necessary condition that the ciphertext is a walk in the *known* table with at most 30 distinct row indices (also tally 27). Discard a branch on its 31st distinct index. No optimization or reconstruction of letter assignments. Count ordinary emission failures, width failures, maximum matched depth within the 30 bound, ambiguity and any survivors or caps. Count settings permitting **each** of the nine separately, a weaker requirement than common rows. If a necessary test passes, record only UNKNOWN for that case, never infer readability. If none pass, this is a finite deterministic impossibility for every naming, subset, repetition and ordering of those preassigned (reader, action) pairs. The row set cannot change per occurrence. Use 100,000 prefix nodes per message and count each cap UNKNOWN.

Independently replay with physical decks and a card-position calculation. Test on generated 27/30-row walks and deliberately over-wide deterministic 31-row paths. Compare all results to direct enumeration on a toy table. Check inputs against both generators. No statistical claim, no inferred keys, no language search.

### Follow-up 4 — Could a header or deck cut hide the start?

Declared while the 83-row obstruction is running. The October seeded screen also tried a reset at c16. The dealt c0 and shared beginnings leave the reset point uncertain. Test *every* within-message start retaining at least 64 symbols (including c0, c1 and c16), with all 83 fixed cyclic cuts of D and of identity at reset. Read forward and, separately, in reverse order from any position allowing 64 symbols in that direction. Never concatenate panels. For each of these explicit settings test the 64-symbol necessary condition on every primary bank and every Follow-up 2 bank. Add the unrestricted first A continuing actions gathered in each of Follow-up 1's three other orientations with new-top read, for A=27,30. A miss at 64 rules out any longer contiguous window starting there. Count all nominal settings including duplicates of c1 and the uncut deck. If a window succeeds, replay and read it, try continuing to the corresponding end, and inspect any readable text before widening. Same ambiguity, caps and success criteria as primary. Include count at c16 with uncut D and identity as a separate slice. No hidden header actions, no fitted starting permutation.

Replay every trial by a second route, verify start/direction indexing with 64-character plants in both directions and reconstruct at least the longest observed prefix through failure independently. The 64 threshold is a length choice for complete literal passages, not a significance threshold.

**Follow-up 3 control clarification before the completed run.** The first partial traversal stopped at a synthetic assertion requiring no cap. A controls-only diagnosis found that 40 of 544 long positive controls hit the 100,000-node cap in both implementations, all in fixed-slot before-read. They remain UNKNOWN under that traversal. Both implementations will keep the cap and count all reader choices at a visited node, even if an earlier child hits the cap. As a separate verification, any fixed-slot before-read string must start with the initial slot value. The remaining symbols are exactly an after-read walk on one fewer action. Any legal nonempty walk can repeat one of its rows for the unobserved last action. Check this equivalent yes/no predicate on the 40 controls (and separately for any capped Eye cases). No widening of the cap and no regrading of capped traversals.

### Follow-up 5 — Continuing stream alignment and physical row origin

Fixed before running. The two most literal clocks use a new shuffle every 82 draws or restart one draw later for the next row. Bridge them and allow an intervening shuffle. Use the same state H, and precompute the next draws in order. With draw 1 the first new state, action a uses draws 1+h+ba+j for swap j=0..81 in descending-i order. Take h=0..82 and b=1..164. This includes a possible final singleton draw, accidental overlap, consuming a reader shuffle first, and skipping a shuffle per letter. Also test interleaving by swap (draw 1+h+a+w·j with w=A or 83). In a separate character-addressed slice replace a by the literal uppercase or lowercase Unicode code point, including space, with b=1 or 82 and h=0. Only count these once per alphabet. No scanning other world seeds.

For each resulting set of EN27 and FI30 rows, use the row directly, the inverse, D composed with the row (shuffle a fresh copy of the dealt deck for each letter), and the row composed with D (opposite order). For each try new top, old top, old slot a, old slot a+1, new slot a, new slot a+1, and force a+1 to the new top by swapping it into position 0. Alphabetical space last throughout. Whole-letter renamings remain equivalent. Same 8 deck/frame choices, 9 independent full messages, 100,000 state cap and literal criteria as primary. Count nominal settings, including the two original clocks. Replay forward vs inverse swap generation and both path implementations. Check a full 98-character planted string for every reader and action type in each clock family, including overlapping rows. This addresses how the developer might have consumed draws, not whether the published seed is special.

### Follow-up 6 — Separate reader order from the shared or perturbed actions

Fixed after the alignment trials. The 83-row argument keeps a row's reader attached to it. This additional obstruction drops the attachment for the supplied **class and near-class** keys. Apply it to the primary mod3, thirds, Q_green, Q_blue, nearAll and nearHalf banks and the no-repeat plain/mixed C=1,2,3,5 and twelve hybrid laws from Follow-up 2. Deduplicate identical (set of readers R, set of full actions Q) within each source group. Use original pre-read, both decks, all four frames. Count sources and effective tables separately. No fitting or inference of a letter-to-action map.

The supplied larger token table is the full product R × Q. Any permutation of the reader assignments, or even an arbitrary choice of a class or perturbation at every occurrence, gives only paths in that known table. For each panel require the observed label to be at **some** R position on every step, then allow any q in Q. Test a separate restricted product for no-repeat keys, allowing q at r only when r is outside q(R). Every key retaining the universal no-repeat property and the same R and Q must obey this version. Never call a product path a plaintext, an inferred key, or evidence for the eyes.

First filter by single-card reachability. At every depth j the initial slot of the label observed there must belong to Q^j(R), the union of images under j chosen rows, irrespective of how other cards moved. If that passes, test the first 12 observations jointly by propagating the remaining observed cards' exact positions under each allowed row. Merge equal remaining vectors and prune if a future card cannot reach R even by itself (including beyond 12). Require a path for every panel. Cap at 100,000 prefix states per panel. Nonempty prefixes and all caps remain UNKNOWN for full feasibility. Compare independently with a physical implementation or check every negative by a separately coded recurrence. Check controls with randomized reader pairings, toy exhaustive products, and genuine no-repeat keys under the restriction. Report remaining tables as unresolved. Do not recover any assignments.

### Follow-up 7 — GAK top swap and 82-slot shuffle

Fixed after inspecting `scripts/tier1_continuous_seed_gak.py` and `scripts/tier1_clock_shuffle_gak.py`. Their clock or shared shuffle operates on slots 1..82 after the read card is swapped to the top. That differs from forcing a site into a full shuffled row, and from shuffling the sorted complement in the primary trial. In particular swapping in place leaves the displaced top card at the old reader. Use this rule with the **per-letter** rows generated by the 17 schedules. Include the one-common-row version as a baseline. No time-varying per-symbol stream or crib fitting.

For reader rank r=1..82, read the old rank and move it to 0 by (i) swap, (ii) stable move to front, (iii) cyclic left cut by r. Then apply a shuffle fixing 0, using the sorted tail of 82, in both gather and scatter conventions. Test row r−1, row r (skip row 0), or common row 0. Check the original two decks and four frames as before. In each supplied table the next observed card uniquely determines r unless it is on top, which is invalid. The same trace supplies a literal check of ranks 1..27 or 1..30 and a separate **necessary** test for any fixed assignment to at most 27 or 30 nonzero ranks. Only count distinct ranks for that obstruction, never infer or score a letter mapping. As a sensitivity test, cover every cyclic cut of either initial deck before the four frame rules, and the same cuts of each reversed deck. Report nominal counts including coincident cuts. A passing distinct-rank bound alone is UNKNOWN, not a decode. Keep the primary readable/exact rule for literal ranks. Verify by a direct physical simulation of the move and tail shuffle and independently by composed permutation updates. Test 27-, 30-, and 31-rank controls, a repeated card, and exact action selection on the last rank.

### Follow-up 8 — Literal orderings of the class and near-class tables

Fixed using the preliminary product-screen counts, before running these literal orders. The permissive table still admitted prefixes, especially with five classes or perturbed cuts. Instead of learning a partition, try a finite predetermined set of ways to pair the existing ordered rows and readers. Apply the same rules to **all 1,496 original declarations** underlying Follow-up 6, without pruning to interesting panels or reading any fitted map. Keep exactly the pre-read rule, decks and frames of that screen and the primary complete literal tests. Space last for rendering row IDs in the standard book. Relabel a whole pair under the other orderings if any complete path appears.

For row i choose reader index (u·p[i]+v) mod A, over all units u of Z/AZ and shifts v. The eight permutations p are identity, the index list sorting the actual readers, D restricted to IDs below A, the first fresh full shuffle from H restricted likewise, a fresh shuffle of 0..A−1 from H, and three rank maps (alphabetical to frequency with space last, its inverse, and alphabetical to frequency with space first). These rules include a possible offset, reversal, or dealing at a fixed stride after the developer orders the letters. Count nominal settings, including aliases. Do not select by or estimate from the eyes. Independently generate and replay all orders, check injectivity and report how many constructions still prevent adjacent repeats universally. Check known-path and impossible-read controls. Expect no ambiguity as all maps are bijective. A failure only closes these orderings, not all pairings that were unresolved in Follow-up 6.

### Follow-up 9 — Shared-prefix obstruction for the remaining product tables

Fixed using the 282 preliminary unresolved setting rows of Follow-up 6 (including the restricted companions), before testing this extension. Require the projected and physical Follow-up 6 counts and identities to agree before accepting the scope. Ignore all literal order scores. A deterministic injection with an unchanged reader bank must use the same action at identical **normalized prefixes**, regardless of the initial labeling. For each panel convert the observations to positions in that panel's exact initial deck. Start every position sequence at identity. In the trie of those nine words, test reachability of the entire trie in the supplied product table, keeping the Follow-up 6 restriction flag. Every outgoing edge must work from the same current deck. Each edge may use any of its known allowed rows, with all descendants of that edge seeing the same resulting deck. No global bindings of sites to actions and no record of an assigned key, path, words or scores. This is a necessary test only. Even a complete relaxed walk is UNKNOWN for decoding.

Test the separate 12-observation product predicate and the synchronized 12-observation trie, then use full lengths on survivors. Apply the same individual future-card condition as in Follow-up 6. Cap each synchronized pass at 100,000 trie-state visits per setting, in sorted edge and lexicographic row order, count caps UNKNOWN. A full pass is allowed after a short cap. Report cuts separately. Cross-check through an independent physical/position representation and input normalization, and exercise a branch conflict in which every separate panel is possible, along with a positive trie and exhaustive tiny controls. Only definite contradictions count. A joint contradiction leaves individual panels open.

### Follow-up 10 — Derive the entire held-card cut law

Fixed after the preliminary trie result showed that cuts accounted for 148 of 152 relaxed full passes. No letter lookup will be fitted. Test a new necessary consequence of combining a cut or single swap with the repository's held-card convention. Let S be supplied, let C_k(j)=j+k mod 83 and let h be a fixed slot. To read at r and leave the card at h, a gather U must satisfy U(h)=r.

- For S composed with C_k this forces k=S⁻¹(r)−h. For C_k composed with S it forces k=r−S(h). This accounts for **every** possible choice of cut, including zero, under the hold condition. For S composed with a transposition use (h,S⁻¹(r)), and in the opposite order use (S(h),r). When the endpoints coincide take identity. This last convention omits other swaps that fix the required site.
- Take S from D, all first 83 consecutive further shuffles from H, the first row of each of the 17 schedules, and the legal common one-class bases from Follow-up 2 (both sizes, plain and mixed). Also take their inverses. Deduplicate S by exact permutation. Test every h=0..82, all four rules, both initial decks, all four frames and all nine panels. Check the literal ranks consisting of the first A slots in increasing order excluding h. Separately count distinct forced r through the first 31, allowing even h as a reader, for a necessary bound covering **any** named rank subset, regardless of how it was picked. This bound does not require the cuts to be drawn by the generator. It includes the case where they were. A positive bound alone is UNKNOWN. Keep the primary readable/exact stop condition.
- Check every (S,h,r,rule) for the hold identity and independently replay all traces using direct physical moves vs inverse card positions. Check noiseless supplied-rank strings including 27/30/31 different sites. No overlapping evidence credit for aliases to earlier top-hold rules. This final test addresses the main gap left by the relaxed product. Varying the holding slot with the letter, other independent generators or arbitrary learned permutations are outside it.

### Follow-up 9b — Independent contradiction check on the 16 capped trie cases

Fixed after inspecting Follow-up 9 caps. No new cipher settings. The original 16 full traversals remain UNKNOWN. Test the same necessary predicate by remembering only card positions sufficient for a contradiction, with 100,000 calls per full trie. If a single queried card cannot reach a reader, its label and position suffice. If one outgoing trie edge has no possible row, take the union of the labels sufficient to refute each allowed child. A child label's slot is forced by its parent slot and the supplied row. Also pin the edge label to fix the row menu when restricted. Cache only contradictions, local to the same trie node. If the root fails, replay the obstruction by a second state representation. Any cap or feasible relaxed trie stays UNKNOWN for decoding. Require the previous exhaustive toy cases and positive controls and agreement on the first 114 short-trie contradictions from Follow-up 9, which serve as negative controls. This verifies incomplete cases without fitting any reader assignment.

### Reproduction

Run `sh scripts/work/W675/run.sh` from the repository root with Python 3.9.6 (standard library) and Apple clang++ 21, C++17, -O3. All inputs are local. The driver reproduces the completed stages sequentially. In this run up to two single-threaded jobs overlapped. Elapsed times below are measured per process, not additive. The scripts are under [scripts/work/W675](../../scripts/work/W675/) and receipts under [results/work/W675](../../results/work/W675/). The generated packets each have a second independently constructed copy. Their hashes, sizes and the recomputed counts are in `verified.json`. The two copies use the same local SetRandomSeed port, checked against eight published state vectors, so that one seed transformation is shared.

The primary `screen.py` took 36.08 s for controls and 5.45 s for Eye trials. It transports label positions through inverse rows. In 2.40 s `replay.py` read the CSV digits as base 5, checked the JSON, jumped to each generator state by modular powers, reconstructed the permutations by reverse swaps and tried all letters against a physical deck. Hashes match for all supplied banks and each trial's depth, branching, paths and cap status. The native follow-ups compare two traversal results byte for byte including counts and rolling checksums. Where a frame trial index is shown it orders D before identity, then skip/include/swap/cut, then natural message order. In the window tables the start is an absolute index including c0. In the tail tables the outer order is D/identity, forward/reversed, cut 0..82, frame, panel.

## Results

**The first required read is already impossible under the direct claim.** The seed gives the advertised D and H, and D[74..82] matches 50,80,36,76,63,34,27,77,33. After that deal the nine c1 observations all require 66. D[54] is 66. For a new-top read, the old sites brought to slot zero by the next 30 whole shuffles are

```
11 21 28 56 0 39 19 55 48 59 63 53 0 49 0 11 32 52 59 22 23 61 42 72 0 27 49 14 75 62
```

There are only 21 distinct sites in the first 27 and 24 in all 30. Neither set includes 54, or 66 for an identity reset. No assignment of names to these rows can change that. Reading slot zero before the first update would give D[0]=70 or identity[0]=0. [Independent site and output list](../../results/work/W675/primary_replay.json).

### Literal reads

Counts are nominal. A setting includes one deck and frame. One ambiguous trial means that at least one reachable node offered multiple letters. Forks count those nodes individually, even if every branch later died. The maximum is over individual messages. A short common prefix, a word fragment or a synthetic control is never a successful decode.

| Test | Settings | Message trials | Ambiguous trials | Forks | Longest legal prefix |
|---|---:|---:|---:|---:|---:|
| [Primary](../../results/work/W675/primary.json) | 7,616 | 68,544 | 248 | 258 | 8 |
| [1. Read order and timing](../../results/work/W675/timing.txt) | 15,104,160 | 135,937,440 | 4,072,539 | 4,753,890 | 18 |
| [2. No-repeat generation](../../results/work/W675/legal.txt) | 10,608 | 95,472 | 0 | 0 | 10 |
| [5. Draw alignment](../../results/work/W675/phase.txt) | 6,174,336 | 55,569,024 | 1,377,176 | 1,611,919 | 16 |
| [7. Tail shuffles](../../results/work/W675/tails.txt) | 406,368 | 3,657,312 | 0 | 0 | 13 |
| [8. Reader order](../../results/work/W675/orders.txt) | 34,755,072 | 312,795,648 | 0 | 0 | 16 |
| [10. Forced hold](../../results/work/W675/hold.txt) | 860,544 | 7,744,896 | 0 | 0 | 13 |
| **Total** | **57,318,704** | **515,868,336** | **5,449,963** | **6,366,067** | **18** |

Zero complete literal messages, zero nine-message decodes and zero literal caps. The last two rank-based families use a single forced trace to test both sizes, with a separate width bound. This total excludes the window and necessary-condition screens. It counts aliases. For example, 952 named primary banks reduce to 544 distinct multisets of (read site, action). In Follow-up 1 the constant, strided and cross-frequency reader slices account for 1,625,472, 133,288,704 and 940,032 message trials, respectively, and the changed primary timings and altar assignments for 83,232. In Follow-up 8, 1,658,286 of the 4,344,384 declared pairings forbid adjacent repeats for every possible ordered letter pair.

[Follow-up 4](../../results/work/W675/window.txt) found zero legal 64-symbol windows and no caps in 355,637,072 window trials. There were 752,428 ambiguous trials and 881,009 forks. The exact c16 slice with both uncut decks reached at most 9 symbols in 41,112 trials. Only starts leaving 64 or more symbols in the chosen direction were queried.

There was no complete literal output to re-encrypt or read. I inspected these failed prefixes after [independent reconstruction](../../results/work/W675/prefix_checks.json). Each has one path through the indicated length. The receipt gives the emitted labels and full set of possible next outputs.

| First maximum checked | Prefix | Required next card absent |
|---|---|---:|
| Primary W2, D, skip, B+1 onward, Q blue | `ÄLKQDPCF` | 1 |
| Timing W3, D, skip, H as world seed, y=t, scatter, start 47, stride 79 | `T EJUALVESMFOSBZDW` | 28 |
| No-repeat E3, identity cut, B as world seed, y=t+1, shuffled complement | `PUKIS HAZN` | 47 |
| Window E1, reverse from c88, D cut by 54, H+t, one active swap per letter | `XTFND AUNOHYGAÄJCN` | 74 |

### Which reassignments can be ruled out?

- **Full rows.** [Follow-up 3](../../results/work/W675/width.txt) evaluated 525,888 table/frame settings or 4,732,992 individual membership checks. There were 998,934 trials with a local ambiguity and 2,080,979 where the width bound removed at least one branch. No path completed. The maximum length respecting the 30-row bound was 60. Ten fixed before-read traversals capped, so their original counts are partial. Independently, the first card selects the sole possible fixed slot for each reset, removing 401,472 of the 406,368 fixed before-read checks. The [shifted calculation](../../results/work/W675/delay.json) handled the other 4,896 in at most 1,729 nodes each, including those ten, and found zero possible paths. For length L, it checks L−1 after-read actions. Reusing an existing action in the invisible last position never raises the distinct count. Thus no alphabet of at most 30 of those preassigned rows works, even for one panel.
- **Tail shuffles.** Exactly 22,032 trials demanded the forbidden top card. All other 3,635,280 required a 31st distinct rank, including all 22,032 trials on the original forward uncut starts. The longest prefix with any 30 ranks was 61.
- **Forced holds.** 338 declarations of S reduced to 324 exact permutations. Every trial needed more than 30 sites, even allowing h. The longest such prefix was 65. The two forced-swap compositions coincide because moving a transposition through S applies S to both endpoints. Their identical trace checksums are expected. The two cut compositions generally differ. These bounds concern the supplied S and hold law only.

### What remains possible if the reader order is discarded?

The [product test](../../results/work/W675/product.json) asked a deliberately weaker question. It lets the same reader use different shuffles at different times. This makes a contradiction informative, while a pass has no plaintext interpretation. The unrestricted and universally no-repeat columns below refer to separate screens with the same underlying supplied tables. In particular these are overlapping counts.

| Source | Distinct tables | Deck/frame settings | Individual slot contradictions | Further prefix contradictions | Prefix caps | All nine still open |
|---|---:|---:|---:|---:|---:|---:|
| Raw classes | 34 | 272 | 1,842 | 451 | 0 | 0 |
| Raw near | 68 | 544 | 4,843 | 42 | 7 | 0 |
| Legal class, unrestricted product | 272 | 2,176 | 17,055 | 1,288 | 0 | 32 |
| Legal class, no-repeat product | 272 | 2,176 | 17,055 | 2,083 | 0 | 8 |
| Legal near, unrestricted product | 734 | 5,872 | 47,325 | 1,490 | 64 | 122 |
| Legal near, no-repeat product | 734 | 5,872 | 47,325 | 1,554 | 57 | 120 |

The 16,912 setting checks comprise 152,208 panel tests. Of these 135,445 had an impossible card position, 6,908 more failed simultaneous prefix constraints, 128 capped and 9,727 passed this necessary test. A cap cannot exclude a panel. A different panel's contradiction suffices to reject a common all-nine setting. No generated one-swap table or table with at most three shared classes survived jointly even allowing free pairings. This statement concerns these supplied tables, including the particular reader sets drawn here.

The [normalized prefix tree](../../results/work/W675/trie.txt) examines the 282 unresolved setting checks. From any initial deck d, converting the wire to d⁻¹ of each label cancels that initial relabeling. At every shared prefix the same next label forces the same reader because each slot holds only one card. A deterministic attached action would therefore have to serve all continuations of that edge. The 12-symbol tree rejected another 114, passed 162 and capped on six. On all 168 remaining cases the full tree admitted 152 relaxed walks across all nine and capped on 16. Of the 152, 148 used cuts and four used five classes with no requirement of universal repeat prevention. These 152 walks may change the rule for the same reader between different prefixes, so they cannot be read as decodes.

[Follow-up 9b](../../results/work/W675/contradictions.txt) independently checked the 16 capped cases by reusing small sets of contradictory card positions. Two no-repeat three-swap cases failed in 85,399 and 55,776 visits. In each, 21 initial positions sufficed to propagate a contradiction back to the root. Ten admitted a relaxed walk. Four still capped, the skip/swap versions of unrestricted B.advance.1 three swaps and restricted H.advance.0 four-cycle. The original caps stand. Overall 162 relaxed passes and four unresolved caps remain among the 282. No inference of a key or readable text follows from those numbers.

### Controls and elapsed times

| Stage and scripts in scripts/work/W675/ | Positive and negative checks | Traversal / replay seconds |
|---|---|---:|
| Primary, `screen.py`, `replay.py` | 7,616/7,616 encodings found and 7,892 paths re-encrypted, 176 genuinely ambiguous. All 7,616 impossible first cards rejected. 7,072 comparisons to class_xgak and 56 independent path backtraces passed. | 5.45 / 2.40 |
| 1, `timing.py`, `walk.cpp` | 1,972 positive and impossible-first pairs, including 676 uniquely resolved despite local ambiguity | 12.03 / 54.90 |
| 2, `legal.py`, `walk.cpp` | 1,326 pairs. All 1,080,027 ordered letter pairs certified. 1,236 distinct ordered banks. | 1.17 / 1.55 |
| 3, `width.py`, `width.cpp`, `delay.py` | 4,096 exhaustive toy inputs. 504/544 long positives completed directly, 40 synthetic caps on before-read completed in the separate shifted calculation. 68 deliberate 31-row failures. | 117.59 / 180.74 |
| 4, `windows.py`, `windows.cpp`, `prefix.py` | 9,136 planted window checks | 52.71 / 181.77 |
| 5, `phase.cpp` | 896 pairs, 213 local ambiguities resolved uniquely | 45.53 / 62.98 |
| 6, `product.py` | 1,024 exhaustive toy inputs. 2,102/2,114 supplied-product positive checks passed. Twelve capped and earn no positive credit. | 167.78 / 2,641.77 |
| 7, `tails.py`, `tails.cpp` | 1,224 rank traces and 1,224 repeat rejections | 28.84 / 56.41 |
| 8, `orders.py`, `orders.cpp` | 11,968 paired checks. No ambiguity. | 37.51 / 159.71 |
| 9, `trie.py`, `trie.cpp` | 4,096 pairs of short toy words, 282 synthetic nine-message tries, plus a two-edge conflict | 1.74 / 2.39 |
| 9b, `contradictions.cpp`, `contradictions.hpp` | Same toys and plants plus all 114 earlier short contradictions | 0.98 / 1.05 |
| 10, `hold.py`, `hold.cpp` | 3,888 plants, 8,928,144 physical hold identities | 86.24 / 191.54 |

The primary tiny preflight first caught a hard-coded translation padding length. After correction all 3,072 exhaustive inputs agreed, including 162 multiple decodes and 80 unique decodes following local ambiguity, with three forced-cap checks. The no-repeat constructor's 486,024 rejected draws include long runs of identical rounded cuts for consecutive seeds. The maximum row-generation draw count was 40,507. The two independent constructor routes agreed. The width timings are for completed runs after the synthetic-cap correction. The hold input preflight corrected an arithmetic count of one-class sources to 17 × 2 × 2 = 68 before the trial. Packet preparation and compiler time are outside the traversal times.

The physical and projected product runs matched down to the decision and node-count digest. The final artifact check in `verify.py` covered 17 receipts totaling 110,117 bytes. The largest was 23,540 bytes.

## Limits

These are literal failures and necessary-condition checks on supplied tables. The large menu contains overlapping recipes, frames and naming aliases. Its size carries no probability claim. The first-symbol deal was already known. This item does not address the seed's origin, the odds of the deal, or whether the same generator was used elsewhere. The frequency books are approximations. The checks do not cover every seeded program, arbitrary perturbations, changing keys, different alphabets, or a carried unknown state. A relaxed pass or a cap remains UNKNOWN for fixed-key feasibility. There was no fitted recovery, plaintext ranking or gate attempt.

## Next

- If the seed derivation points to an independent reader or row-order routine, replay that **specific** generated key against the raw and held conventions. Estimate 15–25 minutes with the implementation above.
- For the remaining product cases, test whether the same supplied reader can obey a fixed action across repeated visits using synthetic examples first. Estimate 45–60 minutes for a synthetic filter. Any fitted recovery still needs the owner gate.

WORK_SUMMARY id=W675 verdict=NOTHING readable=no gate=none eye_data=yes minutes=70
