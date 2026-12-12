# W554 — Gate a count-out route driven by ciphertext (Codex worker, GPT-6, 2026-12-12T14:40:09Z–2026-12-12T15:44:44Z UTC)

## Result

The frozen ciphertext-driven count-out solver passed all four synthetic plants. Three texts were exact and one recovered 1,018 of 1,027 letters.
The only errors were nine shared initials. Both versions re-encrypted identically on all nine panels.
None of the eight blind Euler twins was readable. A deliberately constructed development twin did retain three whole readable panels.
The gate qualifies one later frozen run. No Eye data were used and the puzzle remains unsolved.

## Test as fixed before running

Synthetic only. The assigned start is from the job. The current item supersedes the gathering brief's earlier pause. Targeted searches in notes/IDEAS.md and data/research-map.json for Josephus, count-out route, W533 and I2147-3 found no identical gate. IDEAS 63/88 rebuild decks, M67-JS names glyphs, I2147-3 motivates testing routes. Adapt [W533](../../results/work/W533/protocol.md) and its scripts, replacing the two component delays with a single previous-wire-driven permutation of suffix positions.

* Use W372 K verse only (Gutenberg 5186 English A–Z and 7000 Finnish A–ZÅÄÖ), NFC uppercase, letters only, within runos. Train I–XVI separately, develop XVII–XX and XXI–XXV. Fresh once per language and band XXVI–XXXVII and XXXVIII–L. Use W372 rng_for with W554 namespace, new evaluator-only 256-bit salt after freeze. Draw one uniform step s in 1..32 and independent h weighted by eligible length-136 starts. Hold both through 256 packet proposals, accept first full support. Sample nonoverlapping windows starting at h uniformly by rejection in body order with 10,000 attempts per body. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed per packet, ≤256 proposals per twin. Exhaustion fails, no replacements.
* Natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 with lengths 98,102,117,101,136,123,118,119,113. No external raw 0. Require union 0..82, leading 66 per body and no adjacent repeats within bodies. Internal 66 ordinary. Alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. First letter h in 0..28 emits 66. Reset ordered suffix indices and cursor 0 per body. At one-based t remove at (cursor+s−1+previous wire symbol) mod remaining, resume at successor. Emit removed letter plus 17t mod 82 indexed into ascending 0..82 excluding previous wire symbol. Undo deletion and clock, scatter to removed positions.
* All 928 (s,h) scored even with nonletters. Mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum with log(1e-9) outside alphabet. Maximize over EN26 and FI29, EN first for a language tie. Abstain on distinct-text best ties, lexicographically first key for duplicate best text, no threshold. Limit 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
* Before freeze check tagged array vs linked routes, all steps on a legal full-support walk from 66 without doubles, framing, ties, development and rejection controls. Pin protocol, input rules, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and training counts per isolated child. Seal all outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
* Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact for unique plaintexts, every difference certified by legal keys re-encrypting both texts exactly on all nine bodies and no readable twin. Every h alone is free on the wire, so the plaintext class is never trivial. Pass earns TOOL for one later frozen run only and ends this task. No Eye data. Summary readability concerns an actual Eye reading.

### Follow-up A — Isolate the information about step and head

Before freeze, take each of the four development texts under every generating step with full support. Exhaust all keys. Track step, head, gate accuracy, distinct winners, wrong-step margin and number of distinct decoded suffixes. Compare an oracle restricted to the true step. Head can affect only nine terms. Test if any wrong step ties or beats even the true step at the planted head. Check the full menu independently for each packet.

### Follow-up B — Propagation of one wire substitution

Before freeze, enumerate every single substitution of a noninitial wire symbol on the original four development packets that preserves framing, full support and adjacency. Decode under the generating key. Split the Hamming effect into rank-only (hold route), route-only (hold unclocked values), and actual. Measure tagged position displacement, earliest resynchronization of the entire surviving ordered circle and cursor, and how often the changed body remains within the packet tolerance of 20 errors. Group by remaining length. Verify extrema and a systematic subset by linked replay. This diagnostic uses known keys, outside the gate.

