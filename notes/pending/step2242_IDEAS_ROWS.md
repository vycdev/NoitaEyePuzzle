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
