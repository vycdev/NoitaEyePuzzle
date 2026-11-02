# Step923 reproduction and preserved scope

Python3.12 `/Users/vycdev/eyeloop/venv/bin/python`, NumPy, clang++ C++17 `-O3 -dynamiclib`, node. All numerical pools1. No installs. One search worker; the T-only scorer precheck briefly overlaps as the second worker. Never run two reproductions concurrently.

Owned output root: `results/short_rule_crib_20261102/`; all temporary, cache, binaries, packet inputs/answers, sealed outputs and full menu are under ignored `generated/`. Full original Eye input is read only once in stage4, via committed bytes, after the new freeze commit. Stage5 uses the task snapshot. No B2 Eye fit,922 output, private fixture or broad raw/results/scratch discovery is part of reproduction.

Use a separate fresh checkout of the parent of the step923 freeze commit; copy the delivered `scripts/short_rule_crib*` files into it. Do not overwrite this run's frozen protocols, manifests, sealed outputs or historical receipts. The public sources and explicitly requested919 replay may be read from the exact paths in `short_rule_crib_prepare.py`; if the Mac lane3/lane2 generated replay inputs are unavailable, regenerate919 from its pinned public sources in separate owned storage before running923. No other clone is writable.

Exact ordered commands, using the Python executable above:

1. `python scripts/short_rule_crib_prepare.py`
2. `python scripts/short_rule_crib_build.py`
3. `python scripts/short_rule_crib_forecast.py`
4. `python scripts/short_rule_crib_gate.py generate`
5. `python scripts/short_rule_crib_gate.py search`
6. `python scripts/short_rule_crib_gate.py grade`
7. `python scripts/short_rule_crib_counter.py`, then `python scripts/short_rule_crib_eye.py freeze`
8. Stage compact protocols/scripts/receipts only, run the artifact budget check, and **commit EYE_FREEZE923.json before step9**. Keep generated files ignored; their byte hashes are frozen.
9. `python scripts/short_rule_crib_eye.py run`
10. `python scripts/short_rule_crib_eye.py check`
11. `python scripts/short_rule_crib_close.py`, then `python scripts/short_rule_crib_delivery.py`
12. `python scripts/build_research_map.py`, `node tests/test_research_map.cjs`, stage only owned/ledger paths, `python scripts/check_artifact_budget.py`, commit/push.

The frozen run is non-resumable at the original Eye loader and refuses a second original read or overwritten output. Reproduction is a fresh experiment and needs its own owner authorization for target access. For archival validation without any Eye fit, use the saved gate output seals, per-key independent physical encoder, exact zero-entry checker and committed numeric receipts.

Seeds are explicit in CRIB_MODE/GATE protocols, GATE_INPUT_COMMITMENT.json and EYE_FREEZE923.json. MENU.json is rebuilt exactly from921 MENU_COMPACT.json; SHA must equal25e44ef34a92132b548774270b447f1c6983c835c3133ca7775afa72afc2fa82. Gate plant seed923100000+100000*rule_index+100*A+i, key+1, null+10000, wrong-menu sample+20000, shuffle+30000. Eye decoy seed923000000+100*A+i; its256-menu sample seed923400000+100*A+i. Independent64 zero-entry sample seed923500000+1000*rule_index+A. Rule order T1,H2,H3,B3,L1; i0..3; A27/30.

Generated SHA/size inventory: GENERATED_MANIFEST.json. Logs are volatile and excluded. Timings and generated .dylib bytes can vary by compiler/host; the native source and frozen binary hashes identify this exact run. Deterministic input/menu/key/plaintext/count fields must reproduce. No cap can be reported as zero.
