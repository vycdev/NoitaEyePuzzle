# W614 — Gate multiplicative feedback from the previous letter (Codex worker, GPT-6, 2026-12-13T07:25:40Z–2026-12-13T08:31:01Z UTC)

## Result

W614 passed the frozen synthetic gate on all four fresh English and Finnish packets. All 4,108 characters, four coefficient pairs and four initials were exact.
I read all 12 selections before reveal. None of the eight randomly drawn matched controls sustained language.
The initial never enters the cipher. Its recovery here depended on language scoring, with 799 misses in 4,096 extra development draws.
The result qualifies a tool for one separately assigned run. It gives no evidence that the Eyes use this cipher. No Eye data were opened.

## Test as fixed before running

Synthetic G only. Targeted searches of notes/IDEAS.md and data/research-map.json for multiplicative feedback, units modulo 82, plaintext feedback and previous-letter multipliers found feedback precedents but no identical test. [W273](WORK_W273.md) adds two taps. Adapt the [W594](WORK_W594.md) primary protocol and code, replacing its swap, coefficients and W594 namespace. No Eye inputs or historical answers.

- W372 NFC uppercase alphabetic K runos separately from data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt. Train I–XVI, develop XVII–XX and XXI–XXV with salt development, fresh XXVI–XXXVII and XXXVIII–L once per language. W372 rng_for with W614 namespace, fresh secret 256-bit salt after freeze. Draw independent uniform a=1..8, b=0..7 per packet and common h weighted by counts of eligible length-136 starts. Keep key fixed through at most 256 proposals, accept first full support. Sample nonoverlapping same-initial windows by uniform rejection up to 10,000 attempts each in natural order lengths 98,102,117,101,136,123,118,119,113. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed across packet, ≤256 proposals per twin. Exhaustion fails without replacement.
- Chart A–ZÅÄÖ, space then remaining printable ASCII ascending truncated to 82. Initial h=0..28 emits 66, no update. No extra frame. Reset p=0 each payload. At one-based t send (U[(ap+b) mod 40] x + 17t) mod 82 as zero-based index into sorted 0..82 excluding previous wire symbol, then p=x. U lists units mod 82 ascending. Require union 0..82, no adjacent doubles per panel. Remove deletion and clock, multiply by modular inverse, feed decoded letter back. Every stage is bijective conditional on earlier symbols. Every h produces identical wire for fixed tails, so uniqueness is impossible under cipher legality.
- Exhaust 1,856 triples including nonletter decodings against EN26 and FI29. Maximize mean over 1,000 within-body add-one conditional tetragram log probabilities via math.fsum with log(1e-9) outside alphabet. EN first for language ties, lexicographically first key for duplicate best text, abstain for distinct best texts tied, no cutoff. 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
- Before freeze demonstrate full support, common head, malformed rejection, all local inverses, long runs and p=41 for all keys, ties and development recovery in both languages. Enumerate all 82 constants and 82×81 ordered alternating payloads over all 64 pairs. Compare classes by entire multiplier trace and separately by wire, check algebraically, give exact rule identifying every alias. Three ticks suffice from reset for period two. Verify against longer runs.
- Freeze source, model, scoring, budget, controls, inputs and rule before generating fresh cases. Keep answers in evaluator memory, commit digest, shuffle 12 anonymous wires, pass only wire and training counts per isolated child. Seal all selections and read in full before revealing. Readability requires sustained coherent English or Finnish in two bodies continuing through a sentence or several clauses in a third. Preserved starts or fragments alone fail. Replay independently by literal multiplication tables, deletion lists and separate counts. Require ≥3/4 plants with ≥1,007/1,027 correct, exact if unique, certify every residual by exact legal re-encryption of both texts over all nine bodies, no readable twin, no caps or failed checks. Report coefficient aliases and head errors separately. TOOL on pass, no Eye run. Summary readability concerns an Eye reading.

<details>
<summary>Development follow-ups, each specified before execution</summary>

### Follow-up A — Is separation guaranteed on the development books?

For each EN and FI runo XVII–XXV and each possible start admitting a length-98 panel, discard h and test all 4,032 ordered distinct pairs of generating and rival coefficients. Count first unequal letter, first outside FI29 and longest agreeing and alphabetic prefixes up to 97. Also test a sufficient score certificate on every available G length. For true language use actual tetragram costs with planted h, rounded up to millionths. Give either rival language any h and zero cost except on suffix tetragrams containing a nonletter ≥29, each charged floor(−1e6 log(1e−9)). Stop when the lower bound on rival cost exceeds the true cost by >0.01 for the longest available length. Count unresolved comparisons per length and refine those by direct likelihood with free rival h. Any strict margin for every single panel implies coefficient selection for all packets from these runos even ignoring support, head matching and overlap. Does not imply head recovery. Check independently via explicit forward-row inversion versus inverse multiplication, and independent term accumulation. No gate changes.

### Follow-up B — How strong is the inherited null for this particular feedback?

Every unclocked value has the same parity and divisibility by 41 as its source. In particular 0 and 41 are key-independent synchronizing symbols. On all four development texts under every pair giving full support, enumerate directed Euler alternatives on [24,end) fixing endpoints. Compute the largest packet wire Hamming distance possible (i) preserving the entire four-class sequence (0,41,other even,other odd) and (ii) giving all letters <29 under a common coefficient pair. In (ii) use all 64 pairs including rivals, eliminating only those already invalid on fixed prefix. Search via DFS on distinct remaining edge multiplicities with independent check by traversing lists of individual edge copies with canonical duplicate order. Cross-check tiny cases by explicit permutations. Sum panel maxima for fixed key, take best over keys. Count cases admitting distance ≥199 and compare to ordinary development twins, including a lower bound on plaintext errors under any key by mismatched classes. Cap 2 million nodes per panel and hypothesis per implementation. Mark caps UNKNOWN. A positive under either test need not be readable. No change to G.

### Follow-up B2 — Can any eligible matched control preserve ≥98% of its parent?

Allow arbitrary decoded symbols, not just letters. Reject rival pairs only by counting actual forced errors at fixed cells 1..24. For the generating pair, d plaintext errors affect ≤2d unclocked emissions. At the next tick the deleted-symbol rank can still differ on wire, but equal clocked indices force the two wire symbols to be within one of each other. A second consecutive tick of equal indices can then differ only if the original wire moved by one. Test the bound 4d plus the number of unit wire steps on mutable cells for all 256 encodings. Also independently maximize distance for ≤20 errors in a relaxation using a DP tracking whether the previous letter was wrong and the interval of possible previous alternative wire values, permitting an arbitrary emission whenever the letter or predecessor differs and enforcing exact deletion otherwise. Ignore Euler counts, endpoints except fixed prefix, and support. Validate on small exhaustive examples. If every rival has >20 prefix errors and each generating-key bound is <199 the near-copy control is impossible on those packets. Check d=0..50 to give a stronger lower bound on required errors.

### Follow-up C — Does alphabet and full support identify the coefficients in principle?

