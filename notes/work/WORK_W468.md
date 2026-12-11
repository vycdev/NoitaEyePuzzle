# W468 — Use the two diamond inscriptions as literal fractionation keys (Codex worker, GPT-6, 2026-12-11 23:01:52–23:31:48 UTC)

## Result

Neither diamond inscription works as the specified fractionation key. All nine panels fail in the first block under every literal setting and ablation.  
One or two positions force a leading base-five digit of 4, so the inverse needs a symbol numbered at least 100 on a chart ending at 82.  
Even the closest literal setting would need 167 of 1,018 packed payload glyphs changed just to admit every rank.  
There was no complete Eye or null text to read. Other uses of the inscriptions and other fractionation systems remain open.

## Test as fixed before running

2026-12-11T23:02:48Z

Use the nine panels in E1,W1,E2,W2,E3,W3,E4,W4,E5 order from data/derived/trigrams.csv, independently reconstructed from rows in data/derived/messages.json. Preserve raw cell 0 and body cell 0 (66) unchanged. Start at raw index 2, using ranks 0–82 for [W004](WORK_W004.md)’s A–Z, ÅÄÖ, space and unused printable ASCII in increasing order. No padding or boundary crossing. Split by key length within each payload or within each original row pair after frame removal.

Keys K = KNOWLEDGETHROUGHPAIN and W = WISDOMTHROUGHSACRIFICE, exactly one per setting ([F2265-37](../gather/GATHER_2265.md)). For each block, stably sort the occupied columns by corresponding key letter, concatenate the base-five lanes in order 012 or 210 (0 high), regroup into triples high first, add the original key letter at packed output index j (zero based within this block, A=0) mod 125. Reverse literally. Decline any body containing an inverse above 82. Cross both keys, scopes and orders with both switches (sort on/off, translate on/off), 8 primary plus 24 ablations including the double ablation. Keep duplicate outcomes. No fitted keys.

As in [W450](WORK_W450.md) protect body [0,24) and raw frame. Python Random(20261203468) supplies successive 64-bit packet seeds, 39 histogram then 39 Euler. Shuffle each remaining suffix uniformly rejecting adjacent repeats including the seam, limit 10,000 attempts per panel. Euler uses W060 euler_draw from last protected label through endpoint per panel. Check openings, lengths, histograms, no doubles, directed Euler edges and endpoints. Run the entire menu on each packet. Check a second index permutation at every occupied width through full width with all 125 intermediate values in every position and supplied-key EN/FI exact round trips including tails. Independently decode and replay all outputs, retaining out-of-chart values for mechanical checks only.

Read all complete Eye bodies and top two complete null bodies per setting per family by number of alphabetic characters (Python isalpha, ties packet then panel), also top two whole packets if complete. Require two complete coherent English or Finnish bodies and coherent continuation in a third under a single setting, exact independent replay, and no readable selected null. Distinguish ablation hits. No rank or partial word can pass. No p-values. Stop widening on credible prose.

Earlier tests found by targeted searches in notes/IDEAS.md and data/research-map.json include QTRIFID125 and famdiv3-trifid-all-1150 (27-source support, unkeyed numeric regrouping). W450 uses local shears. No exact duplicate found. I2259-19 concerns visible overlays and supplies no direct evidence of this transform. The current work order authorizes this Tier 1 trial after the gathering brief.

The original test ends here. The following extensions were fixed individually at the recorded times, before running each.

### Follow-up 1 — Can a different reading of the key rescue the route?
2026-12-11T23:05:15Z

Fixed after the zero-completion result. Two necessary conditions, independent of sorting. First, for the literal output clock, the sorted-letter output clock, their sign reversals and zero, allow all six lane orders, all six common packed-digit orders and any common permutation of columns within each block. Test whether any two panels can even use a common arbitrary source chart of at most 83 distinct triples. Report minimum union support over pairs and over all nine, including a separate full-block-only pass omitting blocks touching the protected prefix. Since digit permutations are bijective, the source lane order only changes names for this count. Recheck with independent element addressing. Tiny positive controls use an arbitrary 83-site embedding.

