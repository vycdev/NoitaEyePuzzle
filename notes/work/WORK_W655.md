# W655 — Gate an alphabet read through reversible tree switches (Codex worker, GPT-6, 2026-12-14T03:13:04Z–2026-12-14T04:12:03Z UTC)

## Result

W655 passed the synthetic gate. The solver recovered all 4,108 characters from four fresh packets and independently reproduced every wire.
All four common initials were correct. Three selected keys differed from the planted key but made exactly the same switches for every input.
None of the eight matched controls sustained readable language. The controls were relatively easy to distinguish because no key decoded them entirely to letters.
This qualifies the frozen tool for one separately assigned run. It gives no evidence that the Eyes use this model. I did not open the Eye data.

## Test as fixed before running

Synthetic only under Batch 32 G and the current worker direction. Targeted IDEAS and research-map searches for reversible tree, tree switch, branch reversal, adaptive alphabet, binary tree, midpoint split, tree permutation and Hutton found related adaptive permutations (periodic Hutton) but no matching test. Adapt W594 primary protocol, running, draws and replay, using W638's gate harness. W594 swaps addresses and W638 sorts by counts. Here a switch exchanges two entire child blocks without changing either internal order.

* K uses W372 extraction of NFC uppercase letters within each runo of Gutenberg 5186 English and 7000 Finnish. Train separately I–XVI, develop XVII–XX and XXI–XXV per language with salt development. Fresh XXVI–XXXVII and XXXVIII–L per language once. W372 rng_for with W655 namespace and new 256-bit secret salt after freeze. Draw independent uniform a,b in 1..8 per packet. Common h from eligible length-136 starts weighted by frequency. Hold through 256 proposals, sample disjoint windows starting at h by uniform rejection in natural body order, 10,000 attempts per body. First full-support packet. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed per packet, ≤256 proposals per twin. Exhaustion fails without replacement.
* Lengths 98,102,117,101,136,123,118,119,113. No raw zero frame. Require union 0..82, no within-panel doubles. Alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. Initial h in 0..28 emits 66, no update. Start each suffix with [0,82) split at floor midpoints recursively to singleton leaves, left first. At tick t starting at one take zero-based live leaf index z of x. Emit element (z+17t) mod 82 of ascending 0..82 excluding predecessor. Then toggle every ancestor at original depth d from zero satisfying (x+a*d+t) mod (b+1)=0. Internal 66 ordinary. Remove deletion and clock, descend by current child sizes and repeat update. Each step permutes leaves so induction gives a bijection for fixed key. All 29 h give the same wire for fixed suffix. Plaintext is never unique under cipher legality.
* Exhaust 1,856 (a,b,h) even with nonletters. Mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum with log(1e-9) outside alphabet. Maximize over EN26 and FI29, EN first for a language tie. Abstain on distinct-text best ties, lexicographically first key for duplicate best text, no threshold. Limit 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
* Before freeze compare subtree descent to independent materialized lists on all 64×82² ordered two-symbol suffixes including repeats and final orders. Check simultaneous depth hits, uneven splits, long runs, full support walks, malformed frames, tie decisions, both languages, wrong answers and caps. Predict universal pair aliases by b and a mod (b+1), compare exact two-symbol signatures. On development compare all 64 pairs for identical encodings, decodings and complete order histories on each parent and count aliases on twins. Check separately from heads.
* Freeze protocol, inputs, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and training counts per isolated child. Seal outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
* Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact if unique, every difference certified by both legal keys re-encrypting both respective texts exactly on all nine bodies and no readable twin. Pass earns TOOL for one later frozen run only and ends this task. No Eye data. Summary readability concerns an actual Eye reading.

<details>
<summary>Development follow-ups fixed in sequence before their runs</summary>

### Follow-up A — Is separation guaranteed on the development source?