B prediction before enumeration. If m positions remain just after the edited emission, changing the emitted symbol by d rotates the next count by d mod m. The surviving list in circular order is otherwise identical. The relative rotation commutes with every later deletion because every subsequent count uses identical wire values. Thus all m later tags differ unless m divides d, in which case none differ. For m=0 there is no later tag. Measure this exactly by comparing each later tag with its predicted rotated value. A nontrivial rotation prevents synchronization before exhaustion. Unclocked values can change only at the edit and the next tick.

### Follow-up C — Certify robustness of the step to coordinated wire changes

Fix the four original development wires. Allow at most one noninitial symbol substitution per panel, preserving range and adjacency. For a lower bound relax full support. For each of 31 × 29 × 2 wrong-step/head/language triples compare to the unmodified packet's winning triple rescored on the edited wire. Within each panel take the most adverse difference over all single edits or none. Add the k most adverse changes to the unedited difference. Because the reference triple is fixed, a strictly negative maximum proves no rival step can win or tie with ≤k affected panels. Use direct double sums in C++ with a 1e-7 safety margin in total log points. Require literal W554 and linked verification on boundary witnesses, plus check all scores on sampled edits against Python. For an upper bound try the maximizing edits at each k, requiring legal full support and a unique selected text with a wrong step. Report any gap, do not infer robustness for multiple changes in one panel or for character accuracy. This is diagnostic only.

### Follow-up D — Shared openings and matched letter controls

The K plants require only a common first letter. Test whether more extensive copying harms recovery. Use 128 paired draws in each development language/band (512 groups), W372 rng_for('W554','sharing',language,band.start,index,...), uniform s, ordinary W554 head and proposals. Require simultaneous full support for five arms, otherwise take the next proposal, report exhaustion without replacement. Keep panel 0 fixed in all arms except the shuffle.

1. Natural baseline.
2. Copy the first 24 plaintext cells from panel 0 to all others.
3. Force the first 24 wire cells of panel 0 onto each other panel by assigning its 23 unclocked suffix letters to that panel's first 23 removal tags along the donor wire. Keep every other plaintext cell. This uses actual lengths but no Eye values.
4. Copy the same ordered 23 letters as arm 3 into 23 uniform distinct random suffix locations per recipient.
5. Shuffle each natural plaintext suffix independently, retaining the shared head, lengths, and all per-panel letter counts. The whole menu has the same unclocked letter support in this arm too. This control breaks source order, whereas Euler twins often have hundreds of nonletters.

Use the unchanged exhaustive selector, record step winners (all best keys agree), offers, exact, within 20, head and language, abstention, original-to-intervention changes and margin. Compare paired outcomes, report fractions as finite counts only. No human readability claims in D. Independent score census for index 0 in each stratum/arm and first step miss in each structured arm/stratum. Check every constructed plaintext by linked forward replay and check intended copying. Log deterministic samples compactly. No gate tuning.

### Follow-up E — Independent bound at five affected panels

C places all four development boundaries between five and six. Cross-check the five-panel certificate separately by the B rotation identity on the original tagged paths, explicit predecessor-deletion lists, integer scores rounded to the nearest millionth per term, and dynamic programming for whether to edit or skip each panel. Use independent W372 source recount via replay554. A difference of two 1,000-term sums has rounding error at most .001 log units (allow .002 for numerical safety). Require the rounded upper bound negative with this slack and consistency with C to .002. Replay all six-panel flip witnesses with integer scores as well.

### Follow-up F — Can a local Euler exchange leave a readable offer?

Apply W533 H's harder control to the four original development parents. In each body swap disjoint directed paths with the same ordered endpoints at i<j≤k<l from index 24 onward, including adjacent loops. Require at least one quarter of each body's mutable cells changed. Enumerate via both vertex cuts and edge blocks. Pick the maximum planted-language score at the planted key per panel (lexicographically least wire among ties), and separately one uniform distinct eligible body wire using rng_for('W554','exchange',case index,body index) on the sorted list, without conditioning on scores. Report infeasibility if a body has none. Require independent scoring, gate-null invariants, literal selector, independent verification. Read all offers using the same standard. Compare longest unchanged contiguous plaintext spans at the planted key and within-body letter support. These are deliberately different from uniform Euler sampling and outside the gate.