Second, for W004 ranks, a high base-five digit 4 is impossible. For each of three lane locations and each width/scope examine full blocks only. If every possible offset at some packed output clock forces at least one 4 in that lane, no additive translation schedule repeated across those full blocks can rescue it. Permit any digit permutation at each packed clock fixed across blocks, and even independent unscramblings within lanes. Test offsets 0–25, then all 125. Report number of panel subsets by size certified impossible and minimum forced 4 count over all nine (sum of per-clock lower bounds). Repeat omitting blocks touching the opening. This checks universal necessary conditions only, without selecting or outputting any key or candidate plaintext. Recompute bounds independently by residue masks. Check for false exclusion on known texts with legal encryption. A surviving relaxation remains UNKNOWN. Neither check changes the literal lead rule.

### Follow-up 2 — Resolve the two-panel gaps
2026-12-11T23:06:28Z

Follow-up 1 leaves some pairs open. For the common arbitrary source chart, check all 84 three-panel unions under the same 30 clock/order combinations per layout, all blocks and separately intact late full blocks. For the W004 fixed chart, test each still-possible panel pair from the all-full-block offset bound (125 shifts). Use the necessary implication high=3 ⇒ middle≤1 on aligned columns, with each of the two remaining lane choices. Delete any local clock option that lacks a compatible option at a linked clock, including self links, until contradiction or stability. Allow an arbitrary independent fixed packed-digit order per clock as before. No key reconstruction, assignments or language fits. Independently recheck contradictions by propagating sets of possible individual digits instead of whole clock-pair constraints if sufficient, otherwise by checking a removal trace. Also test the weaker independent-lane unscrambling case by comparing the number of forced 3s with the maximum number of 0/1 middle digits per block. A contradiction eliminates that case only. Check both procedures on valid supplied-key blocks. This leaves the literal reading rule unchanged.

### Follow-up 3 — How many observed glyphs would have to be wrong?
2026-12-11T23:08:01Z

For the frozen literal settings and ablations only, measure minimum packed-glyph substitutions to admit all ranks, preserving both frames, length, block geometry, labels 0–82 and (separately) no adjacent repeat within each canonical body. This is a corruption bound, no editing of inputs or reading repaired text. For the relaxed problem allow doubles. Replacing a glyph by its own clock shift zeros its three exposed digits, decreasing every affected rank as far as possible. Thus each forbidden partial triple (`4**`, `32*`–`34*`, 313–314) needs at least one of its contributing clocks changed. Compute minimum hitting sets per block and independently check lower bounds via disjoint constraints or exhaustive smaller covers. Construct witnesses under the stricter no-double condition at the lower bound. If necessary search increasing cost up to two extra changes per panel with a 200,000-node cap per panel, unresolved stays UNKNOWN. Replay witnesses with independent index permutation. Check small blocks against brute-force legal ciphertexts and check supplied-key valid cases. Report minima per panel, pair and packet. No new reading rule.

### Follow-up 4 — Key phase, boundary and direction ambiguity
2026-12-11T23:10:00Z

A literal full key may run across row ends, start late or face the other direction. Keep frame, widths and W004. For each panel and scope, permit a common initial segment length 1 through width (width means conventional), then normal blocks, clipping to the available span at either end. Repeat this rule per span. Use the key or its full sorted spelling, both directions, every cyclic phase and both signs, plus zero. Clocks start anew at each block, span or payload. Permit all six packed digit orders and all six lane orders, common throughout. Any common ordering of columns is immaterial for legality. Determine whether even one whole panel has no invalid ranks. Count all settings including aliases. If a body survives, check shared pairs before any reading claim. Independently validate rejection certificates by computing forbidden lanes directly from residues. Positive controls must survive for every component choice on supplied-key examples. No fitting or scoring. Also close the narrower common-packed-order case for the residual Follow-up 2 pairs by testing the high-lane necessary condition with one shared packed order across clocks (six choices). These are feasibility checks only.

