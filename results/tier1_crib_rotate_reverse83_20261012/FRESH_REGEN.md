# Fresh offline regeneration

Python 3.12.10; stdlib only, from repository root. Choose fresh --out. No download/login.

```text
python -X utf8 scripts/tier1_crib_rotate_reverse83.py --root . --out results/tier1_crib_rotate_reverse83_REGEN --stage prepare
python -X utf8 scripts/tier1_crib_rotate_reverse83.py --root . --out results/tier1_crib_rotate_reverse83_REGEN --stage run
python -X utf8 scripts/tier1_crib_rotate_reverse83.py --root . --out results/tier1_crib_rotate_reverse83_REGEN --stage show --read-alphabets P83-001,P83-002,P83-003,P83-004,P83-005
```

Repeat show for the remaining groups through P83-030 and actually inspect every full body. Then record only those read IDs with the same --read-alphabets and --stage mark-read --judgment NOTHING, SIGNAL or UNCLEAR. No automatic linguistic judgment. If complete keys exist, --stage show --show-keys displays all full/header15/body strings; mark only actually read key IDs using --read-keys. Substantial coherent uncribbed text is required; isolated words receive0 credit.

```text
python -X utf8 scripts/tier1_crib_rotate_reverse83.py --root . --out results/tier1_crib_rotate_reverse83_REGEN --stage finalize
python -X utf8 scripts/tier1_crib_rotate_reverse83.py --root . --out results/tier1_crib_rotate_reverse83_REGEN --stage verify
```

prepare derives no Eye keys, records source-only rank82 preclusions, passes four fresh exact rho/fulltext controls and literal/arithmetic state checks, then snapshots/pins held LF source. run reads canonical input after guards and refuses to overwrite a result. All text uses explicit LF bytes; raw manifests do no newline normalization. The whole83 inventory and unknown event0 are preserved for conditional bodies. Ordinary conditional body checks reconstruct carried event15 state from observed c15/parity, then encode plaintext characters literally; these do not identify rho or give complete plaintext credit. Source stays unchanged; reading updates receipts only. Historical artifacts stay immutable. Bulk remains ignored/generated.

Use Python UTF-8 mode for Windows display transport. One initial saved-output display replaced accented characters; those IDs were not marked read until the exact saved outputs were re-displayed in UTF-8. This display correction changes neither source, cipher parameters, plaintext outputs nor actual-run count.
