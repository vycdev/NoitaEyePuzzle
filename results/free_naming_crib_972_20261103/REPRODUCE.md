# Reproduction —972

Use `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12), numpy and clang++17.
One serial numerical worker; all native-library thread variables are1. Set the
working directory to this clone. Copy the fnc972 source suite to a new owned
output root and change only that copy's ROOT/R/G/START before reproducing;
do not overwrite the frozen receipts here. Never execute any earlier Eye
runner or open protected inputs.

Exact order: setup.py; assets.py; native.py; controls.py; pilot.py freeze;
pilot.py 0 27; batch.py; fullsmall.py; ladder_controls.py freeze before its companion calls;
ladder_controls.py run; classify.py; close.py branch (only if no1x tight cell);
recount.py; close.py docs. In the actual run the companion freeze was published
while the serial main pilot was still running; its later calls occur only after
the worker exits. Retain that order if auditing procedural timing.

All scripts are prefixed `scripts/fnc972_`. Regeneration uses the fixed seed
formula972100000+10000*rule_index+100*A+plant_index, with disjoint+1000 key,
+2000 menu selection and+3000+i structural seeds. Controls use972010000 and
972020000+100*rule_index+A. No actual Eye null seed was consumed; the future
schedule remains972900000+4j+i and would require a fresh passed gate/freeze.

PILOT_FREEZE binds the full source/budget/solver/menu inputs. ASSETS pins the
read-only lane2 menu and933 packet hash. Pilot normalized books can be copied
read-only from the exact969 lane3 files, or regenerated from their public
Gutenberg URLs using969's recorded START/END body extraction and retention of
the historical alphabet characters (lowercase, retain spaces without collapse).
Verify the committed normalized SHA hashes before generating any packet.
The 40-character source histories,37-character contextual isomorphs and18
34-character copies must pass before any solver call.

Time caps are30seconds per truth rung,5per wrong crib and10per structural
null, plus200million-node/16-witness limits. A cap is UNKNOWN, not empty;
witness-limit status is never exhaustion. PhaseA/PhaseB counters and per-body
depths are reporting only. The truth-only L rung is distinct from a longer-rung
certificate, which needs44 additional empty control calls under the frozen
companion definition. Its adaptive status is stated in the report.

The compact census files permit independent status, accuracy, seal, source and
physical re-encryption replay without invoking the recovery engine. Bulk inputs,
answers, outputs, books and binaries are ignored in generated/ and listed by
size and SHA in GENERATED_MANIFEST.json. Sealing here is same-executor file
separation; it is not an OS-enforced blind enclave. No owner gate was reached
unless a separate GATES receipt says so.

The actual numerical command sequence (with the owned R/G redirected for a new reproduction) is:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_native.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_pilot.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_pilot.py 0 27
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_batch.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_fullsmall.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_ladder_controls.py run
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_classify.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_close.py branch
/Users/vycdev/eyeloop/venv/bin/python scripts/fnc972_recount.py
```

The administrative setup/assets and ladder-control freeze are required before
these corresponding calls, with the exact input hashes checked as above.
