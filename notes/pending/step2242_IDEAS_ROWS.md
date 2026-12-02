<!-- step2242 (lane 3, gather) — pending rows for notes/IDEAS.md. Lane 1 owns the ledger; nothing here is run. -->

# Step 2242 · the executed record: dropped branches and receipt checks

Two-sentence summary for the daily block. I checked the thirteen bank, deck, reader and site notes and the six
October 30 audits against their own sealed receipts, and almost every quoted number reproduces exactly, including
each note's own disclosure of a capped, censored or never-started run. The defects are narrow and mechanical: the
ledger's deck-ladder line says "0/4 passing" where the receipt also shows 600 certified completions and two arms
timed out at depth three and twelve, one completed 0/3 result is recorded as "pending", and the largest Eye opening
menu's final job finished 39/39 UNSAT and was never collected, so the record still calls its last 20 calls UNKNOWN.

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2242-A | The ledger's "0/4 passing" at 31 cards reports a deck-size wall. | Read the sealed per-case JSON against the ledger row. | **Compressed.** F1 en0 produced 600 certified completions (best 938/1,027); en1 and fi1 both ended at `time before qualifying certificate` after 1,200.00 s at depth 3 and 12. | `notes/DECKLADDER2_20261119.md:18,22-30`; `results/deckladder2_1457_20261119/CASE_ladder_31_F1_en0.json`; `notes/IDEAS.md:9267` |
| 2242-B | BANK25's matched recombination is pending. | Read `CLOSE.json`. | **Completed, negative, 0/3.** The ledger prose is stale; the note's headline is right. | `results/bank25_1363_20261117/CLOSE.json`; `notes/IDEAS.md:10201` vs `notes/BANK25_20261117.md:3` |
| 2242-C | "2/2 shuffles returned no key" at 1773 is a keyless null. | Read the six decision receipts. | **Both shuffles TIME_CAP at 1,502 s**, and both English plants too; only the two Finnish plants certified. A capped null is UNKNOWN. | `notes/SEALCRIB720_20261125.md:3`; `results/sealcrib720_1773_20261125/DECISION_en-shuffle.json` |
| 2242-D | The 1220 Eye opening menu leaves 20 real calls UNKNOWN. | Follow the job's own NEXT to `cribrecap_job_1235` and read its log. | **Resolved: 39/39 UNSAT** (20 real + 19 decoy caps) in 60 min of a 44 h slot; no note or ledger row names the job after its request. Line closes 0 SAT in 317 real calls. | `notes/CRIBRECAP_20261109.md:40`; `~/eyeloop/longjob/history/cribrecap_job_1235-20261109T224731/job.log`; `results/cribrecap_1235_20261109/JOBCOLLECT1235.json` |
| 2242-E | The bank build's row-14 retention question was settled. | Ledger search for the exact NEXT. | **Never run.** `known-prefix support` = 0 ledger hits; step 1415 instead opened row 14 and ran a depth-7 pilot. The retained catalogue still allows the cheap ranking test. | `notes/BANKBUILD2_20261118.md:21,38`; `notes/BANKEXACT_20261118.md:7`; `notes/OPENROW38_20261118.md:3` |
| 2242-F | The 246 window ties are exact copies. | Cross the 23 injectivity drops against the parent detector's measured precision. | **~22 false ties expected in 246** (1 − 0.90970); the 23 dropped pairs were dropped for injectivity, so the coincidence is not a precision correction. | `notes/WINDOWIMPLY_20261128.md:17-20`; `results/windowjoin_1969_20261128/STAGE1.json` |

Ideas, none run (full text in `notes/gather/GATHER_2242.md`, table I2242):

1. Rank EN_c row 14 by exact known-prefix support across the retained 43,596 additions (2 h) — decides cap vs score.
2. Grade `cribrecap_job_1235` from its sealed outputs and write the closing row (1 h) — converts 20 UNKNOWN calls into a negative.
3. Run BANK25's true-names-supplied arm at 25 % (1.5 h).
4. Tabulate the two-dimensional deck-size/supplied-letters frontier (1 h).
5. Reconcile the 23 injectivity drops with the 22.2 expected false ties (0.5 h).

