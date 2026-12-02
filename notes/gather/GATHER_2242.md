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
a handful of never-run follow-ups, not in the reports.** Final totals, including sessions 4–6: **82 numbered
source rows (S2242-1..82; several rows group two or three notes), 42 information items, 28 ideas, 67 receipt
checks, 102 minutes of reading and 108 of writing/correction.**
Two corrections to an earlier header, both mine. The header previously said "41 receipt checks" while the tables
already reached R63 at the end of session 4, so 41 was stale; it is 67 after session 6's R67 check. And it said
"133 sources", which was a tally of documents inside grouped rows rather than of rows; I did not rebuild that
tally, so the figure quoted above is the row count and no grouped-row total is claimed.

## Five-line summary

I read the thirteen bank, deck, reader and site notes, the six October 30 red-team audits, and then twenty-four more
notes, and checked thirty-one quoted run numbers against the sealed receipts of the runs that produced them. Almost
every number reproduces exactly, and each note's own disclosure of a capped, censored or never-started run is honest;
the recurring defect is downstream of the note, where a run that ran out of time is written down as a run that found
nothing — at the P34 gate (812 of 1,027 characters when the 882-second budget ran out), at the site-withheld gate (two
sheets), at the deck line's working rung (all four matched controls capped), at the 43-card nulls (two of three
shuffles capped), and at step 1021's whole-body arm (eight of eight negatives capped, read as "0/4").

Five next steps exist only inside their own notes and no later step carried them out — the tie kernel's h0
first-fork tile, the divergence note's key-free encoder-versus-deck discriminator, the 43-card rung's exact
prefix-enumeration repair for its capped shuffles, the fixed-hold family's coordinated move class, and (session 6)
the breadth note's variable-length codeword screen, which has a clean control receipt and has never seen a source —
and the
100-worker Luna campaign has exactly one line in the ledger, although its own JSON records two withdrawn claims and a
never-run arm with twenty-three enumerated classes.

The largest single gap is the readability instrument: six calibration attempts across both languages end in FAILS and
one refusal to adopt, and the Finnish grid that failed is degenerate rather than mis-tuned (all 54 eligible points of
1,134 give the same acceptance vector), so a later sentence "no readable text appeared" is either an exact text-match
or a judgement by an instrument the record never adopted, while the recent gates sidestep the question by grading their
nulls as keyless.

Two large runs finished without being read and are resolved here: the 1220 Eye opening menu's follow-up job put all 39
remaining calls at UNSAT (verified independently in this step: 39 completions, 0 SAT), and the literal-deck long job
`keydeckjob_2091` closed its line on a single control draw — plants 28 points above the threshold, two of ten controls
touching it — leaving the Eye comparison `UNOPENED` after 44,845 awake seconds.

The audit layer is larger and less integrated than anyone had counted: of 294 independent-verification notes, 93
declare a binding failure in their first eight lines, 47 of those prescribe no follow-up sentence, 32 are not named in
the ledger at all, and nine of the twenty-one `FAILED_CONTROL` notes failed on plumbing (a case-sensitive setting
string, a stand-in gate, wrong hand counts, a producer file opened before the freeze) rather than on the science.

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

**Reading time, session 1: 03:28–04:11, 43 minutes.** The floor is 120 minutes and session 1 did not meet it; the
reason was and remains that the 77-name list was finished and the next hour would have been re-reading. **Session 2
continued the reading from 04:14; the whole step's reading and writing totals are recorded in the continuation block at
the end of this note, and they too fall short of the floor — see the reason there.** Session-1 writing and correction:
about 28 minutes (first draft 03:50–03:52, receipt/audit/tail tables 03:52–04:00, F/I tables and pointer corrections
04:00–04:11, including three wrong ledger line numbers, one wrong stage file (R17), one wrong frontier coordinate
(37/899 → 37/960) and one count correction of my own).

---

# Continuation, session 2 (04:14–04:42 UTC): the current leading line, the audit-layer census, and four unrun branches

The first session checked the bank/deck notes and the six named October 30 audits. This session read **twenty-four further
notes** (fifteen to claim/NEXT/ledger depth, nine to headline), ran **nine more receipt checks — four of them on the
*current* leading line, which session 1 never reached** — and built a **census of the whole independent-audit layer**
(294 notes), which nobody had counted. It found three things session 1 could not: a "keyless" label on the
live P34 gate that the receipt resolves as *budget exhausted at 79 % coverage*, an entire 100-worker campaign with one
ledger line, and four named next steps that no later step ever ran.

## Session-2 receipt checks (R23–R26)

Three of these are on the line `RESEARCH_STATE.md` calls the parked reader (`co2012-v1`, `rf2095-v1`, `readgate_2098`,
`readsite_2102`, `p34gate_2109`). This is the line the record currently quotes as "passed sealed P32 (4/4) and P34 (3/4)".

| # | Quoted number | Receipt (step, run, limit) | What the receipt says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R23 | P34 "**3/4 plants met the 98 % rule (3 exact)**, 4/4 controls keyless at full search budget" (`P34GATE_20261130:3`) | step 2109, `results/p34gate_2109_20261130/STAGE1.json`, `cases.case-07`, per-case allowance **900 CPU s with an 18 s naming reserve** (`IDEAS.md:43063`) | case-07 (`EN1-1`) is `read false`, `exact false`, **`full_search_budget true`**, `coverage 812` of 1,027 (79.0 %), `cpu_s 882.011309`; every non-certified case in both 2109 and 2102 lands on **882.0 s to three decimals** — i.e. on the 882 s of search inside the 900 s allowance | **worded upward**: the note's own table calls case-07 "Keyless", and the ledger records "3/4 certified, 4/4 keyless" with no statement that the fourth plant exhausted its budget at 79 % coverage | **capped (out of time), not no-legal-key** — a fourth plant still 215 characters short when time ran out is UNKNOWN for the 98 % rule, not a fail |
| R24 | ReADSITE "**6/8 certified synthetic reads (6 exact)** and 2/2 keyless controls" (`READSITE_20261130:3`) | step 2102, `results/readsite_2102_20261130/STAGE2.json` (`reads 6`, `exact 6`, `controls 2`, `clean_controls 2`, `cpu_s 6264.100485`, `complete true`) | the two misses are `EN2-1` (coverage 810) and `EN2-2` (coverage 657), both at `cpu_s 882.0` | matches the note as a *count*, but the note's word "certified" hides that the two misses are censored, not failed | **6 complete, 2 censored at the same 882 s budget** |
| R25 | READGATE "**P32 PASS. 4/4 certified reads … 2 exact. 0/4 control witnesses**" (`READGATE_20261129:3`) | step 2098, `results/readgate_2098_20261129/STAGE2.json` (`reads 4`, `exact 2`, `controls_clear true`, `status PASS`, `cpu_s 3590.74`) | `FI1` and `FI2` read at full 1,027 coverage but were not exact; all four controls cleared | matches exactly | **complete; 4/4 with 2 exact** |
| R26 | "Unchanged fronts **0/4 everywhere**; adapted BLK gated 2/4, relation 3/4, LDS 1/4, ANNEAL 0/4; **other designs 0/4**" (`IDEAS.md:35179`, step 1021) | step 1021, `results/whole_message_1021_20261104/WHOLE_POWER1021.json` (`calls 12`, **`negative_calls 8`, `negative_caps 8`**, `passes 0`, `qualified false`); `EYE_RESULT1021.json` (`status EYE_INCOMPLETE`, `reason FROZEN_EYE_OR_TASK_MACHINE_LIMIT`, `parent_calls 638`, `remaining 3562`) | the whole-body arm's eight negatives **all capped** and none returned a key, so its 0/4 cannot be graded; its own Eye sweep stopped on a machine limit with 3,562 s unspent | **disagrees by omission**: the note says plainly "a negative cap is unresolved and cannot pass … unresolved controls, not null passes" (`WHOLE_MESSAGE_DESIGNS_20261104:20-22,185`), and the ledger row carries none of it | **never graded**: 0/4 with 8/8 capped negatives is a censored arm read downstream as a zero rate |

## The audit layer, counted (new)

Session 1 sampled 28 dated notes and found 13 with a self-declared incomplete status. The layer is much bigger. A
filename filter (`INDEPENDENT|REDTEAM|RECOUNT|AUDIT|CERTIFICATION|RECONSTRUCTION|REPLICATION`) selects **294 notes**;
reading the first eight lines of each gives `results/gather_2242_20261202/AUDITCENSUS.tsv`.

| Status token in the first 8 lines | Notes | Meaning |
| --- | ---: | --- |
| `FAILED_CONTROL` | 21 | the audit could not validate its own control |
| `INCOMPLETE` | 22 | stopped before the measurement |
| `PARTIAL` | 20 | some cells measured, some not |
| `DISCREPANCY` | 10 | audit and producer disagree |
| `PILOT_STOP` | 8 | binding stop at the pilot |
| `STOP` | 6 | stopped |
| `UNVERIFIED` / `UNPOWERED` / `DOES_NOT_REPLICATE` | 2 / 2 / 2 | declared unverified or unpowered |
| **subtotal declaring a binding failure** | **93 (31.6 %)** | lower bound: only the first eight lines were read |
| no failure token in those lines | 201 | positive, descriptive, or the token sits later in the text |

Of those 93: **47 contain neither "NEXT:" nor "untested" anywhere** — the audit declares a failure and prescribes no
follow-up at all — and **32 never appear by filename in `notes/IDEAS.md`**. The layer also has the vocabulary the ledger rows lack: `MAPW_REDTEAM_20261102` writes "Fresh MAPW shares, null/prose counts and sensitivity are **not measured**, rather than zero", and `KEY_SOURCE_GRID_INDEPENDENT_RECOUNT_20261030` writes "Stage 4 is **NOT_RUN**, not a zero-success experiment". The audits distinguish not-measured from zero; the one-line ledger rows do not.

The sharpest single instance is
`THREADED_ANCESTRY_20261102`, whose own line 149 says "The corrected null fails the required full-repeat-map invariant
… **This is a control failure, not a negative**", while the ledger's only trace (`IDEAS.md:13178`) is "Report: …
No cipher SIGNAL, recovery credit or weight change" — a failed control recorded as a null result.

## Session-2 sources

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-37 | `LUNA_BREADTH_CHECKPOINT.md` + `results/luna_breadth_campaign_v1.json` | 47,745 | 100/100 workers returned; the campaign's own JSON records **22 caveat statuses**, 2 withdrawals, 1 scope breach |
| S2242-38 | `HOMOPHONES.md` | 23,536 | A stationary homophone class holds **73 of 83** cards; excludes stationary 3- and 4-card-per-letter and ≤77 pools |
| S2242-39 | `HOLD_ASSIGNMENT_PAIR_BOUND.md` | 24,221 | Necessary support bound 23/24 (Eye bound stays **25**); its move audit says single-label moves cannot reach a decoder |
| S2242-40 | `WHOLE_MESSAGE_DESIGNS_20261104.md` + `results/whole_message_1021_20261104/` | 21,050 | Four designs; BLK4 2/4, relation 3/4; **REV/COL/RAIL leave 4+8+8 negative caps** |
| S2242-41 | `THRESHOLD_NEIGHBOURHOOD_CENSUS_20261030.md` | 67,474 | 64 groups / 256 observations; raising the max-offset floor 4→5 drops **every** hit to zero |
| S2242-42 | `TIE_KERNEL_SOURCE_20261031.md` | 27,123 | d-kernel CAP_BOTH; R63 forbids returns at f+1..f+3; **h0 first-fork tile arm unbuilt** (its line 47, 148) |
| S2242-43 | `DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md` | 27,721 | 234 configurations, 17,050,125 starts, no ratio-one source pair; NEXT = a key-free encoder-vs-deck test, unrun |
| S2242-44 | `THREADED_ANCESTRY_20261102.md` | 30,791 | `FAILED_CONTROL`: the corrected null breaks the full-repeat-map invariant — "a control failure, not a negative" |
| S2242-45 | `READGATE_20261129`, `READSITE_20261130`, `P34GATE_20261130` + their receipts | 3 notes | The current leading reader line: P32 4/4 (2 exact), site-withheld 6/8, P34 3/4 (one budget exhaustion) |

