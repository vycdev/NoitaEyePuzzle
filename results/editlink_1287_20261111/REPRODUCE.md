# Reproduce EDITLINK1287

Use Python3.12, clang++, and only one compute worker (numpy/scipy/SAT packages are not required by this detector). All Python/native thread environment variables are forced to1. Run from this clone; all scripts/bulk writes stay task-local. Current raw/public prose captures and deterministic packet answers stay ignored.

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_stage0.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_stage0_extra.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_sources.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_run.py dev
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_run.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_run.py fresh
# Only if STAGE2.primary_powered is true:
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_eye.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_replay.py
```

The historical start clock is intentional; independent reproduction must copy task files and establish a new start before freezing, without changing generator, metric, score or sample settings. Fresh source selection may differ as reservations grow. Exact packet reproduction uses SOURCES_DEV/FRESH body captures matching committed hashes, or reconstructs those bodies from their recorded public URLs (raw snapshots may change); never silently replace a frozen prose body. Sources are public narrative works, not a private fixture. Full book plaintext and supplied-key answers are never committed. DEV_PROTOCOL and PROTOCOL declare every seed range and the original1279 law-index key-seed offsets. Each phase uses two distinct books per language, alternating index0/1. PINS preserves old recipe/script/geometry hashes; PROTOCOL seals all el1287 implementation files before fresh plants.

FRESH_METRICS.csv has both arms for every fresh plant/reference; FRESH_INDEX.json points to the ignored detailed index. Every generated packet passes physical re-encryption and supplied-key roundtrip before detection. Candidate outputs are stored and hashed before truth-based false-link grading. These are practice measurements, not blinded unknown-key recovery or an Eye-run gate. Source and key seeds are not exposed to the detector function, which takes only ciphertext. BULK_MANIFEST lists every ignored task file's hash and size. STAGE0 records the twice-run development check; the second pass adds explicit full-size witness enumeration. No historical receipt is rewritten.

## Post-test description and presentation

Run `/Users/vycdev/eyeloop/venv/bin/python -B scripts/el1287_diagnose.py` after the frozen test to reproduce BOUNDARY_DIAGNOSTIC.json. DIAGNOSTIC_CODE.json identifies this later diagnostic script; it is outside the frozen detector and cannot change its outputs, grades or power rule. It uses only already scored synthetic plants. The final note and new fact were copyedited after automatic closeout; their figures are unchanged, with the labelled post-test diagnosis added.

In FRESH_METRICS.csv, blank reference-phase shuffle_links cells mean unmeasured: shuffles were run for the 80 fresh law plants, not the 400 reference packets. The detailed frozen bulk index stores zero placeholders for those unmeasured reference shuffles. The phase-specific source files retain each book's original index among four reserved works; generator book index0/1 refers to list position within the selected two-book phase file.
