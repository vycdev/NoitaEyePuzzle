"""Extract one already recorded October key-music source link without executing it."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

MEMBER = 'data/entities/animals/boss_alchemist/key_music.lua'
WAK = 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
PRIOR = 'results/tier1_alchemy_linked_locator_20261011'
INDEX_SHA = 'a68b903dfc76bc20401f0e10251b3eea4ac51a0ca737777f720a205e15f5aa83'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'canonical_LF_sha256': hashlib.sha256(raw.replace(b'\r\n', b'\n').replace(b'\r', b'\n')).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    if out.exists():
        raise ValueError('Use a fresh owned output directory; historical receipts are preserved')
    prior = root / PRIOR
    result = json.loads((prior / 'RESULT.json').read_text(encoding='utf-8-sig'))
    rel = 'generated/DEPENDENCY_STATE.json'
    state_bytes = (prior / rel).read_bytes()
    assert pin(state_bytes) == {k: result['generated_manifest'][rel][k] for k in pin(state_bytes)}
    state = json.loads(state_bytes.decode('utf-8-sig'))
    targets = [x for x in state['cap']['pending_exact_targets'] if x['member'] == MEMBER]
    assert len(targets) == 1
    target = targets[0]
    assert target['bytes'] == 1704 and target['offset'] == 16775872
    origins = target['origin_links']
    assert len(origins) == 1 and origins[0]['origin_member'] == 'data/entities/animals/boss_alchemist/key.xml'
    assert origins[0]['line'] == 90 and origins[0]['literal_target'] == MEMBER
    out.mkdir(parents=True)
    (out / 'generated').mkdir()
    inp = {'date': '2026-10-11', 'purpose': 'One source-only music-secret mechanism locator',
           'owned_paths': ['scripts/source_crystal_key_mechanism.py', str(out)],
           'allowlist_recorded_before_payload': [WAK, MEMBER],
           'prior_result': {'path': PRIOR + '/RESULT.json', **pin((prior / 'RESULT.json').read_bytes())},
           'origin_receipt': {'path': PRIOR + '/' + rel, **pin(state_bytes)},
           'target_recorded_before_payload': target, 'execution_source': pin(Path(__file__).read_bytes()),
           'limits': ['One member only; no linked file or native payload', 'No Eye input, cipher trial or game/Lua execution',
                      'No full archive hash recomputation', 'No attribution or Eye rule inferred from a music filename']}
    save(out / 'INPUTS.json', inp)
    wak = root / WAK
    assert wak.stat().st_size == 34614072
    with wak.open('rb') as f:
        header = f.read(654784)
        assert len(header) == 654784 and hashlib.sha256(header).hexdigest() == INDEX_SHA
        assert struct.unpack_from('<4I', header) == (0, 12144, 654784, 0)
        cursor, found, names = 16, [], set()
        for _ in range(12144):
            offset, size, n = struct.unpack_from('<3I', header, cursor)
            cursor += 12
            name = header[cursor:cursor+n].decode('utf-8')
            cursor += n
            assert name not in names and name.startswith('data/') and '..' not in name.split('/')
            assert offset >= 654784 and offset + size <= 34614072
            names.add(name)
            if name == MEMBER:
                found.append((offset, size))
        assert cursor == 654784 and found == [(target['offset'], target['bytes'])]
        f.seek(target['offset'])
        raw = f.read(target['bytes'])
    assert len(raw) == target['bytes']
    raw.decode('utf-8-sig')
    files = {'generated/key_music.lua': raw, 'generated/EXECUTED_SOURCE.py': Path(__file__).read_bytes()}
    for rel, data in files.items():
        (out / rel).write_bytes(data)
    save(out / 'RESULT.json', {'date': '2026-10-11', 'status': 'EXTRACTED - semantic inspection pending',
                             'members': 1, 'member_bytes': len(raw), 'Eye_input_reads': 0, 'cipher_trials': 0,
                             'target': MEMBER, 'target_pin': pin(raw), 'execution_source': pin(Path(__file__).read_bytes()),
                             'archive_header_index_pin': pin(header), 'generated_manifest': {k: pin(v) for k, v in files.items()},
                             'regeneration': 'python -X utf8 scripts/source_crystal_key_mechanism.py --root <pinned-root> --out <fresh-output>',
                             'dependencies': 'Python standard library; pinned existing October archive and exact prior origin receipt',
                             'seeds': None, 'semantic_credit': 'Requires actual text inspection; extraction alone supplies no conclusion'})
    print(json.dumps({'status': 'EXTRACTED', 'members': 1, 'bytes': len(raw), 'sha256': pin(raw)['sha256']}))


if __name__ == '__main__':
    main()