For each of 2,016 unordered coefficient pairs and EN26, FI29 separately, seek a single full-support packet with two entirely alphabetic decodings at the maximum possible tail distance. Upper bound 1,018 if b differs, 1,009 if b agrees since the first tick in every panel then coincides. Construct paths on the product of previous letters using common unclocked emissions, requiring a difference at every permitted tick. Use backward reachability to retain completable paths and choose uniformly among eligible outgoing moves with W372 rng_for('W614','extreme',alphabet size,pair indices) up to 64 packets. Verify both codecs, alphabet, support, distances, resets and independent wire replay. Exhausted reachability disproves attaining this bound, a support miss remains UNKNOWN. For all pairs also seek the opposite extreme of exactly one tail error using zero padding and a shortest differing prefix followed by zeros. Try all 1- and 2-letter prefixes, then insertion at every offset in a length-136 panel, leaving other panels all zeros. Test whether all-zero tails alone meet support. This is a feasibility study, no plausibility or natural-language claim. Save compact deterministic witnesses or hashes with reconstruction.

### Follow-up D — What if the payload starts mid-passage?

On every nonempty substring of development runos compare unclocked emissions with correct alignment and unknown incoming letters on both sides. For each distinct ordered pair allow any entering letters from FI29 and any rival text in FI29. Also test known text (both sides must decode the same letters) and reset entry (both p=0). Find longest feasible lengths and starts, count lengths ≥25, 34 and 97 by counting starts admitting each length, include end-censored starts. Use backward dynamic programming of longest suffix by rival previous letter. After the first tick the true previous letter is known, so a first output intersection suffices. Independently validate maxima and counts via forward sets of reachable states, with tiny direct checks. Reproduce A's exact reset histograms at eligible starts. Compare to the relaxed experiment granting the first decoded rival letter freely (drop one emission constraint), so failure there also handles arbitrary incoming states. No score or gate changes.

### Follow-up E — How many edits bridge the gap from verse to an ambiguous alphabetic packet?

For each of four development sources and 64 generating pairs, minimize payload substitutions needed so that a different coefficient pair also decodes every payload letter inside FI29. Edited true letters must remain in source alphabet EN26 or FI29. Use one rival across panels. Keep h fixed, allow edited text to leave K, relax support in minimization but verify support on optimal witnesses. This is a question about defeating alphabet filtering, not the scorer. For each pair of previous letters, list every allowed next pair with equal emission. Use shortest paths through these layers, unit cost for changing the source. Derive and verify lower bounds by independently testing local segments with arbitrary entering states if needed. Cross-check optimum by reverse recursion, brute force on short strings and replay of all best witnesses. Also compare the stricter case where both decodings are the same payload. For both tests report per-source minimum and range across generating keys, check the 20-error budget and flag any support gaps. Limit 1,200 CPU seconds per native traversal, unfinished cases UNKNOWN.

### Follow-up F — Does a key win even without language?

Because Euler twins normally break the four-class invariant, add a separate development-only control that preserves it exactly. For each of the four development draws, keep the first 25 symbols per panel, including h. Uniformly permute the remaining plaintext within each panel separately among nonzero even and odd slots, fixing A. Re-encode under the same key. Require full support, ≥199 changed wire symbols and ≥199 changed plaintext symbols, at most 256 proposals, W372 rng_for('W614','class',case index). This preserves the complete invariant trace, exact opening, alphabet and per-panel letter counts but drops Euler counts. Run the entire selector, independently replay and read all four. Compare coefficient wins and scores against originals and inherited controls. If all recover the pair but none is readable this directly illustrates the distinction between coefficient recovery and evidence for language. Also verify the rational and CRT certificate on all 12 development tickets and all four class controls before freeze. No tuning.

### Follow-up H — How much uncertainty remains at the free initial?

Conditional on A's development score certificate passing both implementations, generate 1,024 further development draws per band using the same sampler and coefficient law with salt head-0 through head-1023. Count exhaustion without replacement. On full packets compare all 29 heads and both languages at the planted coefficients, retaining the exact G score and ties. Independently compare within-language opening products by exact rational arithmetic, checking full cross-language optima by exact products. Replay any head errors by both keys and verify full selector on first exact and first miss per band if present. Compare exact, nine-error, abstention and language choice counts to guessing the single most frequent eligible h per band. This measures the selector under the specified source, not a population test or fresh credit. Without A the result is conditional on supplied coefficients.

### Follow-up I — How exceptional are the alphabetic aliases?

C shows existence, A covers development verse. To separate language effects from alphabet alone, count for each ordered pair the exact number of independent uniform EN26 or FI29 payload strings whose rival stays FI29. Use the nine reset lengths, free initial omitted. Count paths of multiplier ratios by integer DP, multiply the nine counts, and divide by n^1018. Also count same-text paths. For each fixed generating key sum over all 63 rivals as a union bound, record the largest such bound, strongest individual rival, and lower bound from just that rival. Replay counts independently via reversed transitions, check tiny cases directly. These are exact artificial source calculations, no inference on the puzzle or gate nulls.

To handle the support filter, deterministically bound missing any particular wire rank for uniform source. Generate independent payloads per panel. For target v≠66, at a tick from wire u the rank v demands unclocked value (v−[v>u]−17t) mod 82. When both adjacent choices are available whatever the current previous letter, omission is unlikely. More generally use a two-step bound. Given arbitrary entering letter and wire side of v, count at least how many of the n² two-letter inputs hit v. Propagate the minimum over disjoint blocks, use the better of odd and even block origins or a longer exact recursion carrying (previous letter, side) if needed. Union-bound over 82 targets. If this gives no positive support lower bound, report only the unconditional counts unless a sharper exact support bound is independently checked. Cross-check side transitions against explicit wire labels. No changes to G.

### Follow-up J — Could a partially nonalphabetic rival win after only 20 source substitutions?

E requires no nonletters. The selector does not. On all 256 sources × generating keys, test a sufficient score margin against every other pair for arbitrary changes to up to 20 payload letters within the source alphabet. Keep h fixed on input, free on selection. Partition each panel's payload successively into blocks of 8, 12, 16, 20, 24 or 32 (last block may be short). Grant a rival any decoded first symbol at each block, even a nonletter. Within an unedited block the remaining unclocked values depend only on this block's true letters. Minimize the number of within-block tetragrams containing a nonletter over 82 possible first values. Discard the d biggest block contributions to allow d edits, taking the strongest valid bound over partitions. Charge only the remaining forced nonletter terms. Bound true cost by planted cost plus 4d times the worst training conditional cost for an in-palette tetragram. Check signs with conservative rounding and 0.01 clearance. Verify minima independently via backward costs on decoded letters or multiplier classes. Report per-source worst certified radius, capping at 30, and any indeterminate cases. This tests pair separation only, with no request to correct corrupted text.

### Follow-up K — Can an eligible shuffle retain whole panels?

