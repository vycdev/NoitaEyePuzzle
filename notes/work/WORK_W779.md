# W779 — Hold the clock shuffle until the next space (Codex worker, GPT-6, 2026-12-14 21:47:12–22:43:14 UTC)

## Result

Holding the shuffle throughout a word gave no complete panel with any of the eight keywords. The best joint setting stayed legal for three characters on all nine panels.
With arbitrary letter positions, every keyword and affine key needed 81 or 82 symbols including space. The proposed limit was 37.
Even with separate settings and one corrected rank per panel, each panel still needed at least 42 symbols.
The first 73 payload events of W1 alone disprove the original 37-symbol menu.
The contradiction applies to these held shuffles and key rules. It gives no plaintext and leaves other ways of choosing the shuffle open.

## Test as fixed before running

Initial protocol recorded from 21:48 UTC. Each numbered follow-up was written before its own run and is grouped here for reference. W779 and batch 49 with batch 46/47 conventions, Tier 1. This note and the W779 directories under scripts/work, results/work and generated/work_W779 only. Read AGENTS.md, the queue, ~/eyeloop/RESEARCH_STATE.md and data/README.md. Targeted searches of notes/IDEAS.md and data/research-map.json for held shuffles, spaces, word starts and clocks and the predecessor IDs found no identical test. IDEAS 25098 advances a deck on space, 27255 uses w+r on 83 positions. W735 refreshes every event. W749 tests restarting short keys. W753 holds a shift per word number under changing masks. Here the **mask** stays at the absolute word start and the **digit** restarts at each boundary. No fitted key recovery, inferred letter assignments, holdout or gate. Only published inputs.

**Inputs and replay.** Check data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order against each base-five triple in data/derived/trigrams.csv. Check the opening tree, 66,5 and both triples (24 and 20). Use scripts/work/W709/w709lib.py and verify results/work/W671/deck.json, swapping on identity 0..82 at i descending from 82 with j=floor((i s+floor(p/2))/p), p=2147483647, s initially 234899046, updated before every draw by 16807s mod p. Check external c0 in slots 74..82. Use D9 after nine draws and D after 82 and after 83 (singleton), with respective continuation states 1465118639, 278659395 and 1914101305. From each continuation use scripts/work/W735/w735lib.py fresh identity 0..81 shuffles at each clock, i=81..1, no singleton. Verify by modular jump ahead. Use the resulting list W or its inverse I consistently as P.

On each matched deck, scripts/work/W721/w721lib.py supplies the six W753 traces. Payload starts at c1 or c3, reset per panel, earlier fields retained. SD deletes the preceding glyph from B in stable order (first B[0] or actual c2). Moving deck M starts at B for F3 (c1), swaps c2 to top for F2 (c3), reads slot r>0, swaps with top then turns the tail left by 0 (U0) or r (U1). y is the deletion-list index or r−1. Reject impossible first reads. Check by independent forward operations. Thus 12 traces, 36 matched packets counting continuations and orientations.

**Primary.** For t starting at zero emit y=P[b][(X(letter)+k[t−b]) mod 82], b initially 0, updated to t+1 only after emitting a space. Empty words, consecutive spaces, terminal spaces and partial words all legal. Use W709’s eight uppercase KEYWORDS with repeated Unicode code points starting at index zero. Their order is NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE. EN27 is A–Z and space, FI30 adds ÅÄÖ before space. Order distinct in-alphabet keyword letters first in encounter order, then unused alphabet symbols. X(j)=j or floor(82j/A). Try all 1,152 settings, 10,368 individual panels to first illegal event or end. Independently test by explicit forward letter columns and re-encrypt accepted prefixes including frames. Read every complete panel. Require sustained English or Finnish under a single setting with independent exact re-encryption of all nine panels for a solution. Stop widening on credible reading. Record panel lengths, maximum of the nine-panel minimum accepted length and maximum sum of accepted lengths.

For each of 36 packets × (8 keywords + 82 affine slopes), allow any one shared scattered chart. Absorb the affine intercept into X. For each of 82 space values, invert the held P[b] and subtract the digit. A hit forces a space, every other residue forces a nonspace. Count the union of other residues across the nine panels. Plus one reserved space this is the exact minimum alphabet, since unused positions can always extend the injection. Test 27,30,37. Independently build next-hit tables and segment supports from every possible b before traversing by words. Compare all 265,680 supports and record first excess at 37. Counts only. NOTHING if every literal fails and all relaxed packets need >37. Any unresolved case, failed control, cap or merely numerical survivor leaves its scope UNKNOWN or UNCLEAR.

**Controls before target.** Python Random seeded by 779 with distinct labelled substreams. Use data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately, NFC uppercase, runs outside language letters to a single space, trim, retain front/back. Exhaustive tiny forward plaintext and injection enumeration versus both support calculations, including impossible packets. Require all 48 full-size bilingual plants (balanced languages, literal and scattered keyword and affine, cycling traces) to retrieve true space positions at the given key and space rank, including consecutive and terminal spaces, unfinished words and simultaneous late boundaries after differing word starts. Check full physical round trips, literal plants also through the literal decoder.

