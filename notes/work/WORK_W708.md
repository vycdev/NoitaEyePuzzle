# W708 — Test a hidden card move at word boundaries (Codex worker 4, GPT-6, 2026-12-14 10:07:32–11:02:53 UTC)

## Result
* **Zero of 723,396,128 settings worked**, counting the identity control. Neither seeded deck fits a fixed swap, reversal or one-card insertion at spaces, even if a second key can switch that move on and off at every space. All requested Eye searches finished within budget.
* Even allowing a cipher that could repeat a glyph twice in a row, every joint path needs at least **38 reader slots**. The proposed alphabets use 27, 30 or 37.
* If ordinary letters must prevent doubles, each panel fails on its own within **36–46 payload characters**.
* Under that same safety rule, the openings through c24 rule out even a different permutation at every space if it rearranges only seven shared slots.
* The result leaves other reset decks and word-dependent mechanisms open. No plaintext was recovered.

## Test as fixed before running

A reader is a fixed slot used for one plaintext symbol. The bank contains all readers, including the space slot h. The question is whether one bank can serve all nine messages with an independently chosen physical move and possibly a second key switching that move.

[W679](WORK_W679.md) motivates one common reset and external deal. [W690](WORK_W690.md) found widths 82–83 with generator-supplied moves and unit steps in either direction. The separator work in notes/IDEAS.md (steps 1993, 2011, 2026, 2068) and data/research-map.json (e.g. lazysat-2026-space-move) concerns support constraints, repeated passages or practice keys. I found no matching exhaustive test of these two resets with this physical menu, every advance and independent switches. Prior facts used include lengths, deal, shared openings and absence of adjacent repeats. Decision screen only. No holdout, statistical inference, letter assignment, literal Eye reading, key extraction or recovery gate.

* Cross-check data/derived/messages.json with base-five digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check results/work/W671/deck.json by independent arithmetic and W690. From 234899046 multiply by 16807 mod 2147483647 before each draw, swapping i descending from 82 with the nearest integer to i times state divided by modulus. Use D9 after nine draws and D after 82, states 1465118639 and 278659395. Require slots 74..82 to give c0. Reset to the same B per panel at c1 or c3, leaving all earlier fields external and unchanged.
* For every left step d=1..82 and space slot h=0..82, read the card at r then rotate by d. Only at r=h, apply one common move on the rotated array. First test always applying it, then independently allow skip or apply on every occurrence, even on equal openings. No word-length assumptions. Test 3,403 swaps, 3,403 nontrivial nonwrapping inclusive interval reversals, 6,806 extractions with stable insertion at a different final index. Also include singleton reversals as identity separately. Alias by identical permutations, retain raw counts. Distinguish first h at c1, c2, or later (including absent, split out if needed) when starting at c1.
* Require one bank containing h and every reader across resets, of exactly A=27,30,37 separately. For any enabled update from any bank slot, the emitted card's landing site must be outside the bank, even for unused slots, self-loops and both optional choices. Before testing moves take the joint required set through the first h in each panel (or end), using only move-independent restrictions. Then check h's special landing. Use inverse positions, sharing prefixes and alphabet tests. Prune at first conflict, excess width or impossible extension. In step-d order all ordinary conflicts join neighbors. Force h, handle its special edges separately and count the maximum independent extension on the remaining paths. Branch only at h, carrying required sites between panels. Cap optional search at 20,000,000 binary decision nodes per deck/frame. Count trials, failures, passes and caps separately.
* Controls before scoring include all-bank and all-switch-string comparisons on small prime decks, inverse versus physical list traces, and full-size English and Finnish plants under each policy plus intentionally unsafe moves. Use Python Random(708), uppercase data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt with runs outside A–Z (also ÅÄÖ for Finnish) collapsed to one space. Check known-path forward and inverse agreement and acceptance for legal plants. Unsafe controls must be rejected when a forced bank conflict is present. Independently recheck negatives including skipped classes with physical lists and separate safety logic.
* A complete zero excludes exactly the tested cell for any naming or plaintext. Optional zero covers all switches requiring both choices universally safe. A pass gives compatibility only (UNCLEAR), a cap or failed check leaves its scope UNKNOWN. No p-value or reading credit for survival. Store only counts and contradictions for the Eyes.

Independent replay will first try a necessary condition alone. Permit any size, check forbidden pairs directly on physical lists, and branch without assuming equal switch choices in different panels. If that already gives zero, the verification also covers all bank sizes under the same safety assumptions. Otherwise recount the surviving subset with a separate exact extension test. Use one decision per actual optional fork, suppress identical identity children and irrelevant final updates.

