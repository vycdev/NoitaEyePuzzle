# Reproduce step546

Run from this repository root with Node24 and Python3.12.15 (standard library
only for this task). All public source files and code dependencies are pinned
in INPUTS.json. No Eye, private fixture, game data, network or installation is
needed. The original pilot is stopped as NOT_SEPARABLE; do not run main or Eye.

Regenerate controls, all eight actual-name exporter branches, all40 pilot
groups, independently audited physical-deck graph/classification, summary,
report and exact power gate in a new empty ignored directory:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/intransitive_block_orbit_test_20261030/reconstruct546.py --output generated/reconstruction_fresh
```

Use a different unused output name for each replay. A reconstruction has a
new five-minute local deadline; it does not extend the historical run clock.
Node is single-threaded with V8 pool1; numerical/UV pools are1. Output must
stay below the owned generated/ directory. Helpers are awaited serially.

The tracked relative symlink FAMILY.json points to generated/FAMILY.json,
whose bulk tables are not committed. If absent, reconstruction rebuilds them
from setup546.family using the committed523 group builder. FAMILY_REBUILD.json
records a separate source-only rebuild whose bytes equal the historical file.
The source books are already available in the exact pinned locations; no
other clone was needed. The standalone reconstruction verifies against the
original frozen file hashes and committed pilot/report receipts.

Original sequence (historical fixed clock; do not rerun these in place):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/intransitive_block_orbit_test_20261030/setup546.py
/Users/vycdev/eyeloop/venv/bin/python -B results/intransitive_block_orbit_test_20261030/study546.py controls
# THEORY.md was then added and pinned before any pilot packet.
/Users/vycdev/eyeloop/venv/bin/python -B results/intransitive_block_orbit_test_20261030/study546.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/intransitive_block_orbit_test_20261030/audit546.py
/Users/vycdev/eyeloop/venv/bin/python -B results/intransitive_block_orbit_test_20261030/deliver546.py
```

CONTROL_PREPARATION_CORRECTION.json retains the pre-freeze exporter-order
correction; AUDIT_PREPARATION_CORRECTION.json retains the post-pilot IO-path
normalization correction. The frozen production code/settings and pilot
outputs are unchanged. Post-pilot audit/reconstruction/delivery scripts were
added after FREEZE and are not claimed to have been pre-packet controls.
The initial output directory and complete replays are preserved with hashes
and sizes in GENERATED_MANIFEST.json. Actual packet/score/report equality
is checked by contents, not merely an unverified stored digest.

The counters label an arrow "guaranteed" only when it has the frozen full
passage-start covariance witness. Other equal-input witnesses are separately
reported. Therefore the strict uncertified share is larger than the share
lacking any local equal-input witness; cross-block arrows are always
uncertified. Overlapping windows count as distinct supports in statistic b.
REPEATED_CROSS_EDGE_ANATOMY.json is descriptive post-pilot work and does not
change that definition or create a new power test.
