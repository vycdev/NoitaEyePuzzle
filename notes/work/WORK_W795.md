# W795 — Can the previous card and a shared draw choose each spelling? (Codex worker, GPT-6, 2026-12-14 23:45:00–2026-12-15 00:39:17 UTC)

## Result

**NOTHING.** In this rule, the previous card sets a starting place in a spelling book and one draw at each clock chooses which copy to print.
None of 648 literal settings completed a single Eye panel. The longest legal prefix was five glyphs.
Two independent searches excluded all 54 supplied books even with arbitrary starting places per card and an arbitrary shared draw sequence.
The rejection survives removing every fork and, separately, allowing uneven but ordered copy thresholds.
With copy order dropped, the Finnish grouped and layered books fit all 576 matching null cases as well as the eyes. This gives no evidence for Finnish plaintext or against other book layouts.

## Test as fixed before running

[Queue W795](IDEA_QUEUE.md), including batch 46, 47 and current batch conventions. The owner's present work order authorizes this one screen. All nine messages are public and previously seen. Targeted searches of notes/IDEAS.md and data/research-map.json found rotating homophones and fixed cycles, no duplicate of this test. [W709](WORK_W709.md) used keyword feedback. [W764](WORK_W764.md) fixed the starting slot and varied generator phase. [W775](WORK_W775.md) loosened one rule at a time with an unknown book. Here both rules vary together for each **supplied** book. No fitted text, recovery or gate run.

* Compare natural E1,W1,E2,W2,E3,W3,E4,W4,E5 values in data/derived/messages.json with independent base-five reconstruction from trigrams.csv. Replay results/work/W671/deck.json from identity and state 234899046, p=2147483647, advance by 16807 mod p before each draw. Descending i=82..1 swaps i with R(i+1), rounded half up on i·s/p. Check slots 74..82, 66,5 and the 24/20 shared openings. Keep c0 external. Use (D9,1465118639), (D,278659395), (D,1914101305) including the last singleton. Reset at raw c1 and separately c3, keeping prior fields, clock zero there. Stable deletion from fresh B each event, previous glyph g initially B[0] or actual c2 (5 on eyes), then last printed glyph. A deleted first read is impossible.
* W709's 82-entry group, layers and cycle allocations for EN27 and FI30. Cross-check all archived 74/83 books against W672/homophones.json. In addition to originals, use W709's eight keywords, distinct in-alphabet characters first then unused in alphabet order. Keep each letter's original multiplicity. Group consecutive copies or scan in this order at each depth for layers and cycle. 54 named books × 3 stops × 2 frames × R/F = 648 settings per arm per packet. Record aliases.
* Literal arm first. Shuffle a fresh identity of 83 from the matched stop with 82 further rounded calls. Turn a[g] is the position of g there modulo 82. At clock t advance one more call per letter even for a singleton. For output rank y read letter at (a[g]+y) mod 82. Its zero-based copy number counts equal letters on the first y sites from a[g] inclusive. Require R = floor((m−1)u+1/2) or F = floor(mu) on m copies, u=s/p. Compare physical lists and independent draws, replay every legal prefix including the frame, record first contradictions. Read every complete literal panel. Only sustained English or Finnish under one setting with full exact independent re-encryption of all nine counts as a solution.
* Decision arm. For the same fixed book take all 82 choices independently per predecessor and arbitrary shared u[t] in [0,1). At (g,t) intersect the half-open W775 bins of all visits for each turn. F uses [o/m,(o+1)/m), R uses [(2o−1)/(2m−2),(2o+1)/(2m−2)) clipped to [0,1), singleton always free. Strict overlap is required. Route A intersects pair supports over all shared clocks, propagates unsupported turns, branches on a smallest remaining domain. This is exact since at each clock the greatest lower and least upper bounds belong to some pair or the same row. Route B builds forward lists independently and searches with explicit per-clock draw intervals. Verify positive decisions physically in memory. Report only decisions, counts and conflicts. Limit each route to 1,500 CPU seconds total with smaller slices as needed. Unfinished cells UNKNOWN.
* Run controls first. Tiny exhaustive turn tables versus direct draw enumeration, endpoint and wrap cases, and a three-row contradiction with all pairs feasible. At least 48 full-size bilingual nine-panel practice packets, balanced literal/free, both samplers and frames, including nonperiodic draws. Check supplied settings and both decisions. Batch 46 normalization of both data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt sources including front/back matter. Python Random streams labelled by 795 and arm. For each arm and language, k=1..4, run 2,000 batch 47 forks each with 20 shared letters, k substitutions to different letters and a common suffix. Report median X₄ and fraction ≤4, first run of four equal glyphs from the first difference, censor >40. Descriptive only.
* Apply both arms unchanged to eight common bijections of c1 onward (keep c0) and eight random permutations of positions 0..73 on both B decks preserving the deal. Keep generator instructions fixed. No significance claim. NOTHING requires literal misses and independent checked exclusion of every supplied book in both free samplers on the eyes, with controls passed. Any unverified negative, cap, failed control or anonymous compatibility leaves its scope unresolved. Compatibility alone is UNCLEAR. Stop widening on credible readable text.

