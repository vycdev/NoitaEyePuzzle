# W829 — Choose a spelling by the remainder of one shared integer (Codex worker, GPT-6, 2026-12-15 05:09:46–05:44:18 UTC)

## Result

**NOTHING.** None of 648 literal settings completed a single panel. The longest legal opening was six glyphs.
Even with arbitrary turns and a fresh shared integer of any size at every clock, all 54 supplied spelling books fail on both decks.
The same rejection holds for all intermediate shuffle stops. On the original decks it also survives changing any one glyph.
All 16 comparison packets fail the main rule too. This excludes a way to choose spellings and gives no evidence for a particular language or for a solution.

## Test as fixed before running

[Queue W829](IDEA_QUEUE.md), batches 46–47 and 57. All nine panels and the earlier results are public and previously seen. During dependency inspection the W775 controls import loaded W764/plants.py, which reads the public strings for lengths. No W829 rule or filter ran before this specification. Targeted searches of notes/IDEAS.md and data/research-map.json for shared integers, copy ordinals, homophones, remainders and W775/W795 found cycling and reshuffling, no identical test. [W795](WORK_W795.md) required ordered choices or, in extension 6, independent digits per copy count. Here different counts can reverse order but must agree on **every shared factor**. W775 allowed different books. This is a Tier 1 compatibility check, with no fitted plaintext, key recovery or gate run.

* Compare natural E1 W1 E2 W2 E3 W3 E4 W4 E5 from data/derived/messages.json with base-five reconstruction from trigrams.csv. Replay results/work/W671/deck.json from identity with s=234899046, p=2147483647, advance by 16807 mod p before each draw, exchange i with nearest integer to i·s/p from i=82 down to 1. Check slots 74..82, 66,5 and the 24/20 triple openings. Matched B and stops are D9 at 1465118639, D at 278659395 and D at 1914101305 (extra singleton). Preserve earlier fields with c0 external. Reset each panel at c1 and separately c3, clock zero there. Delete g from fresh B for each rank y, initially B[0] or retained c2, then the previous printed glyph. A barred read fails.
* Take W795's 54 named 82-site books using W709 original EN27 and FI30 groups, layers and cycles and their eight keyword orders retaining all multiplicities. Recheck the allocations and equality aliases. At rank y use the site (a[g]+y) mod 82. Its copy number o counts earlier equal sites in the y positions starting at a[g]. Require o=N[t] mod m for its multiplicity m.
* First literal turns, inverse positions modulo 82 in the next fresh identity shuffle of 83 using 82 rounded calls. Advance once more every clock even on singletons. Test N=s and s−1 from that new state. 648 settings per packet, check first contradictions and physical forward replay including frames. Read every complete literal panel. Stop widening on credible sustained English or Finnish. Require one readable setting for all nine with exact independent re-encryption for a solution.
* Then allow all 82 turns independently per predecessor and one arbitrary nonnegative integer per clock. Route A intersects turn supports across clocks for all pairs including within a predecessor, propagates, then branches on surviving turns. Route B builds forward lists, uses explicit residues per clock for maximal prime powers and links lower powers by reduction. The gcd test is necessary by reduction. For each prime at a clock use a visit containing its highest required power. Its residue agrees down to every smaller required power by the pair tests. These maximal powers are coprime so combining them gives an integer, with a nonnegative representative, satisfying every visit. This proves sufficiency without a generator bound. Check witnesses anonymously in memory by direct emission. Count rejection only on independent agreement. Merge identical equality patterns, the D stop alias and c1/c3 only after checking the first two clocks are single visits after deduplication and the tails coincide.
* On survivors test N=s+ord(keyword[t mod length]) for all eight W709 keywords, no reduction by p after adding, from the matched post-shuffle stream. Filter **every** turn directly for each glyph and independently by physical lists. Include unresolved books so a cap cannot hide a keyword. Keep narrower failures separate. No inferred text or stored witnesses in decision arms.
* Run practice controls first. Exhaust tiny turn tables and direct integer choices, including coprime, equal, nested, wrap and unequal composite cases. Include controls violating just a shared factor. Generate 48 nine-panel practice packets, 12 per language per literal/free arm, cycling both raw conventions, frames, stops and charts, checking supplied turns and both unpinned routes. Use whole data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase and collapse nonalphabet runs to single spaces, trim, retain front and back matter. Use labelled Python Random streams with 829 and arm. For literal, free and keyword settings measure X₄ on 2,000 edits per language and k=1..4 after 20 shared letters, then shared continuation. Distinct letters must diverge and a single equal output in the shared suffix synchronizes the rest. Expect few X₄≤4 as in W795. Censor above 40. Descriptive only.
* Apply the same decisions with each packet's own filters to eight common bijections from c1 on and eight common uniform permutations of slots 0..73 on both B decks preserving the deal and subsequent instructions. Report counts without a significance claim. Cap each route at 1,500 CPU seconds on Eyes and 600 on comparisons with shorter slices and retries within those totals. Timed out or unchecked cases stay UNKNOWN. NOTHING requires literal misses and complete checked free exclusion on the eyes with working controls. Anonymous compatibility alone is UNCLEAR.

