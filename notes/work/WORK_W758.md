# W758 — Restore the full pack after each successful draw (Claude Opus agent, claude-opus-5-5, 17:00–17:28 UTC)

## Result
Tested: each letter request deals without replacement from a fresh copy of the dealt deck (swap-pop, rounding
or floor index) until it reaches a card of that letter's pool other than the previous glyph. Only the
generator state carries on to the next request. The test covers every way of splitting the 83 cards into 27,
30 or 37 pools, at all three matched generator stops, both index formulas, both framings (c1, c3) and every
common delay of 0–65,535 calls: 786,432 settings.
Every setting fails at every alphabet size. The cards skipped before each hit form cliques of 80–83 cards that
would all need different pools. Even with overlapping pools, at least 52 letters are needed. At delay 0 the
nine panels together become impossible after 17–29 glyphs each.
Planted English and Finnish texts encoded under the same rule pass at their true setting (24/24). A second,
independent implementation and a pure-Python replay agree on every graph and certificate.
This closes only that menu: start states outside the 65,536-call window, other list orders or draw formulas,
pools that change during a message, and other generators stay open. It produces no text.
Side diagnostic (synthetic, after the result): this rule resyncs slowly after a one-letter change. The
median fork lasts 15 glyphs and about 1 in 10 return within 4, while the eyes' forks last 4, 4, 4 and 1 glyphs.

## Test as fixed before running
Fixed 2026-12-14 17:04 UTC, before any Eye decision was computed (the Eye scan started 17:08:47 UTC; controls
ran first). The text below is unchanged except for this timestamp line and the bracketed correction. Decision test only: no fitted key,
no statistical claim, no text inference, no gate.

**Encoder under test (the W758 rule).** One Park–Miller generator s ← 16807·s mod p, p = 2^31−1. Every letter
request starts from a fresh copy of the matched deck B (83 cards, list order as dealt). Draw without
replacement by swap-pop: with m cards left, advance s, take index j = R(m) = floor(((m−1)s + floor(p/2))/p)
(law R) or j = F(m) = floor(m·s/p) (law F), fixed throughout; the drawn card is cards[j], then
cards[j] ← cards[m−1], m ← m−1. A draw at size one is made and consumes a call. The request accepts the first
drawn card that belongs to the requested letter's pool and is not the previous glyph (the bar). The
temporary list is then thrown away; only the generator state right after the accepted draw carries to the
next request. Pools are any partition of the 83 cards into A = 27, 30 or 37 nonempty pools (scattered, any
sizes; letters may be unused by the text).

**Why a graph decides it exactly.** The observed glyph x is in its own pool and differs from the bar (the eyes
have no adjacent doubles, checked), so x must be the first pool member drawn other than the bar. Each card
appears once per request, so the hit position, the skipped cards and the next state are all forced by the
incoming state and x alone. Every skipped card other than the bar must lie outside x's pool: an edge x–y.
Conversely any proper colouring of the union graph with ≤ A colours (split classes to reach exactly A, the
unused cards included as vertices) gives pools under which the forced hits are exactly the observed glyphs.
So: setting feasible for A ⇔ union conflict graph over all nine panels is A-colourable. A clique of A+1
proves infeasibility for every partition and every letter sequence; a clique of 38 rejects all three widths.
**Overlapping pools (relaxation, reported separately).** Let each letter's pool be any nonempty set, with
cards allowed in several pools. Event (x,S) and event (y,T), S, T the unbarred skip sets, cannot use one
pool when y ∈ S or x ∈ T. A clique of 38 pairwise incompatible events proves that more than 37 letters are
needed even with overlaps. A failed clique search there is inconclusive (not a survivor).

