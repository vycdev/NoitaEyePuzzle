# Step172 reproduction

Use the committed frozen `run.py`, `counters.py`, `detector.cjs`, FROZEN.json,
SELECTOR.json, INPUT_PINS.json, PREPARATION.json and CAPABILITY.json. Runtime was
system Python3.9.6 and Node; only standard libraries were used. Python3.12.15 is
also installed in `/Users/vycdev/eyeloop/venv/bin/python`, and is used for the
repository map/budget scripts. No package install, numerical library or source
factory is needed. Node runs `--single-threaded --v8-pool-size=1`; numerical pool
environment variables are1. Source-clone cache access is blocked by the audit hook.

The exact immutable input paths/sizes/SHA256 are in INPUT_PINS.json. They are
saved original packets/scores, not regenerated new plants. On a different machine,
restore those exact originals at their named paths before replay. Missing originals
cannot be replaced with fresh source/key draws for this saved-only task. No RNG,
seed draw, fitting, hypothesis-test menu or readability search occurs. Trial IDs,
source/control/phase/language identities are in COHORT_INVENTORY.json and ignored
ROW_INVENTORY.json. SELECTOR.json pins every preparation/timing/additional packet.

Original execution, in order, before its fixed deadline:

```
python3 -B results/canonical_saved_card_census_20261029/run.py prepare
python3 -B results/canonical_saved_card_census_20261029/run.py freeze
nice -n 10 python3 -B results/canonical_saved_card_census_20261029/run.py capability
python3 -B results/canonical_saved_card_census_20261029/run.py census
python3 -B results/canonical_saved_card_census_20261029/run.py validate
python3 -B results/canonical_saved_card_census_20261029/run.py finalize
```

The nice attempt returned EPERM; worker continued at inherited priority. A later
reproduction should preserve the original seals and receipts. To repeat only the
numeric census/validation at a later date, from this exact frozen revision and
with original CAPABILITY/PREPARATION/FROZEN receipts restored, reset only the
in-memory clock anchor (no source edits or settings changes):

```
python3 -B - <<'PY'
import sys, datetime
sys.path.insert(0, 'results/canonical_saved_card_census_20261029')
import run
run.START = datetime.datetime.now(datetime.timezone.utc)
run.census()
run.validate()
run.finalizer()
PY
```

This appends replay clocks and regenerates census/validation outputs; archive the
original compact receipts first. It does not reproduce the original timing gate or
claim a new seal/independent cohort. Never refreeze over the original protocol.

Ledger fold (fixed start inventory, pending bytes unchanged):

```
python3 -B results/canonical_saved_card_census_20261029/fold.py
python3 -B results/canonical_saved_card_census_20261029/fold.py
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

The second fold is a no-op assertion, with a separate FOLD_REPLAY receipt. The
first fold source/report publication snapshot was origin/main89f778df; no newly
arriving or172+ handoff is eligible. Ledger receipts retain raw content hashes,
publication commits, exact terminal report headers and the link-normalization rule.

Ignored generated bulk is enumerated by GENERATED_MANIFEST.json, including all
recount rows, independent detector IO, row provenance/reuse groups, rehearsal
exports and finalizer fixtures. It contains synthetic numeric arrays only; no
Eye arrays, historical answers or source corpora. JSON encodes missing as null and
infinity as the explicit string+Infinity. FAILURES.jsonl preserves prefreeze parse
and fixture failures. ACCESS_DEVIATION.json discloses the accidentally displayed
step173 note. Full access-scope compliance is never implied by a numeric PASS.
