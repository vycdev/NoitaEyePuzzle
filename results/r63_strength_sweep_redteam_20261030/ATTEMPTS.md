# Preserved attempts and corrections

1. The initial precheck looked for generated closure files in this checkout instead of the specified lane-10 source. It failed before inspecting fixture or main packet data. Corrected the source path once and reran; see PRECHECK.json. A shell invocation of bare `python` failed before the correction was applied; no successful extra run occurred.
2. The synthetic C5 passing fixture initially used two late hits in 144 opportunities, below the required eight. Corrected the fixture to eight once and reran the predicate test. This was a test-data fault, not a change to the threshold.
3. The first 14-row comparison reported tuples versus JSON lists for all bin pairs; numeric entries were identical. CONTROL_ROW_COMPARE_ATTEMPT1.json preserves the mismatch. The independent counter now emits JSON arrays, and CONTROL_ROW_COMPARE.json records the single rerun, with no differences in the compared fields.

The step 651 frozen discovery script SHA is reproduced by adding one final blank line to the committed script. Both versions have identical executable content; AUTH_CLOSURE.json records both hashes. The input freeze mismatch is retained in PRECHECK.json rather than silently overwritten.
