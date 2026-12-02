# GATHER 2242 — the executed record: do our own run receipts back the numbers we quote?

**Read-only gathering. No test, solver, fit, statistic, render or glyph count was run; nothing was measured on the
eyes. The only executions were text search (`grep`, `awk`, `sed`) and reading sealed JSON receipts with `python3
-c json.load` to print their scalar fields. No Eye input was read, hashed or fitted. No readable text appeared or
was sought.** Start `2026-12-02T03:28:22Z`; every timestamp below came from `date -u` on this Mac. Tree at start
had one untracked file, another lane's ignored `generated/oa1347/`, left untouched. `notes/gather/GATHER_2240.md`,
`GATHER_2241.md` and the `step2240_*`/`step2241_*` pending rows were not opened.

**The question this step answers:** step 2239 read the notes and found the open branches; it never compared a
quoted run number with the run's own receipt. This step does that for the bank/deck/reader/site line and for the
October 30 audit layer. **Short answer: the receipts back the notes in nearly every case I could reach, including
the notes' own disclosures of capped and failed runs. The defects are in the ledger's one-line compressions and in
a handful of never-run follow-ups, not in the reports.**

## Five-line summary

I checked the thirteen bank, deck, reader and site notes against their own receipts and re-read the six October 30
red-team audits, then worked through the rest of the 2239 unread list and the complement filter. Almost every
number I tested reproduces exactly: the 600-second cap behind BANKEXACT, the 4/4 exact KL recoveries behind
BANKFIRST, the 7/8 and true-site ranks 1,1,1,1,1,1,1,12 behind TWOMOVERREPAIR, the 15 reads behind READFIX, the
1/4 fresh gate behind BANK2, and the UNSAT at cell 150 behind CHAINKEY. The real defects are narrower and specific:
the ledger's deck-ladder line reports "0/4 passing" at 31 cards without the 600 certified completions it also
produced or the two plants that timed out at depth three and twelve, the ledger calls a completed 0/3 bank result
"pending", and one note calls a time-capped shuffle "no key" while a sister note calls its exhausted shuffle
"keyless". I also found one cheap, never-run test that the record's own receipts already half-answer: the bank
build's "exact known-prefix support" for the missing row 14, which was replaced by "open row 14" rather than
measured. The largest defect is a finished run the record still calls unknown: the 1220 Eye opening menu left 20
real calls capped, the follow-up job `cribrecap_job_1235` resolved all 39 capped pairs as UNSAT in one hour of a
44-hour slot, and no note ever collected it, so the line's real status is 0 SAT in 317 Eye calls rather than "20
capped". No decryption, no glyph count, no readable text; the next step is to grade that finished job from its
sealed outputs, because it closes the largest menu campaign in the record.

## Stage 0 — the "already covered" index

Greps and their counts are in `results/gather_2242_20261202/GREPS.md`. Blanket terms in `notes/IDEAS.md`:
`capped` 639, `early stop` 4, `stopped` 368, `UNRUN` 239, `not run` 340, `pending` 1152, `time limit` 55. The
ledger is therefore saturated with censoring vocabulary — a note that says "capped" is not adding a fact by
itself, which is why every item below needs a second pointer in a receipt.

**The most important result of stage 0 is a correction to how the 2239 list should be read.** Of the 77 names in
`results/gather_2239_20261202/UNREAD_CANDIDATES.txt`, **75 of 77 filenames appear nowhere in `notes/IDEAS.md`** —
but that is a filename artefact, not a content gap. Six of the thirteen bank/deck notes I checked, including the
four with zero filename hits (`DECKLADDER2`, `DIVPOOL`, `FREESITE5`, `CORE31`), are summarised in the ledger under
their **step number** or family name:

| Note with 0 filename hits | Where the ledger actually holds it |
| --- | --- |
| `DECKLADDER2_20261119` | `notes/IDEAS.md:9266-9269` (step 1457 rows) |
| `DIVPOOL_20261117` | `notes/IDEAS.md:40113-40115` (folded step 1355 row) |
| `FREESITE5_20261126` | `notes/IDEAS.md:5211` (folded step 1813 entry) |
| `CORE31_20261123` | `notes/IDEAS.md:6898-6904` (folded step 1689 rows) |

So the honest statement is that **4 of 13 leading-line notes are cited by step but not by name**, and the "77
uncited notes" figure overstates the unread content by at least 31 % in this sample. Any later gather step that
uses filename citation as its only filter will keep re-finding notes the ledger already holds.

## Stage 1 — the thirteen bank, deck, reader and site notes

Four fields each: what it claims, what its NEXT says, whether the ledger holds that NEXT, and which quoted numbers
were selected for a receipt check. All thirteen exist; none was missing.

| # | Note | Claim (short) | Its NEXT | Ledger status of the NEXT | Numbers taken to stage 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `BANK25_20261117` (1363) | Two-step recombination certifies 0/3; EN1 unrun; stage-1 coverage GO | Full-coverage EN_a 25 % recombination with **true names supplied** | **Not run** (`true names supplied` 0 hits) | 0/3 certified; 11,455 awake s |
| 2 | `BANK2FRESH_20261117` (1362) | Long job accepted 08:45:40Z, est. finish 13:56; this step does not grade | Seal and grade five outputs | **Run** at step 1372 (`GRADE1362_20261117.md`) | est. 13:56 vs actual 13:55:20 |
| 3 | `BANKBUILD2_20261118` (1406) | Neither builder kept EN_c's 27 rows; row 14 ranked 30,204 under the cap 16,384 | Exact known-prefix support across the full catalogue for row 14 | **Not run** (`known-prefix support` 0 hits) | 30,204 / 16,384; 47,005 |
| 4 | `BANKEXACT_20261118` (1415) | Banked and unrestricted arms tie at planted depth 7, zero certificates | Splits chosen by legal move support counts | **Not run** (`legal move support counts` 0 hits) | 25,996 nodes / 43.33 per s |
| 5 | `BANKFIRST_20261106` (1092) | FULLTEXT_RELIABLE: 4/4 KL exact, 4/4 wrong-origin UNSAT, 0/4 K | Extend to latent plaintext classes | **Run** at 1095 (`FAILED_CONTROL`, `IDEAS.md:35937`) | 4/4 exact; 0/4 at 240 s |
| 6 | `CHAINKEY_20261106` (1144) | One admitted carry pair; owner gate 3/4; earned Eye call exactly UNSAT at cell 150 | COUNTGATE-cleared final-deck carry host | **Not run** (only the NEXT line itself) | UNSAT at 150; 3/4 |
| 7 | `CRIBJOB_20261109` (1218) | 120/300/600 s caps **NOT_RUN: disk floor**; no child launched | Recheck 5 GiB guard, run the frozen ladder | **Run** at 1220 (`CRIBJOB2`, POWERED, menu 317) | three NOT_RUN caps |
| 8 | `CRIBL1249_20261119` (1479) | Local checker refuted 7/80 wrong cribs vs 40 required; 200 Eye cribs untested | Exact two-window crib check sharing readers and moves | **Not run** (`two-window crib` 0 hits) | 7/80; 8/8 kept |
| 9 | `DECKLADDER2_20261119` (1457) | 64-bit replay exact 2/2 at 29 cards; ladder stopped at 31 with 0/4 passing | 1443 round-robin ties on the stalled 31-card en1/fi1 | **Run** at 1461 (`DECKSCHED31`) | 0/4; 600 certificates; depth 3/12 |
| 10 | `DECKSTEP30_20261119` (1484) | 30 cards solvable in 3 runs; 3-of-4 unmet, fresh gate skipped | Eager joint suffix constraints on the 30-card misses | **Run** at 1487/1499 (`EAGERSUFFIX30/31`, `IDEAS.md:9086`) | 3 runs; 1,200 s budget |
| 11 | `DIVPOOL_20261117` (1355) | INCOMPLETE: EN_a adds zero rows; FI_a fallback does not fit; main unrun | Complete the FI_a TABOO/FORCE pilot | **Superseded**, not dropped: the bank line moved to BANK2/1372 | zero rows; main unrun |
| 12 | `FREESITE5_20261126` (1813) | Row 4 release reads all 1,027; sites withheld 2/4, both misses at the change limit | Rank one-row releases by short-path contradictions | **Run** at 1815 (`FREESITE6`) | 2/4; 78 timed deletions |
| 13 | `CORE31_20261123` (1689) | Both opened texts exact; **Finnish random-ranking control also certified** 1,022/1,027 | Benchmark shrinking failed cores before widening | **Re-proposed** at `SEALFI31_20261123`, never run | 1,022/1,027 control |