Development correction before any Eye scan. The initial sequential skip-first DFS hit 20,000,000 decisions on positive control 6814 (zero-based, EN D9 c1 optional swap), so its answer was UNKNOWN. Many histories can reach exactly the same required sites at a reset. Keep the decision rule, primary budget and plants fixed, memoize equivalent reset subproblems and omit switches whose entire moved support is absent from the rest of that panel. Check again against the brute oracle and include the capped case. These optimizations do not couple switch choices across resets.

<details>
<summary>Follow-up rules fixed before each additional test</summary>

### Follow-up 1 — allow moves that could double

Fixed after both safety passes and before the width-only run. Drop every forbidden edge, even when skipping. Under this relaxation every mandatory path is also an optional path. Keep the two decks, both frames, 82 advances, 83 h, and all 13,286 distinct move permutations including identity. Test whether any optional path fits at most 37 required sites, h included. Smaller widths extend freely. Zero excludes all three sizes even without the safety assumption. Nonzero establishes only compatibility with this weaker test. Use the same cap of 20 million binary forks per deck/frame for this separate screen. Keep the joint pre-h union. Try E3 first because it is longest. If needed, carry the union into all other panels. Compare against exhaustive tiny histories and the known legal and intentionally unsafe prose paths. Require independent confirmation before relying on a negative. Report partials as UNKNOWN.

### Follow-up 2 — a different permutation at every space

Fixed before testing. Keep B, reset, frames, d and h. Allow any permutation at every space independently, skip included, on one common support S of at most k physical slots of the rotated deck. Even drop the size constraint and every forbidden edge *out of h*. Keep only safety for nonspace readers. Test k=2,3,…,12 in ascending strength, stopping at the first unresolved level or resource cap (at most 20 million support-search nodes per deck/frame/level, about 20 minutes for this follow-up). No switch choices are searched here. A completed zero rules out all such moves through k. Any survivors of this necessary test or unfinished checks stay UNKNOWN. No support or bank is returned for the Eyes.

Use step coordinates relative to h. At time t a card initially at q would read q−t. After any possible earlier space at u, add S+u+1 to a mask U of potentially changed reset coordinates (mod 83). A card outside U is still at its baseline position. A space is possible only if q=t mod 83 or both q and t mod 83 are in U. Overestimate by allowing all such events, even mutually inconsistent ones. Reject if forced positions conflict. Branch only on support additions that could remove a conflict. Control with variable-permutation plants and exhaustive small supports, then confirm the certified lower bound using an independent implementation. The slots must come from one common set. Their permutation can change on each event.

Follow-up 2 development note. A combined assertion (control verdict or search cap) stopped the first plant run before the Eyes. Check all 240 known supports directly in both representations and rerun the original search diagnostically to distinguish a false rejection from an exhausted search. Keep the 5,000 tiny exhaustive decisions and all Eye bounds unchanged. No exclusion if the replay finds a false rejection.

### Follow-up 3 — two adjacent packets, including wraparound

Fixed before testing. The original insertion takes a one-card packet, and the original reversal acts on one interval. Extend to two adjacent nonempty packets on the physical ring. Enumerate 83 starting slots and lengths a,b ≥ 1 with a+b ≤ 83. Exchange the packets, independently reversing either or both before reinsertion. This gives 1,129,796 descriptions before aliases. Include the same fixed move or skip independently at h. Keep both resets, both frames, all d,h and universality on ordinary readers. Drop both the width limit and the special h landing constraints. Thus a zero includes mandatory, optional, and even non-universally-safe space updates, provided ordinary updates remain safe. Test as a necessary condition only. Nonzero is unresolved, as is a cap.

Use a shared decision tree over sets of moves. At a node every remaining operation has reached its next space under the same earlier bit string. Apply the same branch bit to the entire set, filtering each member at its own clock and with its own bank. Keep both children, including distinct histories on equal openings. Split the set into deterministic batches for memory. Count actual binary set splits (cap 20 million per deck/frame), plus scalar move/branch incidences separately. Recheck with physical arrays in a different panel order and cross-check aliases, including overlap with the original menu. Compare on short synthetic packets with explicit switch enumeration and on supplied full-size paths. Retain counts, no recovered parameters.

### Follow-up 4 — keep the order of possible space moves