Before any fresh draw, enumerate every within-runo K development start fitting at least 98 cells, using the first as h. For each ordered pair of inequivalent laws, record first wrong letter and first value outside 0..28 through tick 97 or survival. Across all nine fitting lengths bound the rival advantage over the planted language and true h, granting either language and even a separate optimal rival head on each panel. Use costs in millionths of a natural log unit, rounding true up and rival down. First try charging just tetragrams containing nonletters (≥29), granting all others zero cost. Stop once all lengths are covered by a clearance of 0.01 total log units per panel. For unresolved windows compute actual scores with the same conservative rounding. If some panels remain, sum worst-case bounds by band, pair and length. Negative total with ≥0.01 clearance certifies that pair even without enforcing disjointness, common heads or support. Otherwise check feasibility with common head and disjointness, or report unresolved. Reproduce the census with independent tree arithmetic and replay extreme examples. Cap at 1,800 CPU seconds per implementation, incomplete strata UNKNOWN. No selector changes. This cannot certify h.

### Follow-up B — Could matched controls still be all letters?

For each development parent source under each of the 43 predicted law classes with full support, allow each rival class including the generator. Enumerate all distinct directed Euler continuations using the same fixed prefix through index 24 and last cell as G, constrained to decode in FI29. Separately count those in EN26. Require a single decoding pair across panels. Convolve panel wire-distance histograms and count those reaching 199, including identity only in the unconstrained total. Count per generating and decoding class, avoiding multiplicities for identical edges. Report max distance, and whether any change can preserve the entire plaintext suffix after that change by returning to the same switch state. Check with distinct recursion by decoded letter versus next edge, tiny permutation tests and exact packet replays. Cap at 2 million nodes per panel and class pair per traversal, any caps UNKNOWN. On a hit read the farthest qualifying example per source under G (first generating then decoding pair in increasing b,a order then greatest wire). This is an adversarial development control only, no replacement of the eight random twins.

Follow-up A correction before completed census. The preliminary LUT program could stop after tick 97 and charge later penalties to a shorter panel. Discard its score calculation. Require the early certificate by tick 97 for every length. Otherwise score through each actual endpoint. Repeat both implementations with this correction. No fresh tickets drawn.

### Follow-up C — Shortest diagnostic plaintext

Over reset suffixes using EN26 and separately FI29, find the minimum fixed word that separates all inequivalent laws by emitted wire. A known plaintext probe is a diagnostic only. Count all optimal words, retain lexicographically first and degree of separation at smaller lengths. Use exact refinement of the output partition and both tree implementations, verify witnesses against the two Python codecs and full 64-key menu. When one letter remains, equal histories with identical states cannot split. Stop at length 7 or 500 million prefixes per alphabet per implementation, leaving incomplete lengths UNKNOWN. This does not infer a key from the Eyes.

### Follow-up D — Maximum ambiguity with only letters

Test whether the 98% criterion is identifiable from frame and alphabet alone. For every unordered pair of the 43 inequivalent laws, seek a single full-support packet with two EN26 suffix decodes differing at every position after tick one (1,009 differences). Keep the same h=0. Tick one is fixed by reset. Bound distance further if necessary by exhausting shorter common starts. Construct by depth-first search, requiring root agreement while a successor remains, preferring new wire cells then a deterministic seeded permutation. Force complete support by the final panel. Cap at 100,000 attempted prefix extensions per pair, UNKNOWN on exhaustion of budget. Verify both whole re-encryptions with both Python codecs and the exact disagreement count, storing compact reproduction seeds and a witness. This probes alphabet-only uniqueness, without claiming either text is natural. No tuning to G.

### Follow-up E — Shortest probe identifiable without the plaintext

A different known-word encoding need not make a blind rival emit a nonletter. For each of 43 generating laws find its shortest reset EN26 suffix such that every other law decodes a value ≥29 by the end. Count successes and retain a witness. Then seek a single EN26 suffix satisfying that criterion simultaneously under all generators. Search lengths through 8 in increasing order with an exact branch bound (if too few remaining ticks even for one unresolved rival, prune). Cap at 50 million visited prefixes per generating law and 100 million shared, per implementation. If no universal optimum, use at most 10,000 seeded greedy trials of length ≤32 to exhibit an upper bound, favoring eliminations then future root disagreements. Verify all witnesses independently by decoding the actual wire with all 64 pairs. No natural-word assumption or selector change.

