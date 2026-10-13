Status: metadata-only restoration of required historical audit inputs; no research.

The final screen12 source requires earlier audit artifacts when it builds its
manifest. This package restores those artifacts from committed text and Git
history, so ignored archives are not prerequisites for a fresh clone.

EPOCH01_SOURCE_DELTA.json is a nine-edit, line-based reverse delta from the
43500-byte final source to its 40023-byte pre-control-completion version. Both
SHA-256 hashes and original line endings are verified. Small original receipt
bytes are encoded literally in EPOCH01_RECEIPT_PAYLOADS.json. The large context
archive is rebuilt solely from four allowed text files at Git commit
845a54365cb1619c411c811782f0a92b010021f7: AGENTS.md, notes/SOLVE_GOAL.md,
notes/IDEAS.md and notes/ARBITRARY_LETTER_CUTS_PLAN_20261013.md. It contains no
raw game data, private fixture contents or answer packet.

The helper verifies the exact JSON serialization, gzip header/compression,
raw/decoded hashes and every restored byte. It executes no scientific script
and reads no canonical messages. Original compression used Python3.12.10 and
zlib1.3.1; another runtime is accepted only if its gzip bytes match exactly.
The referenced Git commit must be available locally; the helper never fetches.

Exact fresh-clone PowerShell sequence (choose a NEW output directory):

```powershell
$researchRepo = 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle'
$researchPackage = Join-Path $researchRepo 'results/tier1_arbitrary_letter_cuts_20261013'
$researchScript = Join-Path $researchRepo 'scripts/tier1_arbitrary_letter_cuts.py'
$researchOut = Join-Path $researchRepo 'results/tier1_arbitrary_letter_cuts_FRESH'
python (Join-Path $researchPackage 'restore_epoch01.py') --repository $researchRepo --out $researchOut
python $researchScript --primary $researchRepo --out $researchOut --mode controls
python $researchScript --primary $researchRepo --out $researchOut --mode prepare
python $researchScript --primary $researchRepo --out $researchOut --mode actual --root-approved
python $researchScript --primary $researchRepo --out $researchOut --mode verify
```

Actual replay still needs authorization and obeys the held October14
18:45:18UTC deadline. Do not bypass the stop or reuse ACTUAL_STARTED output.
The original REPRODUCE.md, executed source, RESULT.json and20-entry
MANIFEST.json are unchanged. AUX_MANIFEST.json pins this text-only repair;
AUDIT_RESTORATION_CHECK.json records exact restoration in an isolated ignored
check folder with zero canonical reads/scientific runs. Earlier fixture controls
remain four unique plants, not a new recovery-gate run.
