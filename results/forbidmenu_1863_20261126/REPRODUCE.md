# Step 1863 reproduction

The staged commands used macOS arm64, Apple clang in C++20 mode, and Python 3.12.
The driver uses the Mac uptime-raw clock and limits each native timing pilot to
180 seconds. The original front search used the full interval engine. The
retry enabled the front projection in the same engine.

The experiment starts with a fresh task receipt directory and an ignored
`generated/tmp` beneath it. `START.json` gives the UTC and uptime origins
and the 10,800-second limit. Set `TMPDIR`, `TEMP`, `TMP`,
`XDG_CACHE_HOME`, and `CLANG_MODULE_CACHE_PATH` to that ignored path.
Use `-B` to keep Python from writing bytecode.

```sh
python -B scripts/fm1863_pins.py
python -B scripts/fm1863_sources.py
python -B scripts/fm1863_census.py
python -B scripts/fm1863_census.py front
python -B scripts/fm1863_tiny.py
python -B scripts/fm1863_run.py freeze
```

The freeze command selects the longest completed width from the pilot,
with minimum nine and maximum twelve. It pins the native checker,
physical oracle, practice generator, archived public corpus audit, framing,
and every minimal forbidden core. The protocol was committed and pushed
before any full-size practice draw. The following command verifies the
published freeze, runs the supplied-key soundness cohort, then generates
the paired power controls and fresh true-menu plants.

```sh
python -B scripts/fm1863_run.py practice
```

The language and control parameters, seed namespace, control
conditioning and advancement order are in [FREEZE.json](FREEZE.json).
The four exact public source editions can be recreated from
[SOURCES.json](SOURCES.json). No generated key or practice text needs to
be retained. The compiled programs and logs can be recreated from the
sources and the commands above. The compact results pin their hashes or
record their deterministic inputs.

The Eye stage was a single use of the powered-menu rule on a hash-pinned
public input. Its committed stage-start receipt and ignored marker guarded
against repetition. The tracked stage-start receipt remains after cleanup.
Use [STAGE3.json](STAGE3.json) for the recorded result.
