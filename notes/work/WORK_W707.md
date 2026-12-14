# W707 — Can Park–Miller feedback explain 13 matching glyphs? (Codex worker, GPT-6, 2026-12-14 09:44:19–10:39:09 UTC)

## Result
None of the original Park–Miller feedback laws can explain the 13 matching E1/W1 glyphs as identical text from a common start.
Both exhaustive counts reach zero by c43 in all 18 distinct cases. All 72 named settings fail at c38.
Even if the passage is only partly copied, at least six of the twelve letters at c38..49 must differ.
A different timing rule that takes extra draws after selected glyphs admits the long copy from the named stops, but fails when the shorter c29..32 copy is also required.
No plaintext was recovered. The glyphs could still encode different text.

## Test as fixed before running

Initial protocol written from 09:45:16 UTC before running on the two wires. This is a Tier 1 decision test. The E1/W1 opening and 13-run are already public. No held-out evidence, probability test, keyword search, extraction of Eye starts, decryption or recovery gate.

**Overlap.** W679 motivates the common start. W688 checks PM state conventions. W699's `merge_check.py` compares exact states in a fixed decoder menu and `deckfree_zc.py` checks the additive difference or multiplicative ratio for glyph feedback. W699's plant simulation had prefix artifacts and actual mergers. Those tests do not count equal **quantized offsets** from all possible starts. Use their aligned split / state-before-event convention and the difference or ratio argument, and reuse `w699lib.py` for direct checks. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for Park–Miller, 16807, quantized offsets, glyph/ciphertext feedback and rejoining found removal-sampled XGAK, F83 lags and copied-core tests, no matching census.

