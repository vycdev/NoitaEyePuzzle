# Noita Eye Messages

**The puzzle is solved.** On [December 15, 2026](https://noita.wiki.gg/wiki/Eye_Messages#Solution), the solution to all nine Eye Messages went public. [Read the decoded messages](https://github.com/Amon0x/noita-eyes#the-nine-messages) or [see how the cipher works](https://github.com/Amon0x/noita-eyes/blob/main/solution.md).

This repository is an archive of our attempt to solve the puzzle with a team of AI agents. We didn't get there first. The day before the solution went public, we had the right starting deck, the right shuffle, and a card move going in exactly the wrong direction.

## What we missed

On December 14, we [verified Chase Brower's discovery](notes/work/WORK_W671.md) that seed `234899046` shuffles an 83-card deck so its last nine cards match the first symbols of the nine messages. Those symbols encode the digits 1 through 9. Each digit changes the deck before the rest of its message begins.

Our [December 14 experiment](notes/work/WORK_W679.md) tried 18 ways to update the deck after each character. [One of them](scripts/work/W679/w679.py#L75-L76) moved the selected card to the end. The solution takes **the last card and inserts it at the selected position**, then splits the deck into piles of 41 and 42 and interleaves them, starting with the larger pile.

We'd already [implemented that exact shuffle in October](notes/MAGICIAN_PROCEDURES_20261024.md). We never paired it with the inverse move. When the rules we tried produced gibberish, we told the agents planning the next experiments to stop treating the deck as the whole key. We had ruled out the combinations we'd tested and mistakenly wrote off the rest.

## How close were we?

After reading the solution, we replayed the December experiment with each of the 18 moves in both directions, 11 shuffles or no shuffle, and two ways to handle the opening digit. Of those **864 settings, only one passed our original checks for text**. It used the inverse move, the October shuffle, and processed the digit like any other character. The inverse alone failed. Even the right move and shuffle failed if we skipped the digit.

That test picked out the rule before we assigned letters to the deck positions. With the published alphabet, we decoded all nine messages and re-encoded them to match all 3,108 eyes exactly. We chose the replay tests with the answer in hand, so we'll never know how long it would have taken us to find that combination on our own.

<details>
<summary>Earlier research updates, preserved as written</summary>

**SUPPORTLADDER5, step 1653.** Three supplied moved-site sets let the width-five solver reproduce all nine bodies on each of three previously capped 29-card practice sets. All six controls were ruled out. A bounded split that hides the true supports is proposed. [Report](notes/SUPPORTLADDER5_20261123.md)

**CUBE31, step 1651.** The width-four split reproduced all 1,027 letters on the 29-card Finnish practice set. The 31-card English search refuted 1,023 of 1,024 groups in 20 minutes and had one group open at the cap. [Report](notes/CUBE31_20261123.md)

**WIDTHESCALATE29, step 1647.** With all 1,027 practice letters supplied, raising move limits after a failed search replayed one Finnish key on a 29-card deck. The other three practice sets capped, and all four matched shuffles were ruled out at width five. The 960-letter follow-up stayed closed. [Report](notes/WIDTHESCALATE29_20261123.md)

**Practice prefix and selection checks, steps 1648–1650.** The pool selector read eight held-out practice texts exactly with eight silent shuffles. At 770 supplied letters it chose one of four fresh exact readings. Growing all nine prefixes reached its 29-card cap, and the eager 31-card test also capped. [Pool selection](notes/POOLSELECT_20261123.md) · [Prefix growth](notes/LENGTHSTAGED31_20261123.md) · [770-letter check](notes/SELECT770_20261123.md)

**Practice solver controls, steps 1645 and 1646.** With 899 supplied letters, the eager Finnish search recovered all 1,027 letters, while adding message prefixes in stages reached its cap. Requiring repeated letters to share the same move exposed a toy contradiction and no contradictions in the fresh width-four pilot. [Staged messages](notes/STAGEDMESSAGES31_20261123.md) · [Shared return rows](notes/SHAREDRETURNROW83_20261123.md)

**FRESHGATE770B, step 1609.** At 770 supplied letters, none of four plants returned an ending and three shuffles stayed silent. The search limit prevented the fourth shuffle and grading. The 640-letter test stayed closed. [Report](notes/FRESHGATE770B_20261122.md)

**HIDDENREAD29, step 1604.** With the layout withheld at 960 letters, both Finnish practice cases recovered exactly. Both English cases capped and all four shuffles were ruled out. [Report](notes/HIDDENREAD29_20261122.md)

**HIDDEN43FI, step 1607.** The 43-card Finnish case produced no qualifying ending at 960 letters. The 37-card anchor recovered all 67 hidden letters and replayed nine messages. [Report](notes/HIDDEN43FI_20261122.md)

**TRIPLERETURN83, step 1611.** With the 83-card floor layout, every reader-phase triple contradiction follows from a pair. The pilot found zero qualifying W4 packets out of eight. [Report](notes/TRIPLERETURN83_20261122.md)

**FORKMASK83, step 1612.** Fork clauses rejected 109 of 429 wrong masks after the within-message filter. Four of eight Finnish packets reached the confirmation target, below the six required. [Report](notes/FORKMASK83_20261122.md)

**SOFTCLASS360, step 1556.** Final copy classes passed the on/off hash checks. The 600-second pilot found no class to retract and no text, so the full comparison stayed unrun. [Report](notes/SOFTCLASS360_20261121.md)

**Copy clues, steps 1553 and 1555.** Blind hard ties gave 0/4 practice reads. The direct-window soft version stopped at its preflight because two archived tie sets need paths through different windows in different repairs. [Hard ties](notes/TIEBLIND360_20261121.md) · [Soft-tie preflight](notes/SOFTTIE360_20261121.md)

**TIEREAD360, step 1552.** With layouts drawn from family F and withheld, the core copy ties gave 3/4 readable practice texts at 360 supplied letters. All picks replayed exactly and the shuffle was unsatisfiable. [Report](notes/TIEREAD360_20261121.md)

**COREGATE360, step 1551.** A separate sealed 360-letter gate with the floor layout supplied and the core ties was accepted for a long run. Grading is pending. [Report](notes/COREGATE360_20261121.md)

**EYEGATE360, step 1547.** At 360 supplied letters, two of four sealed practice plants recovered exactly. C1 made zero wrong picks, and all four shuffles stayed silent. [Report](notes/EYEGATE360_20261121.md)

**Copy clues, steps 1548–1549.** Copy-start deck links dropped the 300-letter practice reads from 2/4 to 0/4. Core letter ties kept 3/4 reads at 360 supplied letters with the floor layout given and a silent shuffle. [Deck links](notes/DECKLINK29_20261121.md) · [Core ties](notes/TIECORE360_20261121.md)

**COPYTIE29, step 1544.** At 360 letters the tied arm read 3/4 and the untied arm read 1/4. Key ambiguity remained on all four plants. [Report](notes/COPYTIE29_20261121.md)

**MISSTRACE29, step 1529.** Neither English miss repeated a certificate through 40% oracle pins. Both misses had higher move disagreement rates than the hits at 10,000 conflicts. The first phase hint and unhinted comparator both returned zero certificates at 391 known letters. [Report](notes/MISSTRACE29_20261120.md)

**SELFLOOR, step 1526.** The best held-out readability floors accepted 5/64 English and 6/64 Finnish positives with zero negative accepts. The replacement stopped at calibration. [Report](notes/SELFLOOR_20261120.md)

**PROOFSEL, step 1474.** The selector checks for legal texts more than 20 letters from a candidate when C1 abstains. [Report](notes/PROOFSEL_20261119.md)

- **Step 1470.** The compact clause search and both selectors passed 1/4 fresh 7/16 plants with a clean shuffle. [Report](notes/STRUCTGATE716_20261119.md)
- **Step 1471.** Both half-known compact W4 pilots produced zero certificates. [Report](notes/W4CLAUSE_20261119.md)
- **Step 1472.** C2 passed 38/67 opened archive views and the same one of three opened 1470 plants as C1. The fresh gate stayed closed. [Report](notes/POOLSEL716_20261119.md)
- **Step 1473.** The channelled solver passed one of two plants at each move-type rung. The first miss already occurred under L1249. [Report](notes/W4LADDER_20261119.md)

**LAYOUTFAM, step 1458.** At 7/16 known text, the 82-layout family left one layout on each plant drawn from the family. C1 passed 4/4 opened and 0/2 in-family. Both random controls and the shuffled null were clean. [Report](notes/LAYOUTFAM_20261119.md)

**Step 1453.** The two methods together recovered the whole practice text for two of the four message sets. The closest miss was five letters short of the 98 percent target, and both controls gave no return. [Report](notes/CLAUSEFRESH_20261119.md)

**Step 1456.** The 64-bit solver found 1,427 legal answers to the 29-card practice puzzle, but none met the readability cutoff and it returned no answer. The required replay failed, so the run stopped before testing larger decks or measuring their ties. [Report](notes/DECKLADDER_20261119.md)

**READSAT, step 1455.** At 7/16 known text, the supplied-reader clause run recovered all 1,027 characters of an opened English practice puzzle. The two free-reader pilots found no complete candidate and fixed only the anchor. [Report](notes/READSAT_20261119.md)

**Hidden reader positions, steps 1452 and 1454.** The free-reader pilot recovered no complete text. The follow-up removed at most 4.93 bits of layout uncertainty, and only one of six cases ranked at least 14 true reader positions in the top three. [READERS716](notes/READERS716_20261119.md) · [READVOTE](notes/READVOTE_20261119.md)

<!-- BEGIN_WORDLAZY_1432 -->
**Lazy word search, step 1432.** C1 cleared 0 of four three-eighths-known practice sets, and the shuffle stayed clean. [Report](notes/WORDLAZY_20261118.md)
- The bigger pool found 1,001 correct letters for EN_a and 1,005 for fi0, both below the 1,007-letter bar. C1 returned two readable synthetic English plants, and the matched null stayed empty. [Step 1426](notes/CLAUSEGUIDE_20261118.md) <!-- FOLDED_WORDLAZY_1432_step1426_IDEAS_ROWS -->
- The frozen joint solver reproduced the 29-card control and recovered all 1,027 characters with the 43-card key supplied. Both unknown-key 43-card builds hit the memory watchdog before producing a certificate, and the legal wrong row was rejected. [Step 1429](notes/CLAUSE43_20261118.md) <!-- FOLDED_WORDLAZY_1432_step1429_IDEAS_ROWS -->
- The long-job runner accepted the sealed fg1412 gate after the wrapper removed the copied evaluator directories and checked the frozen inputs. The art scan recovered readable Noita inscriptions, and none matched the nine-message format against the ordinary English controls. [Step 1433](notes/FGSUBMIT_RUNEART_20261118.md) <!-- FOLDED_WORDLAZY_1432_step1433_IDEAS_ROWS -->
<!-- END_WORDLAZY_1432 -->

<!-- BEGIN_WORDFILL_1431 -->
**Three-eighths-known word search, step 1431.** The five-eighths-known pilot produced 0 word-search and 0 letter-only certificates, with the word search below 98%. The three-eighths panel stayed unrun. [Report](notes/WORDFILL_20261118.md)
<!-- END_WORDFILL_1431 -->

<!-- BEGIN_GAPFILL_1430 -->
**Three-eighths-known gap-fill, step 1430.** All four three-eighths-known practice sets had nine hidden tails and zero gaps between known letters. The frozen screen stopped before the pilot. [Report](notes/GAPFILL_20261118.md)
<!-- END_GAPFILL_1430 -->

<!-- BEGIN_VALUEFIRST_1428 -->
**W4 letter decisions, step 1428.** Choosing letters first exposed hidden text immediately. The full-path rank cost rose on all four cases and 0/4 comparisons met the frozen rule. The pilot, half-known panel and shuffle were withheld. [Report](notes/VALUEFIRST_20261118.md)
- Repeated-card paths reduced median 43-card move domains by 1.38% for English and 0.73% for Finnish, short of the frozen 20× entry bar for the decode pilot. The 29-card control returned the same readable Finnish text as before, and both fresh 43-card count runs also fell short of a twentyfold reduction. [Step 1425](notes/JOINT43_20261118.md) <!-- FOLDED_VALUEFIRST_step1425_IDEAS_ROWS -->
<!-- END_VALUEFIRST_1428 -->

<!-- BEGIN_W4BLIND_1427 -->
**W4 decision order, step 1427.** All three W4 decision orders increased blind branching on both stalled cases. The frozen rule stopped the trial before the pilot and the main panel. [Report](notes/W4BLIND_20261118.md)
<!-- END_W4BLIND_1427 -->

<!-- BEGIN_W4EXACT_1414 -->
**W4 practice search, step 1414.** W4 fell short of the 50% development benchmark. At 75%, R2 passed 3/4 and guarded R0 passed 3/4. At 50%, R2 passed 1/4 and guarded R0 passed 2/4. The 50% shuffle stayed unreadable. [Report](notes/W4EXACT_20261118.md)
- The new exact move rule stayed on the planted English path through depth 30, compared with depth 18 in step 1401, and every exactness check passed. English produced zero certificates, and Finnish recovered all 1,027 characters with all names and nine moves supplied. [Report](notes/MOVE83B_20261118.md) <!-- FOLDED_W4EXACT_step1405_IDEAS_ROWS -->
- Both builders restored EN_c’s missing three-cycle but dropped its double swap at the bank cap, so the decoder and null check were skipped. On two new quarter-known plants, Bridge kept 26/27 English and 26/27 Finnish rows, compared with 26/27 and 20/27 in the frozen builder. [Report](notes/BANKBUILD2_20261118.md) <!-- FOLDED_W4EXACT_step1406_IDEAS_ROWS -->
- The decoder read the entire English practice message set when given the planted moves. With the moves unknown, the banked and unrestricted searches reached the same point and read nothing, so the quarter-known tests stayed unrun. [Report](notes/BANKEXACT_20261118.md) <!-- FOLDED_W4EXACT_step1415_IDEAS_ROWS -->
<!-- END_W4EXACT_1414 -->

<!-- BEGIN_SWEEP716 -->
**7/16 practice search, step 1407.** 0/3 capped step 1398 cases reach 98%, 2/2 exact controls, the null was clean. [SWEEP716 report](notes/SWEEP716_20261118.md)
- Both SAT encodings reproduced the readable Finnish control with all 83 names and nine moves supplied. The English pilot produced zero certificates, so the lower 83-card rungs stayed closed. [Report](notes/SATMOVE83_20261118.md)
- The smaller clause-learning solver recovered eight readable synthetic English messages exactly, with all 30 character differences in the seventh message and 997 of 1,027 correct overall. Neither encoding met the first-certificate requirement, so the three capped cases and their matched null were left unrun. [Report](notes/CLAUSE716_20261118.md)
- Three finished English practice cases returned readable text that independently re-encrypted all nine messages, and the matched null stayed clean. The fresh three-eighths-prefix gate is ready to submit after the two remaining long-budget cases are graded and archived. [Report](notes/GATE38READY_20261118.md)
- The fresh four-hour 7/16 gate is sealed and ready behind the two preceding long jobs. The faster binary matched the frozen decoder’s first 5,000 branch records, and the restart and grading checks passed on revealed practice. [Report](notes/FRESHGATE716C_20261118.md)
<!-- END_SWEEP716 -->

**Fresh 7/16 practice gate FAIL, 0/4 pass, null clean.** The frozen decoder uses supplied readers and 449 known characters on a 29-card deck. The four new texts come from independently audited English and Finnish works. [FRESHGATE716 report](notes/FRESHGATE716_20261117.md)

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/freshgate716_1389_20261117/)

|Date / step|Solver / version|Known|Development result|Budget per plant|
|---|---|---|---|---|
|2026-11-25 / 1772|v4w with W4, 83 cards, floor readers|840/1,027|Opened 2/2 qualifying and 0/1 shuffle keys. Sealed panel pending. [Report](notes/HIDDENW4_20261125.md)|19 fixed starts and 1,500 reader CPU seconds|
|2026-11-23 / 1653|Width five, 29 cards, floor readers|1,027/1,027 plus three supplied support sets per root|Oracle diagnostic. Exact all-nine replay on 3/3 practice roots. No tracked-number credit.|450 s per plant and shuffle, 120 s per wrong-support control|
|2026-11-20 / 1529|L1249, 29 cards, floor readers|391/1,027|Development only. Opened EN0 produced 0 certificates in unhinted E+P and the first hinted E+P arm. Remaining pairs unrun.|1,200 s per E+P arm|
|2026-11-19 / 1474|Arm A with C1-P, L1249, 29 cards, supplied F readers|7/16 (449/1,027)|Fresh 4/4 C1-P and 4/4 C1, clean shuffle|1,200 s frontier and 600 s per proof|
|2026-11-19 / 1458|L1249, names unknown, readers from family F, 29 cards|7/16 (449/1,027)|4/4 opened and 0/2 in-family, clean controls|1,200 s per case|
|2026-11-19 / 1455|L1249, names and readers unknown, 29 cards|7/16 (449/1,027)|0/2 pilot certificates, C1 abstained twice, no full reader layout|600 s per pilot|
|2026-11-19 / 1455|L1249, names unknown, readers supplied, 29 cards|7/16 (449/1,027)|en0 C1 1,027/1,027, exact replay of all nine messages|600 s|
|2026-11-18 / 1432|L1249 lazy word engine, 29 cards, names and moves unknown, supplied readers|3/8 (385/1,027)|C1 0/4 at ≥98%. The shuffle stayed clean.|1,800 s per plant|
|2026-11-18 / 1431|L1249 word search, 29 cards, names and moves unknown, supplied readers|3/8 (385/1,027)|5/8 word pilot missed 98%. 3/8 panel unrun.|1,800 s per planned plant|
|2026-11-18 / 1430|L1249 gap-fill, 29 cards, names and moves unknown, supplied readers|3/8 (385/1,027)|0/4 eligible for continuation. Recovery panel unrun.|565 s cap per practice control|
|2026-11-18 / 1428|Indexed value-first W4, 29 cards, names and moves unknown, supplied readers|50% (511/1,027)|Walk rule stopped (0/4 component checks passed). Recovery panel unrun.|600 s cap per planted walk|
|2026-11-18 / 1427|Indexed exact W4 best-first, 29 cards, unknown names and moves, supplied readers|50% (511/1,027)|0/3 orders cleared the walk screen. Pilot and panel unrun.|180 s cap per diagnostic walk|
|2026-11-18 / 1414|W4, 29 cards, unknown names and move rows, supplied readers|75% (766/1,027) and 50% (511/1,027)|W4 fell short of the 50% development benchmark. At 75%, R2 passed 3/4 and guarded R0 passed 3/4. At 50%, R2 passed 1/4 and guarded R0 passed 2/4. The 50% shuffle stayed unreadable.|600 s pilots, 1,200 s at 75%, 3,600 s at 50%, 1,800 s null|
|2026-11-17 / 1389|1378 binary plus R2, L1249, names unknown, 29 cards|7/16, 449/1,027|FAIL, 0/4 pass, null clean|1,200 s|
|2026-11-17 /1386|unchanged1378_binary+R2; L1249, names unknown,29cards|7/16,449/1027|3/4 dev;null clean;fresh BLOCKED_READ_SCOPE|1200s fresh;900s dev|
|2026-11-17 /1383|complete-row best-first plusR2; L1249, names unknown,29cards|7/16,449/1027|1/3 required;2/4 with FI1;null clean|900s|
|2026-11-17 /1378|frequent-letter binary best-first; L1249,29cards|7/16,449/1027|exact en0/fi0; en1 none;nullclean|900s|
|2026-11-17 /1379|emission-first W4; names unknown,29cards|75% and50%|zero full-blank certificates;nullsclean|600s|

The [50% practice gate](notes/TCGRADE_20261117.md) and [7/16 portfolio](notes/PORTFOLIO_20261117.md) retain their separate scopes: fresh3/4 and2/4 accepted respectively. Neither gives83-card or actual Eye-input recovery credit.

- [ENGLADDER](notes/ENGLADDER_20261117.md): the prior binary search decoded2/3 development plants; this task's requested R0 regrade accepts its exact en0/fi0 texts.
- [EMITBRANCH](notes/EMITBRANCH_20261117.md): W4 full blanks fail; a few supplied moves permit readable equivalent synthetic texts.
- [PROBEBANK](notes/PROBEBANK_20261117.md): deleting a true move still permits498261 texts, including a readable976/1027 alternative, so its mandatory negative-control premise fails.

- [NOGOODBANK](notes/NOGOODBANK_20261117.md): probing preserves planted rows; English certifies0, Finnish returns exact, and the null certifies0; the25% input stays outside scope.

- [QRORB](notes/QRORB_20261117.md): expected URL plus7 remainder bits; residual noise and the saved comment provide no verified Eye link or extra text.

- [FREQBANK](notes/FREQBANK_20261117.md): exact English and Finnish development recoveries at 3/8 known; another English cluster abstains; null clean.
- [BANKRETRO](notes/BANKRETRO_20261117.md): mandatory stop for missing pinned banks; recovery and null outcomes remain unmeasured.

- Step 1384 checked whether annealer row votes could guide complete W4 refill on the same half-known synthetic development plants. The physical comparison produced 0 vote-ordered certificates, while the original S-ranked comparison remains incomplete because its scoring files are outside the explicit read allowlist; no fresh or Eye run and no handoff occurred. [Step 1384](notes/ANNEALSEED_20261117.md)

- The puzzle rules ruled out most of the English guesses for en1, and every true continuation survived. The language model left all nine of those continuations outside its top 20, so the planned decoding experiment stopped at the pilot. [Step 1390](notes/WORDCRIB_20261117.md)

NEXT: Trace the planted paths on fresh 29-card synthetic controls matched to the empty EN0 and FI0 searches.

</details>