F reading record. I read all six offers. None passed. Both random English controls abstained. The first optimized English offer includes fragments such as FROMTHE, but even the four optimized packets have no sustained third passage.

### Follow-up G — Maximize preserved passages directly

F's high scores need not select the longest intact passage. On the same single-exchange menu, compute the maximum length of an exact contiguous substring common to the parent plaintext panel and any candidate decode of that panel, allowing displacement. Ignore the head in both for this metric. For each of 32 steps, take the third largest of nine panel maxima, requiring one step across the packet. Optimize over steps, also report the best wrong step. This is a sharp bound on literal preservation under a single eligible exchange per panel, independent of h. Double-check by both suffix-automaton scan and binary search on exact substrings using independent linked inversion. Verify third-best witnesses, with ties by smallest step and lexicographically least maximizing wire for each body. If the bound reaches 32 in a packet, run the literal selector on the joint witness and read all offers. This metric is neither necessary nor sufficient for coherent clauses.

### Follow-up H — Does a readable selection imply one common step?

Use the four original development texts and true h. For each of 496 unordered pairs of different steps, assign one to any 1..8 of nine bodies and the other to the rest (510 assignments). Require full support. This deliberately violates the common-step premise while keeping every panel individually natural and the whole packet letter-only. Exhaustively compare the 928 keys and two languages using additive per-panel scores rounded to millionths, using the .002 total-log gap safety allowance from E. Treat ambiguous comparisons between steps as unresolved unless literally rescored. Count majority, minority and third-step wins by majority size. Track the smallest majority size guaranteeing selection of that step on these mixtures. Report head ties separately from step ties.

For each parent choose the strongest minority win by total log gap over the runner step with exactly three minority panels. Break ties by (smaller step, larger step, mask assigning larger). If none, take the three-panel minority with the largest signed advantage over the other 31 steps. Verify with the literal selector and independent census, inspect each offer, count exact suffixes. Check one systematic example for each split size too. No gate effect. This measures a specificity limit, not a null rate.

### Follow-up I — How much sharing is natural under the development source?

D deliberately forces a common 24-symbol wire opening. For each of the four development strata, all 32 steps and any eligible shared h, ask how long a common wire prefix (including 66, capped at 24) can arise in any 2, any 3 or all 9 distinct panel lengths with disjoint unedited windows. Enumerate starts confined to runos. Group by h and common wire prefix. Compute disjoint feasibility by subset scheduling with earliest finish. Ignore support and unfilled bodies for an upper bound. For each stratum/arity maximum, try to complete a full packet to attain the bound (up to 256 ordinary disjoint completion proposals, deterministic seed W554, completion, language, band.start, arity). Independently link-replay all nominated maxima and check upper bounds via a second implementation using a distinct grouping method and reverse feasibility. If no completion succeeds, retain only the upper bound. Never compare to actual wires. This qualifies the synthetic source prior, not the general cipher.

### Follow-up J — Count the all-letter Euler controls

Because scatter only permutes unclocked values, the suffix is letter-only for one step iff it is letter-only for every step at that language size. Quantify how much easier this can make uniform Euler controls on the four development parents. Count distinct trails from index 24 by Hamming distance satisfying all unclocked ranks <29, also <26. Retain the unchanged prefix in these tests. Adapt W533 stream.cpp to fill from both ends with degree-matched residual connectivity checks, cross-check by a second, opposite tie policy with explicit predecessor-deletion lists. Verify tiny exhaustive groups, relative counts and distance witnesses. Per direction and body allow 600 million nodes or 65 CPU seconds, and 2,600 CPU seconds overall. A capped or unmatched body stays UNKNOWN. For a lower bound use only unchanged eligible bodies there, for an upper bound every directed trail by the W372 last-exit count.

Convolve histograms for ≥199 changes overall and separately require at least one quarter of each body's mutable cells changed. Report absolute counts or bounds. Bound the chance of any letter-only proposal in the full 512-attempt twin budget by 512 times the product of the per-body FI29 upper fractions, capped at 1. This is a union bound before acceptance. For each packet with a certified ≥199 witness, choose maximum distance, lexicographically greatest per body, using the source alphabet. Run the literal selector and independent verification and read any offers. These adversarial controls remain outside the gate.

