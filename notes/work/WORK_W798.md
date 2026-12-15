# W798 — Can verse openings tell which letters trigger a swap? (Codex worker, GPT-6, 2026-12-15 00:36:42–01:20:08 UTC)

## Result

No pair of supplied Kalevala excerpts fits the two openings under the 216 settings. E1 reaches at most 16 of 24 reads, E4 at most 17 of 20.
Even an arbitrary starting deck cannot give a 64-character pair with the specified moves and letter orders.
On 864 genuine practice pairs, the short openings fixed 42% of the switches on letters seen. A typical pair still allowed 512 switch tables.
This tests two books and a particular way to generate exchanges. It gives no reading and leaves other sources and moves open.

## Test as fixed before running

Tier 1. This is a joint feasibility question about supplied excerpts only. The deal, common opening tree, forks and earlier nine-panel statistics have been exposed. No held-out claim. No Eye key selection, estimates of any unprovided text, fitted recovery or gate run. Keep counts and checks only. Owned paths are this note, `scripts/work/W798/`, `results/work/W798/` and ignored `generated/work_W798/`.

Earlier work. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for verse openings, swap partners, keyed order, two-class deck, near-class hybrid, Kalevala and the related W numbers found the October hybrid and two-class studies and other Kalevala tests, no identical screen. [W714](WORK_W714.md) gives each letter a choice between two whole tail moves with a held card. [W675](WORK_W675.md) tried assigned actions. [W773F](WORK_W773F.md) and [W780](WORK_W780.md) study random sparse exchanges by statistics. Here one generated pair belongs to each letter, and both its fixed switch and its distinct reader must work across two resets. No copy premise beyond the supplied text.

* Read only the batch 52 input files. Compare all nine arrays in data/derived/messages.json with base-five reconstruction from data/derived/trigrams.csv in natural order. Check common 66,5 and the opening tree including 24/20. Rebuild results/work/W671/deck.json by descending i=82…1 from identity and s=234899046, p=2147483647. Before each draw set s=16807s mod p, exchange i with floor((i s+floor(p/2))/p). Check slots 74…82 against c0 and stops D9 at 1465118639, D at 278659395 and D after one R(1) at 1914101305. From each stop shuffle fresh 0…82 twice in succession by the same 82 draws per list, S then Q. Try S and its inverse, keeping Q forward. At c1 and separately c3 reset each panel to unchanged B as in W777. Preserve earlier fields externally. No top swap or reserved reader. Clock zero is the first tested character. The no-repeat rule concerns successive emissions, with external seam repeats recorded separately.
* Take the full data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately including front/back matter. W714 NFC uppercase with runs outside A–Z (plus ÅÄÖ for FI) replaced by single spaces, trim, retain space last. For A=27,30 use ordinary order and eight W709 KEYWORDS, keeping distinct in-alphabet characters in encounter order then unused characters in ordinary order. Index i from zero in that order. Menu 3 stops × 2 orientations × 2 frames × 2 books × 9 orders = 216 cells. No post-selection by order.
* Every word start with 64 characters available, including the first word. Ordered pairs in one book, equal offsets allowed. E1/E4 at 24/20, then 40/40 then 64/64 at the same offsets. Identical substrings at different offsets count separately. Count a given pair once per tier and cell regardless of the number of fitting assignments. Local failures reject every pair involving that offset. Use W714's local lists and shared-prefix split test, joining surviving starts with both reader and switch constraints, preserving all possible decisions. Cap at 2,000,000 distinct candidate joins per cell, 25 CPU minutes per implementation across the search. No negative on a cap.
* Print from the letter's reader before each update. Gather new[j]=old[S[j]] for the oriented S, then, if enabled, exchange Q[i] and Q[i+A]. Force the slot of the observed card, with an injection shared across resets. Require R disjoint from S(R). For each active letter at r, exclude the position of its printed card after the update from the entire R, including still unused readers. Defer a new bit until it can affect a later observation. At termination take undecided bits off unless already required elsewhere. Count size-A independent sets along S cycles with forced readers and excluded positions. Require a positive count. Check by independent inverse-position traversal, small exhaustive injections and bits, and physical regeneration for witnesses in memory.
* Controls first. Use labelled deterministic streams rooted at Python Random(798). Require 48 fresh bilingual 64+64 practice pairs (24 per book), including repeated letters late and cases impossible with all exchanges off. Add individually possible excerpts that fail jointly, including conflicting reader assignments. Test multiplicity and cap behavior. As in batch 47 also describe X₄ on 2,000 edits per language and k=1…4, cycling through stop, orientation and order, independent uniform legal banks (W777), fair enabled bits when safe, otherwise off. Shared 20-character burn-in in an 80-character Kalevala window, replace k characters by another window with different first and last, then share the rest. X₄ is the first offset 1…40 with four equal consecutive outputs, else censored. Expect quick returns from sparse changes. Report medians and shares ≤4, no test of fit from these edits.
* Run the same menu on the first 1,000 eligible starts per language on each of eight shared uniform body bijections from c1 on, preserving c0, and eight uniform head permutations applying the same index order to slots 0…73 in D9 and D, preserving 74…82. Hold generator instructions fixed. Include a same-size actual comparison. Check joint renaming of B and cards leaves results unchanged. Report counts descriptively. A checked 64/64 pair anywhere on the eyes is UNCLEAR, never a reading. NOTHING requires agreement on zero 64/64 pairs and complete coverage with controls passing. Failed checks or incomplete cases remain UNKNOWN and the verdict UNCLEAR.

