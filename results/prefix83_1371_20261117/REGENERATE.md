# PREFIX83 regeneration

Use a disposable checkout of this source revision with the hash-pinned `generated/d83_1366` development bundle present and an empty `generated/p83_1371` directory. Retain the committed original receipt tree in its original checkout. The following commands create new timing receipts in the disposable checkout; capped search node counts may vary with scheduling. No fresh or Eye input is used.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PYTHON'
from scripts.p83_1371_run import *
for name in ('tmp','cache','inputs','outputs'):
    (G/name).mkdir(parents=True, exist_ok=True)
(G/'.gitignore').write_text('*\n')
R.mkdir(parents=True, exist_ok=True)
write(R/'START.json', dict(start_utc=utc(), start_awake=awake(),
    free_bytes=shutil.disk_usage(ROOT).free, hard_cap_seconds=14400,
    workers=2, threads_each=1))
stage0()
certify0()
stage1()
for plant in ('en75','fi75','null75'):
    timed([sys.executable,'-B',ROOT/'scripts/p83_1371_run.py',
           'verifyone','blank_'+plant,plant], 'replay_blank_'+plant,120)
stage2()
audit()
PYTHON
```

Dependencies, source/input SHA-256 pins and every seed are in PINS.json and BULK_MANIFEST.json. Stage0 includes compilation, exhaustive toy set comparison, both true-row/wrong-prefix oracles and two all-nine physical round trips. Final independent controls can be replayed with `python -B scripts/p83_1371_run.py replay0`; each distinct refill certificate is replayed by `verifyone TAG PLANT`, and each annealer endpoint by `endpoint TAG PLANT`. Use the timed() wrapper when launching these replays, as in the retained CHILDREN.jsonl ledger. The frozen 1360 threshold remains −2.46. The reported run is open development, not a fresh recovery gate.
