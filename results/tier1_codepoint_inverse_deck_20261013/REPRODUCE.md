Status: fully keyed Tier1 codepoint inverse-pull screen; no verified plaintext claim.

Python3.9+ standard library. Fresh complete-key fixture seeds202610131600..603.
The packet is the pinned grimm_small_cribs_20261012 source package. All eight
literal words, inventories, zero convention and frame are in INPUTS.json.

Exact PowerShell commands from a clone with a NEW output directory:

```powershell
$researchPrimary = 'C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle'
$researchSource = Join-Path $researchPrimary 'scripts/tier1_codepoint_inverse_deck.py'
$researchOut = Join-Path $researchPrimary 'results/tier1_codepoint_inverse_deck_FRESH'
python $researchSource --primary $researchPrimary --out $researchOut --mode controls
python $researchSource --primary $researchPrimary --out $researchOut --mode prepare
python $researchSource --primary $researchPrimary --out $researchOut --mode actual --root-approved
python $researchSource --primary $researchPrimary --out $researchOut --mode verify
```

No ignored historical epoch archives are needed. Actual replay requires root
authorization and respects the recorded October14,2026 18:45:18UTC deadline.
Never bypass that stop or reuse an ACTUAL_STARTED output directory. Controls
are known deterministic complete-key fixtures, not blind fitted-key recovery.
Source snapshots, trial rows and outputs are ignored/generated with exact pins.
Timestamps/context progress are not expected to reproduce byte-identically.