### Follow-up 1 — loosen both the switches and the text boundaries

Fixed after the primary result (neither local list reached the base). Take all contiguous starts with 64 available characters, including midword and separator starts, in each original book and in that book with every space deleted. Keep A, pair indices and orders fixed even when no spaces are printed. Permit the letter's exchange independently at **every visit**. Drop both safety conditions. Give different cards independent choices at every update as a further necessary test. Keep letter placement fixed and injective. For each panel separately find the possible reader set for each occurrence, intersect these sets per letter, and reject empty domains and duplicate singleton readers. Check by two constructions, union at each exchange in rotating coordinates and independent paths from initial card positions. Count surviving offsets at the three requested lengths and flag any surviving 64 pair for joint checking. No 64 on one side suffices even for mixed spacing across resets. A relaxed survival is inconclusive, no change to the primary verdict. Check positive changing-switch cases and tiny brute enumeration of reachable sets, then the same comparison packets using the first 1,000 eligible starts of each variant. Keep the cumulative CPU and join caps.

### Follow-up 2 — could another starting deck save the rule?

Fixed after Follow-up 1. Keep the primary word starts, paired S and Q, frames, keyed orders and permanent bits. Free the **entire** starting deck. Any two equal glyphs in the same 64-character panel force a path from the reader at the earlier time to that at the later time, following the supplied intervening letters. No starting deck appears in this relation. A contradiction on even one connected group of such relations suffices. Test the most constrained connected group per local excerpt by paths in both directions. Keep injectivity, separation and post-swap safety among assigned readers. Permit different groups to choose independently, ignore untested glyph inequalities and unused readers as needed. This is a necessary screen. Count local survivors and the resulting pair bound. Where the product permits, check the combined equalities, including cross-panel repeats at a shared reset and the required initial split. A relaxation survivor is unresolved. A checked failure excludes arbitrary starting decks only within this supplied menu.

Use independent traversals from opposite ends of the relations, exhaustive small decks and plants with independent starting decks. Pilot the first 1,000 word starts per book with both implementations and the 16 comparison packets, checking exact invariance to label permutations and starting deck changes. Because these comparisons are equality-only, reuse identical relation graphs after verifying identity. If the estimated full cost is prohibitive, report the pilot separately, then predeclare any stronger method before applying it. Two million distinct candidate joins per cell and the same cumulative CPU caps. No effect on the primary decision.

### Follow-up 3 — remove the keyword restriction for sparse switches

Fixed while the free-deck scan runs. Restore the original decks, generated pairs and legal placements. Allow **every** bijection from alphabet to generated pairs, independently of any keyword. For each of the 24 book, stop, orientation and frame cells, test only the necessary 64-character E1 excerpt condition at all original word starts. Count distinct offsets with multiplicity. A bound k limits the number of enabled letters that matter in this excerpt. All unused pairs can be assigned arbitrarily and left off for this necessary test. A checked absence at k excludes any joint fit with at most k active letters. A pass has no attribution or joint meaning.