E implementation limit also 600 CPU seconds per run. Enumerate shared words through the hardest single-law search (largest attained minimum lower bound, then smallest number of optimal words, then first index), testing other laws on its successful words. If a single-law cap occurs use its last fully excluded length plus one as lower bound, with count unknown. Stop greedy trials at the first witness. UNKNOWN applies to any interrupted strata.

### Follow-up F — The 21 exceptional pairs

D left exactly the pairs among a=b+1. A root mismatch sends the next letter to opposite 41-leaf halves. While both decodes stay in EN26, root orientations must agree before every emission. Here this implies identical updates on a common path by induction through the penultimate tick, hence identical suffixes. Check each of the 120 subsets of size ≥2 of these seven laws for joint full-support feasibility. Before the final tick of each panel, x+t must be divisible by all selected moduli or by none. If their LCM exceeds 159, no update can precede another emission. In that case compute exact reachable wire labels by predecessor sets and independent path masks under the no-update restriction. In all cases seek a full-support witness by 256 seeded proposals per subset, favoring new labels and retaining both allowed update types. Verify every witness under every selected law with both codecs, prove any impossible subset by missing labels, otherwise UNKNOWN. Report maximum simultaneous support among these seven only.

### Follow-up G — Alphabetic matched negative controls

B gives no all-letter wire twin at G distance. On the four development cases only, instead shuffle the source letters from index 24 onward using the same directed Euler sampler with fixed endpoints, prefix and per-panel directed letter counts. Seed W372 rng_for('W655','plain-null',case index from zero). Encrypt under the same generating key. Accept first full-support case changing ≥199 plaintext and ≥199 wire cells in ≤256 attempts. Solve unchanged, replay, and read all four selections by the G standard. Check whether law identification can succeed on an unreadable source even when a wholly alphabetic decode exists. These match plaintext pairs, not wire pairs, and have no fresh gate role.

### Follow-up H — Shared probe via whole-path constraints

The shared part of E is much more expensive than the individual optima. As a distinct independent route, screen all EN26 words of lengths up to 7, and 8 if needed, by the necessary whole-path signatures from F. For each of the seven moduli, the divisibility pattern through the penultimate tick must be distinct, else that pair survives. Reject a partial pattern when too few remaining bits can distinguish all members. For each surviving prefix, intersect possible last letters by testing still-alphabetic directed rivals. Confirm positives with Python and repeat the count with the other tree representation and direct final-letter decodes. Seek the first length admitting a shared word, counting all successes at that length. Allow 600 CPU seconds per implementation, retain UNKNOWN for incomplete levels. Separately run E's seeded greedy construction for an upper bound even if its exhaustive component hits the time limit. No claim beyond EN26 inputs and FI29 rival legality.

### Follow-up I — Independent penalty certificate and minimum nonletters

A uses independent tree routines but shared stopping and scoring code. Cross-check the bound by an independently written loop with no per-start score lookup. From each language band's largest true log cost at any allowed length take the number of penalty terms sufficient for ≥0.01 clearance. Use the same threshold for all starts and all lengths in that band. Count the union of affected tetragram ending positions clipped to [3,97] directly from nonletter locations. Also certify the minimum number of individual nonletters through tick 97 by counting at least 8 or continuing to 97. If the threshold is missed, retain coordinates for all exceptions and verify each by direct rational likelihood products on all fitting lengths with both languages and any rival h. Compare counts to A's denominator, independently check minimum witnesses. Cap at 1,200 CPU seconds and 10,000 exceptions, incomplete levels UNKNOWN. No new recovery runs.

</details>

### Frozen handoff

The sole selector is scripts/work/W655/running.py. Its JSON stdin contains only wire and training counts from draws.sources(). replay655.py independently checks every candidate score and the winning wire. Both use W372 K. See gate.py for orchestration, certificate.py for the additional heap-path sort and exact rational product comparison. Development follow-ups A–I supply no filters, tuning, keys, or gate credit. For a separately authorized later run create generated/work_W655 if absent, verify every freeze.json pin, construct the G frame once, call gate.ticket once, seal the output, check audit.verify and read the complete selection. Never use development shortcuts to change a selection.

