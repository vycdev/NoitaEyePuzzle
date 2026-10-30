# Step 492 replay

Python 3.12, Node and the nine public books at the exact pinned paths in INPUT_CLOSURE.json are required. Scientific helpers are task-local; the books alone come from `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`. Check all hashes in FREEZE.json and all nine book pins before replay. INHERITED_TOYS.json is pinned by the step475 generated manifest SHA-256 `edc1fc0b5c489c8f6867cd18adf2a6694c016d0eb873d96094b76fd2c7b82e78`.

Use an empty task-local `generated/`, make its `tmp/` and `cache/`, and copy INHERITED_TOYS.json to generated/inherited_toys.json. Set numerical pool variables to one and PYTHONDONTWRITEBYTECODE=1. Run `node --single-threaded --v8-pool-size=1 controls492.cjs generated/inherited_toys.json`, and `toy_audit492.py` with `/Users/vycdev/eyeloop/venv/bin/python`. The original driver's fixed historical START enforces the original cap and is not appropriate for a later replay. For a clock-only replay, run this from the repository root with that Python; it changes the clock in memory only:

```python
import datetime as dt, json, sys
from pathlib import Path
D=Path('results/hash8_fixed_window_screen_20261030').resolve()
sys.path.insert(0,str(D))
import screen492 as S
S.START=dt.datetime.now(dt.timezone.utc)
f=json.loads((D/'FREEZE.json').read_text())
q,s,z,t=S.stage('instrument',f['instrument'])
S.rehearsal(q,s,f['instrument'])
S.instrument(q,s,D/'generated/instrument')
q,s,z,t=S.stage('pilot',f['pilot'])
assert t*16+900 < S.clock('replay_pilot_gate')
S.stage('main',f['main'])
S.stage('rebuild',f['main'])
for n in ('jobs.json','packets.jsonl','scores.jsonl','summary.json','paired.json'):
    assert (D/'generated/main'/n).read_bytes()==(D/'generated/rebuild'/n).read_bytes()
```

The driver uses exclusive packet creation and will not overwrite an existing generated stage directory. Seeds, packets, score rows and tables are deterministic; timing and receipt timestamps differ. `extra_descriptive492.py` accepts a scores JSONL and an output JSON path; run it on both main and rebuilt scores and compare output bytes to reconstruct the supplemental descriptive table. The measurement route and original paired tables were fixed before pilot. Supplemental rows were added after sealing, without inferential testing or gate changes. Never import historical 475 drivers or delivery scripts.