Use the equality patterns of supplied text to index prefixes. While tracing an observed card, a still unbound earlier letter may move that card through just one of the disjoint Q pairs at that step. Partition on making that assignment or forbidding only this particular pair for that letter. Enforce permanent choices, distinct pairs, reader safety and legal bank completion. Verify independently with the transposed ownership relation and direct slot steps versus rotating coordinates. Check exhaustive tiny injections, orderings and switches, full-size plants with non-menu orders and late switch reuse, and multiplicities. Apply to batch controls on the first 1,000 starts. Pilot at k=4. Increase by two while practical, with a final one-step refinement if affordable. Budget the next complete rung from pilot costs and the cumulative 25 CPU minutes per implementation. Only complete checked rungs count, with interrupted work UNKNOWN. No further use of any surviving assignment.

### Follow-up 3 extension — which offsets need an activity limit?

Fixed after the k=8 scan. On the final affordable rung, also mark each supplied prefix reached just before an otherwise eligible activation would exceed k. Mark all its descendants. No later activation can alter reads already checked on that branch, because every prior encounter with an unbound decision either fixed that pair or permanently ruled it out. Therefore a rejected start **outside** this union has a certificate for any activity, not just ≤k. Inside the union make no such inference. Check both marks and actual hits independently, and test coverage of all higher-activity toy witnesses and practice plants. Try k=10 on the first 1,000 starts to size the extension. Use k=9 for the full check if the projected cost of 10 plus controls exceeds remaining CPU. The extension measures coverage, with no reinterpretation of the earlier decisions.

### Follow-up 4 — how many changes could the word starts tolerate?

Fixed before measuring edit bounds. Keep the primary 216 cells and original starts. Permit arbitrary switch timing, omit separation and injectivity. Consider 64 supplied letters per panel. Retain the **first** occurrence of each distinct printed glyph. For the unedited text compute each retained card's set of possible readers under independent optional switches as in Follow-up 1. For letter a let H(a) be the largest number of its retained sets covering one slot. Put M = number of distinct printed glyphs minus the sum of H(a) over letters.

One substitution can spoil its own supplied read. Its actual exchange can strike at most two cards. Simulate all other updates identically on the unedited side, skipping the update's exchange at every substitution. Each card never struck by an exceptional exchange follows exactly its real path, and has at most one retained read. Therefore at most 3d retained reads could escape the domain test for d substitutions. The unaffected reads still share a reader per letter. Necessarily 3d ≥ M. Even an arbitrary exchange at each substituted position is covered. For extra exchanges leaving the supplied letters unchanged, each exceptional exchange costs at most two retained cards instead. These are lower bounds, never estimates of the true edit count. Add the separate per-panel lower bounds **within** a setting before minimizing over settings.

Check by two methods for domains and counts, exhaustive or supplied edited toys and full-size practice cases. Run the same 16 controls and restricted comparison on the first 1,000 starts, then full if affordable. Record the minimum certified changes (a truncated lower bound is allowed if identified), no plaintext guesses or significance. No indels in this arm. Keep both CPU caps.

### Follow-up 5 — would genuine openings identify the switches?

Fixed before drawing new cases. Synthetic only, with no selection for difficulty. Draw eight independent pairs for every language × stop × orientation × order (864 pairs). Frames do not affect a reset practice pair. Use the same legal bank sampler and fair safe switches as for X₄, and two independent uniform eligible word starts with replacement. Keep the true generator setting and order supplied. Test 24/20, 40/40 and 64/64. For every letter **seen so far**, ask if a legal opposite bit can explain both excerpts with unrestricted replacement of all other switches and reader positions. Count a switch as forced only on exact rejection by both algorithms. Report forced active and inactive fractions, all-seen identification by pair, and how often a single legal toggle at unchanged settings already proves ambiguity. Exclude unseen letters from the denominator. Check containment over lengths and compare to exhaustive toy switch and reader tables. No inference about recovery on the eyes and no gate credit.

### Follow-up 5 extension — count simultaneous possibilities

Fixed after learning that a single toggle explains most individual ambiguity. Replay the same 864 synthetic pairs. At each length count the distinct **complete vectors on observed letters** consistent with a legal reader completion. Count separately with the true full reader assignment held fixed. No multiplication by unused letters or alternative reader completions. A complete switch vector uniquely forces the observed readers via the printed cards. Off for unseen letters always suffices. Also count independently switchable letters whose legal toggle never touches a later printed card in either excerpt, yielding a simultaneous lower bound of 2 to that count. Compare all counts to exhaustive small cases and independently recheck the full counts by branching at first use versus resolving only decisions that touch future cards. Report descriptive medians, uniqueness and how often the fixed-reader count attains the lower bound. If either route is too costly, only checked strata count. This is a practice identifiability calculation.

