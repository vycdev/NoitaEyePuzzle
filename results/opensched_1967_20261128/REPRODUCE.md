# Reuse the opening schedule handoff

The compact handoff stores the canonical first 24 glyph labels, the three frozen cost tables and the completed census status. It contains no guessed letters or key. The exact rank generator loads this file and can start at any one-based rank.

```sh
python -B scripts/os1967_handoff.py 12 EN12 --limit 10
python -B scripts/os1967_handoff.py 24 FI16 --start 100001 --limit 20
```

Each JSONL row gives the rank, integer prior cost, the space offsets for the nine bodies in `HANDOFF.json` order, and forced cross-body equalities as pairs of `[body_index, cell_offset]`. Both indices start at zero, and cell zero is the first body glyph after the frame. The generator exact-counts on demand and unpacks ranks without iterating through preceding schedules. It uses only Python's standard library and the handoff.

## Synthetic replay

Use Python and OR-Tools versions recorded in `RULE.json`. From the repository root put all scratch and caches in `results/opensched_1967_20261128/generated/`. This command reconstructs the ignored practice packet and verifies its original checksum without opening the Eye input or changing the stage receipts.

```sh
mkdir -p results/opensched_1967_20261128/generated
export TMPDIR="$PWD/results/opensched_1967_20261128/generated"
export XDG_CACHE_HOME="$TMPDIR"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PYTHONPATH=scripts python -B - <<'PY'
import json
from hashlib import sha256

from mk1961_practice import build_template
from nc1957_run import digest, read
from os1967_cases import CORPORA, control, plant, space_masks, words
from os1967_run import INPUTS, OUT, ROOT, opening_labels, setup

frozen = read(OUT / 'RULE.json')
frame = setup(frozen)
tick = lambda: None
template = build_template(frame, tick)
corpora = {lang: words(ROOT / path) for lang, path in CORPORA.items()}
packets = []
for kind, seeds in frozen['seeds'].items():
    for i, seed in enumerate(seeds, 1):
        glyphs, ranks, info = (plant(frame, corpora[kind], seed, tick)
                              if kind in corpora else control(frame, kind, template, seed, tick))
        visible = opening_labels(glyphs)
        packets.append(dict(tag=f'{kind}-{i}', kind=kind, glyphs=visible, info=info,
                            source_masks=space_masks(ranks, 24),
                            cipher_sha256=digest(glyphs), opening_sha256=digest(visible)))
payload = (json.dumps(packets, indent=2, sort_keys=True) + '\n').encode()
assert sha256(payload).hexdigest() == read(OUT / 'STAGE1.json')['practice_sha256']
if INPUTS.exists():
    assert INPUTS.read_bytes() == payload
else:
    INPUTS.write_bytes(payload)
PY
```

The [original protocol](RULE.json) and [implementation amendment](REFREEZE.json) were both on origin before Eye access. The synthetic inputs were regenerated and compared byte for byte across the two implementations. The frozen Eye access and result receipts are `EYE_ACCESS.json` and `STAGE3.json`.
