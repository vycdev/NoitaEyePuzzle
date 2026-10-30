# Step599 reproduction and expected stop

This run ends FAILED_CONTROL before the power pilot. Reproduction must preserve
that result. No new experimental groups, retuning or main run are authorized by
these instructions. Do not execute `deliver599.py` against a live shared ledger;
it is a historical one-shot administrative writer.

Use `/Users/vycdev/eyeloop/venv/bin/python`, one worker, all numerical pools=1,
PYTHONDONTWRITEBYTECODE=1, and Node `--single-threaded --v8-pool-size=1`.
The inherited nice priority must be at least10. Inputs are exactly the65 entries
in INPUTS.json; no Eye file is required or permitted. Copied code is tracked
under vendor/. Public text copies are ignored at generated/public/<original
path>. To restore missing public copies, copy the exact original pinned files
named by INPUTS.copies and verify SHA256 before use. This run found all present.
No historical generated carrier, private fixture or other lane output is needed.

On a clean reconstruction checkout, create generated/tmp and generated/cache,
restore public copies, then run sequentially:

```sh
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
/Users/vycdev/eyeloop/venv/bin/python results/marathon32_structural_no_double_20261030/controls599.py
/Users/vycdev/eyeloop/venv/bin/python results/marathon32_structural_no_double_20261030/finalizer599.py
```

The first command reproduces85,932word/688,296character encoder checks,
15,288settling paths/45,864ticks, and seven full originals plus seven own nulls.
The second command is EXPECTED to raise AssertionError at its serialized-summary
comparison for SND_0_DOUBLES_KILL. Sorted JSON changes only table row order.
This is the recorded failure, not a reason to edit the frozen renderer here.
Pilot and main remain NOT_RUN_RULE_STOP; no experimental estimates exist.

The historical clock start is fixed08:23:17Z; for a later reconstruction, use a
separate checkout, explicitly record a new reconstruction clock/deadline, and
preserve seeds/settings/old receipts. The local worker itself can replay without
changing the historical common clock: pass a future epoch deadline to
worker599.cjs with the saved jobs JSON and a NEW output path. One full control
job per original id uses trial599000000 and stage`control`, in order K0,
LF4_TC6,QT_TC6_3,SND_0,WEAVE_2,BRIDGE_2,LIFT_2. Each emits its own null.
All14packets must hash to the pinned PHYSICAL_CONTROLS packet stream.

`replay599.py` is the delivery-only verifier and refuses an existing
 generated/delivery_replay directory. It authenticates65original/copied input
pins, regenerates14carriers byte-for-byte, independently re-encrypts/decodes
7,189characters, recomputes science rows, and confirms the expected finalizer
failure with identical sorted table lines. This is deterministic reconstruction,
not fresh power evidence or a passed finalizer.

The first failed aggregation code/log/carriers are preserved ignored under
 generated/failed_control and pinned by GENERATED_MANIFEST. CONTROL_FIX records
the only two changed Stage1 files and the exact tuple-key replacement error;
the stage1 seal remains historical, not silently updated. To reconstruct the
first aggregation failure from the final study, expand its two `v['E1W1_mask']`
aggregate lookups to the tuple shown in CONTROL_FIX/failed log; this reproduces
the KeyError. No source/key/rule changes accompanied its one allowed repair.

Forecast preparation is a distinct isolated-fork mathematical surrogate, not
TB3 source tuning. FORECAST_PLAN predates forecast599.cjs; PREDICTIONS pins the
12family/delay rows. The chosen full-size arms and both later stop rules are
in PROTOCOL and STAGE1_FREEZE. MENU and THEORY were complete before full-size
controls. Source/detectors/graph counters/nulls are copied shared dependencies,
not external independent replications; null mixing is unverified.
