# Reproduce step 2021

Use Python 3.12 and Apple Clang on macOS. The intake builds the two native executables using the tracked step 2017 patch and the unchanged body of its probe function. The five public books are the reader's pinned training texts. Each curve uses the same nine-body synthetic packet as its archived search. The control reference schedules come from the matched source sheets identified in the plan. [Intake and input pins](STAGE0.json) · [Word-length prior](PRIOR.json) · [Pilot plan](STAGE1_PLAN.json)

For a fresh reproduction checkout with the named sibling clones and ignored archives in place, set a fresh local awake clock. Use the start file schema in the committed receipt and remove only the reproduction checkout's stage-start receipts. Run the intake first because the pilot checks its PASS receipt. [Original start](START.json)

```shell
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/bt2021_run.py intake
python -B scripts/bt2021_run.py pilot
```

The seed for a sample is the first eight SHA-256 bytes of `bt2021/<case>/<depth-label>`, interpreted as an unsigned big-endian integer. The prior orders a weighted sample of distinct wrong 8-bit strings. It gives the first 200 strings to the headline test and puts the remaining 55 after them in the retained plant inputs. The first string in every group is the evaluator reference. With the binary and a retained curve wire, its output is also reproducible without training or opening the source text. CPU timings and a CPU-capped frontier can change across machines.

```shell
banktree=results/banktree_2021_20261128/generated
"$banktree/bt2021" < "$banktree/curve-en2.in"
```

For a retained DFS wire, replace the third field of its first line with a future `CLOCK_UPTIME_RAW` deadline while keeping the second field at 300 CPU seconds. The DFS wire contains the glyphs, supplied move, shared-node order and prior. The curve wire also contains the fixed reference prefixes and continuation order. The exact hashes, sizes and filenames are in the retention receipt. [Retained files](RETAINED.json)
