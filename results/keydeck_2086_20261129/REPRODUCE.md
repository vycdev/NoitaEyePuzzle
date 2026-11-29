# Reproduce step 2086

The committed [protocol](PROTOCOL.json), [menu freeze](MENU_FREEZE.json), and per-case receipts specify the public sources, draws, rules and checks. Use Python 3.12 with python-sat and clang++ on Apple Silicon. The scorer uses NEON on that platform and has a scalar C++ fallback. The 16-, 24-, 32- and 48-clock tests share the same opening-node geometry.

## Replay the records

Run from the repository root. These checks open the committed menu and practice receipts.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from kd2086_execute import verify_pilot
from kd2086_menu import open_menu
from kd2086_run import OUT, read
ranks, rows = open_menu()
for stage, phase in ((1, 'natural'), (2, 'keyword')):
    receipt = read(OUT / f'STAGE{stage}.json')
    assert verify_pilot(receipt['cases'], phase, receipt['cutoff']) == receipt['rates']
    print(stage, receipt['status'], receipt['rates'])
print(len(rows), 'menu decks')
PY
```

The menu file holds each complete rank permutation, its index and an exact source declaration. The packed-rank hash covers the 83 bytes per line in menu order. Deduplication removes identical ranks and any rank in the affine orbit of F or F2. The public source files used for the dictionary were restored to the original archived hashes, including the October line endings. The exact game-derived dictionary components require the archived assets. The earlier 1,176-key rows supply the recorded part used here.

## Regenerate the synthetic sheets

The four named public books must match the protocol pins. Set up the scratch directory and compile the same scorer before replaying a sheet. This example checks the receipt for the first size-8 English keyword sheet and its matched uniform reset, without opening the Eye source.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from kd2086_menu import open_menu
from kd2086_run import (
    OUT, SOURCE, LIBRARY, WORK, awake, compile_library, environment, read, score_pair,
)
environment(WORK / 'tmp')
compile_library(SOURCE, LIBRARY)
ranks, _ = open_menu()
saved = read(OUT / 'STAGE2.json')['cases'][0]
replay = score_pair('keyword', 8, 'en', 0, ranks, (32,), awake()+120)
assert replay['sheet']['cipher_sha256'] == saved['sheet']['cipher_sha256']
assert replay['relabellings_sha256'] == saved['relabellings_sha256']
assert replay['keyed'][32]['p'] == saved['keyed']['32']['p']
assert replay['random_reset'][32]['p'] == saved['random_reset']['32']['p']
PY
```

The per-sheet manifests retain the source offsets and slice, selected deck index, advance, reader sites and the hashes of both resets, plaintext, movement rows, ciphertext and all relabellings. The runner regenerates them from the stage, size, language and sheet index. The two shard workers use alternating indices. Stage 0 is the archived Eye regression. Stage 3 reads the published puzzle input once after recording the powered-menu release.

## Rebuild the menu from source

The freeze's deck count fixes the replay of the timing-dependent size decision.
Use the named tracked receipts and the exact locally restored dictionary lists.
If the latter are absent, in a disposable checkout with a fresh step clock and
scratch folder, install `wordfreq==3.1.1` into `generated/kd2086/deps` and run
`scripts/kd2086_words.py`. The pin check verifies the public lists before use.
Recompute the candidate order independently of the original benchmark:

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from itertools import islice
from unittest.mock import patch
import kd2086_menu as menu
from kd2086_run import awake
with patch.object(menu, 'stage_clock', return_value=awake()+120):
    generated, *_ = menu.sample_menu()
_, saved = menu.open_menu()
for row, (rank, origin) in zip(saved, islice(generated.items(), len(saved)), strict=True):
    assert row['rank'] == rank.hex()
    assert menu.json.loads(menu.json.dumps(origin)) == row['source']
PY
```