A large total distance does not require each panel to change. On the four original development parents count distinct Euler paths in each suffix graph fixing endpoints, by last-exit trees and factorials of outgoing orders divided by repeated-edge permutations. Cross-check by independent elimination and tiny permutation enumeration. Before conditioning on distance, compute the exact probability of ≥3 unchanged panels under independent uniform trails. Give an upper bound after conditioning by proving sufficient acceptance probability, using exact prefix-match counts or disjoint constructive events. Include exclusion of the first twin in the second draw. Also seek the largest number of panels one could preserve deliberately. Bound possible distances by mutable lengths and forced positions from forward/backward paths in the edge graph. For panels still needed, maximize distance with edge DFS and pruning (≤5 million nodes per panel, no optimality claim at cap). Construct one eligible example per parent preserving as many panels as certified, check match constraints, run the complete selector and read the selected text. Separate these deliberately constructed development examples from G's eight random fresh controls. They can challenge the interpretation of a pass but cannot change the gate rule.

### Follow-up K implementation choice before distance search

The unconditional retention probability is below 2×10⁻²¹ on each parent. For a lower bound on acceptance, enumerate a disjoint prefix family per panel. Stop a branch when there are at least 23 mismatched cells, or earlier if the remaining graph forces that many. Every completion then qualifies locally. Count completions by the same last-exit determinant, summing only disjoint prefixes. Stop after a certified 10% of all trails or 100,000 prefix nodes per panel, using whatever lower bound is obtained. A product event forces ≥207 changes, so even modest panel probabilities can give a useful upper bound after conditioning. For the deliberate witnesses, try the fewest panels first. If two cannot attain 199 and three particular paths already do, there is no need to maximize their distances. A cap cannot exclude a two-panel solution.

### Follow-up K2 — Exact retention of shorter passages

K's deliberate examples leave seven panels intact. On the same four development parents, count by last-exit determinants how many suffix trails leave the first 40, 50, 64, 80 or all cells of each panel unchanged. For exact plaintext prefix retention check every generating/rival encoding of the first 25 cells, because changing the selected pair could change the wire requirement. Bound the chance ≥3 original prefixes remain on one control before distance conditioning, then after. This is a retention question, not a probability of readability. To tighten and check K's conditioning denominator, compute disjoint prefix masses with a different lower bound on distance. Add to prefix mismatches the positive excess of remaining target vertex counts over original remaining positions. At each prefix split on largest mass first, counting completions by reverse last-exits. With 100,000 splits per panel or once ≥90% mass certifies 23 or more changes, convolve the panel lower-bound histograms at distance 199. Validate by conserving counts across every split, tiny exhaustive distances and the independent full counts from K. No empirical p-values or gate changes.

### Follow-up L — Blind constant and alternating aliases

The original trace census fixes the same input on both sides. Now let the rival choose different letters. In EN26, FI29 and the full 82-symbol chart, group every triple of (coefficient pair, x, y) by first three unclocked emissions on xyxy… from reset. Compare constants alone, ordered alternating alone and the union, with h factored out. Count classes and settings admitting distinct letters versus merely different keys. Also report full-support classes when the same pattern restarts on every panel, including constant versus alternating collisions. Check the three-tick criterion independently by inverting the marker and cycle, validating the repeated third symbol and subsequent cycle. Re-encrypt maximal examples. Give a general test for all such collisions. No language interpretation or choice of settings.

### Follow-up L2 — Why does support remove so many periodic aliases?

For the same repeated pattern across panels, classify all 82³ unrestricted three-tick signatures (z₁,z₂,z₃) followed by z₂,z₃ repeated, without assuming these come from a coefficient pair. Compare exact support on the 136-cell wire to an independent cycle formula. The two parity steps between successive clocked ranks sum to 34 mod 82, so at least one is nonzero and the rank pattern cycles in 82 ticks. If consecutive clocked ranks differ, the current lift bit is one iff the rank rose. On equality toggle the previous bit. Enumerate the stationary cycle's missing set from these comparisons, supplement it with 66 and transient cells, and test coverage. Count signatures passing and necessary relationships between z₂ and z₃, then intersect with L. Explicitly list all supported EN26 and FI29 text ambiguities with their keys, and cross-check at every natural length. This concerns repeated packets only.

### Follow-up L3 — Independent periodic panels under shared coefficients

L2 forces the same payload pattern everywhere. Allow different x,y on the nine panels, under the same coefficient pair, with a different shared pair and possibly different patterns on the rival side. For EN26 and FI29, constants only, strict alternation only, or either, compute for each of the 2,016 unordered pairs whether both decodings are possible under full support and the largest attainable payload distance. Do this by intersecting the three-tick classes of L, forming support masks of the 83 wire symbols. Each signature's mask is independent of panel length by L2. Each option changes odd, even, both or neither phase of the payload. Remove dominated masks within each phase category. Seek a cover in ≤9 panels maximizing distance, with exact finite search up to two million states per key pair, unresolved caps UNKNOWN. Check maximal witnesses under both encoders and verify bounds independently by counting phase changes and testing whether fewer suboptimal panels could cover the missing ranks. Record key pairs without any shared text, with only identical decodings, or with different decodings, and separate alphabet-only from full-support effects. No language interpretation.

### Follow-up H2 — Can exact development texts still make G abstain?

A proves pair selection, while H observed no abstentions. Test exact, legal but deliberately shared openings within K development bands. Enumerate repeated first tetragrams at starts admitting 136 letters. For every motif occurring at least nine times in disjoint length-136 intervals (earliest-finish greedy), take the first nine such intervals and truncate to G lengths. Try the 64 pairs for support, retaining first supported. Given the A certificate, score both languages and all heads. Count exact hits, wrong heads and distinct-text best ties. Compare to exact rational opening products, verify the full selector on first abstention, first wrong and first exact per band. If no abstention in a band, also test two motifs with the same initial, first eight legal nonoverlapping occurrences of one plus first nonoverlapping occurrence of a second, up to 100,000 ordered pairs in lexicographic order, stopping at first actual abstention. Prefilter by exact within-language best ties in either language, then verify both languages with G and full support. Misses are restricted to this witness search. These are possible inputs, not new random trials.

### Follow-up H3 — Free head in the cipher versus identifiability within K

Without changing the selector or gate, test whether the same nine recovered payloads can arise at different starting letters in legal development windows. Compare within each development band and across all four bands. For every unordered pair of (band, head) with different heads, enumerate duplicate suffixes of length 97 and 135. A legal pair of packets needs at least one 135 match and nine disjoint 97 matches on each side under the same head pair. Count by exact strings and independently via suffix sorting with adjacent-prefix extension. If these necessary tests pass, seek two full disjoint schedules with all nine G lengths by backtracking longest first (one million nodes per head pair), then test wire support at all 64 coefficients. A miss at cap is UNKNOWN. This checks corpus-level ambiguity conditional on recovered coefficients and known source pool. Do not look up fresh windows or change the 29-head rule.

### Follow-up A2 — Shortest guaranteed joint prefix for actual development framing

