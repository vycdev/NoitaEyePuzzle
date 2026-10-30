# Reproduce step425

From the repository root, use `/Users/vycdev/eyeloop/venv/bin/python -B`.
Python3.12, NumPy, SciPy and clang++ with C++17 are sufficient; no installation or external corpus is needed.
Set all numerical thread pools to1 (common425 does this) and run one stage at a time.

1. `python -B results/ciphertext_only_n11_v4_20261030/setup425.py`
2. `python -B results/ciphertext_only_n11_v4_20261030/campaign425.py`
3. `python -B results/ciphertext_only_n11_v4_20261030/complete425.py`
4. `python -B results/ciphertext_only_n11_v4_20261030/scaling425.py`
5. `python -B results/ciphertext_only_n11_v4_20261030/finalize425.py`

For a new replay, use an isolated checkout without425 generated bulk, reset START.json to the current UTC and time.monotonic() with cap_seconds14400, step425 and lane1, and empty CLOCK.jsonl before step1; the checked-in START/CLOCK and sealed scientific receipts are historical evidence and must not be overwritten casually. Runtime-limited samplers may complete different draw counts under different machine load. The native RNG sequence and first-event work counts are reproducible for the named seeds with the same compiler/platform; complete posterior estimates are finite samples.

All349 frozen scientific modules are called in place read only, with the common425 path/clock adapter and two fail-closed shims for unused historical reporting imports. SOURCE_MANIFEST authenticates all19 frozen entries. If349 ignored bulk is absent locally, only exact named349 files in `/Users/vycdev/code/NoitaEyePuzzle-lane5` are read. No step417 research paths are used; its pending administrative row is folded as requested.

Pilot packet seeds425100000–002, development425200000–007, rung425300000–007 only after its gate; solver seeds and all caps are in PROTOCOL.json. Regression explicitly reuses349200003/349200000 and their recorded solver seeds. Scaling explicitly replays only the eight349 N7 validations and eight349 N9 development cases, under the frozen v4 kernel; B2 is kept separate.

complete425 preserves the initial Python-only reports and supplements them from sealed native TSVs. It never replaces a timed-out gate output with a partial result. Its only continuation is the already-authorized development cohort when the native pilot power criterion passed but the inherited reporting wrapper missed that fact.

observer425 is a diagnostic clock-forwarding companion to unchanged search349.cpp. It records first completed-base counters and optionally exits that own replay. Its outputs never enter solver selection or gate grading. SCALING retains right-censored failures and the exact fit data. GENERATED_MANIFEST records every ignored bulk file's size and SHA256.

For an isolated fresh checkout only, this exact clock-reset command precedes step1 (it refuses a checkout with generated425 bulk):

```sh
python -B -c 'import datetime,json,time; from pathlib import Path; r=Path("results/ciphertext_only_n11_v4_20261030"); assert not (r/"generated").exists(); (r/"START.json").write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic(),cap_seconds=14400,step=425,lane=1))+"\n"); (r/"CLOCK.jsonl").write_text("")'
```

The diagnostic observer precheck repair and possible default-temporary-directory exception from one failed compiler retry are recorded in OBSERVER_REPAIR.json. All gate data came from the byte-identical unobserved349 executable.