### Follow-up 1 — Does parity alone suffice, even with separate conventions?

Fixed after the two main Eye searches agreed. In addition to equal ordinals at equal sizes at any one clock, require only a single common parity at the even sizes. Each even size m may flip its parity convention once for the whole packet. Fix size two as the reference if present, eliminating the simultaneous complement. Odd sizes are independent. This is weaker than allowing a different fixed offset, reversal or invertible affine change of the common integer for every size. A unit modulo an even size is odd. It therefore preserves parity up to a constant flip. If every convention fails, even those broader rules fail. Otherwise this projection alone leaves a gap.

Check all relative flips (EN weighted 2, FI weighted 8, cycles one) on both decks. Use direct pair agreement and independently explicit per-size digits plus a shared bit at each clock. Check controls by exhaustive turn and integer/bit enumeration on small books and 48 bilingual full-size examples under the relaxed law. Check every positive by physical emission, never record a fitted turn or text. Keep a separate total for unflipped parity. Try the same menu on comparison packets with shorter slices. Retain all unresolved cases, no extrapolation to them. All follow-ups share the original CPU totals and do not change the main decision.

### Follow-up 2 — Could one count use a completely different copy order?

Fixed after Follow-up 1 closed on the eyes. Allow the writer to permute the outputs of N mod m by any fixed permutation for **one** multiplicity, globally, using ordinary remainders elsewhere. This includes non-affine permutations. For EN, only size four needs a new check. Every permutation of four induces a balanced assignment of two copies to each parity. Check all six assignments, reusing the two already tested. Allow all odd counts to be independent, so EN success at rejection will actually exclude any fixed permutation at **every** multiplicity simultaneously. A size-two swap and any change at an odd size cannot break the previous parity test. The cycle books have no link between distinct sizes and are already covered.

For FI weighted books try a stronger relaxation first. Detach exactly one of 4, 6, 10 from the shared integer, keeping a single digit per clock for that size and the full gcd constraints among all other sizes. This includes any permutation there and even arbitrary choices without a fixed permutation. Size two, odd sizes and cycles are covered as above for the one-change claim. Recheck small exhaustive and 48 bilingual full-size positive cases before testing. Use pair supports versus separate explicit clock values. On caps, narrow the detached size by requiring a balanced fixed parity map if practical. This remains a necessary condition, so a pass alone cannot certify a permutation. A checked negative counts only for the scope of its tested relaxation. Try all comparison packets with the remaining budget. Report all caps. No significance claim.

### Follow-up 3 — All keyword orders of cycle books

Fixed before studying the local contradictions. Keep W795's cycle depth assignments but allow every order of letters, used throughout all layers, with an arbitrary turn per predecessor. EN has 27 possible positions for the letter in the final layer. FI has C(30,8)=5,852,925 possible sets of columns omitted from its last layer. The two sizes in either language are coprime. A contradiction at one predecessor alone therefore suffices even for any per-size permutation of the remainders. Try to prove that no circular starting point can meet the repeated visits of one predecessor, across all such orders. Use ordinal bounds or exact masks and require independent verification for a universal claim. Exhaust small examples and test fresh full-size practice packets before application. Run the same necessary filters on all comparison packets. Any order left over is unresolved in this extension. No change to the original decision.