## Continuation rows (session 2)

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2242-G | "Keyless" controls and plants on the live gates mean the key space was searched. | Read the per-case fields of the three current reader gates. | **It means the 882 s budget was spent.** P34 plant `EN1-1` stops at 812/1,027 with `full_search_budget true`; site-withheld `EN2-1`/`EN2-2` stop at 810/657; and at the deck line's working rung all four matched controls "capped keyless". | `notes/P34GATE_20261130.md:3,13`; `results/p34gate_2109_20261130/STAGE1.json` |
| 2242-H | Step 1021's whole-body arm is a graded 0/4. | Read `WHOLE_POWER1021.json`. | **8/8 negatives capped, 0 passes, `qualified false`; the Eye sweep ended `EYE_INCOMPLETE` on a machine limit with 3,562 s unspent.** The note says so; the ledger row says "other designs 0/4". | `results/whole_message_1021_20261104/WHOLE_POWER1021.json`; `notes/IDEAS.md:35179` |
| 2242-I | The record has a readability judge for "no readable text". | Six calibration attempts, 902 to 1042. | **None adopted.** 1042's receipt says `adoption False`; v4's grid has `reachable 0` of 1,134 with **all eligible acceptance vectors identical**, so re-tuning cannot pass. The gate's null clause is exercised as "keyless", not "unreadable". | `results/salad_judge_1042_20261105/CLOSE1042.json`; `results/finnish_readability_v4_20261102/DIAGNOSTICS.json` |
| 2242-J | The 43- and 57-card rungs rest on completed nulls. | Read the sealed decision/rows files. | **43 cards: 2 of 3 shuffles `TIME_CAP`, 1 `UNSAT`; the repair ("exact prefix-key enumeration") has zero ledger hits. 57 cards: the English shuffle capped at 822/899 and the ledger does say so.** | `results/multistart43_1705_20261123/STAGE3.json`; `notes/MULTISTART43_20261123.md:46` |
| 2242-K | The literal-reset line was closed on a clear power failure. | Read the long job's `RESULT.json`. | **Closed on one control draw.** `8-fi` plants 165–175 against a 138 threshold; two of ten controls touch 139; `status POWER_FAIL`, `literal_line CLOSED`, `eye_disposition UNOPENED`, 44,845 awake and 79,390 CPU seconds spent. | `results/keydeckjob_2091_collect/RESULT.json`; `notes/IDEAS.md:43128` |
| 2242-L | The verification layer verified. | Census 294 audit-family notes. | **93 declare a binding failure in their first eight lines; 47 of those prescribe no follow-up; 32 are not named in the ledger.** | `results/gather_2242_20261202/AUDITCENSUS.tsv`; `notes/THREADED_ANCESTRY_20261102.md:149` |

Ideas added, none run (full text and predictions in `notes/gather/GATHER_2242.md`, table I2242):

6. Re-run the three censored reader sheets at 2–4× the 882 s budget (4–6 h) — turns "3/4" into a wall or a pass.
7. Build the h0 whole-window TILE source for the tie kernel (3–4 h, "cheap" by its own note).
8. Grade the 1021 whole-body negatives exactly (3 h).
9. Implement the fixed-hold family's coordinated move class (6–8 h).
10. Build the key-free encoder-vs-deck equality discriminator (6–10 h).
11. Diagnose the degenerate Finnish readability grid (2–3 h).
12. Run the 43-card prefix-enumeration repair on the four capped shuffles (2–3 h).
13. Re-draw the `8-fi` control cell with 60 draws (4–5 h).

Plain-English continuation summary for the daily block. I then checked the live reader gates, the whole-message power arm, the readability instrument and the big literal-deck long job against their own saved results, and found five places where a run that ran out of time is written down as a run that found nothing, plus four next steps that exist only inside their own notes and were never carried out. The clearest new fact is that the record has no adopted readability judge at all: the newest one refused adoption, and the Finnish grid it replaced is degenerate rather than mis-tuned.