## What was run

Python 3.9.6 on PATH as python3, Apple clang++ 21, C++17 -O3, no installations. Source files below are relative to scripts/work/W655, receipts to results/work/W655. For development from a clean output area at repo root, set `s=scripts/work/W655` and create the result directory and generated/work_W655. Do not overwrite any existing receipts. The following commands reproduce the development work. Jobs ran at most two at a time.

```sh
python3 -B "$s/develop.py"
python3 -B "$s/gate.py" rehearse
python3 -B "$s/prepare.py"
sh "$s/build.sh" direct
sh "$s/build.sh" corrected
python3 -B "$s/summarize.py"
sh "$s/extras.sh"
python3 -B "$s/zero.py"
python3 -B "$s/plain_null.py"
sh "$s/shared.sh"
python3 -B "$s/verify_shared.py"
sh "$s/penalty.sh"
```

The two build modes use direct midpoint switches and lookup tables of the top seven switches and eight lower groups. The discarded preliminary program was the lookup build with no tick-97 guard on early stopping. Its 435.5 CPU seconds earn no credit. For its discarded file `first`, remove only the `t<=97 &&` guard on the penalty comparison in a temporary copy. Bulk hashes and sizes from manifest.py are in bulk.json. CPU logs and interrupted search sizes are machine dependent. Temporary data and compiler products are expendable. The task directory under generated is not gitignored here, so only compact receipts are retained.

Gate order was gate.py freeze, fresh once, inspect in another terminal, enter flags on the waiting evaluator, then verify using the revealed salt. Only verify is needed for replay of existing receipts. The evaluator's private answer objects stayed in memory. Solver children started via Python -I -B in generated/work_W655 and received only the anonymous input through stdin. This is process and data separation, without adversarial OS isolation. No raw Eye frame or historical answers were used.

## Results

### Fresh gate

The protocol froze at 03:56:43 UTC. The evaluator started at 04:01:58 UTC, committed the answers and shuffled wires at 04:01:59 UTC and sealed all selections at 04:02:19 UTC. I read all 108 selected panels in full before reveal. The recorded flags in ticket order were `YYNNYNNNNNNY`. The English texts sustain descriptions of the monster and of the northern hostess. The Finnish texts continue through Kaukomieli preparing for battle and Ilmarinen rowing. On the other eight tickets the recognizable starts give way to punctuation, isolated letters and fragments. Full selections are in sealed.json. The flags in reading.json were written before reveal.json in the same evaluator process.

|Ticket|Source runos|Planted a,b,h|Chosen a,b,h|Tied keys, same text|Correct|Twin tickets in draw order|Wire changes|
|---:|---|---|---|---:|---:|---|---|
|1|EN 26–37|8,2,A|2,2,A|3|1027|7,3|724,754|
|12|EN 38–50|4,7,E|4,7,E|1|1027|6,4|724,743|
|2|FI 26–37|6,3,I|2,3,I|2|1027|10,9|744,734|
|5|FI 38–50|3,1,S|1,1,S|4|1027|8,11|745,764|

All plants and twins qualified on their first proposals. Exhaustion covered 22,272 key evaluations and 44,544 language scores across 12 tickets, 0.989–1.020 CPU seconds per ticket (12.009 total), no gate caps or abstentions. Independent replay checked all 108 selected bodies and 36 planted bodies. All 4,072 suffix characters and 36 heads match, leaving zero residuals. Every winning key list agrees with exact integer likelihood products using a third implementation that sorts binary heap paths. Each ticket has 1,247 distinct legal texts. The plants each have one all-letter suffix under FI29 and hence 29 possible heads. The minimum number of nonletters over all keys ranged from 472 to 529 across the twins.

