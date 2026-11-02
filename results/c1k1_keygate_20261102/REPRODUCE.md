# Reproduction and retained outputs

All scripts are owned step930 copies/new implementations. Python3.12, numpy and clang++ suffice; no install was needed. Numerical thread environment variables and TMPDIR/cache are set to this task's generated directory. Build commands are recorded in BUILD.json and STAGE4_BUILD.json. Exact927/917 pins, gate code/binary/model pins and package pins are committed.

Stage sequence in this original run:

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_replay.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_screen.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_run.py build
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_run.py controls
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_run.py cost
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_verify.py PILOT
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_run.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_run.py gate
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_keygate930_verify.py GATE
/Users/vycdev/eyeloop/venv/bin/python -B scripts/c1k1_eye_run930.py --stand-in
```

Do not rerun those generation/recording entry points over sealed files. They intentionally enforce this step's original deadline; a later new study needs its own owned paths, start and frozen protocol. Source texts were copied from927 before replay, with normalized hashes verified against its committed SOURCES receipt. Four gate books were downloaded/normalized before the gate freeze; GATE_SOURCES.json pins URLs and bytes. Equations, normalization, exact word-window seams, seeds and null algorithm are in the frozen code and gate document. Missing ignored public sources can be fetched and normalized with the copied source module's `fetch` function; authenticate their committed hashes before use.

To replay the retained **synthetic ciphertext-only searches**, without changing any receipt or invoking the old clock/generation entry points:

```python
# Run with PYTHONPATH=scripts and python -B, from this repository.
from c1k1_keygate930_common import R,G,read,digest,sha
from c1k1_keygate930_run import solve
from c1k1_eye_run930 import verify_freeze
verify_freeze()
seal=read(R/'OUTPUT_SEAL.json')
for row in seal['rows']:
    label=row['label']
    old=read(G/'outputs'/f'{label}.json')
    new=solve(read(G/'inputs'/f'{label}.json'))
    assert new['status']=='EXHAUSTIVE'
    keytext=lambda r:{(tuple(c['key']),digest(c['plaintext'])) for c in r['candidates']}
    assert keytext(old)==keytext(new)
    assert old['accepted_indices']==new['accepted_indices']
    assert old['selected']==new['selected']
    assert old['stats']==new['stats']
    print(label,new['seconds'],len(new['accepted_indices']))
```

The retained native/recount binaries are ignored and platform-specific. If absent, compile the recorded commands into a fresh owned reproduction copy and preserve original receipts; newly compiled binary bytes may differ across toolchains. The independent verifier source imports no production module. Its `native_recount`, `word_model`, `features` and `encode` helpers can replay authenticated retained arrays without invoking the old deadline-bearing `main`.

GENERATED_MANIFEST.json authenticates162ignored files, including all complete inputs/answers/outputs, provenance, cost partitions, both package revision tests and binaries. It does not include private data or Eye arrays. The actual Eye runner has no default input path and was never invoked with `--input` here; a later authorized task must supply explicitly framed arrays and use the frozen package.