## Continuation rows (session 3)

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2242-M | The naming-free Eye line is unrun, or capped. | Read `EYE_RESULTS.json` and the note's own depth table. | **17 cells ran, none capped.** Every one `EYE_EMPTY`, `legal_keys 0`, `capped false` in all 85 output files, ≤ 2.77 s, body depths 4–11; the note says depths are lower bounds and no exhaustive replay is claimed. The ledger says "all capped … no Eye authorization" (34189) and the record's other naming-free row is a genuine cap (36332, step 1130). | `results/naming_nonaffine_20261103/EYE_RESULTS.json`; `notes/NAMING_NONAFFINE_20261103.md:40,66-78` |
| 2242-N | CRIBL1249's two-window shared-reader crib was never run (my own session-1 row). | Follow the NEXT to step 1481. | **Wrong: it ran the same day.** T2 and T9 both refute 7/80; all 8 true cribs and 73/80 wrong cribs **timed out**, so 7/80 is a cap floor. Retracts I2242-5 and shortens the unrun list to four. | `results/tiedcrib_1481_20261119/PILOT.json`; `notes/IDEAS.md:41038` |
| 2242-O | The 31-card rung is a capability wall. | Put the four 31-card receipts on one axis. | **It is a budget and language surface:** 0/4 at 1,200 s (two arms censored), 1/4 at 2,400 s, 2/4 at 9 h (1,026 and 1,024, both certified equivalent), and at 31/899/4 pins one English plant reads while a fresh English plant, its shuffle and three Finnish arms cap. | `results/long31grade_1546_20261121/STAGE3.json`; `results/sealfi31_1692_20261123/ARM_*.json` |
| 2242-P | P37's 2/4 is a clean English/Finnish result. | Read the gate receipt and the note's overrun lines. | **Both passes Finnish (791/1,751 s), both misses English (5,051/7,571 s); EN2 is 436 s past its sheet cap and its size-15 verdict is `OPEN` after a 2.72× allocation overrun (2,423.44 vs 887.30 s).** | `notes/P37RUN_20261130.md:7-27`; `results/p37run_2113_20261130/STAGE2.json` |
| 2242-Q | The reading order behind P37 is verified. | Read 2114/2115/2116 and the ledger grades. | **No: the null degenerates three times** (49 all-zero ties; 16/20 reversal ties; `shuffle_maximum_lead 0` across 20 shuffles), yet 2116 is graded "SIGNAL". And the parked state never names P37 at all (`grep P37` on RESEARCH_STATE = 0). | `results/readorder_2116_20261130/STAGE2.json`; `notes/IDEAS.md:43150` vs `:43127` |
| 2242-R | The current line's misses are statistical. | Count cap rates across the eight newest engines. | **Cost-bound:** caps run 33–91 % (P37 one sheet over cap; 0/8 under cost; 3 capped plants "at most 7/10 by arithmetic"; 4/4 capped at 300 s; 0/6 at 1,200 s with a note saying the budget "was already too short"; 822/902 calls capped; 158/168 timeouts). Each cap is held in its own row; the aggregate is in none. | `notes/TWOMOVERDIAG_20261130.md:3`; `notes/OPENTREE_20261130.md:3`; `notes/IDEAS.md:43276` |

Ideas added this sitting, none run:

14. Re-run the 17 naming-free cells with the joint warmup filter removed, to see whether the wall is the opening equality or the naming (3–4 h).
15. Raise the TIEDCRIB child cap 20 s → 60 s on the 152 timed-out checks (2–3 h).
16. Continue 31-card EN0 from its 899/1,027 certificate with the branch that rescued EN1 (6–9 h).
17. Re-run P37's two English sheets at the Finnish cost, 791–1,751 s (4 h).
18. Tabulate cap rate, cap and bar for the eight cost-bound engines from receipts and price the time each needs at its own coverage growth (2 h).