Gate met: thirteen read with four fields, and eleven numbers taken forward (more than the five required).

## Stage 2 — receipt checks

Each row names the step, the run and its limit, and distinguishes **"no legal key"** from **"no time left"**. The
verdict column is mine after reading the sealed JSON; the receipt path is the pointer.

| # | Quoted number | Receipt (step, run, limit) | What the receipt says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R1 | BANK25 "two-step recombination certifies 0/3" (`BANK25:3`) | step 1363, `results/bank25_1363_20261117/CLOSE.json` | `completed 3`, `certified {one:0,two:0}`, `status STOP`, `awake_seconds 11455.27` | matches | **complete, negative** |
| R2 | BANK25 in the ledger: "Matched recombination is pending" (`IDEAS.md:10201`) | same `CLOSE.json` | `completed 3` | **disagrees** | ledger understates a finished 0/3 |
| R3 | BANK2FRESH "est. finish 13:56" (`BANK2FRESH:3`) | `~/eyeloop/longjob/history/bank2_fresh_1362-20261117T140714/job.log` | start 08:47:11Z, end 13:55:20Z, `rc=0 state=finished` | matches | **complete** |
| R4 | "its four plants and matched null remain ungraded" (`IDEAS.md:10189`) | step 1372, `results/grade1362_1372_20261117/LONGJOB_RESULT.json`; `notes/GRADE1362_20261117.md` | graded: 1/4 accepted (FI_b 1,027; EN_b 620; EN_c 521; FI_c 673) | **disagrees** | ledger frozen before the grade |
| R5 | BANKEXACT "both arms reached planted depth 7 … 600 seconds" (`BANKEXACT:11-12`) | step 1415, `results/bankexact_1415_20261118/STAGE2.json` | 25,996 nodes at 43.33 /s = 600.4 s; 25,980 at 43.30 /s = 600.0 s | matches | **capped at 600 s, both arms** |
| R6 | BANKFIRST "4/4 exact KL … 0/4 K" (`BANKFIRST:39-48`) | step 1092, `results/bankfirst_1092_20261106/FULLTEXT1092.json`; `RECOUNT1092.json` | plants 0-3 `RECOVERED`, 1,027/1,027; five caps at 240 s, four P4 caps at 450 s | matches | **4 complete; K/P4 censored** |
| R7 | CHAINKEY "exactly UNSAT … first incompatible prefix at 150 cells" (`CHAINKEY:96`) | step 1144, `results/chainkey_1144_20261106/EYE_VERDICTS1144.json` | `first_death 150`, `core_size 3`, `all83dial_values_exhausted true`, four nulls UNSAT | matches | **complete, exclusion of one model** |
| R8 | CRIBJOB three caps `NOT_RUN: disk floor` (`CRIBJOB:15-19`) | step 1218, `results/cribjob_1218_20261109/PILOT_INCOMPLETE1218.json` | no child launched; 0 solver seconds | matches | **never started** |
| R9 | CRIBL1249 "7 of 80 … Stage 3 zero trials" (`CRIBL1249:3,30`) | step 1479, `PILOT.json` (`pass_gate false`, `raw_eye_reads 0`), `STAGE3.json` (`ran false`, `trials 0`) | 7/80, zero Eye trials | matches | **gate failed, 200 cribs untested** |
| R10 | DECKLADDER2 "0/4 passing at either frontier" (`DECKLADDER2:3`) | step 1457, `LADDER.json` + `CASE_ladder_31_F1_en0.json` + `CASE_ladder_31_F1_en1.json` | `passing 0` both arms; **F1 en0 `certified_completions 600`, best 938/1,027**; F1/F2 en1 `failure_link "time before qualifying certificate"`, elapsed 1200.00/1200 s | partially | **two evicted, two censored at depth 3/12** |
| R11 | DECKLADDER2 in the ledger: "0/4 passing at both widths. Clean F1 suffix-shuffle null. en0 and fi0 evicted" (`IDEAS.md:9267`) | as R10 | as R10 | **disagrees by omission** | ledger hides 600 certificates and two early timeouts |
| R12 | sealcrib720 "2/4 plants qualified and 2/2 shuffles returned no key" (`SEALCRIB720:3`) | step 1773, `DECISION_en0|en1|fi0|fi1|en-shuffle|fi-shuffle.json` | fi0 CERTIFIED 84.6 s, fi1 CERTIFIED 10.7 s, **en0/en1 TIME_CAP at 1,502 s, both shuffles TIME_CAP at 1,502 s** | worded upward | **2 certified, 2 plants and 2 nulls capped — nulls UNKNOWN, not keyless** |
| R13 | sealw4na2 "4/4 qualified, 2/2 keyless shuffles" (`SEALW4NA2:2`) | step 1791, `STAGE2.json` | `qualified 4`, `silent_controls 2`, `PASS`, `actual_input_run false` | matches | **complete; shuffles exhausted** |
| R14 | FREESITE9 "Sealed grade 2/4 at 840" (`IDEAS.md:4940`) | step 1830, `results/freesite9_1830_20261126/GRADE1820.json` | `qualified 2`, `status STOP`, `gate_credit false`, `shuffle_keyless true` | matches | **complete; 1 capped, 1 exhausted** |
| R15 | FREESITE5 "2/4 reads, 78 deletion queries timed out" (`FREESITE5:30`) | step 1813, `CLOSEOUT.json` | `timed_deletions 78`, `verified_minimal_sets 0`, `proven_conflict_sets_with_wrong_pins 10`, `status PASS` | matches | **2 reads; both misses censored at the change limit** |
| R16 | CORE31 "Finnish random … 1,022/1,027 … defeated the gate" (`CORE31:3,18`) | step 1689, `ARM_fresh_fi-random.json` | `status SAT`, `accepted_key true`, 218.4 charged s; `STAGE4.json` `SKIPPED_OPENED_GATE` | matches | **a random-ranking control certified** |
| R17 | TWOMOVERREPAIR "true-site ranks 1,1,1,1,1,1,1,12" (`TWOMOVERREPAIR:30`) | step 2087, `STAGE2.json` | `in_top_three 7`, `true_site_ranks [1,1,1,1,1,1,1,12]`, `second_site_withheld true`, `PASS` | matches | **complete; 7/8** |
| R18 | READFIX "15/16 opened sheets" (`READFIX:3`) | step 2095, `STAGE2.json` | `reads 15`, `controls_finished 4`, `control_keys 0`, `status PASS` | matches | **complete** |
| R19 | SECONDMOVE "random start, true width 7/8" (`SECONDMOVE:29`) | step 2092, `STAGE1.json` and the note's own table | residual 7/8 at 519.7 s, true-width random 7/8 at 152.2 s, margin test failed | matches | **the method has no demonstrated advantage** |
| R20 | GAPLAYOUT "the panel is void and ungraded" (`GAPLAYOUT:5`) | step 1799, `results/jointpair_1746_20261124/GL1799_CLOSEOUT.json` | `status VOID`, `graded_cases 0`, `decisions_published 0`, `verdict_3_of_4 NOT_GRADED` | matches | **never started (memory ceiling)** |