### Follow-up K — Resolve near ties in H

H had four step gaps within rounding tolerance and 1,782 additional small head gaps. Recompute all admitted mixtures through an independent ordinary binary subset traversal with floating sums. Require agreement with the certified integer step counts outside tolerance. For every rounded near tie, compare all contenders within .002 total log units using math.fsum on the original terms, and for all four close step calls run the literal selector and independent verification. Report exact head and step ties and recompute the minimum guaranteed majority. This closes H without changing the gate.


## What was run

All paths below use scripts/work/W554 and compact results in results/work/W554. Run from repository root with Python 3.9.6 on PATH as python3 using -B. The solver uses only the standard library. The gate uses running.py, draws.py, gate.py, replay554.py and the W372 dependencies recorded in freeze.json. The solver takes just a JSON wire and training counts on stdin. The audit uses explicit 82-entry deletion lists, a circular linked list and an independent count-table scorer in reverse step order. Same-user child separation is procedural, with truth kept in memory, no answer file for the solver, and no claim of OS isolation.

To reproduce diagnostics on a clean output path, create results/work/W554 and generated/work_W554. Compile each C++ helper with its own name in generated/work_W554. Follow the Python order below (at most two heavy processes). Executables are disposable.

```sh
export TMPDIR="$PWD/generated/work_W554"
src=scripts/work/W554
clt=/Library/Developer/CommandLineTools
for name in radius check_radius mixed prefix reverse trails ties
do
  "$clt/usr/bin/clang++" -isysroot "$clt/SDKs/MacOSX.sdk" -std=c++17 -O3 -fno-fast-math \
    -fmodules-cache-path="$TMPDIR/cache" "$src/$name.cpp" -o "$TMPDIR/$name"
done
python3 -B "$src/develop.py"
python3 -B "$src/gate.py" rehearse
for name in edits radius sharing check_radius exchange passages mixed prefix trails ties
do
  python3 -B "$src/$name.py"
done
```

The first radius build used the system clang++ wrapper. It reported a denied xcrun cache write outside the workspace but produced the executable. Direct compiler invocation without the SDK initially missed headers. The command above supplies the SDK explicitly. No installs.

The transient interruption left no completed D, H or I receipts. I restarted those deterministic diagnostics at 15:16:12 UTC using unchanged inputs and code. No fresh salt had been generated. Diagnostic runtimes count completed runs only.

Gate commands use python3 -B scripts/work/W554/gate.py with modes freeze, fresh, inspect (separate terminal after seal), then twelve Y/N decisions in the waiting fresh process, then verify. Use only verify to replay existing receipts. Files are created exclusively, so a second fresh invocation cannot replace the draw. The salt is published only after the reading.

## Results

### Frozen synthetic gate

**Passed 4/4.** The protocol snapshot is [protocol.md](../../results/work/W554/protocol.md), with hashes in [freeze.json](../../results/work/W554/freeze.json). The freeze completed at 15:43:11 UTC, followed by start and commitment at 15:43:17, seal at 15:43:28 and reading then reveal at 15:43:37 on December 12. The evaluator writes reading.json before reveal.json even when both share one second. All four plants and eight random twins were accepted on their first proposals. All 12 tickets completed 928 keys each (11,136 total), 0.247–0.325 CPU seconds per ticket, 3.421 total. The independent census and a separate gate.py verify invocation reproduced [grade.json](../../results/work/W554/grade.json) from the committed draws and [sealed outputs](../../results/work/W554/sealed.json).

| Ticket | Source band | Planted (s,h) | Selected (s,h) | Correct / 1,027 | Twin distances |
|---|---|---|---|---:|---|
| 1 | FI XXVI–XXXVII | 23,4 | 23,4 | 1,027 | 741, 750 |
| 3 | EN XXVI–XXXVII | 27,12 | 27,12 | 1,027 | 771, 756 |
| 4 | EN XXXVIII–L | 18,18 | 18,19 | 1,018 | 721, 728 |
| 10 | FI XXXVIII–L | 13,7 | 13,7 | 1,027 | 735, 743 |