The reproducibility chain is protocol.md, freeze.json, start.json, commitment.json, sealed.json, seal.json, reading.json, reveal.json, grade.json. The exact frozen menu, limits and pinned paths are in freeze.json with SHA-256 `5cd66c86754632c8b612f8bee742ab4a3ca5e3c993e96d908d9194c93f321f62`. The verifier reconstructs the shuffled packet from the salt, checks both commitments, replays the full score menu and compares the grade without drawing again. Verification reproduced the grade in 283.98 seconds wall time. All 17 frozen file pins checked. The 21 result files total 185,156 bytes and the largest is 54,001 bytes.

### Audit and development

The root splits 41/41. There are 46 leaves at depth six and 36 at seven. Midpoint identities are unique since each internal node separates a distinct adjacent pair of original leaves. In a reversed node the first block has the right child's actual size, including at odd splits. The independent list method finds each block by membership and swaps deepest first. Complete post-step orders and both inverses agreed on 430,336 two-symbol cases. The second update toggled 0,1,2,3,4,6,7 levels respectively in 117834,160310,82246,36654,8036,14350,10906 cases. No second update toggled exactly five levels. Also checked all 5,248 repeated-letter runs of 135 ticks, repeated full alphabets, and 65,728 cells of supplied-key full-support walks. Head, length, range, double and support faults were rejected. A flat score gave 1,247 distinct best texts and abstention. A duplicate best text with four keys selected the first, EN on a tie. Rehearsal rejected changed digest, missing ticket, altered key, cap and a positive twin flag. Development used 572.87 CPU seconds.

For fixed b, reducing a modulo b+1 preserves every switch by induction. Complete two-letter rank signatures distinguish every remaining pair. The 43 classes have sizes 1,2,3,4 with frequencies 28,11,2,2. Histories and outputs on all development parents (both directions) and twins (decode) gave exactly that partition. Each distinct decode has 29 possible heads. These contribute 1,247 distinct legal texts per development wire. All four parent selections re-encrypt, scoring 1018,1027,1027,1018 in EN then FI band order. Heads T→L and L→I account for all errors. The first pair (8,5) canonicalized to (2,5). See development.json, checks.json and rehearsal.json.

### Follow-ups A and I

All 1,806 ordered distinct law comparisons on 249,398 starts agree byte for byte between both A censuses (474.38 and 1069.48 CPU seconds, 7,969,442,312 rival ticks each). Each of 450,412,788 comparisons produced a nonletter by tick 83. The latest first error and latest first nonletter coincide at the following examples for (4,3) against (8,7). Positions include h at zero-based runo start. They were independently replayed.

|Band|Starts|Latest tick|Runo, start|Starts × pairs needing full scores|
|---|---:|---:|---|---:|
|EN 17–20|63,874|80|19, 1246|1|
|EN 21–25|76,765|83|23, 13662|0|
|FI 17–20|48,567|81|17, 7146|5|
|FI 21–25|60,192|79|25, 1159|2|

At each length, a completed tetragram containing a value ≥29 costs at least 20.723265 natural log units in both languages. Once these charges alone exceed the entire longest true cost by 0.01 by tick 97, every fitting length passes since true costs are nonnegative. Eight exceptions required 72 length-specific checks. All 4,049,001,432 length comparisons (2,241,972 windows) favor the correct law by at least 0.01 total per panel. Summing the bounds proves law separation on these bands even letting rivals choose h and language per panel. This gives no guarantee for the head, other books or fresh bands. See windows.json.

I used 17 affected terms in either English band and 18 in either Finnish band, derived from band-wide true cost bounds of 338.211, 344.313, 360.219 and 370.683. This different implementation counted affected intervals from the nonletters and left 22 exceptions out of the same 450,412,788. On each, exact products for all fitting lengths beat both languages at every rival head by a factor above 1.011. The smallest measured log advantage among these exceptions was 105.24. At least three individual nonletters occurred through tick 97 in every comparison, attained at EN 18 start 10668 and FI 17 start 5720. See penalty.json (368.93 CPU seconds for the scan).

### Follow-ups B and G

The two Euler traversals agreed on 172 tiny cases with 1,205 trails and on the four development sources under all 43 generating laws (all full support), 7,396 generating/decoding combinations. Each traversal visited 1,019,701 nodes over full panels, maximum 124,697 in one panel, zero caps. Only the generating law survived. Counts include identities and count each generating law separately. Rejoin means the changed wire has regained the same predecessor and full switch state with an unchanged remainder.