### Follow-up 5 — Full rank constraints and independent replay
2026-12-11T23:11:01Z

The phase screen reports zero legal panels. Replay that conclusion without bitsets or shared layout code using deterministic scalar evaluation of the same menu, stopping each setting on its first failed column. Confirm counts, optionally record number rejected within the first segment. For the surviving high-lane pairs with common packed order in Follow-up 4, test each order using generalized arc consistency on exact three-digit constraints (same clock offset across complete blocks only). At each column require a common tuple of local offsets to give ranks ≤82 on every full block. Remove values without a supporting tuple and iterate. No branching, selected schedule, fitted decryption or use of tails. Verify contradictions independently by replaying deletions, check planted cases and exhaust tiny instances. A fixed point without contradiction is UNKNOWN, even when both panels pass. No change to lead rule.

### Follow-up 6 — Phase controls and the 83-site counter-hypothesis
2026-12-11T23:12:45Z

Apply the phase menu to all original controls, with the original inspection rule for any legal bodies (use stable inscription sort restricted to occupied columns). Recheck control fingerprints. Count how many panel-setting failures are forced by the protected opening alone, using only fully protected segments for this bound. This diagnoses dependence of the null screen. Separately test a necessary condition on the Eyes only, with no text interpretation or null inference. Can any of the phase menu's orderings give even three panels on any common fixed 83-site chart? For each layout and clock, count union support over all triples. Omit lane renaming and column sorting which preserve support. Check set sizes with a separate encoding and use two supplied-key arbitrary-chart packets as positive controls. No fitted chart or reading. No change in grade.

### Follow-up 7 — Short-block consistency of the surviving pairs
2026-12-11T23:14:12Z

All eight common-order gaps after Follow-up 5 involve row pairs. Include every short block under the actual left-aligned repeated offset convention (same offset at clock j as on a full block), and separately the right-aligned alternative. For the four residual (layout, panel pair, high lane) cases check the high-lane cut again, allowing a different fixed digit permutation for each clock and then requiring a common order. If common orders survive, apply local high/middle constraints and exact rank propagation as needed, without assignment search. Recheck using residue bit masks or an independent exhaustive local enumeration, with known-text positive controls. No offset witnesses or reading claims. This stronger cut relies on shared offsets between full and partial blocks.

### Follow-up 8 — Combine full-block and tail constraints
2026-12-11T23:15:40Z

Two common-order cases with arbitrary translations still survive the separate one-column tail and simultaneous full-block tests, one per tail convention. Intersect the live domains iteratively between those tests. Generalize the simultaneous full-block check to the per-clock order relaxations surviving Follow-up 7, and use the same check within each partial width ≥3. Widths 1–2 retain one-column checks. Do not select offsets or generate decryptions. Audit deletions with independent support checks and include supplied-key full and partial blocks as controls. Fixed points are UNKNOWN. Stop at local consistency even if the relaxation survives, as further reconstruction of arbitrary keys goes beyond the two inscriptions.

### Follow-up 9 — Physical transcription distance
2026-12-11T23:17:12Z

Complete the corruption test in physical units. Count minimum individual pupil-direction changes (base-five digit Hamming distance in the observed ciphertext) for rank legality with labels 0–82. As a lower bound relax the no-double constraint. Use exactly the literal and ablation routes. A legal rank is in one of three boxes with coordinatewise upper bounds (2,4,4), (3,0,4), (3,1,2). Scan columns, retaining the tightest bounds at packed positions still in use, charging each packed position its cheapest admitted replacement when closed. Confirm by a separate search that starts from cheapest unconstrained choices and branches on an invalid rank, plus tiny brute force and supplied-key controls. Replay any optimum witness and verify the digit cost. No messages inferred or read from artificial changes. No change to decision rule.

### Follow-up 10 — Carrier-compatible supplied plaintexts
2026-12-11T23:18:35Z

