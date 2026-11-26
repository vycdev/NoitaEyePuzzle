# Reproduce the archived core pilot

Use macOS, Python 3.12 with the loop environment, and `clang++`. The input allowlist is `PINS.json` and the input manifest it pins. The two suffix decks use the prior English menus and the exact order-four model from step 1821. The archived inputs, proposal menus, and the frozen native source need to be present at the paths recorded in `PINS.json` and its references.

Run from the repository root with at least 6 GiB free. The example writes its receipts under the ignored work directory. Use an empty step work directory for the first reproduction. The two public training texts are verified against the archived byte hashes before use.

```sh
mkdir -p generated/shrinkcore_1823/tmp
printf '*\n' > generated/shrinkcore_1823/.gitignore
export TMPDIR="$PWD/generated/shrinkcore_1823/tmp" TEMP="$PWD/generated/shrinkcore_1823/tmp" TMP="$PWD/generated/shrinkcore_1823/tmp"
df -h .
curl -fsSL --max-time 35 -o generated/shrinkcore_1823/pg4537.txt https://ftp.gwdg.de/pub/misc/gutenberg/4/5/3/4537/4537.txt
curl -fsSL --max-time 35 -o generated/shrinkcore_1823/pg7308.txt https://ftp.gwdg.de/pub/misc/gutenberg/7/3/0/7308/7308-8.txt
python -B - <<'PY'
import sys

sys.path.insert(0, 'scripts')
import sc1823_run as job

job.environment(job.WORK / 'tmp')
job.interruptible()
job.OUT = job.WORK / 'replay-receipts'
job.OUT.mkdir()
job.write(job.OUT / 'START.json', dict(utc=job.utc(), start_awake=job.awake(),
                                    hard_awake_seconds=12600, workers=2))
job.stage0()
job.stage1()
PY
```

`CORE_*.json` encodes supplied prefix cells as zero-based indices in message order, counting supplied cells only. A row pin holds a proposed W4 move at its zero-based letter index. Each recorded core names both sets. `NO_PROOF` means the bounded propagation and suffix trace failed to refute the scope. `CAP` means the subproof's awake limit was reached. Neither verdict establishes feasibility. The tiny control seeds are in `STAGE0.json`. Live awake limits may cause the set of capped subproofs to vary with load.