### Follow-up 6 — arbitrary placement of spaces

Fixed after the two whole-book spacing conventions failed. A substitution bound cannot address changed word breaks. Restore the primary S, Q and nine orders, retain injectivity and separation of the readers actually encountered. Drop bank completion and post-exchange safety and allow switches to vary by visit. Remove spaces. From **every** offset of the stripped books test all possible insertions of any number of spaces, even at the ends or adjacent. The all-space word counts once. Test the necessary E1 length 24 condition only. If any survive, these are relaxed local cases without joint credit. Absence suffices to rule out a joint fit. Use a trie of actual stripped letters because the generated pairs depend on the names. Check by physical deck and inverse card positions, tiny exhaustive masks and injected plants. On comparison packets use the first 1,000 stripped offsets per language. Pilot for cost, then widen to all offsets only if affordable. Same cumulative caps and no change of primary verdict.

### Follow-up 7 — one local change that shifts the letters

Fixed after Follow-ups 4 and 6. Restore original starts, including those with only 64 characters remaining. Test E1 alone, since a local failure suffices. Allow one insertion of any character, one deletion, or one reversal of adjacent letters. For insertion do not infer a letter. Drop the read constraint there and allow any subset of Q pairs to exchange, even independently along different card paths. Use the same relaxation as Follow-up 1 on all other letters, with no safety requirement. For deletion require only 63 reads and consume all 64 supplied characters. For insertion require 64 reads and consume 63 supplied characters. For reversal require 64. No competing reading or new primary verdict from relaxed survivors. Apply to every original cell and the 16 packet comparisons on the first 1,000 starts, subject to the remaining CPU budget. Check synthetic cases of each kind and compare full enumeration of edit locations on controls with short-circuiting at the first unedited failure. Replay by independent physical-position and projected-coordinate domains.

## What was run

All code is under `scripts/work/W798/`. Run from the repository root on this Mac with the existing Python 3.9.6 and clang++. Use the following setup. Bulk output consists only of rebuildable local libraries and compiler cache. No inputs were fetched. Receipts below are relative to [results/work/W798](../../results/work/W798/).

```sh
set -e
mkdir -p generated/work_W798 results/work/W798
export TMPDIR="$PWD/generated/work_W798"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/clang"
work=scripts/work/W798
for src in search reach ties orders edits bits vectors spaces shift
do
  clang++ -std=c++17 -O3 -Wall -Wextra -dynamiclib "$work/$src.cpp" -o "$TMPDIR/$src.dylib"
done
clang++ -DFRONTIER -std=c++17 -O3 -Wall -Wextra -dynamiclib "$work/orders.cpp" -o "$TMPDIR/frontier.dylib"
python3 -B "$work/practice.py"
python3 -B "$work/run.py"
python3 -B "$work/relax.py"
python3 -B "$work/free.py"
python3 -B "$work/free.py" --full
python3 -B "$work/orders.py" checks
python3 -B "$work/orders.py" pilot 4 25 25
python3 -B "$work/orders.py" full 4 25 25
python3 -B "$work/orders.py" null 4 25 25
python3 -B "$work/orders.py" pilot 6 25 25
python3 -B "$work/orders.py" full 6 50 50
python3 -B "$work/orders.py" null 6 70 70
python3 -B "$work/orders.py" pilot 8 50 50
python3 -B "$work/orders.py" full 8 140 175
python3 -B "$work/orders.py" null 8 145 185
python3 -B "$work/changes.py" pilot 40 40
python3 -B "$work/changes.py" full 180 180
python3 -B "$work/bits.py"
python3 -B "$work/orders.py" checks --frontier
python3 -B "$work/orders.py" pilot 10 40 40 --frontier
python3 -B "$work/orders.py" full 9 225 220 --frontier
python3 -B "$work/orders.py" null 9 220 225 --frontier
python3 -B "$work/vectors.py"
python3 -B "$work/spaces.py" pilot 25 25
python3 -B "$work/spaces.py" full 500 85
python3 -B "$work/shift.py" pilot 25 25
python3 -B "$work/shift.py" full 100 105
python3 -B "$work/verify.py"
```