Plain-English summary for the daily block. I read the 27 run notes the earlier sittings had only skimmed, then the newest layer that no gathering step has touched, and checked nine more quoted numbers against their own saved results. The strongest find is that the naming-free searching was actually run seventeen times and never once ran out of time: each attempt stopped after four to eleven letters of the shortest message, which is a measured ceiling rather than the "all capped" the ledger records.

Correction to my own earlier work: the two-window crib test I had listed as never run was in fact run on the same day and gave the same 7 of 80, so one of the fourteen ideas in this step is withdrawn rather than pending.

## Session 4 rows (05:02–05:07 UTC): the last twenty names on the 2239 list

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2242-S | The October 29–30 audit layer's own follow-ups were carried by later steps. | Grep the ledger for each audit's NEXT phrasing and for step-number rows. | **No.** Six of the thirteen step numbers checked (540, 567, 590, 648, 651, 383/491) have no row keyed to their own step; step 528 is folded into step 503's block. Step 590's NEXT ("explain undefined pooled H / constant first-return hazards") has **0** hits in IDEAS and one repo-wide, in the note that asks for it. Eight of the twenty notes read here never completed their formal run and that is not staged anywhere. | `notes/STATIONARY_A3_FIRST_RETURN_REPLICATION_20261030.md:59`; `results/gather_2242_20261202/VERDICTS4.tsv` |
| 2242-T | The audit layer's failures are its own or the science's. | Read the four receipts of the step-533 failed control. | **Its own, and correctly stated.** `CONTROL.json`, both `CONTINUATION*.json` say `FAILED_CONTROL` (the proposed empty fibre had 391 classes); all 160 rows of `IDENTITIES.json` say `NOT_RUN`. The ledger rows at 30807 and 30860 say exactly that. By contrast step 1799's `B4.json` (678 returns / 57,686, empty enriched/depleted) matches its note and its ledger row to the number. | `results/n7_short_ambiguity_independent_census_20261030/CONTROL.json`; `results/gaplayout_1799_20261126/B4.json` |

Ideas added this sitting, none run:

19. Batch the twelve audit NEXT lines that ask for a fresh-public-book replication, using their retained generators and pinned nine-book pools; expect the two exact replicators (674, 491) to hold and the descriptive ones (651's 13/9/6-of-64, 567's 464/464) to shift, which is the measurement (2–3 h, synthetic only).
20. For step 590's dropped branch, predict that undefined pooled H comes from a killed state reachable by two distinct relative actions (a 0/0, not a small number), then test on 48 fresh synthetic keys with the same enumerator (1–2 h, synthetic only).

Plain-English summary for the daily block (session 4). I read the last twenty notes on the unread list, all of them independent re-checking notes from late October, and looked for the numbers later notes quote from them. These notes are unusually honest — eight of the twenty say in their first lines that their main run never happened, and the four receipts I opened confirm it to the row — but six of the thirteen step numbers I checked are simply missing from the ledger, so nobody can see from the ledger that the work exists or that it was left undone. One of those unfinished follow-ups, explaining why some first-return cases are undefined, has never been written about anywhere else in the repository, so it counts as a genuinely dropped branch rather than a duplicated one.

## Session 5 rows (05:08–05:14Z)

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2242-U | A family-closing exclusion, once certified, is visible in the ledger. | Zero-hit ledger searches for the note's filename, its distinctive phrases, and for any later note that references it. | **No.** `COLLISION_PERIOD.md` closes the period-four collision-bump operation (plaintext ranks 0..38, all 82 nonzero scales) with 164 empty-intersection certificates at K27 and K39 plus monotonicity to width ≤39, and the ledger has **0** hits for the filename, for "collision bump", "164 certificates", "82 nonzero scales" and "every width at most 39"; the only referencing notes are its own three siblings (all 2026-10-27). The nearest ledger row is a *different* note (COLLISION_PERIOD_INVENTORY, I2157-2), which proposes the relaxation this note completed. Its widths 40–46 extension ran and was **not persisted** — a third state beside "capped" and "never started". | `notes/COLLISION_PERIOD.md:45,65,81`; `grep -c` results in `results/gather_2242_20261202/VERDICTS5.tsv`; `notes/IDEAS.md:1868` |
| 2242-V | Quoted screen totals in the older Tier 1 notes are compressed. | Read the screen-19 receipt's three JSON files against the note's headline. | **They match exactly** (943,026 + 126 = 943,152 eligible of 1,124,256 nominal; zero-row key/output/reading streams verified), and the ledger already carries the careful wording. One vocabulary point: the same 126 is called both `contradictions` and `unresolved` inside one receipt. | `notes/SORTED_SEEDED_DECK_PLAN_20261014.md:3-5`; `results/tier1_sorted_seeded_deck_20261014/FINALIZATION.json` |

