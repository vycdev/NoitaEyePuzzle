# Reproduction and preservation

Python 3.12 on Windows; Z3 solver 5.3.2.0; OR-Tools 9.15.6755 and NumPy 2.5.4. Packages were installed only in this task's ignored generated tree. The full dependency/cache manifest is ignored and committed by hash in GENERATED_MANIFEST.json. No global installation is needed.

Before any installation, compilation or research helper:

```powershell
$taskGen = Join-Path $PWD 'results/near_class_crib_feasibility_20261025/generated'
New-Item -ItemType Directory -Force -Path $taskGen,(Join-Path $taskGen 'tmp'),(Join-Path $taskGen 'pip-cache') | Out-Null
$env:TEMP = Join-Path $taskGen 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGen 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
# Only in a fresh dependency directory, never over the preserved installation:
python -m pip install --target (Join-Path $taskGen 'python') z3-solver==5.3.2.0 --disable-pip-version-check
python -m pip install --target (Join-Path $taskGen 'python-cp') ortools==9.15.6755 numpy==2.5.4 --disable-pip-version-check
```

The exact input prerequisites are the two corpus pins in INPUTS.json and two language-table pins in ORACLE_LANGUAGE_PROTOCOL.json. They contain public source text/models, not historical answers. Regeneration of those corpus/model assets is documented in the prior replication and recovery-gate reports. Do not substitute private fixtures, evaluator answers, or Eye data.

Existing SCOPE/INPUTS/SEAL/EVAL/checkpoint receipts are immutable. Do not rerun the original controller stages into this directory. The following creates a new ignored reproduction directory and regenerates the eight original packets with the exact declared seed, without touching any old receipt:

```powershell
@'
import json, os, random, subprocess, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
import near_class_crib_feasibility_20261025 as g
g.load_functions()
dest = g.GEN / 'reproduction_new'
dest.mkdir(exist_ok=False)  # choose a new name for each independent execution
for lang in ['en', 'fi']:
    corpus = g.corpus(lang)
    rng = random.Random(g.SEED + (lang == 'fi') * 100000)
    for i in range(4):
        ident = f'{lang}_{i+1:02}'
        plaintext = g.source(corpus, rng)
        key = g.key(rng, len(corpus['alphabet']))
        ciphertext = g.physical(key, plaintext)
        for kind in ['full', 'opening']:
            known = plaintext if kind == 'full' else [p[:n] for p,n in zip(plaintext,g.CRIBS)]
            packet = dest / f'{ident}_{kind}.json'
            g.put(packet, dict(n=83, a=len(corpus['alphabet']), ciphertext=ciphertext, known=known))
            # Known text is intentionally supplied only in the full diagnostic.
            # For partial recovery, use --mode latent; uf is the prefix filter.
            output = dest / f'{ident}_{kind}.out.json'
            mode = 'uf' if kind == 'full' else 'latent'
            seconds = 240 if kind == 'full' else 120
            subprocess.run([sys.executable, 'scripts/near_class_crib_solver_20261025.py',
                str(packet), str(output), '--mode', mode, '--seconds', str(seconds),
                '--seed', str(g.SEED % 1000000)], check=True)
            result = g.read(output)
            if result['status'] == 'SAT':
                candidate, stops = g.decode(result['key'], ciphertext)
                assert g.legal(result['key']) and g.physical(result['key'], candidate) == ciphertext
                assert [p[:len(q)] for p,q in zip(candidate,known)] == known
                print(ident, kind, 'exact plaintext', candidate == plaintext)
'@ | python -
```

Use a new four-hour measured-time authorization for a full rerun; the recorded budget is not automatically renewed. Solver-native time limits include construction and are checked against QueryUnbiasedInterruptTime, with small return overhead. A controller must also cap its own awake elapsed time and reset its temporary wake request on exit. Never use a wall-based watchdog across suspension.

The original execution stages were setup, generate, controls, batch, diagnostics; separate analysis stages witnesses, language, noise, replacementbench and falsefinish; the latentbatch; then audit sources/replay/preservation. Each writes exclusive receipts. The initial falsecribs loop's partial receipts are preserved; falsefinish is the bounded distinct-source continuation. The report explains the two sleep-interrupted cases and original/final source-hash distinction.

For exact original scientific assertions, the frozen source snapshot is committed by hash and audited in SCIENTIFIC_SOURCE_AUDIT.json. Current UF assertion strings match on both languages and full/opening inputs. Timing-dependent search trajectories need not match bit-for-bit. The source law, key/packet seed and finite witness counts are deterministic. The oracle-language input permutation seed is SEED+400; false-renaming seed is SEED+300; distinct Finnish source seed is SEED+900. All exact code is in the six task scripts.

No command here is a recovery gate or authorization to read the eyes. A future attack must pass a separately frozen, fresh exact-plaintext gate with matched nulls first, and this run expressly forbids Eye access regardless of diagnostic success.

Closeout commands:

```powershell
python scripts/build_research_map.py
node tests/test_research_map.cjs
# Stage only the task scripts, report, compact receipts, IDEAS, README and AGENTS.
python scripts/check_artifact_budget.py
git diff --cached --check
```