The mandatory round trip works on the whole 125-value space. As a stricter positive control use the two public W060 Kalevala files under data/reference_texts, English pg5186 and Finnish pg7000. From the Gutenberg body, uppercase, turn runs outside A–Z ÅÄÖ into one space, strip. For each of the 32 fixed settings, independently seek the first full-width window per language with all ciphertext labels ≤82, no adjacent doubles and first label different from 66. Also take the first legal tail of length width−1 that follows it without a double, allowing noncontiguous source windows. Scan at most the first 100,000 starts per window. Require both inverse routes, zero physical edit distance and exact replay. Record offsets, not full book dumps. A miss means no example in that bounded source search, never an exclusion. These synthetic windows need not form a coherent composite. No fitted keys or changes to Eye rules.

### Follow-up 11 — Hand-checkable rejection certificate
2026-12-11T23:19:37Z

Compress the literal proof to first blocks. For each width, order and translation flag, find a minimum set of lane-column indices whose inverse triples include an invalid rank in every panel. Prefer high digit 4 alone if available in every panel. Exhaust all smaller sets. Verify against independent unsorted and sorted decoding. Column permutations preserve membership and both scopes share a first complete block. This is a certificate compression exercise only.

### Follow-up 12 — How far could a third panel continue under a free chart?
2026-12-11T23:22:27Z

The support calculation tests three whole panels, while the lead rule needs only continuation in the third. For all phase settings use the fixed inscription sort (reapplied to occupied columns), and also no sort. Check each whole-panel pair fitting at most 83 distinct inverse triples. For every other panel count its longest payload prefix that keeps the pooled count ≤83. Record only length distributions and counts, never choose or name a chart. Replay every surviving pair and prefix count with independent addresses. Exercise the test on planted arbitrary-chart data. This measures a necessary condition only, with no readability threshold imposed on prefixes. No change to lead rule or to the preceding checks.

## What was run

Python 3.9.6, standard library. Run from the repository root in this dependency order. Each script writes its corresponding JSON in [results/work/W468](../../results/work/W468). The first script imports W060’s two alphabet definitions and Euler sampler. No W060 campaign runs.

```sh
for step in trial bounds pairs distance phases scalar arc phase_controls chart tails joint pupils carrier certificate continuation
do
    python3 -B "scripts/work/W468/$step.py" || break
done
```

[Scripts](../../scripts/work/W468) record elapsed seconds individually. Some runs overlapped, with at most two heavy processes.

| Script | Seconds | Script | Seconds | Script | Seconds |
|---|---:|---|---:|---|---:|
| `trial.py` | 64.13 | `bounds.py` | 5.94 | `pairs.py` | 154.92 |
| `distance.py` | 25.58 | `phases.py` | 12.81 | `scalar.py` | 83.45 |
| `arc.py` | 65.60 | `phase_controls.py` | 108.21 | `chart.py` | 840.18 |
| `tails.py` | 14.64 | `joint.py` | 10.37 | `pupils.py` | 44.34 |
| `carrier.py` | 9.64 | `certificate.py` | 0.06 | `continuation.py` | 498.41 |


## Results

### Short proof for all 32 settings (Follow-up 11)

The first row pair supplies 24 payload positions in every panel. Both widths (20, 22) therefore have a complete first block. Write j for a zero-based packed payload position, so CSV index = j + 2. Subtract the indicated shift modulo 125 and take digit d (0 high, 1 middle, 2 low). A digit at flat offset 3j+d goes to the most significant source lane if the offset is in [0,w) for 012 or [2w,3w) for 210. A 4 in that lane forces a rank of 100–124. Sorting can only move the offending column. Each row below has a 4 in at least one of its strings for **every** panel, in natural order.

| Key and order | Translation | (j, shift, d) | Extracted digits |
|---|---|---|---|
| K 012 | on | (0,10,0) | 444444444 |
| W 012 | on | (0,22,0) | 444444444 |
| Both 012 | off | (1,0,1) | 444444444 |
| K 210 | on | (16,15,2), (18,8,2) | 000004111 / 444441444 |
| W 210 | on | (15,2,1), (17,8,1) | 111401000 / 444044444 |
| K 210 | off | (13,0,2), (18,0,1) | 444012333 / 000444444 |
| W 210 | off | (18,0,1), (19,0,2) | 000444444 / 444240203 |

