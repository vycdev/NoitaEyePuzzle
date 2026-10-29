# Reproduce the stopped step88 study

Use the delivered commit, Python 3.12 and Node. No new packages are needed.
The existing owner venv is `/Users/vycdev/eyeloop/venv/bin/python`; this session's
shell did not expose a bare `python`, so all commands use the absolute path.
All nine exact public books must exist at the paths/hashes in PROTOCOL.json.
The imported source loader checks those hashes. No scratch or Eye file is
needed for the delivered result. No historical source/receipt/code is edited.

The frozen protocol SHA is
`fe5f07b0f67370e041948ec03d4763901c2df4662be4f185757253d84dc16e45`.
Arm E is the exact imported zero-substitution adapter, varying only mandatory
fork letters. The allocation is `OLD.balanced(88000000,32)`; each returned
trial is followed by jobs in the order `full,T_v2,m16`, with key_trial=trial,
arm=E,stage=pilot. There are 96 packets, 16 English and 16 Finnish per law.

The one-time original stage commands were:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_robust_null_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_robust_null_20261029.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_robust_null_20261029.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_robust_null_20261029.py validate
```

The pilot gate fails, so **do not run references or eye**. The historical
controller has a fixed start/cap and intentionally expires; do not rerun its
freeze over old receipts. To replay the actual result at a later time without
overwriting historical outputs, run this from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import sys, json, hashlib, subprocess, time
from pathlib import Path
sys.path.insert(0, 'scripts')
import s2_robust_null_20261029 as S
S.verify()  # delivered source, protocol, public-book and historical pins
out = S.GEN / ('reproduce_' + str(time.time_ns()))
out.mkdir(parents=True)
for name in ('tmp','cache'):
    (out/name).mkdir()
jobs = [dict(law=law, trial=t, key_trial=t, arm='E', stage='pilot')
        for t in S.OLD.balanced(88000000,32)
        for law in ['full','T_v2','m16']]
src, dst = out/'jobs.json', out/'packets.jsonl'
src.write_text(json.dumps(jobs))
env = dict(os.environ, TMPDIR=str(out/'tmp'), XDG_CACHE_HOME=str(out/'cache'),
           NOITA_DATA_ROOT=str(S.ROOT), PYTHONDONTWRITEBYTECODE='1')
subprocess.run(S.NODE + [str(S.ROOT/'scripts/s2_robust_null_20261029.cjs'),
               'batch', str(src), str(dst), str(time.time()+600)],
               env=env, cwd=S.ROOT, timeout=600, check=True)
blob = dst.read_bytes()
assert len(blob) == 813646
assert hashlib.sha256(blob).hexdigest() == \
    'efe8df9e1bb85a846d5854e7fc18a3e86d1919360dffcd42b718f7231dd90b0d'
rows = [json.loads(x) for x in blob.splitlines()]
for row in rows:
    assert S.independent(row['S']) == row['values']
v = {law: sorted(p['values']['S2'] for p in rows if p['law']==law)
     for law in ['full','T_v2','m16']}
assert v['full'][30] == 20 and v['T_v2'][30] == 59
assert sum(x>20 for x in v['m16']) == 32
print('PASS: 96 byte-identical packets; binding gate FAIL; no Eye access')
PY
```

This uses one controller and one single-thread Node child, with local caches,
and every child is awaited. It performs only same-seed synthetic validation.
The packet generator always decodes all nine messages and checks zero adjacent
doubles before writing. The standalone command verifies all saved statistic
fields independently, including the two predeclared window/pair variants.

The original ORACLES.json additionally calls the unchanged step86 hand
oracles and regenerates 16 historical PilotB packets from their original seeds.
That optional oracle replay requires the original ignored step83
`results/map_continuity_20261029/generated/A_packets.jsonl` and the four step86
`results/post_divergence_returns_20261029/generated/B_{A,B,C,D}_packets.jsonl`
files. They were present and read-only in this run. If unavailable, report the
missing oracle inputs; the 96-packet standalone pilot replay above needs none
of those arrays. The existing step83/step86 reproduction notes describe their
historical seed reconstructions. Do not write or regenerate anything inside
their historical output directories as part of this task.

The original full pilot byte replay is recorded in SEED_REPLAY.json. The
requested two-reference-file replay and independent Eye replay are NOT_RUN
because the binding pilot prevents creating references or reading the Eye.

Delivery commands after lane1 ledger/map integration:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node --single-threaded --v8-pool-size=1 tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_robust_null_20261029.py manifest
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

Run the artifact-budget command after staging. Final Git delivery remains
charged to the same original three-hour cap. No scientific rerun is authorized
by this reproduction document.