Fixed after the k=6 caps and packet checks. The first support test pooled all slots ever exposed to a possible space. That can put a card in a slot it could only have visited before its first move. For the same variable-permutation class instead propagate each observed card from its reset slot through earlier possible spaces **in order**, adding the translated support only when it intersects its current possibilities. At the read, remove sites incompatible with forced ordinary pairs. An empty set rejects, a singleton is forced, a set containing h permits a move. Interleave panels by clock. Keep all other uncertainties relaxed, including h safety and bank width. This is a new necessary condition. It does not regrade the prior cap.

Check arbitrary subsets for k=6 through 12, stopping by cell at the first unclosed level. Also test a different physical restriction, any common contiguous circular interval of up to L slots. Take the largest completely rejected L and count the first surviving length, separately per deck/frame. Use monotonicity under support enlargement. Keep a 20-million support-node limit per cell/level, stop new levels after about 20 minutes and count any interruption as UNKNOWN. For every support region pruned, verify a contradiction on its largest allowed set in a different coordinate system. Check the rules on all small subsets and on variable-move plants. Zero for all regions is an exclusion, nonzero only an unresolved necessary condition. Do not retain surviving settings.

### Follow-up 5 — consistency between sightings of one card

Fixed after the interval scan and before the repeated-card run. Keep the variable circular support and ordinary-reader safety of Follow-up 4. A card observed at two clocks must travel between the selected reader sites. Filter its domain both forward and backward, resetting at panel boundaries. At the clock of the card's own emission it can make an extra jump only from h. Permit other cards to jump inside the shifted interval if that clock can be a space. Exchange forced bank conflicts across panels until stable. Split only on ambiguous space versus nonspace, to a maximum of 2,000 forks per interval and 20 million per deck/frame. Verify via a separate propagation implementation, short explicit variable-permutation histories and full planted paths. A surviving domain or cap is UNKNOWN. A verified contradiction rules out the interval and every smaller one it contains.

Try each length above the last uniform exclusion through 41, ascending separately per cell. Stop that cell at the first unclosed length or after a shared 15 minutes. Only run the new test on intervals that passed Follow-up 4. Recount that filter against its recorded histogram. A surviving configuration is never extracted.

### Follow-up 6 — require an intervening nonspace

Fixed after the repeated-card test. Same variable interval model, stopping rules, controls and double replay as Follow-up 5, with the additional rule that a space may never immediately follow a space within a panel. This matches the normalized source convention, but is not assumed in the main result. Leading and trailing spaces remain possible. When a space is forced, forbid h in its neighboring cells. When necessary branch on h versus its absence. Test only lengths above Follow-up 5's certified bound, reusing its unconditional exclusions. Use new tiny and supplied paths with the no-adjacent-space rule and keep the two implementations independent.

### Follow-up 7 — can the shared openings alone certify a bound?

Fixed before the opening-only run. Stop all panels at **c24 inclusive** just before the known c25 split, retaining the chosen c1 or c3 reset. Use no assumptions about later cells, adjacency of spaces, width, or landing at h. Apply Follow-up 4's chronological necessary condition for changing permutations on any common k slots. Check k=6 first, then 7 and 8 only where the previous level closed. Use a short-prefix heuristic to choose the support split, but independently verify every rejected support region on the actual opening. Reuse the exhaustive small checks and known-support controls. Same 20-million support-node cap per cell/level, 15 minutes shared across levels. Zero excludes even just these openings. Nonzero or a cap stays UNKNOWN. This does not alter the full-length run.

### Follow-up 8 — does any panel need the joint-bank assumption?

Fixed after the six-slot opening result. Allow **each panel its own** B, frame, d, h, move and bank. Test every original menu member, skip or apply independently. As in Follow-up 3, drop the width and all restrictions out of h, leaving just the ordinary-reader conflicts. For each of the 36 panel × deck × frame cases count survivors and track the furthest first conflicting payload cell. If all settings fail, this cell is a prefix certificate for that panel alone. Only claim such a bound if the independent physical lists reproduce it, including alias and pre-trigger classes. A pass leaves compatibility unresolved. Use the same tested batched search as Follow-up 3. Count forks and scalar incidences separately. Stop at 20 million set forks per deck/frame across its nine panels. Check the prefix statistic on explicit short histories as well.

### Follow-up 9 — what if the physical slot order is affine?

Fixed before testing. W671's deal does not establish how the deck is laid out for body processing. Take the original menu and allow a common reset chart B′[i] = B[(a+b·i) mod 83] with a=0…82 and b=1…82. The dealt labels remain external. Other affine deck work in the ledger concerns actions, namings or reset offsets. I found no identical separator test.

