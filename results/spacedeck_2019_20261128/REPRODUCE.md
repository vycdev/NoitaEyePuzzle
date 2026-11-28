# Reproduce step 2019

Run in an isolated macOS arm64 checkout with Python 3.12 and Apple clang. The exact commands and SHA-256 pins for both archived builds are in [STAGE0.json](STAGE0.json). The required prior inputs are the pinned build, packet, evaluator and public-book paths in the step 2008 and 2012 archives in lane 2. Step 2014 is a comparison receipt. All experiment inputs are synthetic. The only framing read is the pinned geometry in step 1761.

With a fresh clock, no existing stage folders and the committed script versions:

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/sd2019_run.py start
python -B scripts/sd2019_run.py intake
python -B scripts/sd2019_run.py freeze
```

Commit and push the new freeze before drawing any case. For a replay of the historical freeze, retain that committed protocol and its exact binaries and input pins, reset the clock in the isolated replay checkout, and use empty run directories.

```sh
python -B scripts/sd2019_run.py pilot
# Run panel only after a passing STAGE2.json.
python -B scripts/sd2019_run.py panel
```

The window wire contains a seed, CPU cap and awake deadline, body lengths and ciphertext, unique aligned detector pairs, and the space decisions. The reader wire contains just the selected legal deck, unit advance, budget, seed and glyphs. The reader always gets both pinned language models. Timing-based proposal counts can change with execution speed. The exact known-key and toy comparisons are deterministic.
