# Completed Tier1 inspection — imported October 10, 2026

Original input/result receipts and inspection rows use CRLF; Git stores LF.
The executed script already uses LF and keeps its recorded source hash. No
content or assessment changed. Original raw pins remain in the receipts:

| File | Original bytes / SHA-256 | Git LF SHA-256 |
| --- | --- | --- |
| INPUTS.json | 12,460 / `492fc6f442d1b6b51c2a5daef080ca239ca529e3888773922f56bf5da9177e85` | `4f0310073e8935206f926576f34459e8e8e228867705362c5d609f069def74ec` |
| RESULT.json | 9,845 / `2aecfeb4e2948899c42021bf11d1e0d37000ed13d8b6526fba4b854e1ef7efc5` | `4308d61e1b4b4fbc3ff2dd89e92d1d696406a749b4906eac0b10debb6c8fbe32` |
| KEY_TRIAL_ROWS.md | 1,101 / `35e4e52edde0f232737764d0032a8f02a35f8ddd97ee048a9a984a20b869e4e2` | `40c3f7d451b57b4580710f0dd92cfadcf969d3698212f5723a47d6b743267b2d` |

Each original file had CRLF at every newline, with no bare CR. Replace each LF
byte in the Git blob with CRLF to reconstruct its original raw bytes. Ignored
generated artifacts remain byte-identical to their raw manifests. Agent paths
and regeneration instructions remain in RESULT.json; root copies keep the
original filenames and raw bytes. NOTHING applies to17 selected body sets,
not unselected settings. No new family/key pair or independent review occurred.