Conjugate into the original deck. Every ordinary advance stays an advance, d becomes b·d, and h becomes a+b·h. The special movement acts along an arithmetic progression of slots. Use all 83 starts, 82 nonzero strides, lengths 1…83 and reversal or rotation by one in either direction on the progression. Length two already includes all transpositions. Deduplicate as maps, separately count overlap with both earlier menus. Test optional use including mandatory as in Follow-up 3, ordinary-reader safety only, no width limit. Same set decision cap and independent replays. Compare actual affine physical lists to the conjugated rule on known paths. Applying the move before rotation instead conjugates by a further translation, already in the menu. Zero closes this extension, nonzero or caps are unresolved.

### Follow-up control — exhaust the forward image on tiny decks

Before this additional synthetic check, fix n=3 and 5, identity reset by relabelling, every nonzero advance, h, permutation (even outside the menu), both policies, bank sizes 1…3 and panels of lengths two and three. Forward-generate every legal bank's complete image, including every switch string. Do this with and without universal safety. Compare with the production inverse solver on **every** possible ordered ciphertext pair, including observed doubles. Require zero disagreements and zero caps. This supplements the random small-deck checks without any further Eye search.

</details>

## What was run

All code is in `scripts/work/W708/`, with compact JSON under `results/work/W708/`. Run from the repository root with assertions on. The system Python 3.9 had no NumPy, so I used the existing eyeloop Python 3.12.15 with NumPy 2.5.4. No installation or download. The commands below run serially. During the work I overlapped at most two CPU jobs. Each cap applies to the stated screen. Independent replays have separate counters.

<details>
<summary>Reproduction commands</summary>

```sh
mkdir -p generated/work_W708 results/work/W708
export PATH="$HOME/eyeloop/venv/bin:$PATH" OPENBLAS_NUM_THREADS=1
export TMPDIR="$PWD/generated/work_W708"
for x in scan physical support blocks reach chain; do
  clang++ -O3 -std=c++17 -Wall -Wextra -fno-modules scripts/work/W708/$x.cpp -o generated/work_W708/$x
done
clang++ -O3 -std=c++17 -Wall -Wextra -fno-modules -DW708_OPENING scripts/work/W708/reach.cpp -o generated/work_W708/opening
python3 -B scripts/work/W708/run.py controls
python3 -B scripts/work/W708/run.py scan
python3 -B scripts/work/W708/verify.py
python3 -B scripts/work/W708/run.py wcontrols
python3 -B scripts/work/W708/verify.py width
python3 -B scripts/work/W708/run.py width
python3 -B scripts/work/W708/support.py diagnose
python3 -B scripts/work/W708/support.py
python3 -B scripts/work/W708/blocks.py clock
python3 -B scripts/work/W708/blocks.py list
python3 -B scripts/work/W708/reach.py arcs
python3 -B scripts/work/W708/chain.py
python3 -B scripts/work/W708/chain.py spaced
python3 -B scripts/work/W708/reach.py opening
python3 -B scripts/work/W708/solo.py clock
python3 -B scripts/work/W708/solo.py list
python3 -B scripts/work/W708/blocks.py clock affine
python3 -B scripts/work/W708/blocks.py list affine
clang++ -O2 -std=c++17 -Wall -Wextra -fno-modules -fsanitize=undefined -fno-sanitize-recover=all scripts/work/W708/oracle.cpp -o generated/work_W708/oracle
generated/work_W708/oracle > results/work/W708/oracle.json
python3 -B scripts/work/W708/audit.py
```

The commands reproduce the completed portions. Omitting `arcs` also starts the interrupted full-length search in Follow-up 4. The final driver enforces the time limit inside a cell as well as between cells. No binary or large card trace is needed for replay.

</details>

`run.py` uses W690's loader and key material, cross-checks W671's complete draw/index records including the alternative rounding convention, and compares list moves against all source-to-destination maps. `verify.py` separately rebuilds the two decks by modular jumps and integer division and the nine records from CSV. It compares its framed inputs with the primary inputs byte for byte. To avoid running old top-level file readers, the controls load only the pure functions `land2` from W690/verify.py and `physical` and `encrypt` from dr2012_model.py. The latter is a physical reference for English mandatory plants after changing coordinates. Its original move-size restriction is not imposed here.

### Why the decision works

