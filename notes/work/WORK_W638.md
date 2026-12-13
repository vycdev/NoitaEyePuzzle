# W638 — Gate an alphabet ordered by running counts (Codex worker, GPT-6, 2026-12-13T23:00:49Z–2026-12-13T23:58:05Z UTC)

## Result

W638 passed the blind synthetic gate on all four fresh packets. Every coefficient pair and all 4,072 suffix letters were recovered.
Three texts were exact. One English packet changed all nine common initials from E to F, scoring 1,018/1,027. Both texts re-encrypt exactly.
None of eight random matched Euler controls was readable. Deliberately retaining whole source panels can make a matching control readable.
The frozen tool qualifies for one separately assigned run. This gives no evidence that the Eyes use the model. No Eye input was opened.

## Test as fixed before running

Synthetic only. Batch 31 G takes precedence over the older gathering brief. Searches of notes/IDEAS.md and data/research-map.json for running counts, frequency order, frequency-sorted and decreasing count found solver branching orders (e.g. 1385), no matching gate. W594 changes two addresses per tick. Here a weighted count can carry a letter past many others. Reuse its primary protocol and scripts with these changes.

* W372 extracts NFC uppercase letters within each runo of Gutenberg Kalevala EN5186 and FI7000. Train I–XVI separately. Development XVII–XX and XXI–XXV per language with salt development. Fresh XXVI–XXXVII and XXXVIII–L per language once under W372 rng_for with W638 namespace and new 256-bit secret salt after freeze. Draw independent uniform a,b in 1..8 per packet, common h weighted by eligible length-136 starts. Hold through 256 proposals, sample disjoint windows starting at h by uniform rejection in natural body order, 10,000 attempts per body. First full-support packet. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed per packet, ≤256 proposals per twin. Exhaustion fails without replacement.
* Lengths 98,102,117,101,136,123,118,119,113. No raw zero frame. Require union 0..82, no within-panel doubles. Alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. Initial h in 0..28 emits 66, no update. Zero all 82 counts per suffix. At tick t starting at one take zero-based index z of x in descending count order with increasing (x+a) mod 82 breaking ties. Emit element (z+17t) mod 82 of ascending 0..82 excluding predecessor. Then add 1+((x+b) mod 9) to x's count. Internal 66 ordinary. Remove deletion and clock, look up x at z and repeat update. Unique tie ranks ensure a permutation so induction gives a bijection for fixed key. All 29 h give the same wire for fixed suffix. Plaintext is never unique under cipher legality.
* Exhaust 1,856 (a,b,h) even with nonletters. Mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum with log(1e-9) outside alphabet. Maximize over EN26 and FI29, EN first for a language tie. Abstain on distinct-text best ties, lexicographically first key for duplicate best text, no threshold. Limit 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
* Before freeze compare incremental insertion against full sort on all 64×82² ordered two-symbol prefixes including repeats and final states, long runs and exact ties. Test full-support walks, malformed frames, tie decisions, both languages, wrong answers and caps. On each development packet enumerate exact sequences of complete orders from reset through last update across all 64 keys, both encoding fixed text and decoding fixed wire. Separately group identical transmitted ranks and identical decoded suffixes. Report actual multiplicities, separating heads. Repeat with independent sort and explicit deletion lists.
* Freeze protocol, inputs, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and training counts per isolated child. Seal outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
* Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact if unique, every difference certified by both legal keys re-encrypting both respective texts exactly on all nine bodies and no readable twin. Pass earns TOOL for one later frozen run only and ends this task. No Eye data. Summary readability concerns an actual Eye reading.

<details>
<summary>Development follow-ups fixed individually before execution</summary>

### Follow-up A — What information in the wire identifies the pair?

Before fresh cases, test a structural counter-hypothesis. Positive weights move every new letter ahead of every unused letter. Thus the wire alone should expose the first-use pattern and initial rotated ranks of all distinct letters. Predict exact alphabet-only survivor counts from these ranks without running the weighted decoder. Compare with all 64 decodes for EN26 and FI29 on development parents and twins. Check whether a shift of the decoded alphabet compensated by b preserves every step, distinguishing renaming from a true same-text alias. Compute the exact equivalence classes of legal alphabet-only decodes modulo global cyclic shifts, and test the predicted b−a mod 9 partition on all four parents. Also count legal (a,b) aliases for arbitrary 82-symbol supplied text on a full-support walk and construct full-support packets with maximal same-text ambiguity. Independently re-encode every witness. No prefilter in G.