For example, the common initial payload value 5 becomes 120 under K and 108 under W. Both have high digit 4. Exhaustive subset checks show that even allowing any rank above 82 as a witness, 012 needs one common column and 210 needs two. [Certificate](../../results/work/W468/certificate.json) gives minimum covers and high-digit-only covers separately. This proof survives any common column permutation including any tie rule, and it lies wholly inside the protected opening.

### Literal trial and controls

Physical reconstruction from alternating upper and lower rows agreed with CSV digits, pair indices and JSON values. Payload lengths were 97, 101, 116, 100, 135, 122, 117, 118 and 112. All 168,000 directional test vectors passed for widths 1–20 and 1–22, cycling all values at every position. The second implementation counts preceding letters and equal-letter predecessors and scatters individual digits by linear addresses. All 96 supplied-key text/whole-chart round trips passed. It also checked both directions on 2,573,504 packet characters before chart rejection.

| Packet type | Packets | Complete bodies / attempted | Invalid ranks per nine panels, translation on | Translation off |
|---|---:|---:|---:|---:|
| Eyes | 1 | 0 / 288 | 229–272 | 210–255 |
| Histogram | 39 | 0 / 11,232 | 201–299 | 206–260 |
| Directed Euler | 39 | 0 / 11,232 | 214–293 | 200–258 |

No alphabetic-count selector had a candidate. There were no complete strings to inspect. Histogram controls changed 783–801 positions per packet with at most 14 tries per body. Euler controls changed 720–770. Each family had 39 distinct packets. Both inherit the proof above, so these failures do not constitute independent evidence against a key. [Trial receipt](../../results/work/W468/trial.json) lists seeds, changes, hashes, per-body failures and first invalid indices. Score triples are total invalid, distinct inverse triples and fewest invalid in one panel, in Eye then histogram then Euler order.

Follow-up 10 found a full block plus legal short block in **8/8 primary settings in both languages**. Counts including ablations were 24/32 English and 32/32 Finnish. English had no qualifying full block in the bounded scan for K 210 sorted without translation, W 012 and 210 sorted without translation, and W 210 with neither switch, each counted in both scopes. These block-level tests duplicate across scopes. The noncontiguous windows establish legal examples only. [Offsets and source hashes](../../results/work/W468/carrier.json).

### Damage required before the ranks fit (Follow-ups 3 and 9)

The table collapses sort on/off, since it only reorders the inverse ranks. T uses translation, 0 omits it. Bad counts invalid ranks. Support counts distinct triples across the nine payloads. The next three columns give minimum packed substitutions for any single panel, any pair and all nine within one setting. Pupils counts single orientation changes over the 3,054 physical payload pupils, relaxing adjacency.

| Setting | Bad | Support | One | Pair | Nine | Pupils |
|---|---:|---:|---:|---:|---:|---:|
| K body 012 T | 242 | 125 | 18 | 36 | 181 | 208 |
| K body 012 0 | 226 | 121 | 16 | 35 | 189 | 226 |
| K body 210 T | 272 | 125 | 16 | 33 | 204 | 252 |
| K body 210 0 | 255 | 121 | 16 | 34 | 209 | 255 |
| K pair 012 T | 259 | 124 | 18 | 36 | 190 | 212 |
| K pair 012 0 | 227 | 124 | 15 | 34 | 188 | 227 |
| K pair 210 T | 255 | 124 | 12 | 27 | 186 | 224 |
| K pair 210 0 | 243 | 124 | 18 | 38 | 206 | 243 |
| W body 012 T | 229 | 123 | 16 | 33 | 167 | 200 |
| W body 012 0 | 235 | 123 | 17 | 34 | 183 | 235 |
| W body 210 T | 272 | 123 | 18 | 38 | 204 | 240 |
| W body 210 0 | 242 | 123 | 15 | 34 | 202 | 242 |
| W pair 012 T | 241 | 125 | 15 | 31 | 185 | 212 |
| W pair 012 0 | 210 | 123 | 15 | 31 | 171 | 210 |
| W pair 210 T | 260 | 125 | 19 | 39 | 205 | 235 |
| W pair 210 0 | 249 | 123 | 18 | 40 | 211 | 249 |