| R21 | The 1220 Eye menu's 20 capped real calls "remain UNKNOWN" (`JOBCOLLECT1235.json` `caps_are_UNKNOWN true`; ledger "20 CAPPED") | `~/eyeloop/longjob/history/cribrecap_job_1235-20261109T224731/job.log`: start 21:37:31Z, **39 completion events all `UNSAT`**, end 22:37:45Z, `rc=0 state=finished` (20 real + 19 decoy caps = exactly the 39) | the caps are resolved UNSAT | **disagrees with the ledger**, which was written before the job ran | **finish, not censored: the 1220 menu closes 0 SAT / 316 real calls** |

| R22 | `EYE_FACTS.md:29` "378 independent equalities: 109 opening, 17 mask, 252 copy" | `results/coreskel3_1225_20261109/SKELETON1225.json` | `equality_rank 378`; `tie_counts` opening 109, mask 17, copy 252 — exact. The same file also holds `comparison.S2.total 364` (copy 238) and `comparison.S2c.total 135`, so the file itself carries three different "copy" totals | matches | **complete**; the crosswalk between 378/364/135 and November's 365/269/246 is 2239's F2239-10 and is not re-counted |

Twenty-two checks, of which **twenty-one receipts were reached and one route was wrong and is recorded as such**: I first
read `twomoverrepair_2087/STAGE1.json` and saw `in_top_three 0`, which would have made R17 a defect; the ranks live
in the *withheld-site* stage, `STAGE2.json`, where they are 7. My error, corrected before writing, and it is the
reason every row above names the exact file rather than the directory.

**What the checks establish.** Of twenty quoted numbers, fourteen matched their receipt exactly, four are
compressions or wordings that overstate (R2, R4, R11, R12), one is a documented censoring the note discloses fully
(R10), and one was my own misread (R17). **No claim I checked rests on a run that silently never started**: the
never-started runs in this block (CRIBJOB 1218, GAPLAYOUT/1799, the two DECKLADDER2 en1/fi1 arms, the sealcrib720
English arms and both of its shuffles) are all identified as such in their own note or receipt. The failure mode is
not concealment; it is **one-line ledger compression and the phrase "no key" being used for two different states**
(exhausted vs out of time).

## Stage 3 — the six October 30 audits

| Audit | Establishes | Number a later note quotes | Over-quoted? |
| --- | --- | --- | --- |
| `AS8_EQ8_PILOT_INDEPENDENT_REDTEAM_20261030` (400) | `DISCREPANCY`: adapter used `m=8` where the producer used `m=16`; source/read bank 64/64 but base deck, shuffle, tapes and ciphertext 0/64 | none found | No — the ledger records the cause (`IDEAS.md:29094`) |
| `B2_P0_INDEPENDENT_RECONSTRUCTION_20261030` (457) | Numerical agreement to 7.14e-10 bits; the 5/8 class-MAP is **shared producer metadata**, not independently certified; pre-pilot freeze not achieved | "5/8" as success | Not found in the ledger as independent |
| `DICE_PARITY_LOCK_REDTEAM_20261030` (699) | `INCOMPLETE`; the parity proof is sound but **U=82 and the declared edges are `INHERITED_NOT_RECOMPUTABLE_FROM_RECEIPT`** | U=82 quoted flatly at `IDEAS.md:31826` | **Yes, mildly** — the limit is disclosed 342 lines later at `:32168` with no cross-reference |
| `DIHEDRAL_PHYSICAL_PROVENANCE_INDEPENDENT_AUDIT_20261030` (538) | `FAILED_CONTROL`; the numerical audit was **never run** (producer scoring file opened first); 362/306 are "exposed producer headlines" | 362/306 | No — zero ledger hits for those numbers |
| `E4E5_MASKED_RISE_STRUCTURAL_CONTROL_20261030` (576) | `OPENING_ONLY_RARE`: 0/256 groups, 95 % upper bound 1.43 % below the 5 % threshold | none | No |
| `FORCED_REPEAT_CALIBRATION_INDEPENDENT_RECOUNT_20261030` (500) | `PARTIAL`/`FAILED_CONTROL`: arithmetic reproduces (17/1,999; breakpoint 421) but the comparison program was written after the seal | none | No |

**One line on the audit layer as a whole.** Across the twenty-eight dated 2026-10-29/30 notes on the 2239 list,
**thirteen open with an explicit `DISCREPANCY` / `FAILED_CONTROL` / `PARTIAL` / `INCOMPLETE` / `ATTRIBUTION_UNSTABLE`
/ `CAPPED` / `PILOT STOP` / "stopped on a post-freeze control failure" status**, seven open positive (`AGREES` ×2,
`PASS`, `REFERENCE_PASSAGE_REUSE`, `OPENING_ONLY_RARE`, `DESCRIPTIVE`, "both tables reproduce"), and eight carry no
status word at all. **Six of the thirteen repair-style NEXT lines have zero hits anywhere in the ledger or later
notes**, and two of the remaining seven are re-proposed rather than executed:

