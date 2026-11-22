# Replay the exact return-clause check

Run from the repository root on macOS with Python 3.12 and `clang++`. The verifier and baseline source pins are in [PROTOCOL.md](PROTOCOL.md). There are no books, answer files, public glyph inputs or packet seeds. The small width-four fixture is specified entirely in the verifier.

```sh
mkdir -p generated/rl1639
printf '*\n' > generated/rl1639/.gitignore
export TMPDIR="$PWD/generated/rl1639"
export CLANG_MODULE_CACHE_PATH="$PWD/generated/rl1639/clang-cache"
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
clang++ -O2 -std=c++17 -dynamiclib scripts/ec1267_oracle.cpp -o generated/rl1639/close0.dylib
deadline=$(python -B -c 'import time; print(time.clock_gettime(time.CLOCK_UPTIME_RAW) + 1500)')
python -B scripts/returnletter83_1639.py \
    --oracle generated/rl1639/close0.dylib \
    --output generated/rl1639/replay.json \
    --deadline-uptime "$deadline"
```

Compare `tiny`, `sparse_fixture` and `disposition` with [PRECHECK.json](PRECHECK.json). The machine timing fields will vary. Copy core indices in the output are zero-based among the active copy edges, excluding the opening assertion. In the original fixture, indices 0 and 1 are `copy:C10`, 2 is `copy:C11`, and 3 is the hypothetical terminal equality. The native oracle receives the latter only for the contradiction probe.
