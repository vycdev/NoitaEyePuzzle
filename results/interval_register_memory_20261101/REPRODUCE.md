# Regeneration and freeze

Only Python standard library is needed. No source data, network or native word
enumeration. Run from the repository with task-local TMPDIR/cache and one-thread
library variables. Use the unchanged absolute bootstrap for every worker:

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/interval_register_memory_20261101/runner824.py MODE
```

Modes, in order: rehearsal, controls, pilot_A, pilot_B, pilot_compare, main_A,
main_B, main_compare. Generated pilot/main directories must not exist; recreate
in a fresh checkout/storage rather than overwriting evidence. Runtime JSON and
compact receipt files are outputs; retain old attempts in an archived fresh
experiment namespace if regenerating. The manifest pins every complete bulk
semantic and report file by size/SHA256. Byte comparisons include all rows,
all exact matrices, rewards, tails, decisions and the actual report.

The independent worker never opens A's outputs during its physical build.
Both B seals precede a separate comparison process opening A. Consumer shares
only wire serialization/hash helpers and explicitly passed independent rows;
its summaries, parser and renderer are separately implemented. Control
mutations downstream of the encoder are integration controls, not claims of
testing all alternative encoders. Algebraic sensitivity is not population power.