|Source|FI29 packets|Max wire distance|EN26 packets|Max EN distance|Longest verified rejoined suffix|
|---|---:|---:|---:|---:|---:|
|EN 17–20|168|24|168|24|68|
|EN 21–25|132|23|98|14|60|
|FI 17–20|108|20|0|—|84|
|FI 21–25|58|14|0|—|95|

No fully alphabetic candidate reached 199. This limits how difficult the random wire twins can be on these development examples. A few nonletters alone would not rule out readable prose. For the second control, all four plaintext shuffles qualified on proposal one. They changed 721,734,727,708 letters and 786,782,785,791 wire cells respectively. The selector recovered the correct rule and the shuffled suffixes every time. I read all 36 panels. Recognizable openings such as “rich his mines of shining” and isolated words gave way to broken continuations in both languages, zero readable controls. See trails.json (101.25 CPU seconds) and plain_null.json.

### Follow-ups C, E and H

For a known plaintext probe, the maximum different codes from one through five letters are 1,16,37,42,43 in either alphabet. BGSIS is the first of 17,220 EN26 and 21,661 FI29 shortest words. For a blind EN26 probe against FI29 rivals, five laws individually need two letters, 32 need three and six need four. E's shared searches timed out during lengths seven and six respectively (600.14 and 604.02 CPU seconds including polling overshoot). Those incomplete levels are UNKNOWN in E and did not cap any gate ticket.

H resolved the shared minimum independently. Two whole-path laws with identical divisibility bits through the penultimate tick have identical emission sequences. With r further updates a tied group can split into at most 2^r patterns. Among six-letter prefixes, 29,987,097 survived this necessary bound. Intersecting legal last-letter choices against every still-live rival left exactly **25 seven-letter words**, none shorter. HTPDTON was first. Lookup masks for the FI29 boundary and direct inverse descent agree (112.45 and 539.24 CPU seconds). A greedy first trial gave XJTYQVJVTRC. For each of these examples, all 43 generating laws and 64 decoding pairs passed independent wire checks. This is a chosen-input diagnostic only. See checks.json, blind.json and shared.json.

### Follow-ups D and F

With h fixed, every decoder agrees on the first suffix letter. For 882/903 unordered pairs a full-support wire admits two EN26 decodes differing on all 1,009 remaining positions. Both complete texts re-encrypt in both implementations. There were 904,835 attempted extensions and no caps. Each pair uses the low 64 bits of SHA256 of W655|ambiguity|i-j, zero-based representatives sorted by b then a. The same seed convention with greedy|0 supplied H. These are constructed letter strings, without a natural-language condition.

For the other 21 pairs, a=b+1 in both laws. The root halves are disjoint and every letter is in the left half. Equal emitted ranks therefore force equal root orientation. Starting from the same tree, at a common decoded letter the two paths must either both flip entirely or both stay fixed to allow another letter. Thus they agree through the last emission, although the final update can differ. Every one of the 120 subsets of size ≥2 has a full-support witness within five proposals. Even all seven laws share one, with rank zero at the last tick of panel two. No earlier switch can occur jointly there because lcm(2,…,8)=840. See ambiguity.json and zero.json.

## Limits

Only these two K translations, natural-window sampling law, frame and small switch menu were gated. A mismatched source or changed reset could defeat the selector. The wire contains no head information. A correct head is a language-model decision and the 4/4 fresh result does not guarantee future head accuracy. The counterexamples show why alphabet alone cannot generally identify the law. Recovering a law on the shuffled-letter controls also shows why the top score alone cannot establish readability. E's incomplete shared searches remain uncredited. The corrected A and independent I computations supersede the discarded preliminary calculation.

## Next

One separately assigned frozen Eye run with the pinned selector, independent framing, full reading and replay. Allow 10–15 minutes, including the 180 CPU second ticket cap. No run here.

WORK_SUMMARY id=W655 verdict=TOOL readable=no gate=passed eye_data=no minutes=59