Measure X₄ on 2,000 planted edits per k=1..4 and language for each packet and each of literal dense, literal spread, scattered keyword and scattered affine. Cycle keywords or slopes, random scatter without replacement. W767 edit convention, uniform 80-character windows with a same-book replacement at 20, redraw replacement until both endpoints differ. X₄ is the first offset 1..40 from the first difference starting four equal glyphs, else censored. Report medians and share ≤4, descriptive only. A shared space resynchronizes the rank table for the next event. The physical reader may retain different state.

Repeat the full literal and support menu on eight independent common body-label permutations (all 83 labels, c0 untouched), eight shuffled heads (uniform first 74 for each deck keeping the nine tails, same D for both stops), plus 99 N3 packets using the n3_packet function from scripts/work/W773/w773lib.py with c0 restored. N3 preserves length, no body doubles, pairwise opening splits and E1/W1 through c49 and E4/E5 through c31 equality masks. Use the packet's actual c2 as initial predecessor at c3. Report full-menu extrema and inclusive comparisons, no p-value criterion or selection. The principal statistics need not be invariant to relabelling. Do not treat aliases or correlated panels as independent.

**Development correction before scoring.** The first null run stopped on an N3 initial SD deletion (70 at c1), because W721 raises instead of returning a top fault on that SD input. Explicitly reject a first read of B[0] at c1, as specified for all readers. No redraw. Reuse the precomputed residue row to locate a crossing inside a segment in the independent checker. Rerun controls and the complete null menu from scratch. No credit from the interrupted run.

### Follow-up 1 — A private setting and a damaged rank in every panel

Fixed while the primary nulls ran, before target scoring. Is the shared chart even needed? Let each individual panel independently choose any of the matched frames, decks, orientations, eight keywords or 82 slopes, space value and scattered alphabet. Measure the minimum including space per panel with zero and with at most **one arbitrary substitution of y**. The fault is before the held shuffle is undone, after the physical deck trace is computed. A changed separator may affect the entire remaining segmentation. This does not model arbitrary glyph damage to a moving deck.

At the changed event allow either space (restart) or any free nonspace (do not restart). In either case discard the suspect event's ordinary residue. All unchanged nonspaces require their exact residues. Compute the suffix union after restarting at each possible offset by backwards first-hit DP. For the other branch keep the word through the next hit, also when ignoring a genuine space. Include the unchanged path, unused space and any nonspace needed to realize the replacement. Independently verify the extrema and decisions by explicit forward branching at the error. Compare tiny cases to all actual replacement values. Include bilingual plants with a forced mistaken boundary. Run on eight relabellings and eight random heads, then the eyes. Report support minima, 37 decisions and how many panels fail separately. A verified failure even in one panel rules out a full packet within this relaxation. A pass has no readability implication. Cap at 900 CPU seconds per method, unverified cells UNKNOWN. No change to the primary verdict.

### Follow-up 2 — Let every word choose its own key or shuffle

Fixed before the target run. The same b rule still indexes the table. Drop the assumption that one key or one shuffle must persist across boundaries. Retain one common physical reader, one chart, one space value and no grammar restrictions. At every start (including zero), make an independent choice for that entire word, even if another panel is at the same clock. Test three menus separately.

* **K** allows any of the eight keywords with either orientation of the matched shuffle, independently, for 16 options per word per trace/continuation.
* **M** allows any of the six W/I tables at b from the three continuations regardless of reader deck, with a fixed keyword or slope (90 options for the packet). Count duplicate D readers once.
* **D** allows any of the eight keywords plus any two distinct slopes chosen once from 0..81, ten options per word with one fixed matched orientation. This includes every sequence using any one or two of the 90 original digit streams, when affine intercepts are common and zero relative to keyword digits. No separate intercept for each word.

For each space rank form outgoing edges from a word start to just after the first space or to the panel end. Charge the nonspace set before the hit. Choose one edge at each visited start, pruning when their union exceeds 36. A successful path is sufficient by arbitrary naming. Verify a negative by an independent traversal using a different panel order and different computation of the edges. Compare with explicit tiny forward enumeration and bilingual plants that switch within a panel. Test on eight relabellings and eight random heads, then the target. Report decisions and counts only. Stop a cell at the first witness or two million expanded starts, and a menu at 900 CPU seconds per traversal. Skip only with a proof by inclusion. Any cap without an independent resolution is UNKNOWN. A pass has no positive reading implication. No change to the primary verdict.

