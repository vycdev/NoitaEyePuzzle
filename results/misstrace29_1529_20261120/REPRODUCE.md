# MISSTRACE29 reproduction

Run from the repository root using the pinned Python 3.12 environment. The engines are byte-for-byte copies from the step 1493 freeze. The trace links the step 1519 objects with replacements for the assignment and conflict callbacks. Use the earlier lane 3 objects and source tree at `generated/so1519/native`. [Pin audit](PIN_AUDIT.json) · [Native build](TRACE_BUILD.json)

The step 1520 opened and already graded synthetic packets, keys, and public corpus bodies are in the earlier lane 2 tree at `generated/k718_1520`. The 391-letter packets are restored from the committed step 1525 opened-packet receipt. Both serialized packet and exporter input are checked against their archived hashes. The regenerated root JSON contains fresh timing fields. No current sealed gate inputs are used. [Root features](ROOT_FEATURES.json) · [Step 1525 opened packets](../known391_1525_20261120/OPENED_PACKETS.json)

The individual stage entry points are:

```sh
~/eyeloop/venv/bin/python -B scripts/mt1529_roots.py
~/eyeloop/venv/bin/python -B scripts/mt1529_native.py
~/eyeloop/venv/bin/python -B scripts/mt1529_ladder.py
```

Use a separate checkout of the pre-trace commit and a fresh `START.json` with the local `CLOCK_UPTIME_RAW` value for a new timing reproduction. The ladder reads the preregistered seeds and cap rule from the staged protocol and controller. Historical time and memory endpoints can vary with host load. The compact retained pools contain independently replayed solver certificates and can be matched to the recorded text hashes. [Preregistered protocol](REMEDY_RULE.md) · [Bulk manifest](BULK_MANIFEST.json)

## Development inputs and comparison

The committed development plan records each public edition's exact fetch URL, raw and body hashes, and committed source/key seeds. If the bodies have been cleaned up, fetch the pinned URLs again, verify the raw hashes, convert CRLF to LF, and take the text between the Gutenberg start and end markers as implemented in `scripts/ro1475_sources.py`. Restore the bodies to their recorded paths. Run `~/eyeloop/venv/bin/python -B scripts/mt1529_sources.py generate` after restoring the pinned stage-local assets and root exporter with the root setup. This also recreates the answer-free training counts from the separate books. [Development plan](DEV_PLAN.json)

Run `~/eyeloop/venv/bin/python -B scripts/mt1529_compare.py` under a newly authorized awake clock after regenerating the inputs. The controller uses C1, preserves lazy-then-E+P encounter order, and allows 1,200 seconds and 400 legal texts per stock or hinted arm for cause C. The compact paired receipt marks each unlaunched arm.