### Follow-up 1 — all orders of the cycle books

Fixed after the two routes agreed on the main menu. For a circular book define d as the largest width for which every block of d consecutive entries contains at most floor(m/2) copies of each m-copy letter. At a shared clock, a rank below d needs u<1/2 and one at least 82−d needs u≥1/2 under either sampler. This is a contradiction even with a different turn on every single visit. Compute the smallest conflicting d per deck/frame/packet and count conflicting clocks for 27 and 22, lower bounds on d for the English and Finnish cycle counts under every keyed order. Check extrema against an explicit pair scan, validate the block argument against direct ordinal lists on every small partition through length 7 and all supplied books, test the cycle bounds on random orders, and require no contradiction on eligible practice cases. A conflict excludes exactly books meeting the width bound. This is a deterministic check without a p-value.

### Follow-up 2 — which sharing assumptions matter?

Fixed before computing these relaxations. Test the same 54 books and packets with (i) independent draws per (g,t), fixed predecessor turns, (ii) arbitrary turns per (g,t), one common draw per clock, (iii) both changes. Different messages with equal g at clock t still share both choices. Compute the exact local sets by intersecting half-open bins and independently by forward emission on every elementary draw interval. With (i) intersect allowed turns across each row. With (ii) intersect unions of allowed draws across rows at each clock. With (iii) test nonemptiness at each (g,t). Count first failures, degrees of freedom required and any survivals. Verify against direct exhaustive tiny cases and require all positive practice packets to survive. No text inference or change to the original decision.

### Follow-up 3 — one misplaced pair anywhere in the book

Fixed before the new order scan. Test every exchange of two different letters' individual sites in each original or keyed 82-entry book. No histograms change. This moves copies independently of their layers or groups. Allow arbitrary turns and common draws as before. Use the c3 tail on each of the two decks, verifying it is a subproblem of c1 after shifting clocks. The two D stops coincide. Include all 16 nulls. Deduplicate identical ordered equality patterns. Try an even looser condition first, allowing the choice between R and F independently on every visit (the two bins for the same ordinal overlap, so their union is one interval). A verified contradiction covers both fixed samplers. Resolve any surviving loose cells separately under exact R and F. Keep the CPU totals per route within 1,500 s including prior searches. Prioritize eyes, then complete packets. A cap, a disagreement or a surviving relaxation alone supplies no exclusion. Independent implementation or full proof replay required for each negative, check any compatibility physically without reading fitted text. Require direct tiny agreement and bilingual positive controls, including books with exchanged copies. Record coverage, aliases and any outstanding cases. This tests the nearest different layouts with the exact same named counts and leaves the original verdict unchanged.

### Follow-up 4 — arbitrary increasing copy thresholds by multiplicity

Fixed before the new solver. W775's monotone follow-up kept the slot turn, allowed any book and separate thresholds for each letter. Take the complementary question here. With the original 54 supplied books and arbitrary turns, can *any* nondecreasing function q_m(u) select each zero-based copy, with one function per multiplicity and one shared u[t]? Allow unequally spaced thresholds, unused ordinals and ties between clocks. For any proposed turns, occurrences of the same size at the same clock must agree. Each strict ordinal comparison at equal size forces the corresponding strict clock order. Acyclicity is sufficient by choosing distinct draws in a topological ordering and extending observed order-preserving values between observations. Equivalently, order the m−1 cuts of each size, placing every used lower cut strictly before every upper cut at each clock. This second graph admits a topological ordering exactly when draws can be put between those bounds. Unobserved levels may be inserted in gaps.

Run both graph formulations with branching on turns. Require independent checked contradiction or exact anonymous replay, exhaustive tiny truth comparisons and 48 fresh bilingual positive controls. Run c3 (implies c1 on rejection) with both decks and all controls, reuse exactly identical equality patterns. If either search caps, retain UNKNOWN for the unverified scope. As a secondary question on open or compatible cells require all even-size samplers to split at 1/2, odd-size center ordinals allowed on either side. Treat the median as a shared extra cut. This includes R and F, and allows different monotone threshold placements on the two sides. No altered verdict or statistical promotion. Time-slice symmetrically across packets within remaining CPU budgets.

### Follow-up 5 — remove the forks

Fixed after learning that most main decisions are row contradictions. Split c3 events into those where a single (g,t) demands multiple distinct ranks and the rest. Test **both parts separately** on all 17 packets and the same book, deck and sampler menu, sharing aliases. A rejection on the second part survives throwing away every ambiguous branch, including every within-row conflict. If both parts reject for the same setting, there are two event-disjoint contradictions. This concerns distinct visits under the original ranks, not edit distance in glyphs. Check both decision methods, direct disjointness and completeness, positive subsets of practice cases and in-memory replay. Time-slice in the remaining route budgets. Count a negative only with both methods complete and in agreement. Otherwise mark unresolved or verified compatible as appropriate. No change to the original decision.

