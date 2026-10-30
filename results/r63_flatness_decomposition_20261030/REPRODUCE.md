# Step 665 reproduction

Use a fresh owned copy of this result directory, an empty `generated/`, one
worker and one numerical thread, Python `/Users/vycdev/eyeloop/venv/bin/python`
and `PYTHONDONTWRITEBYTECODE=1`. Do not overwrite these results or the lane 1
inputs. Set `START` in the copy of `engine665.py` to the new UTC start; preserve
all statistical rules and seed. Set `MAIN` to the read-only named step-644 bulk.
Authenticate its three files against the step-644 generated manifest, and verify
`worker621.cjs`, `reused611/`, and `reducers644.py` against commit 5e91fa8c.
Create `generated/replay/`, copy the committed step-644 `worker621.cjs` and
`reused611/` there, and copy the nine manifest-authenticated step-644 public
sources under `generated/replay/public/`. Create `generated/tmp/` and
`generated/cache/`. The historical worker's path guard requires its jobs inside
`generated/replay/`. All writes stay in the reproduction directory.

Run these sequentially from the repository root (replace `D` with the copied
result path):

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/engine665.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/replay665.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/engine665.py census
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/consumer665.py D/generated/contributions.jsonl D/generated/summary 2000
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/validate665.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/term_audit665.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/mutants665.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python D/consumer665.py D/generated/contributions.jsonl D/generated/complete_rebuild 2000
```

The current consumer includes the later reporting extension. Compare its
`SUMMARY.json`, `TABLES.md`, and `DETAILS.md` byte-for-byte between two empty
output directories. `validate665.py` selects and saves 16 IDs before physical
replay, independently recounts all histograms and b, regenerates eight blocks,
and compares producer values only after the first summary exists. Its empty
rebuild expects the `summary` directory named above. In this historical run,
the first consumer lacked the 36 separate cross terms and 83 ordered absolute
label values; after the census it was expanded, and its complete report was
rebuilt again. Supplemental writer mutants were also run after census; do not
misrepresent them as pre-census checks. `SUMMARY.json` omits full witnesses for
compactness; `MEDIAN_WITNESSES.json` carries both own-corner witnesses, and the
ignored full summary contains witnesses for every displayed stratum.