### Follow-up B — Shortest unambiguous known prefix

On a reset suffix using only A–Z (separately A–ZÅÄÖ), find the shortest fixed known word that gives 64 distinct rank streams, counting the word after the common initial. Also find the shortest fixed word separating all eight b by full orders for fixed a. First symbol fixes a, which preserves letter order on these alphabets. Enumerate equality patterns and ordered letter subsets, with an upper bound from the branching factors of remaining repeated emissions to prune impossible patterns. Stop at first successful length through 9. Return exact counts where affordable, witnesses and maximum number of b separated at shorter lengths. Check an independent enumeration by residue and comparison thresholds, plus full wire replay for witnesses. Cap at 500 million subset-pattern pairs per alphabet, UNKNOWN if reached. No dictionary restriction or claim of chosen input access.

For B group adjacent first occurrences between repeats as unordered blocks, counting their permutations. This preserves the partition of b for either criterion. New letters have b-independent emitted ranks and do not affect counts of previously seen letters. Seeing all intermediate orders inside such a block is equivalent to seeing its end order since deleting later arrivals gives the earlier relative order, with unused suffix known. At length n all-distinct words give at most n order classes (a moving cyclic cut) and one emission class. No first successful emission word ends in a new letter. Use exact counts at the first successful lengths, carrying forward shorter maxima for words with trailing new letters.

### Follow-up C — Complete natural-window alias census

Use every within-runo development start allowing 98 cells. Take the first as h and consider each of the nine lengths that fits. For each of the 28 pairs of b, a cancels on letters. Find first differing complete order after an update and first differing transmitted rank, inclusive through the longest admissible suffix. Record exact survivor counts and worst delays by language, band and length. Independently implement by weighted pair comparisons and by direct ordered lists. If any length retains a rival, test if nine disjoint windows with common h, that rival and full support can coexist by exact interval packing on the corresponding starts. Cap at one million partial packings per band and pair. A miss at 98 with no first-use differences between the b laws extends to every longer window. No inference to other texts.

### Follow-up D — Can a different coefficient win blind on natural windows?

For each development window and all nine available lengths compare the source-language log score at the true key with both language scores of every rival (a',b')≠(a,b), allowing each rival any head independently per panel. Reduce to δ=a−a' from −7..7 and b,b' from 1..8, skipping δ=0,b=b'. First discoveries shift x to (x+δ) mod 82 and tie priority among active symbols stays increasing in original x. For each of 952 triples take the worst rival advantage per length and band, first ignoring disjointness and common heads. A negative sum over the nine lengths certifies separation even under this relaxation. Otherwise constrain to one true initial and disjoint intervals, or report verified counterexamples. Use integer bounds in millionths of a log unit, rounding true costs up and rival costs down. Demand 0.01 total clearance per packet. Prioritize δ=0 and near shifts. Cap at 2,100 CPU seconds total for this census, with incomplete strata UNKNOWN. Verify reduced decoding against unreduced on the development parents and independently replay worst witnesses. No tuning to fresh answers, no claim of head identification.

### Follow-up E — Strongest alphabetic Euler controls

On each of the four development texts under all 64 generating pairs with full support enumerate distinct directed suffix trails preserving G's prefix and endpoints in each panel. Use a single decoding a across panels. For FI29 alphabet-only decoding count qualifying packets and maximum wire distance, both unconstrained and requiring the identical times and rotated ranks of first use. Compare to the ≥199 G requirement. This tests whether the matched null can even produce a fully alphabetic rival, not whether all readable text is alphabetic. Use the k-discovery criterion z<k or k+a≤z<29+a, independently verify by tracking unused rotated ranks. Count edge multiplicities without distinguishing identical edges, combine panels by distance convolution. Cap each panel traversal at 2 million nodes, leave capped combinations UNKNOWN. For each development source select the farthest qualifying fully alphabetic twin if any (first generating pair, then smallest a, then lexicographically greatest wire for ties), run G and read. No changes to the random controls or gate.

### Follow-up F — Head reliability with correct coefficients supplied