**Follow-up 2 control correction.** On the first K English positive, both first implementations hit 2,000,000 nodes (UNKNOWN). The generator gives consecutive spaces, so options starting with the same letter can create identical transitions repeatedly. Before any target or null, collapse branches at one start whenever they have the same next offset, the same slope set and a superset of an earlier branch's resulting support. This leaves an equivalent or easier continuation. No raised caps. Retain the original control failure separately.

**Follow-up 2 second control correction.** K and M now passed the English group. A capped at 2,000,000 nodes on D English plant index 3 while B passed at 145,455. This attempt remains UNKNOWN for A. Before testing nulls or eyes, defer charging a slope on an immediate space at j=0 in D, since all slopes have the same initial zero and one can always use any later chosen slope there. If all slope choices are deferred, any single slope suffices. Apply only if the optional streams agree there. Keep the node cap and retest.

**Follow-up 2 third control correction.** On K Finnish plant 6, B hit 2,000,000 nodes (UNKNOWN), A passed in 522. Prioritize options that advance with few new residues per event, giving priority to zero-cost exits. This changes only the branch order. Recheck all controls at unchanged caps before any target or null. Use an explicit positivity check as well, by replaying the supplied options at every planted boundary.

### Follow-up 3 — All possible digit streams, with restrictions on chart shape

Fixed after the 81-symbol result and before executing this relaxation. Could the problem simply be using the wrong keywords? Keep the 36 matched held masks. Allow an arbitrary digit at **every** within-word index j, shared by all words and panels, no period or word-length restriction. Allow the location of space inside the translated chart to change independently at each j, but a hit still forces a restart. No other letter is named. Test the following base sets up to translation.

1. All 37-term progressions with step d=1..40 in Z/82 (d and −d are aliases). They include every shorter consecutive alphabet and every shorter progression of order at least 37. Nonunit even steps have order 41.
2. All unit multiples of the quantized sets floor(82i/A), A=27,30,37. Eliminate subsets of the first menu under translation and mutual aliases. For A coprime to 82 the set is already a progression because −A floor(82i/A) mod 82 ranges exactly over 0..A−1.

At position j write z=P[b]⁻¹[y]. Maintain all translations covering all z seen there. If a delimiter has been declared, equality to it forces a space and all other events continue. Otherwise each newly seen z can be declared a delimiter or a letter. Forbid declaring any earlier letter a space. If no delimiter is ever used one unused slot must remain. Exact for the enlarged model because independent translations and markers can be completed separately at each j. Check with an independent grouped traversal, tiny enumeration of all translations and markers and planted bilingual nonperiodic digits. For caps on the free-marker relaxation, also test the original fixed relative space at the final symbol of the dense or spread 27/30/37 alphabets. Include both eight-packet control groups. Cap each traversal at two million expanded states per cell and 900 CPU seconds overall, UNKNOWN when unchecked. A verified rejection covers all placements in the stated shapes for the corresponding size. A pass in this relaxation does not name any letters, identify an intended key or constitute a lead.

### Follow-up 4 — Put space outside the letter alphabet

Fixed after 3. Free the separator from all alphabet geometry. For each within-word j allow one independent arbitrary separator value, never used for ordinary letters at that j. Require only that the distinct **ordinary** residues at that depth lie in a translate of a common shape (letters can vary within it). Test all 36-term progressions with steps 1..40 plus unit multiples of the 30-position spread set avoiding translation aliases. This covers dense EN26 and FI29, their letter-only quantizations (for A=26 the even case needs its own 26-position spread shapes, included), and smaller subsets of these shapes. Add the 37-position progression shapes from 3 as supersets where practical. In particular a separator is now free to occupy an unused hole or any external position. Space cannot occur where a letter was already forced. If no space occurs anywhere at j, the used subset, of size <82, always leaves a marker.

Use an event recursion that updates translation domains only for ordinary letters, independently checked by a grouped traversal testing either no hit or removing each possible first hit before checking coverage. Test against tiny explicit arbitrary-marker charts and bilingual positives with markers outside. Keep unbounded word length and both eight-packet control groups. Cap each traversal at 2 million states per cell and 600 CPU seconds overall. If capped or disputed report that scope UNKNOWN. No statistical selection or change to primary verdict.

### Follow-up 4a — Resolve difficult marker branches by word position

Fixed after 4. A exhausted its state budget for one target progression at lengths 36 and 37, and there are caps on nulls. Retain all original caps. For the unresolved cells in 3 and 4, use the same domains and marker rules but advance the least within-word index among unfinished panels, even across different absolute clocks. Compare scalar movement to simultaneous groups at that index, taking forced movements first when possible. This can refute a branch earlier because a marker sends the panel back to j=0. Recheck tiny cases and plants, two million states per traversal and cell. Both proofs required. Test AP37 first, since failure implies failure for the contained AP36 as well as the corresponding free-marker restriction. No change to the original verdict.

### Follow-up 2a — Resolve switches by testing panels together

