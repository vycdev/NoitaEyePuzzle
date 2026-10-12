# Fresh reproduction only

Never rerun the pinned actual directory. Use an absent fresh output directory,
with the exact held source, Python standard library, original registry/source
pins and unchanged instruction pins. No historical code import or execution.

```powershell
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage controls --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'C:/Users/Vycto/.codex/worktrees/tier1-hashes-oct10/NoitaEyePuzzle/results/tier1_sampo_body_hutton83_20261012/run_FRESH'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage prepare --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'C:/Users/Vycto/.codex/worktrees/tier1-hashes-oct10/NoitaEyePuzzle/results/tier1_sampo_body_hutton83_20261012/run_FRESH'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage actual --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'C:/Users/Vycto/.codex/worktrees/tier1-hashes-oct10/NoitaEyePuzzle/results/tier1_sampo_body_hutton83_20261012/run_FRESH'
python -X utf8 scripts/tier1_sampo_body_hutton83.py --stage verify --root 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle' --out 'C:/Users/Vycto/.codex/worktrees/tier1-hashes-oct10/NoitaEyePuzzle/results/tier1_sampo_body_hutton83_20261012/run_FRESH'
```

Controls use deterministic explicit rank vectors, no random seed or packages.
Source preparation consumes only the pinned selected-field array and its four
metadata receipts; no raw CSV/WAK. Actual reads canonical messages.json once.
The canonical and all source packets were previously exposed; no blinding claim.
Bodies are decoded only for complete crib keys. If any exist, verify and display
UTF-8 body output, actually read each ID, then append a separate reading receipt;
wire metadata passthrough gives no header/full-message plaintext recovery credit.
Manifest lists exact raw stored pins plus uncompressed hashes for gzip outputs.
Manifest itself is excluded from its own hashes and included in compact counts.