On the development bands only, draw 1,024 further natural packets per band with W638 rng_for namespace, salt head-risk-0 through head-risk-1023. Reuse G draws including support and rejection limits without replacing failures. At the true pair compare all 29 heads and both languages under G. Count exact, unique wrong, abstentions, language changes and generator exhaustion separately. Independently check winners by exact rational products of the nine opening terms within the winning language and check full bilingual products on the first 16 per band and all abstentions. Report empirical frequencies only. This isolates head risk, does not regrade or tune G.

### Follow-up E implementation and lower bounds

The original two traversals (forward edges versus looping over all 83 ranks) were interrupted before a receipt when a separate interval-of-a traversal showed frequent node caps. Keep the same node limit per traversal. Prune impossible continuations with backward reachability to the final vertex, relaxing edge availability and requiring z<29+a for each future step. This is necessary even when k=29. Check survivors with explicit unused labels in a second traversal. If a panel caps, retain the identity for that panel solely as a lower-bound witness. Count and maximize over complete panels combined with these identities, requiring legality throughout. For each source with no certifiable global maximum, also read the largest verified lower-bound twin meeting the same 199 rule with the same tie order. No negative or optimality credit from caps.

### Follow-up G — Match alphabet, discovery and end state

Before fresh draws add one separate stress control per development parent. Keep the first 25 text cells of each panel, every first-use time and letter, and exact per-panel letter multiplicities. Uniformly reassign the remaining repeat cells under these constraints by sampling labelled occurrences backwards, assigning the most restricted occurrences first (later first-use letters have nested smaller eligible sets). Use rng_for('W638','discovery',parent index), 256 proposals, first with full wire support, ≥199 changed wire symbols and ≥199 changed text symbols under the same key. Verify first-use ranks, identical final sorted orders and identical weighted counts, run the full unchanged selector, replay and read every selection. Record any readable control as a warning about specificity. This control does not preserve Euler edges and has no gate vote.

### Follow-up H — Can an Euler twin preserve three whole panels?

The unpruned traversal hit 1,120 panel caps. Test existence independently of optimum. For each of the four original development wires seek a G-distance twin that remains alphabetic under the planted key and preserves at least three complete panels. Search distinct directed trails, forcing z<k or k+a≤z<a+n for the actual a and source alphabet n. Try changed edges first, with descending target rank breaking ties. At most two million recursive calls per panel, stop a panel at distance 50. Keep the farthest witnessed trail per panel (first on ties, include identity). Change as few panels as necessary by taking greatest distances first, lower panel index first on ties. Require ≥199 changes in at most six panels. Verify via full decoded letters and independent G null and replay checks. Run the selector and read each successful control in full. An existence witness shows the Euler matching constraints alone cannot guarantee an unreadable sample. These deliberate retentions of genuine text are not uniform null draws, have no gate vote, and make no false-positive rate estimate. Failure is UNKNOWN.

### Follow-up I — How likely is whole-panel retention?

The deliberate H witnesses make it important to separate adversarial retention from the G sampler. For each primary development parent compute the exact probability that ≥3 entire panels are unchanged in one independent Euler proposal before rejection. Use the directed tree cofactor at the endpoint times last-exit factorials divided by indistinguishable parallel-edge factorials. Check counts against brute distinct walks on every three-symbol no-double word of lengths 2 through 8 and verify full cofactors by independent modular elimination. Bound the effect of conditioning on distance and second-twin distinctness by checking 256 independent proposals per parent (rng_for W638, retention, parent, draw). If all 256 pass distance, use a simultaneous one-sided 95% lower bound (0.05/4)^(1/256) for acceptance under independent sampling, subtract one packet atom for the second draw. Otherwise report only the unconditional probability and observed acceptance. No claim about partial retention or all ways to pass the reading rule.

</details>

## What was run

All code is in `scripts/work/W638/`, with compact receipts under `results/work/W638/`. Python 3.9.6 on PATH, no installs. The solver is W594's selector with a single priority number per symbol, (x+a) mod 82 minus 82 times its weighted count. Only the updated symbol can move, and only to the left. The audit recomputes frequency times weight, stably sorting the full rotated alphabet anew and building explicit deletion lists. The rational check uses binary insertion into sorted tuples and products of integer fractions.

