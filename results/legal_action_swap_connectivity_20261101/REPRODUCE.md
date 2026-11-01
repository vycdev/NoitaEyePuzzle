# Exact reproduction and evidence locations

Python3.12 standard library only; no packages, corpora, seeds or historical
ignored input. Run serially from repository root, through unchanged754
bootstrap. All output is confined to this task's ignored generated directory.
The archival driver refuses existing output directories and uses the unchanged
frozen constructor/inverse/observer/parser/C code. It was written for delivery
and NOT executed in this run; the eight additional reserves remain UNUSED.

The original one-shot controller commands, executed in order during the
historical clock window, were:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py controls
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py coldA
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py coldB
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py mutant1
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py mutant2
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py postpilot
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py mainA
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py mainB
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/run.py delivery
```

After the historical deadline, regenerate scientific streams into NEW absent
generated/reproduced subdirectories with these exact commands (one at a time):

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py coldA
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py coldB
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py mutant1
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py mutant2
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py mainA
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py mainB
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/legal_action_swap_connectivity_20261101/boot754.py results/legal_action_swap_connectivity_20261101/reproduce.py controls
```

Every full route compares the SHA256 AND size of all ten regenerated scientific
streams to its committed stage receipt AFTER producing its own output and C.
Their structural/semantic checks are the same consumer as the original run.
Original generated/coldA,coldB,mutant1,mutant2,mainA,mainB contain the complete
graph,path,physical,inverse,replay,observer,decision,report,parsed,C JSON, and
SEAL.json. generated/controls contains all27 structured control reports and
three retained parser failures. generated/logs retains all child stdout/stderr,
including the two failed PRE-FREEZE drafts and the interruption probe.

GENERATED_MANIFEST.json pins every original ignored file by full path,size,SHA256.
Administrative UTC/PID-bearing logs/seals are historical records, not a claim
that a later process reproduces those UTC/PIDs. Their original bytes remain
preserved. Scientific streams have no clock or PID fields and are byte exact.
No frozen worker/recipe/schema/proof was edited after49e88a12; the archival
driver adds no domain, seed, gate repair or new scientific run.
