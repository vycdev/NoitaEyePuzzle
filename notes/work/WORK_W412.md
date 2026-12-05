# W412 — Start crib continuation at the first verified move (Codex worker, GPT-6.2 Sol, 2026-12-05 10:17:59–11:13:53 UTC)

## Result

Early handoff qualified 3 of 4 fresh English plants. All four outputs were readable and independently reproduced every glyph of the nine bodies.
The four reads recovered 994, 1,026, 1,027 and 1,022 of 1,027 characters. The 994-character read missed the threshold because the frozen scorer preferred a legal `k`/`v` transposition.
All four wrong-root and four same-opening Euler controls yielded zero legal reads. The batch-first diagnostic delivered two reads meeting the same text and replay thresholds before its cutoff.
The result supports early handoff with synthetic, supplied equality cribs. It gives zero owner-gate credit.

<details>
<summary>Four distinct selected synthetic texts, each in natural body order</summary>

**Plant 1 · early · 994/1,027**

```text
t rs through the halls om room in welcome thereupon wild lemminvainen rolled his kessel in the har
t rs through the halls od my hemminvainen rolled he mighty lemminvainen rolled he mighyoung vullerko l
t rs through the halls ohe young  hemminvainen rolled he mighongwild lemminvainen rolled he mighsprings in days of su
t o i on my necv the cloav of lempo might protect me from all ekil though a hundred foes assail me th
t o ianorich to wander heaths in which to roam at pleasure there are viryos there are varyos and of beasts a countless number with their
t o iov his coal blacv locvs and answered all the tables here are empty and the feasting time is oker all the beer has left
t o ianore centre po eagle thus addressed him whither art thou driking re are viryos there are varynen vauvomieli spav
t o ianore centre poe existence happy i that thou art likit thou dtriking re are viryos there are varynen vauv tuoni to
t o ianore centre powing swam whappy i that thou art likit thou driking re are viryos there are varyl at last app
```

**Plant 2 · early and batch · 1,026/1,027**

```text
taforged from magic meta come fair maiden to my snow sledge in these fur robes rest and linger eat
taforged from magic metaxo er t in these fur robeains rushige in these fur robeains rurests blowing wa
taforged from magic metaisters kur t in these fur robeains ruens sledge in these fur robeains ruone day and then a se
tatheeasure of my mother s household broken virtue of my people ilmarinen s wife made answer noble he
tathenderer seen the daylight or if born had never thriven in these mournful days of evil death has failed to do his duty sickness sinne
tathehe pathway homeward forestward the highways led me all the footpaths to the woodlands long i sat in bitter weeping wep
tathenderge of the bal sariola does pohyola live and prosper spake the these mournful days of evil d not pohyola prosp
tathenderge of the b goes to war for nothing undertakes a sper spacke the these mournful days of evil d not poar withou
tathenderge of the bjwater foundfor nothing undertakes a sper spake the these mournful days of evil ullerwoinen f
```

**Plant 3 · early and batch · 1,027/1,027**

```text
t ors from the ether on f suomi on the meads of kalevala louhi hostess of pohyola thus addressed o
t ors from the ether on moinen uhi hostess of pohailed acrolouhi hostess of pohailed ake these words t
t ors from the ether on she approen uhi hostess of pohailed a favala louhi hostess of pohailed ahere the tracks of th
t reepleasant northland where the heroes fall and perish ilmarinen led the rowers on one side the mag
t reeiinginstrel wainamoinen set the maidens to the rowing let the young men rest in waiting eagerly the merry maidens bend the aspen oa
t reeship there perceives an ocean wonder with his head above the sea foam wainamoinen brave and mighty seizes quick the wa
t reeiingn my brotheer wainamoinen old and trusted hastened tripping to the young men rest in waitir golden ringlets t
t reeiingn my brotheragments of the lid in colors on the bned tripfping to the young men rest in waitir goldendes gathe
t reeiingn my brothes lemminkainhe lid in colors on the bned tripping to the young men rest in waitihe boat is he
```

**Plant 4 · early · 1,022/1,027**