Use coordinate v = (r−h)/d modulo 83. The space is 0. For every other v its card goes to v−1. If both endpoints belong to the bank, speaking those two symbols in order can double a glyph. Conversely a repeat of that card must read exactly its landing slot. Require 0, forbid 1, and forbid the moved destination of physical h−d. In the optional model the unmoved destination h−d is always forbidden, even if a particular history never skips. A move returning the emitted card to h fails immediately. After removing the forced sites and their ordinary neighbors the available graph lies on the path 2 through 82. Taking the leftmost free vertex deletes at most its right neighbor and reaches a maximum by exchange. Any number of the added vertices may be kept.

The initial pass consumes each panel through its first h or end, starting with h required even if absent. Mandatory h's outgoing edge is deferred until the operation is known. Subsequent reads use the current inverse position with t advances undone. At a firing subtract the advance through this event, apply the destination map, then restore the offset. On reset only the bank and unresolved sizes carry over. If a move affects none of the labels still to come in this panel, applying it cannot change the path. Their positions remain identical under either choice and every subsequent common update. The reset cache is local to one operation. It keys on panel, required sites and active size mask. Each size can succeed along its own switch history.

`scan.json` counts distinct permutations then raw descriptions in each pair of numbers. For each size, depth counts observations in processing order, prefix union first, then remaining panels in order. A landing conflict is charged at the end of the initial pass. For a failed fork, retain the later of the two first contradictions (apply wins ties). Depth can span multiple panels. The independent physical check rotates a list, looks up the emitted card again to mark forbidden destinations, and processes the post-trigger parts from E5 back to E1. It tests all raw operations, without an extension test, width cutoff or cache.

## Results

### Mandatory and optional moves

Each deck/frame/policy has 6,806 (d,h) pairs. The 13,612 nontrivial descriptions reduce to **13,285** permutations. A two-slot reversal and two directed one-place insertions coincide with each adjacent swap. A three-slot reversal is the outer swap. No other overlaps occurred. The requested nontrivial menu spans 723,341,680 tuples across all eight cells. The 83 singleton reversals add one identity per (d,h). That gives 90,424,516 distinct parameter tuples per cell including identity. Across eight cells this is 723,396,128 tuples, or 745,665,360 raw descriptions. Multiple settings can generate the same output, so the counts carry no statistical independence assumption.

**All sizes give zero passes and zero caps.** The middle three columns below partition the 90,424,516 tuples at A=30. The final column is the independent physical replay's fork count over the 93,208,170 raw descriptions per row. It found zero even with unlimited width. After weighting the primary counts by alias multiplicity, all three failure totals agree exactly with the list replay in each row. The same check holds for the two stages of the width-only run at 37.

| Deck / frame | Use | Pair before operation | h landing conflict | Later pair | Inverse forks | List forks |
|---|---|---:|---:|---:|---:|---:|
| D9 c1 | always | 88,059,608 | 42,429 | 2,322,479 | 0 | 0 |
| D9 c3 | always | 90,172,082 | 15,563 | 236,871 | 0 | 0 |
| D c1 | always | 88,072,894 | 39,023 | 2,312,599 | 0 | 0 |
| D c3 | always | 90,158,796 | 18,774 | 246,946 | 0 | 0 |
| D9 c1 | optional | 88,099,466 | 11,294 | 2,313,756 | 2,659,328 | 2,848,805 |
| D9 c3 | optional | 90,185,368 | 5,558 | 233,590 | 291,043 | 320,984 |
| D c1 | optional | 88,099,466 | 20,746 | 2,304,304 | 2,831,095 | 2,761,331 |
| D c3 | optional | 90,172,082 | 8,075 | 244,359 | 264,479 | 276,638 |

At 27 one D c1 optional failure changes from a later pair to excess width. At 37, 6,231,134 first fail extension before testing a move, 9,800 when marking its landing and 124,420 later. All other failures at 37 are forbidden pairs. Primary scan 38.61 s, physical check 30.62 s (sums of cell times).

For the c1 frame, the first space on any panel is at c1 for 82 choices of (d,h). At exactly one d the first two ciphertexts have the same baseline reader, so only 81 additional choices first hit c2. These groups account for 1,089,452 and 1,076,166 distinct settings per row. Later or absent accounts for the remaining 88,258,898. One D9 pair never hits h on any panel, and no D pair does that. All absent cases die in the prefix pass.

| c1 frame | Use | Pairs reaching move test, first at c1 / c2 / later | Tuples reaching post-landing trace, c1 / c2 / later (A=30) |
|---|---|---|---|
| D9 | always | 82 / 81 / 15 | 1,085,980 / 1,060,738 / 175,761 |
| D | always | 82 / 81 / 14 | 1,084,624 / 1,059,646 / 168,329 |
| D9 | optional | 82 / 80 / 13 | 1,085,980 / 1,057,274 / 170,502 |
| D | optional | 82 / 80 / 13 | 1,084,624 / 1,054,842 / 164,838 |