Fixed during 2 after some D nulls and one K null hit caps. Retain all original caps. Test the same D law by explicitly splitting the two allowed slopes, all 3,321 unordered pairs. Test K in the same alternate decision code. When the current support is known, inspect the next word of **each** unfinished panel. If any panel has no affordable word, this partial choice is impossible. Otherwise choose a constrained panel first. At any start, a smaller edge mask to the same endpoint dominates a larger one. Use the same rule with differently constructed edges and branching orders, on the eight plus eight nulls before each target. Compare to tiny enumeration and new planted wordwise choices. In addition to resolving caps, count compatible pairs rather than a single decision across them. Two million nodes per explicit case, 900 CPU seconds per traversal. Keep UNKNOWN for any unverified or capped subcase. No new reading rule.

### Follow-up 5 — A small standalone contradiction

Fixed after 1 showed individual failures and the original first-excess maximum was 76. Produce a standalone standard-library verifier from only the CSV, the public constants and eight keywords. For each of the nine panels separately find the shortest prefix refuting the entire original menu at size 37, and likewise at sizes 27 and 30. Test optimality for all one-panel prefixes by retaining the number still feasible one event earlier and comparing an independent ordered scan of first appearances. Preserve c0 external. Also replay literal length tables and summary extrema and check actual trace aliases. This is a deterministic proof-length calculation on already known negatives, no statistical selection.

### Follow-up 2b — Can one panel by itself disprove a whole switch menu?

Fixed after the two approaches produced different cap patterns. Give every panel its **own** nonspace alphabet, and for D its own two slopes. Only the space value, physical reader and matched mask remain common. The proposed certificate for a given packet and space value is one panel with no possible path. Test K and D separately. Choose the most promising panel by a cheap count of short paths under the eight keyword options (or sixteen for K). If it caps or permits an individual solution, try other panels. Stop as soon as one panel has two independent rejection proofs. A cap cannot be used as evidence. This proof may use a different obstruction for each space value.

One traversal carries the set of slopes introduced, the other explicitly verifies fixed pairs or partitions them by the first non-keyword word. Discard paths only for excess support, too many slopes, a proved dominated or duplicate step, or a previous complete disproof. Check tiny enumerations including repeated spaces and bilingual switches. The same 8+8 controls before target. Two million states per traversal per panel/space query. A new cap of 450 CPU seconds per traversal for this subproblem, subject to the overall time limit. Absence of a single-panel certificate is inconclusive for shared charts.

### Follow-up 6 — Completely free short keys on arbitrary scattered alphabets

Fixed before testing these streams. Follow-up 3 freed the digits but retained a shape. Remove the shape entirely and keep a small number of free digits, still restarting after space. For each of the 36 matched packets absorb the space rank into the stream h, making zero the space after subtraction. Test (a) every repeated three-digit h, and (b) every h with h[j+2]=h[j]+q mod 82, both starting values and q free. This includes all one- and two-digit periods and all original affine streams. No word grammar. Test all 82³ choices in each class at 37. The intersection is exactly the 82 constants since 3q=0 forces q=0 modulo 82. The classes are counted separately.

Use a direct event traversal and an independent traversal indexed by first hits for each phase of each word. Check all SAT/UNSAT decisions in aggregate with the same packet order and the latest first crossing, a small forward oracle and bilingual positives. Stop at the first event requiring more than 36 ordinary residues. Score the same eight relabellings and eight random heads before each eye menu. Cap each traversal at 450 CPU seconds overall, without extrapolating from unfinished cases. No settings or letter names returned. A purely numerical survivor is inconclusive. The primary result stays fixed.

### Follow-up 7 — How much room remains for irregular alphabets with unlimited keys?

Fixed after the shape tests and before drawing random charts. The unscreened combination is arbitrary scattered X with arbitrary shared within-word digits. Measure the fraction of charts admitted under a **uniform** scattered prior with no grammar. Absorb the space position into the digits. Draw 4,096 independent uniformly sampled 36-subsets of 1..81, plus zero for space. Use the same charts across the 36 matched packets and both groups of eight controls, seed 779/random-charts. Each draw counts once if **any** packet admits a segmentation for that chart. Use the two fixed-marker searches from 3. Restrict results to rejection counts. A cap, conflict or numerical survivor prevents a zero-pass conclusion. Recheck with at least 48 independent bilingual positive charts, plus the existing exhaustive marker controls. Two million states per traversal and cell, 300 CPU seconds per traversal overall.

If all draws fail with checked decisions, report the exact one-sided 95% zero-count binomial upper limit 1−0.05^(1/4096) on the compatible fraction of such charts for these fixed data and the entire menu. It applies also to the uniform subsets of size 26 and 29 by coupling through an extension to 36. This measures Monte Carlo coverage of a chart prior. It supplies no Eye significance test. It gives no universal exclusion of unknown irregular alphabets and no fitted key. Numerical acceptance alone would provide no reading.

## What was run