#### Follow-up 3a — Link the visits at extreme ranks

Fixed before the cycle enumeration. Extend the single-predecessor test by linking the clocks with both low and high ranks. In FI every cyclic gap is ≥22, so a rank <22 uses copy zero and a rank ≥60 uses the last copy. Where both occur, exactly two of the six residue pairs can work, (0,2) and (1,0) in sizes (2,3) respectively. Each middle rank from 30 through 51 must therefore be size two, since its three-copy ordinal would be one. Use the full legal turn masks under those two choices and propagate across predecessors and clocks. Can also use all six pairs on other clocks if needed. Reject a layout only if a necessary domain empties. Check both direct gap arithmetic and a construction from actual copy positions, including singleton visits in shared clocks. Test the order-independent rank bounds exhaustively on small analogues, check positive packets and verify every computed universal exclusion by a second route. Time limits apply to these filters too.

#### Follow-up 3b — A short certificate using the omitted columns

Fixed after both full cycle enumerations. For any predecessor collect only the distinct middle ranks 30..51 forced to size two by 3a. Their sites must all lie in 0..59. They cannot wrap past 81 between the first and last rank, as even to go from 59 to 0 takes 23 steps and the span is at most 21. Thus these ranks modulo 30 must fit by **one translation per predecessor** into the same eight omitted columns. Among predecessors with at least three forced ranks, try subsets in order of increasing cardinality through five. Find an obstruction if one exists, verify it by enumerating every shift after fixing the first, and check its individual ranks and clocks against forward lists. Run on both decks and all controls. A bound above eight is a certificate independent of any complete turn search. A weaker bound leaves the full enumeration unchanged.

### Follow-up 4 — What if the initial shuffle stopped anywhere after the deal?

Fixed before preparing intermediate decks. W688 leaves the stopping point open. Keep the original SD rule, all 54 books and **full** remainder constraint. Test all B after 9 through 82 swaps of the rounded shuffle, reusing already checked endpoints and identical decks. Slots 74..82 must remain fixed. This is the free decision only. Every literal or keyword stream on one of these decks is a special case, regardless of how the writer calculated it. Test c3 with verified c1 extension or record the first barred read. Replay each deck from scratch using absolute powers and an independently updated position list. Use the same packet relabellings and slot permutations as in the main menu. Recompute the filters. Run full bilingual controls with fresh intermediate stops, and check the new traversals on exhaustive small cases or against prior independent decisions. Check every negative by two methods and replay positives anonymously. Try every comparison cell with short slices, retaining caps as UNKNOWN. Never treat the smaller comparison budget as evidence. Stop at this family boundary. No change to the original decision.

### Follow-up 5 — Could one transcription error explain the main rejection?

Fixed after the stop sweep. Within the original two-deck family only, check whether removing **any two consecutive clocks across all nine panels** still gives a contradiction. A substitution anywhere in one panel can change the rank and predecessor at that position and at most the next transition. Therefore, a checked negative for every adjacent pair even protects against arbitrary replacements in one common column in any subset of panels. At either edge delete the single affected visit and its neighbor. For changes before c3 the c3 tail loses at most its first transition. Keep the original raw indices throughout. This gives no protection for insertions or deletions that shift the remaining clocks.

Cover the c3 adjacent pairs with consecutive blocks of up to 11 pair starts. Erase the entire block of clocks including the successor of its last start, solving the weaker problem with the two intermediate-stop engines. If the weaker problem survives or caps, bisect the list of starts and restore the other observations, down to individual pairs. Verify any numerical passes by direct emission. Count a covered pair only if both routes prove a contradiction, using either the same block or different supersets. On practice packets verify that one substitution changes only these observations and that the planted turns work for the remainder. Try every initial block on the comparisons. Shorter comparison slices, no extrapolation from caps or size of the checked set. Keep the other follow-ups separate.

### Follow-up 6 — Portable proof of the main free exclusion