To reproduce from the repository root with empty task output directories (all receipts are exclusive-create, so use a separate copy for regeneration) use the following. Preserve the committed freeze and gate receipts for verification. A fresh draw is not a replay command.

```sh
export PYTHONDONTWRITEBYTECODE=1
S=scripts/work/W638
B=generated/work_W638
mkdir -p "$B" results/work/W638
export TMPDIR="$PWD/$B"
for name in short confirm windows margins profile trails retain
do
  clang++ -O3 -std=c++17 "$S/$name.cpp" -o "$B/$name"
done
python3 "$S/develop.py"
python3 "$S/traces.py"
python3 "$S/support.py"
"$B/short" > "$B/short.txt"
"$B/confirm" > "$B/confirm.txt"
python3 "$S/prefix.py"
python3 "$S/windows.py"
python3 "$S/prepare.py"
tail -n 18 "$B/input.txt" > "$B/dev.txt"
"$B/windows" < "$B/dev.txt" > "$B/windows.txt"
"$B/margins" 0 1 -1 2 -2 3 -3 4 -4 5 -5 6 -6 7 -7 < "$B/input.txt" > "$B/bounds.txt"
python3 "$S/margins.py"
python3 "$S/profile_input.py" | "$B/profile" > "$B/profile.txt"
python3 "$S/trails.py"
python3 "$S/discovery.py"
python3 "$S/retain.py"
python3 "$S/retention.py"
python3 "$S/heads.py"
python3 "$S/manifest.py"
python3 "$S/gate.py" rehearse
# With original frozen files and receipts
python3 "$S/gate.py" verify
```

## Results

### Fresh gate

The protocol snapshot and 17 file pins are in `results/work/W638/{protocol.md,freeze.json}`. Freeze at 23:55:13 UTC preceded the 23:55:15 start and 23:55:16 commitment. At 23:55:35 all twelve selections were sealed. I read all ten selected texts in full and recorded tickets 7–10 as readable. Tickets 1 and 6 abstained on 11 and 25 distinct best texts. The other six offered only fragments before mixtures of letters, numbers and punctuation. The flag receipt was written before reveal, both at 23:55:44 at one-second resolution. See `sealed.json` for texts in chart indices, `reading.json` for flags and `grade.json` for residuals and panel hashes. Run `python3 -B scripts/work/W638/gate.py inspect` to print the sealed selections.

| Ticket | Source band | Planted (a,b,h) | Selected | Correct | Twin tickets | Twin wire distances |
|---|---|---|---|---:|---|---|
| 10 | EN26–37 | 8,5,E | 8,5,F | 1,018 | 6,4 | 757,753 |
| 9 | EN38–50 | 1,3,E | 1,3,E | 1,027 | 5,3 | 761,733 |
| 7 | FI26–37 | 3,2,E | 3,2,E | 1,027 | 2,1 | 746,727 |
| 8 | FI38–50 | 4,2,K | 4,2,K | 1,027 | 11,12 | 707,738 |

All four plants and all eight twins qualified on their first proposals. Exhaustive scoring covered 22,272 key triples, 44,544 key-language combinations. Solver CPU was 10.818 seconds total, 0.673–1.067 per ticket, no caps. Independent full sorting reproduced the choices. Exact rational likelihood products agreed on every winner set. All twelve packets had 1,856 distinct texts, hence zero same-text key aliases. Even the best alphabet fit on each random twin left 413–478 nonletters. Twins 2 and 12 selected the correct generating key despite incoherent continuations.

Ticket 10's only differences were column zero in every panel. The legal plaintext/key pairs use h=4 or h=5. Each emits 66, initializes all counts to zero and then runs the identical suffix. Independent forward replay at both keys verified all nine entire wires. The two distinct texts are therefore ciphertext-equivalent. All other plants and all offered control texts re-encrypted exactly too.

### Implementation and multiplicity

The two codecs agreed through all 430,336 ordered two-symbol prefixes and 5,248 long ties. For each x the latter uses y=x+41 mod 82, repeating x 100 times y's weight, then y 100 times x's weight, so final positive counts tie exactly. Each pair also processed 100 passes through all symbols and a 1,027-cell cyclic wire from 66 covering all 83 ranks. Head, length, double, range and support faults were rejected. A flat score gave 232 distinct tied texts and abstention. A constructed unique best text had eight keys and selected (1,1,2). All four development keys and texts won. One development twin tied on 11 texts. Development including full sorts and selection replay took 747.56 CPU seconds.

