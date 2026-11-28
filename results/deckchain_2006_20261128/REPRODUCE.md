# Reproduce the step 2006 synthetic deck search

Run from the repository root with the recorded Python 3.12 and Apple clang environment. The frozen source, book and executable fingerprints are in [PROTOCOL.json](PROTOCOL.json). The recorded decks and their independent score and distance evaluations are in [STAGE1.json](STAGE1.json). Nothing in the packet path reads the Eye glyphs.

## Rebuild and check a retained packet

Use the task's ignored directory for the build and all outputs. The original packets use the absolute awake deadline from the original machine boot. Change only the deadline in a copy for a rerun. CPU timing can change how many proposals a rerun completes and which deck it settles on.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
DC2006_WORK=results/deckchain_2006_20261128/generated
mkdir -p "$DC2006_WORK/rebuild"
export TMPDIR="$PWD/$DC2006_WORK/rebuild"
clang++ -O3 -std=c++20 -Wall -Wextra -Werror "$PWD/scripts/dc2006_v1.cpp" \
    -o "$DC2006_WORK/rebuild/dc2006-v1"
PYTHONPATH=scripts python -B - <<'PY'
from pathlib import Path
from ft1578_runtime import awake, free_disk, read, verify

root = Path("results/deckchain_2006_20261128")
work = root / "generated"
verify(read(root / "PROTOCOL.json")["executable"], work / "rebuild/dc2006-v1")
free_disk()
rows = (work / "stage1/solver/en1.in").read_text().splitlines()
fields = rows[0].split()
fields[-1] = str(awake() + 900)
rows[0] = " ".join(fields)
(work / "rebuild/en1.in").write_text("\n".join(rows) + "\n")
PY
"$DC2006_WORK/rebuild/dc2006-v1" < "$DC2006_WORK/rebuild/en1.in" \
    > "$DC2006_WORK/rebuild/en1.out"
```

## Restore the six glyph packets if their ignored copies are missing

Keep the original `START.json` to reconstruct the original packet headers byte for byte. Corpus paths are pinned in the protocol. The original copies came from the exact pinned paths listed in [STAGE0_UNCAPPED.json](STAGE0_UNCAPPED.json). Restore them there or at the site's task-local source paths. The following rebuild creates six inputs in the ignored rebuild folder, verifies them against the original seals, and writes no answer files. No search runs in this command.

```sh
PYTHONPATH=scripts python -B - <<'PY'
from dc2006_run import CONTROLS, OUT, PILOT_CPU, PLANTS, WORK, native_inputs
from dc2006_model import PracticeDraws, book_sources
from ft1578_runtime import free_disk, read, verify

free_disk()
folder = WORK / "rebuild"
folder.mkdir(exist_ok=True)
protocol = read(OUT / "PROTOCOL.json")
seal = read(OUT / "STAGE1_SEAL.json")
sources = book_sources(WORK / "sources")
factory = PracticeDraws("pilot", lambda: None, sources)
for tag in PLANTS:
    label = protocol["pilot"][tag]["draw_label"]
    glyphs, answer, _ = factory.plant(label, tag[:2])
    packet = native_inputs(folder, tag, glyphs, "pilot", PILOT_CPU)
    verify(seal["cases"][tag]["packet"], packet)
    for control_tag, (parent, law) in CONTROLS.items():
        if parent == tag:
            label = protocol["pilot"][control_tag]["draw_label"]
            control, _ = factory.control(label, glyphs, answer, law)
            packet = native_inputs(folder, control_tag, control, "pilot", PILOT_CPU)
            verify(seal["cases"][control_tag]["packet"], packet)
PY
```

The uncapped development comparison used the same eight known-key sheets and the same search settings with the phase-mass cap removed. Its original source and native binary are indexed in [RETAINED.json](RETAINED.json). The final annealer also accepts `--uncapped` for equivalent score calculations. The two variants ran before the blind pilot.
