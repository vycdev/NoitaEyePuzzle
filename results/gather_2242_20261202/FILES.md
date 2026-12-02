# Files written by step 2242, with bytes
#2026-12-02 (sessions 1-5). Two stamp defects are recorded, not hidden: an earlier header read 05:12Z before 05:12 had
# arrived, and this manifest itself then read 05:14Z while the clock said 05:12:53. Current stamp is the clock time of
the final commit; see the clock table in the note.

  144200  notes/gather/GATHER_2242.md          (sessions 1-5; session-5 block at the end)
   14792  notes/pending/step2242_IDEAS_ROWS.md (rows 2242-A..T; lane 1 folds these into IDEAS)
   1670   results/gather_2242_20261202/VERDICTS.tsv     (R1-R22)
   1921   results/gather_2242_20261202/VERDICTS5.tsv    (R64-R66 + the five zero-hit searches of F2242-41)
   1575   results/gather_2242_20261202/SESSION5_READS.tsv (4 names; BREADTH_SCREEN marked not counted)
   847    results/gather_2242_20261202/VERDICTS2.tsv    (R23-R30)
   1377   results/gather_2242_20261202/VERDICTS3.tsv    (R32-R39)
   2978   results/gather_2242_20261202/VERDICTS4.tsv    (R40-R41 + session-4 index greps and the dropped-branch test)
   4328   results/gather_2242_20261202/SESSION4_READS.tsv (20 names; claim / NEXT / ledger-keyed / verdict)
   3422   results/gather_2242_20261202/READ_ROWS.tsv
   2915   results/gather_2242_20261202/COMPLEMENT_READ.tsv
   2653   results/gather_2242_20261202/SESSION2_READS.tsv
   5413   results/gather_2242_20261202/SESSION3_READS.tsv
   1358   results/gather_2242_20261202/GREPS3.md        (session-3 literal greps and counts)
   1221   results/gather_2242_20261202/GREPS.md
  16831   results/gather_2242_20261202/AUDITCENSUS.tsv  (294 rows: note <TAB> first-status-token)

# Sizes are filled in by `wc -c` at commit time; the manifest above is the file list.
# AUDITCENSUS.tsv was produced by, for each notes/*.md whose filename matches
#   INDEPENDENT|REDTEAM|RECOUNT|AUDIT|CERTIFICATION|RECONSTRUCTION|REPLICATION,
# taking the first occurrence among head -8 of
#   FAILED_CONTROL|DISCREPANCY|INCOMPLETE|PILOT_STOP|PARTIAL|UNVERIFIED|UNPOWERED|DOES_NOT_REPLICATE|CAPPED|STOP,
# else POSITIVE_OR_NONE. 93 declare a binding failure; 47 of those contain no "NEXT:"/"untested"; 32 are not named in
# notes/IDEAS.md.
#
# No bulk output, no generated directory added, no large scratch kept: every number in the note is a scalar read
# from an already-committed receipt, and the receipts quoted are listed by path in the note. Nothing needed deleting
# from ignored generated/, because this step never wrote there.

# Session 5 (05:08-05:14Z) added VERDICTS5.tsv and SESSION5_READS.tsv, corrected the header totals
# (receipt checks 41 -> 66; sources stated as 81 numbered rows), and fixed the future stamp above.
# No generated/ or bulk file was created by this step; nothing needed deleting.
