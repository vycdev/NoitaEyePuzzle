# Reproduce the step 2088 literal-deck screen

Run from the repository root with Python 3.12, python-sat and clang++ on Apple
Silicon. The scoring library has a scalar fallback. The runner uses at most
two scoring threads. The [menu build](MENU_BUILD.json) names the exact public
word lists, historical recipes, permutation sources and their hashes. For a
missing input use the restoration instructions and historical hashes in
[step 2086's reproduction notes](../keydeck_2086_20261129/REPRODUCE.md).
The four pilot books are the named plant and reference editions in
[step 1799's source audit](../gaplayout_1799_20261126/PILOT_PROTOCOL.json).
The [protocol](PROTOCOL.json) pins the particular local copies.

## Check the pilot without opening the Eyes

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from kf2088_run import OUT, audit_pilot, read, verify_protocol
frozen, ranks = verify_protocol()
receipt = read(OUT/'STAGE1.json')
rates, largest = audit_pilot(receipt['cases'], frozen)
assert rates == receipt['prefix_rates']
assert largest == receipt['largest_powered_tested_prefix']
print(len(ranks)//83, rates, largest)
PY
```

The 60 manifests fix source offsets, readers, reset indices and advances
and give digests for source tokens, moves, resets, ciphertexts and
permutations. The synthetic ciphertexts can be regenerated without reading
or fitting any Eye glyphs. One full paired replay is:

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from kf2088_run import *
environment(WORK/'replay-tmp')
old.compile_library(SCORE, WORK/'score.dylib')
frozen, ranks = verify_protocol()
saved = read(OUT/'STAGE1.json')['cases'][0]
m = saved['sheet']
replay = score_pair(m['size'], m['language'], m['sheet'], ranks, frozen['prefix_sizes'], awake()+300)
for key in ('sheet', 'prefixes', 'relabel_sha256'):
    assert old.digest(replay[key]) == old.digest(saved[key])
print('Pair reproduced')
PY
```

The pilot uses the uniform-reset body as a reference for the shared draws.
A reset permutation renames every glyph of a whole sheet while keeping the
known plaintext, readers and moves fixed. Composing the iid relabellings with
the bijection gives iid relabellings for the other arm and identical null
maxima. The replay validates one direct paired relabelling per sheet.

## Rebuild the full enumeration and frozen menu

The selected menu files stay in ignored `generated/`. To regenerate them
without rewriting any receipt, rerun the menu builder in an empty ignored
directory as below. Temporary peak space is about 7 GB. The binary partitions
the full ranks by a fast hash and compares all 83 rank bytes for uniqueness
and archived overlap. For the corpus candidates it preserves the exact
language-specific unions and 2086 spelling recipes. The output records the
first source in the frozen order that supplied each exact deck. Frequency ties
keep the source's stable order. An absent original game dictionary edition
is recorded in the build receipt.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import kf2088_menu as m
import kf2088_run as r
from unittest.mock import patch
folder = r.WORK/'replay-menu'
folder.mkdir(exist_ok=False)
r.environment(folder/'tmp')
frozen = r.read(r.OUT/'PROTOCOL.json')
with patch.multiple(m, WORK=folder, POOL=folder/'pool-work',
                    MENU=folder/'MENU.jsonl', PACKED=folder/'MENU.ranks',
                    deadline=lambda stage: r.awake()+1800):
    rebuilt = m.build(forced_cap=frozen['menu_cap'])
for key in ('menu', 'packed'):
    for field in ('bytes', 'sha256'):
        assert rebuilt[key][field] == frozen[key][field]
print('Frozen menu reproduced')
PY
```

For the Eye screen, the committed receipt contains the selected maxima, the
null score histogram and the complete reset order for each of the ten best
settings. The plus-one p-value is the count of null maxima at or above the
observed maximum, plus one, divided by the number of relabellings plus one.
The source order and tie handling are in the [protocol](PROTOCOL.json).
