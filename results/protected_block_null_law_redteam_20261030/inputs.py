"""Exact allowlist authentication and answer-free export; never import a factory."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRODUCER = Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030')
NAMES = ('PROTOCOL.json', 'FREEZE.json', 'INPUT_CLOSURE.json',
         'GENERATED_MANIFEST.json', 'block_null.cjs', 'encoders.cjs', 'REPRODUCE.md')


def blob(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


def export(out):
    pins = json.loads((ROOT / 'SOURCE_PINS.json').read_text())['pins']
    for name in NAMES:
        assert blob(PRODUCER / name) == {k: pins[name][k] for k in ('bytes', 'sha256')}, name
    manifest = json.loads((PRODUCER / 'GENERATED_MANIFEST.json').read_text())
    entries = manifest.get('files', manifest.get('products', []))
    if not entries:
        entries = next(v for v in manifest.values() if isinstance(v, list))
    entry = next(x for x in entries if x['path'] == 'generated/main/main_packets.jsonl')
    path = PRODUCER / entry['path']
    actual = blob(path)
    assert actual == {k: entry[k] for k in ('bytes', 'sha256')}
    # Parse the authenticated serialization only to project the authorized fields.
    # No pt/key/score is inspected, retained, hashed separately, or exported.
    rows = []
    for line in path.read_text().splitlines():
        d = json.loads(line)
        rows.append({k: d[k] for k in ('trial', 'id', 'control', 'language', 'S', 'H', 'null_receipt') if k in d})
    assert len(rows) == 128
    groups = {}
    for row in rows:
        assert row['language'] in ('en', 'fi')
        assert row['id'] in ('K0', 'K0_NULL')
        assert row['control'] == (row['id'] == 'K0_NULL')
        groups.setdefault(row['trial'], []).append(row)
    assert len(groups) == 64
    pairs = []
    for trial, group in groups.items():
        assert len(group) == 2
        original, null = sorted(group, key=lambda x: x['control'])
        assert original['language'] == null['language']
        assert len(original['S']) == len(null['S']) == 9
        assert 'null_receipt' in null
        pairs.append({'original': original, 'null': null})
    assert sum(p['original']['language'] == 'en' for p in pairs) == 32
    (out / 'pairs.jsonl').write_text(''.join(json.dumps(p, separators=(',', ':')) + '\n' for p in pairs))
    receipt = {'input': str(path), **actual, 'pairs': 64, 'language_pairs': {'en': 32, 'fi': 32},
               'export': blob(out / 'pairs.jsonl'), 'fields': ['trial', 'id', 'control', 'language', 'S', 'H', 'null_receipt']}
    dump(out / 'input.json', receipt)
    return pairs
