# Retained practice packets

Keep these four files beneath this directory's ignored `generated/` folder.
The stage receipts record exact sizes and SHA-256 digests in their `packets`
fields.

| Packet | Receipt |
| --- | --- |
| `short_bridges-correctness.json` | [STAGE1_short_bridges.json](STAGE1_short_bridges.json) |
| `short_bridges-pilot.json` | [STAGE2_short_bridges.json](STAGE2_short_bridges.json) |
| `overlap_drop-correctness.json` | [STAGE1_overlap_drop.json](STAGE1_overlap_drop.json) |
| `overlap_drop-pilot.json` | [STAGE2_overlap_drop.json](STAGE2_overlap_drop.json) |

Each packet contains the synthetic source, zero-based space times, glyphs and
known keys. The four books and every seed are pinned in [FREEZE.json](FREEZE.json).
The source builder uses the archived Gutenberg copies under the exact paths
recorded there, with its existing earlier lane 1 corpus fallback. Use Python
3.12.15 and python-sat 1.9.dev17 with CaDiCaL 1.9.5, as in the original run.

Run from the repository root to regenerate a second local copy of the four
practice packets. The regenerated copies land in an empty
`generated/regenerated` folder. This command invokes the synthetic builder only.

```sh
st2015_gen="$PWD/results/spacetrace_2015_20261128/generated"
mkdir -p "$st2015_gen"
TMPDIR="$st2015_gen" TEMP="$st2015_gen" TMP="$st2015_gen" \
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH="$PWD/scripts" \
"$HOME/eyeloop/venv/bin/python" -B - <<'PY'
import st2015_run as run

frozen = run.read(run.OUT / "FREEZE.json")
assert all(run.pin(run.ROOT / p) == pin for p, pin in frozen["files"].items())
run.check_disk()
run.start_record = lambda: {"conservative_uptime_origin": anchor, "hard_awake_seconds": 10800}
anchor = run.clock_gettime(run.CLOCK_UPTIME_RAW)
run.WORK = run.WORK / "regenerated"
run.WORK.mkdir()
for name in run.CANDIDATES:
    for number, phase in ((1, "correctness"), (2, "pilot")):
        _, output = run.draw(name, phase, frozen)
        expected = run.read(run.OUT / f"STAGE{number}_{name}.json")["packets"]
        assert all(output[k] == expected[k] for k in ("bytes", "sha256"))
PY
```