**Menu (fixed).** Inputs `data/derived/messages.json` in natural order E1 W1 E2 W2 E3 W3 E4 W4 E5,
reconstructed independently from the base-5 digits in `data/derived/trigrams.csv`. Replay the W671 deal from
identity at state 234899046 (rounding draw j = R(i+1), i = 82..1) and check slots 74..82 = c0 of the nine panels,
c1,c2 = 66,5 in all, E1/W1/E2 sharing exactly 24 body glyphs and E4/W4/E5 exactly 20. [Correction before any
Eye decision: these are c1..c24 and c1..c20 including 66,5, as W682/W727 check; my first check used c3.. and
failed on the data load.] Three matched deck and
continuation pairs: B = D9 (after nine shuffle draws) at s = 1465118639; B = D (after 82) at s = 278659395;
B = D at s = 1914101305 (after one further R(1)). Common delay d = 0..65535 raw generator calls discarded
before the first request, the same for all nine panels, which each reset to that state; delay 0 reported
separately. Two laws (R, F). Two frames: payload from c1 with no bar on the first request (c0 external), or
from c3 with bar 5 (c1, c2 kept as earlier fields). Menu = 3 stops × 2 laws × 2 frames × 65,536 delays =
786,432 settings; × 3 widths = 2,359,296 disjoint-pool decisions, plus 786,432 overlap decisions.
Known alias: stop 83 with delay d equals stop 82 with delay d+1 (same B, one call later) for both laws and
frames, 262,140 alias settings; 524,292 distinct settings.

**Decision rule and caps.** For every setting build the union graph over all 1,027 (c1) or 1,009 (c3) payload
events. Greedy clique (delete the vertex missing most edges until complete). Clique ≥ 38: reject at 27, 30,
37. Else clique ≥ A+1 rejects A; otherwise exact DSATUR colouring with at most 2,000,000 branches per graph
and 25 CPU minutes per traversal; a cap or a timed-out traversal is UNKNOWN. A setting counts as excluded
only when an independent second implementation rebuilds its graph and confirms every edge of the
certificate clique. A survivor (A-colourable) would be reported with what it forces (the forced inequalities,
the number of pool classes it needs) and nothing would be decoded beyond what is forced; with arbitrary
pool names no letter is forced, so no text would be produced.

**Controls (run before the Eye decisions, same code).**
1. Tiny exhaustive: decks of 4–6 cards with the real generator and both laws, every partition into k pools,
   random request sequences including barred same-pool retries, singleton pools and last-card hits; the
   graph decision must equal brute-force forward simulation over all partitions.
2. Planted positives: English (EN27, space last) and Finnish (FI30) Kalevala text (NFC uppercase, runs outside
   the alphabet → one space, trimmed), random scattered partitions (Python Random(758)), nine panels with
   shared openings that then fork (different consumption after the fork), encoded by an independent forward
   encoder at random menu settings; the pipeline must find the planted setting colourable at its A and at 37
   and both implementations must agree. Overlapping-pool plants: the event clique must stay ≤ A.
3. Negatives: the same planted packets decided at the wrong delay/stop/law (expected rejection), reported as
   counts only.
4. Independent replay: a second C++ implementation (slot tracking, double-precision rounding draw, separate
   graph builder) recomputes every setting's graph and checks every certificate; a pure-Python reference
   rebuilds full graphs for all 12 delay-0 cells and 240 random settings and must match bit for bit.

**What would count.** Any verified survivor in the disjoint menu = SIGNAL-candidate for follow-up (not a
decode). All settings excluded = NOTHING for this rule over this menu only. Starting states outside the
65,536-call window, other draw formulas, pools that change during a message and other deck orders stay open.

## What was run
Windows 11, Python 3.12.10 (standard library only), LLVM clang++ C++17 -O3, at most two processes at once.
Data, W671 deck receipt and the two Kalevala books exported from origin/main at 17:03 UTC. From the repository root:

```sh
python -B scripts/work/W758/w758lib.py            # data, json=csv, no doubles, deal replay, c0, stops
clang++ -O3 -std=c++17 -march=native scripts/work/W758/scan.cpp  -o generated/work_W758/scan
clang++ -O3 -std=c++17 -march=native scripts/work/W758/check.cpp -o generated/work_W758/check
python -B scripts/work/W758/controls.py            # tiny exhaustive, plants, wrong-setting negatives
python -B scripts/work/W758/eye.py                 # 786,432 settings, both implementations, Python audit
python -B scripts/work/W758/prefix.py              # added after the main result: first impossible prefix
python -B scripts/work/W758/resync.py              # added after the main result: synthetic resync diagnostic
```

