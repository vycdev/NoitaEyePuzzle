Step 1577’s Finnish solver made 56% more guesses than the development Finnish solver at 899 letters, with almost the same conflict count. Three exact rewrites cut the number of clauses but found no key at 960 letters within 900 seconds, so the development panel stayed at its previously reported counts.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1602-FIPREFIX29-A | Measure why the step 1577 Finnish W4 prefix caps. Compare the same 600-second phase A worker at 1,027, 960 and 899 with development Finnish at 899. | Tier 1. All four cap. At 899 the formulas start with 6.81M and 6.80M clauses, and the 1577 and development runs make 1.65M and 1.05M decisions. They leave 216 and 209 move entries outside all observed paths. [Report](../FIPREFIX29_20261122.md) |
| 1602-FIPREFIX29-B | Test two exact port encodings of the prefix and one port encoding that keeps the full ciphertext, after projected-key checks on all 84 toys. | Tier 1, FIPREFIX-CAPS. All three 960-letter pilots time out at 900 s with 1.48–2.03 GiB peak RSS. No remedy advances to the 899 follow-up. Zero new keys, reads, matched shuffle runs or gate credit. [Report](../FIPREFIX29_20261122.md) |