A treats a single panel and ignores the shared initial. For each development band, maximize k over distinct ordered coefficient pairs and legal draws such that the rival decodes (i) identical or (ii) FI29 letters throughout ticks 1..k of every panel, with the original h. Ignore selection scores for this diagnostic. Compute lengths at every start admitting 98 characters. For a fixed head and coefficient comparison, nine disjoint length-98 windows are necessary. Bound k by greedy packing these shortest windows, checked by a separate interval recurrence or a covering by ≤8 points at k+1. For the upper-bound contenders attempt actual assignment of G lengths by subset DP (earliest finish dominates). If a spanning assignment exists, test support with physical replay, stopping at first full witness. If no assignment exists, decrease the upper bound. If a candidate assignment misses support, try alternate tie orders at most 64 times per comparison and retain any unresolved gap. Report maximum simultaneous rival prefixes and a tight guaranteed cutoff only on matching bounds. Verify witnesses with the literal tables and independent aggregate checks against A.

### Follow-up M — Can local damage disappear before the next panel?

The unit map fixes 0 and 41. For all 256 development source/key encodings try every replacement of one noninitial wire cell preserving the no-double condition, and independently the same replacement of its unclocked value alone (so the following rank does not change). Keep only full-support wires for the main counts. Decode with the known generating pair. After the last affected unclocked value, count immediate synchronization, later synchronization by 0/41, later synchronization by an index collision, or no return of equal multiplier indices before reset. Count FI29 survivors and errors ≤20. Include the longest differing span. Verify by a second trajectory using ratios or table indices and a complete direct packet reconstruction for every longest example retained per band. Compare with a frozen multiplier (no later propagation). For each key also ask whether there exists a nonmerging cycle on two different multiplier indices while both subsequent decodings stay in FI29. Require reachability from one changed unclocked value with common preceding state, check witnesses by physical replay. This concerns propagation under a supplied key, with no error correction or fitting.

### Follow-up M2 — Synchronization on long runs and alternation

For every pair and ordered pattern (x,y) in the full chart, including constants, inject a wrong incoming state in the middle of an established run. Feed the true two-periodic unclocked outputs from previous y and then x to all 82 possible predecessor letters using the same coefficients. Determine exactly which patterns synchronize every possible entering state to the true next multiplier and after how many ticks, separately for constants, patterns using 0 or 41 and the remaining alternating ones. Also compute with x,y and incoming states restricted to FI29 but allow the later decoded path to leave that alphabet. Decide by finite iteration on the set of occupied coefficient indices. Independently follow each individual trajectory to equality or repeated (phase,index), checking worst finite delay and persistent failures. Finally, for an arbitrary nonzero unclocked rank repeated forever (excluding 41), test the analogous synchronization from all 82 inputs by functional graph iteration. This distinguishes constant letters from constant emissions.

### Follow-up M3 — Is there any short synchronizer without 0 or 41?

M2 finds 520 synchronizing nontrivial constant emissions and many periodic failures. For each coefficient pair, find the shortest word of unclocked emissions avoiding 0 and 41 such that all incoming predecessor letters give the same next multiplier index (the index may depend on the pair). Require length minimal by breadth-first search of image subsets. Independently search backward by preimages of singletons, or meet forward images and backward subsets if cheaper. Replay every witness from all 82 predecessor letters and classify whether it can be produced by a true FI29 path from at least one FI29 predecessor. Stop at depth 12 or two million distinct subsets per key per direction, marking any unfinished minimum UNKNOWN. The comparison is key-specific and does not change G. Explain equal aggregate counts for constant emissions and constant letters in M2.

### Follow-up M3 check — Restrict backward search to possible images

If the separate subset searches differ or cap, independently verify shortest distances by backward search restricted after the first symbol. Every nontrivial output leaves one of the known first-step image sets or a subset thereof. Intersect each suffix preimage with each possible first-step image before extending it. This preserves relevant inclusions because a given prefix ends with some specific symbol. A containment of a full first-step image gives success, appending the suffix to that first symbol. Same depth and distinct-state guards. Check by direct replay from every predecessor. Keep any failing direction and cap recorded.

</details>

## What was run

Commands from the repository root with Python 3.9.6 on PATH as python3 and bytecode disabled. Only W614 directories are written. The code adapts W594 running, draws, gate, certificate, replay and development checks. W372 supplies source partitions, sampling, validation and training tables. Run in a clean W614 result directory for regeneration. Existing receipts are exclusive-create.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/generated/work_W614"
mkdir -p "$TMPDIR" results/work/W614
S=scripts/work/W614
python3 "$S/develop.py"
python3 "$S/traces.py"
python3 "$S/gate.py" rehearse
for test in windows trails damage interior edits support margin leak mass joint sync runs reset restricted
do
  clang++ -O3 -std=c++17 "$S/$test.cpp" -o "$TMPDIR/$test"
  python3 "$S/$test.py"
