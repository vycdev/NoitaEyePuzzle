# Reproduce the transition-flatness comparison

Dependencies: Python 3.12 with numpy/scipy, Node; no network or installations.
Use one single-thread child plus its controller. All numerical-library thread
limits and Node pool limits are set in the scripts. The nine public book paths
and original SHA256 pins, exact source/key laws, all fresh trial IDs and stage
rules are in PROTOCOL.json. The original checkout base is commit6537b890.

Production took place in the task-owned isolated checkout under
`results/transition_flatness_eye_rank_20261029/generated/checkout` on branch
`codex/transition-flatness-eye-rank-20261029`. Ignored corpora and step76 packets
were read from the main checkout via NOITA_DATA_ROOT. All new writes stayed in
the isolated checkout. Setup, clock and closeout all count toward the3h cap.

The original ordered production commands were:

```
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_20261029.py stage0
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_20261029.py stage1
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_20261029.py stage2
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_20261029.py stage3
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_closeout_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_closeout_20261029.py report
/Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_closeout_20261029.py manifests
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

Do not rerun these original receipt/ledger-writing commands. The original clock
anchor and authorization to compute the new Eye scalars belong to this run.
The freeze cannot overwrite an existing protocol. Stage3 was skipped because
no primary cell was rejected; its narrowing/anomaly branches were not exercised.

For a later bounded synthetic reproduction, this command creates a unique
ignored replay folder with its own1800-second deadline and leaves all canonical
receipts and ledger files unchanged:

```
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle /Users/vycdev/eyeloop/venv/bin/python scripts/transition_flatness_eye_rank_closeout_20261029.py replay
```

It regenerates all1600 stored-confirmation and128 pilot packets from frozen
step76 trial IDs, and all1856 new source-arm packets. It compares the12 main
feature ranks and8 full source-arm ranks exactly with the compact receipts.
It uses only the published EYE_SCALARS values; it never reads original or cached
Eye arrays. Old ignored synthetic packets need not be present for this replay.
The replay helper is supplied for reproduction and was not run as an additional
research repetition during the original task.

The primary rank formula is inclusive on ties, using add-one in the smaller
tail, two tails, then Bonferroni4. Source arms instead use raw p<.0125 as their
rejection rule, equivalent to corrected p<.05; the generic raw-.05 flag in the
raw helper output is not used. SOURCE_ARMS.json labels these fields explicitly;
the unmodified helper receipt is preserved in generated/SOURCE_ARMS_RAW.json.
T_b counts867 Eye pairs and T_bc494; removing a position removes both incident
pairs, without joining its neighbors. All transition statistics use6806 bins.

GENERATED_MANIFEST.json records sizes/SHA256s of task-owned packets, jobs and
logs. CODE_MANIFEST.json pins the scripts; PROTOCOL.sha256 seals the pre-Eye
protocol. STORED_VALIDATION.json records old-packet hashes and zero-error
published summaries. EYE_SCALARS.json records the independently checked original
scalars and control values. VALIDATION.json includes every later independent
synthetic check. No historical receipt, source pin, owner gate or AGENTS.md was
changed. No plaintext inference was attempted and no readable Eye text appeared.
