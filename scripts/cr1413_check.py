"""Exhaustive seven-card copy checks and frozen 1393 branch-prefix replay."""
import hashlib
import itertools
import json

from cr1413_common import (
    FRESH, OUT, ROOT, WORK, asset, begin, checkpoint, classes_match, closure, load,
    physical, pin, recipe, revealed, setup, verify,
)
from cr1413_prepare import encode_ties, run, write_native


def brute(n, a, packet, groups):
    env = recipe()
    identity = tuple(range(n))
    readers = env['readers'](n, a)
    rows = [row for row in itertools.permutations(identity)
            if env['defect'](row) in (0, 2)
            and all((row[r]+1) % n != readers[1] for r in readers)]
    read = {site: x for x, site in enumerate(readers)}
    count = 0
    texts = set()
    for deck in itertools.permutations(identity):
        if any(row[0] >= 0 and deck[readers[row[0]]] != ct[0]
               for row, ct in zip(packet['crib'], packet['ciphertext'], strict=True)):
            continue
        for move in rows:
            inverse = [env['inverse']([(v+1) % n for v in row]) for row in [identity, move]]
            text = []
            for ct, known in zip(packet['ciphertext'], packet['crib'], strict=True):
                sites = env['inverse'](deck)
                body = []
                for card, crib in zip(ct, known, strict=True):
                    x = read.get(sites[card])
                    if x is None or (crib >= 0 and x != crib):
                        break
                    body.append(x)
                    sites = [inverse[x][v] for v in sites]
                if len(body) < len(ct):
                    break
                text.append(body)
            count += 1
            if len(text) == len(packet['ciphertext']) and classes_match(text, groups):
                texts.add(bytes(itertools.chain.from_iterable(text)))
    return texts, count, len(rows)


def toy(binary):
    n, a = 7, 2
    fixtures = [
        ([[0,1,0,1], [0,1,0,0], [1,0,0,1]],
         [[0,1,-1,-1], [0,-1,-1,-1], [1,-1,-1,-1]],
         [[(0,1),(2,3)], [(0,2),(1,2),(2,2)]]),
        ([[0,1,1,0], [0,1,0,0], [1,0,0,0]],
         [[0,1,-1,-1], [0,-1,-1,-1], [1,-1,-1,-1]],
         [[(0,0),(2,3)], [(0,3),(1,3),(2,2)]]),
    ]
    results = []
    for i, (text, known, groups) in enumerate(fixtures):
        draw = recipe()['uniform_key'](14130900000+i, n, a)
        ciphertext = physical(text, draw, n=n, a=a)
        original = dict(ciphertext=ciphertext, crib=known, language='en')
        for mode in ('base', 'propagated', 'ties'):
            use = groups if mode == 'ties' else []
            effective = closure(list(map(len, text)), groups, known) if mode != 'base' else known
            packet = dict(original, crib=effective)
            assert classes_match(text, use)
            expected, keys, row_count = brute(n, a, packet, use)
            stub = WORK / f'toy_{i}_{mode}'
            src, out, eq = (stub.with_suffix(ext) for ext in ('.txt', '.json', '.ties'))
            write_native(src, packet, 30, n=n, a=a, beam=0)
            encode_ties(eq, use)
            run([binary, src, out, '--ties', eq], stub.name, 45)
            native = load(out)
            assert native['status'] == ('ALL' if expected else 'UNSAT'), native['status']
            assert native['beam_pruned'] == 0
            saved = out.with_suffix('.json.texts.jsonl')
            actual = {bytes(itertools.chain.from_iterable(json.loads(line)['witness']['plaintext']))
                      for line in saved.read_text().splitlines()}
            assert actual == expected, (i, mode, len(actual), len(expected))
            results.append(dict(fixture=i, arm=mode, keys=keys, legal_rows=row_count,
                                certificates=len(actual), expanded=native['expanded'],
                                known_positions=sum(x >= 0 for row in effective for x in row)))
    assert any(results[i+2]['certificates'] < results[i+1]['certificates']
               for i in range(0, len(results), 3)), results
    return results


def prefix(binary):
    source, _ = revealed()
    packet = WORK / 'prefix_input.txt'
    lines = (ROOT / verify(source)['path']).read_text().splitlines()
    header = lines[0].split()
    header[3] = '1800'
    lines[0] = ' '.join(header)
    lines[-6] = str(asset('lm_en.bin').relative_to(ROOT))
    lines[-3] = str(asset('S_en.bin').relative_to(ROOT))
    lines[-1] = '- 5500 frequent'
    packet.write_text('\n'.join(lines) + '\n')
    baseline = load(FRESH / 'STAGE0.json')['benchmark']['runs']['1393']['prefix_sha256']
    frozen = None
    controls = []
    for name, exe, args in (
        ('base', asset('refill'), []), ('ties', binary, ['--ties', WORK / 'empty.txt']),
    ):
        dst = WORK / f'prefix_{name}.json'
        run([exe, packet, dst, *args], f'prefix_{name}', 500)
        native = load(dst)
        assert native['status'] == 'NODE_LIMIT' and native['expanded'] == 5500
        log = dst.with_suffix('.json.expansions.jsonl')
        with log.open('rb') as reader:
            rows = [reader.readline() for _ in range(5000)]
        assert all(row.endswith(b'\n') for row in rows)
        digest = hashlib.sha256(b''.join(rows)).hexdigest()
        assert digest == baseline
        if frozen is None:
            frozen = rows
        else:
            assert rows == frozen
        controls.append(dict(arm=name, prefix_sha256=digest, records=len(rows), native=pin(dst),
                             branches=pin(log), seconds=native['elapsed_seconds'],
                             frontier_cap=native['frontier_cap']))
    assert controls[0]['frontier_cap'] == controls[1]['frontier_cap']
    return dict(packet=pin(packet), historical_1412_sha256=baseline, arms=controls)


def main():
    begin('CHECKS_BEGIN', required=150)
    seal = load(OUT / 'INPUTS.json')
    for spec in (seal['protocol'], seal['ties'], seal['native_ties'], seal['empty_ties']):
        verify(spec)
    protocol = load(OUT / 'PROTOCOL.json')
    binary = ROOT / verify(protocol['native_build']['binary'])['path']
    tiny = toy(binary)
    traced = prefix(binary)
    checkpoint('STAGE1', status='PASS', inputs=pin(OUT / 'INPUTS.json'),
               planted_all_nine_roundtrips=36, toy=tiny, prefix=traced)


if __name__ == '__main__':
    setup()
    main()
