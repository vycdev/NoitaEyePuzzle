# Import note: text line endings

Status: completed Tier 1 receipt import; no computation or result changed.

The execution checkout wrote these two JSON receipts with CRLF line endings.
Repository text attributes store LF. Original local file bytes remain preserved
in the agent checkout; pins identifying execution-copy files retain that scope.
For a fresh Git checkout, use the LF hashes below. JSON contents are identical.

| File | Execution-copy bytes / SHA-256 | Git LF bytes / SHA-256 |
| --- | --- | --- |
| INPUTS.json | 3299 / `2e5b95744b627b8cd928e6f71348488ac4e0497b9fb5d4a3ca73bf67ec34dde6` | 3226 / `694cfd9d92edfdac9672e8148f9a538c80234d5215a8a0055756d0c0c4938233` |
| RESULT.json | 16804 / `03881b43d466a4339e9cb075858d3d59e60b8409aa9306cf2dea88c2a665464c` | 16253 / `720ccead986f845c2e7b065be8d69f84c7f25d8a9dc9a1417a3c696502fc4db1` |