### Follow-up A results

If k letters have appeared, the first k entries are precisely those letters. A rank z≥k reveals a new letter at offset z−k among unused rotated labels. Delete that label and increment k. This procedure is independent of both coefficients. For a candidate alphabet 0..n−1 with a+n≤82 there are always a unused entries before its unused letters, provided all prior discoveries were legal. Thus each legal step has z<k or k+a≤z<n+a. This criterion is necessary and sufficient and tests all b at once.

| Development band | Distinct rotated labels | Range | Legal a EN26 | Legal a FI29 | FI29 classes up to shift |
|---|---:|---|---|---|---:|
| EN17 | 26 | 4–29 | 4 | 1–4 | 9 |
| EN21 | 24 | 3–27 | 2–3 | 1–3 | 9 |
| FI17 | 20 | 8–36 | none | 8 | 8 |
| FI21 | 20 | 5–33 | none | 5 | 8 |

Each legal a admits all eight weights. For two alphabetic decodes, translating letters by a−a' preserves weights and all rotated tie ranks if b−a and b'−a' agree mod 9. On these parents the converse holds by enumeration. Shifted texts are distinct. All eight Euler twins discovered every one of the 82 labels, hence no alphabetic keys. Independent full replay confirmed the invariant. The cyclic full-support control has 64 different suffixes.

The first transmitted index pins a given the first suffix letter, so at most eight pairs can produce the same suffix and wire. This maximum is attained even with full support. Start each rank stream with 8 then zeros, except that panel 2 ends with 22. Each a yields the repeated letter 8−a and the final discovery 22−a in panel 2. All eight b agree on these texts for that a. The maximal example has one shift class, showing why the converse above is empirical.

### Follow-up B results

| Observation | Maximum b classes at successive lengths | Shortest witness | EN26 words | FI29 words |
|---|---|---|---:|---:|
| Every order including final update | 1,2,3,5,7,8 | CKQQQK | 433,502 | 775,010 |
| Transmitted indices only | 1,1,2,3,5,7,8 | CKQQQKC | 174,438 | 315,084 |

These count ordered strings at the shortest successful length. Full wire replay separates all 64 pairs for the seven-letter witness. The first enumeration grouped subsets by increasing residue sequences and words by arrival blocks. The independent enumeration worked backwards over six-letter multisets. It eliminated multisets when even every possible pair comparison could not distinguish two b values, then examined all 1,304,700 remaining ordered paths across both alphabets. Seven emissions are determined by the orders up through tick six for a known word. Only a six-step separating trace can work, and appending a new letter cannot reveal the final order. Trying each seen letter gave the same counts. These are designed words, not observed cribs.

### Follow-up C results

| Band | Starts | Windows across lengths | Median first order difference | Latest | Median first wire difference | Latest |
|---|---:|---:|---:|---:|---:|---:|
| EN17 | 63,874 | 574,286 | 3 | 46 | 8 | 49 |
| EN21 | 76,765 | 690,160 | 3 | 40 | 8 | 45 |
| FI17 | 48,567 | 436,523 | 3 | 78 | 7 | 85 |
| FI21 | 60,192 | 540,003 | 3 | 65 | 7 | 69 |

Each start contributes all 28 weight comparisons. The latest wire separation occurs for b=5 versus 6 at runo XX, Finnish normalized start 10,869 (zero-based, includes the initial). List insertion and direct pair counts agree. Since 85≤97, no single development window, hence no corresponding nine-panel packet, can have a same-text coefficient alias. No packing search was needed.

### Direct trace census

For all 36 panels and all four packets separately, every partition had 64 singleton classes. This holds for complete order histories on fixed plaintext, complete order histories on fixed wire, emitted rank sequences and restored suffixes. Equality used the full arrays. The first ticks distinguishing all 64 settings jointly across nine panels were as follows.

| Band | Encoding orders | Emitted ranks | Decoding orders | Decoded suffixes |
|---|---:|---:|---:|---:|
| EN17 | 5 | 7 | 5 | 8 |
| EN21 | 4 | 7 | 4 | 7 |
| FI17 | 6 | 8 | 6 | 8 |
| FI21 | 4 | 8 | 4 | 8 |