### Controls

* Primary controls took 19.80 s. At n=5,7,11, 2,400 packets under both policies and three target sizes gave 14,400 matching decisions against explicit switches and banks. The oracle enumerated 162,774 histories and 581,842 subsets containing h (counted by policy and target). 168 size tests admitted mandatory only and 404 optional only. Thus requiring skip safety can remove a mandatory solution, and discretionary firing can rescue a path.
* Inverse positions agreed on 294,659 random physical reads. W690's marked-list helper checked 500 landings and its physical decoder checked 250 packets at unit steps. The prose grid had two packets per language × deck × frame × policy × move type, 96 in total, all accepted with exact supplied-path replay. The 24 mandatory English packets also matched dr2012. Another 96 versions sent h back to h. They had no observed double but failed safety, as required. Across all 82 d a forced h−d with a safe moved destination passed mandatory and failed optional. The independent list checker separately matched 2,400 small packets over 153,551 histories, accepting 417.
* No uncribbed Eye letters were named. There was no literal output to read or rank.

### Follow-up 1 results

Zero paths even at 37 slots with no universal safety rule. Both runs completed. The table counts distinct permutations after the joint width-only prefix pass, including identity. All these cases then required a 38th slot. Even a switch key that sometimes enables a move capable of doubling cannot rescue the original menu at these widths.

| Deck / frame | Pairs left | Tuples left | Inverse forks | List forks |
|---|---:|---:|---:|---:|
| D9 c1 | 223 | 2,962,778 | 7,054,807 | 7,402,712 |
| D9 c3 | 62 | 823,732 | 1,542,283 | 1,588,562 |
| D c1 | 221 | 2,936,206 | 7,178,692 | 7,226,712 |
| D c3 | 64 | 850,304 | 1,824,821 | 1,791,292 |

Inverse scan 42.49 s, list replay 248.89 s. The width-only tiny histories agreed again, now with 702 optional-only decisions and no mandatory-only decisions. All 96 legal and 96 unsafe prose plants fit. Inverse trace positions matched even on the random high-trigger stress packets, but 42 incidental size decisions on those random inputs reached the cap and stay UNKNOWN. These are separate from the exhaustive tiny cases, prose grid and Eye counts. The relaxed controls took 381.07 s including those searches. The list verifier also matched 800 independent tests straddling 37 slots, 448 feasible, 27,584 complete histories. See width.json, width_controls.json and width_physical.json.

### Follow-up 2 results

At k=5 all four cells closed. In deck/frame order D9 c1, D9 c3, D c1, D c3 this took 10,120,194 / 10,745,475 / 11,839,607 / 11,791,664 support nodes. Each k=6 run reached its 20-million-node cap, closing 1,973 / 954 / 1,295 / 1,327 of 6,806 base pairs in traversal order. Those runs remain UNKNOWN beyond their completed portions. The full k=2…6 series took 160.67 s. See support.json.

Why a support certificate covers skipped cases. Increasing S can only add possible space events and potentially moved coordinates. It can only remove forced conflicts. At a search node with some slots required and others forbidden, the solver finds a set of slots H that any rescue must touch. To keep an earlier nonspace forced in the approximation, one can protect either its baseline card or the space location from all previous possible moves. The union of these protections and the two conflicting readers' own protections suggests H. The implementation then **checks** the conflict on the maximal support outside H and all already forbidden slots, in physical coordinates. It partitions the rest by the first chosen member of H and recurses. At the size limit it checks the chosen set itself. Thus correctness does not depend on the heuristic finding a minimal H.

The diagnostic replay identified the earlier assertion as a search cap on synthetic plant 6 with k=8 (20 million nodes, no contradiction). Both formulations accepted the known supports of all 240 variable-permutation plants. They need no search to do so. The full search matched enumeration of 748,886 subsets across 5,000 small packets, rejecting 4,379 packets. There is no claim of recovering the supports of the positive plants.

### Follow-up 3 results

The two-packet menu has **820,039 distinct permutations**, 10,048 also in the original menu, so 809,991 are additional. For each of four deck/frame combinations, 6,806 × 820,039 = 5,581,185,434 distinct settings. Every setting fails ordinary-reader safety for every switch history. No caps. Initial prefixes left 178 / 19 / 177 / 20 base pairs. The clock implementation follows each requested card through the chosen firing times. The independent physical implementation gathers the rotated list, reverses panel order and checks both directed edges via emitted-card landings. The full multiplicity distributions and all verdicts agree.

