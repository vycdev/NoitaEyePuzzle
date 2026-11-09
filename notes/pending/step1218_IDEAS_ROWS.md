# Step1218 pending Tier1 rows

BASEPRE finished with38verifiedcalls: both gated Eye calls and all8parents were UNSAT, while COSTAS19 never qualified. The frozen120/300/600secondM1-6C12pilot launched zero calls because free disk fell below5GiB; nothing readable appeared, no eligible fallback remained, and the long-job slot stayed idle.

|Tier|Item|Verdict|Evidence|
|---|---|---|---|
|1|JOBCOLLECT1218: finishedBASEPRE|38calls;2Eye+8parentsUNSAT;COSTAS19NOT_RUN;JOBCONTRAST1215agrees;allreaped|results/cribjob_1218_20261109/JOBCOLLECT1218.json|
|1|PINS1218 / RESERVATIONS1218|Pinned1186decoder/gate,1193bank/decoys/freeze,A27v3;EyeSHAonly;freshEN407/FI66896andunused1218seeds|results/cribjob_1218_20261109/PINS1218.json|
|1|PILOT1218:120/300/600capladder|PILOT_INCOMPLETE1218:EXTERNAL_DISK_FLOOR;0calls/0solver-seconds;no power estimate, gate credit, model exclusion or SIGNAL|results/cribjob_1218_20261109/PILOT_INCOMPLETE1218.json|
|1|FREEZE_JOB1218 / jobsubmission|NOT_ADMITTED: pilotnotPOWERED;menu0/capnone;noEyejob/request/acceptance|results/cribjob_1218_20261109/JOBQUEUE1218.json|
|1|Stage4fallback1211/1213/1204|No eligible pending gateddecoder;1211/1213recoverycallscomplete,1204unpowered/ungated;slotidle|results/cribjob_1218_20261109/FALLBACK_REVIEW1218.json|

NEXT: Recheck the5GiBdiskguard and run the frozen synthetic M1-6C12capladder in a new authorized task window once it passes.