`common.py` takes the books, decks, panel hashes and checks from W714/inputs and W709, the join counter from W714/search and just the cycle sampler definitions from W777/model, avoiding that script's directory creation. W714/join supplies the initial split predicate. The W714 trie is used in Follow-up 3. W767 provides the edit and X₄ conventions. For each arm use Python Random on the string W798/root/tag where root is the decimal value of Random(798).getrandbits(128). The tags in code separate head and label permutations, practice case numbers, edits and checks. The two searches compare decisions in memory and retain no Eye assignments.

### Cost and reproducibility

CPU seconds from the paired search counters, including the comparison packets. The left column for the primary test uses physical cards. For each follow-up the columns are the script's two independent routes, in order.

| Search | First | Replay |
|---|---:|---:|
| Primary | 51.22 | 4.51 |
| Changing switches and alignment | 10.73 | 20.05 |
| Arbitrary starting deck | 211.98 | 599.63 |
| Arbitrary letter order, including pilots | 368.94 | 514.04 |
| Edit bounds | 103.83 | 111.74 |
| Practice switch identification and counts | 7.46 | 4.42 |
| All space insertions | 174.67 | 16.30 |
| One local shift | 34.76 | 64.81 |
| **Total** | **963.59** | **1,335.51** |

The 1,500-second cap is per route. These counters measure the search, excluding setup, compilation and separate control generation. The primary practice driver and two arbitrary-order control drivers additionally used 4.45, 13.09 and 12.81 CPU seconds. An interrupted duplicate launch during development, discussed below, ran for under 30 seconds. No reported decision hit a cap. The two routes share generator inputs. Separate batches sometimes ran concurrently, at most two heavy processes. The final audit checks 46 receipts totaling 911,145 bytes, largest 141,832 bytes. Clang syntax and warning checks pass for both build modes.

## Results

### Primary decision

The two representations of all 1,036 glyph values agree, as do the 36 opening lengths. All nine c0 values match slots 74…82. Both forward and reverse swap-log constructions agree on each fresh shuffle. No alias after removing within-pair orientation. The base deck after 82 and 83 calls is identical, the continuation differs. All 12 oriented S and alphabet combinations admit banks. Counts before assigning names range from 403,886,912,153,384 to 5,757,536,773,278,648.

| Book | Normalized length | Starts | Ordered pairs per cell | c1 E1 / E4 | c3 E1 / E4 |
|---|---:|---:|---:|---:|---:|
| EN27 | 804,424 | 145,983 | 21,311,036,289 | 15 / 17 | 16 / 16 |
| FI30 | 539,802 | 71,536 | 5,117,399,296 | 15 / 15 | 14 / 14 |

Last columns give the most reads reached before the first unavoidable contradiction, over all settings and starts on each side separately, before completing unused readers. The earliest failures occur on read two. Median matched lengths across the eight table entries range from three to six. No start in either book reached its base length. Thus 46,984,104 local trials decide all 2,854,271,043,180 cell and offset pairs. **Zero** candidates require a join. All three joint counts are zero. No partial result was extrapolated. No literal output was selected or read.

* `search.cpp` uses physical decks in one search. A switch which exchanges no card still to be read can wait. Its safety condition is independent of when the switch becomes forced, since the landing always comes from the same reader. The other search traces each observed card from its starting slot through earlier inverse gathers and branches only on an encountered exchange. Readers stay injective and bits persist across resets. The two searches agreed on every offset's last surviving depth and terminal status. They use `banks.hpp` to count completions by a two-state cycle recurrence and independently by removing forced vertices and neighbors, multiplying the remaining path and cycle counts. Untouched letters can be assigned arbitrarily to the remaining sites. Every accepted branch undergoes direct forward replay.
* The restricted comparison reached 13 / 13. The eight body permutations reached at most 16 / 15 and the eight head permutations at most 15 / 14. All had zero base hits in all 216 cells, as did their common-size actual comparison. There are zero equal external seams on the actual input. The third label permutation (index 2) has 108 equal seams, retained because the external fields do not update this deck. Joint renaming of cards and deck preserved every restricted local depth. See `summary.json` and the packet files. Rows in `full.json` give A, stop and direction with order index (0 ordinary), frame, equal seams, two offset histograms indexed by matched length (then failed completion and success), candidate joins, split rejections and the three joint counts.
* `controls.json` confirms 124,962 forced/forbidden bank counts, 6,960 positives and 582,864 negatives across all four-card gathers, unordered-endpoint pair tables, two-character text pairs and wire pairs. A further 12,998 small repeated-use cases passed with switches fixed off and free. All 48 full-size positives needed at least one exchange. Duplicating both offsets gave four pairs per tier and a limit of three triggered the cap. Equal-offset cases passed. All 48 conflicting-reader pairs failed at base. A second 48 shared the **same readers** but had one switch toggled on the right, with the first altered glyph at index 30…62. Individually legal, all 48 passed jointly at base, 34 at 40 and zero at 64. Thus a real joint check can reject a pair very late.
* W767 edits, 2,000 each row and k, no censoring. The median X₄ was k in each group. The counts with X₄ ≤ 4 follow. Sparse changes frequently allow a quick return, which supplies no source identification.