| Implementation | Binary splits of sets | Individual move incidences at splits | Children checked | Total seconds including controls |
|---|---:|---:|---:|---:|
| Clock | 208,645 | 395,911,662 | 791,823,324 | 138.02 |
| List | 208,824 | 393,448,760 | 786,897,520 | 211.67 |

These counts come from explicit sets of at most 8,192 operations sharing a switch history. At each split every live member is tested with both choices. The two child sets keep their members' own positions and clocks, without equating events across panels. The binary decision cap here is on set splits. Individual move incidences exceed 20 million in the c1 cells. In the original menu runs the cap was on individual forks. The two methods matched explicit enumeration on 1,000 short packets with 28,449 histories, accepting 436, and checked 102,700 supplied positions in 100 full packets apiece. See blocks_clock.json and blocks_list.json. Before these runs an import name collision tried absent clock/messages.json and list/messages.json paths and exited. Limiting the W690 import path to its loader fixed it.

### Follow-ups 4–6 results

For a fixed interval start, a smaller interval allows a subset of the larger one's movements. A failure at length L therefore covers all shorter lengths at that start. The scan checks 6,806 × 83 = 564,898 choices of d, h and interval start per cell via monotone search. At length 83 the starts are aliases. No scan restricts how the permutation is chosen within the interval. All limits below are the **largest lengths entirely excluded**. A larger value means a stronger exclusion. The next length in each column has at least one unresolved case.

| Deck / frame | Ordered reachability | Cases admitted at next length | Repeated-card consistency | Also ban adjacent spaces |
|---|---:|---:|---:|---:|
| D9 c1 | 16 | 4 | 16 | 17 |
| D9 c3 | 21 | 1 | 21 | 27 |
| D c1 | 17 | 2 | 17 | 18 |
| D c3 | 24 | 1 | 26 | 26 |

* Ordered reachability. Start with the requested card's reset coordinate. For every possible earlier space u add the region S+u+1 only if the current set intersects it. Translate back to the read clock, remove forbidden sites and mark h possible if retained. Enlarging S can only widen these domains, remove forced readers and allow more events. The physical replay instead translates prior moves to the current clock by elapsed physical advances. It checks both sides of each length boundary. Both methods agree on 3,467,776 small support cases. They reject 3,599 more than the pooled test and still retain all 240 supplied full-size supports. All four interval scans took 54.26 s. The separate search on arbitrary six-slot supports was still on D9 c1 when the shorter opening certificate below superseded it. I interrupted only that W708 job. Its partial arbitrary-support search contributes no exclusion. See reach.json.
* Repeated cards. The first implementation sweeps domains of all cards in both directions. The second composes physical transitions only between consecutive sightings, including reset to first sighting. On the observed card's own update, a jump can originate only at h. Other cards may move whenever that observation could be a space. Every singleton forces a bank member. At a fixed point split the earliest remaining ambiguous h. Both methods agree on all tested cases. With adjacent spaces permitted they checked 10 intervals, rejecting six with four unresolved and 3,669 forks per implementation. With separated spaces they checked 53 intervals, rejecting 49 with four unresolved and 1,910 forks apiece. They stop testing a length at the first unclosed case. The untested remainder of that length has no exclusion credit. No cap in these runs.
* Against 2,400 tiny packets per policy, explicit physical histories gave 1,341 / 1,100 feasible. The two implementations preserved every feasible example, rejecting 1,042 / 1,288 of the others. The 17 / 12 false passes illustrate why a surviving domain does not establish a realizable sequence of permutations. All 96 full-size supplied paths per policy passed. The second series advances the seed-708 control stream by one random draw before generating its own examples. The runs took 56.05 s and 59.23 s. See chain.json and spaced.json.

### Follow-up 7 results

The openings alone exclude **any seven common affected slots**, even if different arbitrary permutations are applied at different spaces. With c3 starts this reaches eight slots. This is stronger evidence about sparse moves than the original fixed transposition test. It requires the shared support, common reset and ordinary-reader safety.

Each (d,h) has 4,560,333,160 possible supports of size 0…7. The search covers them by sets. For speed it tests the first seven payload clocks per panel when trying to enlarge a failed support region. A failed trial to enlarge only leaves more branches. Each claimed region is checked on its maximal allowed support by the physical replay through the opening, stopping on contradiction. When no support slot remains to add, the chosen support itself must fail. All 5,000 tiny decisions, 3,467,776 small subset checks and 240 supplied supports passed again. See opening.json. Total Eye cell time 519.08 s.