### Follow-up 6 — drop monotonicity completely

Fixed after the two monotone checks. Keep each book, the turns and the original full clock alignment. Allow **any** copy choice q[t,m] shared by all visits with the same clock and copy count, even if the choices across sizes would force opposite orders of two clocks. This is equivalent on a finite packet to arbitrary functions of m and one common scalar, since all draws may be distinct. It keeps exactly the within-clock equality requirement for equal sizes, the weakest necessary condition for such functions. Check c3 on both decks across all packets and use a shifted c1 tail for negatives. For positive c3 decisions check c1 too. Construct pair constraints and, separately, explicit per-size digits from forward lists. Require independent checked exclusion or physical rank replay. Exhaust tiny tables and check fresh bilingual practice packets with independent digits. Time-slice with the remaining CPU totals. Record caps and unresolved cells without extrapolation. This is a separate relaxation with no promotion for compatibility.

For open digit cases, try an additional anonymous ordering of the same turn search. Pass normalized support weights between rows and (t,m) digit choices. Correct for the fraction 1/m of possible digits that a required ordinal admits, so initially any single admissible requirement is neutral. As a secondary search order prefer repeated-copy constraints over one-copy entries. These weights are only a search heuristic. They cannot reject a single turn or count as evidence. No letter identities or text scores enter it. Require the exact same rank replay for any positive. If no witness is found within the remaining budgets, keep UNKNOWN. The 48 positive cases here have both supplied-turn checks and separate searches with the turns withheld.

### Follow-up 7 — can one copy count use its own draw?

Fixed after the fully unordered test found many compatible Finnish books. For each distinct supplied pattern, choose one of its nonsingleton multiplicities e. At every clock let that size use any common ordinal, independently of a common R or F draw for **all** other sizes. This includes a single size with any exceptional selection function. Test every such size on both c3 decks and all packets. A contradiction applies to c1, and any success must also check at c1. For the pair route, the two types never conflict with each other. Check the same problem independently with separate clock variables for each type. Tiny exhaustive comparisons, 48 new bilingual positives and in-memory replay required. Seek the smallest necessary number of exceptions only up to the bound of two. A single verified witness would show one suffices for its setting. Checked rejection of all single choices requires at least two or a change elsewhere. All partial cases stay UNKNOWN. The same combined 1,500 CPU-second limits apply. This is the last extension.

#### Follow-up 7b — is the lower bound tight?

All 920 Eye cells rejected one exceptional size. To test the tightness of that bound within this last extension, now give **two** distinct sizes their own independent common digits. Keep a single R or F draw for all remaining sizes, all other definitions unchanged. Exhaust all pairs on the same book patterns and packets with both checks, separate tiny comparisons and 48 additional positive cases. One verified pass proves that two suffice for its book, deck and sampler. Checked failure for all pairs of that setting requires at least three exceptions or a change elsewhere. No extrapolation from caps. Stop at pairs to preserve the overall CPU budget. This does not change any earlier decision.

## What was run

All paths below are relative to the repository. Use the existing eyeloop Python environment (no unqualified python on the initial shell PATH), C++17 and the two local Kalevala files. Sources are in [scripts/work/W795](../../scripts/work/W795/) and compact receipts in [results/work/W795](../../results/work/W795/). At most two CPU-heavy processes ran at once. CPU figures for the two routes count their own search and setup, with wall time including Python checks reported separately. Capped extension counts can vary with timing.

* [model.py](../../scripts/work/W795/model.py) reuses the W709, W721, W764 and W775 readers, W775's encoder and W709's allocation. All 82 raw calls and swaps and all 12 W672 archived books agree. W672 archives lengths 74 and 83. The length-82 books here use W709's same allocation with its original raw uppercase character counts. The normalized practice sources are separate. A second construction sorts labelled copies by keyword position and depth. The random streams are Python Random('795/'+label), including labels and heads for the two null families. A common permutation of positions is applied to both deck heads per packet. Original generator calls remain fixed. The first predecessor on relabelled c3 packets is the relabelled c2.
* [literal.py](../../scripts/work/W795/literal.py) checks inverse positions against a new shuffle and draws computed by absolute modular powers. It compares backward copy distances with forward lists built after physical deletion at every attempted rank. Legal prefixes include the prior fields. [practice.py](../../scripts/work/W795/practice.py) also checks entire legal messages. Repeated (g,y,t) visits become one constraint, different y at equal (g,t) stay separate. Per deck c1 has 1,027 visits and 897 distinct ones, c3 has 1,009 and 895. A free sequence on c1 would induce one on c3 with t shifted by two.
* [turns.cpp](../../scripts/work/W795/turns.cpp) counts backward distances in 1..y from the endpoint. It uses exact integer endpoints, drops empty rows and intersects pair supports by endpoint sweeps. It then removes turns lacking support in another row until stable, branching if needed. [clocks.cpp](../../scripts/work/W795/clocks.cpp) rotates the book and emits forward ranks at every left endpoint of every elementary draw interval, including zero. It propagates between rows and explicit sets of clock intervals before branching in reverse turn order. [decide.py](../../scripts/work/W795/decide.py) runs both and checks positive decisions with rational midpoint and left-endpoint replay. No assignment or fitted letters retained.