Fixed before exporting any trees. Keep the 86 original Eye decisions and existing controls, with no changed hypothesis or new comparison. Record the split row or contradiction at each search node, visiting child turns in ascending order. Write a standalone Python checker that reconstructs ranks from the public trigrams, derives the two decks independently and checks book aliases. Require it to exhaust every child of every split using recomputed supports, verify each terminal contradiction and consume the complete tree. Check that removing an entry invalidates the proof. Only anonymous negative proofs may be saved. If proof reconstruction fails, retain the two original searches and report the gap. This verification is charged to both route budgets.

### Follow-up 7 — Single-factor negative controls at full length

Fixed after proof replay. Add 48 fresh bilingual nine-panel practice packets on weighted books, balanced raw and free. At raw c123, the final glyph of W3, only E3 and W3 remain. Use a known letter of size m in E3 and size n in W3 with gcd(m,n)>1 and m≠n. Change only the last W3 output to the next cyclic copy under the same known turn. It has no successor. Check that the modified packet still passes every same-size comparison, yet exactly one pair fails the gcd test. Require both searches with supplied turns to accept the original and reject the modification. This tests effect specificity and supplies no unsupplied-turn rejection.

## What was run

All code is in [scripts/work/W829](../../scripts/work/W829/), all receipts in [results/work/W829](../../results/work/W829/). The shortest independent check from the repository root is `python3 -B scripts/work/W829/check_proof.py`. It needs no compiler or third-party packages.

[base.py](../../scripts/work/W829/base.py) uses W795/model.py, adapts the physical checks in literal.py and the practice generation in practice.py. The installed Python 3.9.6 has no NumPy, so the loader skips W721's unused NumPy import in memory. [solve.cpp](../../scripts/work/W829/solve.cpp) uses the W795 edge lists, the pair traversal of fast.cpp and digits.cpp, and guide.hpp for ordering practice searches. Guidance cannot remove an option. [slices.hpp](../../scripts/work/W829/slices.hpp) and [stops.cpp](../../scripts/work/W829/stops.cpp) add faster traversals. Python Random uses strings beginning with `829/`. The comparison streams are `labels` and `heads`. All settings are fixed across packets, including the inverse positions in the **extra** shuffle. The heads permutation applies only to B.

The 55 JSON receipts total 2,143,251 bytes, largest 359,832. Build with `clang++ -O3 -std=c++17` on solve.cpp, cycles.cpp and stops.cpp to executables of the same stems in generated/work_W829. Build solve.cpp with `-DPROOF` as proof and stops.cpp with `-DORDERING` as ordered. Use `python3 -B` for the drivers. In the table, A is the pair search and B the explicit clock search. Slices are CPU seconds per decision, with retries on timeouts. First runs take the route name `pairs` or `powers`, then `eyes` or `null`, then the slice. Retries take the comma-separated previous JSON stems as the last argument. The receipts include the exact trials and times.

| Driver | Eye slices, A and B | Comparison slices, A and B |
|---|---|---|
| screen.py literal | Direct, 1.45 s elapsed across all packets | Same |
| screen.py | 0.30 each | 0.35 then 5 each |
| parity.py | 0.30 then 2 each | 0.095 / 0.075, same B slice to finish previously unvisited cases |
| exception.py | 0.60, 6, 45 / 0.60, 8, 90 | 0.017 each |
| cycles.py, lanes 0 and 1 | Whole sweeps, 3.65 / 6.40 s elapsed | 12.10 / 17.38 native CPU s |
| stops.py | 0.045 each, then 1 on B | 0.015 then 0.125 each, then 1 on B |
| sensitivity.py | first 0.06, subdivisions 0.12, retry 6 on B | first 0.0035, retry 0.016 each |

[Audit](../../results/work/W829/audit.json) combines completed decisions. It charges the proof export and Python check to **both** routes. Recorded Eye CPU totals were about 356.2 / 606.1 s, comparisons 562.6 / 556.3 s rounded up to tenths. These include retries, literal checks and driver costs where recorded. Builds, practice, file checks and reporting are separate. At most two CPU-heavy processes ran together.

## Results

### Main test

