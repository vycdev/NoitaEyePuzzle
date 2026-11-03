# Reproduction — step951

Use a separate clean checkout preserving published receipts, Python3.12 venv with NumPy, clang++17, no raw Eye access until the release. No shared ledger/map or other lane writes. All task paths/seed ranges and thread caps are in START.json. Downloads are public Gutenberg URLs in SOURCES.json; copied946v3 assets come from the exact950owned cache, pinned there. If absent regenerate from946 public sources with the same pins, never substitute a scorer.

Commands, one at a time (P=/Users/vycdev/eyeloop/venv/bin/python):

```sh
$P scripts/naming951_setup.py
$P scripts/naming951_build.py
$P scripts/naming951_stage1.py reduced
$P scripts/naming951_stage1.py invariants
$P scripts/naming951_stage1.py power
$P scripts/naming951_sources.py
$P scripts/naming951_exactness.py
$P scripts/naming951_cost.py
$P scripts/naming951_gate.py freeze
$P scripts/naming951_gate.py run
$P scripts/naming951_moregates.py
$P scripts/naming951_gate.py grade
$P scripts/naming951_eye.py freeze
```

Before the production raw reader: commit and push exact EYE_RUN951/EYE_FREEZE and every scientific source; run the staged artifact-budget check. A new reproduction is a separate synthetic audit, not permission to rerun the one authorized Eye search. Never delete/overwrite the published outputs to repeat an experiment. Under the one authorized release only:

```sh
$P scripts/naming951_eye.py run
$P scripts/naming951_recount.py
$P scripts/naming951_controlrecount.py
$P scripts/naming951_close.py
$P scripts/check_artifact_budget.py
```

RECOUNT uses no native engine, generator or gate import. It verifies every saved gate/eye/cost output hash, independent physical reencryption, separate closed-form stable-rank counts, full null certificates including detector blocks/borders, independent B2v3 acceptance and unchanged historical pins. Generated files are ignored and hash/size-manifested. Source commits/pushed release and raw receipt establish ordering; no off-machine answer store or human blinding is claimed.
