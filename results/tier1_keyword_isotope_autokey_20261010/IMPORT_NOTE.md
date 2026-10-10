# Root integration note - October 10, 2026

Status: imported completed Tier 1 receipts without experiment changes.

Original CRLF bytes are retained in the worktree and pinned in the receipts.
Git stores LF. To recover original bytes from any listed Git blob, replace
every LF with CRLF; the original had no bare CR or mixed line endings.
The script is already LF and byte-identical. Generated manifests retain their
original worktree paths; the same generated basenames were copied byte-identically
under this directory and remain ignored.

| File | Original SHA-256 | Git LF SHA-256 |
| --- | --- | --- |
| INPUTS.json | `f268d13bc732566fbcac904b60d6a7461928887f7a365d4816edfd3933716a67` | `4762533a1742d6fb8d489714a36adbafb1dde641c9d9ffabb5076eed5cfc4089` |
| RESULT.json | `3f97ed0bb0020d4696008e8315d9a90bba5ac9d188bbb1868e31a941882e5302` | `899c3cab29a3e46cf61e4fd58519c27800cb9eb115eb69467d3f97e9f88500cf` |
| KEY_TRIAL_ROWS.md | `9868b5c87ff843daec4a6105ebac518bcb90f0e701cc2be0e6ee9bbe3ab10cb2` | `99dbc863c6917643f489ccc2cc82ac3de2dfcd164937d241b10dee3d60d151b4` |
