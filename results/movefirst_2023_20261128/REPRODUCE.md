# Reproduce the move-first pilot

Use an isolated macOS arm64 checkout, Apple clang, and the Python 3.12 puzzle
environment. The runner reads four archived synthetic packets from step 2019,
the two pinned language tables from step 2000, and the archived step 2012 binary
and freeze from lane 2. The stage 2019 source and executable pins cover both
the starting-deck solver and its shared bank code.

In the replay checkout, move any old receipt files aside. Keep the replay's
work in the ignored `generated/` directory and set a fresh UTC and awake
start. The `START.json` committed with this run is the historical clock receipt.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results/movefirst_2023_20261128/generated/tmp
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from mf2023_run import OUT, awake, utc, write
now = utc()
write(OUT / "START.json", dict(start_utc=now, anchor_utc=now, start_awake=awake(),
                             awake_cap_s=12600, stage0_cap_s=1500, stage1_cpu_cap_s=1800,
                             total_search_cpu_target_s=9000, max_workers=2))
PY

python -B scripts/mf2023_run.py intake
python -B scripts/mf2023_run.py toys
python -B scripts/mf2023_run.py pilot-aux
python -B scripts/mf2023_run.py pilot
python -B scripts/mf2023_run.py tails
python -B scripts/mf2023_run.py audit
```

The move worker's input contains the sizes and known prefixes as glyph and flag
pairs. In search mode it receives no deck, move or reader sites. In probe mode
each complete diagnostic row follows the prefix packet. The deck controls
add one supplied move to each full practice packet. The archived English
rerun uses the original search seed and CPU cap with a new awake deadline.
CPU caps can change the number of proposals or rows reached on replay.
The auxiliary pass checks sizes 2 and 3 and audits the sampled complete
rows using literal coordinate decks. The main pilot determines G1.
