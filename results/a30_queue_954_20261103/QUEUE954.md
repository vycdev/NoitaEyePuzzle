# Step954 rolling checkpoint

Order: H3, H2, B3, T1, B2. The first four gates and Eye runs are complete.
B2's offline freeze and resume control are pushed; its forecast selects the slot.

|Rule|Gate|Eye|
|---|---|---|
|H3|A30_LEGAL_GATE_PASS, 4/4 exact, four empty nulls|EYE_EMPTY, four empty nulls|
|H2|A30_LEGAL_GATE_PASS, 4/4 exact, four empty nulls|EYE_EMPTY, four empty nulls|
|B3|A30_LEGAL_GATE_PASS, 4/4 exact, four empty nulls|EYE_EMPTY, four empty nulls|
|T1|A30_LEGAL_GATE_PASS, 4/4 exact, four empty nulls|EYE_EMPTY, four empty nulls|
|B2|Slot request prepared; not generated|Not started|

The slot job is `a30_queue_954_20261103`, running the rule-specific frozen
`a30q954_slot.py --rule B2 --resume`. Collect a finished job read-only through
`a30q954_handoff.py collect --rule B2`. Gate-base copying preserves all sealed
bytes; its absolute task-input strings are historical chunk metadata and are
not rewritten. Do not resume the copied completed gate as a new search.

M62 A30 is complete: K1/K2/R1/R2 are A30_LOOSE and stopped; D1/D2/D4 are
A30_TIGHT, GATE_PASSES (4/4 exact each), EYE_EMPTY. No Eye entry point may be
rerun. All own numerical workers stay stopped while the requested slot uses two.

This file is a rolling checkpoint and will be replaced by the final queue state.
