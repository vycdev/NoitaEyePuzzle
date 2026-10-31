# Final execution order

The authoritative comparison is epoch3: pilot777600000+, main777700000+,
TWIN_ARC20 and PERIOD21_MIX. Epochs1/2 remain retired with zero credit.

After main completion:

1. Run `validate_epoch2_777.py` through the task watcher, cap1200seconds. Despite
   its historical filename this now validates the final cohort and both retired
   epochs; the actual pre-exercised physical/slow adapters remain unchanged.
2. Run `describe_epoch3_777.py`, cap600seconds. It applies the explicitly
   zero-weight LATE_DESCRIPTIVE source-branch correction (E3 in the last branch),
   then performs the canonical saved-table rebuild and final256-block kernels.
   Do not run `describe777.py` alone against corrected branch tables.
3. Run `finish_epoch3_777.py`, cap300seconds, for the final report/pending rows,
   compact receipts, all unbuilt statuses, and scientific-bulk manifest.
4. Check syntax, report consistency, stage only owned files, run the unchanged
   artifact checker through `artifact777.py`, commit and push.

`resume_key_cache777.py` is a prepared no-value continuation helper only for an
actual exhaustion of the initial3136-candidate key cache. It verifies every
accepted prefix byte before appending the same deterministic candidate sequence.
It must not be used to rerun a completed or unfavourable cohort.

All source/measurement/decision code captured in the final first-block seal
remains immutable. Later descriptor/report additions are identified explicitly;
they cannot change a verdict or promote a law.