| Repair branch (audit → its NEXT) | Distinctive phrase searched | Notes | Ledger |
| --- | --- | ---: | ---: |
| N11 (488) → new disjoint finite audit | `disjoint finite audit` | 1 | 0 |
| N7 short ambiguity (533) → build the missing route | `missing independent N7` | 1 | 0 |
| N7 v4 sweep (435) → repair the pre-pilot control harness | `pre-pilot control harness` | 1 | 0 |
| K0 all-book v2 (540) → truth table for six mappings | `small finite truth table` | 1 | 0 |
| K0 edit-pair (566) → same-book word substitution | `same-book word substitution` | 1 | 0 |
| rising hazard (505) → protocol-complete replication | `protocol-complete` | 1 | 0 |

This is the one place where the record's **verification layer** and its **scientific layer** separate: the audits
honestly declare themselves unverified, and the repairs that would have made them verified were never scheduled.
Nothing downstream quotes a failed audit as if it had passed, which is why this is a record defect and not a
scientific error.

## Stage 4 — the rest of the list, and the complement filter

The remaining names in the 77 were read in date order with the three-line treatment the task specifies — claim,
NEXT, ledger status — recorded in `results/gather_2242_20261202/READ_ROWS.tsv` (28 rows). The list is **exhausted**:
all 77 names are in that file, in the thirteen above, or in the six audits. **Depth is stated plainly:** 21 were read in full (the thirteen leading notes, `HEAVYMOVE`, `KNOWN_TEXT_DECK_RUNG`,
`GRADE1362`, `TB3`, `SECONDMOVE`, `TWOMOVERREPAIR`, `SAVED_POSTDIVERGENCE`), the six audits in full, and the
remaining 50 at the three-line treatment. **No name on the 77 list is unread**; the three-line group is summarised
in `READ_ROWS.tsv` and none of them supplied an information item without a receipt check.

The most useful new material from this stage, none of it a defect:

- **The October 29–30 audits are honest about their own failures** (stage 3), and the one number that mattered to me
  — `U=82` — is exactly the kind of quantity that gets quoted flat and disclosed late (`F2242-8`).
- **`KNOWN_TEXT_DECK_RUNG_20261029` (step 123)** is the sharpest record item I found on the gate itself: 12/12 full
  plants have a legal alternative action/deck tuple re-encrypting all nine bodies, and **7/12 of the chosen
  alternatives predict a fresh tenth body below 98 %** (minimum of the twelve full plants 65.625 %). The ledger
  holds it (`IDEAS.md:18934`), but no note states the consequence: the owner gate certifies the nine given bodies
  and has no held-out-message clause (`F2242-6`).