I inspected every selected body before revealing answers and recorded YNYYNNNNNYNN in anonymous order. Ticket 1 has sustained Finnish about Kullervo, cattle and Lemminkäinen. Ticket 3 describes the maiden, cows and pitchers. Ticket 4 describes sails, the pike and making a harp. Ticket 10 has sustained Finnish including Väinämöinen looking into a crack in the stone, the oak and the cuckoo. Tickets 2, 5 and 11 were disrupted throughout by nonletters and had no coherent passages. Tickets 6–9 and 12 abstained on distinct-text ties. The eight twins had 311–474 suffix nonletters outside FI29, invariant across steps.

For ticket 4 the differing coordinates were exactly (panel,0) for panels 0 through 8. The plant starts S and the selection T. Both keys are legal. Each initial emits 66, the suffix is identical, and all later choices depend on the same s, previous wire and surviving positions. Induction therefore gives the same complete wire. Both direct and linked emission verified all 36 planted bodies and all 36 selected plant bodies byte for byte, plus the 27 selected control bodies. All four selected steps and languages matched.

### Development and follow-ups

CPU seconds for completed development runs, including native children where used, were 17.73 for development and 160.48 for A (develop.py), 93.32 for B, 144.19 for C, 856.59 for D, 34.91 for E, 26.27 for F, 429.2 for G, 91.25 for H, 649.49 for I and 112.48 for K. Each diagnostic writes the corresponding script stem as JSON except develop.py (development.json and sweep.json) and gate.py (separate stage receipts).

A constant nonletter suffix fixture lacked full wire support, including after varying constants by panel. I kept it only at selector level (928 tied keys mapping to 29 texts). A varying nonletter fixture passed full support and produced 928 distinct tied texts. Both abstained. Array and linked implementations matched all 32,576 tagged removals on the full-support walk. Five framing faults were rejected. Rehearsal rejected digest corruption, missing ticket, altered key, cap and a simulated readable null. The four development plants and eight Euler tickets completed and replayed. Null nonletters outside FI29 ranged from 304 to 473. Rehearsal flags are artificial.

A. All 128 settings had full support, 32 distinct decoded suffix packets per wire and a unique maximizing key. The true step won throughout, including at the fixed planted head. The four selected heads match the true-step oracle. The step cannot affect which initial wins once a given set of suffixes is restored. For a fixed suffix and language, only the nine opening terms vary with h. These 128 settings reuse four texts.

| Development | True s,h | Selected h at all 32 steps | Correct | Minimum lead over other steps, mean log | Minimum at fixed h |
|---|---|---|---:|---:|---:|
| EN XVII | 21,5 | 5 | 1027 | 1.33130 | 1.33298 |
| EN XXI | 12,11 | 17 | 1018 | 1.29408 | 1.29498 |
| FI XVII | 5,10 | 10 | 1027 | 1.06982 | 1.07211 |
| FI XXI | 15,20 | 14 | 1018 | 0.99350 | 0.99682 |

B. All 325,796 legal changes agreed tag for tag with the rotation identity. A displacement d acts on the m still-live tags in their circular order at the edit. The two next removals differ by that rotation. Deleting corresponding entries and resuming at their successors preserves the correspondence inductively, since later wire counts agree. A nonidentity rotation fixes no tag, so the two processes cannot share a nonempty state with the same cursor before exhaustion. In 14,819 edits the remaining route was identical or empty. The other 310,977 displaced every remaining tag. Repeated letters can still match. The totals over edits were 437,861 rank-only differences, 17,014,036 route-only and 17,348,494 actual. These effects overlap. Actual losses ranged from 1 to 133. Linked inversion and re-emission verified 1,300 examples including extrema.

| Remaining | Edits | Same later tags | ≤20 errors under true key |
|---|---:|---:|---:|
| 0 | 2916 | 2916 | 2916 |
| 1–20 | 57600 | 9783 | 56799 |
| 21–40 | 57600 | 1342 | 3230 |
| 41–82 | 120960 | 778 | 778 |
| 83–134 | 86720 | 0 | 0 |

