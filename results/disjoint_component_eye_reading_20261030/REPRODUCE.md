# Reproduce step638 without another Eye reading

Use one serial worker on the owner Mac. Python is always
`/Users/vycdev/eyeloop/venv/bin/python`; Node uses `--single-threaded
--v8-pool-size=1`. The scripts set numerical pools and UV_THREADPOOL_SIZE to1,
EDIT_NAMESPACE=523000000, NOITA_DATA_ROOT to this repository, and task-local
TMPDIR/cache paths. The scientific orchestrator also uses os.nice(5).

From the repository root, rebuild every descriptive table, component histogram,
eight-fold gate, final verdict, and Markdown from committed per-arm rows and
saved Eye **counts**, with zero target/material reads:

```
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/reproduce638.py
```

MAIN_ROWS.json is a relative symlink to ignored bulk to keep every results blob
under1MiB. Its complete contents are committed across ROWS_<arm>.json; the
ordered MAIN_ROW_INDEX.json reconstructs exactly the original aggregate bytes
and SHA256. Restore the aggregate for historical clock-bound helpers if needed:

```
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/reproduce638.py --restore-bulk-index
```

Regenerate the eight balanced seed-replay blocks into a new empty owned folder,
and compare all88 regenerated rows plus independent physical re-encryption and
decode (90,376 characters), without target access:

```
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/reproduce638.py --seed-replay
```

This is deterministic replay, with no freshness or additional inferential credit.
Public books and all dependency hashes are in INPUTS.json. Copies of source,
codecs, native prototypes and physical encoders are local; FAMILY.json is an
ignored-bulk symlink to546’s exact frozen family. If that copied bulk is absent,
copy only results/intransitive_block_orbit_test_20261030/generated/FAMILY.json
from the original lane3 retained bulk after checking the pinned hash; the
original546 setup546.py also defines its complete deterministic construction.
Do not write to another clone.

The original synthetic commands were, in order:

```
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/run638.py setup
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/run638.py controls
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/run638.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/run638.py main
/Users/vycdev/eyeloop/venv/bin/python results/disjoint_component_eye_reading_20261030/run638.py replay
```

Stage1 source copying/authentication and the final pre-pilot code-closure freeze
are recorded in INPUTS.json, PREPARATION_FREEZE.json and FREEZE.json. Controls
were rerun unchanged after the final code closure and before any pilot packet.
These historical helpers enforce the original UTC cap and exclusive output
files. For later packet regeneration, construct jobs using balanced(base,n) in
run638.py and invoke worker638.cjs with a future operational deadline. Source
and key seeds depend on the recorded trial, not that operational deadline:
pilot638000000+ with32 DICE24/K0 pairs; main638100000+ with256 pairs and the
first128 source groups for each reference arm. The retained generated jobs and
GENERATED_MANIFEST.json specify exact jobs/packet paths and hashes.

The exact scientific Stage5 command was final638.py eye, executed once after
the PASS gate and seal; **do not rerun it**. EYE_STARTED.json is the exclusive
invocation marker. It opened data/derived/messages.json once with no raw hash,
checked A/counts before computing B/F once, and sealed only the resulting
counts in EYE.json. The retained target packet is intentionally excluded from
the generated hash manifest and all reproduction paths.

Stage6 used theory638.py once after the target reading; it reads only synthetic
main packets. It checks the exact source-path decomposition and exhaustive
small product identities. THEORY_COMPARISON.json also shows the explicitly
counterfactual uniform-common-suffix shortcut, which the actual source does
not satisfy. It has no gate or inferential role.

Delivery used deliver638.py and reproduce638.py. One additional histogram
canonicalization failure and its one permitted serialization logic fix are
preserved in DELIVERY_REBUILD_CORRECTION.json. Numerical values, all frozen
scientific code and the Eye result remained identical. No second logic fault
occurred. All actual-input uses were statistics only: no key fit, decoding,
readability search, recovery-gate credit or key-bit reduction.