[Packed witnesses](../../results/work/W468/distance.json) give lower bound, attained count, search nodes, extra lower-bound increments and witness SHA-256 per panel. Disjoint forbidden sets alone certified all 144 lower bounds after redundant sets were removed. All 144 were attained with no adjacent repeats (at most 71 nodes per panel). For W body 012 T the individual counts were 17, 18, 19, 16, 19, 23, 20, 18, 17. Artificial witnesses are not decoder outputs.

[Physical distances](../../results/work/W468/pupils.json) include peak live states (at most 81) and counts for the second search (152,071 calls). Each packed digit has exactly one source position. The dynamic program therefore need only retain still-open digit limits, while the independent search excludes every cheaper assignment by splitting on a failed rank. Without translation, a high digit can be reduced to 2 with one physical change for every bad rank, and distinct ranks depend on disjoint pupils. This explains the exact equality of Bad and Pupils in the 0 rows. Each metric passed 160 tiny exhaustive comparisons and 64 supplied-key checks. Physical minima ignore doubles and packed minima preserve the no-double rule. Neither metric enforces the original histogram or language.

### Clock and source-chart ambiguity (Follow-ups 1, 2, 4–6)

For the phase menu the nominal count per key per scope is w × 3 reset modes × (8w+1) shift schedules × 6 digit orders × 6 lane orders. This counts aliases. The [bitset screen](../../results/work/W468/phases.json) accepted 161 K and 177 W supplied examples, one per shift schedule with other choices cycled. It matched an [independent scalar CSV replay](../../results/work/W468/scalar.json) on zero legal Eye bodies in **13,829,616** panel-setting trials (1,536,624 settings). The first segment alone rejected 12,170,340. Fully protected segments rejected at least 12,867,974. The [same phase menu on the controls](../../results/work/W468/phase_controls.json) admitted zero bodies in 1,078,710,048 nominal trials. Shared prefix calculations and simultaneous bit tests avoid that many separate decryptions. Nothing entered the reading selector.

An arbitrary fixed chart could rename up to 83 different source triples. A common permutation of source lanes is a bijection on triples. Rearranging columns preserves the set. Thus the union of inverse triples across panels must have size at most 83 even when all names and sites are free. The first chart check crossed five clocks with six packed orders, for 30 cases per layout. Columns below are separate minima over settings and panel choices. Late uses only complete blocks starting beyond the protected prefix and keeps original alignment.

| Layout | Two panels | Three panels | Nine panels | Late three | Late nine |
|---|---:|---:|---:|---:|---:|
| K body | 79 | 95 | 121 | 77 | 116 |
| K pair | 82 | 98 | 122 | 80 | 116 |
| W body | 81 | 99 | 121 | 74 | 115 |
| W pair | 84 | 98 | 121 | 80 | 116 |

A pair alone can evade the support bound. All 84 three-panel combinations fail in all 120 full-layout cases. Dropping early and incomplete blocks weakens that statement, but still rules out a common chart on all nine. [Bounds](../../results/work/W468/bounds.json) and [triple counts](../../results/work/W468/pairs.json) include 32 synthetic packet controls for the first checks and 24 positive controls for the linked-digit checks.

The [expanded chart check](../../results/work/W468/chart.json) evaluated 256,104 nominal routes after collapsing the six lane renamings. None of the 21,512,736 route/triple cases fit 83 sites. Minimum triple supports for K body, K pair, W body and W pair were 92, 90, 92 and 91. Minimum nine-panel supports were 119, 119, 117 and 118. Two arbitrary-chart synthetic packet controls passed. Linear-address reconstruction agreed on support sets.