Ideas added in session 5, none run:

21. Persist the period-four collision probe's widths 40–46 trial objects (`scripts/collision_period_probe.py --minimum`) and give the exclusion one ledger row citing the certificate count; prediction: finite exclusions reproduce at 40–46 and stop at some width W where the centre intersection goes non-empty (45 min, deterministic, no Eye input).

Plain-English summary for the daily block (session 5). I checked two more of our own old run reports against the receipts they left behind, and both match to the digit, including one where the report is careful to say that its "zero readings" means an empty output file rather than a person having read nothing readable. The real find is a different one: an October report shows, with 164 small certificates, that a particular card-shuffling-plus-collision rule cannot produce the eye text for any of the 82 possible scale values up to a 39-letter block — a finished negative result — and that report is invisible from the ledger, which instead lists an earlier, weaker version of the same idea as an open question. Nothing was run this session; I only read and compared.

## Session 6 rows (05:14–05:18Z)

| Row | Hypothesis / record claim | Test or check | Result | Two pointers |
| --- | --- | --- | --- | --- |
| 2242-W | If a note marks one arm of a three-arm screen as "not performed yet", the ledger still holds that arm. | Zero-hit ledger searches for the arm's own wording ("fixed string of 1", "word-equation") plus a check of the two `BREADTH_SCREEN` rows the ledger does carry. | **No.** `notes/BREADTH_SCREEN.md` screens three arms on the same eight bodies; the ledger keys the fractionation arm (`IDEAS.md:43692`, I2152-1, GATHERED) and the directed-edge arm (`:21469`, C04, dropped duplicate) but nothing for the third: "each label emits one fixed string of 1–3 letters", whose status column reads "Controls passed; no Eye or historical-source screen performed yet". The two ledger hits are different arms, and no later note runs the codeword screen. Its control record is stdout-only — `scripts/breadth_polygraphic.py` returns `exhaustive_mismatches 0` over 15,330 enumerated cases (asserted at `:159`) and prints JSON at `:172` with no `results/` file — and it pins `cipher_model_excluded False`, so nothing is excluded. | `notes/BREADTH_SCREEN.md:13,94-104`; `scripts/breadth_polygraphic.py:159,163-172`; zero-hit greps in `results/gather_2242_20261202/VERDICTS6.tsv` |

Ideas added in session 6, none run:

22. Give the variable-length codeword arm its first full-body screen: calibrate `scripts/breadth_polygraphic.py` to full bodies at a declared 1–3-letter bound and node cap, persist the JSON under `results/`, then run one fixed public source with offset/length accounting and independent validation, reporting node-cap cells as UNKNOWN (2–3 h, synthetic then one public source). Prediction: with 83 labels over 1,027 positions the codebook is far more expressive than the text needs, so the binding question is uniqueness rather than existence — expect either no fit or thousands of equivalent maps, i.e. an identifiability result, not an exclusion.

Plain-English summary for the daily block (session 6). I read the last note on the list that had only been skimmed, and it turned out to hold three separate ideas, of which the ledger records two. The missing one is a model where each symbol of the eye text stands for a short run of one to three ordinary letters; the note says its small synthetic tests all passed and that the full eye test has never been run, and nothing later picks it up. Its test counts are real but only printed to the screen, not saved as a record, so I could confirm them in the code but not by opening a receipt file.