### Reproduction

To verify both original arms without rerunning the searches, run `python -B scripts/work/W795/proofs.py --verify` from the repository root with the eyeloop Python environment. It reconstructs the deck and books, replays all 5,832 literal prefixes including the first wrong copy, checks every cited visit against the public messages and verifies the 216 small contradictions and menu coverage. It needs no compiled search program or stored turn assignments.

Run these commands from the repository root in order. All generated executables and transient logs are disposable. The earlier W775 imports read the public panel lengths as well as the two sources. Each runner invokes its practice checks before screening, or reuses the already checked implementation. The last scripts consume the preceding compact receipts.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
S=scripts/work/W795
G=generated/work_W795
mkdir -p "$G" results/work/W795
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/clang"
for f in turns clocks batch cuts order digits exception fast
do
  clang++ -O3 -std=c++17 "$S/$f.cpp" -o "$G/$f"
done
clang++ -O3 -std=c++17 -DCHANNEL "$S/clocks.cpp" -o "$G/channel"
clang++ -O3 -std=c++17 -DTIGHTEN "$S/order.cpp" -o "$G/ordered"
clang++ -O3 -std=c++17 -DTIGHTEN -DASCENDING "$S/order.cpp" -o "$G/ascending"
clang++ -O3 -std=c++17 -DGUIDE "$S/digits.cpp" -o "$G/guide"
clang++ -O3 -std=c++17 "$S/digits.cpp" -o "$G/branches"
clang++ -O3 -std=c++17 -DTWO "$S/exception.cpp" -o "$G/two"
for f in practice literal decide proofs width sharing batch monotone extend complete control_order split recheck digits guided confirm
do
  python -B "$S/$f.py"
done
python -B "$S/confirm.py" --rotate
python -B "$S/confirm.py" --reorder
for f in branches exception two fast tight nulls last_checks audit
do
  python -B "$S/$f.py"