```text
th cunning and his magick thou strawberry of ehstland tell how long must i unmarried as a shepherd
th cunning and his magiche woodhow long must i unapio s sacl how long must i unapio s gh glen and fore
th cunning and his magicae peopleoodhow long must i unapio s nstd tell how long must i unapio s gs to thee sun of for
thtru committed many mischiefs nothing good has he accomplished xuick the fire ball fell from ether f
thtruxi s her father in the chambers of her mother golden ringlets silver girdles worn against the keys paternal glittering upon her bos
thtruy blue stone mittens this the sun child hears and answers i should like to carve the fire fish i should like this pike
thtruxi sthe pine s ineffective ukko god of love and mercy first and lalets silver girdles worn agaeast send forth a s
thtruxi sthe pine s n from thy walks restricted come amongcy firstn and lalets silver girdles worn agaeast sene shall n
thtruxi sthe pine s eeded comforlks restricted come amongcy first and lalets silver girdles worn agabe was born a
```

</details>

## Test as fixed before running

Fixed at 2026-12-05T10:19:27Z. The earlier shared-width cc2130 chain read 7/10 development sheets and 0/2 fresh English sheets. W393's factored formula put the generating move first on all four fresh English sheets, but batch-first proposal enumeration exceeded the proposal ceiling on two. The move representation, support checks, SAT traversal, starter and native repair and naming are reused here. The intervention is the point at which a verified move enters continuation. See notes/MOVEPROPOSE_20261130.md, notes/work/WORK_W393.md, the 2130 entry in notes/IDEAS.md and the movepropose-2130 research-map node. No Eye carrier or historical answer file is an input.

Use W393's four English PG5186 strata XXVI–XXXII, XXXIII–XXXVIII, XXXIX–XLIV and XLV–L, the published synthetic geometry field geometry.frame, and the same P source-tree and copy projection. Domain W412/20261205/early-v1. Keep the 136-cell windows disjoint inside each stratum, across each wrong-root twin, and from the prior W393 source windows, reconstructed as offsets from its published sampler and seed without drawing prior keys. Retain the natural t-root plants, separate non-t wrong-root sources, 16,384 deterministic source proposals per arm, one uniform width from 8–16, and no replacement of a failed stratum. Keep the 128-key admission cap, cc2130 unit advance, 27-site bank, legal one-move law, full 83-glyph inventory, lone packet-wide leading-66 transposition, no marker, nine lengths 98/102/117/101/136/123/118/119/113, and no in-body doubles. Per plant make one wrong-root 30-cell equality crib on the original wire, and one Euler twin with the same 30 cells and crib, fixed endpoint and directed edge counts in each body, with up to 128 traversals to change each suffix. Solver tickets carry opaque IDs, wire and equality crib without hidden answers or metadata. Keep new truth in controller memory until both arms and their transcripts are sealed.

Resume W393's unchanged factored proposal iterator after each of at most 32 distinct move witnesses. Before continuation, replay its nine 30-cell prefixes backward under the SAT key and seeded starter, and check width and bank legality. Use W393's alternating shared/fixed-width schedule with 420 conflicts per query slice. Pause proposal CPU accounting during handoff. Give the single move the cc2130/W393 continuation with the remaining collective CPU allowance. Preserve the 7-second short repair, K24 search, score order (exact_S, width, move), top three, repair reserve of 300 seconds where there is still room, existing naming menu/selector and first full legal read. For handoffs with less than 310 seconds left, use a reserve of the remaining time less 10 seconds, floored at zero and capped at 300, so the short judge can take first use of the remaining budget. The unchanged long repair still requires its 63-second allowance. The single-move selector has one candidate. A legal offer stops the proposal iterator regardless of its later reading grade. Use launch cutoffs at cumulative 355 proposal CPU seconds and 535 continuation CPU seconds, including the independent opening checks in the proposal cost and legal-offer replay in the continuation cost. The strict qualification ceilings are 360/540. A cap or unjudged move cannot earn credit for the missed read. A capped search leaves feasibility UNKNOWN.