**Follow-up 12 qualifies this result.** A third panel need not be complete under the reading rule. Of 9,219,744 nominal route/pair trials, 17,605 fit the support limit for two whole panels. The [prefix calculation](../../results/work/W468/continuation.json) considered all seven possible third panels with and without sorting. The maximum prefix lengths for K body, K pair, W body and W pair were 60, 63, 59 and 74 with stable sorting, or 58, 66, 55 and 70 without. Separate index arithmetic reproduced each qualifying pair set and prefix limit, and the nine-panel support histograms matched the earlier run exactly. Two supplied arbitrary-chart packets passed. Thus counting alone cannot rule out two panels plus substantial continuation if one abandons the W004 chart. No character names, language or keys were inferred from these counts.

### Arbitrary repeated shifts on the W004 chart (Follow-ups 1, 2, 4, 5, 7, 8)

This is a distinct relaxation. Hold the high source lane fixed, but at each packed position permit any additive offset and any fixed permutation of its three digits across full blocks. Even independent shuffles within each lane cannot remove a 4 from the high lane. For each clock separately, count unavoidable high 4s over all eligible blocks, then add the minima. The following are the most permissive counts over high-lane choices. A positive entry is a contradiction.

| Layout | A=0 offsets 0–25 | Any residue | Late, any residue | Pair cases escaping / 108, all full blocks and any residue |
|---|---:|---:|---:|---:|
| K body | 79 | 60 | 33 | 1 |
| K pair | 65 | 44 | 39 | 2 |
| W body | 81 | 59 | 29 | 0 |
| W pair | 59 | 45 | 36 | 1 |

All 511 nonempty subsets were checked at each of three lane locations per layout, offset range and inclusion rule. Direct enumeration and independently derived offset bit masks agreed. With all full blocks, every three-panel subset forces a 4 even with 125 offsets. With only late full blocks this conclusion holds for every four-panel subset. Counts here concern complete panels, not the length of a readable fragment.

Of the four residual pair cases, all had high lane in the middle row. With the two remaining lane choices each, a per-block count comparing high 3s to available middle 0/1 digits rejected none. Requiring aligned columns and checking linked high/middle digits rejected one of eight. Separately, requiring one common packed order left 40 of 48 high-lane cases. [Full rank propagation](../../results/work/W468/arc.json) rejected 32 of these. Direct deletion replay verified contradictions. Tiny exhaustive tests found 41 feasible instances in 108, with no false rejection. All 36 supplied cases survived.

[Short blocks](../../results/work/W468/tails.json) left one common-order case per alignment from the original pair gaps. [Joint consistency](../../results/work/W468/joint.json) retained both. They concern W pair E1/W1 with lane positions (high, middle, low) = (1,2,0) and packed order 102 for left alignment, or (1,0,2) and 201 for right alignment. Allowing different packed orders at each clock left five local fixed points across both alignments. Both stages passed 12 supplied controls each. Surviving local constraints are UNKNOWN. No offsets were recovered. This diagnostic leaves the literal rejection intact.

## Limits

This rejects the two specified fractionation keys on the fixed W004 chart. The repeated-offset and free-chart checks vary different assumptions and cannot be combined into an exclusion with both freedoms at once. The shared openings were known in advance. No statistical anomaly, blind validation, fitted-key recovery, gate result or solution is claimed. Preserving the opening makes the main null selector empty by construction. The clock tests, late-block cuts and legal positive controls address different aspects of that limitation.

## Next

No further literal run recommended. The first-block contradiction, including all tie permutations, settles the stated mechanism. Changing the arithmetic or the carrier would require a separately motivated model. The remaining arbitrary-offset local fixed points do not supply a literal spelling to test. Work stopped before the hour because the literal test and its controls were exhausted. Further widening would change the proposed cipher or require fitting an unknown chart.

WORK_SUMMARY id=W468 verdict=NOTHING readable=no gate=none eye_data=yes minutes=30