| Deck / frame | k=6 nodes | k=7 nodes | k=8 nodes | k=8 result |
|---|---:|---:|---:|---|
| D9 c1 | 1,814,375 | 9,913,394 | 13,596,984 | 1,809 base pairs closed, next passed the relaxation, UNKNOWN |
| D9 c3 | 52,602 | 226,986 | 1,218,754 | All 6,806 closed |
| D c1 | 1,802,480 | 10,106,460 | 20,000,000 | 1,963 closed, capped, UNKNOWN |
| D c3 | 40,898 | 190,663 | 1,112,520 | All 6,806 closed |

### Follow-up 8 results

**Every single panel fails**, even if nothing is shared with the others and the h transition itself can be unsafe. For each panel, the first reads shown below already force a conflict in all settings. Numbers count payload reads, so n reads from c3 end at c(n+2). They are the maximum over settings and histories of the first ordinary-reader conflict. Up to the preceding read at least one path still avoids that conflict in this relaxation.

| Deck / frame | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D9 c1 | 41 | 45 | 40 | 42 | 36 | 45 | 44 | 40 | 39 |
| D9 c3 | 41 | 38 | 39 | 40 | 40 | 46 | 42 | 38 | 37 |
| D c1 | 40 | 41 | 46 | 41 | 43 | 41 | 43 | 41 | 40 |
| D c3 | 40 | 40 | 44 | 45 | 40 | 43 | 39 | 39 | 42 |

Clock and list versions check 3,255,282,576 distinct and 3,355,494,120 raw panel settings respectively. All 36 first-failure bounds agree, no caps. Clock 160,030 set forks / 396,456,157 member incidences / 90.17 s. List 158,950 / 408,681,761 / 112.67 s. Both agree with 1,200 synthetic prefix tests enumerating 48,988 histories, 500 failing packets. See solo_clock.json and solo_list.json.

### Follow-up 9 results

The affine slot extension gives zero passes and no caps. The 1,694,694 progression descriptions give 810,080 distinct permutations. All 13,286 original permutations occur, as do 20,251 members of the two-packet menu. Accounting for the 10,048 shared by the two earlier menus, 786,591 permutations are additional. There are 5,513,404,480 distinct (d,h,move) tuples per deck/frame. Both implementations agree on every multiplicity. On 600 synthetic chart changes each, 300 moving before rotation and 300 after, all 72,000 reads agreed. Clock 155,547 set forks / 392,373,318 member incidences / 131.32 s. List 154,913 / 389,334,314 / 206.19 s. See affine_clock.json and affine_list.json.

### Final control and receipt checks

The forward oracle checked all 17,496 packet settings on three cards and 15,000,000 on five cards. Across both safety conventions and all three widths, **90,104,976 decisions agreed**, no cap. This includes 571,522 accepted safety decisions and 7,420,832 accepted width-only decisions. The oracle took 14.61 s. See oracle.json. I also compiled the C++ engines with undefined-behavior checks and reproduced the primary, physical, support, interval, opening, packet, individual-panel and affine synthetic checks. The final builds also reproduced scan.json and physical.json exactly apart from timing, including the depth histograms in scan.json. I did not repeat the incidental width-only stress search. The receipt audit checks failure buckets, independent totals, overlap, bounds, cap accounting and file sizes. The 18 receipts occupy 404,630 bytes, largest 225,579.

## Limits

The original menu is closed for D9 and D under the declared starts and constant advance. I stopped because even separate panel keys fail and removing safety still leaves a joint width contradiction. The broader packet and affine results require ordinary-reader safety. The support bounds require a common set of affected slots across all spaces.

Unrestricted changes of support, arbitrary reset permutations, advances depending on the word, other triggers and position emission remain open. Larger support cases that merely pass a relaxation or reach a cap remain UNKNOWN. No statistical anomaly or readable text was sought or selected. The recovery gate was neither attempted nor needed for the decision test.

## Next

* For the two unresolved c1 cases at eight arbitrary slots, require consistent movement between successive observations of a card during support branching. Use the same c24 cutoff and independent replay. Estimated 60–90 minutes.
* Test a space that swaps the just-emitted card with a word-selected slot anywhere in the rotated deck, keeping only ordinary-reader safety. Branch on the first observation affected by the new swap to avoid enumerating unused partners. Estimated 60–90 minutes with a decision cap.

WORK_SUMMARY id=W708 verdict=NOTHING readable=no gate=none eye_data=yes minutes=55