| Language | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| English | 1,957 (97.85%) | 1,821 (91.05%) | 1,610 (80.50%) | 1,361 (68.05%) |
| Finnish | 1,931 (96.55%) | 1,820 (91.00%) | 1,613 (80.65%) | 1,396 (69.80%) |

### Follow-up 1 results

In coordinates z=S^t(r) the unexchanged card stays put. At each optional exchange merge the possible paths meeting either rotated endpoint. The second route applies each inverse gather to a list of reachable positions. Both agree on 11,664 tiny domains against enumeration, 108 changing-switch plants and all 533,662,776 full local tests. These are upper bounds on possible lengths. A real shared decision cannot fix an empty intersection or a singleton collision.

| Book and spacing | 64-available starts | Maximum E1 / E4 |
|---|---:|---:|
| English, spaces | 804,361 | 19 / 19 |
| English, joined | 658,368 | 19 / 19 |
| Finnish, spaces | 539,739 | 17 / 18 |
| Finnish, joined | 468,193 | 18 / 19 |

No local base hit anywhere, including both null menus (maxima 17 / 16 for each kind) and restricted actual (16 / 16). Thus no cross-spacing join can help. See `relaxed.json` and `relaxed_full.json`.

### Follow-up 2 results

**No starting permutation can repair the specified 64/64 pairs.** At each reset a glyph occupies one initial slot. A repeat at t and u within a panel requires its reader at t to move to its reader at u by the intervening updates. For a cross-panel repeat, reverse the first path back to reset, then follow the other forward. This cancels B. The 64-character E1 excerpts impose 22 successive-repeat equations at c1 and 21 at c3. E4 imposes 20 at either start.

Connect the supplied letters at the ends of each equation. Choose the component with most edges minus vertices, breaking ties by most edges then smallest letter. Enumerate each possible root reader and impose every edge in that component. A path dictates the next reader, branching on a new switch only where its exchange could affect the path. Unassigned letters need not meet safety constraints until their reader is encountered. The full rule implies all these checks. Ignoring the other components, different-glyph inequalities and spare readers only weakens the test.

| Setting | E1 local | E4 local | Candidate pairs | Correct initial split | Joint survivors |
|---|---:|---:|---:|---:|---:|
| EN c1 | 6 | 327 | 29 | 0 | 0 |
| EN c3 | 57 | 209 | 210 | 206 | 0 |
| FI c1 | 1 | 5 | 0 | 0 | 0 |
| FI c3 | 1 | 14 | 1 | 1 | 0 |

Counts include every offset within each cell. The largest product in a cell was 18. Equal outputs from reset force equal supplied letters until the first split, by injectivity and the permanent update. At c1 the first two letters must agree and the third differ. At c3 the first letters must differ. All 207 remaining pairs failed the connected-group test with cross-panel equalities. These are counts of necessary conditions. No reconstruction of B was attempted.

`ties.cpp` uses rotating coordinates and skips to the next possible exchange, or reverses the root edge and uses literal signed moves. Accepted local relations also trace back to identical initial slots. During practice, a ban check erroneously compared occupied readers against their own separation exclusions. Corrected to check just the new landing before screening. The first toy set had only impossible cases, and a revision did not always link both letters. Correcting the toy construction gave 190 possible and 1,610 impossible examples with full enumeration. Both routes also accepted 108 practice cases locally and jointly with random B. A shell sequencing error also started a duplicate full command during the toy revision. A process lookup for that duplicate was blocked. I stopped it through its own terminal. Its results are unused. The reported full run followed all corrected checks. The first 1,000 starts yielded one E1 and four E4 local passes across different cells and no pairs. All 16 packets have exactly the same equality graphs and generator settings, verified for 3,456 cells, so they have identical results by construction. See `links_pilot.json` and `links_full.json`.

### Follow-up 3 results