**Data.** Read `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Independently reconstruct every label from `data/derived/trigrams.csv` digits. Index from c0, the external card. Check for doubles, c1..24 equal, first difference c25, c36 different, c37..49 equal and c50 different in E1/W1. Independently verify the deal against `results/work/W671/deck.json` and W688's `replay.json`. From S=234899046 use p=2147483647, G=16807, advance before each draw, R(n)=floor(((n−1)u+floor(p/2))/p). Swap i with R(i+1) for i descending from 82. B=D9 after 9 draws or D after 82, c0 in slots 74..82, stops 1465118639 and 278659395. Also D with singleton draw 83, stop 1914101305.

**Decision.** Each event restores B, removes only the preceding glyph and uses index (f(t,previous,letter) ± d) mod 82 with one shared sign and any common row function. Draw u=Gs mod p. Use d=R(82) or u mod 82. Feed z=c+1 or B⁻¹[c]+1 (full deck), next state u+z, u+Gz or uz mod p. Reject zero including after c49. At c38..49 the same previous glyph and same output force equal indices. Identical aligned letters therefore require equal d. Leave c37 free. Test 2 decks × 2 feedback codes × 3 updates × 2 offset rules = 24 cells, 18 after collapsing deck-independent label feedback. Both signs and both frames alias here. Start at *every* common nonzero state just before c25. Also advance each of the three named stops from c1 or c3, leaving earlier fields alone, through c24 and check all 72 stop/frame/code/update/offset cases separately.

For each cell count starts with equal offsets c38 through each endpoint c38..49. Report both legality through each endpoint and legality through c49. Compute the two affine draws at c38 as functions of the split state, filter there first, remove starts causing earlier zero faults, then advance survivors. Independently parameterize by E1's draw at c38, reverse to c25, and compare the two wires including all zero tests. Count prefix lengths and first contradictions, no selected seeds. Zero certified survivors through c49 refutes identical c37..49 text under the specified law and common start. Nonzero gives only compatibility with this necessary condition. No inference of independence or unconditional rejection. A mismatch or cap leaves that result UNKNOWN.

**Controls.** Before the Eye test require both routes to agree with literal exhaustive small-prime simulations (including faults), forged equal-state mergers and distinct draws producing a common bin. Check bin endpoints and wrap, construct zero faults and compare full-size known-state simulations. Plant same-suffix pairs in both languages with changed text at the split, both decks, both frames, both signs, both codes, both quantizers and all updates. Check equal letters with equal predecessor and equal emitted glyph imply equal offsets, allowing offsets to differ where premises fail. Use Python Random(707), EN27/FI30 uppercase A–Z with optional ÅÄÖ then space, collapsing nonletters in `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt` to single spaces. Exact mathematical comparisons, no statistical lead criterion.

Control coverage adjustment before the Eye test. One planted pair per combination did not exercise the same-predecessor/same-output premise in both languages after the split. Require 16 pairs per combination and a nonvacuous premise in each language. The implication and all decision rules stay fixed.

### Follow-up 1 — Can the run hide *any* unequal states?

Fixed while the main census was running, after seeing the named stops and the first label/add forward count. Drop the entire history up to c38. At c38..49 allow an arbitrary common additive perturbation in each next-state update, retaining the slope on the current draw (1, or z from the common emitted label or full slot). Require nonzero draws. Count necessary difference paths beginning with an arbitrary nonzero difference. For R use the centered draw difference bounded by floor((p−1)/81) in absolute value. For mod use the centered difference times the field inverse of 82, bounded by floor((p−2)/82). Propagate by G times the slope at each event. Count every signed difference surviving each prefix by direct scan and independently by exact integer intervals for the first transition and literal continuation. Check against exhaustive small primes and legal quantizer pairs. Compare with the actual split-to-c38 shift or ratio for all nine streams. Zero by an endpoint forces equal states at c38 for an identical passage through that endpoint, even for independently chosen entering states. Nonzero remains only necessary. A zero-state difference at c38 is always outside this count. Also check the implication for nonzero rescaling plus arbitrary clock-dependent translation of additive feedback. No changes to the initial test.

### Follow-up 2 — How many aligned letters could still match?

Fixed after the difference check. Keep W707's split, frames, two quantizers, nine distinct streams and full legality through c49. Count exact offset-agreement masks over c38..49, dropping the prefix requirement. Also include c30..32 jointly because the two transcripts show another equal run c29..32 inside the fork. Use only sites with equal predecessor and output. Record the maximum possible number of equal offsets, longest contiguous subrun and all attainable masks with counts. Each mismatch forces one different aligned letter under any shared deterministic f. For the main 12 positions only, fewer than k possible equalities refutes even a k-of-12 text match. This gives bounds on text differences only. Reconcile all prefix marginals with the initial test.

Count via exhaustive split-state traversal, using negation symmetry for multiplicative updates and constant-difference pruning for additive updates. Verify independently by assigning multiplicative starts to the first successful site using bounded signed offsets and invertible slopes, and by separate interval/residue tests for additive feedback. Use tiny exhaustive direct simulations for both, check all forbidden roots, and withhold the bound for any disagreement. No real state selection, keyword question or multiple-testing score.

### Follow-up 3 — Could another binning rule save an identical passage?

Fix the c38..49 difference test with the same four slope sequences. Give the offset rule a choice at each clock between a common mod-82 extractor and any binning whose equal-index pairs have circular distance at most B. Include even both panels using different members of W688's eight monotone PM calls at width 82, bounded using the envelope of each output bin (compare W688 Follow-up 10 on the deal). Calculate the smallest B admitting any nonzero difference trajectory under this relaxation, with and without mod. For mod admit a difference whenever either integer representative could be a multiple of 82 of magnitude ≤p−2, a necessary test only. Compare the sharp *relaxed* threshold to the W688 envelope. Verify by traversal from the other end using reciprocal slopes, with tiny exhaustive controls. If the threshold is larger, an identical passage still requires equal entering states throughout that menu. No positive difference trajectory certifies a pair of legal states.

### Follow-up 4 — What if feedback uses the index after deletion?

The public nine cards do not fix where a descending shuffle stops. Keep every stopping point 9..82 from S, ignoring the singleton alias for the all-start question. For each B test z from the full slot as before, the zero-based slot after deleting the predecessor, and the zero-based cyclic index immediately after the predecessor, each plus one. The emitted label is already deck-independent. Preserve the c25 common-state premise, include c37 in the updates even though z can differ there, and require the same twelve offsets. Check each local index by physical list and slot arithmetic, compare polynomial/product with direct state evolution to c38, and apply both difference proofs of Follow-up 1. Deduplicate identical z paths and shared slope lists. A nonidentity shift or ratio plus no nonzero difference path excludes the entire common-start case. Otherwise leave it open pending an exact count. No extension of the shuffle before draw nine or different shuffling algorithm.

### Follow-up 5 — Can different panel starts rescue two shared passages?

Allow unrelated initial states, retain one aligned clock and one code, update and offset rule. Require identical c37..49 text and ask how much of the common opening could also be copied. Test every opening window inside c2..24 (c1 frame) or c3..24 (c3 frame). Ignore c1 because the external cards differ. Compute the shortest length L such that every contiguous opening copy of length at least L forces equal states by c25, using nonzero difference bands for all four opening slope sequences and both quantizers. Replay by independent interval calculation. Report the weakest sufficient length certified by this test, leaving shorter stretches unresolved where necessary bands survive. If a length is certified, the primary contradiction applies even with unrelated starts given such an opening copy. Also test whether merely copying the shorter c29..32 run along with c37..49 constrains such unrelated starts. Reverse from the necessary c38 merger through c33..37 to obtain a unique additive difference or multiplicative ratio at c30. Count nonzero histories giving three agreements at c30..32 with that relation, excluding faults back to c25 and through c49. Use interval tests for additive feedback, signed bounded differences and the opposite endpoint for multiplicative. Verify against literal small-prime pairs. A surviving count is a necessary-condition result only. No fitted starting states or plaintexts.

### Follow-up 6 — How much opening text remains possible after a late merger?

The loose opening bands in Follow-up 5 allow some seven-position trajectories. Sharpen the test using the unique c25 relation implied by equality at c38, retaining unrelated legal panel starts. For multiplication, tabulate exact longest opening subruns of offset agreement in c2..24 and c3..24 by starting at each possible four-event segment. Filter all nonzero differences through four bands, enforce the fixed ratio, and extend exact hits in both directions. Count a history once at its earliest four-run and verify independently from the opposite end at its latest four-run. Also count how many individual opening offsets could agree subject to **both** c30..32 agreement and c38 merger. Reconcile this denominator with Follow-up 5. For addition give a rigorous upper bound by fixed differences. Tiny controls must include nonidentical start pairs and compare with literal exhaustive histories. A confirmed maximum is for offset equalities only.

### Follow-up 7 — Could a shared keyword consume extra generator draws?

Keep the c25 common state, the two offset rules, and the nine streams. Allow any common clock schedule with 1..m PM advances from one post-feedback state to the next draw, for m=2, 4 and 8. This allows hidden calls or a shared stride key. Keep addG's coefficient G. At c38..49 count signed nonzero difference paths over all 11 gaps under each bound and four slope sequences, using branching modular propagation and inverse traversal from the last difference. At c25..36 count schedules yielding an exact merger by splitting the 11 gaps and joining at the middle. Replay by independent split or algebraic grouping. The last two gaps into c38 preserve equality status because c37 has common feedback. Compare both procedures to exhaustive small cases. Only a zero count on both sides excludes all schedules for that cell. If an unequal-difference path survives, test the fixed multiplicative ratio along surviving paths. A surviving relaxation or an unfinished computation earns no exclusion.

### Follow-up 8 — How much timing disagreement could evade the test?

Allow different numbers of PM calls across the two panels **only on the fork**, keeping the original common state just before c25 and the original draw cadence from c38. For mul solve for the least absolute difference in total extra advances after c25..37 required to merge by c38. Prove the order, compare full baby-step/giant-step with a coprime-factor reconstruction and verify by powering. For add and addG allow exactly one extra PM advance in one panel immediately after any single feedback c25..37. In all 26 placements per stream count legal common split states giving an exact c38 merger. Check all corresponding named stops (unchanged cadence through c24). Verify by independently reversing each panel from the merger and literal replay of all constraints through c49, with exhaustive tiny primes. Report counts only. This tests where the common-clock assumption matters. A merger removes the offset contradiction, without certifying a whole cipher or locating a key.

### Follow-up 9 — Let the second key choose how a glyph feeds back

Fix B=D9 or D. Allow a shared arbitrary schedule over **four** feedback codes independently at every time (label, full slot, linear index after deletion, cyclic index after deletion, all +1). The additive family may also switch between add and addG every event. Keep mul as its own family. Hold the original common cadence. This extends the second key into feedback without fitting any key. For c25..37 compare two meet-in-the-middle splits for the count of exact mergers. Count code choices with multiplicity even when they alias. For additive, the suffix displacement bound from Follow-up 1 is invariant. For mul enumerate all nonzero difference paths over the 11 later choices, forward and backward, under each band. Use literal exhaustive tiny branch and schedule controls. Zero on both merger and unequal paths excludes every schedule in that family. Otherwise leave the relaxation open. Also include the narrower label / full-slot choice only, treating add and addG switches identically. No mixed addition/multiplication claim.

### Follow-up 10 — How much ciphertext memory would delay the contradiction?

Use Follow-up 2's complete c38..49 distributions under the original laws. Allow f to use the previous h glyphs, h=1..13, with the same input passage. At c37+h and later all h predecessors coincide. For each h count legal common starts satisfying the remaining suffix equalities. Require no agreement if h=13. Recover the shortest h with nonzero count. Verify the suffix counts independently from the c49 end using the signed-difference parameter for mul and exact endpoint intervals for addition. Report only necessary compatibility. A longer history could remove the contradiction even though the forced shared row at h=1 fails.

### Follow-up 11 — Can many scattered opening letters survive independent starts?

Follow-up 6 bounds contiguous copies, and total agreements only under the additional short-run assumption. Remove that assumption. Conditional on the c38 merger required by the 13-copy, count the full joint distribution of the number of opening agreements (c2..24 or c3..24) and short-run agreements (c30..32) under multiplication. Parameterize by a common c38 draw and traverse all nonzero histories by sign symmetry. Independently start from the necessarily related pair at c2, enumerate by first successful site as in Follow-up 2, and compare exact counts. Reconcile longest runs and the three-hit slice with Follow-up 6. Compare to exhaustive tiny cases. For additive use the fixed differences already computed. The strongest conclusion is a minimum number of differing aligned letters, even with separate starts. This is a decision calculation, with no selected states or inferred letter names.

### Follow-up 12 — Positive controls for the full 13-copy implication

Use **synthetic data only**. Go beyond the state-only merger controls and the changed-letter bilingual pairs by forging actual 13-glyph copies from shared English and Finnish text. On fresh paired excerpts use the earlier equal-polynomial and product constructions for the fork. Also deliberately realize the asynchronous additive exception with a single extra advance and unequal earlier draws. Set a shared row by clock and predecessor, injective in the letter, where two constraints in one row must agree. Require legal no-double outputs, a genuine split at c25, different c36, common suffix text and ciphertext c37..49, equality of draws throughout c38..49, and independent forward/inverse replay. Use both codes, both signs, both decks and both quantizers. As a negative test, remove the extra advance while keeping the same starting state and supplied rows and check whether merger at c38 is lost on the prescribed wires. No actual-input key or chart construction.

### Follow-up 13 — Can an output-triggered extra call reach a merger from a named stop?

Expand the proposed single/pair trigger test to all trigger subsets. Fix the three original stops, c1 and c3, the two original codes and all three original updates. After an emitted glyph in a shared subset of labels 0..82, advance the post-feedback state once more before the next event. Apply this same subset throughout, including the opening. The known wires have 20 or 19 distinct prefix labels, 19 fork labels through c37, three in common, and two additional labels in c38..48. Test every subset on these 38 or 37 relevant labels. Ignore c49's extra advance because it cannot change the comparison or create a zero. The other bits multiply counts by a power of two. By Follow-up 7 a copy still requires a c38 merger since the later common gaps are 1..2. For mul use the minimum phase gap of Follow-up 8. For addition join prefix states to affine fork merger conditions with matching trigger bits. Independently solve the fork backward and replay legal joins, including every zero fault through c49. Count assignments by number of active triggers without publishing any trigger or resulting state. Test on literal exhaustive small alphabets including exact mergers. Zero excludes that stop, nonzero is compatibility only. This asks for no fitted key, unknown starting state, or reading.

### Follow-up 14 — Can the trigger exception support both runs?

After the positive additive counts, fix a second enumeration of the same 24 settings with raw-label masks, unscaled updates, backward prefix weights and a separately computed fork equation. Compare each histogram with Follow-up 13, and also require equal offsets at c30..32 as necessary for copying the four-symbol c29..32 alongside c37..49. Count legal schedules by initial length of short-run agreement under R and mod, no state or trigger outputs. Verify on exhaustive small cases. For context run the same decision on two fresh shared relabellings of all 83 glyphs in the bodies (Python Random(707), keep c0 outside, preserve every aligned equality and repeat, reject a boundary double), with B, frames, stops and menu fixed. These are illustrative controls for overflexibility, not a significance test. No evidence claim for mere compatibility. Zero after imposing both copies excludes that conjunction only.

## What was run

Run `python3 -B scripts/work/W707/verify.py` for a fast consistency check of the saved counts. To independently reproduce the central contradiction without the two long enumerations, build just `difference` and run `difference.py` as below. The later tests are separate variations. Combining their freedoms is outside the results unless explicitly tested. Runtimes below are elapsed counter times, with some overlap between programs.

Scripts are in `scripts/work/W707/`. From the repository root with Python 3.9.6 (standard library) and Apple clang++ 21, run the following. Build products are disposable in `generated/work_W707/`. One process per program, at most two heavy programs concurrently.

```sh
d=scripts/work/W707
sh "$d/build.sh" forward reverse difference masks sparse radius short conditioned stride switches history trade triggers join
python3 -B "$d/controls.py"
python3 -B "$d/screen.py"
python3 -B "$d/difference.py"
python3 -B "$d/masks.py"
python3 -B "$d/radius.py"
python3 -B "$d/ranks.py"
python3 -B "$d/openings.py"
python3 -B "$d/conditioned.py"
python3 -B "$d/stride.py"
python3 -B "$d/phase.py"
python3 -B "$d/switches.py"
python3 -B "$d/history.py"
python3 -B "$d/trade.py" trade
python3 -B "$d/trade.py" sparse
python3 -B "$d/trade.py" compare
python3 -B "$d/copies.py"
python3 -B "$d/triggers.py"
python3 -B "$d/join.py"
python3 -B "$d/verify.py"
```

**Why the row disappears.** Let b be the inverse deck and g the preceding glyph. The observed list index is b[c]−1 if b[g]<b[c], otherwise b[c]. At each of c38..49 both panels have the same g and c. For an identical letter they must subtract the same f from this common index. Either shared sign is invertible modulo 82, and both offsets lie in 0..81, so the two offsets must be equal as integers. Neither the row nor the deck order needs to be inferred. No comparison at c37 uses that implication.

**Forward.** For a split state s, write each draw as As+C mod p. Advance both coefficients by G, then update the constant by z or Gz for addition, or multiply both by z. All slopes are nonzero. At any earlier update, the root of the affine state eliminates at most one split state per panel. `forward.cpp` walks s=1..p−1 by adding the two c38 slopes, intersects the bin hits with the complement of the early roots, then evaluates the later affine expressions. Each subsequent zero draw means the previous event faulted. It separately checks the state after c49.

**Reverse.** For addition, W1's draw differs from E1's by a fixed shift. For multiplication the ratio is fixed. Derive these by a literal walk from the same trial state. `reverse.cpp` walks E1 draws 1..p−1 at c38 using these relations, R boundaries ceil((2k−1)p/162) and divisibility of the signed difference by 82. On hits it reverses each update on each panel, checking all intermediate states and the common nonzero start. It then steps literally forward from c38. The E1 affine permutation covers every split state exactly once, except that a zero E1 draw was already illegal. Trials used to compute a shift are formal field computations, never accepted in place of fault checks. All native products fit signed 64 bits.

## Results

**Source and controls.** All 1,036 labels agree across JSON and independently reconstructed CSV. No doubles. c0 is 50 versus 80. The bodies agree at c1..24 and split at c25 (80 versus 29). The c36 pair is 26 versus 20. Both read **14 21 70 47 44 48 42 19 48 13 47 19 49** at c37..49, then 72 versus 44 at c50. The other interior agreement is 81 21 19 0 at c29..32. Swap-pop and W699's descending swaps reproduce W671's deck and W688's three stops. [Inputs and named traces](../../results/work/W707/inputs.json).

* [Controls](../../results/work/W707/controls.json) took 34.32 s. At primes 89, 127, 257, 1009 and 8191 both routes agree with literal stepping on 240 cases, 464,064 starts and 8,424 counters per route. There were 2,141 early and 2,009 late faults. Requiring legality through the last step discarded 2,924 prefix hits across endpoints and rules.
* Two distinct 12-symbol blocks with the same base-G polynomial value merge under both additive laws. A reversed block merges under multiplication. Full-size direct checks also caught 50 deliberately placed zeros, verified both sides of 81 rounding boundaries and 1,743 update cases, and found unequal draws 50,421 and 1,428,595 that agree under **both** quantizers.
* 2,304 pairs per language used a shared shifted alphabet row depending on clock and predecessor, both signs, and one changed character at c25. At c1 the row forces list index zero below both deleted external cards, avoiding W699's spurious split. All 737,280 events passed supplied-text inverse checks. Of 129,024 common suffix events per language, 127,083 EN and 127,062 FI had different offsets. An equal output despite different offsets occurred 1,520 and 1,529 times. Equal predecessor **and** equal output occurred 16 and 23 times, always with equal offsets. This explains why c37 is free.

### Primary census

Both traversals agree on every count. Each uses 2,147,483,646 parameters per stream for nine streams, evaluating both quantizers together. Forward took 308.06 s, reverse 433.29 s. Under each additive update 50 distinct starts fault, two per event, leaving 2,147,483,596 legal. Multiplication has no faults. Legality through each endpoint and through c49 give the same prefix counts here. [Complete counts and first faults](../../results/work/W707/census.json).

Each column requires every agreement from c38 through its endpoint. The first row groups 3 feedback codes × 2 additive updates × 2 extractors. “Label” covers either deck.

| Update and code | Offset | c38 | c39 | c40 | c41 | c42 | c43..49, each | First empty |
|---|---|---:|---:|---:|---:|---:|---:|---|
| add or addG, all | both | 0 | 0 | 0 | 0 | 0 | 0 | c38 |
| mul, label | R | 26,348,598 | 323,388 | 3,988 | 76 | 2 | 0 | c43 |
| mul, label | mod | 26,188,826 | 319,352 | 3,886 | 46 | 0 | 0 | c42 |
| mul, D9 slot | R | 26,348,492 | 323,284 | 3,962 | 42 | 0 | 0 | c42 |
| mul, D9 slot | mod | 26,188,866 | 319,416 | 3,930 | 32 | 0 | 0 | c42 |
| mul, D slot | R | 26,348,488 | 323,282 | 3,962 | 42 | 2 | 0 | c43 |
| mul, D slot | mod | 26,188,848 | 319,234 | 3,870 | 48 | 0 | 0 | c42 |

**Named starts.** D9 at 1,465,118,639, D at 278,659,395 and D plus singleton at 1,914,101,305 each give 24/24 contradictions at c38 (12 each for c1 and c3). The 36 pre-c25 states from the public stops are distinct, with the two offset rules sharing each. No zero fault. Only 22/72 have even one agreement anywhere at c38..49, maximum two. The input receipt gives the deterministic prefix advances, first failures and all agreeing sites. No output text was produced.

### Follow-up 1 — The six-event obstruction

Let Δ be W1's draw minus E1's, modulo p. On equal emitted glyphs the next Δ is GΔ for either additive law, GzΔ for mul. Common additive terms cancel. Equal R values imply absolute difference <p/81. Equal residues imply ordinary difference 82k with |k|≤26,188,824. In the latter case track Δ/82 in the field. Thus for either rule a nonzero centered displacement must stay inside a known band. Starting with both signs, `difference.cpp` uses modular multiplication and separately enumerates first-step intervals |ax−qp|≤B for positive x, checking later cumulative products. All 180 tiny cases and 14,660 equal-bin pairs pass. [Counts and state relations](../../results/work/W707/difference.json), 3.10 s.

| Slope after the draw | Offset | c38 | c39 | c40 | c41 | c42 | c43 |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | R | 53,024,286 | 1,309,282 | 32,336 | 796 | 20 | 0 |
| 1 | mod | 52,377,648 | 1,274,614 | 31,026 | 746 | 18 | 0 |
| Label or D9 multiplier | R | 53,024,286 | 1,309,138 | 32,328 | 804 | 18 | 0 |
| Label or D9 multiplier | mod | 52,377,648 | 1,277,586 | 31,162 | 766 | 14 | 0 |
| D multiplier | R | 53,024,286 | 1,309,196 | 32,354 | 786 | 12 | 0 |
| D multiplier | mod | 52,377,648 | 1,277,482 | 31,050 | 750 | 12 | 0 |

These counts describe necessary bounds on differences. Some surviving differences may have no legal draw pair. Six equal offsets require the states to have merged by c38. Under common starts, the c38 W1−E1 shifts for add are 143,699,231 (label), 1,401,771,436 (D9), 1,227,081,862 (D). Multiplying these by **any** constant nonzero field element keeps them nonzero, even allowing a shared clock-only translation at every update. This includes addG. The corresponding W1/E1 ratios for mul are 1,643,292,384, 1,381,928,992 and 2,088,009,331. None is one. This yields a second proof independent of the full-state counts.

### Follow-up 2 — Partial text copies

Even a scattered copy has a hard limit. Across c38..49 at most **six of twelve** offsets can agree. Across both interiors c30..32 and c38..49 the maximum stays **six of fifteen**. At least six and nine aligned letters, respectively, must differ. This is a lower bound on differences with no assumption that distinct letters have distinct ranks.

| Stream | Most matches in 12, R / mod | Most in 15, R / mod | Longest in 12, R / mod |
|---|---:|---:|---:|
| Label add | 1 / 0 | 1 / 0 | 1 / 0 |
| Label addG | 1 / 0 | 2 / 0 | 1 / 0 |
| D9 add or addG | 0 / 1 | 0 / 1 | 0 / 1 |
| D add | 1 / 0 | 1 / 0 | 1 / 0 |
| D addG | 2 / 0 | 2 / 0 | 1 / 0 |
| All three mul streams | 6 / 6 | 6 / 6 | 5 / 5 |

[All agreement masks](../../results/work/W707/masks.json) use c30..32 then c38..49 in chronological order, 1 for agreement. For mul just 2–10 starts per cell reach six in twelve. No start has a six-event subrun anywhere in those twelve. `masks.cpp` uses the nonzero draws' negation symmetry for mul. Negation complements R to 81 and preserves residue equality. In `sparse.cpp`, the first matching site with unequal coefficients fixes a short signed difference, hence the history up to sign. Count each pair of signs once there, testing all other sites. For addition intersect the exact allowed bins at the at most two viable sites per cell, using integer floor sums for the affine image of one interval inside the other and subtracting fault roots. The routes give identical frequencies. Controls cover 144 tiny cases and 102,528 starts. Total counter time 1,399.60 s.

### Follow-up 3 — Binning robustness

The widest spread for an output among W688's eight width-82 rules is **39,121,777**, from independently computed endpoints using `census.cut` and `other_cut`. For each unequal-state path, take its largest circular distance over c38..49, optionally scoring a site as zero when a common mod step could explain that difference. Minimize over signed nonzero initial differences. The forward scan lowers its cutoff whenever it finds a smaller maximum. The reverse pass uses cumulative inverse products to count both ties and anything strictly better. There were two signed ties per minimum and no smaller reverse result. 144 exhaustive tiny checks passed. [Radius results](../../results/work/W707/radius.json), 73.21 s.

| Feedback | Smallest required span | Allow shared mod steps too |
|---|---:|---:|
| Either additive update | 163,802,929 | 163,802,929 |
| mul, label or D9 | 163,927,116 | 157,896,836 |
| mul, D | 212,940,569 | 170,687,190 |

Even the smallest necessary span exceeds four times the envelope. This includes switching rounding rules with the clock. It does not cover one panel taking a residue while the other rounds at that same event.

### Follow-up 4 — Intermediate stops and shortened-list feedback

All **1,332** cells (74 stops × 3 rank codes × 3 updates × 2 extractors) contradict a common passage. These include the baseline slot cases. The 74 stops yield 73 distinct decks. The 222 code pairs reduce to 115 distinct z traces and 73 distinct (add shift, mul ratio) pairs. At c37, 74 traces before deduplication feed different z values. The checks include these differences. Across 46 distinct slope lists including additive × 2 extractors, 78 first empty at c43 and 14 at c44. [Ranks, index checks and counts](../../results/work/W707/ranks.json), 33.05 s in the difference counter.

### Follow-ups 5 and 6 — Separate starts

In either frame, **any eight consecutive common opening letters** within the tested interval force common states by the split. The sufficient lengths from the unconditioned bands are 6 additive, 7 mul label or D9, 8 mul D. This uses all possible starts c2..24 in frame c1, c3..24 in frame c3. Forcing equality anywhere in that interval preserves it to c25. The direct/interval passes cover 168 distinct inputs in 65.61 s.

Now impose the c38 merger required by the 13-copy. Run the transitions backward algebraically. At c30 the permitted difference for addition already forbids offset equality, while multiplication fixes a W1/E1 ratio different from one. Under mul the numbers of ordered state pairs at c25 passing c30..32 and merging at c38 are below. They count pairs, with no division by the number of possible starts. Counts from opposite endpoints agree, taking 17.57 and 4.58 s. Exhaustive checks cover 144 tiny cases and 4,092,336 ordered pairs. [Opening and short-run counts](../../results/work/W707/openings.json).

| Multiplier | Ratio at c30 | R pairs | mod pairs |
|---|---:|---:|---:|
| Label | 1,104,420,166 | 3,972 | 3,958 |
| D9 | 1,104,420,166 | 3,972 | 3,958 |
| D | 929,429,087 | 3,978 | 3,902 |

A late merger fixes a relation in the opening too. Under addition a fixed shift leaves **at most one** possible opening offset equality, even before checking zero faults. For mul enumerate every possible four-run by its first displacement. Test the actual pair implied by that displacement and the ratio. Attribute each history to its earliest successful four-run and independently scan from the last displacement, attributing it to the latest. In every code, extractor and frame, the maximum contiguous opening agreement is exactly **five**. Thus six copied opening letters already contradict the late copy even with unrelated starts. If c29..32 is also a copy, the remaining mul histories allow at most four opening matches **in total**. [Conditional checks](../../results/work/W707/conditioned.json), 72 tiny controls and 78.17 s.

### Follow-ups 7 and 8 — A common clock matters

**Arbitrary shared skips.** At each gap, try Gᵏ instead of G with k in 1..m. For m=2,4,8 the 11 gaps c25→c36 have 2,048, 4,194,304 and 8,589,934,592 schedules respectively. None merges. The additive count joins five steps forward with six backward, independently grouping the five gaps across the common middle by their sum. Scaling the differences by G gives the same answer for addG. In mul, the shared powers cancel in the ratio. At c38..49, even allowing **any** of the 8¹¹ schedules, no nonzero signed difference path satisfies the required band under either extractor or any of the four slopes. The forward and reverse branching counts agree. [Stride results](../../results/work/W707/stride.json) include 81,920 tiny schedules and 80 tiny difference cases. The native search took 52.15 s.

**One unshared extra call.** The conclusion changes for addition. An extra advance in just one panel makes the two affine slopes unequal. The linear merger equation has one solution. Cross-multiplying its coefficients with those of all possible zero faults checks legality without extracting a key. Independently deriving the condition backward from c38 and replaying in scaled coordinates agrees. For both additive updates and each of the three codes, **every one of 26 placements admits exactly one legal common split state**, 156/156. **Zero of 624** corresponding named-stop placements merge. This is a counterexample to extending the common-clock contradiction, without explaining why the generator would be in that state.

For multiplication the ratio changes by a power of G. The least absolute excess draw count in one panel needed to cancel it is 708,716,799 (label), 284,724,079 (D9), 704,367,224 (D). The multiplicative order is p−1, verified by division by every prime factor. Baby-step/giant-step agrees with W688's coprime-factor reconstruction and direct powers. [Phase checks](../../results/work/W707/phase.json) include 96 tiny exhaustive additive cases, 70 with a legal merger. Runtime 1.84 s.

### Follow-up 9 — Shared switches

Every schedule still fails if the second key chooses how to number each output. With all four codes there are 8¹³ = 549,755,813,888 additive histories per deck over c25..37, counting add and addG choices, and 4¹³ = 67,108,864 multiplicative histories. The two-code subset gives 67,108,864 and 8,192. These are counts of schedules, including aliases. A chronological join and an independent even/odd factorization give **zero mergers** in each cell. Subsequent additive slopes are fixed. In mul, no nonzero signed path meets either band across c38..49 for any of the 4¹¹ or 2¹¹ remaining transition schedules. Forward and inverse counts agree. [Switch results](../../results/work/W707/switches.json) include 110,976 tiny schedules and 48 tiny path cases. Native runtime 12.15 s.

### Follow-up 10 — Longer glyph history

A rule f depending on **up to seven preceding glyphs** still cannot explain the entire copy under the original timing. With h=8, the last five events c45..49 have equal context, and two starts pass these five tests for D9 mul with R. The other five mul cells first admit starts at h=9 (38–52 starts). D addG with R first admits 476,940,055 at h=12. All remaining additive cells require h=13, where the test asks for no agreements. These are counts of necessary conditions. [Suffix counts](../../results/work/W707/history.json) from c49 backward agree with the masks, with 72 tiny controls, 3.42 s of native work and all 450 prefix and suffix comparisons reconciled.

### Follow-up 11 — Scattered opening agreements

With completely separate starting states but a forced c38 merger, **at most eight** opening offsets can agree anywhere in the 23 eligible opening sites of c1, or in the 22 sites of c3. Thus copying the long passage would require at least 15 differing opening letters in c1 or 14 in c3. This also covers addition by the stronger one-site bound in Follow-up 6.

For mul the columns give the maximum number of matching opening offsets when exactly k of the three c30..32 offsets match. Results are the same in both frames except the marked entry (c1 / c3).

| Multiplier | Offset | k=0 | k=1 | k=2 | k=3 |
|---|---|---:|---:|---:|---:|
| Label | both separately | 7 | 6 | 5 | 4 |
| D9 | R | 7 | 7 | 5 | 3 |
| D9 | mod | 7 | 7 | 5 | 4 / 3 |
| D | R | 8 | 6 | 4 | 3 |
| D | mod | 7 | 7 | 4 | 3 |

In each frame just two D/R histories reach eight. Since every multiplier is invertible, each common c38 draw has exactly one legal pair of histories. [Reverse coefficients from the merger](../../results/work/W707/trade_trade.json) (1,274.98 s) and [first-hit enumeration from the opening](../../results/work/W707/trade_sparse.json) (782.85 s) give identical joint frequencies. Both reproduce the earlier longest-run counts and three-hit slice. The direct method also passed 30 tiny exhaustive cases.

### Follow-up 12 — Positive 13-copy controls

[Supplied synthetic copies](../../results/work/W707/copies.json) verify the full implication with actual letters. For each language, one length-49 text and a donor block provide equal openings, different c25 and equal c37..49. Reuse the forged 12-symbol blocks in 48 synchronous cases per language. In 32 more per language, use fresh synthetic glyph blocks, an extra advance after c37 on the first branch and a synthetic start constructed for a merger. Complete the synthetic letter rows injectively. All 160 pairs split, rejoined for all 13 emissions and passed independent slot-based forward and inverse replay over 15,680 events. In all 64 asynchronous cases, deleting the extra draw broke the state merger on the supplied wires. These manufactured examples took 0.78 s, with no inference about the frequency of such events or the availability of the right start in any actual message.

### Follow-ups 13 and 14 — Glyph-triggered extra draws

A shared table of trigger bits can produce **different** call counts because the fork glyphs differ. At c38..49 the same emitted glyph drives both clocks again. Follow-up 7 forces a merger, and the mul phase gaps in Follow-up 8 are far beyond the 13 possible excess calls, so all 12 named mul settings fail for both extractors.

For addition enumerate the 2¹⁹ fork tables per setting, matching the three bits shared with each possible common prefix table. Join the legal prefix states to the linear condition for a merger, then check both possible settings of each of the two new trigger bits in the tail. Count only the 38 (c1) or 37 (c3) bits that can affect the decision. Each active-domain assignment represents 2⁴⁵ or 2⁴⁶ full tables, respectively. Neither the trigger identities nor the join states were retained.

* All 24 additive settings admit long-run offset matches. There are **1,988** compatible (setting, relevant table) pairs out of 12×2³⁸ + 12×2³⁷ = 4,947,802,324,992. The c1 subtotal is 1,332 (96–168 per setting), c3 is 656 (16–88). The smallest table needs ten active bits among the relevant labels. These pairs count both extractors together because a merger satisfies both. [Forward and inverse checks](../../results/work/W707/triggers.json), 45.56 s, 160 tiny cases and 50,272 small tables.
* Re-indexing by raw labels, expanding the prefix and fork polynomials backward and replaying each join forward reproduces every count by trigger-set size. Of 1,988 pairs, 28 pass c30 with R and 20 with mod. **Zero** pass c30..31 with either, hence no simultaneous copies of c29..32 and c37..49. [Second implementation](../../results/work/W707/join.json), 72 cases and 18,432 exhaustive small tables. The Eye pass took 6.43 s.
* Two shared relabellings preserving all body equalities also admit the long-copy condition in all 24 settings, with 1,836 and 1,852 pairs. Neither admits both copies. These controls took 6.49 s each. A freely chosen trigger table provides no positive attribution here.

## Limits

* The result is conditional on synchronized event labels, one draw per letter in the primary test, the specified state update, shared deterministic f and identical text at the aligned positions being tested. The actual texts are unknown. Matching ciphertext does not assert a copy. The c37 predecessor mismatch matters.
* A common pre-c25 state is a premise. The separate-start results assume a common clock and, when conditioning on c38, require the long copy. One-sided skips, resets, larger memory, letter feedback or other sources of panel-specific changes need separate analysis. A compatible offset sequence alone supplies neither an encoder nor a reading.
* All Eye positions here were already known. The finite counts use no probability model. The nine dealt cards are a control. No Eye plaintext outputs, fitted Eye recovery, key selection or planted recovery gate. No gate credit.

## Next

No further scan within W707. Both traversals exhausted every common nonzero start. The conditional counts also locate where changing the timing defeats this test. Further distinction would need independent evidence about the encoder's timing or which passages share text. If a concrete trigger rule is documented, replay that fixed rule against both runs and the three stops (about five minutes).

WORK_SUMMARY id=W707 verdict=NOTHING readable=no gate=none eye_data=yes minutes=55