C and E. For these four packets, the minimum number of edited panels to defeat the correct step is **six**, with at most one substitution per panel. Each calculation covered 81,449 substitutions per packet. Sum-of-best-gains and integer dynamic programming agreed within .000162 total log units through five panels. The integer check used linked tags and rotated the still-live positions directly. The sampled 66,816 panel scores and boundary comparisons in C agreed within 7.1e-12. The gap below is rival minus fixed reference, both scored on the edited packet. All six-edit witnesses have full support and actually beat the best rescored true step, including head and language optimization. These are attacks on step selection within the synthetic experiment. The one-edit character losses already show why step stability alone gives no text guarantee.

| Development | Upper gap at five | Step winning at six | Lead over best true step at six |
|---|---:|---:|---:|
| EN XVII | −157.85 | 3 | 48.96 |
| EN XXI | −165.62 | 13 | 55.67 |
| FI XVII | −99.16 | 25 | 54.28 |
| FI XXI | −77.78 | 24 | 82.74 |

F. Of 3,753 / 3,556 / 3,052 / 2,819 eligible distinct body exchanges, 54 / 100 / 38 / 26 stayed entirely within the source alphabet. Optimized packets changed 294 / 288 / 316 / 373 wire cells with 2 / 1 / 5 / 7 source nonletters. All selected the correct step. The random packets changed 440 / 498 / 526 / 504, with 138 / 215 / 147 / 99 source nonletters. Neither random offer selected the correct step. See the reading record above. Even an intentionally selected high-scoring key can fail the reading rule.

G. Independent linked inversion and exact substring search agreed with array inversion and suffix automata across 13,180 eligible body exchanges × 32 steps. The largest common-substring lengths simultaneously attainable in at least three panels were 12 / 15 / 13 / 14 at the true step, even allowing displacement. The best wrong steps attained only 5 / 6 / 6 / 6. All four joint maximum witnesses passed the Euler checks at distances 226 / 244 / 267 / 296. None reached the 32-letter inspection trigger. This sharp result applies only to one exchange per panel meeting the distance floor.

H. All four selected mixtures read Y. I read all nine bodies of each. The English passages include the Lapland desert, geese, and a vessel, then marriage advice and baking. The Finnish passages include the pike and waters, then a horse, in-laws and departure. All four have six exact suffixes plus three scrambled bodies. The three-panel minority's best signed gaps were −244.90 / −184.70 / −112.74 / −171.57. This reading demonstrates that a coherent subset can survive a violation of the common step. These synthetic constructions cannot contribute to gate credit.

D. All 512 groups completed, with 20 full independent selector checks and linked emission on every packet. A step win allows unresolved head ties. Exact and ≥1,007 require an actual offer. Changes sum over all 512 plaintext packets relative to baseline. The lead is the median mean-log gap to the best other step.

| Arm | Step wins | Offers | Exact | ≥1,007 | Correct h | Changes | Lead |
|---|---:|---:|---:|---:|---:|---:|---:|
| Natural | 512 | 512 | 421 | 512 | 421 | 0 | 1.25086 |
| Common plaintext opening | 512 | 498 | 152 | 498 | 152 | 87,259 | 1.22544 |
| Common wire opening | 512 | 511 | 272 | 511 | 272 | 87,422 | 0.62606 |
| Random scattered copies | 512 | 511 | 267 | 511 | 267 | 87,574 | 0.62992 |
| Shuffled suffixes | 12 | 494 | 2 | 12 | 30 | 479,246 | 0.00723 |

Relative to baseline the four interventions lost 14 / 1 / 1 / 500 qualifying offers and gained none. Common plaintext starts repeat the same opening context nine times, which weakens head identification. The two scattered interventions roughly halved the step lead, yet all retained the correct step. Shuffling order largely eliminated step recovery despite preserving letter counts. The true language won for every offer in every arm.

