# Reproduce the P32 practice gate

Use macOS arm64, Apple clang 21 and the repository's Python 3.12 puzzle environment. `BUILD.json` pins the source, rebuilt binary, language tables and four public book copies. `PROTOCOL.json` pins the generator, data and scoring rules. The two-mover generator is the same one used for step 2084. Its book metadata and synthetic geometry come from step 2068. Step 2095 supplies the frozen source and eight opened confirmation packets. The sibling lane 1 checkout supplies the byte-identical step 2084 race include.

The initial build and replay can be repeated in a separate checkout with an empty step 2098 output directory. Use the current UTC start for the repeat.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
python -B scripts/rg2098_run.py "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
```

`python -B scripts/rg2098_gate.py` draws a new P32 batch after that check. This controller publishes its protocol and input commitment to `origin/main` before running any gate case. Use the retained packets for replaying the recorded batch. CPU-clocked epochs can change the proposal sequence on repeat.

The recorded P32 draw can be regenerated without running its reader. In the following check, the evaluator root was released only after the output seal. Setting a new local awake allowance for generation does not change a drawn packet. The historic awake deadline is packed into the wire to match its original hash.

```sh
PYTHONPATH=scripts python -B - <<'PY'
from rg2098_gate import INPUT_SEAL, draw_cases, digest, pack, wire_hash
from rg2098_run import BULK, CPU, OUT, awake, read

root = read(BULK / 'evaluator/root.json')
manifest = read(INPUT_SEAL)
assert digest(root) == manifest['evaluator_root_sha256']
rows = draw_cases(root, awake() + 900)
assert list(rows) == manifest['order']
deadline = read(OUT / 'STAGE2_START.json')['deadline_awake_s']
for tag, row in rows.items():
    wire = pack(row['case'], 5, row['search_seed'], CPU, deadline, row['hints'])
    assert digest(row) == manifest['packets'][tag]['evaluator_sha256']
    assert wire_hash(wire) == manifest['packets'][tag]['wire_sha256']
print(f'Verified {len(rows)} P32 packets')
PY
```

For an individual repeat, copy the retained `.in` wire to a fresh ignored directory and replace the absolute awake deadline in its header with a future `time.clock_gettime(time.CLOCK_UPTIME_RAW)` value. Run `generated/rf2095-v1` with `generated/assets/en.lm` and `generated/assets/fi.lm` as its two arguments and feed the wire on stdin. Mode 5 supplies both sites. Mode 6 supplies the space site and runs the frozen 64-site race. Mode 3 checks a supplied key. The solver sees only these wires and the two language tables. The evaluator keeps the root and answers in memory until the whole P32 output seal is written. This is procedural separation within one executor.