Each parent thus decodes to 64 × 29 = 1,856 distinct texts with no same-text key alias. With the true suffix supplied, 29 head choices remain and exactly one pair generates it. The trace replay took 50.96 CPU seconds.

### Follow-up D results

A first use at x has rank a+x plus the number of already seen letters greater than x. A new weighted decoder with tie parameter a' therefore discovers y=(x+δ) mod 82, δ=a−a'. Repeated emissions address only seen letters. Their tie order is by x because (y+a') mod 82=x+a with no wrap on the right. Storing original names in the active list and using the shifted weights at y is consequently sufficient for all 4,032 ordered rival pairs. The 952 distinct (δ,b,b') comparisons include negative shifts through rank 81. Ranks outside the language alphabet receive the frozen penalty on every affected term.

| Development band | Smallest individual clearance | Lower bound for nine panels |
|---|---:|---:|
| EN17 | 29.763744 | 429.139405 |
| EN21 | 32.365762 | 501.674865 |
| FI17 | 6.282067 | 141.407948 |
| FI21 | 15.942584 | 267.866212 |

All 2,133,405,344 window/triple comparisons cleared zero even at individually optimized rival language and head. Entries are total natural log units before dividing by 1,000. For each triple sum the nine worst bounds separately, then minimize over triples. The narrowest combined bound is at δ=0, b=5, b'=6. No disjoint packing refinement was needed. Integer rounding encloses the evaluated log terms with ample clearance for floating sums. This certifies the pair on **any** packet drawn from one development band under the stated model, conditional on the implementation and score tables. A different head can still win or tie.

The native census took 1,457 CPU seconds. Independent replay (101.77 CPU seconds) compared 2,272 reduced and ordinary decodes on the four development texts, checked the ordinary 82-entry streams and scalar costs of all 34,272 retained maximizers, and fully sorted and replayed the worst triple in every band/shift cell at all lengths. The individual maxima refer to the search, not an independent rerun of its two billion comparisons.


### Follow-up F results

In 4,096 development attempts with true coefficients, the four bands gave 885, 869, 832 and 736 exact initials out of 1,024 each. All remaining 774 decisions picked a unique wrong head. No draws exhausted, switched language or tied. Exact opening products agreed on every draw, with 64 full bilingual checks. CPU 66.00 seconds. These are sample counts, not a population guarantee. The nine copies of one initial have a common cause, hence errors occur in blocks of nine.

### Follow-up G results

All first proposals qualified. The four wires changed at 673, 699, 694 and 687 cells respectively. The texts changed at 670, 692, 684 and 678. The original key won all four times, even though no selection sustained a reading in full. All preserved recognizable starts, then degenerated into letter mixtures. Mean log scores were −3.1675, −3.0804, −3.1652 and −3.1717, well above the development Euler winners (−15.60 to −14.05). Conditional on the fixed cells, each labelled assignment has the same probability because the number of eligible slots at each step depends only on the processed letters. Removing labels multiplies each string by the same factorial product. These are controls on placement and final weighted counts, not matched wire bigrams. CPU 20.61 seconds.

### Follow-up H results

All four deliberately retained-text controls qualify at distances 253, 233, 250 and 271. Each changed three panels (zero-based indices 4/2/8, 2/4/8, 4/7/2, 4/5/7 respectively). The original key won all four times, with exact independent re-encryption. I read all 36 panels. All four pass the reading rule because six panels of actual source verse were left intact. The altered panels lose coherence after their starts. These are positive controls for partial preservation, not independently discovered messages or blind random nulls. Native traversal 0.20 CPU seconds, Python 20.32 seconds. The selected texts and wires are in retain.json.

### Follow-up I results

A panel with outgoing multiplicities m and degree d has one factor (d−1)! per nonterminal vertex after choosing the last-exit tree, and d! at the terminal. Divide by ∏m! to forget edge identities. Integer tree cofactors agreed with modular transposed elimination at three primes, and all 762 tiny cases agreed with enumeration. With Nᵢ panel counts the coefficient of zʲ in ∏(Nᵢ−1+z) counts packets preserving exactly j panels. The probabilities of at least three, before distance rejection, were 4.833×10⁻²³, 4.748×10⁻²⁴, 1.594×10⁻²³ and 2.785×10⁻²² in development order.

