Python3.11+ standard library only; no PRNG/optimizer/source fetch/old-code import or execution.

```powershell
python -X utf8 scripts/tier1_crib_lfsr_mask83.py prepare --input-root <EXACT_INPUT_REPOSITORY>
python -X utf8 scripts/tier1_crib_lfsr_mask83.py run --input-root <EXACT_INPUT_REPOSITORY>
```

Prepare validates the fixed30 catalog/unchanged crib packets and prior alias coverage, then checks four recorded exact controls, snapshots source and only named inputs. Notify source/control milestone before one run. Canonical record['values'] only is opened after these guards. All hits retain full/header/body output with computed unread flags; actual reading must be recorded separately. Raw nominal, basis/equation work, exact prior reuse, NEW distinct hypothesis checks and unique complete-key computations stay separate. Rank gaps/last-tap-zero/minimality gaps are never filled or converted to exclusions. Bulk outputs stay ignored/generated and raw-pinned by manifest.

Root clarification,2026-10-11: the script's output path is fixed relative to
its own scripts directory. The original commands above require a fresh script
workspace; running prepare beside the historical package is intentionally
rejected. From the input repository,use this complete sequence instead:

```powershell
$lfsrInputRepository = (Get-Location).Path
$lfsrFreshWorkspace = Join-Path $lfsrInputRepository 'generated/lfsr83_fresh_workspace'
if (Test-Path -LiteralPath $lfsrFreshWorkspace) { throw 'Choose a new fresh workspace name.' }
New-Item -ItemType Directory -Path (Join-Path $lfsrFreshWorkspace 'scripts') | Out-Null
Copy-Item -LiteralPath 'scripts/tier1_crib_lfsr_mask83.py' -Destination (Join-Path $lfsrFreshWorkspace 'scripts/tier1_crib_lfsr_mask83.py')
python -X utf8 (Join-Path $lfsrFreshWorkspace 'scripts/tier1_crib_lfsr_mask83.py') prepare --input-root $lfsrInputRepository
python -X utf8 (Join-Path $lfsrFreshWorkspace 'scripts/tier1_crib_lfsr_mask83.py') run --input-root $lfsrInputRepository
```

The copied source bytes remain identical; no historical outputs are touched.
Numerical reproduction uses the unchanged pinned alphabets,cribs,prior receipts
and canonical packet. Mutable instruction/ledger snapshots affect provenance
bytes; reproducing those exact historical bytes additionally needs the saved
generated/inputs snapshot rather than today's documentation. This clarification
does not change source,controls,computed results or the original regeneration
note above. No regeneration was run as part of the clarification.
