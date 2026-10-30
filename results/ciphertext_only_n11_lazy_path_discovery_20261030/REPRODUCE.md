# Reproduce step517

Run from `/Users/vycdev/code/NoitaEyePuzzle`. Use the existing venv interpreter
`/Users/vycdev/eyeloop/venv/bin/python`; login-shell PATH lacks `python` in this
sandbox, despite the environment description. Dependencies: Python3.12, OR-Tools
9.15.6755, clang++17-compatible compiler. All numerical thread environment limits
and TMPDIR are set by common517. No installation or download was needed.
The sandbox rejects os.nice(5), recorded in ENVIRONMENT.json; no other processes
or settings are changed. There is one computational worker at a time.

Historical476/463/425/349 trees and the precise lane5 archived349 binary in
SOURCE_MANIFEST are read-only dependencies. Do not use the step507 independent
catalogue path. No Eye/private input is a dependency. START/CLOCK record this
run's actual start; for a new reproduction write a NEW START with current UTC
and monotonic in a new output directory rather than rewriting this receipt.

```
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/regression517.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/controls517.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/render517.py --rehearse
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/campaign517.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/campaign517.py --probe
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/finalize517.py stall
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/render517.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_lazy_path_discovery_20261030/finalize517.py audit
```

Before controls, regenerate ENCODER.json and the initial model-size receipts by
running this after regression517 (in the same disposable output copy):

```python
import json, time
from encoder517 import Encoding
import common517 as c
c.clock('stage1_before')
rows = []
for tag in (425200002, 425200006):
    packet = json.loads((c.ROOT / f'generated/solver/packet{tag}.input.json').read_text())
    started = time.monotonic()
    model = Encoding(packet)
    assert not model.model.validate()
    target = c.ROOT / f'generated/solver/size{tag}.pbtxt'
    model.model.export_to_file(str(target))
    rows.append(dict(tag=tag, **model.size(), encoding_export_seconds=time.monotonic()-started,
                     bytes=target.stat().st_size))
c.save('ENCODER.json', dict(status='READY_FOR_EXHAUSTIVE_CONTROLS', N11_initial=rows,
    prior476_variables=13684, prior476_constraints=14896, prior476_elements=13026,
    checkpoint=c.clock('stage1_checkpoint')))
```

Run that block with the result directory on PYTHONPATH and `python -B`; it only
constructs/exports the frozen model, with no search or evaluator access.

The ignored smoke463000000 output is a
pre-freeze five-second one-class-capped development probe, not a tiny completion
or power observation. Its output is retained in GENERATED_MANIFEST.

regression517 rebuilds the unchanged v4 tiny reference harness, regenerates all
12 tiny cases463000000–011 and eight development packets425200000–007, compares
every recorded reference/output hash, and saves exact reference distributions.
controls517 imports476 methods read-only and replaces only fibre Encoding with
the all-observed-card inverse-path encoding. All12 tiny exact class sets,
weights, posteriors, all maximizing98% centres and completions must match.
Packets, candidate models, logs, references and evaluator answers are ignored,
with SHA256s and sizes in GENERATED_MANIFEST. No discovery worker imports answers.

The campaign freezes code/proof/protocol and rehearsed-report hashes before
running the two binding60s pilots. It automatically stops development/rung on
power failure. The optional paired300s probe is descriptive and cannot change
release gates. Four60s discovery seeds and one shared60s exact-fibre allocation
stay inside the fixed376s whole-pipeline cap for conditional development/rung.
Native solver wall time includes every presolve and restart. Whole cap also
includes startup, construction/export, refinement, physical replay and scoring.

For the compact stall and final audit use the last three commands. The lane1
`finalize517.py fold` command folds exact pending bodies and deletes only those
received handoff files; it is administrative and not part of solver reproduction.
The source/protocol seal does not include the post-result finalizer; it never
changes solver outputs or frozen code. Renderer code IS sealed and rehearsed.
