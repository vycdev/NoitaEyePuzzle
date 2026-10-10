# Completed Tier1 result — imported October 10, 2026

The original input/result receipts and key rows use CRLF. Git stores LF under
the repository's existing attributes. No content, count or assessment changed;
the script already uses LF and retains its executed hash. Original raw pins
remain in the receipts. The corresponding committed LF pins are:

| File | Original bytes / SHA-256 | Git LF SHA-256 |
| --- | --- | --- |
| INPUTS.json | 42,393 / `dadc36c21844c30d3c171ac059fa128732b8cef8da4d4d8b0498a46fdfded226` | `db00808d02617824b4d9d498b84dcb69e019cfe808aded4d3bb22d393fcded1d` |
| RESULT.json | 14,290 / `ef732f15e97fdca913f561ac3dba8d876f411d41e0be7de4c9156dae2df24767` | `d540c71408413950dbe3cdcef5df5688d4ab0871f33b35e1bb06d088bb369fec` |
| KEY_TRIAL_ROWS.md | 1,152 / `a4e3c861fbbae061bf78b1cd00455d690804d5f110d50cfcf11fc87b7af88519` | `6d38f323cc6177d0f801b0c12dce02e284cdc2862c23fd3b6ba33e7370b9de6f` |

To reconstruct any original receipt bytes from the Git blob, replace each LF
byte with CRLF. They contained no bare CR or mixed line endings. Generated
outputs are ignored and remain byte-identical to their raw manifest pins.
Regeneration and original agent worktree paths are retained in RESULT.json;
the imported root copies have the same filenames and original raw bytes.

The assessment is NOTHING in the 25 selected nine-message sets. Other settings
remain unread. This is no whole-family exclusion or independent review.
