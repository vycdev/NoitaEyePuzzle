# Reproduce step940 scientific values

Use Python3.12 with numpy and Apple clang++ on macOS. Numerical pools are pinned to one by m61_common.py. No new packages are required. All public corpus, temporary and executable outputs go under this task’s ignored generated/; no other clone is written.

Run from the repository root:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/m61_regenerate.py
```

This timeless reproduction command writes only generated/regenerated/, builds the three native libraries from the committed owned sources, reconstructs PG35/938 seeds938200000 and938210000, and checks the complete scientific-output digest in REPLAY_EXPECTED.json. It also regenerates64 diagnosis packets from source seeds940000000+i and key seeds940010000+100*model_index+i; finally it regenerates16 A4 coordinate-control parents and16 certified904/759 nulls at940190000+i/940192000+i. All inputs and native counter values must equal the committed receipts. There is no Eye loader or historical-answer read in this command. It is a reproduction check, not a new screen or owner gate.

Public normalized books11/84 train the pinned T-only LM,35 is the replay source, and46/74/76/1661 supply the diagnosis. If absent from this task’s generated/books, fetch them using https://www.gutenberg.org/cache/epub/ID/pgID.txt via the owned source module. Exact normalized training pins are inherited from934 EYE_PACKAGE_FREEZE.json; fresh source pins/URLs are in DIAGNOSIS_SOURCES.json. A changed public edition must fail its SHA pin, never silently replace a corpus. The script prefers already present pinned normalized copies, then publicly regenerates missing ones.

Original authorized run order was m61_stage0.py, m61_stage1.py, m61_diagnosis_audit.py, m61_propose.py, m61_controls.py, m61_screen.py freeze, m61_screen.py pilot, m61_audit_repair.py, m61_verify.py, m61_rebuild.py, m61_regenerate.py, m61_finish.py. Campaign entrypoints deliberately retain the original UTC deadline and freeze guards; do not run them as a new campaign after that deadline. Pure reproduction uses m61_regenerate.py instead. The first verification adapter's tuple/list assertion was fixed before successful recount, with fresh controls recorded; no frozen input was reseeded.

GENERATED_MANIFEST.json records original bytes/hashes. Scientific hashes and counter values reproduce; measured seconds, compiler Mach-O UUIDs/installation paths and output-seal timestamps are run-specific. Rebuilt binary hashes are recorded separately in SOURCE_REBUILD.json. Bulk outputs and executables are not committed. SCREEN_TOO_WEAK explicitly stops the main; no gate or Eye package exists to regenerate.