All 1,024 independent distance checks passed, minimum 660. Under the uniform sampling assumption the four simultaneous 95% upper bounds after distance and distinctness rejection are respectively 4.917×10⁻²³, 4.830×10⁻²⁴, 1.622×10⁻²³ and 2.833×10⁻²² (rounded up). To see this, a single parent's probability of 256 successes at acceptance p is p²⁵⁶. Apply the specified four-way correction, subtract at most one packet's mass and divide the original retention probability by that lower bound. This addresses whole unchanged panels on these parents only. The H constructions are intentionally far from uniform.

Retention CPU 8.72 seconds.

### Follow-up E results

The independent feasibility profile took 83.64 CPU seconds for 2,602,839,904 nodes before backward pruning. The initial slow all-ranks traversal was stopped after about 25 minutes elapsed. The first pruned native run completed but a Python assertion incorrectly required every decoding a to admit the unchanged parent. A changed trail can make a previously illegal a legal. Corrected the assertion to compare distance-zero membership with actual parent legality, then reran unchanged native search. Final CPU 353.83 seconds native and 37.05 Python.

Of 2,304 panels, 1,085 reached the diagnostic node cap. All 256 generating pairs across the four texts had full support. Only FI21 keys (6,8) and (7,8) completed all nine panels, yielding respectively 17,476,560 and 6,912 alphabetic packets (one decoding a each), maxima 366 and 112, with 9,216,883 and zero reaching 199. Fixing every discovery reduced both to 384 packets with maximum 57. The other 254 packet maxima are UNKNOWN. The highest witnessed distances for fixed discoveries in band order were 84, 70, 130, 130. The corresponding unrestricted witnesses reached 441, 617, 340, 366. Detailed rows in trails.json are [fixed discovery flag, decoding a, count, peak, count reaching 199]. Capped rows include only identities on capped panels. Counts for different a can overlap.

All four unrestricted selections were replayed and read. The English examples were incoherent. FI17 (2,8) returned four whole source panels (indices 4,5,6,8), clearly readable. FI21 (6,8) retained panels 1 and 5 plus 26–46 letters at the starts of others. Treat the latter as borderline because of the short third fragments. The wire and selected texts are in trails.json. None was sampled as a gate null. These controls establish an important distinction between optimizing over Euler trails and drawing a random one.

### Gate execution contract

The rehearsal rejected changed digest, missing ticket, altered key, cap and a readable null flag. The final gate uses only the primary rule above. Follow-ups A–I are development diagnostics. No diagnostic caps enter the exhaustive G solver. The evaluator commits the truth hash, launches separate Python -I -B processes in the generated directory with one wire and training counts on stdin, and keeps answers in parent memory until the readings are recorded. This separates the data flow without claiming adversarial operating-system isolation. Freeze via gate.py freeze, then gate.py fresh once, read gate.py inspect in ticket order, supply the twelve flags, and check gate.py verify. All generated timestamps come from date -u. No historical answers or Eye data are needed.

## Limits

The gate validates selection on these fresh synthetic draws. Four draws give little information about reliability on unrelated texts. The calibration books and fresh bands come from the same editions. The common initial is invisible to the cipher and its selection relies on language. Exact wire replay holds even for garbage under a legal key. Deliberately retaining whole panels is a specific weakness of relying only on Euler matching constraints. The capped development maxima remain UNKNOWN and did not cap any gate ticket. No fitted recovery, reading or structural inference on the Eyes was attempted. The summary flag concerns Eye readability.

The independent verification command reproduced the commitment, shuffled inputs, scores, certificates and grade at 23:57:47 UTC. The initial trace command was issued before the development receipt existed and exited without output. It completed after that receipt was available. Generated local files are ignored inside the task directory. The two bulk manifests cover generated data and executables, whose timing fields and build identifiers may differ on regeneration.

## Next

One separately assigned frozen Eye run only. Verify freeze.json, rebuild the canonical frame independently, pass one packet and pinned training counts to running.py once, seal and read the selection, then independently check the score and all nine forward paths. Same 1,856 keys, EN and FI, ties, no filters or alternate framing, 180 CPU seconds maximum for the selector. Allow about 10 minutes including frame and replay checks.

WORK_SUMMARY id=W638 verdict=TOOL readable=no gate=passed eye_data=no minutes=57