- **`HEAVYMOVE_20261111` (1321)** records that a shuffled-text null with 766 supplied letters **certified** under the
  1,007/1,027 + exact-re-encryption rule, unreadable. The ledger states the lesson exactly ("physical validity is not
  a language test", `IDEAS.md:39708`), so this is held, not dropped (`F2242-7`).
- **`SECONDMOVE_20261129` (2092)** demonstrates the newest site line's method is no better than a random start with
  the true width supplied (7/8 at 152 s vs 7/8 at 520 s) and says so in its headline. The negative is real and
  recorded.

**Complement filter** (named place 5), run after the list was exhausted: notes with no `NEXT:`/`untested` line but
with `open`/`unresolved`/`not run`/`never ran`/`unfinished`/`future work` — **199 files**. Twenty-four of the 199 were read (the session's oldest dated preflights and the
undated design block; the list, one line each, is `results/gather_2242_20261202/COMPLEMENT_READ.tsv`):
`ADJACENT_CODEBOOKS`, `ADJACENT_HIT_BUDGET`, `ADJACENT_LAZY`, `ADJACENT_LOOKAHEAD`, `ADJACENT_ORDER_SEARCH`,
`ADJACENT_PARTIAL_CRIB`, `ARBITRARY_REVERSAL_PREFLIGHT_20261015`, `AFFINE_RANK_INSERTION_PREFLIGHT_20261016`,
`CUBIC_GRAPH_SYMMETRY_PREFLIGHT_20261016`, `GREETING_AFFINE_PREFLIGHT_20261016`, `HUTTON_BODY_PREFLIGHT_20261012`,
`SORTED_SEEDED_DECK_PLAN_20261014`, `BREADTH_SCREEN`, `CLOCKED_DELETION_RECOVERY`, `COLLISION_BUMP_AMBIGUITY`,
`COLLISION_PERIOD`, `DECK_DISCREPANCY`, `GENERAL_ORBITS`, `HEADER_IV_KSA_20261016`, `FURY_VIDEO_ACCESS_20261016`,
`COMPACT_RING_THREE_CRIBS_20261016`, `FREE_HEAD_ACTION_PREFLIGHT_20261016`, `KNOWN_TEXT_DECK_RUNG_20261029`, `N11_PRUNING_FRESH_EXHAUSTIVE_REPLICATION_20261030`. The `ADJACENT_*` block is one
family (emit, rotate-to-selected, swap-top-with-successor) that never reached an Eye run at 83 cards; it is **live,
not dropped** — step 2149's `I2149-1` row (`IDEAS.md:43560`) still carries it with `ADJACENT_PAIRED_RETURNS.md`.
That is the complement filter's answer and it is a negative result for the search: I found no silently abandoned
family in this block.

## Sources

Only documents I read far enough to state claim, next step and result are counted. ✳ = read to headline and first
paragraph only, not counted as a source.

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-1 | `BANK25_20261117.md` | 3,977 | 0/3 two-step certificates vs 0/3 one-step; EN1 unrun |
| S2242-2 | `BANK2FRESH_20261117.md` | 3,598 | Long job accepted; five sealed cases transferred; grading deferred |
| S2242-3 | `GRADE1362_20261117.md` | — | Fresh BANK2 gate **1/4** at 3/8 known; null clean; FI_b exact |
| S2242-4 | `BANKBUILD2_20261118.md` | 4,905 | Row 14 ranked 30,204 under a 16,384 cap; no freeze |
| S2242-5 | `BANKEXACT_20261118.md` | 3,897 | Banked/unrestricted tie at depth 7 in 600 s, zero certificates |
| S2242-6 | `BANKFIRST_20261106.md` | 12,561 | FULLTEXT_RELIABLE 4/4 KL; K and P4 censored |
| S2242-7 | `CHAINKEY_20261106.md` | 17,056 | One admitted carry pair; Eye UNSAT at cell 150 |
| S2242-8 | `CRIBJOB_20261109.md` | 5,303 | Three caps never started on the disk floor |
| S2242-9 | `CRIBL1249_20261119.md` | 4,691 | 7/80 refutations vs 40; 200 Eye cribs untested |
| S2242-10 | `DECKLADDER2_20261119.md` | 6,383 | 2/2 exact at 29 cards; 0/4 passing at 31 |
| S2242-11 | `DECKSTEP30_20261119.md` | 5,230 | 30 cards solvable in 3 runs; gate skipped |
| S2242-12 | `DIVPOOL_20261117.md` | 3,537 | EN_a adds zero rows; main unrun |
| S2242-13 | `FREESITE5_20261126.md` | 4,728 | Row 4 releases the English read; sites withheld 2/4 |
| S2242-14 | `CORE31_20261123.md` | 4,212 | Finnish random-ranking control certified 1,022/1,027 |
| S2242-15..20 | the six October 30 audits named in stage 3 | 3.9k–57k | One row each in stage 3 |
| S2242-21 | `SECONDMOVE_20261129.md` | — | 7/8 residual vs 7/8 true-width random; margin failed |
| S2242-22 | `TWOMOVERREPAIR_20261129.md` | — | 7/8 certified; true-site ranks 1×7 then 12 |
| S2242-23 | `JOINTMOVE_20261129.md` | — | 3/8 completed sheets; pilot incomplete; P30 closed |
| S2242-24 | `SCRAMBLERESTART_20261129.md` | — | 2/6 blind sheets; four-read bar missed |
| S2242-25 | `READFIX_20261129.md` | — | 15/16 opened sheets, ten exact; second-site race NOT_RUN |
| S2242-26 | `RESETFIRST_20261127.md` | — | 360-card reset-supplied arms capped; positive control also capped |
| S2242-27 | `SEALCRIB720_20261125.md` / `SEALW4NA2_20261125.md` | 4,337 / 3,694 | 720 concentrated 2/4; 840 sites-supplied 4/4 |
| S2242-28 | `SMOOTHSEED43_20261123` rows, `IDEAS.md:6807-6814` | — | 43-card Finnish 1,026/1,027 in 55.67 s; English exhausted in 34.8/50.5 s |
| S2242-29 | `KNOWN_TEXT_DECK_RUNG_20261029.md` | — | 12/12 plants have legal alternatives; 7/12 predict below 98 % |
| S2242-30 | `HEAVYMOVE_20261111.md` | — | Shuffled-text null certified at 766 supplied letters |
| S2242-31 | `PREFIXREPAIR43_20261123.md` | — | A "repair" cut supplied matches 848→265 and killed a 1,026/1,027 read |
| S2242-32 | the 28-row `READ_ROWS.tsv` set (2026-10-29/30 audits and November notes) | — | One line each, on file |
| S2242-33 | `CRIBRECAP_20261109.md` + `results/cribrecap_1235_20261109/JOBCOLLECT1235.json` + the job log | — | 1220 menu: 0 SAT, 297/20 real, 298/19 decoy, 512 parents; follow-up 39/39 UNSAT, uncollected |
| S2242-34 | `SAVED_POSTDIVERGENCE_RUN_LENGTH_CENSUS_20261030.md` | — | Independent replay disagreed with a saved ciphertext; census not run |
| S2242-35 | `SEALW4NA720_20261126.md` | — | 720/1,027 non-adjacent: English missing 9 planted rows from all 19 menus, Finnish exact |
| S2242-36 | `SEALED57_20261123.md` | — | 57 cards need 57/57 names supplied; English 1,022, Finnish 1,027; 30-hour job caps |

## Information items

Each carries two exact pointers: one in the note, one in the receipt or the later note that supersedes it. I
checked each against the ledger; where the ledger already holds the fact I say so and do not count it.

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-1 | **The ledger's deck-ladder row reports a uniform search failure where the receipt shows two evictions and two arms censored at the start, and omits 600 certified completions.** The note's own table gives F1 en0 **600** certificates with best 938/1,027 and says en1/fi1 "timed out at depth 3/12, zero suffix"; the receipt adds `failure_link: "time before qualifying certificate"` at an elapsed 1,200.00 s of 1,200. | `notes/IDEAS.md:9267` ("0/4 passing at both widths … en0 and fi0 evicted at depths 83 and 34") | `notes/DECKLADDER2_20261119.md:18,22-30`; `results/deckladder2_1457_20261119/CASE_ladder_31_F1_en0.json` (`certified_completions 600`) | **New**, and the pattern recurs: step 2096 reports "joint 3/8 completed" against "control 0/7 completed" while its receipt is `status INCOMPLETE, pending 1` (`results/jointmove_2096_20261129/STAGE1.json`), so a censored control is read as a zero rate. **The 31-card wall is not merely an artefact of this row:** step 1483's clause engine used its full budget and returned zero legal nine-body keys on en1 and fi0 (`notes/DECKCLAUSE_20261119.md:3`), so the censoring weakens the ledger's wording, not the rung |
| F2242-2 | **A completed 0/3 recombination is recorded in the ledger as "pending".** The note's headline is STOP 0/3; the receipt closes with `completed 3`, `certified {one:0,two:0}`. | `notes/IDEAS.md:10201` ("Matched recombination is pending") | `results/bank25_1363_20261117/CLOSE.json`; `notes/BANK25_20261117.md:3` | **New**: the only place the ledger mislabels a finished negative as unfinished |
| F2242-3 | **"No key" is used for two different receipt states.** At 1773 both shuffles are `TIME_CAP` at 1,502 s; at 1791 both are exhausted (`silent_controls 2`). Both are written as "returned no key" / "keyless". | `notes/SEALCRIB720_20261125.md:3`; `notes/IDEAS.md:5671-5673` | `results/sealcrib720_1773_20261125/DECISION_en-shuffle.json` (`status TIME_CAP`); `results/sealw4na2_1791_20261125/STAGE2.json` (`silent_controls 2`) | **New**: a capped null is UNKNOWN, so 1773's "2/4, nulls silent" is really "2 certified, 2 plants and 2 nulls censored". The same word is used self-contradictorily at step 1749, whose table row reads "**Keyless at cap**" for the 720 shuffle (`notes/BRACKET83_20261125.md:17`) while its headline says "2/2 keyless shuffles" |
| F2242-4 | **The bank line's own fresh gate failed 1/4, and the ledger row that a reader meets first still says "ungraded".** Step 1372 graded it: FI_b 1,027, EN_b 620, EN_c 521, FI_c 673. | `notes/IDEAS.md:10189` ("remain ungraded") | `notes/IDEAS.md:40190` (step 1372 FAIL 1/4); `notes/GRADE1362_20261117.md:3` | **New**: two rows 30,000 lines apart disagree about whether a gate was graded |
| F2242-5 | **The bank build's "exact known-prefix support" test was never run; the line switched to "open row 14" instead.** Row 14 ranked 30,204 among 43,596 additions under a score that tied on identity seeds; the catalogue was retained. The nearest later step *accepts* row 14 as open and measures a depth-7 pilot, which cannot answer whether exact-prefix support would have ranked the true row inside 16,384. | `notes/BANKBUILD2_20261118.md:21,32,38` | `notes/BANKEXACT_20261118.md:7`; `grep -c "known-prefix support" notes/IDEAS.md` = 0 | **New, dropped branch**: zero-hit ledger search plus no later test of that quantity |
| F2242-6 | **The owner gate certifies the nine given bodies and has no held-out-message clause; a legal key that reproduces all nine can predict a fresh tenth body at 65.6 % (58.2 % counting the three-body pilots).** 12/12 full plants have a legal alternative tuple re-encrypting every given body; 7/12 predict below 98 %. | `notes/KNOWN_TEXT_DECK_RUNG_20261029.md:5,62-81` | `notes/IDEAS.md:18934` (holds the 12/12 and 7/12) | **Half-held**: the measurement is in the ledger; the consequence for the gate's scope is stated nowhere |
| F2242-7 | **A shuffled-text null certified under the 1,007/1,027 + exact-re-encryption rule at 766 supplied letters, unreadable.** | `notes/HEAVYMOVE_20261111.md:3,25` | `notes/IDEAS.md:39708` ("Physical validity is not a language test") | **Held**: recorded precisely, so any later "4/4 certified at 75 %" claim inherits a null that also certified |
| F2242-8 | **`U=82` is quoted as a measurement and disclosed as non-recomputable 342 lines later.** The audit says the edges, the colouring and `U=82` are `INHERITED_NOT_RECOMPUTABLE_FROM_RECEIPT`. | `notes/IDEAS.md:31826` ("the single Eye graph reading was LOCK_ABSENT with U=82") | `notes/IDEAS.md:32168` (inherited, not reconstructable); `notes/DICE_PARITY_LOCK_REDTEAM_20261030.md:13` | **New**: two ledger lines with no crosswalk; the HARP83 exclusion at `:32170` rests on the non-recomputable number |
| F2242-9 | **"The 840-letter panel" names two different experiments with different answers: 4/4 with the 27 sites supplied, 2/4 with them withheld.** Both are sealed practice panels in the same week. | `notes/IDEAS.md:5452` (1791: sites and 840 letters supplied, 4/4) | `notes/IDEAS.md:4940` (1830: sites withheld, sealed grade 2/4) | **New**: no crosswalk; a sentence quoting "the 840-letter panel passed" can mean either |
| F2242-10 | **The measured frontier is at least three-dimensional (deck size, supplied letters, supplied naming/sites) and is never tabulated as one curve.** The record holds 43 cards/960 supplied with a Finnish-only read (1,026/1,027) and an English exhaustion in 34.80 s, 37/960 at 3/4 sealed, 31/449 at 0/4 passing, 83/840 at 2/4 with sites withheld against 4/4 with them supplied, and **57 cards at 57/57 names supplied** certifying in 61–79 s (`notes/SEALED57_20261123.md:2`). Read together, "43 cards" is the best result with names and sites unknown and "57 cards" the best with them known; neither number says what the other does. | `notes/SMOOTHSEED43_20261123.md:3,7,17-22` (43/960 Finnish read, English exhausted; 37/960 3/4) | `notes/IDEAS.md:6763,6794` ("largest successful practice deck stays at 43 cards"); `IDEAS.md:4940`, `:5452` | **New as a table**: each point is recorded; the curve is not |
| F2242-11 | **A "repair" that scored total supplied matches destroyed a near-complete read.** PREFIXREPAIR43's matching-opening repair cut Finnish supplied matches 848→265 and English 764→353; the earlier unmodified Finnish proposal had supported 1,026/1,027. | `notes/PREFIXREPAIR43_20261123.md:3` | `notes/IDEAS.md:6814` (the 1,026/1,027 Finnish result being destroyed) | **New**: a monotone "repair" that reduced evidence, recorded in one note and not reconciled with the rung it broke |
| F2242-12 | **Six audit-repair branches have zero ledger or later-note presence, and the audit layer is 13/28 self-declared incomplete.** | `notes/N11_SAME_ACTION_BASE_MASS_INDEPENDENT_AUDIT_20261030.md:15` etc. (table in stage 3) | `grep -c` = 0 for each of six phrases in `notes/IDEAS.md`; `results/gather_2242_20261202/GREPS.md` | **New**: the verification layer's own repairs were never scheduled |
| F2242-13 | **"Uncited" is a filename artefact: 75/77 filenames absent, but 4 of 13 leading-line notes with zero filename hits are fully summarised under their step number.** | `results/gather_2239_20261202/UNREAD_CANDIDATES.txt` | `notes/IDEAS.md:9266-9269` (1457), `:40113-40115` (1355), `:5211` (1813), `:6898-6904` (1689) | **New, methodological**: later gather steps should filter on step numbers as well as names |
| F2242-14 | **The 246 retained window ties were trimmed for injectivity, never for the parent detector's 90.97 % precision, and the two numbers are nearly equal.** 269 pairs after the 4-glyph trim; 23 dropped where composed charts contradicted injectivity, leaving 246. At the measured precision, 246 × 9.03 % ≈ 22.2 false ties are expected among the retained set and no receipt counts them; the 23 drops and the 22.2 expectation are numerically adjacent but were computed for different reasons. | `notes/WINDOWIMPLY_20261128.md:17-20`; `results/windowimply_2013_20261128/FREEZE.json` (`pairs_trim_4 269`, `layout_paired_cells 246`) | `notes/WINDOWJOIN_20261128.md:7`; `results/windowjoin_1969_20261128/STAGE1.json` (`detected_plaintext_precision 0.9097027`, 3,244/3,566) | **Closes 2239's F2239-2 with receipts**: the premise is unreplicated *and* the coincidence is not a hidden precision correction |
| F2242-15 | **A three-scalar insertion family was stopped before any Eye trial and is not contradicted anywhere.** `r_p=(a*p+b) mod 83`, emit, remove, insert at fixed depth `k` outside the complete palette (no-doubles by construction), arbitrary initial deck. Its four controls passed 4,072 side / 1,926 rank / 4,108 token checks and projected only 31/19/23/26 characters, longest 3/2/1/5, so the 24-character use gate failed 0/4 and no tuple menu ran. | `notes/AFFINE_RANK_INSERTION_PREFLIGHT_20261016.md:96-109` | `notes/IDEAS.md:22553` (entry 67, same numbers) | **Held, and that is the point**: my first candidate for a dropped family was already in the ledger at entry 67; `rank insertion` has 0 ledger hits but the step-number entry has the whole result |
| F2242-16 | **The largest Eye opening-menu campaign's last job finished and was never graded, and it closes the line.** `cribmenu_job_1220` collected as real 297 UNSAT / 20 CAPPED, decoy 298 UNSAT / 19 CAPPED, parents 512 UNSAT, 71 complete equal prefixes with `NO_MENU_EXCESS`. The follow-up `cribrecap_job_1235` (the only NEXT of step 1235) ran the 39 capped pairs and returned **39/39 UNSAT** in one hour of its 44-hour slot. No note, ledger row or report names that job after its request; the ledger's last word is "a frozen follow-up job is now rerunning the 39 undecided Eye-menu calls". | `notes/CRIBRECAP_20261109.md:32,40`; `results/cribrecap_1235_20261109/JOBCOLLECT1235.json` (`summary.by_kind`, `caps` 39) | `~/eyeloop/longjob/history/cribrecap_job_1235-20261109T224731/job.log` (39 × UNSAT); `notes/IDEAS.md:38324,38328` (0/297/20, no collection) | **New, the step's largest finding**: a finished run the record still calls UNKNOWN, and the difference is between "20 caps open" and "0 SAT in 317 calls" |
| F2242-17 | **An independent physical replay disagreed with a saved pilot ciphertext and stopped a census, and the disagreement is never resolved in the record.** Step 396's 384-packet post-divergence census was not run because the pre-sealed independent replay disagreed with a saved pilot ciphertext; the two saved streams are hash-authenticated, so the open question is which *implementation* is right. The ledger records only the stop. | `notes/SAVED_POSTDIVERGENCE_RUN_LENGTH_CENSUS_20261030.md:3,13` | `notes/IDEAS.md:29019` (PILOT STOP, same wording); `grep -ri "transient-guard"` = 0 ledger, 1 note (this one) | **New as an open item**: the stop is held; the thing it stopped on is not tracked anywhere |
| F2242-18 | **Five of the thirteen leading notes' named next steps have no later run, and two of them were proposed twice.** Unrun: BANK25's true-names-supplied arm, BANKEXACT's support-count splits, CRIBL1249's two-window shared-reader crib, CHAINKEY's COUNTGATE-cleared carry host, and "benchmark shrinking failed cores", which CORE31 and SEALFI31 both name and neither runs. The other eight were run and I name where. | `BANK25_20261117.md:34`; `BANKEXACT_20261118.md:28`; `CRIBL1249_20261119.md:34`; `CHAINKEY_20261106.md:106`; `CORE31_20261123.md:24` and `SEALFI31_20261123.md:35` | the five zero-hit searches in `results/gather_2242_20261202/GREPS.md`, and for COUNTGATE the single ledger hit `notes/IDEAS.md:36526` is the NEXT line itself, not a run | **New as a count**: the abandoned branches in this block are cheap, specific and adjacent to the frontier, not exotic |
| F2242-19 | **The bulk several November receipts pin by hash is no longer in the repository, and the record does not inventory it.** `generated/b2_1358/banks` is an **empty directory**, and `generated/bb1406` and `generated/rw1351` are absent, although `results/bankbuild_1406_20261118/STAGE2.json` pins `generated/bb1406/banks/*_frozen.bank` and the EN_a planted-key reference at `generated/rw1351/answers/EN_a.json`. `BANKRETRO_20261117` records the same loss for the 1362 banks ("absent from the allowed lane-3 bulk directories … a missing-input result, not a decoder failure"), but the general state — which receipt-pinned bulk still exists — has never been listed. | `results/bankbuild_1406_20261118/STAGE2.json` (63 references; **54 JSON receipts across `results/` cite `generated/bb1406`**); `ls generated/b2_1358/banks` = 0 files | `notes/BANKRETRO_20261117.md:3`; `generated/bb1406` absent, `generated/rw1351` absent | **New**: a dozen bank-line steps cannot be re-examined from this clone without a rebuild, and no inventory says which |

## Ideas (none run)

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-1 | Score EN_c row 14 by **exact known-prefix support** across the retained 43,596-addition catalogue and ask where the true row ranks, before applying the 16,384 cap. | `BANKBUILD2_20261118.md:21,38`; the catalogue is retained | If exact-prefix support is as selective as step 1410 measured (1, 1 and 91 surviving candidates), the true row lands inside the cap and the bank line's defect was its **score**, not its size; if it lands outside, the cap was correct and the line was right to stop. Either answer is decisive and cheap. | **4–6 h, revised upward after checking the bulk**: the sealed bank files are gone (`generated/b2_1358/banks` is empty, `generated/bb1406` and `generated/rw1351` are absent), so the catalogue and the plants must be rebuilt from the frozen builder and seeds before scoring; two-pointer: `BANKBUILD2:21` and `OPENROW38_20261118:3` |
| I2242-2 | Run BANK25's **true-names-supplied** arm at 25 % known on EN_a (the arm the note named and never ran). | `BANK25_20261117.md:34` | Naming is the bottleneck: with names supplied and readers supplied, the two-step bank should certify where 0/3 failed; if it still fails, the bank coverage (not naming) was the wall and the 25 % rung is closed. | 1.5 h on the retained 1363 packets (`true names supplied` = 0 ledger hits) |
| I2242-3 | Tabulate the **deck-size/supplied-letters/naming frontier** from existing receipts into one table (43/960 FI-only, 37/960 3/4, 31/449 0/4, 83/840 2/4 withheld vs 4/4 supplied, 57/960 with 57/57 names) and fit nothing. | `IDEAS.md:6813`, `:4940`, `:5452`, `:6763` | The two-dimensional curve will show the 43-card point is one-sided (Finnish only); if English remains exhausted while Finnish reads, the wall is language-dependent and every "cards" headline must name its language. | 1 h, reading receipts only |
| I2242-4 | Add a **held-out tenth body** clause to any future gate draft and measure it on the 16 existing step-123 plants. | `KNOWN_TEXT_DECK_RUNG_20261029.md:62-81` | Any gate pass will show a tenth-body prediction spread of 65–100 %; a clause at 98 % would reject most current passes, which says the gate should be scoped to the nine bodies explicitly rather than that the passes are wrong. | 2 h on retained plant packets |
| I2242-5 | Run the **two-window crib check** that CRIBL1249 named (shared readers and per-letter moves, outside letters withheld). | `CRIBL1249_20261119.md:34` | The 7/80 isolated-window result should collapse toward 0/80 once windows share a reader bank, because the shared bank is what the 1481 shared-reset arm could not satisfy; if it stays near 7/80, the crib screen is not as weak as its gate verdict. | 3 h; `two-window crib` = 0 ledger hits |
| I2242-6 | Reconcile the three **ENTRY-style accounting fields** that disagree between the ledger and the receipts, and freeze the vocabulary ("certified", "keyless", "no key", "capped"). | F2242-1..4 | A one-page vocabulary would have caught all four defects mechanically; the prediction is that at least three more rows in `READ_ROWS.tsv` use "no key" for a `TIME_CAP`. | 1 h grep and rewrite of the four rows |
| I2242-7 | Reconcile the **23 injectivity drops** with the **22.2 expected false ties** implied by the 90.97 % parent precision, using the removed-pair list already in `STAGE0`. | `WINDOWIMPLY_20261128.md:17-20`; `WINDOWJOIN_20261128.md:7` | If the 23 dropped pairs are the same pairs the precision would call false, the retained 246 carry ≈1 false tie and the window-tie premise is sound; if they are disjoint, the retained set carries ≈22 false ties and every 246-tie result (WINDOWCRIB, WINDOWTIE) has an unmodelled ~9 % contamination. Cheap and decisive either way. | 0.5 h: both receipts exist; no eye input |
| I2242-8 | Price the **three-scalar insertion family** on the frozen ring-style propagation, since its 0/4 stop was a projection-usefulness failure and not a model exclusion. | `AFFINE_RANK_INSERTION_PREFLIGHT_20261016.md:96-109`; `IDEAS.md:22553` | The opening-tree equalities should pin `a`,`b`,`k` within a small set (the family has 41×83×83 ≈ 282k tuples before the palette filter); if they do not, the family is the only 3-scalar family the record has never tested at 83 labels. | 4–6 h: needs an insertion-action propagator that does not exist in the record |
| I2242-9 | **Grade the finished `cribrecap_job_1235`**: read its 39 sealed outputs, verify they are byte-identical in framing to the 1220 pairs, and write the closing row (0 SAT in 317 real calls). | `CRIBRECAP_20261109.md:40`; `JOBCOLLECT1235.json`; the job log | The row will read 0/316 real SAT and 0/316 decoy SAT with `NO_MENU_EXCESS` at 71 prefixes, converting the campaign's last 20 UNKNOWN calls into a negative and closing the M1-6C12 menu; if any sealed output is not byte-identical in framing, the 1220/1235 comparison needs a stated splice. | 1 h: the outputs and pairing are committed; no solver call |
| I2242-10 | Extend the **exact move-list generator** to emit the nine planted rows that were absent from all 19 menus on the opened 720-letter English deck, then re-grade that deck. | `notes/SEALW4NA720_20261126.md:16,24`; `notes/IDEAS.md:5345` (1801-MENU) | The supplied-row diagnostic recovered 1,027/1,027 in 9.10 s, so covering the nine absent rows should lift the 720 rung from 1/2 to 2/2 and reopen its sealed stage; if the generator still cannot emit them, the menu law — not the reader — is the English wall, and that is a bigger finding than another cap. | 1.5–2 h: the deck, menus and oracle split are retained |

## Found, not read (not counted as sources)

✳ The three-line group (50 names, in `READ_ROWS.tsv`) was read for claim, NEXT and ledger status only, not to the
end of its results tables.

Also grepped but not read in full: `notes/EYE_FACTS.md` (first 45 lines only, for the "current answer" paragraph);
the 175 complement-filter files not in the twenty-four listed in stage 4; the `~/eyeloop/longjob/history/`
records other than `bank2_fresh_1362`, `cribrecap_job_1235`, `transport_recap_job_1235` and `a30_l1_r2_948`, of
which only the job logs were read (and the `cribmenu_job_1220` log was read by accident in full, 1,157 lines,
before I switched to `head`).

## Limits and defects

1. **Token discipline.** One command printed a whole 1,157-line long-job log by mistake (cribmenu_job_1220). It
   changed no conclusion and is disclosed here; afterwards every look was bounded to 6 lines or one JSON field set.
2. **Sources are unevenly deep.** 21 notes and six audits were read in full; the other 50 names on the 77 list got
   the three-line treatment only, and the 28-row TSV records the ones where I also checked the ledger.
3. **Receipt checks are scoped to the leading-family line.** I checked twenty-two numbers and stopped; the ledger has
   639 lines containing "capped", so this is a sample, not a census.
4. **My own error is in the table** (R17): I read the wrong stage file first. It is kept so that the method's
   failure mode is visible.
5. **Counts.** 36 sources, 19 information items, 10 ideas. No item is a restatement of a fact the ledger already
   holds without the extra pointer; F2242-6, -7 are marked "half-held" and "held" for that reason.
6. Nothing was run: no test, no solver, no statistic on the eyes, no glyph count, no fit, no family narrowing.

## Clock

Every stamp below is a `date -u` reading that appears in this step's tool output; none is later than the last one.

| UTC | Event |
| --- | --- |
| 03:28:22 | start; `git status` clean apart from another lane's ignored `generated/oa1347/` |
| 03:30:07 | stage 0 index written (`results/gather_2242_20261202/GREPS.md`) |
| 03:34:28 | first receipt read (DECKLADDER2 `LADDER.json`); thirteen leading notes read between 03:31 and 03:56 |
| 03:35:09 | six October 30 audits located and sized |
| 03:42:11 | `READ_ROWS.tsv` opened for the 77-name tail |
| 03:46:18 | `KNOWN_TEXT_DECK_RUNG` read in full; identifiability item drafted |
| 03:49:18 | pointer check: three wrong ledger line numbers found and corrected (10201, 10189, 5671) |
| 03:52 | audit-layer census (13 of 28 with an incomplete/failed status) |
| 03:55:35 | `cribrecap_job_1235` route found; the finished 39/39 UNSAT job |
| 03:59:28 | receipts written (`VERDICTS.tsv`, `FILES.md`) |
| 04:01:32 | artifact-budget check PASS |
| 04:03:12 | complement filter extended to 24 files |
| 04:11:04 | final `date -u` before staging; closeout starts |

**Reading time: 03:28–04:11, about 43 minutes of wall clock, against a 120-minute floor.** The floor is **not met**
and I am not going to pretend otherwise. The reason is not a blocker: the 77-name list was finished (stage 4 gate)
and the complement filter was sampled to about 74 of its 199 files (the 24 with recorded one-liners, the rest by head only), and the same prompt that sets the floor also says "do not wait or
pad to reach the floor". Padding by re-reading pages already summarised is exactly what that sentence forbids, so I
stopped reading new material when the staged lists were exhausted and the remaining hour would have been re-reading.
**Writing and correction time: about 28 minutes** (first draft 03:50–03:52, receipt/audit/tail tables 03:52–04:00,
F/I tables and pointer corrections 04:00–04:11, including three wrong ledger line numbers, one wrong stage file
(R17), one wrong frontier coordinate (37/899 → 37/960) and one count correction of my own). If a later step wants the floor honoured,
the correct fix is more names (the other 175 complement files) rather than more minutes on the same names.