* `scan.cpp` (implementation 1) merges the nine panels into a prefix trie (identical openings share one
  forced path), simulates each request from a fresh B, ORs the unbarred skips into row x, symmetrises,
  takes the greedy clique and, only where the clique is ≤ A, runs exact DSATUR. For the overlap relaxation it
  keeps, per emitted label, the event with the largest unbarred skip set (ties: earliest panel, then
  position) and takes a greedy clique of pairwise-incompatible events. It prints every certificate and a
  64-bit fingerprint of the full graph and of the selected events.
* `check.cpp` (implementation 2) uses the Schrage form of the generator, a double-precision rounding/floor
  index (no ties possible: p is an odd prime, so (m−1)s/p is never a half-integer), physical slot tracking,
  no trie (every panel replayed from its reset) and a boolean matrix. It recomputes both fingerprints and
  checks every pair in every clique certificate and every pair of every event certificate against its own
  events.
* `w758lib.py` holds the pure-Python list encoder/graph builder used for the audit, the forward encoder used
  for the plants and brute force, and the data/deal checks. Stop numbers are shuffle draws.

## Results
**Inputs.** messages.json equals the digit reconstruction (1,036 glyphs, no adjacent doubles). The deal puts
50 80 36 76 63 34 27 77 33 in slots 74..82 and matches W671's receipt (all 82 raw draws). The three stop
states and c1,c2 = 66,5, with shared c1..c24 / c1..c20, check out. Payloads: 1,027 (c1), 1,009 (c3).

**Controls** (results/work/W758/controls.json, 7 s). Tiny: 146 cases (120 feasible, 26 infeasible by brute
force over all partitions), 146/146 graph decisions agree; 261 barred same-pool retries and 183 last-card
hits occur. Overlap soundness: 58 tiny cases brute-forced over all k-tuples of subsets; 8 had event
certificates above k and all 8 were truly infeasible. Plants: 24/24 nine-panel EN/FI packets are
colourable at their own A and at 37 at the true setting, with greedy clique ≤ A and event clique ≤ A; both
implementations agree on all 96 graphs. Wrong settings: 71/72 rejected at 37. The one exception is a
delay+1 start whose path merged with the true path after 3 requests (see coalescence below). Overlapping
pool plants: 12/12 keep the event clique ≤ A.

**Eye decisions** (results/work/W758/eye.json). Every row rejects **65,535 of 65,535** positive delays and
delay 0 at 27, 30 and 37, all by clique certificates (no DSATUR branch needed, none capped). Columns: clique
at delay 0; smallest clique over positive delays; smallest event clique (overlap relaxation) at delay 0 and
over positive delays; distinct graphs among the 65,536 delays.

| Frame | Stop | Law | Clique d=0 | Min clique d>0 | Events d=0 | Min events d>0 | Distinct graphs |
|---|---:|:---:|---:|---:|---:|---:|---:|
| c1 | 9 | R | 83 | 81 | 67 | 55 | 308 |
| c1 | 9 | F | 83 | 81 | 68 | 54 | 343 |
| c1 | 82 | R | 83 | 80 | 64 | 52 | 432 |
| c1 | 82 | F | 83 | 81 | 64 | 54 | 454 |
| c1 | 83 | R | 83 | 80 | 65 | 52 | 432 |
| c1 | 83 | F | 83 | 81 | 68 | 54 | 454 |
| c3 | 9 | R | 83 | 80 | 66 | 53 | 643 |
| c3 | 9 | F | 83 | 80 | 71 | 54 | 689 |
| c3 | 82 | R | 82 | 80 | 69 | 52 | 581 |
| c3 | 82 | F | 83 | 80 | 67 | 53 | 590 |
| c3 | 83 | R | 83 | 80 | 66 | 52 | 581 |
| c3 | 83 | F | 83 | 80 | 67 | 53 | 590 |

So disjoint pools need at least 80 letters and overlapping pools at least 52 in every one of the 786,432
settings. Implementation 2 confirms 786,432/786,432 graph fingerprints, selected-event fingerprints, clique
certificates and event certificates. The pure-Python audit matches 252/252 settings (all 12 delay-0 cells
plus 240 random ones). The alias identity holds on 262,140/262,140 pairs. Wall time in the final rerun: 113.5 s per frame
for implementation 1 and 264 s per frame for implementation 2 (two processes at a time), 392 s in all. A
first run gave identical results.

