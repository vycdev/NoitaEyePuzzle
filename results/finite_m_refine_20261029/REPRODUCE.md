# Reproduce step94 finite-m refinement

Use the delivered commit in a separate checkout. Preserve the frozen protocol and every historical receipt. Python3.12 with SciPy and Node are sufficient; the owner venv already supplies them. No install, download, game or Eye array is required or permitted. All nine public books and dependency bytes are pinned in PROTOCOL.json. The lane1 clone `/Users/vycdev/code/NoitaEyePuzzle` supplies public books read-only; this clone supplies saved step92 synthetic main packets/scores. Their exact paths, sizes and hashes are pinned, and missing inputs are a blocker rather than license to substitute a new fixture.

The original run began2026-10-29T11:10:50Z with a10,800-second measured-awake cap including delivery. Its protocol SHA256 is `d2e92854d2f9c544dd9623c9db6777299f38e86fb5c49856c430062fbdfe8b1c`. Do not rerun `freeze` over delivered receipts or change the protocol. For a replay, retain the code/protocol pins, restore compact receipts from the delivered commit, begin with an empty task-owned generated directory and replace CLOCK_BASE.json with fresh UTC start/anchor and Python monotonic anchor under a new10,800-second cap; empty CLOCK.jsonl. Use the identical absolute roots or document relocation explicitly. The START constant belongs only to the original freeze; subsequent stages use CLOCK_BASE.

All writes go to `results/finite_m_refine_20261029/`, `notes/FINITE_M_REFINE_20261029.md` and `notes/pending/step94_IDEAS_ROWS.md`. All temp/cache/bulk files stay in this task's ignored generated directory. The controller sets numeric/UV pools to1 and launches a single awaited `node --single-threaded --v8-pool-size=1` child; no subagents or detached helpers. Run stages sequentially from repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/run.py robustness
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/run.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/deliver.py checks
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/run.py manifest
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_refine_20261029/deliver.py report
```

Only run main/robustness when PILOT.pass_gate is true. Any oracle mismatch stops before pilot. Pilot failure stops main with “too weak to tell”; validation/checks/report can still run on the pilot. Packet outputs exclusive-create and refuse overwrites. Preserve and compare GENERATED_MANIFEST size/SHA values for scientific jobs/packets/scores; timings and timing logs vary. The original freeze additionally ran the source-only worker `rankings` mode, saving generated/frequency_rankings.json; rankings are embedded in the protocol, so this bulk artifact is unnecessary for later stages. To reproduce this source-only artifact with empty generated storage:

```sh
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 results/finite_m_refine_20261029/worker.cjs rankings results/finite_m_refine_20261029/generated/unused_source_only results/finite_m_refine_20261029/generated/frequency_rankings.json 0
```

Namespaces: pilot94,000,000, main94,100,000, independent-validation selector202610299405. `balanced` interleaves32/32 or128/128 EN/FI by trial%9 and uses all nine books, without replaced source draws. The same source/key trial IDs pair the laws; key hashes are distinct. Main priority m16,m12,N1,m20,N2 has frozen budget logic dropping N2 first and then m20 if needed. Pilot contains64 each m12/m20/N1/N2; main256 each m12/m16/m20/N1/N2. No pilot or old packet counts as fresh main.

The source, factory, codecs, detector and scorers are unchanged imports used by step92. The per-letter wrapper calls intact m8/m24 factory keys at the same trial and selects action[a]/attempts[a] according to the protocol's frozen language ranking. It checks identical deck/S/read/family. All16 uses the same selection path and returns byte-exact m16 keys including metadata. Thus N1/N2 define a coupled factory-selection prior, explicitly not a new sequential variable-m random stream. Pool normalized source symbol counts per language including SPACE; top8 get8 for N1,24 for N2, and the rest the opposite. Ties use original alphabet order.

First4 saved step92 main m16 and4 m8 lines regenerate byte-for-byte, with line SHA256 and every saved card/S2 field checked. All16 wrapper keys reproduce4 exact factory keys. The binding pilot uses one-sided asymptotic tie/continuity-corrected Mann–Whitney S2(m12>m20),p<.01, and N1/N2 exact roundtrip/zero doubles.

Every card item is required. Main scalar ranks7/250; each structure item needs26/256; any double kills. FIT requires primary66 inside inclusive S2 central95%; drop48 is descriptive. Corner is b≥110.9041 AND S2≤66; b-tail uses stored exact110.9041095890411. Both use two-sided95% Clopper–Pearson intervals. N1/N2 beat uniform only if FIT and their corner interval lies entirely above m16's. Uniform fitting band is the set of passing m12/m16/m20, with approximate12m bits/letter and no interpolation. Historical m16 b pooling uses only the256 saved step92 main scores and256 fresh main scores, deduplicated by law/trial/key.

Descriptive m16 EN/FI splits use ranks4/125 and structure13/128. Leave-one-book-out uses ceil(.025n)/ceil(.975n) and ceil(.1n) structure, with no new primary verdict or independent-book claim. Every packet validates exact roundtrip, zero doubles, lengths, labels and all36 opening relations. Twenty seeded-random main packets independently recompute b,T_b,flatness and every S2 field; two per law replay exactly. S2 denominators stay1152/1120.

Never invoke historical Eye modes, read/hash raw/cached Eye arrays, search scratch or access concurrent b_decomposition/sparse_action_solver outputs. Do not edit shared ledger/README/AGENTS/maps or other pending files. Stage only owned files, then run `/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py`; commit/push to origin main, rebasing if another lane advanced main. Do not run the research-map build.

The delivered report and pending summary received prose-only edits after `deliver.py report`, including spacing, explicit nominal144/192/240-bit values for the empty uniform band, discussion of the six-event robustness flips, and the next-task wording. Machine receipts and all frozen code/protocol bytes are unchanged.
