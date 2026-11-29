# Reproduce step 2066 Stage 0

On macOS arm64, use the repository's Python environment and the archived Apple clang toolchain. Initialize a fresh `START.json` awake-clock anchor for a new audit. Run from the repository root.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ss2066_audit.py
```

The audit compiles the hash-pinned reader into `generated/` and rebuilds the two models from the public corpus files listed in the step-2000 protocol. It reads only the four named baseline packets and corresponding synthetic practice answers from step 2063. It reconstructs the ten archived fresh step-2056 inputs from the two public books pinned in its freeze and compares the original sealed hashes. It also uses the frozen synthetic framing loaded by the archived practice generator. The audit has no cipher-recovery stage. It uses no other clone.

`STAGE0.json` pins the rebuilt executable and language tables, the retained native known-key and zero-search input/output pairs, and the original step-2063 practice sheets. The step-2056 input checks verify the historical packet pins without overwriting those packets. The duplicate stop precedes Gate B and P10, so it produced no ss2066-v1 portfolio build, fresh P10 sheets or P10 transcripts.