For arbitrary order the relevant part of a word is its repeat pattern. A partial one-to-one assignment of readers to active pairs always extends to an ordering, since inactive letters can take any leftover pair. The two traversals in `orders.cpp` use the same gap trie of supplied words. The first tracks excluded pairs per reader in rotating coordinates. The second follows literal card positions and tracks possible owners of each pair. The negative branch forbids just one assignment. Neither traversal makes a choice for a letter outside the supplied prefix. Counts agree for each offset and at each depth. Exhaustive tiny checks gave 24,972 positive and 881,780 negative decisions, including multiplicity. Of the positive queries at the unrestricted toy limit, 8,165 required at least one active letter. All 48 full-size practice cases used duplicate starts, an ordering outside the menu and an active letter repeated late. All failed at zero exchanges and passed at one.

Here k counts enabled letters which matter for E1. The full scans at k=4, 6, 8 and 9 examined 1,476,063, 49,885,209, 728,340,259 and 1,980,281,322 card-path endpoints respectively **per implementation**. None admitted any E1 start. These counts include internal contradictions. Every rung covers 2,610,228 cell-start combinations. They are nested, so their coverage does not add. A k=10 pilot on the first 1,000 per book also missed. Its 147,743,833 endpoints compared with 63,319,342 at k=8. Given the much larger growth from pilot to full at k=8 than at 6, a full k=10 plus controls risked exceeding the cumulative budget. The last full rung was 9.

At k=9, a tenth activation could still affect 189,896 English and 48,898 Finnish combinations. The other 2,371,434 / 2,610,228 (90.85%) fail for **all** activation counts. This proportion refers to E1 starts counted across 12 settings per book, with no frequency interpretation for switch tables. The marked starts have no such guarantee at higher activity. The two traversals agree on the marked offsets. Exhaustive toy checks confirm that every positive above the bound has a mark or already passes. See `orders_*.json` and `frontier_*.json`.

No comparison packet admitted any E1 at 4, 6, 8 or 9. At 9 the offsets still needing a higher-activity check number 2,134 / 24,000 on the restricted original, 17,513 / 192,000 on body permutations and 18,065 / 192,000 on head permutations. The numbers are descriptive. The k=10 pilot was for cost only.

### Follow-up 4 results

**At least 11 substitutions across the two 64-character excerpts** are needed even with switches allowed to vary at every visit. This is a lower bound on the number of changes at fixed offsets and clock positions. It does not show 11 would work. For a different relaxation keeping the supplied letters exact and allowing exceptional extra exchanges at any times in the message body, at least 16 such exchanges in total are necessary. The two bounds do not add.

| Setting | Minimum M, E1 | Minimum M, E4 | Paired substitutions ≥ | Paired extra exchanges ≥ |
|---|---:|---:|---:|---:|
| EN c1 | 14 | 15 | 11 | 16 |
| EN c3 | 15 | 16 | 11 | 16 |
| FI c1 | 15 | 17 | 11 | 17 |
| FI c3 | 16 | 17 | 12 | 17 |

The first two columns may attain their minima in different cells. The joint bounds keep each pair in one cell. `edits.cpp` counts overlapping reader sets by bit planes. The other route keeps possible glyph occupants and the inverse relation under each optional exchange, then tallies each reader directly. The methods agree for every offset. Checks cover 160 small decks, 1,080 full-size examples with 0, 1, 2, 4 or 8 edits or extra exchanges and an independent Python implementation. The restricted actual bound is 12 substitutions or 17 extra exchanges. Bounds across comparison packets are 11–12 and 16–18 respectively. No unusual closeness claim follows. See `edits_controls.json` and `edits_full.json`.

### Follow-up 5 results

For each supplied practice letter, `bits.cpp` requires the opposite switch setting. Requiring a swap also pre-binds its reader in turn at every site reachable on its first appearance, with its landing forbidden. The two engines passed 30,428 conditional toy decisions and agreed on every switch in all 864 practice pairs. Forced sets never shrank with length.

| Lengths | Forced on / active | Forced off / inactive | Share of seen bits forced | Pairs with one table | Median tables |
|---|---:|---:|---:|---:|---:|
| 24 / 20 | 2,819 / 6,805 | 3,004 / 7,031 | 42.09% | 0 / 864 | 512 |
| 40 / 40 | 5,542 / 7,925 | 5,753 / 8,144 | 70.29% | 1 / 864 | 32 |
| 64 / 64 | 7,427 / 8,548 | 7,621 / 8,805 | 86.72% | 58 / 864 | 8 |