I. Both exact methods agreed. Forward prefix sorting with earliest finish used 574,286 / 690,160 / 436,523 / 541,003 eligible window-length combinations per step. The reverse check grouped by unclocked stream (equivalent because the emission rule is deterministic and invertible given 66) and found no disjoint set one symbol beyond each bound. In the reverse scan the first feasible subset has the latest starting position, which dominates every later occurrence for prepending disjoint intervals. All twelve positive witnesses passed disjointness and full support at proposal 1, with independent linked forward checks.

| Development | Any pair | Any triple | All nine |
|---|---:|---:|---:|
| EN XVII | 10 | 7 | 5 |
| EN XXI | 11 | 8 | 5 |
| FI XVII | 10 | 8 | 5 |
| FI XXI | 11 | 8 | 5 |

The 24-symbol forced opening goes beyond the disjoint unedited development source even for pairs. The maxima include the initial 66 and range over all permitted heads and steps. They say nothing about edited, overlapping, independent-book or other language sources.

H and K. The second traversal and rescoring resolved all four step comparisons, three for the majority and one for the minority. In 1,011,840 mixtures there were 254 support rejections and 1,011,586 admitted packets. There were no third-step wins or exact step ties. Head ties below are a subset of the step wins. All 1,786 close comparisons were recomputed using the original terms. Four close step cases and twenty H checks passed both literal scorers.

| Majority panels | Majority step wins | Minority step wins | Exact head ties |
|---|---:|---:|---:|
| 8 | 35,712 | 0 | 0 |
| 7 | 142,828 | 0 | 0 |
| 6 | 333,235 | 0 | 3 |
| 5 | 481,386 | 18,425 | 67 |

Six panels sufficed to guarantee a step win on this menu. A head tie can still force abstention. The four inspected three-minority cases were selected using the rounded gaps and independently checked against the literal scores.

J. All four selected development witnesses were independently inverted, scored and re-encrypted. I read them as **Y N N N**. The first preserves panels 4–6 exactly, including the scarlet vessel, the bottom of Manala and Annikki's morning. The second has only two intact suffixes (5 and 8), the third and fourth one each (6 and 4). The first is a deliberately constructed synthetic reading, key (21,5), archived in trails.json under cases[0].records[0].result.offer. It is outside the fresh random controls. This exposes a weakness of a packet-wide distance floor and gives no reason to infer that a readable subset explains all panels.

Both traversals agreed on the 31 completed panels and on 16 negative and 16 positive tiny groups. Five panels capped in both traversals, EN XVII panels 5 and 6, EN XXI panels 5 and 8, FI XVII panel 6. Their counts remain UNKNOWN. Holding these unchanged produced the first three witnesses. The last row is exact. The count column uses the source alphabet and distance ≥199. Upper counts for incomplete rows in trails.json allow every trail in capped bodies and omit distance filtering. The last column bounds the probability of at least one all-FI29 proposal among 512 draws before acceptance, using all trails as denominator. It does not bound readability. CPU including children was 798.08 seconds.

| Development | Source-letter packets, lower bound | Witness distance | FI29 proposal bound, rounded up |
|---|---:|---:|---:|
| EN XVII | 9,486,544,276,311,758 | 451 | 5.72e−39 |
| EN XXI | 540,332,723,660,222 | 505 | 1.94e−43 |
| FI XVII | 11,421,754,469,820,412,391 | 575 | 1.14e−58 |
| FI XXI | 89,059,888,335,865,840,932 | 621 | 1.14e−69 |

Requiring a quarter of every panel's mutable cells to change left zero source-letter packets except EN XXI, where the count is between zero and 1.56e46. These are development diagnostics only. No selection, grading or sampling changes.

## Limits

The key menu, framing, unedited verse source and uniform Euler procedure define the scope. Recovery of a free initial depends on language context. Random twins rarely preserve the letter alphabet, and the development counterexamples show that a readable subset need not imply one common source step. Five capped body counts affect only J. The development sweeps reuse texts and cannot supply independent gate cases. Summary readability refers to actual Eye text.

## Next

One separately authorized frozen Eye run only, using the pinned running.py, training counts, 928-key menu, framing, tie rule, 180 CPU seconds and complete reading plus independent replay. Allow about 10 minutes including checks. No run here.

WORK_SUMMARY id=W554 verdict=TOOL readable=no gate=passed eye_data=no minutes=64