done
python3 "$S/extreme.py"
python3 "$S/tiny.py"
python3 "$S/class_control.py"
python3 "$S/heads.py"
python3 "$S/uniform.py"
python3 "$S/blind.py"
python3 "$S/period.py"
python3 "$S/multi.py"
python3 "$S/openings.py"
python3 "$S/corpus_heads.py"
```

The synthetic gate uses `python3 scripts/work/W614/gate.py freeze`, then `fresh` once. The evaluator pauses for readability calls. Run `inspect` separately to read all twelve selections and supply the flags to the waiting evaluator. Use `verify` to replay the existing trial, not `fresh`. The latter would require an empty receipt location and would create different inputs. Only the evaluator holds the unrevealed answers. Each solver is a new isolated Python interpreter with a wire and training counts through stdin, no salt or answer files. The blinding protects the assessment until reveal, with the shared filesystem under the same account.

## Results

### Sealed fresh gate

The [frozen protocol](../../results/work/W614/protocol.md) and [code and source pins](../../results/work/W614/freeze.json) precede the fresh salt. The gate used 1,856 triples × two languages × 12 anonymous wires, 44,544 scored cells, 180 CPU s per wire. Actual selection took 5.47837 CPU s total, 0.441–0.477 per wire. All packets and twins met the sampling requirements on the first attempt. The eight distances in parent order were 729/750, 744/746, 743/748 and 731/748.

Freeze at 08:22:45 UTC, start at 08:22:51, input and answer commitments at 08:22:52, [selections](../../results/work/W614/sealed.json) sealed at 08:23:05, all on 2026-12-13. Output SHA-256 `e3d9085877cd255f2c2f7c8a4d0ebaf449fd5854cb4f8f460734431160913b9a`. I read all 108 selected panels. Flags `NYYNYNNNNYNN` were written before the salt was revealed, both in the same recorded second at 08:23:29. Ticket 2 continues through the golden bride and the bellows, 3 through the welcome to Otso and the hunter's songs, 5 through the journey by the river and 10 through the closing image of rowing. The other tickets carry recognizable starts but collapse into unrelated symbols.

| Ticket | Band | Planted and selected (a,b,h) | Correct | Mean score | Lead over best other pair |
|---|---|---|---:|---:|---:|
| 2 | EN XXVI–XXXVII | (1,3,F) | 1,027 | −1.93378 | 17.43668 |
| 3 | EN XXXVIII–L | (8,1,O) | 1,027 | −2.01576 | 17.14952 |
| 5 | FI XXVI–XXXVII | (8,5,L) | 1,027 | −2.20524 | 15.80492 |
| 10 | FI XXXVIII–L | (3,1,L) | 1,027 | −2.02499 | 16.04976 |

Each ticket admitted 1,856 distinct texts with no duplicate coefficient decodings and one winning triple. Only one pair per plant decoded wholly in FI29. All 29 h values then give legal re-encryptions. No residual errors needed equivalence credit. Every random twin selected its parent's triple too, but even its best alphabet count left 480–522 nonletters. A winning key alone gives no reading.

[Grading and certificates](../../results/work/W614/grade.json) checked the original four packets and every selected wire in both directions. The independent implementation uses repeated addition, literal table search and explicit deletion lists. A third route uses parity and mod 41, with exact integer likelihood products agreeing on all 12 optima. A separate `verify` reconstructed the committed draw from the revealed salt, checked the seals and reproduced the grade. No caps, retries, abstentions or tuning in the gate.

### Development and trace aliases

Development took 44.15 CPU s. The four keys (8,7,T), (5,7,T), (6,7,I), (7,1,T) all won with exact texts. Every local transition (430,336), 5,248 long runs including alternation with 41, and a 1,027-cell cyclic wire through all 83 ranks under each pair passed. Bad head, length, double, range and incomplete support failed. A manufactured 1,856-way tie abstained across 29 texts. A 64-way duplicate tie chose (1,0,2). Rehearsal rejected a changed digest, missing ticket, altered key, simulated cap and injected readable twin.

For a constant x take y=x. The first three predecessor/current pairs are (0,x),(x,y),(y,x) and the last two repeat. For trace equality keep all predecessors. For output equality drop any position whose current letter is 0 or 41. Indeed two different units differ by an even residue nonzero mod 41, so multiplying by any other letter distinguishes them. Clock and deletion preserve first differences. If nothing remains all keys agree. Otherwise take any surviving predecessor p₀. Two keys are indistinguishable exactly when they agree on (ap₀+b) mod 40 and on a modulo 40/gcd(40, all p−p₀). This follows by subtraction and also specifies every member of every class. A two-letter payload (1,1) already distinguishes all 64 pairs, so there is no universal coefficient alias.

| Partition of 64 keys | Constant traces | Constant wires | Alternating traces | Alternating wires |
|---|---:|---:|---:|---:|
| 64 singletons | 65 | 64 | 6,466 | 6,256 |
| 16 singles and 24 pairs | 8 | 8 | 104 | 88 |
| 32 pairs | 4 | 4 | 52 | 44 |
| 16 groups of 4 | 2 | 2 | 14 | 10 |
| 8 groups of 8 | 3 | 2 | 6 | 162 |
| Two groups of each size 1–7 and one of 8 | 0 | 0 | 0 | 80 |
| One class | 0 | 2 | 0 | 2 |

The triangular group sizes occur for (41,y) with y outside {0,41}. Only p=41 is informative, so only a+b is seen. In the opposite order p=0 pins b. Enumeration (18.34 CPU s) compared 32 ticks per word with direct table replay. The receipts use pair index 8(a−1)+b.

<details>
<summary>Development evidence and limitations beyond the required gate</summary>

### Follow-ups B and B2 — Matched controls

Each of the four development texts retained full support for all 64 pairs. Only the generating pair survived the first 25 wire cells of all nine panels with letters only. For each panel, DFS used an outgoing edge once per remaining copy and checked the class or inverse at the current tick. The second version used individual edge indices, explicit deletion and trial multiplication, choosing the first unused copy per destination. They agreed on counts and maxima over 4,808 searches including 200 tiny comparisons against permutations. Each traversal visited 892,808 nodes, peak 7,496 per job. No caps. Total 5.18 Python and 1.67 native CPU s.

| Development band | Whole packets preserving classes | Max distance | Whole packets alphabetic | Max distance | Class mismatches on random twins |
|---|---:|---:|---:|---:|---|
| EN XVII–XX | 734 | 33 | 65 | 2 | 416, 416 |
| EN XXI–XXV | 1,017 | 29 | 65 | 2 | 393, 420 |
| FI XVII–XX | 451 | 30 | 65 | 2 | 432, 438 |
| FI XXI–XXV | 480 | 23 | 66 | 28 | 446, 432 |

Counts sum over 64 generating keys and include each original. The columns test different requirements. No qualifying distance of 199. Mismatched classes give unavoidable letter errors for every key since odd units preserve parity and only 0 and 41 emit themselves in their own singleton classes.

Even permitting nonletters, every rival has at least 106 wrong letters in fixed prefixes. With the true pair, let d count wrong payload letters. Each affects at most two ranks. Charge these and their immediate successors to 4d. At all remaining changed cells, the preceding and current ranks were both unchanged. Equal ranks lift to symbols at most one apart. For these predecessors to straddle the current deletion cut, the original must move by one. There were at most 46 such mutable steps, so 20 errors permit at most 126 wire changes.

An independent upper bound tracks maximum distance by errors used, previous-error bit and exact previous wire value. If either participating letter is wrong, allow any wire value except the previous one. Otherwise lift the original rank. Keep the 25-cell prefix and relax even the final endpoint. This gave 60–83 as upper bounds for 20 errors and 150–188 for 50. All 96 short no-double ternary rows matched direct enumeration of trails and error masks. Runtime 15.61 Python and 17.40 native CPU s. Thus even a 50-error copy under any legal key cannot qualify as a twin of these 256 encodings. This says nothing about readability of another text.

### Follow-up C — Exact endpoints of alphabetic ambiguity

All-zero tails already cover 83 ranks. For one difference, insert a short prefix in the longest panel then return both sides to zero. For maximal differences, use nodes consisting of the two current multiplier indices. Each common output determines the next two letters and hence the next node. Backward viability removes destinations unable to complete the remaining length under the disagreement constraint. For a common b force the first letters equal and allow no equality later.

Both alphabets attained all 2,016 one-error witnesses and all 2,016 upper bounds. The 1,792 different-b pairs reached 1,018 wrong tail cells and the 224 same-b pairs reached 1,009. Each witness used h=A for both sides. All passed full support and dual replay. Every maximum took one draw except one FI29 second draw. Runtime 128.33 CPU s. extreme.json hashes the concatenated wire cells in pair order, far before near. This is a feasibility result for artificial letters. It explains why exact re-encryption alone cannot establish language or accuracy.


### Follow-ups A and D — Natural windows

There are 140,639 English and 108,759 Finnish starts with ≥98 letters. Over 4,032 ordered rival comparisons each, the longest identical payload prefixes were 10 and 24, and the longest FI29 rivals 25 and 41. No length-97 rival survived. In windows.json the two histograms count agreements before the first difference and valid letters before the first out-of-palette value. At every eligible length the forced nonletter cost alone beat the planted score cost, even granting the rival free remaining terms. Across 5,098,246,272 EN and 3,941,384,832 FI panel-length comparisons, zero refinements. The lengths records give comparisons, unresolved, failed and minimum refined margin (unused sentinel 10¹⁰). The stopping rule uses monotonic cost, comparing each length before advancing if the longest has not yet been certified. Both inverse multiplication with last-illegal index and literal tables with four-way checks agreed (507.14 and 519.65 CPU s). This proves the coefficients win for every development packet of the stated lengths within one language.

D removes the need to know the incoming history and includes short runo ends. Each entry below gives maximum length, then numbers of ordered pair/start comparisons reaching 25 and 34 letters. None reached 97.

| Assumption | EN max / ≥25 / ≥34 | FI max / ≥25 / ≥34 |
|---|---:|---:|
| Reset both sides | 25 / 3 / 0 | 41 / 2,174 / 66 |
| Unknown entry, identical letters | 10 / 0 / 0 | 24 / 0 / 0 |
| Unknown entry, FI29 rival | 26 / 9 / 0 | 43 / 3,534 / 157 |
| First rival letter free | 26 / 17 / 0 | 43 / 4,228 / 212 |

After the first position the generating previous letter is known, so a backward table indexed by rival predecessor gives the exact remaining feasible length. Independently propagate the longest valid walk ending at each letter. Initially the forward reset check failed. A suffix of a reset walk need not itself work from reset. For example under indices 0 and 5, [1,3] works but [3] fails. The corrected pass starts each reset walk separately. Free-entry suffixes do inherit valid entering letters. The corrected counts, maxima and both of A's histograms agree. Direct checks replayed the maxima including FI runo 21 offset 1,392 (zero-based), pair indices 32 and 8, 43 letters. The successful run took 372.53 native and 2.13 Python CPU s, tiny controls 2.39 s. The first failed check consumed additional time, no initial counts used.

### Follow-up E — Distance to an alphabetic rival

Only the ratio r of current multipliers matters for equality. If the true letter is x the rival must read y=rx mod 82. When y is allowed, the next ratio is the true unit indexed by x divided by the rival unit indexed by y. Thus 40 states suffice. Each transition costs one if x differs from the original source letter. Forward minimum costs and reverse future costs agreed for all 32,256 comparisons including the second test requiring x=y throughout, and 504 tiny brute checks. Every one of the 512 minimizing witnesses retained full support and re-encrypted on both sides, so the support relaxation is exact for these minima. Runtime 27.21 and 25.90 native plus 7.88 Python CPU s.

| Band | Edits to admit another alphabetic decode | Edits for identical decode |
|---|---:|---:|
| EN XVII–XX | 201–255 | 440–449 |
| EN XXI–XXV | 203–253 | 436–459 |
| FI XVII–XX | 201–235 | 386–397 |
| FI XXI–XXV | 196–229 | 376–376 |

Each range spans 64 generating pairs, minimizing over the other 63. The first column's chosen witnesses differed between decodings by at least 483 letters. edits.json records source index, generating index, equality requirement, minimum, rival index, difference count, support and all costs (−1 for self).

### Follow-ups F and H — Language and initial

All four parity-preserving shuffles met both distances on the first attempt. They changed 638/637/606/570 letters and 731/735/705/696 wire cells. All recovered the generating triples. I read all 36 panels. Recognizable starts such as THYMOTHEROLDANDBREATHLESS and ISESTÄSILLOINVANHAVÄINÄMÖI gave way to incoherent letters. None met the readability rule. Scores ranged from −3.155 to −3.070 versus −2.324 to −1.983 on parents and −16.571 to −16.190 on Euler controls. Exact rational likelihood products and a separate CRT replay (parity plus residue mod 41) agreed with all 16 selections. Runtime 20.43 CPU s.

A guarantees the pair on the extra development draws. The 29-head competition recovered 901, 839, 824 and 733 of 1,024 initials respectively, or 3,297/4,096 (80.49%). The band modes E/E/A/A would get 488. All 799 misses cost nine letters each, with both re-encryptions verified. All language choices correct, no abstentions or exhausted cases, one support redraw. Floating scores and exact products gave the same winners. The first hit and miss per band matched the full selector. Runtime 141.03 CPU s. The initial affects only nine opening terms, so this is a source-specific prediction even when the remaining 1,018 letters are determined.

### Follow-up I — Uniform-letter controls

For independent uniform payload letters the same ratio graph used in E counts exact words. Starting at the reset ratio, sum over legal letters, counting repeated destination states with multiplicity. Multiply the nine panel counts. Forward ending-state and backward completion counts agreed at all 135 ticks with direct three-step checks. For equality there are just two states, ratio one or other. When the ratio differs from one, only A keeps the two alphabetic letters equal and resets both. The table shows log₁₀ probabilities, rounded to two decimals. The middle column sums all 63 rivals for the worst generating key. It is an upper bound. The first is a lower bound for the worst key before filtering. The figures round alike because the strongest pair dominates.

| Source and rival constraint | Largest single | Worst sum | Upper bound after support |
|---|---:|---:|---:|
| EN26 → FI29 | −263.07 | −263.07 | −263.07 |
| FI29 → FI29 | −267.34 | −267.34 | −267.34 |
| EN26 identical | −569.82 | −569.82 | −569.82 |
| FI29 identical | −600.43 | −600.43 | −600.43 |

The strongest alphabetic rival goes from indices 40 to 8 for EN and 8 to 40 for FI. To bound conditioning, for each target v other than 66 propagate the probability of avoiding it by previous letter and which side of v the current wire occupies. Its deletion index is v minus one if the predecessor is smaller, else v. After each step round down and up separately on a 2⁻⁵² grid. Multiply the nine upper bounds and sum over v. The resulting failure bounds never exceed 0.000322 EN or 0.000325 FI. All side transitions matched literal deletion and eight key/target/alphabet checks against exact counts with individual wire states lay inside the intervals. Divide unconditional upper bounds by the lower support probability. Runtime 173.34 CPU s for counts and 60.30 for support. This calculation omits the common head and counts all remaining letters uniformly. The language model is unnecessary for coefficient identification under that artificial law.

### Follow-up J — Nonalphabetic rivals

The first decoded letter of each block was granted freely. For later letters the true predecessor lies within the same block. Forward enumeration over 82 entries and backward costs using distance to the next nonletter agreed. For each d the deleted d largest contributions may be different in each partition. All six lower bounds are valid together. Each changed true letter affects at most four terms, with cost per term at most log(maximum training context count + alphabet size). Even after these allowances every rival lost for all d through 30. Worst total log margins exceeded 3,853 at 20 edits and 1,678 at 30, over 16,128 comparisons. Runtime 63.30 native and 2.77 Python CPU s. margin.json records certified radius, margin in millionths at 20, forced penalties and rival at 20, and margin at radius. The encrypted source has changed in this test. This is no guarantee of correction for wire errors.

### Follow-ups K and K2 — Seven retained panels are possible but unlikely

Each of the four constructed development controls changed only panels E3 and W3. Distances were 202, 206, 202 and 203. Seven unchanged panels is optimal since no panel has more than 110 mutable cells. The selector recovered the original triples. I read all four complete selections. Seven intact panels met the readability rule in each, with obvious corruption in the other two. They are copies of known verse. These deliberate development controls demonstrate a limitation of a packet-wide distance rule. They are separate from the random G draws.

For each suffix, the count is the outgoing Laplacian determinant with terminal row and column removed times the product of (outdegree−1)! at nonterminals and outdegree! at the terminal, divided by the product of directed edge multiplicity factorials. Choosing a last-exit tree and ordering the remaining exits gives one labeled traversal. Relabeling parallel edges accounts for the divisor. Exact fraction elimination, integer elimination, 100 small permutation checks and the reversed-trail calculation agreed. The initial forced-edge contraction failed to skip edges contracted into the terminal and crashed. The corrected version skips the removed column. Six individual distance maximizations hit their node guards. Their separate optima remain unknown and are not needed to establish seven.

For K2, split the largest set of completions by its next distinct vertex. The child counts sum to the parent at every split. Each prefix guarantees its observed mismatches plus at least half the L1 difference of remaining vertex counts. Stopped subtrees still contribute those lower bounds. Convolving counts over nine panels gives lower bounds on the fraction reaching 199. Sixty small full histograms matched permutations. These bounds improve the initial all-panels-at-least-23 product bound (3.84×10⁻¹⁷ to 8.78×10⁻¹²). Runtime 42.79 CPU s for K and 116.57 for K2.

The first 25 cells alone identify the generating pair under known text on every one of these 36 panels. Thus reproducing a longer original plaintext prefix requires an unchanged wire prefix. With s matching-prefix completions out of m trails on a panel, multiply the nine polynomials (m−s)+sX and sum coefficients of degree ≥3. Divide by the lower bound on accepted packets minus one to allow for excluding a previous twin. Rounded upper bounds below cover either draw per parent.

| Band | Accepted fraction at least | ≥3 intact panels before filter | ≥3 intact after, upper | ≥3 original 40-cell starts after, upper |
|---|---:|---:|---:|---:|
| EN XVII–XX | .9187 | 6.75e−23 | 7.35e−23 | 1.06e−7 |
| EN XXI–XXV | .9400 | 1.43e−21 | 1.53e−21 | 5.98e−8 |
| FI XVII–XX | .9422 | 3.46e−25 | 3.67e−25 | 1.60e−8 |
| FI XXI–XXV | .9505 | 1.69e−22 | 1.79e−22 | 2.43e−7 |

Across the four parents the respective upper bounds for 50, 64 and 80 cells were at most 7.30e−12, 1.11e−17 and 1.65e−21. These are probabilities of exact retention on these inputs. Readability can survive partial damage or occur in other text.

### Follow-ups L and L2 — Blind periodic ambiguity

Given three unclocked outputs u,v,w and a trial coefficient pair, invert u at reset to obtain x. Invert v with predecessor x to obtain y. Accept if x with predecessor y emits w and the letters meet the chosen restriction. That single test suffices because the subsequent predecessor/current pairs alternate. Each key supplies at most one pattern per class. Literal inversion plus ten-tick replay matched the forward census in 35.83 CPU s.

| Alphabet and restriction | Settings | Classes | Settings with other text | Supported settings | Supported classes | Supported settings with other text |
|---|---:|---:|---:|---:|---:|---:|
| EN26 constant | 1,664 | 1,191 | 536 | 80 | 15 | 4 |
| EN26 alternating | 41,600 | 34,800 | 9,779 | 11 | 10 | 2 |
| EN26 either | 43,264 | 35,806 | 10,653 | 91 | 24 | 7 |
| FI29 constant | 1,856 | 1,323 | 647 | 80 | 15 | 4 |
| FI29 alternating | 51,968 | 42,966 | 13,652 | 13 | 12 | 2 |
| FI29 either | 53,824 | 44,054 | 14,719 | 93 | 26 | 7 |
| All constant | 5,248 | 2,541 | 3,849 | 116 | 31 | 38 |
| All alternating | 425,088 | 201,920 | 340,099 | 179 | 62 | 153 |
| All either | 430,336 | 202,557 | 345,832 | 295 | 72 | 208 |

Of 551,368 unrestricted triples only 494 cover all ranks under identical panel resets. By w−v mod 82, the only offsets and counts are 0 (163), 2 (1), 17 (82), 40 (100), 42 (65), 65 (82) and 80 (1). From tick 2 the clocked ranks cycle in 82 ticks. If a rank rises, its predecessor wire value cannot exceed the new rank, so the new wire lifts by one. A fall prevents lifting. A tie toggles the lift. The two alternating increments sum to 34 mod 82 and cannot both vanish, so from tick 4 the lift is determined by the cycle. Every natural length contains a full stationary cycle plus the possible transients. The cycle set together with head and ticks 1–3 equaled the literal wire set at every natural length in all 551,368 cases (42.90 CPU s).

Both EN26 and FI29 admit exactly the following supported classes with distinct texts. Parentheses here give (a,b) followed by the repeating letters.

- (15,65,65) admits (1,1) FF and (7,2) DD.
- (17,65,65) admits (3,5) JX, (5,7) XN and (7,0) RR.
- (23,65,65) admits (2,5) RR and (7,3) PP.

These are not language claims. All 49 ambiguous full-chart classes are listed in period.json.

### Follow-up L3 — Different periodic choices per panel

The table counts unordered coefficient pairs by maximum possible total tail distance under full support. All 2,016 pairs admit a supported packet in every row. With strict alternation, 26 EN and 7 FI pairs force the same letters. Allowing constants too leaves 25 EN and 7 FI.

| Alphabet and restriction | 0 | 459 | 507 | 511 | 921 | 969 | 970 | 1,018 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EN26 constant | 1,728 | 0 | 0 | 0 | 286 | 0 | 0 | 2 |
| FI29 constant | 1,656 | 0 | 0 | 0 | 358 | 0 | 0 | 2 |
| EN26 alternating | 26 | 70 | 128 | 678 | 0 | 47 | 693 | 374 |
| FI29 alternating | 7 | 44 | 173 | 436 | 0 | 12 | 729 | 615 |
| EN26 either | 25 | 67 | 132 | 551 | 0 | 40 | 699 | 502 |
| FI29 either | 7 | 41 | 176 | 351 | 0 | 8 | 636 | 797 |

Without support, 459 rises to 507, and 921, 969 and 970 rise to 1,018. Other maxima stay unchanged. These values follow from which phases differ. There are 511 odd and 507 even ticks. One panel may have to sacrifice some differences to cover missing ranks. The first implementation keeps maximum distance per union of masks after each panel. Masks covered by another with at least as many differences for every length are dominated. The replay branches on the rarest missing rank and assigns the resulting motifs to panels by subset DP, filling unused slots with the highest-distance type. At most 3,941 transitions and 117 reverse-search states, no caps. All 12,096 witnesses re-encrypted correctly. Runtime 216.54 CPU s. multi.json stores distances and hashes of concatenated witness wires by lexicographic unordered pair.

### Follow-ups H2 and H3 — Initial errors under repetition

With a common initial tetragram in all nine windows, these are counts of distinct qualifying motifs, one greedy disjoint draw each. This is a stress test, not frequency-weighted sampling.

| Band | Correct h | Wrong h | Abstained |
|---|---:|---:|---:|
| EN XVII–XX | 531 | 826 | 20 |
| EN XXI–XXV | 623 | 1,101 | 35 |
| FI XVII–XX | 410 | 722 | 1 |
| FI XXI–XXV | 429 | 1,043 | 10 |

For example, AINB in both English bands gives the top initial set J/Q/X, excluding the planted A. KSIP in the first Finnish band gives K/T. All bands had an abstention so the two-motif search was unnecessary. All within-language products agreed and the full selector confirmed one example of each outcome in each band. Runtime 76.50 CPU s.

A different initial is always legal at the cipher level. Requiring nine actual K windows changes the question. Over 249,398 development starts, 13 different-initial window pairs match for 97 tail letters, five for 135. They span ten distinct band/head pairs, none across bands. At most one disjoint match on the more constrained side per head pair. Thus even nine shortest windows cannot support two different heads in this development pool. Sorted suffixes and exact strings agreed in 5.50 CPU s. No schedule search required. This distinction does not supply the solver with source lookups or alter G's equivalence test.

### Follow-up A2 — Simultaneous opening limits

| Band | Maximum identical prefix | Maximum FI29 rival prefix |
|---|---:|---:|
| EN XVII–XX | 7 | 16 |
| EN XXI–XXV | 6 | 15 |
| FI XVII–XX | 13 | 19 |
| FI XXI–XXV | 11 | 19 |

Lengths are payload ticks, h excluded. For example, 20 per panel guarantee coefficient identification by FI29 filtering on this development pool and 19 do not. For each comparison, greedy earliest starts bound how many disjoint length-98 windows work. Scanning backward, a set of at most eight points stabs every qualifying length-98 interval above the bound, ruling out nine disjoint windows. The first top contender in each cell supplied a full-support witness at actual lengths using earliest finish by subset of assigned panels. No unresolved gap. Every prefix histogram matched A. joint.json supplies all eight schedules, with zero-based panel, runo number and zero-based starting position. Runtime 29.54 CPU s.

### Follow-up M — Local damage under the generating pair

Exhaustive single-cell changes gave 20,854,129 supported examples in each arm. The rank-only arm changes the same unclocked value as the wire arm at the edit position but leaves later rank values alone. One wire change can affect the next unclocked rank as well. After the last affected rank, equal multiplier indices guarantee the same future plaintext. If they differ, the two decoded letters differ except at 0 and 41. Distinct letters can still lead to an index collision when their difference times a vanishes mod 40.

| Recovery or error | Wire cell | Rank alone |
|---|---:|---:|
| Indices already equal after direct damage | 1,057,332 | 1,332,505 |
| Later synchronized by A | 10,537,553 | 10,456,914 |
| Later index collision | 7,985,088 | 7,856,133 |
| No synchronization observed through last payload | 1,274,156 | 1,208,577 |
| Entirely FI29 | 1,147,980 | 1,462,371 |
| At most 20 errors | 20,000,777 | 20,041,969 |
| Errors after direct damage | 110,217,973 | 109,289,448 |
| Longest span from first through last error | 93 | 92 |

A fixed multiplier has zero errors after direct damage. Relative multipliers and direct inverses agreed. Reconstructed the eight longest band/arm examples by independent full-wire replay. All 64 keys permit persistent FI29 disagreement from a single rank change. From reset any two different FI29 letters can be reached by two different ranks. On unequal pairs of next indices keep edges for common emissions with two alphabetic outputs and still unequal next indices. Repeatedly remove vertices with no outgoing edge in the remaining graph. A surviving path eventually repeats a state. Every key supplied a prefix and loop, checked at 135 ticks. These paths can be continued indefinitely without reset. Runtime 7.41 CPU s.

### Follow-up M2 — Established runs

The state is (phase, multiplier index), at most 80 possibilities. If an entering predecessor fails to merge within 80 ticks it repeats an unequal state and never merges. Set propagation and individual trajectories agreed, including separate literal replay of maximum finite delays. Each denominator counts keys times ordered patterns. The FI29 restriction applies to true letters and entering states only.

| Pattern without 0 or 41 | Fully synchronizing | Total | Longest finite delay |
|---|---:|---:|---:|
| FI29 constant | 163 | 1,792 | 17 |
| FI29 alternating | 8,537 | 48,384 | 32 |
| Full chart constant | 520 | 5,120 | 18 |
| Full chart alternating | 74,194 | 404,480 | 33 |
| Full chart repeating emission | 520 | 5,120 | 18 |

With 0 or 41 present, every case synchronizes by the first such symbol, at most two ticks. The equal 520 counts are necessary. A constant letter x produces the steady emission z=U[(ax+b) mod 40]x mod 82 with its own index fixed. Conversely, if repeating z synchronizes all states, its unique final index must be fixed, determining a unique steady x by inverse multiplication. These maps identify the same trajectories including their delays. Only indices 0 and 54 lack such a nontrivial constant emission. Runtime 4.94 CPU s.

### Follow-up M3 — Shortest nontrivial synchronization

Breadth-first image searches gave minimum lengths 2, 3, 4, 6 and 7 for 21, 10, 9, 1 and 23 keys respectively. Among the original recorded witnesses, 28 keys had at least one reachable from an FI29 predecessor via FI29 letters. The other witnesses do not exclude an alternative shortest alphabetic construction. The unrestricted reverse direction agreed for 40 keys and hit the two-million-state cap for 24. This first check took 568.49 native and 0.10 Python CPU s.

The planned restricted check on all 24 caps agreed with the forward minima using at most 1,937,954 states (428.01 native CPU s). The whole image of a nonempty prefix lies inside the image of its last symbol, so intersecting preimages with each possible last-symbol image cannot remove every witness. All words were replayed at every entering letter. These development calculations overlapped the fresh trial. Neither diagnostic read test tickets or influenced selection.

</details>

## Limits

The trained scorer and input law use two editions of one work. The exact results for their development windows do not transfer to unseen corpora. Each key defines an invertible payload map, so exact replay is necessary and by itself says little about readability. In particular, even a legal matched shuffle can preserve seven intact panels when deliberately chosen. Only the eight randomly drawn matched controls enter the frozen gate.

The result concerns this coefficient menu, chart, deletion rule, clock, reset and scorer. It supplies no Eye plaintext, evidence of this model in the game or broader exclusion. No actual-input run was made. Development diagnostics ended with the specified cross-checks. The individual capped panel maxima in K remain unknown. Compiled scratch executables were removed after recording sizes and hashes in build.json.

## Next

One separately assigned frozen Eye run for W614, allowing about 10–15 minutes for physical input reconstruction, a single 180 CPU s ticket, full reading and independent replay. Preserve all 1,856 choices and both language scores. No development filter enters that run.

WORK_SUMMARY id=W614 verdict=TOOL readable=no gate=passed eye_data=no minutes=65