Each fraction pools occurrences of **letter types per pair**, one vote for each seen letter regardless of repetition. At 64 the uniquely determined pairs split 16 English and 42 Finnish. Simply flipping the one tested bit without changing readers or other switches explained 7,727 / 8,013, 4,662 / 4,774 and 2,279 / 2,305 ambiguous decisions respectively.

`vectors.cpp` counts complete switch vectors. In one route, assignments that never touched a future card remain free until the end. Only a switch whose own print lands on an endpoint can add a new exclusion beyond separation. Count these cases by independent-set completion, multiplying by two for each remaining free choice. A second route tries both choices at first use, then checks remaining capacity on cycle runs. The counts agreed on 4,966 exhaustive toy comparisons and all practice cases. The separate bit tests reproduce the same forced totals.

If each of several legal flips never touches a later needed card on the original path, all subsets work simultaneously. For every future observed card, induction leaves its path unchanged by every flipped move prior to its read. With the true readers supplied, that simple count is already exact for 859, 857 and 855 of 864 pairs respectively. Allowing all readers increases the count on 236, 101 and 24 pairs. Thus the main source of ambiguity here is that many switches never affect an observation. See `identification.json` and `vectors.json`.

### Follow-up 6 results

No E1 base hit, even allowing every possible placement of spaces. From 658,431 English letters and 468,256 Finnish letters, the two frame maxima c1 / c3 are 20 / 19 and 18 / 17 respectively. With L stripped letters a setting covers 1 + Σ from j=1 through 24 of (L−j+1) × binomial(24,j) offset and spacing combinations. This is 2,041,448,501,298,924 across settings, pruned by prefix, with repeated offset text counted separately.

Adapted [W714's spacing idea](../../scripts/work/W714/spacing.cpp) to actual names. A space leaves the stripped-text prefix unchanged. Each non-space letter consumes the next character. After a reader is used, only its own letter can read there. A physical search branches on an exchange of cards still needed later. An inverse search decides a previous visit only when a later read passes through its pair. The two agreed on 12,960 exhaustive small decisions (5,725 positive), 108 plants, the comparison packets and all actual cells. Maxima on the first 1,000 offsets were 15 actual, 19 across label permutations and 18 across head permutations. See `spaces_pilot.json` and `spaces_full.json`.

### Follow-up 7 results

Neither a single insertion, a deletion nor an adjacent reversal can rescue E1 in the 216 cells. The longest prefixes surviving the respective necessary conditions were 22, 20 and 19 reads. The comparison lengths were 64, 63 and 64. The unedited relaxation reached 18 on these word starts. The 23,492,052 E1 trials cover 64 possible insertion sites, 64 deletion sites and 63 reversals, or 4,486,981,932 placements. An edit starting after the first failed read cannot repair that read.

For an inserted symbol, `shift.cpp` drops the reader test and allows each card to take either branch of whichever pair contains it. Neither route guesses a character. On 1,512 practice cases both agreed with trying every location, including the first and last and checking all counts. All 16 comparison packets missed too. Their maxima were 21, 18 and 17 respectively, versus 18, 17 and 18 on the same first 1,000 actual starts. See `shift_pilot.json` and `shift_full.json`.

## Limits

This is a finite supplied-passage exclusion. The proposal could be wrong about the books, letter normalization, initial alignment, paired indices, reset convention or common gather. The relaxations were tested separately. For instance, freeing the starting deck and freeing the letter order simultaneously is UNKNOWN. The comparison packets use only short sections of the books and show that a miss is ordinary. There is no statistical lead, fitted Eye recovery, gate credit or decoding of any unprovided text. The practice ambiguity rates depend on the chosen books and legal-switch distribution.

All prescribed comparisons and seven follow-ups finished. I stopped before an hour because the remaining useful extension is a higher-activity arbitrary-order search. Even the last complete level with comparisons used 338.60 replay CPU seconds, more than twice the remaining allowance before setup. A smaller repeat would leave the same ambiguity.

## Next

Test only the 238,794 marked E1 setting and offset combinations for higher activity, using conflicts on repeated readers to prune before activating another pair. Estimate 60–90 minutes for a new pilot including independent verification and packet comparisons. Exhaustion at unrestricted activity is uncertain.

WORK_SUMMARY id=W798 verdict=NOTHING readable=no gate=none eye_data=yes minutes=43