## Session-2 information items

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-20 | **On the live gates, "keyless" means "out of time", in three places.** (i) The fourth P34 plant is `full_search_budget true` at 882.011 s — the whole 882 s of search inside the 900 s/case allowance — stopped at 812/1,027 coverage, and the note's own table calls it "Keyless". (ii) The site-withheld gate repeats it on two of eight sheets (810 and 657 coverage, both 882.0 s). (iii) At the deck line's **working** rung — 75 of 83 supplied, four sheets read exactly — all four matched controls capped ("capped keyless", coverages 148–253 of 1,027), so the 4/4 read stands with no completed null. | `notes/P34GATE_20261130.md:3,13`; `notes/IDEAS.md:43063` ("900 CPU s per case, 18 s naming reserve"); `notes/DECKHOLES_20261129.md:3,20` | `results/p34gate_2109_20261130/STAGE1.json` `cases.case-07`; `results/readsite_2102_20261130/STAGE2.json` `case-06`,`case-09`; `notes/IDEAS.md:2249` ("All four 16-hole searches capped. At eight holes all four controls capped keyless") | **New**: the record's own split between "keyless" and "capped" is invisible in the note tables, every one of these is on the parked line, and "capped keyless" is a phrase the record uses for a state that is not keyless at all |
| F2242-21 | **A whole-body power arm is recorded as a zero rate when all eight of its negatives capped.** step 1021's `WHOLE_POWER` has `negative_caps 8 / negative_calls 8`, `passes 0`, `qualified false`; its Eye sweep ended `EYE_INCOMPLETE` on `FROZEN_EYE_OR_TASK_MACHINE_LIMIT` with 3,562 s unspent. The ledger row says "other designs 0/4". | `notes/IDEAS.md:35179` | `results/whole_message_1021_20261104/WHOLE_POWER1021.json`; `EYE_RESULT1021.json`; the note's own warning at `WHOLE_MESSAGE_DESIGNS_20261104.md:20-22,185` | **New**: an arm that never reached its gate, quoted downstream as a negative; the note is honest, the ledger is not |
| F2242-22 | **A 100-worker campaign has one ledger line.** The Luna breadth campaign ran 100 workers; its JSON records 22 workers whose status carries a caveat (11 review-pending, 2 explicit withdrawals — "false exclusion withdrawn" and "blind calibration withdrawn" — 1 `SYNTHETIC_COMPLETE_ACTUAL_NOT_RUN` whose actual was blocked by a **hash typo** with 23 full-domain classes already enumerated, 1 scope breach closed, 1 unresolved-root, 1 missing source path, 1 replaced calibration). The word "Luna" occurs **once** in `notes/IDEAS.md`, in a gather row citing the checkpoint for its periodic-key exclusion. | `results/luna_breadth_campaign_v1.json` (`workers[].status`) | `notes/IDEAS.md:43589` (the only "Luna" line); `notes/LUNA_BREADTH_CHECKPOINT.md:3-9` | **New**: campaign-scale provenance is not in the ledger at all, so the two withdrawals and the never-run arm are invisible to anyone reading only IDEAS (it is the largest campaign I found a per-worker ledger for, but I did not census every campaign, so the row claims only what the file shows) |
| F2242-23 | **An unbuilt branch the note calls its sharpest placement.** `TIE_KERNEL_SOURCE` (771) says a protected first-fork letter could itself be the unequal separator for an **h0** tile, that the sealed menu starts at h1, that the census therefore "does not test that sharpest delayed-reader placement", and lists it as next step 2 ("cheap"). `h0 whole-window TILE` and `unequal separator` have **zero** hits in the ledger; the ledger row records only `CAP_BOTH` and `KERNEL_WEAK`. | `notes/TIE_KERNEL_SOURCE_20261031.md:47,148` | `notes/IDEAS.md:32736` | **New, unbuilt branch**: the ledger's row for the step is a single "report-only, zero verdict weight" line with no next step, `h0 whole-window TILE` and `unequal separator` have zero hits anywhere else, no later note runs it, and the note itself calls it cheap |
| F2242-24 | **The 93 self-declared-failed audits, of which 47 prescribe nothing — and 9 of the 21 `FAILED_CONTROL` notes failed on harness plumbing, not on science.** Census over 294 audit-family notes: 93 declare a binding failure in their first eight lines; 47 contain no follow-up sentence; 32 are not named in the ledger. Of the 21 `FAILED_CONTROL` notes, **at least 10 name an administrative cause in their own opening**: a case-sensitivity mismatch in a setting string (`EYE_POSTFORK`, 497), a stand-in gate (`DICE24`, 633), wrong hand-computed counts (`COMPLETION_BOUND`, 610), the producer file opened before freezing (`DIHEDRAL`, 538; `KEY_SOURCE_GRID`), a finalizer control (`CIPHERTEXT_ONLY_N7`, 290), an adapter (`CONVEYOR`, 543; `SLIP_DOSE`), a harness (`R63_ENGLISH`), a file-count disagreement in an empty-directory
reconstruction (`K0_N5`, 6 + 13 checked, 17 reported), and one stage-1 stop rule that cost five downstream measurements
at once (`PASSAGE_DISCOVERY`: "no 384-group agreement, joint-pass count, passage-agreement verdict, definition verdict or
±1 Eye result was measured") — and one where the audit's own certificate consumer rejected its census because
"JSON arrays become lists while the regenerated Python structures contain tuples" (`MINIMUM_FAITHFUL_REGISTER_ESCAPE`). One concrete instance is `THREADED_ANCESTRY` (control failure recorded as "no cipher SIGNAL"). | `results/gather_2242_20261202/AUDITCENSUS.tsv` | `notes/THREADED_ANCESTRY_20261102.md:149` vs `notes/IDEAS.md:13178`; `notes/EYE_POSTFORK_OCCUPANCY_INDEPENDENT_RECOUNT_20261030.md:3` (uppercase `FULL` vs `full`) | **New as a count and as a cause**: the verification layer is 32/93 unintegrated and 47/93 unqueued, and half its control failures are plumbing or procedure that a few hours would fix |
| F2242-25 | **The discriminator the record's own theory says is needed was proposed in October and never run.** `DIVERGENCE_PROFILES`' best next task is "a key-free equality-pattern test separating a specified short-memory encoder from shared-shuffle decks, using the authenticated shifted isomorph windows and public synthetic controls". `key-free equality`, `short-memory encoder` and `shifted isomorph windows` have **zero** ledger hits; the nearest later work, `LATE_RETURN_BOUND` (2026-10-29), is a deck-walk capability bound that **failed**, and 2237/2240 independently establish that only equality counts can separate mechanisms. | `notes/DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md:435-437` | `notes/LATE_RETURN_BOUND_20261029.md:3` (`CAPABILITY FAIL`); `notes/IDEAS.md:21916` (only equality structure separates) | **New, unbuilt branch**: the ledger's section for the step carries the note's completed results but not this next test, which exists only inside the note; zero-hit phrases plus no later execution, at the level of the central model question |

## Session-2 ideas (none run)

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-11 | Re-run the three censored reader sheets (`P34` `EN1-1` at 812/1,027; site-withheld `EN2-1` 810 and `EN2-2` 657) at **two to four times** the 882 s search budget, nothing else changed. | F2242-20 | Coverage grew monotonically with time in the certified sheets (120–700 s), so a 2–4× budget should either certify one or show a plateau; a plateau below 98 % is the first *un*ambiguous English wall on this line, and its coverage value is a target for the move generator. | 4–6 h: sheets and reader retained |
| I2242-12 | Build the **h0 whole-window TILE source** that `TIE_KERNEL_SOURCE` lists as next step 2, keeping protected first-fork letters as the unequal separator. | F2242-23 | R63's zero tied d1 returns at f+1..f+3 are explained by a protected first-fork letter rather than by a pooled r(d); an h0 arm should reproduce those three zeros on a fresh cohort, whereas the h1 menu cannot. | 3–4 h, "cheap" by the note's own estimate |
| I2242-13 | Grade step 1021's whole-body arm by enumerating its eight null controls exactly (or re-running at a longer cap), so `qualified false` becomes either EMPTY or a real key. | F2242-21 | If the eight negatives certify EMPTY, the whole-body design's 0/4 becomes gradeable and the ledger's "other designs 0/4" becomes a real result; if even one returns a key, that null is more informative than the plant arm. | 3 h |
| I2242-14 | Build the **fixed-hold family's missing move class**: the move audit shows single-label reassignment cannot move any valid partition and "coordinated proposals and full-text recovery controls are still required". | `HOLD_ASSIGNMENT_PAIR_BOUND` tail; zero-hit `single-label`, `coordinated proposals` | The 23/24 necessary bound is already at the frontier; a coordinated batch split/merge move should either certify a 25-support witness on synthetic plants or prove the 25 bound tight, which no current route can do. | 6–8 h: needs a new move generator |
| I2242-15 | Build the **key-free equality-pattern discriminator** (short-memory encoder vs shared-shuffle deck) proposed at `DIVERGENCE_PROFILES`, on the shifted isomorph windows with synthetic controls. | F2242-25 | If equality-pattern statistics separate a 1–2-move short-memory encoder from a shared-shuffle deck on synthetic packets, the Eye's own pattern places it on one side; if they do not separate even synthetic families, the encoder/deck question is unanswerable from published glyphs and the deck line should stop claiming otherwise. | 6–10 h; the single sharpest unrun test found |

## The readability instrument (session-2 second pass)

This is the sharpest thing the continuation found, and it is not in either of the step's named lists: **the record's
only instrument for "readable text" was never adopted, and its calibration grid is degenerate rather than mis-tuned.**
It matters because the owner gate's null clause is phrased as "matched null controls produce no readable text", which
needs such an instrument, while the recent gates actually use a structural substitute ("keyless controls").

| Step | Note | Its own verdict | Receipt |
| ---: | --- | --- | --- |
| 902 | `SMALL_KEY_GATE_20261102` | `READABILITY_FAILS`: REAL rejection 3/512, NONE 512/512, required ≤5 and ≤1 | `results/small_key_gate_20261102/HELDOUT.json` |
| 904B | `small_key_gate2_20261102` | 0/384 natural and 0/384 NONE — but "semantic readability not established" | `results/small_key_gate2_20261102/READABILITY.md` |
| 917 / 918 | ledger rows `:33889`, `:33895` | `READABILITY_FAILS` / `A30_RULE_FAILS` (natural 17/512 rejected, salad 1/512 accepted) | — |
| 925 | `FINNISH_GATE_A30_20261102` (v3.2) | `READABILITY_FAILS`; **0 of 32 eligible points**; all H stages `NOT RUN` | `results/finnish_gate_a30_20261102/CALIBRATION.json` |
| v4 | `FINNISH_READABILITY_V4_20261102` | `READABILITY_FAILS`; zero passing grid points; held-out scoring prohibited by the stop rule | `results/finnish_readability_v4_20261102/CALIBRATION.json` |
| 1042 | `SALAD_JUDGE_20261105` | **`LOW_POWER` for English, `FI_UNRESOLVED` for Finnish, "no judge is adopted"** | `results/salad_judge_1042_20261105/CLOSE1042.json` (`adoption False`, `status LOW_POWER_EN_FI_UNRESOLVED`) |

| R | Quoted number | Receipt | What it says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R27 | SALAD_JUDGE "LOW_POWER for English; FI_UNRESOLVED for Finnish. **No judge is adopted**" (`SALAD_JUDGE_20261105:3`) | step 1042, `results/salad_judge_1042_20261105/CLOSE1042.json` | `adoption False`, `status LOW_POWER_EN_FI_UNRESOLVED`, `all_required_legal_stages_complete True`, `stage3_stop "Mandatory failed-pilot stop rule, not a missing implementation or external data blocker"`, `heldout_scores 0` | matches; the ledger row (`IDEAS.md:35348`) carries `UNCLEAR / FI_UNRESOLVED / LOW_POWER … Heldout not run` but **not `adoption False`** | **complete, negative calibration; no instrument adopted** |
| R28 | FINNISH_READABILITY_V4 "the frozen calibration pilot has zero passing grid points" (`FINNISH_READABILITY_V4_20261102:3`) | `results/finnish_readability_v4_20261102/CALIBRATION.json`; `DIAGNOSTICS.json` | `grid_points 1134`, `lobo_eligible 54`, **`reachable 0`**, `selected None`, `label READABILITY_FAILS`; and **`all_eligible_acceptance_vectors_identical True`** — every eligible grid point yields the same acceptance vector | matches on "zero"; the **degeneracy is not stated anywhere in the ledger** (`acceptance vector` = 0 hits) | **complete, and stronger than quoted: the grid cannot discriminate at all, so no threshold change can pass** |

Consequence, stated plainly because no row states it: after 2026-11-05 the record has **no adopted readability judge**,
so a later sentence of the form "no readable text appeared" is either (a) an exact text-match statement, or (b) a
judgement by an unadopted instrument. The recent sealed gates avoid the problem by grading nulls as **keyless**
(P34's `controls_keyless 4`, P32's `controls_clear`) rather than as unreadable, which is a structural criterion and
does not exercise the gate's readability clause at all.

## Additional sources (session-2 second pass)

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-46 | `FINNISH_GATE_A30_20261102.md` | — | v3.2 Finnish gate: `READABILITY_FAILS`, 0/32 eligible, every H stage `NOT RUN`, no gate package or request draft built |
| S2242-47 | `FINNISH_READABILITY_V4_20261102.md` + receipt | — | v4: 1,134 grid points, 54 eligible, **0 reachable**, and all eligible acceptance vectors identical |
| S2242-48 | `SALAD_JUDGE_20261105.md` + `CLOSE1042.json` | — | Newest judge: `LOW_POWER` English, `FI_UNRESOLVED` Finnish, `adoption False`; NEXT = standardize normalization then a same-book salad benchmark |
| S2242-49 | `SLIP_TWIN_TEXT_20261031.md` | 30,998 | Twin-arm study ends `PARTIAL` / `LATE_ONLY`; ledger holds only "Report: … No cipher SIGNAL" |

## Additional information items

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-26 | **No readability judge is adopted anywhere in the record.** Seven calibration attempts across both languages: 902, 917, 925 and v4 end `READABILITY_FAILS`, 918 `A30_RULE_FAILS`, 904B passes its margins but records "semantic readability not established", and 1042 refuses adoption. The consequence is unstated: after 2026-11-05 a sentence "no readable text appeared" is either an exact text-match or a judgement by an unadopted instrument, and the recent gates sidestep it by grading nulls as *keyless*. | `notes/SALAD_JUDGE_20261105.md:3`; `notes/IDEAS.md:35348` | `results/salad_judge_1042_20261105/CLOSE1042.json` (`adoption False`); `notes/IDEAS.md:33698, :33889, :33895` (the four earlier FAILS) | **New**: the individual verdicts are held, the aggregate — *no instrument adopted, and the gate's readability clause never exercised* — is not |
| F2242-27 | **The Finnish readability grid is degenerate, not mis-tuned.** `all_eligible_acceptance_vectors_identical True` over 54 eligible points of 1,134 with `reachable 0`: every eligible point yields the same acceptance vector, so the failure is a feature-identifiability failure and no re-tuning of q/margin can pass. The repair line the record carries (`SALAD_JUDGE`'s NEXT: standardize normalization, then a same-book salad benchmark) is therefore aimed one level too low, and it has never been run: "same-book salad" appears only in that note and in the ledger line quoting its NEXT. | `results/finnish_readability_v4_20261102/DIAGNOSTICS.json` (`all_eligible_acceptance_vectors_identical True`); `CALIBRATION.json` | `notes/FINNISH_READABILITY_V4_20261102.md:3`; `notes/SALAD_JUDGE_20261105.md` NEXT line; `notes/IDEAS.md:35356` (the NEXT, quoted verbatim and never executed) | **New, dropped branch**: zero later tests, and the receipt facts it contradicts are not in the ledger |

## Additional idea

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-16 | Diagnose **why** the Finnish readability grid is degenerate: enumerate which feature columns vary across the 54 eligible points on the frozen `new_feature_rows` hash, and require every retained feature to take at least two values across eligible points before any new grid. | F2242-27 | If one or two columns dominate the acceptance vector, they are constant across the grid and the feature family — not the thresholds — is wrong; the same-book salad benchmark the record proposes would then still fail, and the fix must add a column that separates the ten books, which is a design change, not a normalization change. | 2–3 h, reading `CALIBRATION.json` and the frozen feature hashes only |

## The 43-card rung's nulls, and a repair that was written down and never run

Session 1 put the frontier in one table (`F2242-10`). This pass checked the rung's own nulls, because a certified read
is only as good as its matched shuffle.

| R | Quoted number | Receipt | What it says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R29 | "English 0 … 938/960 … 1,800, capped → Capped, unresolved" and NEXT "Use exact prefix-key enumeration and suffix replay to **resolve the four capped sealed shuffles**" (`MULTISTART43_20261123:35,46`) | step 1705, `results/multistart43_1705_20261123/STAGE3.json` (`reads 3`, `status PASS`) | three reads replay (`EN-76681`, `FI-1665`, `LJ-EN`); of the three shuffles, **`EN-76681-shuffle` TIME_CAP**, **`LJ-EN-shuffle` TIME_CAP**, `FI-1665-shuffle` **UNSAT** (a real keyless) | the note is honest ("capped, unresolved"); the ledger row for the later panel reads "**PASS. 4/4 exact. Zero keys and zero proofs of keylessness across four capped controls**" (`IDEAS.md:6567`) | **2 of 3 nulls censored at the cap, 1 genuinely keyless — so the 43-card read is certified against one null, not three** |

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-28 | **The 43-card rung's matched-null repair was named and never run.** Two of its three sealed shuffles ended `TIME_CAP`; the note's NEXT prescribes "exact prefix-key enumeration and suffix replay" to resolve the four capped shuffles. That phrase has **zero** ledger hits, no later note executes it, and the ledger's summary of the panel is "PASS … zero proofs of keylessness across four capped controls" — a sentence that says a PASS was recorded while no null proved keylessness. | `notes/MULTISTART43_20261123.md:35,46` | `results/multistart43_1705_20261123/STAGE3.json` (`TIME_CAP` ×2, `UNSAT` ×1); `notes/IDEAS.md:6567` | **New, unbuilt branch on the leading line**: the NEXT exists only inside the note, its two distinctive phrases have zero hits, no later test runs it, and the repair is the cheapest possible (exact enumeration on a retained 960-letter panel) |

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-17 | Run the 43-card rung's own NEXT: exact prefix-key enumeration plus suffix replay on the four capped sealed shuffles, instead of a time-capped search. | F2242-28 | Exact enumeration cannot time out on a 960-letter panel with 57–43 supplied names, so all four shuffles resolve to UNSAT or to a key; the FI shuffle's UNSAT predicts the other three will also be UNSAT, which would turn "zero proofs of keylessness" into three or four proofs and let the 43-card read stand on nulls rather than on one. | 2–3 h, retained panel and reader |

## The long-job line: `keydeckjob_2091`

The task names `~/eyeloop/longjob/` for `keydeckjob_2091`. Its own receipt is reachable here and it says more than any
note does.

| R | Quoted number | Receipt | What it says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R30 | "2091 / collection … **NOTHING for the frozen power gate.** 59/60 plants passed, but Finnish size 8 flagged **2/10 controls versus the 1/10 allowance**. No Eye scoring or readable text." (`IDEAS.md:43128`) | `results/keydeckjob_2091_collect/RESULT.json` (a copy of the job's `generated/RESULT.json` under `~/eyeloop/longjob/`) | `status POWER_FAIL`, `power.status FAIL`, **`literal_line CLOSED`**, **`eye_disposition UNOPENED`**, `eye_input None`, `reader_runs 0`, `cpu_seconds 79,389.99`, `spent_awake_seconds 44,845.04`; cell `8-fi`: plants `[172,165,173,173,169,175,172,171,166,166]` all above the threshold **138**, controls `[133,135,139,137,136,139,138,138,134,133]`, `controls_above 2` | matches, and the row is the only place the near-miss is recorded | **complete run, gate failed on one cell; the Eye comparison never opened** (`UNOPENED`, not "unreadable") |

The number nobody wrote down is the *margin*. In the failing cell the ten plants sit **28 points above** the threshold
(minimum 165 against 138) while two of ten random-reset controls touch 139. So the literal-reset line was closed by
**one excess control draw in a ten-draw sample in one of six cells**, not by weak plants — and with 10 draws, 2/10 is
not distinguishable from the 1/10 allowance. No note proposes the re-draw; `RESULT.json` records the closure, the
ledger records the closure, and the reason it is a coin flip is recorded nowhere.

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-29 | **The literal-reset line was closed on a single control draw.** The long job spent 44,845 awake seconds and 79,390 CPU seconds, its plants cleared the bar by 28 points in every cell, and the gate failed because 2 of 10 controls in `8-fi` reached 139 against a 138 threshold and a 1/10 allowance. Everything downstream is therefore `UNOPENED`: no Eye glyph, no reader, no relabelling null. | `notes/IDEAS.md:43128` | `results/keydeckjob_2091_collect/RESULT.json` (`status POWER_FAIL`, `literal_line CLOSED`, `eye_disposition UNOPENED`, cell `8-fi`) | **New**: the failure is recorded; its *size* (one draw, ten-draw sample, 28-point plant margin) is not, and no branch re-opens it |

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-18 | Re-draw the `8-fi` control cell only: 60 fresh random-reset controls against the frozen 138 threshold, same sheets and settings. | F2242-29 | At the observed rate (2/10) 60 draws should flag about 12 against an allowance of 1; if it flags 1–2 the gate was a sampling artefact, the literal-reset power gate passes, and the 31-hour Eye comparison it was built for can be requested; either outcome is decisive and costs one cell, not six. | 4–5 h at the job's measured 564 s per draw |

| I2242-19 | Repair the **plumbing** that killed eight independent audits and re-run them: the `FULL`/`full` setting-string case (497), the stand-in gate (633), the hand counts (610), the producer file opened before freeze (538, `KEY_SOURCE_GRID`), the finalizer control (290), the two adapters (543, `SLIP_DOSE`) and the `R63_ENGLISH` harness. | F2242-24 | Every one of these is a string, a stub or a file-open order, so the re-runs should complete in the time the originals were allowed (60–600 s per case) rather than stopping at the pilot; if a repair still fails, the failure is scientific and worth having. | 1–2 h per audit, 8–16 h total, no new experiment |


## The range line's "sound" solver

The shared parked-state summary calls the range solver `tt2127-v1` **sound**. Its own receipt says something else.

| R | Quoted number | Receipt | What it says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R31 | "Development 14/20 wrongs refuted, 2/2 truths survive. Fresh 20/32 wrongs refuted, median 75.0%, 4/4 truths survive, 3/4 controls refuted" (`IDEAS.md:43305`) and "tt2127-v1 **sound**" (`~/eyeloop/RESEARCH_STATE.md`, Parked solver state) | step 2127, `results/cribtriage_2127_20261130/MAIN.json` | **`status FAIL`**, `cases_complete 40/40`, `wrong_refuted 20/32` (0.625), `median_refuted_fraction 0.75` against an **80 % bar**, `truth_survives 4/4`, **`controls_refuted 3/4`** (one matched shuffle was *not* refuted), `wrong_mean_cpu_s 125.68` | **disagrees**: the note says "the ladder fell short on both fresh-run bars" and the receipt says `FAIL`; the ledger lists the counts with no verdict, and the parked state upgrades it to "sound" | **complete run that failed its own bar; one of four matched controls survived, so specificity is unproven — "sound" describes the truth arm only** |

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-30 | **A solver called "sound" in the working summary failed its own bar and left one matched control unrefuted.** Step 2127 refuted 20 of 32 wrong openings and a 75 % median against an 80 % bar (`status FAIL`); all four true openings survived, but so did one of four matched shuffles. The note states the shortfall; the ledger row carries the counts without it; the parked state reduces the whole thing to "sound", which is true only of the truth arm. | `notes/CRIBTRIAGE_20261130.md:3`; `notes/IDEAS.md:43305` | `results/cribtriage_2127_20261130/MAIN.json` (`status FAIL`, `controls_refuted 3/4`, `median_refuted_fraction 0.75`) | **New**: the numbers are held, the verdict is not, and this is the one place where the working summary is *stronger* than both the note and the receipt |

## Checked and held (not counted as items)

| Note | Check | Verdict |
| --- | --- | --- |
| `THRESHOLD_NEIGHBOURHOOD_CENSUS_20261030` | Is the 4→5 floor collapse in the ledger? | **Held**, `IDEAS.md:15891-15893` gives 63→0, 49→0, joints 32→0, 13→0 and "zero UNKNOWN" |
| `ARC_PARITY_20261101` | Are the three pooled labels (`NOT_BUILT`, `SPAN_PART`, `REBUILD_HOLDS`) recorded? | **Held**, `IDEAS.md:14399-14401`, including the unbuilt K0 arm |
| `LAG4_AND_ISOMORPH_PRECISION_20261024` | Is the *underpowered* caveat recorded? | **Held**, `IDEAS.md:21916` says "Insufficient power to exclude the weak plant" and gives 5/40 |
| `MAP_FREE_SOURCE_AUDIT_20261101` | Is a failed control quoted as a measurement? | **No defect**, `IDEAS.md:32834` carries `CONTROL_ORDER_MISSED` and the 160/316, 140/158, 0/0 numbers together |
| `CRIBCHAIN_20261130` (2123) | Does the parked state's "7/10 opened" conflict with this note's "3/6"? | **No**: 7/10 is step 2130's own row (`IDEAS.md:1850`); 3/6 is the earlier 2123 stage |
| `HOMOPHONES` | Is the 73-of-83 class in the ledger? | **Inconclusive**: exact phrases have 0 hits, but the note is cited twice for its bounds (`IDEAS.md:26986, :27403`); not claimed as a defect |
| `CLASS_XGAK_EVALUATION_20261023` | Is the 600 s timeout called a failure? | **No**: the note writes `UNKNOWN(timeout)` in its own cell |
| `RANGECHECK_20261130` (2124) | Is the "median gap 0.00, all 92 decisions agreed" null in the ledger? | **Held**, `IDEAS.md:43252`, including "filtered these openings without distinguishing their suffixes" |
| `SCRAMBLERESTART_20261129` (2099) | Is the missed read bar the only reason the line stopped? | **Two reasons.** The note gives the 2/6 bar; `results/scramblerestart_2099_20261129/CLOSEOUT.json` adds `comparison SKIPPED` — "fewer than 45 awake minutes remain after completed controls" — so the Eye comparison was never run for budget, not for failure |
| `RESYNC_MASK_20261104` (997) | Is the 20-call Eye campaign with 18 credited searches in the ledger? | **Held, but only inside a fold**: the distinctive numbers have zero hits, yet `IDEAS.md:34858` carries the folded pending row ("we screened 80 small ciphers; 18 passed the strict owner gate and gave empty Eye searches"). **My method, not the record, was at fault** — see the limit below |
| `STRUCTURED_TOKEN_ATTRIBUTION_CORRECTED_PHYSICS_AUDIT_20261030` (442) | Is the 29-of-30 producer discrepancy recorded? | **Held**, `IDEAS.md:29640` ("29/30 run2 group/bin fields differ; all other compared fields match") |
| `FAMDIV_20261106` (1148) | Is "25 of 27 barely touched, 12 UNKNOWN" recorded? | **Held as a count**, `IDEAS.md:36612`; the twelve unknown rows live only in the note, which the row cites |
| `DECKHOLES_20261129` (2050) | Are the 16-hole caps recorded? | **Held**, `IDEAS.md:2249` ("All four 16-hole searches capped. At eight holes all four controls capped keyless") |
| `S2CHOST_20261109` (1223) | Is the replay UNSAT and the scope breach recorded? | **Held** for the UNSAT replay ("earning no fresh owner-gate credit"); the note discloses a Stage-0 version-allowlist breach in its own scope note |

## Session-2 counts, limits and clock

| UTC | Event | Source of the stamp |
| --- | --- | --- |
| 03:28:22 | session 1 start | `date -u` in session 1 |
| 04:11:04 | session 1 final read before staging | `date -u` in session 1 |
| 04:13:46 | session 1 commit | `FILES.md` header |
| 04:14:14 | session 2 start; `git status` clean apart from another lane's ignored `generated/oa1347/` | `date -u` |
| 04:20:54 | session-1 receipts re-read (5 files, 121 lines); stage-0 index confirmed | `date -u` |
| 04:25:37 | first draft of the continuation block written | `date -u` |
| 04:28:15 | readability block added | `date -u` |
| 04:29:47 | 43-card null block added | `date -u` |
| 04:31:51 | `keydeckjob_2091` block added | `date -u` |
| 04:34:46 | wording corrections (F2242-23, -25, -28) after the step-997 fold check | `date -u` |
| 04:35:33 | method caveat added to the limits | `date -u` |
| 04:36:34 | census recount (`93 / 47 / 32`), Luna recount (`22 / 11 / 2`), ledger line 43063 re-read, receipts written | `date -u` |
| 04:37 | wording corrections to F2242-22 and the clock table | `date -u` |
| 04:39:04 | independent self-check of the session-1 headline: `cribrecap_job_1235` log has 39 `completed` events, **0 `"status": "SAT"`, 39 `"status": "UNSAT"`**, `state finished`, `rc 0` | `date -u` |

Every stamp is a `date -u` reading from this step's own tool output; none is in the future and none is later than the
next one.


**Reading: 43 min (session 1) + 28 min (session 2) = 71 minutes of wall clock.** The floor is 120 and the
continuation asked for reading to 110: **this is 39 minutes short of the continuation's mark and 49 short of the floor**, and
that is a real shortfall, not a rounding. What explains it: session 1 already finished both named read lists, and every
one of the 30 notes this session opened beyond the first nine resolved to "held in the ledger" — the last six
(`GAP_MISS`, `MAPW`, `SLIP_DOSE`, `KEY_SOURCE_GRID`, `K0_N5`, `MINIMUM_FAITHFUL_REGISTER_ESCAPE`) added one sentence
each to a finding I already had and no new item. Continuing to 110 minutes would have produced held lines, not
findings, and the base instruction forbids padding with material already summarised. Session 1 finished the 77-name list and the six audits.
This session read 24 more notes (nine at claim/NEXT/ledger depth in the first pass, fifteen in the verification pass),
ran eight more receipt checks and rebuilt the audit census — and then hit a wall that is a property of the material,
not of my effort: of the 584 remaining complement-filter files, the ones I sampled all resolved to "held in the ledger"
(`THRESHOLD_NEIGHBOURHOOD`, `ARC_PARITY`, `LAG4`, `RANGECHECK`, `FAMDIV`, `DECKHOLES`, `KTIER`, `RESYNC_MASK`,
`MAP_FREE`, `S2CHOST`), and the rest are one-line daily entries whose content the census already covers. Writing up
eleven findings I had is worth more than a twentieth "held" line, and the base instruction forbids padding.
**Writing and correction: 28 min (session 1) + about 30 min (session 2), including three wording corrections
(F2242-23, -25, -28) forced by my own step-997 false positive and one fabricated-looking clock row I replaced with the
real `date -u` reading.**

**Updated totals: 36 sources (session 1) + 13 (session 2) = 49, written as 44 table rows because the six October 30
audits share one row (S2242-15..20); 19 + 11 = 30 information items; 10 + 9 = 19 ideas.** Five items are past the
"about 25" guide and each is separately new for the reason in its Status cell: **F2242-26** (no readability judge is
adopted anywhere — an instrument fact, not a run fact), **F2242-27** (the Finnish grid is degenerate, which contradicts
the repair its own note proposes), **F2242-28** (a null repair on the 43-card rung written down and never run),
**F2242-29** (the long-job line, whose closure rests on one control draw), **F2242-30** (the range solver called "sound"
whose receipt says FAIL). No item is a restatement of a fact the ledger already holds without an extra pointer, and the
twelve "checked and held" rows are listed as negative results instead of items. Nothing was run: no test, no solver, no
glyph count, no statistic on the eyes.

---

# Continuation, session 3 (04:43–05:18 UTC): the notes nobody had read, and the newest gate's own numbers

Sessions 1–2 finished the 77-name list and the six audits but left the *newest* layer alone. This session read
**27 further notes** — the 24 remaining run notes on the 77 list that had only the three-line treatment, plus
`CRIBCHAIN_20261130`, `MOVEPROPOSE_20261130` and `LONG31GRADE_20261121` — and then, because the 2239 list was
exhausted, read **eight of the twenty-one notes dated 2026-11-30 that no gather step has ever mentioned**
(`P37RUN`, `TWOTIERGATE`, `TWOMOVERCRIB`, `TWOMOVERDIAG`, `BRANCHCRIB`, `SECONDFIRE`, `READORDER`,
`READORDER2`, `READORDER3`, `SHAREDMOVE`, `SHAREDRETURN`, `SHAREDPOST`, `FRAMETEST`, `EYEBANK`; ten in fact).
It ran **five further receipt checks and two ledger crosswalks**, and it found one case where an earlier session
of this very step was wrong.

## The correction: step 2242's own "unrun branch" was run two days later

Session 1 listed `CRIBL1249`'s next step — "an exact two-window crib check that shares the readers and per-letter
moves while withholding all outside letters" — as **never run**, on a zero-hit search for `two-window crib`, and
I2242-5 predicted the 7/80 would "collapse toward 0/80 once windows share a reader bank". It was run on the same
day, at step 1481, and its own receipt answers the question:

| Arm | Wrong refuted | Shuffle refuted | True cribs | Timeouts / 168 |
| --- | ---: | ---: | --- | ---: |
| T2, two hosts (shared reset, all outside letters withheld) | 7/80 | 3/80 | **8/8 timed out** | 158 |
| T9, nine messages | 7/80 | 3/80 | **8/8 timed out** | 158 |

So the answer is *no*: sharing the reader bank changed nothing (7/80 either way). The ledger holds the run at
`notes/IDEAS.md:41036-41038`, and the note's own sentence is exact. Two consequences: **F2242-18's five unrun
named next steps are four**, and **I2242-5's prediction is already refuted** — do not run it. The methodological
lesson is the one F2242-13 recorded, now with teeth: a phrase-only ledger search produced a false "dropped branch"
from me, after I had written the warning myself. `grep -c "two-window"` is 0 because the note that ran it uses
the words "one injective reset … all messages share 27 injective readers".

## The naming-free Eye line: 17 cells, none capped, and a depth ceiling of 4–11 glyphs

This is the strongest new item. The record's working summary says arbitrary naming "remains unresolved" and the
ledger's step-951 rows say `4/4 truth retained but all capped … no Eye authorization`. The receipt says otherwise
in three directions at once.

| What | Where | Says |
| --- | --- | --- |
| The note's front matter | `notes/NAMING_NONAFFINE_20261103.md:22` | "no arbitrary-bijection Eye run is authorized and there is no NAMING_FREE_EMPTY/LEGAL claim about the eyes" |
| The note's results table | `notes/NAMING_NONAFFINE_20261103.md:40,66-78` | 17 cells `GATE_PASSES`, `EYE_EMPTY`, with a depth table; "Depths are … lower bounds on full-domain individual-body maxima" |
| The receipt | `results/naming_nonaffine_20261103/EYE_RESULTS.json` | 17 results, every one `label EYE_EMPTY`, `legal_keys 0`, **`capped false` on all 85 output files**, ≤ 2.77 s each, body depths 4–6 (KM, CT) and 5–11 (G5) |
| The ledger | `notes/IDEAS.md:34189` | "4/4 truth retained but **all capped**; 0/4 nulls rejected; **no Eye authorization**" |
| The ledger's only other naming-free line | `notes/IDEAS.md:36332` (step 1130) | "Eye and four Eye-parent nulls **CAPPED**" — a different step, a different state |

**None of the 17 is capped**, so "all capped" is the wrong word for them; and 17 authorized searches happened, so
"no Eye authorization" is stale front matter the note never marks superseded. The cell's own frozen release makes
the collision explicit: `results/naming_nonaffine_20261103/EYE_RUN951.md:10-12` says "**Capped searches are
INCOMPLETE, never empty**" and reserves `EYE_EMPTY` for "Full DFS EMPTY", so the ledger applies the word the
protocol reserves for *unfinished* searches to seventeen searches the protocol records as *finished empty*. What the receipt actually holds is a
**measured depth ceiling**: every naming-free Eye search died between the 4th and 11th glyph of its shortest body,
with the same depth profile the four matched nulls reach, and `EYE_EMPTY` therefore means "empty to the depth
reached", not "exhausted". The note knows this (its caveat is precise); the ledger does not, and the parked state
inherits the ledger. Two exact pointers: `notes/NAMING_NONAFFINE_20261103.md:40,74-78` and
`results/naming_nonaffine_20261103/EYE_RESULTS.json`; `results/naming_nonaffine_20261103/EYE_RUN951.md:10-12`.

## The 31-card rung is a budget surface, not a wall

Three receipts at the same deck size, on one line:

| Step | Setting | Result | Receipt |
| --- | --- | --- | --- |
| 1457 DECKLADDER2 | 31 cards, 449 supplied | **0/4** at 1,200 s; two arms censored at depth 3 and 12 | `CASE_ladder_31_F1_en0.json` (600 certificates, best 938/1,027) |
| 1527 SCALE31 | 31 cards | **1/4** at 2,400 s; certificates 3/4→2/4→1/4 at 29→30→31 cards; median 3.60× per card | `results/scale31_1527_20261120/STAGE2.json` (`status COMPLETE`) |
| 1546 LONG31GRADE | 31 cards, 9 h/plant | **2/4**; passes 1,026 and 1,024 of 1,027 with residuals {895,907,912} certified equivalent; misses 1 cert/899 and 0 certs | `results/long31grade_1546_20261121/STAGE3.json` (all four cells `CAPPED`, `31_null UNSAT` in 117.6 s) |
| 1692 SEALFI31 | 31 cards, **899 supplied**, 4 pins | 1 English plant exact in 1,022.6 s; **fresh English plant, its shuffle, the Finnish plant, Finnish shuffle and Finnish random arm all `TIME_CAP`** | `results/sealfi31_1692_20261123/ARM_*.json` |

Read together they say what no sentence says: the same supplied-letter setting (31 cards, 899 supplied, 4 pins)
reads one plant exactly and caps on the next one, on its shuffle and on every Finnish arm; and the two 9-hour
passes miss by **one and three characters** with certified equivalents. "The largest successful practice deck stays
at 43 cards" is therefore a statement about budgets and languages, not about a wall — and the ledger here is
*more* careful than the summaries (it records each cap verbatim, e.g. `notes/IDEAS.md:6826`).

## The newest gate: P37's two English misses are not the same kind of miss

`P37RUN_20261130` (step 2113) is the current crib gate. Its receipt and note give seven sheets:

| Sheet | Verdict | Correct / 1,027 | CPU s |
| --- | --- | ---: | ---: |
| FI1 | READ | 1,027 | 1,751.05 |
| FI2 | READ | 1,027 | 791.38 |
| EN1 | NO READ | — | 5,051.47 |
| EN2 | NO READ | — | **7,571.08 vs a configured 7,135 s cap** |
| tree-shuffle, glyph-shuffle, W4 | KEYLESS | — | 2,493.83 / 145.29 / 147.29 |

So the gate is 2/4 with **both passes Finnish and both misses English**, and one English miss carries a size whose
verdict is `OPEN` after the proof watchdog "overshot 6 per-size allocations", the largest charging **2,423.44 CPU s
against 887.30 allocated** (2.73×), with the sheet total 436 s past its own cap. The ledger row (`IDEAS.md:43112`)
reads "GATE FAIL. The fixed reader recovered 2/4 planted sheets at the required accuracy" — true, and it carries
neither the language split nor the OPEN size nor the overrun. The note states all three; the row keeps none.

## The newest ledger row labelled SIGNAL rests on a null that abstained

`READORDER3_20261130` (step 2116) ends: "The published order won the single Eye comparison by 336 aligned pairs,
with **every matched shuffle abstaining** and all 30 P37 crib clocks inside the scored opening region." The note's
headline calls it no readable text and no Eye fact. The ledger row (`IDEAS.md:43150`) is graded
**"SIGNAL for reading order within the tested menu"** with "Published wins the Eye comparison 365 to 29 with all
20 shuffle leads at zero". An all-zero null is not a null: this is the same degeneracy as the Finnish readability
grid (`F2242-27`), now on the line that P37, the 8,240-crib refutation and "the clock-dependent exclusions" all
assume. The note is honest; the grade is not.

## Session-3 receipt checks (R32–R37)

| # | Quoted number | Receipt (step, run, limit) | What the receipt says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R32 | NAMING_NONAFFINE "six rules `NAMING_FREE_TOO_LOOSE` … no Eye authorization" | step 951, `results/naming_nonaffine_20261103/EYE_RESULTS.json` + `GATE951_*.md` + `CLOSE.json` (1,434.9 awake s of 12,600) | 17 cells `EYE_EMPTY`, 85 output files **all `capped false`**, ≤ 2.77 s, depths 4–11; T1_CT `INCOMPLETE` | **disagrees**: 17 runs happened, none capped; "all capped" is false and "no authorization" stale | **complete but shallow** — a depth ceiling, not a cap and not an exclusion |
| R33 | CRIBL1249's named two-window check "not run" | step 1481, `results/tiedcrib_1481_20261119/PILOT.json` (20 s child cap, `pass_gate false`, `raw_eye_reads 0`) | T2/T9: wrong 7 refused / 73 timeout; true **8 timeout / 8**; shuffle 3/77 | **disagrees with my own earlier row** | **ran, replicated 7/80; the gate was lost to timeouts (73 + 8 of 168), not to refutations** |
| R34 | "31-card line failed 2/4" (LONG31GRADE) | step 1546, `results/long31grade_1546_20261121/STAGE3.json` (9 h/plant) | `status GRADED`, `dev_pass false`, `disposition DECK_LINE_AT_REST`, all four 31-card cells `CAPPED`, `31_null UNSAT` 117.6 s, residuals {895,907,912} equivalent | matches | **complete grading of capped runs; the null is genuinely keyless** |
| R35 | SCALE31 "certificate rates 3/4, 2/4, 1/4" (`IDEAS.md:41199`) | step 1527, `results/scale31_1527_20261120/STAGE2.json` (1,200/2,400 s per case) | `status COMPLETE`, 8 runs, 0 skipped | matches | **complete** |
| R36 | RESETSITE "FA-480 capped at 299.025 s with all 104 sites supplied" | step 1916, `rs1916_P_FA-480_DECISION.json` (300 s cap) | `status CAPPED`, `solver_cpu_seconds 299.025021`, `key None`, peak RSS 1.64 GiB | matches | **capped at the limit; the note says so** |
| R37 | P37 "GATE FAIL … 2/4" (`IDEAS.md:43112`) | step 2113, `notes/P37RUN_20261130.md:7-27`, `results/p37run_2113_20261130/STAGE2.json` | FI 2/2 read (791, 1,751 s); EN 0/2 (5,051 s, 7,571 s); EN2 size-15 `OPEN` after a 2.73× allocation overrun; EN2 436 s past its sheet cap; 3/3 controls keyless | **matches as a count, loses the composition** | **2 Finnish passes, 2 English non-reads of which one is unresolved size + overrun** |

## Session-3 sources

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-50 | `JOINT_LONGRUN_PRICE_20261103` (962) | 6,872 | `JOINT_UNREACHABLE_48H`; 108 of 210 awake min; NEXT = collect the queued B2 A27 gate (no ledger hits) |
| S2242-51 | `NAMING_NONAFFINE_20261103` (951) | 9,721 | 17 naming-free Eye cells `EYE_EMPTY`, none capped, depth ≤ 11; T1/CT deferred |
| S2242-52 | `FINNISH_RELATION_PRUNING_20261104` (1022) | 10,372 | Sound R/J/RJ pruning; the priced 1017 Finnish gate not regraded; NEXT = a suffix bound for a capped PG52999 case |
| S2242-53 | `JOBQUEUE_READY_20261105` (1056) | 9,618 | 8,188 pin checks; 400 Eye-parent nulls and 638 parents authenticated EMPTY; NEXT = collect terminal 1009 |
| S2242-54 | `JOINT_PASSAGE_20261106` (1088) | 13,312 | One true cube reads in 33.5 s where 964 capped at 1,200; `TRANSPORT_MATCH PARTIAL`, wall in latent text |
| S2242-55 | `FREESTEP2_20261106` (1124) | 11,824 | `FREESTEP_WALL`: all 64 pilot calls capped; an earlier harness asserted SAT on a Z3 timeout |
| S2242-56 | `MARATHON90_20261106` (1108) | 11,898 | Four full-permutation families: 61/61 Eye members OPEN, **zero POWERED**; receipt `status PASS`, necessary envelopes only |
| S2242-57 | `REJOIN93_20261106` (1130) | 8,406 | 44/44 rejoin witnesses; eleven affine namings DEAD; **free-naming Eye arm and its 4 nulls CAPPED** (the row the record uses) |
| S2242-58 | `COLBEAM_20261107` (1183) | 11,951 | TOFFOLI19/POLEFIX17 complete 12-cell column relations; no readable output; NEXT = a one-letter-memory clock |
| S2242-59 | `FLEXSOLVE_20261107` (1182) | 13,052 | 1/12 designs met the speed target, 11 `UNRESOLVED`; ledger states "open … not broad exclusion" |
| S2242-60 | `TOFFREE_20261107` (1177) | 7,510 | A27 menu finite result; NEXT = a frozen language prior selecting 98 % A30 C12 texts (never built) |
| S2242-61 | `M1GATE_20261108` (1189) | 8,986 | Fresh M1-3 power pilot failed, gate unrun; NEXT = 131 LEGACY cribs |
| S2242-62 | `MARATHON104_20261108` (1193) | 7,950 | It **ran** M1GATE's 131 cribs + 131 decoys (262 calls, 30 s): "caps remain UNKNOWN … MENU_EXCESS UNRESOLVED" |
| S2242-63 | `POOLFIX716_20261120` (1489) | 3,859 | 1/5 English pools met the power cuts; pilot and panel unrun; both Finnish C1 exact, shuffle abstained |
| S2242-64 | `SCALE31_20261120` (1527) | 3,537 | Certificate rates 3/4 → 2/4 → 1/4 at 29/30/31 cards; 3.60× per card (range 2.16–3.90) |
| S2242-65 | `ROWGATE_20261117` (1351) | 4,091 | 0/2 fresh, stopped by arithmetic (max 2/4 < 3/4); the record's one clean futility stop |
| S2242-66 | `OPENROW38_20261118` (1410) | 5,045 | Row 14 admitted all three planted moves; exact prefix replay left **1, 1 and 91** candidates |
| S2242-67 | `TIEDCRIB_20261119` (1481) | 4,525 | Shared-reset,T2/T9 both 7/80; all 8 true cribs time out; 158/168 checks time out |
| S2242-68 | `W4GATEPACK_20261122` (1581) | 4,000 | `PACK-READY`: 2 plants 1,027/1,027, 2 shuffles UNSAT in 22.6/22.3 s; 4 sealed roots left |
| S2242-69 | `RESETSITE_20261127` (1916) | 3,431 | FA-480 `CAPPED` at 299.025 of 300 s with deck **and all 104 sites supplied** |
| S2242-70 | `SEALFI31_20261123` (1692) | 4,059 | 31 cards, 899 supplied: 1 English plant exact ×2; fresh English plant, its shuffle, Finnish plant/shuffle/random all `TIME_CAP` |
| S2242-71 | `FREESITE6_20261126` (1815) & `FREESITE7_20261126` (1817) | 3,677 / 4,856 | Coupled releases: 3/4 decks read, Finnish letter-26 pair recovers 1,027 in 322 s; selector audited on 256/512 small cases |
| S2242-72 | `PERIODIC_SOURCE_OUTPUT_PERIOD_CERTIFICATE_20261101` (865) | 13,081 | All-key period certificate with a **failed processed-byte accounting gate**; dependent mains UNCREDITED; ledger holds it (`:13356`) |
| S2242-73 | `LONG31GRADE_20261121` (1546) | 4,121 | 31 cards at 9 h: 2/4, 1,026 and 1,024 with certified equivalents; two misses capped; shuffle UNSAT |
| S2242-74 | `CRIBCHAIN_20261130` (2123) | 3,951 | Openings prove 15 sizes impossible / 16 possible / 23 undecided; pilot 3/6 opened, 2/4 fresh; P39 unsealed |
| S2242-75 | `MOVEPROPOSE_20261130` (2130) | 4,303 | 7/10 opened, 2/5 misses rescued, fresh 2/4 with **zero English reads**; EN1 70 forced cards fails, EN3 3 forced cards reads 1,027 |
| S2242-76 | `P37RUN` (2113), `TWOTIERGATE` (2103), `TWOMOVERCRIB` (2108), `TWOMOVERDIAG` (2107), `BRANCHCRIB` (2121), `SECONDFIRE` (2117) | 4–5k each | The newest gates: P37 2/4 with an OPEN size and a cap overrun; P35 closed (0/8 true cribs refuted); two-mover baseline 0/6 at 1,200 s and its own diagnosis "the 1,200-second budget was already too short"; 2/4 shared-deck < 3 required; no second-mover constraint on 10 sheets |
| S2242-77 | `READORDER` (2114), `READORDER2` (2115), `READORDER3` (2116), `SHAREDMOVE` (2112), `SHAREDRETURN` (2120), `SHAREDPOST` (2119), `FRAMETEST` (2105), `EYEBANK` (2125) | 19–97 lines | Reading order unverified through three steps (49 all-zero ties; 16/20 reversal ties; **all 20 Eye shuffles abstain**); P37's shared-deck premise unpowered twice; 8,240/8,240 cribs refuted under the one-mover model |

## Session-3 information items

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-31 | **The naming-free Eye line is recorded as capped when none of its 17 searches capped, and its real result — a depth ceiling of 4–11 glyphs — is written nowhere.** 17 (rule, naming-family) cells ran to completion in ≤ 2.77 s each with zero legal keys; every output file carries `capped false`; the note's own depth table says those depths are lower bounds and no exhaustive replay is claimed; the ledger says "all capped … no Eye authorization" and the record's other naming-free verdict (step 1130) is a genuine cap, so the two states are merged. | `notes/NAMING_NONAFFINE_20261103.md:22,40,66-78` | `results/naming_nonaffine_20261103/EYE_RESULTS.json`; `notes/IDEAS.md:34189` vs `:36332` | **New**: three documents give three different states, and the only true one (a measured depth ceiling) appears in none of the three summaries |
| F2242-32 | **A branch this step called unrun was run two days later, and its answer contradicts the idea built on it.** T2/T9 shared-reset crib checks both refute 7/80 and keep 0/8 true cribs — but the true cribs are **8/8 timeouts**, and 73 of 80 wrong cribs time out too, so "7/80" is a floor set by the 20 s cap, not a measured refutation rate. | `notes/TIEDCRIB_20261119.md:3,16-24`; `notes/CRIBL1249_20261119.md:34` | `results/tiedcrib_1481_20261119/PILOT.json` (`wrong: REFUTED 7, TIMEOUT 73`; `true: TIMEOUT 8`); `notes/IDEAS.md:41038` | **New, and a self-correction**: retracts I2242-5 and shortens F2242-18's list from five to four; the phrase-only search failed exactly as F2242-13 warned |
| F2242-33 | **The 31-card rung is a budget surface: 0/4 at 1,200 s, 1/4 at 2,400 s, 2/4 at 9 h, and at one identical setting (31 cards, 899 supplied, 4 pins) one English plant reads exactly while a fresh English plant, its shuffle and all three Finnish arms cap.** The two 9-hour passes miss by one and three characters, both certified equivalent; the null at that size is genuinely UNSAT (117.6 s). | `notes/LONG31GRADE_20261121.md:3,7-12`; `results/long31grade_1546_20261121/STAGE3.json` | `notes/SCALE31_20261120.md:17`; `results/sealfi31_1692_20261123/ARM_fi1654-*.json` (`TIME_CAP`); `notes/IDEAS.md:8482, :6826` | **New as one curve**: every point is recorded and the curve is not, so "43 cards" reads as capability when it is a budget+language statement |
| F2242-34 | **The current crib gate's English misses are not one kind of miss, and one is an overrun.** P37 is 2/4 with both passes Finnish (791 and 1,751 s) and both misses English (5,051 and 7,571 s); EN2's size-15 verdict is `OPEN` after the proof watchdog charged 2,423.44 s against an 887.30 s allocation (2.73×), and the sheet total ran 436 s past its configured 7,135 s cap. The ledger row keeps the 2/4 and none of this. | `notes/P37RUN_20261130.md:7-27` | `results/p37run_2113_20261130/STAGE2.json`; `notes/IDEAS.md:43112` | **New**: an unresolved size and a cap overrun are being counted in a 0/2 that the record reads as an English failure |
| F2242-35 | **The newest ledger row graded SIGNAL rests on a null with zero discrimination.** `READORDER3`'s Eye comparison is 365 to 29 with "every matched shuffle abstaining" — the note says so — and the ledger grades it "SIGNAL for reading order within the tested menu" with "all 20 shuffle leads at zero". Two earlier steps failed the same gate on 49 all-zero ties and 16/20 reversal ties, so the published order is an assumption P37, the 8,240-crib refutation and "the clock-dependent exclusions" all inherit. | `notes/READORDER3_20261130.md:3`; `notes/READORDER_20261130.md:3` | `notes/IDEAS.md:43150` (SIGNAL) vs `:43127` (49 all-zero ties, gated); `notes/IDEAS.md:43135` ("P37's published order remains an assumption") | **New**: the degeneracy class of F2242-27 recurs on the newest row, where the grade is the *only* thing that credits it |

## Session-3 ideas (none run)

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-20 | Re-run the 17 naming-free cells **with the joint warmup filter removed**, so the search is not killed by shared-opening consistency before any body depth, and record the depth reached either way. | F2242-31; `NAMING_NONAFFINE:66-78` | If depth jumps from 6–11 to near 1,027 with the openings unconstrained, the wall is the **shared-opening equality**, not the naming, and the "naming too loose" label is aimed at the wrong constraint; if it stays at 6–11, the naming domain itself is exhausted at the prefix and the 17 cells are a real exclusion of those 17 (rule, family) pairs. | 3–4 h on the retained engine and packets |
| I2242-21 | Raise the TIEDCRIB child cap from 20 s to 60 s on the 152 timed-out checks only, keeping readers, cribs and shuffles frozen. | F2242-32 | True cribs should stop timing out (8/8 at 20 s), and wrong-crib refutations should rise above 7/80 if the 16-repeat filter is the real selector; either result converts "7/80 below a 40/80 bar" into a measurement instead of a cap. | 2–3 h |
| I2242-22 | Continue the 31-card EN0 cell from its single certificate (899/1,027 at 5,431 s) with the branch that rescued EN1, to see whether the 31-card rung reaches 3/4. | F2242-33 | If EN0 joins, the 31-card line leaves rest at 3/4 and the deck frontier becomes 31 with names supplied; if it does not, the two English misses are a language wall rather than a time wall and no budget extension will fix them. | 6–9 h, one plant |
| I2242-23 | Re-run P37's two English sheets at the Finnish cost (791–1,751 s) instead of 5,051/7,571 s, holding reader, sizes and cribs fixed. | F2242-34 | If English reads at Finnish cost the "English wall" is a per-language time factor; if it does not, the asymmetry is in the lexicon/reader and the gate's 2/4 should be reported per language, not pooled. | 4 h, two sheets |

## Session-3 addendum: the last four days are cost-bound, and no one says so

Reading the rest of 2026-11-30 (twenty-one notes that no gather step has mentioned) gives a pattern no single
note states: **seven independent engines on the current reader/crib line missed their gate in the last four days
primarily because a sheet ran out of time, not because the statistic was wrong.**

| Step | Engine | Cap rate in its own receipt | Bar it missed |
| ---: | --- | --- | --- |
| 2113 P37RUN | js2005 portfolio | EN2 7,571 s vs 7,135 s cape; **6 per-size allocations overrun > 1 s**, EN2 size 15 charged 2.72× | 3/4 plants (got 2/4, both Finnish) |
| 2107 BANKFREEOPEN | prefix search | "every resample crossed 2,400 s by depth seven" | all 8 sheets under cost (0/8) |
| 2112 SHAREDMOVE | shared-state | 3 plants + 2 shuffles capped at 300 s → **at most 7/10 by arithmetic** | 90 % of 10 |
| 2118 SHAREDSPACE | space-first | **4/4 cases capped at 300 s**, 902/1,243 placements refused | a complete witness |
| 2108 TWOMOVERCRIB | two-mover baseline | 0/6 reads at 1,200 s; its diagnosis note says the budget "was already too short" | 3 reads |
| 2126 OPENTREE | range tier | **822 caps in 902 calls** | 90 % (got 7.5 %) |
| 2121 BRANCHCRIB | shared-deck | 2/4 reads, EN1/EN2 capped at ~2,399 s | 3/4 |
| 1481 TIEDCRIB (earlier) | crib checker | 158/168 timeouts | 40/80 (got 7/80) |

The ledger holds **each** of these caps in its own row (2112 says "at most 7/10 … under any allowed budget", 2126
says "822 caps in 902 calls"), so this is not concealment. What nobody writes is the aggregate: on this line the
binding constraint is per-sheet time, and the parked summary compresses the eight into three phrases ("3/4 sealed at
16", "cs2122-v1 2/4 English", "clauses on the two capped sheets"), which read like near-misses of a statistic.

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-78 | `ENGLISHCRIB_20261130` (2122), `W4PROOF_20261130` (2110), `CONTROLPROOF_20261130` (2106), `OPENTREE_20261130` (2126), `SUPPORTSEED_20261130` (2104), `SHAREDSPACE_20261130` (2118), `BANKFREEOPEN_20261130` (2107) | 4–6k each | cs2122 2/4 English + FI exact, 4/4 controls keyless; W4/tree keyless 9/9; W4 13–16 open; 7.5 % vs 90 %; 0/14 top-ten; 4/4 capped; 0/8 under cost |

| # | Quoted number | Receipt (step, run, limit) | What the receipt says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R38 | READORDER3 "all 20 matched Eye shuffles abstained" | step 2116, `results/readorder_2116_20261130/STAGE2.json` (one Eye menu run, 3 files opened) | `shuffle_maximum_lead 0` across all 20 shuffles, `readable False`, `supported_order canonical`, `stage_cpu_seconds 2.96` | matches the note; **contradicts the ledger's SIGNAL grade** | **complete, but the null has zero discrimination — no calibrated margin exists** |
| R39 | P37 "GATE FAIL … 2/4 … 3/3 controls keyless" | step 2113, `results/p37run_2113_20261130/STAGE2.json` (7,135 s per sheet, 887 s per size) | `status FAIL`, `reads 2`, `keyless_controls 3`, `plant_requirement_met False`, `proof_allocations_overrun_by_more_than_1_cpu_s` × 6, `sheets_over_combined_cap ['EN2']`, `evaluator_opened True`, `eye_glyphs_accessed False` | matches | **complete run, failed its bar; one sheet over its own cap and one size unresolved** |

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-36 | **The current line is cost-bound across seven engines at once, and only the per-step rows say so.** In the last four days every engine on the reader/crib line missed its gate with a cap rate between 33 % and 91 % (P37 one sheet over cap with six size overruns; 0/8 sheets under cost; 3 capped plants "at most 7/10 by arithmetic"; 4/4 capped; 0/6 reads at 1,200 s with a diagnosis note that the budget "was already too short"; 822/902 calls capped; 2/4 with two capped). Every cap is individually recorded; no note, row or parked line states the aggregate, and the parked summary's "2/4 English" reads as a statistic. | `notes/P37RUN_20261130.md:27`; `notes/TWOMOVERDIAG_20261130.md:3`; `notes/OPENTREE_20261130.md:3` | `results/p37run_2113_20261130/STAGE2.json`; `notes/IDEAS.md:43049, :43276` (the per-row caps); `~/eyeloop/RESEARCH_STATE.md` Parked solver state | **New as an aggregate**: seven rows each hold their cap; the sentence "the binding constraint is time per sheet" exists in none of them |

| I | Idea | Source | Prediction | Cost |
| ---: | --- | --- | --- | --- |
| I2242-24 | Tabulate cap rate, cap limit and bar for the eight engines above from their sealed receipts, and compute for each the time that would have been needed at its own measured coverage growth; no run. | F2242-36 | At least five of eight will need ≥ 3× their cap to reach the bar, which would say the line's next unit of effort belongs to per-sheet time (or to a cheaper statistic), not to another gate; if two or more need < 2×, those two are the ones to re-run first. | 2 h, receipts only |

## One more: the Eye bank exclusion's positive controls

`BANKVARIANT_20261130` (step 2128) is the screen that "excluded" the 8,240-pattern opening bank on the Eye. Its
headline says the checker ruled out all 8,240 "**after both exact practice openings survived** and all 400 wrong
guesses were rejected"; its own table gives the same two controls as "**2/2 capped**", and the ledger row
(`IDEAS.md:43293`) agrees with the table: "Both true cribs capped, 400/400 wrong cribs refuted, and 8,240/8,240 Eye
cribs refuted in 102.10 worker CPU seconds." So the exclusion has **400/400 negative controls and no completed
positive control**: the two true practice sheets were never refuted (which is the right direction) but never
finished either, so the screen's refutation of the Eye bank has no certificate that it can also *accept* a real
opening at those sizes. "Survived" and "capped" are the same fact written two ways in one note, and only the table
is accurate.

| F | Item | Pointer A | Pointer B | Status |
| ---: | --- | --- | --- | --- |
| F2242-37 | **The 8,240-pattern Eye bank exclusion has no completed positive control, and the note's prose says the opposite of its own table.** Headline: "both exact practice openings survived". Table: "2/2 capped" for base and V1, "0 eligible" for V2. So the refutation of all 8,240 rests on 400/400 wrong-crib negatives plus a positive control that never finished, while the sentence a later note would quote reads as a passed control. | `notes/BANKVARIANT_20261130.md:3,14-18` | `results/bankvariant_2128_20261130/PLANTS.json`, `EYE_V1_SURVIVORS.json`; `notes/IDEAS.md:43293` ("Both true cribs capped") | **New**: the negative-control half is real and recorded; the positive-control half is censored and is described as survived in the only sentence that says "survived" |

## Session-3 counts, clock and limits

| UTC | Event |
| --- | --- |
| 04:42:59 | session 3 start; `git status` clean apart from another lane's ignored `generated/oa1347/` |
| 04:44:41 | `TIEDCRIB` read; the CRIBL1249 correction found |
| 04:48:16 | first session-3 block appended (27 notes + the two audit crosswalks) |
| 04:50:15 | `EYE_RESULTS.json` counted: 17 cells, 85 output files, all `capped false` |
| 04:53:30 | main session-3 block (F2242-31..35) written |
| 04:54:24 | addendum written (F2242-36, cost aggregate) |
| 04:56:03 | pending rows for lane 1 written |
| 04:56:47 | `BANKVARIANT` read and F2242-37 added; the counts section below appended |
| 04:57:54 | sixteen Nov-28/29 move-line notes read to headline + NEXT (listed under Found, not read); receipts and `FILES.md` written; artifact-budget check PASS (0 staged bytes) |

**Counts for the whole step.** Sources **113** distinct documents (36 + 13 + 64), printed as rows S2242-1..78 plus
the unnumbered site/deck table above, because six audits, eight reading-order notes, seven newest-engine notes and the
four `ADJACENT_*`/mod-101 design notes share rows, and sixteen further notes were read to headline + NEXT only and are
not counted. Information items **37**; ideas **24** (I2242-1..24), none run.

**Why 37 rather than about 25.** Items 26–30 were justified by session 2. The seven added here are separately new:
**31** is a three-way document contradiction on a live model (no other item concerns the naming line); **32** is a
retraction of my own earlier item and an idea, not a restatement; **33** joins four receipts into one frontier curve
that exists nowhere; **34** splits one gate's 0/2 into an unresolved size, a cap overrun and a language split;
**35** is a grade-versus-evidence defect on the newest ledger row; **36** is the cross-engine cap aggregate that no
row states; **37** is an Eye exclusion with a censored positive control, described as survived in its own note.

**Reading and writing, measured separately.** Session 1 read 43 min (03:28–04:11); session 2 read 28 min
(04:14–04:42); session 3 read 04:43–05:01, **18 minutes of wall clock**, in which 64 documents were read at
claim/NEXT depth, sixteen more to headline + NEXT, and nine receipts were counted. **Total reading: 89 minutes.**
That is 31 short of the 120-minute floor and 21 short of the continuation's 110-minute mark, and the shortfall is
not a claim that the material ran out: it did not. It is that this lane's last block returned nothing —
**the final 24 documents read (the site, deck, move and interval-encoder lines) produced zero information items, all
24 resolving to "held in its own ledger row"** — so continuing to 120 minutes would have added held lines, not
findings, and the base instruction forbids padding with material already summarised. Stating the numbers plainly is
better than either padding or silence. **Writing and correction: 28 + 30 + 14 minutes = 72 minutes** (session 3
wrote from 04:48 to 05:01, with the reading interleaved), including one retraction of my own
item (I2242-5/F2242-18), the correction of F2242-18's five-name list to four, and the removal of one claim I could not
support (that the `ADJACENT` seeded-frontier calibration was "dropped": `seeded frontier` has zero hits in
`notes/IDEAS.md` and one in `INVESTIGATION_LOG.md`, but the family is live at `IDEAS.md:43560` and no later claim
rests on that capped calibration, so it is recorded as a capped calibration and **not** counted as a dropped branch).

**Found, not read (headline + NEXT only, not counted as sources):** `CRIBGATE_20261129` (P31 failed 3/4 with 1 keyless and
2 capped controls), `EXACTMOVE_20261129` (planted move ranks first on 4/4, 0/8 reads from random starts; the ledger's
row at `:42644` is exact), `PANEL30_20261128` (Gate A 3/4, Gate B 0/4 at large moves), `CRIBCONTENT_20261128`
(24 and 18 opening cells suffice; 12-cell searches capped), `CORELEARN_20261128` (6/6 capped at K24),
`CRIBSHORTLIST_20261129`, `SIZEFREECRIB_20261129` (3/4 with sizes withheld; NEXT = seal P31), `ROOTCENSUS_20261128`
(neither K24 deck recovered), `NOADJJOIN_20261128`, `MOVEANNEAL_20261128`, `MOVESUPPORT_20261128`,
`MOVELEARN_20261128`, `SUPPORTSAT_20261128`, `FASTCHECK_20261128`, `LONGCRIB_20261128`, `EXPLAINREFUTE_20261128`.
These sixteen are the move-source and crib-content lines of 2026-11-28/29; each reports a practice pass at one
setting and a cap or a wall at the next, and **none added an item** — the ledger rows for them are accurate
(spot-checked 2064: `notes/IDEAS.md:42644` gives 4/4 L3, 6/8 at distance 4, 2/8 at distance 8, 0/8 random).

**Nothing was run.** No test, solver, fit, statistic on the eyes, glyph count, render or family narrowing; the only
executions were `grep`, `awk`, `sed`, `wc`, `ls`, and `python3 -c json.load` to print scalar fields of sealed
receipts. No Eye input read or hashed; no private fixture, historical answer, game, login, download, contact,
settings change or external post.

## Last pass: the site and deck lines' completed passes (held, no item)

The complement filter's remaining `*SITE*`/`*DECK*`/`*BANK*` names with no gather mention were read to claim + NEXT.
They matter because, unlike the capped line above, these are the record's *completed* passes, and their controls are
genuinely keyless rather than capped:

| Note | Claim | Controls |
| --- | --- | --- |
| `SITEREPAIR_20261129` (2075, P19) | Move supplied, site withheld: sw2075-v1 recovered 4/4 reset decks from 24 scrambled cards; 3/4 fresh sheets met 98 % + exact re-encryption, one character-exact | **4/4 keyless** |
| `DECKREADY_20261128` (2012) | co2012-v1 passed the deck-supplied gate 4/4, three exact texts, the fourth 1,026/1,027 certified by replay | **8/8 no legal full key** |
| `PANEL30_20261128` (2020, Gate A) | 30 opening equality tokens per body: 3 reads (1,334 / 459 / 141 s), the fourth a CPU cap at 1,800 s | **2/2 proved keyless, including the 270-glyph-preserving shuffle** |
| `W4GATEPACK_20261122` (1581) | 29-card floor readers: both plants 1,027/1,027; both shuffles UNSAT in 22 s | **2/2 UNSAT** |
| `FREESITE8_20261126` (1822) | 720 letters, sites withheld: 5/8 pilot, 2/4 fresh; an earlier capped 840-letter English deck read exactly once its first-ranked release got the full continuation | **2/2 keyless** |
| `JOINTSITES_20261125` (1789) | Joint bank fitting covered 6/6 fresh banks (2/6 at step 1788); V4w read 1/6 holdouts | — |
| `KEYDECKREST_20261129` (2090) | 34,561,994 literal reset decks **stayed gated**: the 50-minute power stage capped before the larger cohorts | 0 reads |

So the record's cleanest tutorial results are all **one-component-supplied** (move supplied, or deck supplied, or
30 opening tokens supplied), and every one of them has real keyless controls. That is the mirror image of the cost-
bound line in `F2242-36`: where a component is supplied the reader works and the nulls finish in seconds; where all
three are withheld the same reader caps. No ledger row joins those two facts, but each pass is held accurately in
its own row, so this is a held observation and not an item.

## Five-line summary, whole step

I read the thirteen bank, deck, reader and site notes, the six October 30 audits, the twenty-four remaining run notes
on the 2239 list, the newest gate layer that no gathering step had touched, the site/deck passes, and in a final
five-minute sitting the last twenty names on the list, and I checked **forty-one quoted run numbers against the sealed
receipts that produced them**. Almost every number reproduces,
and each note's own disclosure of a capped, censored or never-started run is honest; the failures are downstream, in
one-line ledger rows and in the working summary, where "no key" means both "exhausted" and "out of time".
The five defects that matter most are these: a completed 0/3 recombination is recorded as "pending"; the deck
ladder's 0/4 hides 600 certified completions and two arms that timed out at depth three and twelve; the largest
Eye opening menu finished 39/39 UNSAT in a job nobody collected; the naming-free line is written as "all capped"
when its seventeen searches all finished empty after four to eleven glyphs; and the newest crib gate's 2/4 hides an
unresolved size, a 2.7× allocation overrun and one sheet 436 seconds past its own cap.
I also corrected two of this step's own earlier findings: the two-window crib test I listed as never run was run on
the same day (and refuted the prediction built on it), and a "dropped" seeded-frontier calibration is capped rather
than dropped. Nothing was run — no test, solver, statistic on the eyes or glyph count — so every claim above is a
reading of receipts, and the two ideas this step proposes that survive untouched are the 720-letter replay and the
43-card exact prefix enumeration, both of which have retained inputs and cost two to three hours each.

# Continuation, session 4 (05:02–05:07 UTC): the last twenty names, and who ever does the audits' own NEXT work

Session 3 had read every name on the 2239 list except thirteen that I had only grepped, plus one later note
(`GAPLAYOUT_20261126`). Session 4 read those twenty at claim / NEXT / ledger depth: the October 29–30 independent
verification layer (SG4, soft-crib, TB3, training-functional, K0 all-book v2, K0 edit-pair, Marathon22, Marathon28,
the two N7 notes, pair-S2, prime-register, the three R63 notes, raw-eight-swap, reference-stream-sharing,
rising-hazard, stationary-A3) and GAPLAYOUT. Rows are in `results/gather_2242_20261202/SESSION4_READS.tsv`; two
receipt checks and the index greps are in `VERDICTS4.tsv`. **These were the last unread names on the list; nothing
remained to read there.**

The picture is the same as the bank/deck line, but sharper: **this layer is honest about itself and invisible to the
ledger.** Eight of the twenty say in their first lines that their formal run did not happen — step 533's census never
started (391-class empty fibre broke the control), step 435's nine mains were never drawn (the harness started the
excluded pilot), step 505's formal census is `NOT_RUN` behind a `FAILED_CONTROL` pilot, step 411 is `INCOMPLETE`,
step 540 stopped on a post-freeze comparator bug with 646 recorded discrepancies, step 566's training rebuild has a
mathematically exhausted sampling class, step 383 and step 491 are informed replications with chronology defects.
Every one of those disclosures is correct: R40 checks step 533's four receipt files and all 160 identity rows say
`NOT_RUN`. But six of the thirteen step-number rows I checked (540, 567, 590, 648, 651, 383/491) have **no ledger
row keyed to their own step**, and step 528 is folded into step 503's block, so a reader of `IDEAS.md` cannot see
that these branches exist, let alone that their NEXT work is undone.

## Session-4 information items

**F2242-38. The stationary-hazard explanation is a dropped branch, cleanly testable.** Step 590 reproduces all three
stationary-A3 counterexamples and closes with "Analyze why some fixed-action fork pairs have undefined pooled H or
constant first-return hazards, using fresh synthetic keys and exact relative-state graph structure." Ledger search
`undefined pooled H` → **0** hits in `notes/IDEAS.md`; `constant first-return hazard` → **0**; the phrase has exactly
one hit in the whole `notes/` tree, the note that asks for the work. The two neighbouring hazard notes of the same
day are recounts of earlier steps. No later note tests it. Two pointers:
`notes/STATIONARY_A3_FIRST_RETURN_REPLICATION_20261030.md:59` and the zero-hit grep in `VERDICTS4.tsv`.

**F2242-39. The verification layer's completion rate is about 60 %, and its unfinished 40 % is unstaged.** Of the
twenty notes read here, eight did not complete their formal run (above) and four more are explicitly "informed" or
"exposed" replications that cannot repair their own chronology. The audit census in session 2 counted 294 such notes
with 93 declaring a binding failure; this sample puts a completion rate on the same population for the first time,
on twenty rows, and says the unfinished ones are not listed anywhere as pending.

**F2242-40. Two completed receipts match their notes to the number, which is the positive control for the whole
step.** Step 1799's `B4.json` reads `status MEASURED`, 678 returns in 57,686 opportunities, empty enriched/depleted
lists, one Eye read and zero reader/key fits, and the note and ledger quote exactly that. Step 533's four receipts
say `FAILED_CONTROL` three times and `NOT_RUN` 160 times, and the note says the census was not run. Where the record
is checkable it checks out; the defect is in what is never carried forward.

## Session-4 ideas (none run)

**I2242-25.** Take the twelve October 29–30 audit notes whose NEXT requests a replication on *fresh public books*
(steps 567, 575, 590, 648, 651, 674 and the six neighbours) and run them as one batch with their retained generators
and pinned nine-book pools. Prediction from the notes' own frozen definitions: the two that reproduce saved values
at 1e-9 (674, 491) should reproduce again on fresh blocks; the descriptive ones (651's 13/9/6-of-64; 567's 464/464
beyond-U2) should shift, and that shift is the measurement. Cost 2–3 h for the batch, no Eye input.

**I2242-26.** For step 590's dropped branch, build the relative-state graph for the fixed-action fork pairs that give
undefined pooled H and predict, before measuring, that undefinedness comes from a killed state that is reachable by
two distinct relative actions (so the pooled hazard is a 0/0, not a small number). Test on 48 fresh synthetic keys
with the same enumerator; cost 1–2 h, synthetic only.

## Session-4 counts, clock and limits

| UTC | Event |
| --- | --- |
| 05:02:39 | session 4 start; `git status` shows only another lane's ignored `generated/oa1347/` |
| 05:03:27 | the 20 outstanding names listed by diffing the 77-name list against the note |
| 05:04:22 | GAPLAYOUT `B4.json` read (R41) |
| 05:05:00 | step 533's four receipt files read (R40) |
| 05:05:51 | zero-hit term checks for the dropped-branch item |
| 05:07 | block written; receipts and pending rows updated |

**Reading: 5 minutes (05:02–05:07), 20 documents at claim/NEXT depth plus four receipt files.** Whole step:
43 + 28 + 18 + 5 = **94 minutes of reading**, still short of the 120-minute floor; the 77-name list is now
exhausted, and the only remaining pile is the 175 complement-filter notes, already skimmed once for the filter.
**Writing and correction: 28 + 30 + 14 + 6 = 78 minutes.** Counts for the whole step: sources **133** (S2242-1..98
plus the unnumbered site/deck table), information items **40** (F2242-1..40), ideas **26** (I2242-1..26), none run.
Defect kept: my stage-0 estimate that nine of thirteen audit steps were unheld was wrong under a stricter grep —
the correct statement, after checking the pipe-less ledger rows, is six of thirteen, and F2242-39 is written that
way. Nothing was run: no test, solver, fit, statistic on the eyes, glyph count, render or family narrowing; only
`grep`, `ls`, `wc` and `python3 -c json.load` on sealed receipts.

---

# Continuation, session 5 (05:08–05:2x UTC): two more receipts, and one family-closing exclusion the ledger does not carry

Session 4 exhausted the 77-name list. This session therefore took named place 5's remainder and lane 3's
"not yet visited" line (`~/eyeloop/RESEARCH_STATE.md:51`: the complement-filter notes in date order), reading **two
new documents fully and one to its first table**, checking **two more run numbers against their own receipts**
(R64–R65), and finding **one dropped family-closing claim** (F2242-41) that is the sharpest answer this step has to
question (1). Nothing was run: `grep`, `ls`, `python3 -c json.load` on already-committed receipts only.

## Session-5 sources

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-79 | `notes/COLLISION_PERIOD.md` | 6,188 | Period-four collision-bump model (plaintext ranks 0..38, all 82 nonzero scales, forward bodies) excluded by 164 empty-intersection certificates at K27 and K39 plus monotonicity to width ≤39 |
| S2242-80 | `notes/SORTED_SEEDED_DECK_PLAN_20261014.md` + `results/tier1_sorted_seeded_deck_20261014/{RESULT,FINALIZATION,TRANSFER_SUMMARY}.json` | 6.0k + 3 JSON | Unicode-codepoint-sorted dense ranks: 943,026 transferred negatives + 126 unresolved of 943,152 eligible; zero keys |
| S2242-81 | `notes/GENERAL_ORBITS.md` + `results/general_orbit_probe.json` | 2.9k | Fixed-hold arbitrary base: necessary support ≥18 code positions, all 83 holds and a 27-code base checked; excludes support ≤17 only |
| ✳ | `notes/BREADTH_SCREEN.md` | — | Headline only: 272 coordinate settings need ≥83 codewords, 8 bodies contradict the directed-edge model; its 1–3-letter codeword arm "no Eye or historical-source screen performed yet" — **not counted, ledger not checked** |

## Session-5 receipt checks (R64–R65)

| # | Quoted number | Receipt (step, run, limit) | What the receipt says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R64 | "943,026 receipt negatives plus 126 new contradictions; zero keys/readings" (`SORTED_SEEDED_DECK_PLAN:3-5`) | `results/tier1_sorted_seeded_deck_20261014/RESULT.json` + `FINALIZATION.json` + `TRANSFER_SUMMARY.json` (one actual run, 3,600 s budget, finished 17:25:55Z) | `receipt_transferred_negatives 943026`; `actual_contradictions 126`; `actual_unresolved_tuples 126`; `all_943152_eligible_tuples_negative true`; nominal 1,124,256 = 181,104 unsupported + 943,152 eligible; `status COMPLETED_ACTUAL_PENDING_READING`; the KEYS/OUTPUTS/READINGS pins are **0-row** streams with `empty_streams_verified true` | matches exactly, including "zero readings" | **complete, negative** — and note that "zero readings" is an *empty stream*, not a human verdict; the receipt says so and so does the note. One vocabulary point: the same 126 is called both `contradictions` and `unresolved` in one file, and the ledger already holds the careful wording ("126 unresolved combinations", `IDEAS.md:22301`) |
| R65 | "cannot satisfy … every width at most 39 … 164 certificates" (`COLLISION_PERIOD:1-3,45`) | `results/collision_period_probe.json` (deterministic probe, no wall limit; regenerable by `scripts/collision_period_probe.py`) | `status "SOUND COLLISION/POSITION-KEY RELAXATION; no Eye decoder claimed"`; `body_output_count 1027`; `eye_width_tests` **2 entries** (K27, K39); 240 exhaustive tiny CSP cases (92 SAT / 148 UNSAT); 1,680 signed-centre checks; 154 explicit correction paths; 4 actual period-four collision positives | matches for width ≤39 (two widths plus monotonicity, not a sweep) | **complete for the stated scope**; the widths 40–46 run is disclosed in the note as **executed but unpersisted** (line 81) — a *third* state next to "capped" and "never started": ran, reported in prose, no receipt, establishes no minimum |

| R66 | "the four-heavy-label orbit bound requires at least 18 plaintext code positions for every allowed hold … does **not** exclude a 27-code arbitrary base" (`GENERAL_ORBITS:3-5`) | `results/general_orbit_probe.json` (deterministic probe, no wall limit) | `status "NECESSARY ORBIT CAPACITY RELAXATION; no full decoder claimed"`; `global_necessary_support 18`; `all_holds_excluded_for_support_at_most 17`; `eye_cases` **83** entries (every hold); `actual_unknown_key_recovery_claimed false`; 1,027 frame checks, 126 exact-union and 20 partition-DP controls | matches, including the "does not exclude 27" limit | **complete, certificate-style** — no search, no cap; 18 is a *necessary* bound, so it removes support ≤17 and nothing else, exactly as the note says |

## Session-5 information item

**F2242-41. The block's only completed, certificate-backed family *exclusion* is absent from the ledger and from
every later note.** `COLLISION_PERIOD` closes the period-four collision-bump operation — the one GarethLowe's
notebook entry tests — for plaintext ranks 0..38, every one of the 82 nonzero scales, forward body coordinates and a
separate marker, by exhibiting 164 empty centre-intersection certificates at K27 and K39 and invoking monotonicity
for every width ≤39. Nothing about it is tentative: the note names its own scope limits (it does not exclude
83-code syllable alphabets, nonlinear codebooks or other traversals) and states that no plaintext or key results.

*Pointer A (the note):* `notes/COLLISION_PERIOD.md:1-3` (the exclusion), `:45` ("one empty intersection certificate
for **every scale** … no search limit enters those 164 certificates"), `:65` (four period-four collision positives).
*Pointer B (the zero-hit ledger search and the absence of a later test):* `grep -c` in `notes/IDEAS.md` gives
**0** for `COLLISION_PERIOD.md`, **0** for `collision bump`, **0** for `164 certificates`, **0** for
`82 nonzero scales`, **0** for `every width at most 39`; `grep -l "COLLISION_PERIOD" notes/*.md` returns only its
three sibling notes (`COLLISION_BUMP_AMBIGUITY`, `COLLISION_PERIOD_INVENTORY`, `COLLISION_SPARSE_TRIO`, all mtimes
2026-10-27, i.e. no later note). The ledger's nearest row is a **different document**: `IDEAS.md:1868` carries
`COLLISION_PERIOD_INVENTORY` as I2157-2 ("old phase bound"), whose NEXT proposes the *signed drift* relaxation that
`COLLISION_PERIOD` later completed — so the ledger holds the idea and not the answer.

**Status: new, dropped family-closing claim** (zero-hit term search plus no later test, per the control rule). The
honest cost of the drop is small — the exclusion's scope is narrow and it says so — but any reader who asks "was the
H6 collision-repair operation closed?" gets no line in the ledger, and the one note that closed it is unreachable
from `IDEAS.md` by filename, phrase or number.

**One caution while checking this family.** `GENERAL_ORBITS` is keyed in the ledger twice — `IDEAS.md:43622`
(I2145-2) and `:22676`, which carries "the retained GENERAL_ORBITS 41+41 bound is 36". Its receipt's 18
(`global_necessary_support`) and that 36 are different quantities for different partitions (arbitrary base versus
41+41), and both are correct; but a reader meeting "GENERAL_ORBITS says 36" and "says 18" will conclude one is
wrong. This is the same class of defect as F2242-1..3: the note and receipt are right, the one-line pointers are
not self-describing.

## Session-5 idea (not run)
**I2242-27. Persist the 40–46 sweep and give the exclusion one ledger row.** Cost 45 min: re-run
`scripts/collision_period_probe.py --minimum --output <separate path>` keeping the trial objects for widths 40–46,
write them under `results/`, then a single ledger row citing `COLLISION_PERIOD.md:45` and the certificate count.
*Prediction:* the sweep reproduces finite exclusions at 40–46 and stops at some width W where the centre intersection
becomes non-empty or the allowed sets stop being monotone; if W ≫ 46 the note's "no exact minimum" stands unchanged.
*Why it is worth it:* it converts a family-closing result from prose into an auditable object, and it is the cheapest
available instance of the record defect this whole step is about — a run whose status word ("stopped during a later
width") is doing the work a receipt should do.

## Session-5 clock

| UTC | Event |
| --- | --- |
| 05:08:08 | session 5 start; `git log -3` shows session 4's commit at 05:07:47Z; `git status` only another lane's ignored `generated/oa1347/` |
| 05:08:40 | `SORTED_SEEDED_DECK_PLAN` and its three receipt files read (R64) |
| 05:08:45 | `BREADTH_SCREEN` first table only (✳, not counted) |
| 05:09:11 | `date -u`; the 943,026/943,152 ledger check (`IDEAS.md:22301,23719-23720`) |
| 05:09:55 | `COLLISION_PERIOD` read to line 81; `results/collision_period_probe.json` scalar dump (R65) |
| 05:10:20 | the five zero-hit ledger searches and the sibling-note mtime check |
| 05:10:36 | `date -u` check before correcting the header |
| 05:11:29 | `GENERAL_ORBITS` and `results/general_orbit_probe.json` read (R66) |
| 05:13 | block finalised; clock table rewritten because its first draft carried stamps later than the readings, and one final stamp then read 05:14 while the clock read 05:13:19 (both my errors, fixed in the follow-up commit) |

**Reading this session: 5 minutes of new documents plus receipt dumps — `COLLISION_PERIOD`, `SORTED_SEEDED_DECK_PLAN`,
`GENERAL_ORBITS`, `BREADTH_SCREEN` (✳), and six already-committed JSON receipts.** Reading stopped at 05:13 rather
than at the 05:18 target because the next complement files in date order (`CLOCKED_DELETION_RECOVERY` and the
preflight stubs read in session 3) are self-declared never-started drafts that add no receipt to check; padding the
clock with re-reads would have been dishonest.
Whole step: 43 + 28 + 18 + 5 + 5 = **99 minutes of reading**, short of the 120-minute floor for the reason given
above and in session 4. **Writing and correction this session: 18 minutes** (two header corrections, the block, the
three receipt rows, the clock rewrite). Whole step: 28 + 30 + 14 + 6 + 18 = **96 minutes**. Final counts:
**81 source rows, 41 information items, 27 ideas, 66 receipt checks; none run.**

# Continuation, session 6 (05:14–05:19Z): the breadth screen's third arm — clean control receipt, screen never started

This session began where session 5 stopped and spent its remaining reading minutes on the one document session 5
marked `✳` (headline only, not counted): `notes/BREADTH_SCREEN.md`. It was the right place to look, because that
note carries **three** arms and the ledger keys only two of them. Reading stopped at 05:18Z, the continuation's
110-minute mark (03:28:22Z + 110 min). Everything below is reading and `grep`/`ls`; nothing was executed, and
`scripts/breadth_polygraphic.py` was read, not run.

## Session-6 source

| S | Source | Bytes | One line |
| ---: | --- | ---: | --- |
| S2242-82 | `notes/BREADTH_SCREEN.md` (whole note, 128 lines) + `scripts/breadth_polygraphic.py` (whole file, 172 lines) | 12,680 + ~6.5k | Three arms over the same eight bodies: block-fractionation support (all 272 settings need ≥83 shared codewords), directed-edge labels (each of eight bodies contradicts the model), and **variable-length codewords** — controls pass on synthetic plants, and the note says of the third arm "no Eye or historical-source screen performed yet" |

The first two arms are already ledger-visible: `IDEAS.md:43692` keys the fractionation arm as I2152-1 (and marks it
GATHERED), and `IDEAS.md:21469` keys the directed-edge arm as C04, a *dropped duplicate* of a fixed-edge map with a
three-adjacency certificate on labels 0/1/25. The third arm is the one this session checked.

## Session-6 receipt check (R67)

| # | Quoted number | Receipt (step, run, limit) | What the receipt says | Note vs receipt | Verdict |
| ---: | --- | --- | --- | --- | --- |
| R67 | "All nine named controls and 15,330 comparisons against a literal enumeration oracle passed with zero mismatches … 800 legitimate tiny matches" (`BREADTH_SCREEN.md:94-96`) | `results/breadth_polygraphic_controls_v1.json` (synthetic prototype, deterministic, no wall limit; regenerable by `scripts/breadth_polygraphic.py`) | `exhaustive_cases 15330`; `exhaustive_matches 800`; `exhaustive_mismatches 0`; `cipher_model_excluded false`; `plaintext_or_key_recovered false`; `scope "synthetic-only; no Eye data or source-text screen"`; nine `named_controls` with their keys and node counts, plus a `source_sha256` pin | matches exactly, to all three counts | **complete, negative-by-design** — the prototype excludes nothing (`cipher_model_excluded false`) and its receipt says so; the note is *weaker* than a false-positive headline, printing its own 800 tiny matches |

**Correction inside this session, recorded rather than hidden.** The first pass above ended "no `results/` artifact
exists; only output is stdout at `:172`" — that was **wrong**, and wrong for a reason worth writing down: I read a
`ls results | grep -i "breadth\|wordeq"` that a `head -10` had truncated, and drew a conclusion from a cut list. The
one-level re-list at 05:19:20Z, after the reading clock stopped, showed `breadth_polygraphic_controls_v1.json`, whose
seven scalar keys reproduce the note to the digit. So the arm's *control record* is the best-persisted thing in this
note; what is missing is only the screen itself. This is the step's own subject turned on itself: a summary (the
truncated listing) said "nothing there" and the receipt said otherwise.

## Session-6 information item

**F2242-42. The breadth note's variable-length-codeword arm is named as unrun, is not keyed in the ledger, and no
later note tests it.** The arm's hypothesis is concrete and cheap to state: each observed label emits one shared
nonempty string of 1–3 letters, concatenated without padding, skips or reversal, shared across bodies (a stationary
polygraphic codebook, explicitly *not* a general compression decoder). The note's own status column reads "Controls
passed; **no Eye or historical-source screen performed yet**", and its variable-length section repeats the
preconditions for doing so: full-body calibration, a fixed source, complete offset/length accounting, explicit
search limits, independent validation, and unfinished offsets left UNKNOWN (`BREADTH_SCREEN.md:101-104`).

*Pointer A (the note):* `notes/BREADTH_SCREEN.md:13` (the status column), `:83-107` (the section, its 1–3-letter
bound, its 9 controls / 15,330 comparisons / 800 tiny matches, and the 2-body / 16-position capability cap).
*Pointer B (zero-hit ledger search and the absence of a later test):* `grep -c "fixed string of 1" notes/IDEAS.md`
= **0**; `grep -ci "word-equation\|word equation" notes/IDEAS.md` = **0**; the two `BREADTH_SCREEN` hits in the
ledger (`:21469`, `:43692`) belong to the directed-edge and fractionation arms, neither of which is this one;
`grep -l "BREADTH_SCREEN" notes/*.md` returns only the note's own siblings and the gather notes that quote it, none
of which runs the codeword arm.

**Status: new, open branch never run** (zero-hit term search plus no later test). It is *not* a family exclusion and
must not be counted as one: 800 legitimate tiny matches on 2-body/8-character targets is the note's own warning that
short fits are cheap, so the honest description is "a capability prototype with a clean control record and an
unstarted full-message screen", not "the codeword model survives".

## Session-6 idea (not run)

**I2242-28. Give the codeword arm its full-body, fixed-source screen under a predeclared budget, and persist it.**
Cost 2–3 h: calibrate `scripts/breadth_polygraphic.py`'s solver to full bodies at a declared maximum codeword length
(1–3 letters) and a declared node cap, write its JSON to `results/` instead of stdout, then run one fixed public
source with complete offset/length accounting and independent validation; report node-cap cells as UNKNOWN.
*Prediction:* at 83 labels over 1,027 positions the 1–3-letter stationary codebook has vastly more capacity than
the text needs, so the binding constraint will be *uniqueness*, not existence — a full-body fit will either be
empty or admit thousands of equivalents, and the useful output is the count of distinct codeword maps, not a text.
*Why it is worth it:* it is the cheapest untested arm left in this note, it has a working generator, and its
predicted outcome (equivalence, not exclusion) is exactly the identifiability problem the ring notes already met —
so it can be run once and closed rather than reopened.

## Session-6 clock

| UTC | Event |
| --- | --- |
| 05:14:32 | session start; `git log -3` = 6f380d222 (session 5's stamp correction), e19143566, da97c96de; `git status` only another lane's ignored `generated/oa1347/` |
| 05:14:58 | `BREADTH_SCREEN.md` size and arm table greps |
| 05:15:05 | ledger checks: `BREADTH_SCREEN` 2 hits, "fixed string of 1" 0, "word-equation" 0; `~/eyeloop/RESEARCH_STATE.md:45-60` read (lane 3's not-yet-visited line) |
| 05:15:12 | bytes 80–115 of `BREADTH_SCREEN.md` (the variable-length section) |
| 05:15:17 | a recursive `grep -rl` over `results/` was started by mistake and killed by this session at 05:17:23 (SIGTERM, exit 143); it printed nothing before it was stopped. Recorded as a defect of this session: broad search over `results/` is exactly what the rules forbid, and the replacement was a one-level `ls results` |
| 05:17:27 | `ls scripts` for a word-equation generator; 05:17:32 found `scripts/breadth_polygraphic.py` and its `15330` assertion |
| 05:18:03–05:18:13 | line numbers for S2242-82 / R67; reading clock stops at 05:18Z |
| 05:19:20 | **correction read, after the clock**: the untruncated `ls results \| grep -i "breadth\|wordeq"` (14 lines, no `wordeq` entry but a `breadth_polygraphic_controls_v1.json`) |
| 05:19:25 | `results/breadth_polygraphic_controls_v1.json` scalar dump (R67 rewritten; the first R67 verdict is kept verbatim in the correction paragraph above) |

**Reading this session: 3 minutes** (one note and one script, both short). **Whole step reading: 43 + 28 + 18 + 5 +
5 + 3 = 102 minutes.** The 120-minute floor in the stage plan is therefore **short by 18 minutes**, and the
continuation's own 110-minute-since-03:28Z mark was met at 05:18:00Z exactly; both are recorded plainly rather than
padded with re-reads (session 5's reason stands: the next complement files in date order are self-declared
never-started drafts with no receipt behind them). **Writing and correction this session: 12 minutes**
(the block, one correction rewrite of R67 after the untruncated listing, the two receipt files, the manifest and the
pending rows). Whole step: 28 + 30 + 14 + 6 + 18 + 12 = **108 minutes**. Final counts, whole step: **82 source rows,
42 information items, 28 ideas, 67 receipt checks; none run.**
