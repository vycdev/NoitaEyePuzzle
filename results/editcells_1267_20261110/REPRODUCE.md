# Reproduce EDITCELLS1267

Use `/Users/vycdev/eyeloop/venv/bin/python` from the repository root. The original
charged UTC/awake start is 2026-11-10T17:56:52Z and the cap is 10,800 seconds.
For a later full rerun, copy into a new owned namespace and choose its own
start; do not overwrite the historical receipts. At most two task worker
processes/threads were used; the exact SAT and native oracle are single-thread.
Python3.12, python-sat, OR-Tools and clang++17 are the dependencies.

Serial reference workflow:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/ec1267_setup.py
/Users/vycdev/eyeloop/venv/bin/python scripts/ec1267_plants.py
/Users/vycdev/eyeloop/venv/bin/python scripts/ec1267_eye.py
/Users/vycdev/eyeloop/venv/bin/python scripts/ec1267_placement.py
/Users/vycdev/eyeloop/venv/bin/python scripts/ec1267_handoff.py
/Users/vycdev/eyeloop/venv/bin/python scripts/ec1267_replay.py
```

The actual placement pilot was staged as `freeze(); pilot(plan,tags=('S3',))`,
then `pilot(read(R/'PLACEMENT_PLAN.json'),tags=('U',)); main(plan,summaries)`.
Both layouts failed their frozen pilot rule, so no main controls or placement
p-values were produced. The nominal main seed annotation in the plan is unused;
the authoritative implemented (unused) main seed is the packet formula
`1267200000+3000000+layout/language/arm/index offsets`. No main outcome depends
on that metadata discrepancy.

PINS authenticates the 1251 files at e993ae0e5 and 1257 files at 8e6478134.
The native source is an owned copy of 1257 with only its exported function
renamed. Only pure definitions are loaded from the old Python checker; its
historical clock and filesystem setup are never imported. STAGE0 checks both
old witnesses with native, original Python and independent flood-fill closure.

The two public control sources are [The Rivals](https://www.gutenberg.org/ebooks/24761)
and [Laivan kannella](https://www.gutenberg.org/ebooks/72711). SOURCES records
exact raw/normalized hashes. Downloads, normalization, source offsets, physical
edit draws and C0nd key seeds are reproducible from ec1267_plants/placement.
Finnish diacritics are transliterated to A27; all exact candidate/background
equalities are imposed simultaneously. Control edits avoid fixed background
endpoints; no detector or score selects/resamples their locations. The Eye
optimization itself permits every candidate-window endpoint. These are fresh
draws/downloads, not a blind unused-book claim or a natural-copy source law.

PROOF files store sufficient native supports as fixed-width, little-endian
atom bitsets in base64. Atom order is original stable window ID, then offset;
each support maps to the union of its physical endpoints in the SAT clause.
EYE files list every saved optimum; REPAIRED_CONTRACT also supplies the complete
selected branch, explicit runs, implied runs, partial maps and equalities.
Regenerate the ignored native library with ec1267_setup or ec1267_longjob.

The optional long job resumes `scripts/ec1267_longjob.py --resume` under
`results/editcells_1267/generated/`, with atomic CHECKPOINT.json/PROGRESS.json
updates every30 seconds and RESULT.json only upon full enumeration. It reads
LONGJOB_WORKERS and uses one worker within the one/two-worker allowance.
`ec1267_resume_check.py` interrupts only its own child and checks restart
preservation/blocking of finished optimal sets. It writes only task-owned bulk.

A checkpoint-only resumability extension was added during the original Eye
enumeration; its running process retained the prior in-memory implementation.
The constraint, cardinality and support algorithms did not change. All6 tiny
and20 physical plant controls were rerun against the final model, followed by
compact-certificate replay. No other task code or historical receipt was edited.
