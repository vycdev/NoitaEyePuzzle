# Repairs before reconciliation

Round 1 (known 889 bug, repaired from prose): two immutable suffixes could share a next character at fork20 while only prefixes were resampled. Replaced prefix-only retries with top-down child draws and conditional leaf-suffix redraws, retaining shared phrase definitions. Also enforced the existing exact-fork requirement on null repacks, which previously preserved only prefix bytes. These are construction/framing corrections, not failed numeric controls, and were made before any comparison to original saved-row values. Fresh controls use namespace `892|controls|...`.

Task rule update, not source repair: final label now uses the task's two-proportion test and scaled control caps. One round remains available if a further construction error occurs before reconciliation. The final control receipts record whether round 1 sufficed.