* The deal, stops, trigrams, common openings and W672 allocation checks passed. The first clock after the extra shuffle uses absolute draw 92, 165 or 166. A second replay in [audit.py](../../scripts/work/W829/audit.py) verified every Eye prefix and its first conflicting rank from absolute draw powers. [Literal results](../../results/work/W829/literal.json) record the first illegal visit for every setting and panel. Of 5,832 Eye panel trials, 4,050 failed at the first glyph. Counts reaching exactly 1 through 6 legal glyphs were 1,218, 282, 241, 28, 12 and 1. That last trial was W3, D9, c3, EN grouped SAMPO, N=s. At t=6 the predecessor was 11 and the observed glyph 13 had rank 12. It used the second of two copies when the first was required. No complete panels appeared on eyes or comparisons, so there was no selected text to read.
* The 54 names give 43 distinct equality patterns, with 36 weighted layouts, five EN cycles and two FI cycles. The two D stops give the same free problem. For every packet and deck the first two c1 clocks each have one distinct visit, hence impose no restriction on turns in this arm. The shifted tail matches c3. A used 895 distinct c3 visits and B used all 1,009 visits, including duplicates. All 324 named settings reduce to 86. **Both searches rejected all 86.** Sixteen fail at a single predecessor, including all 14 cycle cases. The others needed splitting. [A](../../results/work/W829/pairs_eyes.json) visited 24,905 nodes through depth 8, [B](../../results/work/W829/powers_eyes.json) 62,368 through depth 11. Native times were 2.11 and 0.82 s.
* For example, 1 mod 4 and 0 mod 6 would prescribe different parity at the same clock. A checks that condition for every pair of sizes and turns. B instead keeps sets of residues modulo 4, 9, 5 and 7 for weighted English and 4, 3 and 5 for weighted Finnish. It reduces to the smaller powers at each visit. The respective full periods are 1,260 and 60. There was **no surviving or unresolved book** for a separate keyword run. Every proposed state-plus-code-point stream, with no final reduction, already lies inside the excluded free family. Zero keyword trials received separate credit.

### Practice and comparisons

[practice829.py](../../scripts/work/W829/practice829.py) ran `controls` and `forks`. [Controls](../../results/work/W829/controls.json) covered 913 tiny decisions, 60,033 complete turn tables, 381 possible and 532 impossible cases. These include 344 unequal-size conflicts invisible to equality alone. During setup the direct enumerator caught a mistaken odd-loop example. In AA the rank fixes the ordinal regardless of turn, so even one edge fails. AABB at ranks 1 and 2 gives the intended opposite bits. All three one-edge removals pass. This was corrected before the Eye test.

All 48 main practice packets passed direct replay, supplied-turn checks and both unsupplied-turn searches. They included 23,362 wraps and 332 singleton visits. The two final searches also agreed on the positive controls for every extension. [Intermediate-stop practice](../../results/work/W829/stops_controls.json) initially had 24 timeouts among 96 unsupplied-turn attempts at 0.04 s. Before that Eye sweep, [ordering by support](../../results/work/W829/ordered_controls.json) gave 96/96 at one second, preserving the initial timeouts. The plain traversals and ordered traversals each agreed with 831 direct tiny decisions.

[Edit lengths](../../results/work/W829/forks.json) give k=1,2,3,4 in order. Each entry uses 2,000 separate 64-letter trials, 48,000 total. Each replacement differs from its original. The first run of four equal glyphs and the start of the permanently common suffix gave identical censored measurements. The keyword row uses the full Unicode code point and free turns on practice text only.

| Choice and language | Median X₄ | Percent X₄ ≤ 4 |
|---|---|---|
| Literal EN | >40, >40, >40, >40 | 6.95, 7.05, 5.30, 3.45 |
| Literal FI | >40, >40, >40, >40 | 6.70, 6.25, 4.80, 3.10 |
| Free EN | 28, 27, 30, 28 | 10.10, 9.80, 6.25, 4.20 |
| Free FI | 29, 28, 31, 31 | 8.75, 8.90, 6.70, 4.85 |
| Keyword EN | 28, 26, 28, 32 | 9.60, 10.00, 7.55, 3.90 |
| Keyword FI | 29, 32, 30, 31 | 9.60, 8.80, 6.65, 4.20 |