**Coalescence.** Only 308–689 distinct graphs occur per cell. Restoring the pack makes each request's outcome
a function of the incoming state, so start states a few calls apart land on the same state within a few
requests and share everything after that (the Kruskal-count effect). The window therefore holds about
300–700 materially different trajectories per cell, not 65,536 independent ones. All of them fail.

**First impossible prefix at delay 0** (results/work/W758/prefix.json, exact decisions by binary search,
148 graphs, at most 246 DSATUR branches). This gives the smallest common number of payload glyphs per panel
at which the nine prefixes admit no colouring, for 27 / 30 / 37 pools. The next shorter prefix is colourable
in every case.

| Frame | 9R | 9F | 82R | 82F | 83R | 83F |
|---|---|---|---|---|---|---|
| c1 | 22/25/29 | 20/21/25 | 22/24/27 | 22/24/27 | 22/24/27 | 22/23/26 |
| c3 | 19/21/25 | 19/21/25 | 20/22/24 | 17/19/24 | 20/21/25 | 19/21/24 |

**Synthetic resync diagnostic** (results/work/W758/resync.json, added after the main result, no Eye data). The
same rule encodes a 90-letter Kalevala excerpt and a copy with an aligned one- or four-letter substitution at
position 10, from the same random menu state, using random scattered pools. The table gives the share of
400 trials per row in which the outputs differ for at most 4 glyphs and then agree exactly to the end, the
median fork length among forks that return, and how many trials do not return within the remaining 80
letters.

| Edit | ≤ 4 glyphs | ≤ edit length | Median fork (returned) | No return in 80 |
|---|---:|---:|---:|---:|
| EN one letter | 8.8% | 2.8% | 15 | 257/400 |
| FI one letter | 10.0% | 4.3% | 15 | 236/400 |
| EN four letters | 3.0% | 3.0% | 22 | 282/400 |
| FI four letters | 2.5% | 2.5% | 27.5 | 276/400 |

The eyes' four forks last 4, 4, 4 and 1 glyphs before exact return (W744). If those were independent
one-letter edits under this rule, all four would be that short about 0.1³ × 0.04 ≈ 1 time in 25,000. This is
a post-hoc diagnostic, conditional on Kalevala text, random pools and the matched stops, not a test.

## Limits
Decision test on exposed data, no statistics, nothing fitted and nothing selected; no literal output to read.
It covers only a common reset at the three matched stops plus 0–65,535 discarded calls. Arbitrary warm-up
(any of the p−1 states) is not covered, and coalescence means the window holds only a few hundred distinct
paths per cell. B is the dealt list order (D9 or D). Requests drawing from identity order, from sorted pools,
or from a list kept in some other order are not covered, and neither are other index formulas or generators.
Pools are fixed for the whole text and shared by all panels. Pools that change during a message, separate
tables per panel, interleaved panels, c0 inside the payload and frames other than c1/c3 are untested. The
overlap clique (≥ 52) is a lower bound found greedily and is enough for the exclusion. The prefix table's
search-based negatives ('n', no clique) come from one DSATUR implementation that matched brute force on the
tiny controls; they were not replayed separately, and they are diagnostics only (every main exclusion is a
replayed clique). The resync numbers are synthetic and post hoc.

## Next
1. Pre-register a fork-length test for the whole "first hit on a shared generator" class (W727's continuing
   tape, this restored pack, any deck or seed). Compare the eyes' four aligned forks (4, 4, 4, 1 glyphs, then
   exact return) with planted fork-length distributions under matched one- and four-letter edits and a
   menu-corrected rule. Because it needs no deck or seed, it could close or support the coalescence
   explanation of the returns for the class at once. About 60 minutes.
2. Make this exclusion universal over warm-up: map all p−1 reset states through the shared openings,
   certify 38-cliques on the suffix graph from each image state and reuse certificates where paths merge.
   This is likely 3+ CPU hours in C++ with two processes and may need a smarter certificate. Low priority,
   since the matched-stop result already fails by 80 letters.

WORK_SUMMARY id=W758 verdict=NOTHING readable=no gate=none eye_data=yes minutes=28