[Scripts](../../scripts/work/W779/) and [results](../../results/work/W779/). Run at the repository root with assertions on. The system Python lacked NumPy, so I used the existing eyeloop Python 3.12.15, NumPy 2.5.4 and Apple clang++ 21.0.0. The Python drivers call single-threaded native checks. Reproduction commands below are sequential. The timed work overlapped at most two CPU processes. Times in this note are CPU seconds unless stated otherwise. The C++ traversal times omit Python preparation and logging.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
s=scripts/work/W779
g=generated/work_W779
mkdir -p "$g" results/work/W779
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
for tool in held damage switch pairs single period free outer age charts
do
  clang++ -O3 -std=c++17 -Wall -Wextra -Werror -dynamiclib "$s/$tool.cpp" -o "$g/$tool.dylib"
done
python -B "$s/controls.py"
python -B "$s/trial.py" controls
python -B "$s/trial.py" eyes
python -B "$s/damage.py" controls
python -B "$s/damage.py" eyes
python -B "$s/switch.py" controls
python -B "$s/switch.py" K M D
python -B "$s/free.py" controls
python -B "$s/free.py" all
python -B "$s/free.py" fixed
python -B "$s/outer.py" controls
python -B "$s/outer.py" 36
python -B "$s/outer.py" 37
python -B "$s/age.py"
python -B "$s/pairs.py" controls
python -B "$s/pairs.py" K D
python -B "$s/single.py" controls
python -B "$s/single.py" K D
python -B "$s/period.py" controls
python -B "$s/period.py" sweep
python -B "$s/proof.py" --all --save
python -B "$s/charts.py"
python -B "$s/report.py"
```

## Results

### Exact decisions

All 1,036 glyphs agreed. Of the 36 panel pairs, 18 share two body positions, nine share five, three share nine, three share 20 and three share 24. SD and both moving-deck traces passed physical replay. The c1 frame has 1,027 payload events, c3 has 1,009. Each orientation uses a permutation at every potential start up to b=135. No top faults on the eyes. Counting each continuation separately gives 36 matched packets from 12 traces. The singleton changes only the continuation. The 32 literal chart/key pairs and 90 shift streams normalized to remove constants are distinct within a packet. The affine intercept contributes no independent dimension.

**No complete literal panel.** [Lengths](../../results/work/W779/literal.json) are grouped by packet and then W709 keyword, EN dense, EN spread, FI dense, FI spread. Zero-based first fault t equals the accepted length. All 5,146 accepted events re-encrypted. There was no complete panel to read and no candidate to verify as language. The two settings reaching three characters in all nine were s82/c1/W LUMIKKI FI spread (3,3,3,6,5,6,5,5,5) and single/F3U0/W SALAKIELI EN spread (all threes). The longest single prefix was six.

| Literal chart | Longest common prefix | Longest single | Legal events | Fault on first event out of 2,592 |
|---|---:|---:|---:|---:|
| EN dense | 2 | 6 | 1,112 | 1,722 |
| EN spread | 3 | 5 | 1,310 | 1,767 |
| FI dense | 2 | 6 | 1,199 | 1,677 |
| FI spread | 3 | 6 | 1,525 | 1,566 |

**Allowing holes.** Both traversals agreed on every support and first excess. [Per-stream results](../../results/work/W779/decision.json) retain the minimum alphabet and latest first excess over space values. [Histograms](../../results/work/W779/eyes.json) index alphabet size including the reserved space. Only 371 choices save even one of 82 positions. Zero fit at 37, 30 or 27.

| Stream | Settings before space | Settings needing at least 82 after best space | Space tests | Need 81 | Need 82 |
|---|---:|---:|---:|---:|---:|
| Eight keywords | 288 | 267 | 23,616 | 22 | 23,594 |
| All affine | 2,952 | 2,635 | 242,064 | 349 | 241,715 |

[Controls](../../results/work/W779/controls.json) took 0.523 s before the fork simulations. Explicit plaintext and injection enumeration on moduli 3, 4 and 5 made 459,842 forward trials. All 90,693 feasible and 70,530 infeasible tiny decisions agreed. All 48 supplied-key plants recovered the exact boundaries over 48,864 characters, 8,609 spaces and 432 panels. Each plant had just one admissible space value at its alphabet size given its correct digit stream, reader and shuffle. The late simultaneous boundaries were at t=77, after earlier spaces at different offsets. Their next four same letters produced identical ranks. This checks the mechanism on known constructions.

### Nulls and returns

The [115 full-menu controls](../../results/work/W779/nulls.json) took 254.523 s, the eyes 1.970 s. Every control failed both reading and 37-symbol support. The table counts controls matching or beating the observed extremum in its favorable direction. A small support would favor the proposed alphabet. Here **all** controls need at most as many symbols as the best eye result. The opening and rejoin masks alone do not rescue the proposal. There was no complete control panel. The 24 N3 packet settings rejected at a top fault received no downstream trial or replacement draw.

| Null group | n | Joint ≥3 | Sum ≥41 | Single ≥6 | Minimum support ≤81 | Support <81 |
|---|---:|---:|---:|---:|---:|---:|
| Relabelled | 8 | 8 | 5 | 8 | 8 | 4 |
| Deck heads | 8 | 8 | 5 | 7 | 8 | 3 |
| N3 | 99 | 98 | 59 | 97 | 99 | 13 |

**Forks.** The 2,304,000 planted edits took 1.832 s in the vectorized simulation and spot replay. [Histograms](../../results/work/W779/forks.json) have four rows k=1..4 and bins 1..40 plus censored. Keys are language (0 EN, 1 FI), mechanism (0 dense, 1 spread, 2 scattered keyword, 3 scattered affine), stop, reader/frame and orientation. For every cell three pairs were independently encoded by W721 and measured by a direct run scan. Passages are paired across mechanisms and cells. Pooling 96,000 edits per entry gives median X₄ and percentage returning within four. The fast returns in SD and U0 are consistent with table resynchronization. U1 retains the tail turn and is usually still apart at the cutoff. These rates are descriptive, with no exclusion rule for returns.

| Language and reader | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| EN SD | 2 / 78.36% | 4 / 55.08% | 6 / 30.26% | 7 / 10.12% |
| EN U0 | 1 / 74.03% | 5 / 47.24% | 7 / 24.20% | 9 / 9.43% |
| EN U1 | >40 / 0.15% | >40 / 0.84% | >40 / 0.44% | >40 / 0.28% |
| FI SD | 2 / 77.86% | 3 / 60.37% | 6 / 41.48% | 8 / 17.57% |
| FI U0 | 1 / 73.57% | 4 / 51.01% | 7 / 31.71% | 9 / 15.80% |
| FI U1 | >40 / 0.09% | >40 / 0.75% | >40 / 0.52% | >40 / 0.24% |

### Follow-up 1 results

[Private minima](../../results/work/W779/private.json) took 5.395 s. All nine panels independently exceed 37, even allowing one rank correction in each. For an ordinary-to-ordinary replacement the support can fall by one only if the removed code was a singleton. For a changed space decision one must recompute from the new start, a different effect. Backward suffix unions and explicit forward branching agreed on the minima for each packet and panel.

| Minimum including space | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| No damage | 44 | 46 | 49 | 44 | 54 | 50 | 50 | 50 | 48 |
| One rank change allowed | 42 | 43 | 47 | 42 | 50 | 48 | 46 | 48 | 46 |

[Controls](../../results/work/W779/private_controls.json) covered 24,390 tiny cases with explicit substitution, 20,408 improvements and 144 successful bilingual forced-boundary-error plants in 0.194 s. All 144 individual null panels also fail after one change (minimum 39), 99.340 s. The first combined driver reached its wait guard for the primary eye receipt after saving the controls, so the two phases are separate in the reproduction commands.

### Follow-up 2 results

[Final switch controls](../../results/work/W779/switch_controls.json) checked 8,938 positive and 122 negative tiny decisions, plus all 72 planted bilingual decisions (6.784 s). A traverses from E3, B from W3. When two paths reach the same endpoint using the same slopes, the one requiring a superset of the letters can be pruned. In the two-slope test, counts by space rank are existential over all pairs. A keyword-only path can choose any unused pair and still qualify.

* [K](../../results/work/W779/switch_K.json) rejected all 18 × 82 = 1,476 target cells. With arbitrary keyword and orientation changes between words, A and B visited 17,956,448 and 16,481,917 starts respectively. The 16 control packets had no passes and one cap on H0. CPU across all packets was 15.889 and 15.440 s.
* [M](../../results/work/W779/switch_M.json) rejected all 12 × 90 × 82 = 88,560 target cells and every cell on all 16 controls. The targets needed at most 501 and 690 nodes per cell. CPU across all packets was 11.290 and 15.496 s. Thus even a private choice among all six generated tables at each word start fails for a fixed keyword or slope.
* [D](../../results/work/W779/switch_D.json) rejected 2,943 of 2,952 target cells. Nine capped. On the 16 controls, 190 of 47,232 capped, the rest failed. CPU across all packets was 547.523 and 565.583 s. No accepted paths.

**Follow-up 2a.** [The alternate solver](../../results/work/W779/pairs_controls.json) checked the tiny decisions again, succeeded on all 72 planted switches and passed 12 fresh bilingual checks at the planted slope pair. The controls took 88.604 s. [K](../../results/work/W779/pairs_K.json) had an additional cap on single/F3U1 and 52 caps among controls. The K run used 70.042 and 38.919 s. These caps illustrate how strongly panel ordering affects exhaustive search.

For [explicit D pairs](../../results/work/W779/pairs_D.json), the first three relabelled packets had 9,803,592 cases each. R0 left five caps. R1 and R2 had zero. All other checked cases failed. Including K, those completed packets used 723.632 and 471.449 s. The first 900 s traversal limit was reached during R3. That partial packet, remaining controls and the eyes are UNKNOWN for this explicit enumeration. The running Python wrapper signalled the time limit by assertion. The reproduction wrapper now exits with a timeout message on that same native return code. No search parameters changed. The next proof decides the full union without requiring this enumeration to finish.

**Follow-up 2b.** A stronger single-panel argument settles both menus. For each space code, try panels in an order based on the number and cost of short keyword paths. Once one panel fails by two procedures, adding other panels cannot restore feasibility. A stores the first occurrences of values in word order and branches with a set of up to two slopes. B regenerates translated outputs from the forward permutations and splits on first use of a slope. A word consisting solely of space at j=0 cannot force use of a particular slope.

[Small controls](../../results/work/W779/single_controls.json) gave 13,874 positive and 186 negative tiny decisions and 24 positive switches in 4.026 s. [K](../../results/work/W779/single_K.json) obtained 1,476/1,476 single-panel proofs in 1,478 panel attempts on the eyes. [D](../../results/work/W779/single_D.json) obtained all 2,952 in 2,960 attempts. There were no capped eye attempts. All 16 controls also have complete single-panel proofs, including the cases with 17 capped D panel attempts that were resolved using other panels. K ran in 9.270 s and D in 313.577 s across the controls and eyes. These results rule out switch menus K and D even with separate nonspace charts, and in D with a separate pair of slopes for each panel. They do require the common space value. The original capped searches remain UNKNOWN on their own.

### Follow-ups 3, 4 and 4a results

**Repetition of the key is unnecessary for these exclusions.** On the 36 held masks no arbitrary digit stream fits the dense or equispaced alphabets. This also holds if the reserved space value can move to any unused rank at each within-word position, independent of how the letters move. The result relies on the support geometry. There is no assumption that a keyword was spelled correctly or had a particular length.

[Free-digit controls](../../results/work/W779/free_controls.json) gave 2,930 positive and 578 negative exhaustive decisions, plus 240 bilingual positives in 0.713 s. The 40 progression shapes absorb all 80 unit multiples of the 27- and 37-position spread charts. The 40 multiples of the 30-position spread add 20 shapes. [All 60](../../results/work/W779/free_all.json) failed for each matched packet, giving 2,160 target rejections in 4,586,627 scalar and 1,689,328 grouped states. On 16 null packets one case hit a cap. The [fixed-space check](../../results/work/W779/free_fixed.json) separately rejected all 216 cells on each of 17 packets. CPU totals were 1.041 and 1.895 s for the free placements, 0.046 and 0.053 s for the fixed placements.

[External-space controls](../../results/work/W779/outer_controls.json) gave 3,492 positive and 262 negative tiny decisions. All 140 ordinary-shape and 80 wider progression plants passed in 1.042 s including the tiny checks. Translation hits need only cover the **ordinary** values. Even when a marker is completely separate, a value cannot have been both marker and letter at one j.

| Allowed ordinary sets | Cases per packet | Earliest traversal outcome on eyes | Capped controls | CPU across 17 packets |
|---|---:|---|---:|---|
| [40 progressions of length 36, 20 spread each of lengths 26 and 30](../../results/work/W779/outer_36.json) | 2,880 | 2,879 paired failures, 1 cap | 1 | 3.809 / 9.905 s |
| [40 progressions of length 37](../../results/work/W779/outer_37.json) | 1,440 | 1,439 paired failures, 1 cap | 10 | 5.437 / 15.700 s |

Both target caps were s9/F3U0/I with step 21. The original grouped traversal rejected those cells in 1,088,974 and 1,828,340 states. The companion traversal reached two million, so the results above show them as unverified. [The independent word-position check](../../results/work/W779/age.json) refuted the **larger** cell in 14,820 and 6,820 states. This works because the next digit index and the table row are separate quantities. Visiting a later word start in one panel only adds restrictions to the same early digit indices in another. No rule refers to the order in which the panels are examined.

That check also rejected all ten outstanding control cases at the larger size. One of them, R6 s82/F3U0/W with step 1, contained both remaining control caps at smaller size or with the space included. Both new searches separately passed the 3,754 tiny checks and 220 plants. Total CPU was 1.435 s. The earlier attempts remain capped. The new proofs cover all cells of 3 and 4 by inclusion.


### Follow-up 5 results

**Any one of W1, W2, E3 or W3 suffices in 73 payload events.** Lengths are counted from c1 or c3 as appropriate, so the last required glyph is c73 or c75. A prefix is accepted when one chart can express it, including a partial final word. Failure is monotone as a prefix grows. The second number in each entry counts the space and stream choices still feasible one event earlier out of 265,680. Thus the minima are exact for the one-panel criterion.

| Panel | Size 27 | Size 30 | Size 37 |
|---|---:|---:|---:|
| E1 | 53 / 1 | 58 / 1 | 76 / 2 |
| W1 | 50 / 1 | 58 / 1 | 73 / 2 |
| E2 | 52 / 1 | 60 / 1 | 75 / 1 |
| W2 | 52 / 1 | 60 / 1 | 73 / 2 |
| E3 | 53 / 1 | 58 / 1 | 73 / 1 |
| W3 | 49 / 1 | 59 / 1 | 73 / 2 |
| E4 | 54 / 1 | 58 / 4 | 79 / 1 |
| W4 | 50 / 1 | 59 / 2 | 75 / 2 |
| E5 | 52 / 1 | 59 / 1 | 77 / 1 |

Run `python3 -B scripts/work/W779/proof.py --all` for a standalone check, or omit `--all` for E1 only. It constructs inverse permutations by reversing the swap order and jumps to each generator state from the seed. Until the first hit, a space choice behaves just like any other unseen value. Split off each new residue when it first appears, follow its forced resets and count the remaining absent values together at the 37th distinct residue. The [full run](../../results/work/W779/proof.json) took 4.337 s and also reproduced all literal lengths. The system Python repeated the standalone thresholds in 8.097 s. A separate [audit](../../results/work/W779/audit.json) processes all 7,380 choices at once per panel and packet with independent start offsets and membership flags. The histograms agree on every reported threshold and multiplicity. The final audit took 4.162 s and includes per-cell and pooled fork counts in the order sample size, median (41 means censored), return within four, censored, plus a size and SHA-256 manifest. The local dynamic libraries are rebuildable, with no committed binaries.

### Follow-up 6 results

Every normalized stream failed within E1's first 85 events. The [three-digit period](../../results/work/W779/period_3.json) and the [two interleaved progressions](../../results/work/W779/period_2.json) each contributed 19,849,248 tests on the eyes. After the shared constant streams, that is 39,695,544 distinct packet and schedule combinations, including the 242,064 original affine choices. All 16 controls also had zero feasible cases in each menu. Their last first-excess positions ranged from 80 to 91 and from 81 to 87 respectively.

The event scan and the segment scan compared the full array of first-excess positions for every packet. The latter subtracts the progression term before indexing first hits within each phase, then rotates the phase supports by the remaining starting digits. A binary search inside the crossing word locates the first excess. [Controls](../../results/work/W779/period_controls.json) gave 100,042 positive and 201,468 negative tiny checks plus 24 successful bilingual plants in 3.244 s. Both menus together cost 160.993 and 73.959 s.

### Follow-up 7 results

[All 4,096 draws](../../results/work/W779/charts.json) were distinct. Zero charts admitted a segmentation under any of the 36 matched masks. There were 147,456 eye decisions, no caps or disagreements, and 2,359,296 decisions on the 16 controls, also with zero compatible charts. Both procedures accepted all 48 bilingual positives. They took 77.098 and 119.187 s across the full run. The maximum target search was 39,275 individual events or 17,203 grouped states.

For the fixed eyes the compatible fraction of uniformly drawn 37-symbol charts has a one-sided 95% upper limit of **0.07312%** (rounded up). The sampling unit is one chart tested against the whole menu. If the true fraction is f, the probability of seeing zero is (1−f)^4096. A uniform 26- or 29-position nonspace set can be extended uniformly to 36 positions. Any existing decode remains valid after extension, so the same bound applies at those smaller sizes. A deliberately constructed alphabet need not resemble a uniform sample. The identical zero counts on the controls give no evidence of an unusual Eye fit.

The 31 compact result files total 380,780 bytes, with a largest file of 120,803 bytes. All parsed successfully and the manifest verified. No changes were staged or committed.

## Limits

* The exact contradictions assume the specified payload starts, physical readers, absolute clock shuffles, one space code and first-hit resets. They concern the stated menus separately. Combining their freedoms could change the answer.
* Unlimited shared digits with a completely arbitrary scattered alphabet remain open outside the tested shapes and sampled charts. The random-chart bound is conditional on the fixed data and sampling law. No numerical compatibility was interpreted as plaintext.
* Each cap remains UNKNOWN for that run. The single-panel and word-position proofs cover the stated decisions by different routes. The capped explicit-pair traversal supplies no eye result. No fitted recovery, uncribbed naming, planted-case gate or held-out claim.

## Next

1. Test the arbitrary scattered chart with a period-four restart key by branching only on the first hit of each phase and pruning by the union of required nonspace ranks. Budget 60–90 minutes for a capped decision and independent checks.
2. Test the generator convention that consumes the singleton at every 82-slot shuffle. Allow a fixed initial draw offset of 0..81 before the first held mask, deduplicating equal continuation states. Budget 30–45 minutes for the original support menu and matched controls.

WORK_SUMMARY id=W779 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