Each cell below is **checked rejections / UNKNOWN**. The first null changes the labels on all bodies together, preserving the repetition structure. The second keeps the glyphs and the nine dealt slots. There were no confirmed compatible cases. Some follow-up comparison searches had time for only a short first pass. Their differences in completion rates have no statistical interpretation.

| Test and counting unit | Eyes | Eight relabellings | Eight deck heads |
|---|---:|---:|---:|
| Main, pattern × deck | 86 / 0 | 688 / 0 | 688 / 0 |
| Follow-up 1, including relative flips | 374 / 0 | 1,655 / 1,337 | 1,730 / 1,262 |
| Follow-up 2, new decisions only | 252 / 0 | 603 / 1,413 | 771 / 1,245 |
| Follow-up 4, new pattern × deck | 3,053 / 0 | 24,424 / 0 | 24,424 / 0 |
| Follow-up 5, adjacent clock pairs × main cases | 11,438 / 0 | 76,280 / 15,224 | 79,528 / 11,976 |

### Follow-ups 1 and 2 — How much sharing is enough?

[parity.py](../../scripts/work/W829/parity.py) kept only equality within a size and parity across even sizes. All 86 unflipped cases failed. So did all 288 additional flips. This excludes every per-size affine choice with an invertible multiplier, even if each size reverses the order or uses its own offset. The faster traversal repeated the [small and full controls](../../results/work/W829/parity_fast_controls.json). 12,048 tiny tables gave 156 decisions, and 48 full practice packets passed.

[exception.py](../../scripts/work/W829/exception.py) then tested all other balanced four-way parity assignments for EN, four per weighted layout and deck, 144 more rejections. An arbitrary permutation at size two only sets the parity convention, and at size four exactly two of the four observed ordinals must come from even remainders. There are no other even sizes on the EN weighted books. Odd sizes were already allowed independent choices. **No fixed permutation per size works for English**, even if all sizes change together.

On the FI weighted books, detaching size 4, 6 or 10 separately gave 36/36 checked rejections each. If changing the copy order alone could help, at least two sizes would have to change. Simultaneous nonlinear changes on FI weighted books remain open. The [216 small comparisons](../../results/work/W829/exception_controls.json) used 18,480 complete tables, alongside 48 positive packets. The hardest extra checks involved detaching size ten. All 53 / 61 initially timed-out Eye searches finished in later slices, including the last [four A](../../results/work/W829/exception_pairs_eyes_45.0.json) and [seven B](../../results/work/W829/exception_powers_eyes_90.0.json).

### Follow-up 3 — Short proofs for all cycle orders

[cycles.py](../../scripts/work/W829/cycles.py) and [cycles.cpp](../../scripts/work/W829/cycles.cpp) checked every order of depths on all 34 packet/deck combinations. One route counts gaps and rotates masks of possible turns. The other builds the actual site lists and sweeps the points where an earlier copy enters the window. All 27 EN and 5,852,925 FI orders failed on every packet/deck before the final clock propagation. The FI local check already uses both extreme ranks at some clocks. [Route A](../../results/work/W829/cycles_0_eyes.json) and [route B](../../results/work/W829/cycles_1_eyes.json) agreed. [Controls](../../results/work/W829/cycle_controls.json) cover 240 smaller orders, 59,327 ranks, 48 full positives and 240 other comparisons against Python.

**English.** At raw c21 after predecessor 47 the ranks are 12, 14, 59, 80, 81 on D9 and 7, 9, 26, 80, 81 on D. In either list consider the two smallest and two largest ranks. Each pair must include a three-copy letter. Otherwise the pair hits the only four-copy letter twice at the same clock from the same start, requiring two different copies. The three-copy letters have gaps 27, 27, 28. The early visit needs copy zero and the late visit needs copy two at the same clock. That is impossible. The audit checks both possibilities, including two visits to the four-copy letter, over all 27 × 82 layout and turn pairs on each deck.

**Finnish.** Three-copy gaps are 30, 30−k and 22+k if k of the eight omissions precede the column. Two-copy gaps are 30 and 52. With both extreme ranks present, the argument in 3a forces the following ranks to land in omitted columns. Each row has its own translation mod 30.

