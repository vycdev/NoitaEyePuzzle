"""Step478 restricted projection of the pinned step444 answer-free exporter.

Only original S/H and saved sampler receipt survive. Saved-null S/H, answers,
keys and scores are never written by this task.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / 'protected_block_null_complete_audit_20261030'
PRODUCER = Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030')
NAMES = ('PROTOCOL.json', 'FREEZE.json', 'INPUT_CLOSURE.json',
         'GENERATED_MANIFEST.json', 'block_null.cjs', 'encoders.cjs', 'REPRODUCE.md')


def blob(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


FIELDS = ('trial', 'id', 'control', 'language', 'S', 'H', 'null_receipt')


def project(lines, expected=64, artificial=False):
    """Same serialization/projection/grouping route for artificial and saved inputs."""
    rows = []
    for line in lines:
        d = json.loads(line)
        rows.append({k: d[k] for k in FIELDS if k in d})
    assert len(rows) == 2*expected, 'record count'
    groups = {}
    for row in rows:
        assert row['language'] in (('artificial',) if artificial else ('en', 'fi'))
        assert row['id'] in ('K0', 'K0_NULL')
        assert row['control'] == (row['id'] == 'K0_NULL')
        assert isinstance(row['H'], list)
        assert len(row['S']) == 9 or artificial
        groups.setdefault(row['trial'], []).append(row)
    assert len(groups) == expected, 'identity count'
    pairs = []
    for trial in sorted(groups):
        group = groups[trial]
        assert len(group) == 2, 'duplicate/missing arm'
        original, null = sorted(group, key=lambda x: x['control'])
        assert original['id'] == 'K0' and null['id'] == 'K0_NULL'
        assert original['language'] == null['language']
        assert len(original['S']) == len(null['S'])
        assert 'null_receipt' in null
        pairs.append({'original': original, 'null': null})
    if not artificial:
        assert {l: sum(p['original']['language'] == l for p in pairs) for l in ('en', 'fi')} == {'en': 32, 'fi': 32}
    return pairs


def export(out):
    pins = json.loads((PRIOR / 'SOURCE_PINS.json').read_text())['pins']
    for name in NAMES:
        assert blob(PRODUCER / name) == {k: pins[name][k] for k in ('bytes', 'sha256')}, name
    assert blob(PRIOR / 'block_null.cjs') == {k: pins['block_null.cjs'][k] for k in ('bytes', 'sha256')}, 'pinned null law'
    encoder_source = (PRODUCER / 'encoders.cjs').read_text()
    rng = encoder_source[encoder_source.index('function rng('):encoder_source.index('\nfunction shuffle')]
    extracted = "'use strict';\nconst crypto=require('crypto');\n"+rng+"\nmodule.exports={rng};\n"
    assert (PRIOR / 'encoders.cjs').read_text() == extracted, 'exact RNG-only extraction'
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
    pairs = project(path.read_text().splitlines())
    originals = restrict(pairs)
    (out / 'projection.jsonl').write_text(''.join(json.dumps(p, separators=(',', ':')) + '\n' for p in originals))
    receipt = {'input': str(path), **actual, 'pairs': 64, 'language_pairs': {'en': 32, 'fi': 32},
               'export': blob(out / 'projection.jsonl'), 'fields': ['trial', 'id', 'language', 'S', 'H', 'path_metadata'],
               'order': 'ascending original trial, unique K0/K0_NULL arms',
               'H_policy': 'original.H constructs; saved-null S/H omitted entirely'}
    dump(out / 'input.json', receipt)
    return originals


def restrict(pairs):
    return [dict(trial=p['original']['trial'], id=p['original']['id'],
                 language=p['original']['language'], S=p['original']['S'], H=p['original']['H'],
                 path_metadata=dict(rng_tags=[370000000, 'block-null', p['original']['trial'], p['original']['id']],
                                    saved_null_receipt=p['null']['null_receipt'])) for p in pairs]
