# Reproduction

Python3.12.15 in `/Users/vycdev/eyeloop/venv`, scipy/numpy, Apple clang++17-compatible
C++17 and Node are sufficient. No install or public download was necessary.
All computational work is serial. BLAS/OMP/VecLib/Node pools are constrained to
one; a single Node key-factory child runs only while its Python controller waits.

The source copies and SHA256 pins are in PINS.json. MAPW_SIDES.json cites
committed code lines. INVENTORY.json pins saved synthetic911 inputs, public
study books, Morris2565 and the supplied framing protocol. Native discovery,
source observer and inverse were compiled from these exact copies. The initial
forecast freeze is commit03ba3ab3; the powered regrade freeze is commit24660b92.
FREEZE.json records full hashes. These are original local seal IDs; a later shared-main rebase can change the published commit IDs without changing the sealed bytes. No validation or main seed was used before its
corresponding freeze.

Original stage commands, run from the repository root:

```
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/build914.py
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/inventory914.py
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/derive914.py
# Commit TRANSPORT.md and forecast implementation before validation.
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/validate914.py
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/regrade914.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/regrade914.py power
# Commit POWER.md and the main implementation before confirmation.
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/regrade914.py main
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/recount914.py
```

These commands refuse to overwrite existing cohort directories. To regenerate
without touching the original receipts, use:

```
/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/reproduce914.py --execute
```

The helper verifies the exact allowlisted inputs, copies code into a new
`results/map_transport_20261102_replay_TIMESTAMP/` sibling, resets only that
copy's execution clock, recompiles, and repeats the original seeds. It uses the
original committed forecast hash. It never writes another clone. The source
function bodies are unchanged; the execution adapter changes seed addresses
and paths only. No stage measures, forecasts or fits any actual Eye input.

Seeds: common seed = SHA256(`914|` + supplied tag); I_ARC's inherited key
namespace is retained inside that fresh outer namespace. Source894 has the
explicit914/894 namespace in engine914.py. C1/G3L retain their892 namespace
function with new914 stage strings; the909 factorial retains the exact906
renderer and tree/depth transport with new914 strings. Pilot and main namespaces
are disjoint. Rows store key, plaintext, ciphertext, frontiers, raw discovered
windows, both map metrics, return metrics and joint flags. Original source/null
objects and Node job/base/audit receipts sit beside them in ignored generated/.
GENERATED_MANIFEST.json pins bulk sizes/hashes and regeneration commands.

Scientific scope: conditional synthetic source/key mixture, with repeated use of
pinned books. Packet Clopper-Pearson intervals describe that mixture, not an
independent population of books. Passage intervals are descriptive because
passages cluster within packets. K_N1, Finnish and topology contrasts are
report-only. Forecast failure does not block the independently measured regrade.
