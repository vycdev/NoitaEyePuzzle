# Reproduce step 2104

Use Apple Clang as pinned in `STAGE0.json` and Python 3.12 with the repository's existing puzzle dependencies. The exact local archives are the step 2099 frozen pilot protocol, input and output seals, the step 2096 development input manifest, the dependencies pinned by `tr2087_build.py`, and the supplied synthetic geometry and public books pinned in `STAGE1_PROTOCOL.json`.

Run in a new checkout with the pinned task sources and archived inputs. Give `START.json` a fresh UTC timestamp, `awake_start` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, `hard_awake_s` of 14,400 and the locally measured free bytes. Use the same seed namespace. CPU-capped replay work can vary with host timing.

```sh
python -B scripts/ss2104_runtime.py intake
python -B scripts/ss2104_support.py freeze
python -B scripts/ss2104_support.py pilot
```

The intake rebuilds with the frozen upstream recipes and runs the archived P-EN2 packet through the unchanged reader. The ranker freeze checks the subset-rank algorithm against enumeration and verifies its symbolic coordinate transitions against the independently generated intake sheet. In the power pilot, each native input contains only two sites, the first move and ciphertext. The Python evaluator constructs the relabelled and Separator16 controls and opens the historical evaluator packets only after the output seal. The disclosed Stage 0 archive replay is a separate intake check. The tracked preregistration fixes the Stage 1 scoring source before that replay is graded.

Each top-ten list is retained by hash in `STAGE1_SEAL.json`. The compact `STAGE1.json` includes exact true-support ranks, best and union recall, first-ranked support and point margin. The stage's output seal prevents accidental repetition in place.