Run the original W393 batch-first ordering on the same twelve opaque tickets with a 180 aggregate CPU-second cap including proposal and continuation. Proposal can take first use of the diagnostic allowance up to 175 seconds, leaving only accounting headroom. Once its menu is exhausted or covered, give remaining launchable CPU to the unchanged batch selector, with the same reserve as a handoff, further capped at the larger of 63 seconds and the remaining budget multiplied by 300/535. No comparison at a comparator cap can establish a time needed to finish or a count of the complete menu. Record both arms' wall and measured CPU components, query order and cap sites, short-score ranks, consulted moves, selected witnesses and input/output commitments. The earlier W393 full-budget batch result is context. This comparator isolates what happens in the first 180 CPU seconds on paired tickets.

Qualify only with at least three of four primary plants meeting all of the following within budget: true move in the first 32 verified proposals (W393's prerequisite), selected text at least 1,007 of 1,027 correct, supplied crib matched, and independent legal full replay of all nine bodies. Each difference requires two legal full replay witnesses for its packet. Read all selected bodies in full and require all eight primary controls unreadable. Also inspect any comparator offers, but the diagnostic cannot qualify a plant. This is a supplied-crib qualification with zero owner-gate credit. Explicitly record misses, exhausted opening menus, early offer stops and caps. The result remains scoped to this source law and cohort.

### Follow-up A · Independent order, timing and continuation audit

Reconstruct the width queue and accepted-move order from logged SAT replies using a separate state machine. Check the same-opening plant/Euler traces and batch/early trace prefixes for deterministic equality through the shorter complete prefix. Replay each chosen text by forward board motion independently of the backward coordinate walk. Recompute native scores/depths from saved decks with the independent bank optimizer and reconcile phase CPU totals using per-call wait4 plus process CPU receipts. Use a second prospective native run on each selected move with the saved starter and original budget only if the independent forward and score audits leave selection unverified. Run W393's exact finite move-projection tests before drawing the fresh cohort.

Both reserve formulas were recorded at 2026-12-05T10:21:44Z before admitting any fresh ticket. The limit for a new short judge is 10 seconds of remaining launchable CPU. Native repair and naming search limits within a handoff come from the original continuation code.

### Follow-up B · Locate latency on the common clock

Fixed at 2026-12-05T10:26:01Z while cohort truth remained sealed. On each plant compare the same verified first move across arms, its discovery CPU, menu closure, first judge and legal read. Count a strict observed early advantage at 180 CPU seconds only when the early arm has already produced a qualifying legal read and the comparator has produced none within its 180-second budget. Distinguish a menu that stayed open from one that closed but left too little continuation time. Report paired times when both arms read and the censoring boundary otherwise. Also give the budget headroom of the third qualifying early read, if any, based solely on observed CPU receipts. This timing audit makes no prediction about how rerunning with smaller limits would change the native search.

### Follow-up C · Diagnose a missed primary plant with the move supplied

Fixed at 2026-12-05T10:26:01Z while cohort truth remained sealed. If a plant misses primary qualification, re-use the earliest independently verified opening witness for the true move, if any. Otherwise make a starter by tracing the planted readers backward through the 30-cell cribs under the supplied true move, then fill unconsulted reset cards with the original ticket-seeded rule. Give the same single-candidate continuation 120 CPU seconds including replay. On an unsuccessful first diagnostic with a saved SAT witness, also try the planted-reader starter at 120 seconds. Do this for missed plants only. Record forced reset coverage, score and depth, the same text/replay checks, and whether supplying the move or the readers removes the observed miss. Cap conclusions at the specific components supplied. No diagnostic outcome changes the sealed qualification.

### Follow-up D · Match the Euler control's continuation starter and seed

Fixed at 2026-12-05T10:36:26Z while cohort truth remained sealed. If at least three plants qualify through the first move and their Euler twins supplied the same first SAT witness, use every pair meeting those conditions. Hand off that verified witness's planted-ticket starter and seeded repair/naming stream to both full wires. Use the same single-candidate continuation with 120 CPU seconds per arm including replay, two heavy slots, and the same plant/crib checks. Seal the outputs before assigning reading grades, and read every legal offer in full. Support for shared-starter separation requires at least three plant arms at 1,007 correct with legal nine-body replay and all tested Euler arms unreadable. The paired seed removes a possible source of continuation differences left by distinct opaque IDs. This follow-up is conditional on primary success, supplies no new independent plants and carries no primary or owner-gate credit. If the primary misses, prioritize the supplied-component diagnostic instead.

### Follow-up E · Separate naming score from search on the residual substitutions

Fixed at 2026-12-05T10:59:33Z after primary grading and before rescoring. For each primary early offer with residual differences, hold the selected anonymous trajectory fixed. Score the identity and all 325 single ordinary-letter transpositions using both unchanged language tables, plus score the planted reading as a reference. Replay the native winning score to 0.000001 bits, and independently re-encrypt the restored plaintext if a single swap reaches it. A planted score above the selected score under the same two-model selector identifies a missed solution under the objective if the planted mapping is in that finite menu. A selected score strictly above the planted score identifies a scoring preference for the alternative. Use the same tolerance for ties. Verify the highest scoring menu alternative under its transformed key. This checks local naming only and cannot change the primary qualification.

Additional independent wrong-root replay fixed at 2026-12-05T11:00:35Z after primary grading but before checking the outstanding contradiction. Reconstruct the separator-board anchors and reader offsets from the wrong-root wire and crib. In addition to equal-glyph offset cycles and coincident reader sites, search for two different glyphs forced to occupy one slot on one board. A conflict with replayable coordinates certifies all widths for that opening. Missing a conflict leaves the independent certificate unresolved.

### Follow-up F · Delay the generating move behind nine legal openings

Fixed at 2026-12-05T11:03:38Z after primary grading and before the stress run. Use exactly the qualifying plants with at least ten distinct verified opening moves in their sealed comparator tapes. Take the first nine nongenerating candidates in their original discovery order and put the generating move tenth. Recheck both the witness and starter against the 30-cell cribs. Feed this deliberately reordered menu to the unchanged early handoff and original ticket seed, without rerunning proposals or the batch comparator. Use the same collective 535-second launch cutoff and 540-second strict continuation ceiling. Stop on the first legal offer, seal the outputs, then grade and read any offer. Classify the stress case as a qualifying read, a legal accuracy miss, a judged generating move without a read, or no launch for the generating move. The deliberately delayed rank tests whether failed earlier repairs can use up the allowance on otherwise recoverable plants. It supplies no estimate of generating-move rank on fresh packets and no qualification credit.

## What was run

- The W393 continuation rebuild matched three native executables and both language tables byte for byte. It used the five public Gutenberg training texts from the frozen build pins, each under 1 MiB. The existing Python 3.12.15 launcher in `~/eyeloop/venv/bin/` supplied PySAT 1.9.dev17 and CaDiCaL 195. The factored formula matched exhaustive move projection on all 24 preflight toys, covering 22,632 candidate keys and 2,620 projected moves. [Build](../../results/work/W412/native_build.json) · [Freeze](../../results/work/W412/freeze.json) · [Toys](../../results/work/W412/toys.json)
- The 12 opaque packets were admitted at 10:22:52 UTC. All four plants passed full-inventory and shape admission on their first key. All 36 Euler bodies changed on their first traversal. The independent offset check found 112 new disjoint 136-cell windows across the plant and wrong-root draws, separated from 112 prior W393 reservations. The inputs shared only the declared synthetic geometry field. The arms used identical ticket IDs, so their starter fills and continuation seeds agreed for every common verified move. [Input commitments](../../results/work/W412/inputs.json) · [Reservations](../../results/work/W412/reservations.json)
- The 24 arm outputs were sealed at 10:58:07 UTC, 35 minutes 15 seconds after admission. The controller verified the answer commitments before writing the reveal. Early and batch search used 2,876.225 and 1,120.894 aggregate CPU seconds respectively. Early charged 755.583 seconds to proposals and 2,119.932 to continuation. Batch charged 966.200 and 153.812 seconds respectively. The totals also include the ticket coordinators' measured processing. The proposal processes were waiting for input during continuation. Up to two tickets ran heavy search at once. [Output seal](../../results/work/W412/seal.json) · [Grades and timing](../../results/work/W412/grades.json)
- From the repository root, set `PYTHONPATH=scripts:scripts/work/W393:scripts/work/W412` and use the existing launcher with `-B`. Run `scripts/work/W412/build.py`, `cohort.py`, `verify_run.py`, then the applicable `crossover.py` and `diagnose.py`. The independent receipt checks are `wrong_root_audit.py` and `naming_audit.py`. The delayed-rank test uses `stress.py` on the sealed tapes. A regeneration needs clean task-local output directories and an authorized fresh task clock in `cohort.py`. The recorded seed domain and opening schedule reproduce the inputs. CPU-cutoff endpoints can vary with the run.

## Results

The generating move arrived first for every plant and was the move used for each early read. Each selected key matched the equality crib and reproduced all 1,027 wire cells in both the forward-board and backward-coordinate implementations. I read all 54 selected bodies in full. The batch offers for plants 2 and 3 matched their early readings exactly. The spliced source-tree joins remain visible in the selected texts.

| Plant | Runos | Move width | Proposal CPU s | Continuation CPU s | Early correct | Early status | Batch result and aggregate CPU s |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | XXVI–XXXII | 14 | 113.714 | 24.196 | 994 | Readable, accuracy miss | Capped at 175.581, one move, no judge |
| 2 | XXXIII–XXXVIII | 15 | 51.418 | 24.035 | 1,026 | Qualified | Read 1,026 at 114.467, four moves |
| 3 | XXXIX–XLIV | 9 | 16.696 | 23.949 | 1,027 | Qualified | Read 1,027 at 52.458, reached 32 moves |
| 4 | XLV–L | 9 | 64.434 | 24.014 | 1,022 | Qualified | Capped at 175.410, twenty moves, no judge |

The paired legal keys show full ciphertext equivalence for all residual differences. The 33 differences on plant 1 are a global `k`/`v` transposition. Plants 2 and 4 have one and five `q`→`x` differences, respectively. All three exact restorations can be made solely by exchanging two ordinary reader names on the selected key. Across the 757 cells after the cribs, the four readings recovered 729, 757, 757 and 756 characters. The 33-cell alternative still misses the fixed accuracy floor. [Equivalence witnesses](../../results/work/W412/equivalence.json)

| Group | Wrong-root certificate | Euler changed cells | Euler early moves / judged | Euler early best depth | Euler batch stop |
| --- | --- | ---: | ---: | ---: | --- |
| 1 | Two readers forced to coincide | 697 | 1 / 1 | 67 | Proposal cap |
| 2 | Two readers forced to coincide | 709 | 4 / 4 | 87 | Exhausted proposals, no read |
| 3 | Two glyphs forced to one board slot | 696 | 32 / 9 | 94 | Reached 32 moves, no read |
| 4 | Two readers forced to coincide | 706 | 32 / 9 | 135 | Proposal cap |

All 36 wrong-root width settings closed. Four independent offset certificates identify the contradictory observations. The Euler controls kept the first 30 cells, body endpoints, full symbol inventory and directed edge counts. All eight primary controls and their eight batch comparisons yielded zero legal offers. Each of the two 32-move early Euler menus left 23 moves unjudged after the continuation launch allowance became too small. Both still provide zero observed reads within the fixed policy. [Wrong-root certificates](../../results/work/W412/wrong_root.json) · [Matched-control audits](../../results/work/W412/grades.json)

### Follow-ups A and B · Replays and paired timing

The independent order audit reconstructed 1,236 early and 1,684 batch SAT query replies. It found 1,061 identical replies across the compared prefixes of the two orderings and separately 1,061 across the plant/Euler pairs. The 186 logged moves passed 100,440 forward opening-cell checks on witnessed and filled reset decks. Recomputing the separated-bank scores matched all 48 checked native short and long repairs. The CPU ledger reconciled the per-call process clocks and wait results. The seal contains each query tape, its checked offers and native input and output pins.

The two plants that read in both arms finished 38.964 and 11.785 CPU seconds earlier with early handoff. Plant 4 supplied the strict advantage on the common clock. Its early arm qualified by 88.506 seconds. Its batch arm already had the same generating move by 61.273 seconds and still had an open menu at the proposal cutoff, so it never launched continuation. Plant 1 also offered a legal early text before the batch cutoff, with an accuracy miss. Batch caps are elapsed timing bounds at the 175-second launch cutoff under the 180-second ceiling. The third qualifying early read left 295.566 proposal seconds and 515.965 continuation seconds of headroom across the three qualifiers. [Paired clock analysis](../../results/work/W412/grades.json)

### Follow-up E · Frozen naming objective

The independent scores reproduced the native winning English scores for all three nonexact reads. The selected texts beat the planted readings under the frozen selector by 25.958 bits on plant 1, 16.926 on plant 2 and 15.341 on plant 4. The menu had 326 names per selected text, including the identity, under each of two language tables. No single name swap improved the best score. Restoring each planted reading took one replay-verified swap. The 33-character miss follows from the ranking of legal readings under this model. [Naming score replay](../../results/work/W412/naming.json)

### Follow-up C · Supply the move and reader placement on the miss

Plant 1's original SAT starter and the starter made from its placed readers each fixed 67 reset slots. They yielded the same 994-character legal reading in 24.197 and 24.128 CPU seconds. Both used the true move, reached full depth and matched the crib. Supplying the planted reader placement for the starter left the same naming error. I read both sets of nine bodies. [Supplied-component diagnostic](../../results/work/W412/diagnostics.json)

### Follow-up D · Give plants and Euler twins the same continuation seed

The three qualifying pairs were eligible. Replaying the exact same starter and ticket seed yielded 1,026, 1,027 and 1,022 correct characters on the plants in 24.031, 23.956 and 23.985 CPU seconds. All 27 selected bodies matched their earlier readings and I read them in full. The Euler arms reached depths 87, 87 and 81 in 55.082–55.086 seconds and gave zero legal reads. The sealed launch packets independently confirmed equal initial decks, moves, short-repair settings and random seeds across each pair. The three pairs support separation even with starter and random stream held fixed. [Crossover seal](../../results/work/W412/crossover_seal.json) · [Crossover grades](../../results/work/W412/crossover.json)

### Follow-up F · Delayed generating move

Plants 3 and 4 had enough verified alternatives for the fixed stress menu. Each first nongenerating move used about 472.54 CPU seconds without a legal read. Eight more short judges then used about 56.31 seconds. The true move at rank ten passed both opening replays but had only 6.144 and 6.160 launchable CPU seconds left, below the 10-second short-judge cutoff. The true move went unjudged on both plants. Best depths were 278 and 291, and neither case returned a legal read. The two cases charged 528.856 and 528.840 continuation CPU seconds. The independent audit matched 20 native scores and verified both reset decks for all 20 openings in both directions. The original tickets read from this same generating move when it arrived first. [Delayed-order inputs](../../results/work/W412/stress_freeze.json) · [Stress seal](../../results/work/W412/stress_seal.json) · [Stress results](../../results/work/W412/stress.json)

## Limits

The cohort covers four English source strata, one edition and a true anonymous 30-cell equality crib with space positions per body. The plants preserve the sampler's copy projection and fragmented source joins. All nine bodies were used in continuation. The trial measures timing and naming under this supplied-crib law. It provides no evidence of an Eye crib or an unknown-key recovery gate result.

The cap leaves later moves and full-menu completion times unknown. The delayed-rank test used reordered menus from two existing plants and gives no frequency estimate for late generating moves. The two early Euler cases with 23 unjudged moves expose a scheduling trade-off. One failed move can spend most of the long-repair budget before other candidates are offered a short judge. The censored 180-second diagnostic cannot estimate full-budget batch success.

## Next

- On fresh synthetic openings with multiple verified moves, compare first-offer repair against a fixed short first pass before spending the long-repair allowance. Use the same collective ceilings and distinguish whether the generating move appears later in the menu. Estimated 60–90 minutes.

The fixed screen, its independent replays and the delayed-rank diagnostic are complete. Testing a new budget allocation would require a separately frozen comparison.

WORK_SUMMARY id=W412 verdict=TOOL readable=yes gate=none eye_data=no minutes=56