| Deck | Previous glyph | Forced ranks |
|---|---:|---|
| D9 | 5 | 33, 37, 39, 42, 48 |
| D9 | 13 | 32, 35, 39, 46, 48 |
| D9 | 32 | 30, 31, 43, 50 |
| D | 60 | 36, 38, 40, 43, 49, 50 |
| D | 23 | 31, 38, 42, 43, 44 |
| D | 44 | 30, 35, 39, 43, 48 |

Fix the first row's translation to zero. Of 900 relative translations on each deck, only four on D9 and one on D attain the minimum union of **nine** columns. Only eight are available. [columns.py](../../scripts/work/W829/columns.py) independently checked all translations with sets after a bit-mask search. [Rank witnesses and union histograms](../../results/work/W829/columns.json) include raw clocks and both extremes. All 32 comparisons also require at least nine columns using two to four rows. Another 48 practice packets supplied 799 forced visits in the true eight columns.

### Follow-ups 4 and 5 — Stopping and transcription

[stops.py](../../scripts/work/W829/stops.py) found one deck alias at swaps 77 and 78. None of the 73 distinct starting decks barred the first Eye read. Both traversals rejected the 71 new decks × 43 patterns, so the complete stop menu gives **3,139 checked rejections**. Only two new Eye cells needed a longer B check, EN group 0 after 46 and 48 swaps. All 48,848 additional comparisons closed too.

[sensitivity.py](../../scripts/work/W829/sensitivity.py) covered 133 adjacent pairs at c3 per original case. A proved every rejection by interval subdivision. B reached two remaining pairs on D, EN group 1, starting at t=17 and 18. The [last checks](../../results/work/W829/edit_powers_eyes_retry.json) rejected both in 0.2782 native CPU s total. This protects the result against a substitution even if the same column is wrong in several panels. [Practice](../../results/work/W829/edit_controls.json) checked 432 separate changes, 216 affecting one transition and 216 affecting two. In the comparison packets the two routes together certified 155,808 of 183,008 pair deletions. The remaining 27,200 are UNKNOWN. The comparison pass retried the same intervals with 0.016 s slices instead of subdividing.

### Follow-ups 6 and 7 — Verification

[export.py](../../scripts/work/W829/export.py) wrote a [76,264-byte proof](../../results/work/W829/proof.json). The independent [checker](../../scripts/work/W829/check_proof.py) reconstructs the books and ranks, prunes only unsupported turns and consumes every branch. A −1 must coincide with an empty domain. [Replay](../../results/work/W829/check.json) accepted all 24,921 entries with 18,151 contradiction leaves in 67.96 s and rejected a missing last entry, a false early contradiction and an extra entry. The 16 direct contradictions each get their own leaf here.

[factors.py](../../scripts/work/W829/factors.py) took 2.12 s. Both routes accepted [48 originals and rejected all 48 single-copy changes](../../results/work/W829/factors.json) with supplied turns. The tested size pairs were (4,2), (9,3), (6,3), (10,5), (6,4), (10,6) and (10,2). Every changed packet retained equality at all equal sizes. That is why the unordered Finnish fits in W795 do not settle this question.

## Limits

These are exact contradictions for the stated rank, alignment and book assumptions. The separate extensions cannot be combined. A different book layout, message-dependent integer stream, different clock advance or predecessor rule could change the answer. The timed-out comparison extensions cannot measure an Eye advantage. No fitted plaintext, recovery gate, or fresh statistical signal.

I stopped short of the hour because the requested family, all intermediate stops and every Eye extension above have complete independent checks. The remaining timeouts concern the extra comparison menus. With under 45 comparison CPU seconds left per route, another full pass over even the parity timeouts would exceed the allowance at the previous slices. New family tests would need a new comparison budget.

## Next

* For FI weighted books only, allow simultaneous arbitrary permutations at two multiplicities. First test one balanced parity map at each of sizes four and six while keeping ten fixed. There are 6 × 20 × 36 = 4,320 Eye cases before comparisons. At 0.1–0.5 CPU seconds per case, budget about 7–36 CPU minutes per route for eyes and 2–10 CPU hours for all 16 comparisons, with possible longer searches.

WORK_SUMMARY id=W829 verdict=NOTHING readable=no gate=none eye_data=yes minutes=35
