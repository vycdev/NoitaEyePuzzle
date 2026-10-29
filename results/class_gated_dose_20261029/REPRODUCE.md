# Reproduction at the pinned repository path

Use `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12) and Node 24. No new
packages are required. All numerical environment variables are set to one in
`common.py`; Node uses `--single-threaded --v8-pool-size=1`. Only one computational
worker runs at a time. The own-process nice request was denied by the sandbox;
the study inherited its priority. Do not change system settings to work around it.

`SOURCE_PRIOR.json` contains complete normalized-book letter counts and ranks.
The book paths and SHA256 values in `BOOK_PINS.json` match step317. Gates depend
on these public full-book counts, not on any sampled source packet. `freeze.py`
deterministically regenerates the residue optimization, gate lists and protocol;
its timestamped seals should be written to a separate audit location when
reproducing, rather than overwriting historical seals.
`prior.cjs` regenerates the complete count/rank prior from those pinned books;
its post-screen replay matched exactly, without altering any gate.

The original commands, in order, were:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/class_gated_dose_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/class_gated_dose_20261029/stage0.py
/Users/vycdev/eyeloop/venv/bin/python results/class_gated_dose_20261029/study.py
/Users/vycdev/eyeloop/venv/bin/python results/class_gated_dose_20261029/audit.py
/Users/vycdev/eyeloop/venv/bin/python results/class_gated_dose_20261029/report.py
```

The first covariance attempt is preserved as `generated/covariance.log` and the
original driver as `generated/theory_check_initial.cjs`. The amended seal records
why the LF4 reference no longer causes a candidate-gate exception; its covariance
failures are retained. Successful toy logs have `_complete` in their names.
Do not rerun commands that open historical output streams with exclusive create.

To regenerate all screen packets at this checkout without overwriting receipts,
choose a new output tag and run the following once. This constructs exactly the
same sixteen balanced groups and 176 original/null pairs. It does not draw a
pilot or main cohort. The two already recorded screen streams were byte-identical.

```sh
cd results/class_gated_dose_20261029
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from study import *
pins()
trials = balanced(328000000, 16)
jobs = [dict(id=a, trial=t, stage='screen', control=False, make_null=True)
        for t in trials for a in ARMS]
qs = node(jobs, 'screen_regeneration_1', 2400)
expected = read('SCREEN_CLOSED_SEAL.json')['pins']
got = pin(GEN/'screen_regeneration_1_packets.jsonl')
assert (got['sha256'], got['bytes']) == (expected[0]['sha256'], expected[0]['bytes'])
scores = ''.join(json.dumps(clean(score(q)), separators=(',', ':'))+'\n' for q in qs)
dst = GEN/'screen_regeneration_1_scores.jsonl'
dst.write_text(scores)
got = pin(dst)
assert (got['sha256'], got['bytes']) == (expected[1]['sha256'], expected[1]['bytes'])
print('PASS: exact packets and serialized scores')
PY
```

The source generator keeps EDIT_NAMESPACE 271000000 and the same TC8 key-prior
construction as step317. `SCREEN_PROTOCOL.json` gives the exact realized IDs.
`STUDY_SEAL.json` pins the producer, scorer, independent physical verifier,
public books and inherited helper closure before the first packet draw.
`SCREEN_CLOSED_SEAL.json` closes packet and score streams before aggregation.
`GENERATED_MANIFEST.json` records ignored bulk paths, byte counts and SHA256s.

`study.py` implements the conditional pilot/main, exact paired tests, Holm
correction, projected power and real serialized-pilot finalizer rehearsal.
Selection was empty. These conditional stages were not run, and no primary
p-value or actual-input recovery credit exists.