done
```

## Results

### Controls and literal decoding

[Controls](../../results/work/W795/controls.json) took 4.01 s. Both searches matched direct enumeration of 22,294 turn tables on 192 tiny decisions (114 yes, 78 no). The grid j/120 includes all cut points through multiplicity six. In AABB, ranks 1 and 2 require opposite halves of the draw, whichever turn is used. Place rank 1 on row i and rank 2 on row i+1 mod 3 at clock i. Any two rows work, all three together require an impossible odd cycle under either rule. All 48 full practice packets passed both decisions without supplying the turns and verified exactly at the generating settings. They include 23,612 wrapped visits and 250 singleton visits.

[Literal failures](../../results/work/W795/literal.json) took 0.97 s. Of 5,832 Eye panels, 3,537, 1,812, 357, 89, 22 and 15 first fail after 0, 1, 2, 3, 4 and 5 legal ranks respectively. Of 648 settings, 473 fail somewhere at clock zero, 159 first fail at one, 14 at two and two at three. No complete panels to read. The 93,312 null panels also give zero completions, longest prefix 10. No forbidden first card on any packet. No readability selection or statistical inference.

### Joint turns and draws

[Decisions](../../results/work/W795/decisions.json) took 51.35 s elapsed, 26.23 / 20.23 CPU s. The two D stops are identical here. The following counts retain named books on two decks, both frames and both samplers. A row failure means that no single turn survives its own equal-clock visits. Pair means no two surviving turns agree on every shared clock for that pair. Propagation means that individual pairs had support but enforcing consistency across rows emptied a domain. These are first deciding stages, not claims about unique or minimum contradictions.

| Books | Row | Pair | Propagation | Survive |
|---|---:|---:|---:|---:|
| EN grouped | 56 | 16 | 0 | 0 |
| FI grouped | 34 | 16 | 22 | 0 |
| EN layered | 72 | 0 | 0 | 0 |
| FI layered | 36 | 36 | 0 | 0 |
| EN cycle | 72 | 0 | 0 | 0 |
| FI cycle | 72 | 0 | 0 | 0 |
| Eyes | 342 | 68 | 22 | 0 |
| Eight body relabellings | 2,738 | 506 | 212 | 0 |
| Eight random heads | 2,810 | 502 | 144 | 0 |

All 7,344 two-deck decisions checked, no caps. Independent explicit clocks needed no branching on the eyes, and branched on eight null cells. With D counted twice, Eye stages are 518/100/30. The 54 books give 43 distinct equality patterns even after allowing rotations, so 344 decision cells per packet after both aliases. Only cycles alias. Using keyword indices 1..8 in W709 order and 0 for original, EN aliases are {2,4,6}, {3,5}, {7,8}, FI {0..7}. Named literal readings stay separate. The receipt gives both routes' first conflicts for every case, zero-based. In the pair search a reported clock is where the last pair disappears **after** full unary filtering. It is not necessarily the shortest failing prefix.

[Small proofs](../../results/work/W795/proofs.json) give an explicit subset of raw visits for every one of the 216 c3 deck/book/sampler cells, also covering c1 by clock translation. [proofs.py](../../scripts/work/W795/proofs.py) shrinks the relevant rows, clocks and individual observations while keeping a contradiction by propagation. Its separate verifier looks up each triple (preceding card, raw c, printed card) in the messages, deletes physically and retests from scratch using just those triples. All pass in 3.90 s. The 171 unary proofs use 2–9 visits each, the 34 two-row proofs 6–15. Of 11 propagation proofs, five need only three rows in this construction, five use four and one uses seven, with 18–62 visits. No minimum-size claim.

**A six-visit example.** Use D, rounded draws and the original Finnish layers. At c47 the two cards printed after 13 have ranks 20 and 52. Requiring one common draw there leaves 27 of 82 turns. For every one of those turns the rank 8 seen after 13 at c28 needs a draw below 1/2. At c111 the two cards after 25 have ranks 12 and 55. They leave 30 turns. Every one makes the rank 75 after 25 at c28 require a draw of at least 1/2. The same c28 draw cannot do both.

### Return after edits

[Forks](../../results/work/W795/forks.json) took 4.85 s for 32,000 paired practice edits. Every trial uses 64 consecutive normalized characters, matched deck and frame, book drawn from the corresponding chart, 20 unchanged letters, k substitutions to independently chosen different letters, then the original continuation. At the first difference two distinct letters cannot emit the same rank. Once the suffix is shared, one equal glyph synchronizes both predecessor states for the next clock. The code counts the first four consecutive matches from the first edit and checks the rest of the suffix. A censoring code of 41 means >40. Columns give k=1,2,3,4 in order. Settings cycle over the 12 stop/frame/sampler combinations, with a chart rotation and a uniform original/keyed index. These are descriptive mixtures.

| Rule and language | Median X₄ | Percent X₄ ≤ 4 | Censored out of 2,000 |
|---|---|---|---|
| Literal EN | >40, >40, >40, >40 | 7.60, 7.45, 5.90, 4.00 | 1030, 1025, 1049, 1072 |
| Literal FI | >40, >40, >40, >40 | 6.20, 5.35, 4.05, 3.15 | 1100, 1117, 1100, 1149 |
| Random turns and draws EN | 28, 29, 28, 29 | 8.85, 8.65, 7.80, 5.90 | 754, 748, 743, 758 |
| Random turns and draws FI | 30, 29, 32, 32 | 8.40, 9.25, 6.05, 3.80 | 797, 800, 814, 834 |

### Follow-up 1 — two observations suffice for all cycle orders

[Width check](../../results/work/W795/width.json), 0.69 s. On D at raw c66, E3 prints 70 after 9 at rank **0**, W1 prints 33 after 6 at rank **81**. A first copy of a nonsingleton needs the lower half of the draw, a last copy the upper half. A shared draw is impossible unless at least one of these visits uses a singleton. This excludes every book on D without singletons even if each individual visit gets its own turn.

On D9 at raw c54, E1 prints 3 after 24 (rank 3), W2 prints 34 after 78 (rank 78). This excludes every book with width d≥4. For y<d the inclusive prefix of y+1 sites has at most floor(m/2) copies, so the ordinal is below floor(m/2). At y≥82−d the inclusive suffix gives the reverse bound. Both samplers require opposite halves, including the tie convention. The minimum conflicting d is 4 on D9 and 1 on D, unchanged at c3. All null traces have thresholds 1–3.

In any English cycle order, 26 letters occur three times a distance 27 apart with closing gap 28. The remaining letter has gaps 27,27,27,1 and cannot occur three times within 27 sites. In Finnish, two-copy letters have gaps 30 and 52. With 22 letters in the third layer, a three-copy letter's third site follows its second by 30 minus the number of skipped letters before it, at least 22. Its closing gap is at least 22 too. Thus widths are at least 27 and 22 respectively. This covers all 27 and C(30,8)=5,852,925 respective multiplicity orders. At widths 27/22 the numbers of conflicting clocks are 97/83 on D9, 93/82 on D. [width.py](../../scripts/work/W795/width.py) checked 1,155 tiny partitions, 2,000 alternate cycle orders, all supplied books and 16 positive cycle packets.

### Follow-up 2 — local freedom

[sharing.py](../../scripts/work/W795/sharing.py) compared exact bin projection with direct emission on each interval. All 148 small comparisons and 48 positive packets passed. [Sharing results](../../results/work/W795/sharing.json), 11.47 s. Counts below are compatible settings, keeping the 54 named books and merging only the D stop alias. These are existence tests with no reading of fitted text.

| Packet family | Settings | Private draws per (g,t) | Private turns per (g,t) | Both private per (g,t) |
|---|---:|---:|---:|---:|
| Eyes | 432 | 90 | 184 | 184 |
| Body relabellings | 3,456 | 718 | 1,440 | 1,452 |
| Deck heads | 3,456 | 646 | 1,320 | 1,324 |

Of the 432 Eye settings, 248 have an impossible (g,t) even with both freedoms. Another 94 require changing the turn for a predecessor across clocks. The remaining 90 pass all three separate relaxations yet fail the original joint rule. As the nulls illustrate, compatibility in the weaker models is easy to obtain.

### Follow-up 3 — exchanging two sites

[Exchange results](../../results/work/W795/exchange.json) cover 173,088 named different-letter swaps, 133,519 ordered equality patterns after ignoring letter names and duplicate layouts. Each was checked on both c3 decks in every packet. At a visit, both R and F bins for the same ordinal contain a common point, so permitting either gives the interval from the smaller lower to the larger upper endpoint. This is a relaxation allowing the rounding rule to differ even between messages at one clock. The two routes used the same list of raw cases. [edge.hpp](../../scripts/work/W795/edge.hpp) sweeps integer interval endpoints for support on every incident pair. [forward.hpp](../../scripts/work/W795/forward.hpp) simulates both forward choices on all elementary intervals and propagates possible clock sets. Both branch as needed. [batch.py](../../scripts/work/W795/batch.py) and [batch.cpp](../../scripts/work/W795/batch.cpp) took 534.20 s elapsed, 172.93 / 343.73 CPU s including checks.

* All 666 tiny decisions agreed with direct enumeration for R, F and their union. All 48 additional bilingual packets with exchanges passed at their fixed sampler and in the union.
* All 267,038 Eye decisions failed, including 110,977 by unary conflicts. Of the rest, 133,731 failed by propagation in both routes, 22,240 required branching only in the clock route, 90 in both. All 4,272,608 null decisions failed too. No cap or need for a stricter recheck. The two digits of each histogram key record the pair and clock route respectively, with 0 for unary failure, 1 for propagation, 2 for branching and 3 for compatibility.
* This rules out a single exchange of two book sites. It does not rule out a change in letter counts or arbitrary reordering of the weighted books.

### Follow-up 4 — order alone fails

[First order pass](../../results/work/W795/monotone.json), [stronger propagation](../../results/work/W795/extended.json), [remaining checks](../../results/work/W795/completed.json) and [last positive](../../results/work/W795/control_order.json). The two traversals order different objects. [cuts.cpp](../../scripts/work/W795/cuts.cpp) puts the jth threshold of size m before the next, stores predecessor and successor sets of cuts, and rules out any turn demanding a lower cut already forced above that clock, or the converse. [order.cpp](../../scripts/work/W795/order.cpp) builds direct lists and a graph of clocks. Assigning an ordinal places the clock after all clocks with smaller ordinals of that size and before those with larger ones. The tighter pass also propagates the implied ordinal bounds of earlier and later clocks for every size. Both branch on a smallest surviving turn domain. Positive checks topologically order the combined clock and threshold graph and replay every ordinal.

* All 86 distinct c3 Eye cells failed under arbitrary monotone thresholds. These are 43 equality patterns × 2 decks. The sampler is now a variable, and shifting clocks covers c1. All 1,376 matching null cells failed too. Of the 1,462 decisions, both routes finished 894 in the initial 0.15 CPU s slices. The other 568 passed the additional median rejection test. All general negatives checked after extending open cells to 2 s and then 15 s for the six remaining null cases. No order assumption beyond monotonicity within each multiplicity is needed for this particular exclusion.
* During control development, a practice replay caught a missing direct predecessor/successor when updating clock reachability. This affected the new clock-order code only. I corrected it before testing any Eye cells with that code. A three-clock cycle across sizes 2, 3 and 4 and its six single-visit deletions are now regression checks. On restart, 148 tiny cases matched exhaustive table and clock ordering. All 48 additional positive packets passed supplied-turn replay and unsupplied search in both routes. In the first timed pass 4 and 10 unsupplied searches capped respectively. After 2 s one packet remained in both, after 20 s only in the clock search. That last practice check passed in 3.79 s using ascending row ties and ascending turns. This ordering change did not affect the Eye or null search. These are feasibility checks, with no plaintext recovery requirement.
* The four passes took 132.74, 147.96, 43.84 and 5.23 s elapsed, including practice and replay. The stronger function still uses the **same** thresholds for every letter of the same size. This does not address letter-specific thresholds.

### Follow-up 5 — the forks are not necessary for rejection

There are 55 predecessor-clock pairs asking for more than one rank, accounting for 120 of 895 distinct c3 visits. The other 775 have just one rank per pair, so **no turn can be lost to a within-row conflict** on that subset. [split.py](../../scripts/work/W795/split.py) tested the subsets separately, 43 distinct book patterns × 2 samplers × 2 decks per packet.

| Cells | Forks alone compatible | Other 775 compatible | Disjoint failures on both parts |
|---|---:|---:|---:|
| Eyes, 172 | 43 | 0 | 129 |
| Body relabellings, 1,376 | 349 | 0 | 1,027 |
| Deck heads, 1,376 | 304 | 0 | 1,072 |

On the 775 visits the pair search decided 30 Eye cases by direct pairs, 70 by propagation and 72 by branching. [First pass](../../results/work/W795/split.json), 267.60 s elapsed, 58.22 / 197.23 CPU s, about 0.108 CPU s per trial. All 96 positive subsets passed. The clock search capped in 356 cells (30 Eye). [Recheck](../../results/work/W795/recheck.json), 71.61 s elapsed, 1.11 / 66.67 CPU s. The clock search now also links each pair of rows that meet twice or more by the intersection of their explicit draw supports, still checking the clock variables. All 356 finished under 1 s each after rechecking the tiny suite and 96 positive subsets. Disjoint observations can still share a glyph in adjacent transitions.

### Follow-up 6 — without any copy order, compatibility can be generic

[digits.cpp](../../scripts/work/W795/digits.cpp) tried a necessary and sufficient condition for arbitrary per-size choice functions. The pair traversal removes turn pairs with equal m but unequal ordinals at the same clock. Its independent traversal assigns the required digit on first use and propagates it to every forward list at that clock. A compatible c3 witness also checks at c1 because the first two new clocks each have a single common rank and predecessor, verified on every packet. An assignment of different scalar draws to every distinct clock can realize this choice table by arbitrary functions. **There is no monotonicity left.**

[Initial decisions](../../results/work/W795/digits.json) took 157.77 s elapsed, 118.75 / 150.00 CPU s at 0.18 s per trial. Both implementations matched 22,833 tiny turn tables on 222 decisions. All 48 supplied-table practice controls passed. Only 16 of 48 unpinned positives were found by at least one route in these first slices. [guide.hpp](../../scripts/work/W795/guide.hpp) then ordered branches by passing normalized support weights, up to 48 iterations with 60% new weight. The first ordering compensates for the 1/m fraction of attainable digits, the second gives weight m−1 per visit, 0.08 for a singleton. No probability threshold removes turns. All 48 unpinned practice cases passed in the first ordering and were independently replayed. The two orderings also matched 148 additional tiny decisions.

[Ordered retries](../../results/work/W795/guided.json) used 0.28 s per ordering on the 725 cases with an outstanding traversal, 361.82 s elapsed including practice. A cap on a repeat search cannot undo an already verified witness. [confirm.py](../../scripts/work/W795/confirm.py) re-obtained the Finnish choices in memory, checked both frames, and sent each to the other implementation. This [confirmed 129](../../results/work/W795/confirmed.json) of the 130 outstanding Finnish decisions. The last, random relabelling l5, D, original Finnish layers, capped at 10 s. [Rotated turn orders](../../results/work/W795/rotated.json) and [row tie changes](../../results/work/W795/tie_breaks.json) also capped. [Splitting](../../results/work/W795/branches.json) the two smallest local domains (22 and 23 turns) gave a compatible first branch in 0.0063 CPU s, again replayed independently. These steps change traversal order only. The last four elapsed times were 14.80, 36.50, 10.22 and 0.40 s.

| Fully unordered, distinct patterns × decks | Verified compatible | Checked impossible | UNKNOWN |
|---|---:|---:|---:|
| Eyes | 36 | 14 | 36 |
| Body relabellings | 288 | 117 | 283 |
| Deck heads | 288 | 124 | 276 |

All 36 Finnish grouped and layered Eye settings work numerically. So do **all 576** of their null counterparts. Every cycle case fails. Of the English grouped and layered cases, only 17 null cases are proved impossible. The other 595, including all 36 Eye cases, capped. No reading of the compatible assignments, no claim of Finnish text and no exclusion from a cap.

### Follow-up 7 — one independent size is insufficient

[exception.py](../../scripts/work/W795/exception.py) used [exception.cpp](../../scripts/work/W795/exception.cpp) to bypass disjoint-bin comparisons between the independent size and other sizes, or allocate a separate explicit clock for it. Cycles have two eligible counts, grouped and layered books have six. The resulting 460 settings per deck all fail. On 920 Eye cells, 322 fail within a row, 508 by pair propagation and 90 by branching. The clock solver branched in 213. [Initial run](../../results/work/W795/exception.json) 9.71 s elapsed, 3.10 / 6.49 CPU s at 0.012 s per trial. Four of 14,720 null cases needed an additional check of up to 1 s, recorded under single in [fast.json](../../results/work/W795/fast.json). All nulls also fail. All 160 tiny comparisons and both decisions on 48 new bilingual practice packets passed.

#### Follow-up 7b — two independent sizes are also insufficient

There are 36 distinct grouped or layered patterns, each with 15 pairs of sizes, plus seven cycle patterns with one pair. This gives 1,094 settings per deck over R and F. **All 2,188 Eye settings fail.** The two exceptional sizes may use any digits, separately at each clock. For every other size the choice must still come from the same draw under one fixed sampler. Therefore, for a grouped or layered book to fit by changing only this part of the rule, at least three different copy counts would have to depart from that sampler somewhere. The set of exceptions is global across the packet. No assertion that three suffice.

* [two.py](../../scripts/work/W795/two.py) used 0.005 CPU s first slices, 137.37 s elapsed total. The [first pass](../../results/work/W795/two.json) left 1,017 Eye cells lacking at least one decision. [fast.cpp](../../scripts/work/W795/fast.cpp) precomputes pair supports and prioritizes turns removing fewer neighbors. Its second implementation keeps three exact interval bounds per clock and filters every remaining turn against the new bounds when any row is assigned. A support with no restriction uses the full interval. This avoids scanning all possible digits on every update.
* [Fast pass](../../results/work/W795/fast.json), 74.13 s elapsed including the four one-size null rechecks. Slices of 0.055 s for eyes and 0.004 s for nulls. This left 117 Eye cells, all Finnish. [Deeper checks](../../results/work/W795/tight.json) took 42.82 s elapsed, with 0.8 s Eye slices, then 4 s ceilings for the last two, plus 0.05 s slices on nulls missing one decision. All Eye decisions agree. Both traversals verified 206 tiny cases, including 36 nine-site examples with three nonsingleton sizes. Four of 48 new bilingual practice packets had an initial timeout. The faster traversal and up to 6 s for residual practice checks gave 48/48 positive by both methods. No Eye conclusion uses the initial timeouts.
* For the 35,008 matching null cases, [nulls.py](../../scripts/work/W795/nulls.py) tried remaining cases for 0.023 s, then one-sided proofs for 0.12 s, then remaining cases for 0.16 s up to the shared budget allocation. [Null pass](../../results/work/W795/nulls.json), 214.41 s elapsed. [Last checks](../../results/work/W795/last_checks.json), 24.33 s elapsed, gave 1 s to each of three English nulls and 0.45 s to one-sided decisions. All 120 closed. The totals below merge only completed checks. No null or Eye case produced compatibility under the two-exception rule.

| Two independent sizes | Checked impossible | UNKNOWN |
|---|---:|---:|
| Eyes | 2,188 | 0 |
| Body relabellings | 16,191 | 1,313 |
| Deck heads | 16,350 | 1,154 |

For the Finnish weighted books, the unordered witnesses give a matching **upper bound of five exceptional sizes**. There are six nonsingleton copy counts, 2, 3, 4, 5, 6 and 10. Leave any one count m on the shared sampler and use its witnessed ordinal at each clock. For F choose the midpoint (o+1/2)/m. For R choose o/(m−1) except that the last ordinal uses the midpoint of its final bin to stay below one. Set an unused draw arbitrarily. The other five counts use their independent digits. Together with the lower bound this leaves 3, 4 or 5 as the minimum, separately for each Finnish weighted book and deck. The audit checks both choices at all 540 book/size/ordinal combinations. This construction is purely numerical.

### Costs and final checks

[audit.py](../../scripts/work/W795/audit.py) joins the timed passes, checks coverage and sums the recorded CPU times across the main searches, practice checks and extensions. The native search totals are 1,358.26 s for the pair/threshold route and 1,389.45 s for the forward/clock route. They include superseded timed slices, and exclude Python orchestration, building and the early control-only error caught before the order scan. Even charging the full pre-fix control attempt (under 15 elapsed seconds) to each leaves both within 1,500 CPU s. The separate read-only proof check verified all 5,832 literal prefixes and 216 subsets covering all 648 named decisions. All Python sources parse and all C++ configurations pass syntax checks. The 26 receipts total 3,530,939 bytes, largest 626,085 bytes. The local executables and transient logs were removed after use.

## Limits

The original menu is closed on these fixed books and stable deletion ranks. The seven extensions change assumptions separately. Their negative results cannot be combined into an exclusion allowing all changes at once. In particular, changing the order of the weighted alphabet arbitrarily, a new deletion rule or different clocks across panels remains open. The interchangeable copies and the numerical fit say nothing on their own about English or Finnish wording. No fitted plaintext, recovery gate, new statistical claim or solution.

The only open timed scopes are in the extra tests. Arbitrary unordered selection left 36 English Eye and 559 English null cases UNKNOWN. The two-size extension left 2,467 Finnish null cases UNKNOWN. None of these cells contributes an exclusion. I stopped extending the menu to stay within the two route budgets. The unresolved controls prevent a full comparison for those extensions. The main 16 matched null packets all failed as well, so the main contradiction supplies no positive Eye lead.

## Next

* Test whether three independent copy counts suffice in the Finnish grouped and layered books. The current bounds are three to five. A first pass over all 20 triples, with both decks, samplers and matched controls, would cost roughly 1–3 CPU hours per route at 0.15–0.4 s for each of 24,480 cases. Hard cases may take longer.
* For the fully unordered English cases, branch on the common digits for sizes two and four before assigning turns. Start with the 16 English grouped and layered practice packets and the 36 Eye cases. Budget about one CPU hour per implementation at 60 s per case, before nulls. Retain the same no-text decision and independent replay.

WORK_SUMMARY id=W795 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
