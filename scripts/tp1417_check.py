"""Build the unchanged comparator and check the exact early tie filter."""
import argparse
import hashlib
import itertools

from cr1413_check import brute
from cr1413_common import FRESH, asset, closure, physical, replay, recipe, revealed
from cr1413_prepare import encode_ties, write_native
from cr1413_run import records
from tp1417_common import (
    OLD, OUT, ROOT, WORK, begin, build, case_inputs, checkpoint, child, load, pin,
    runtime_input, setup, verify,
)


def solve(exe, stem, source, ties, seconds, *, nodes=0, toys=False):
    packet = WORK / f'{stem}.txt'
    out = WORK / f'{stem}.json'
    runtime_input(source, packet, seconds, nodes)
    child([exe, packet, out, '--ties', ties, *(['--retain-all'] if toys else [])],
          WORK / f'{stem}.log', seconds+15)
    return out, load(out)


def certificates(path, packet, groups, cutoff=None):
    meta = list(records(path.with_suffix('.json.certificates.jsonl')))
    selected = [row for row in meta if cutoff is None or row['expanded'] <= cutoff]
    witnesses = {row['rank']: row['witness']
                 for row in records(path.with_suffix('.json.texts.jsonl'))}
    hashes = set()
    for row in selected:
        text = replay(witnesses[row['rank']], packet, groups)
        digest = hashlib.sha256(text).hexdigest()
        assert digest == row['text_sha256']
        hashes.add(digest)
    assert len(hashes) == len(selected)
    return sorted(hashes)


def historical_case(tag):
    arm, _, ties = case_inputs(tag, '3_8')
    packet = load(ROOT / verify(arm['packet'])['path'])
    source = ROOT / verify(arm['native'])['path']
    old_run = load(OLD / f'RUN_{tag}_3_8_ties.json')
    old_seal_pin = verify(old_run['output_seal'])
    old_seal = load(ROOT / old_seal_pin['path'])
    old_meta, = [verify(item) for item in old_seal['artifacts']
                 if item['path'].endswith('/native.json.certificates.jsonl')]
    old_hashes = sorted(row['text_sha256'] for row in records(ROOT / old_meta['path']))
    groups = load(OLD / 'TIES.json')['nonsingleton_classes']
    return packet, source, ties, groups, old_run, old_hashes


def b0():
    begin('B0_BEGIN', 950)
    old_protocol = load(OLD / 'PROTOCOL.json')
    dependencies = [verify(spec) for spec in [old_protocol['writer'], *old_protocol['code'],
                    old_protocol['scores']['worst_message_guard'],
                    *load(OLD / 'STAGE0.json')['assets']]]
    executable = build(False)
    packet, source, ties, groups, original, hashes = historical_case('fi1')
    out, native = solve(ROOT / executable['binary']['path'], 'b0_fi1', source, ties, 900)
    actual = certificates(out, packet, groups)
    assert actual == hashes == [original['returns']['R2']['text_sha256']]
    assert native['status'] == original['native']['status'] == 'ALL'
    assert native['expanded'] == original['native']['expanded']
    checkpoint('B0', boundary=True, status='PASS', build=executable, dependencies=dependencies,
               case='fi1', expanded=native['expanded'], seconds=native['elapsed_seconds'],
               certificate_sha256=actual[0], replayed_messages=9, replayed_characters=1027,
               input=pin(source), native=pin(out))


def toys(exe):
    fixtures = [
        ([[0, 1, 0, 1], [0, 1, 0, 0], [1, 0, 0, 1]],
         [[0, 1, -1, -1], [0, -1, -1, -1], [1, -1, -1, -1]],
         [[(0, 1), (2, 3)], [(0, 2), (1, 2), (2, 2)]]),
        ([[0, 1, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]],
         [[0, 1, -1, -1], [0, -1, -1, -1], [1, -1, -1, -1]],
         [[(0, 0), (2, 3)], [(0, 3), (1, 3), (2, 2)]]),
    ]
    results = []
    for index, (text, known, groups) in enumerate(fixtures):
        draw = recipe()['uniform_key'](14130900000+index, 7, 2)
        packet = dict(ciphertext=physical(text, draw, n=7, a=2), language='en',
                      crib=closure(list(map(len, text)), groups, known))
        expected, keys, rows = brute(7, 2, packet, groups)
        source, ties = (WORK / f'toy_{index}.{ext}' for ext in ('input', 'ties'))
        write_native(source, packet, 30, n=7, a=2, beam=0)
        encode_ties(ties, groups)
        out, native = solve(exe, f'toy_{index}', source, ties, 30, toys=True)
        assert native['status'] == ('ALL' if expected else 'UNSAT')
        assert native['beam_pruned'] == 0
        witnesses = list(records(out.with_suffix('.json.texts.jsonl')))
        actual = {bytes(itertools.chain.from_iterable(row['witness']['plaintext']))
                  for row in witnesses}
        assert actual == expected
        for row in witnesses:
            witness = row['witness']
            assert physical(witness['plaintext'], witness, n=7, a=2) == packet['ciphertext']
        results.append(dict(fixture=index, keys_checked=keys, legal_rows=rows, expanded=native['expanded'],
                            hashes=sorted(hashlib.sha256(text).hexdigest() for text in actual),
                            early=load(out.with_suffix('.json.ties.json'))))
    return results


def prefix(exe):
    source_pin, _ = revealed()
    lines = (ROOT / verify(source_pin)['path']).read_text().splitlines()
    lines[-6] = str(asset('lm_en.bin').relative_to(ROOT))
    lines[-3] = str(asset('S_en.bin').relative_to(ROOT))
    lines[-1] = '- 0 frequent'
    source = WORK / 'prefix_source.txt'
    source.write_text('\n'.join(lines) + '\n')
    empty = ROOT / verify(load(OLD / 'INPUTS.json')['empty_ties'])['path']
    out, native = solve(exe, 'prefix_empty', source, empty, 450, nodes=5500)
    assert native['status'] == 'NODE_LIMIT' and native['expanded'] == 5500
    trace = out.with_suffix('.json.expansions.jsonl')
    old = ROOT / 'generated/cr1413/prefix_ties.json.expansions.jsonl'
    with trace.open('rb') as actual, old.open('rb') as original:
        rows = [actual.readline() for _ in range(5000)]
        assert rows == [original.readline() for _ in range(5000)]
    assert all(row.endswith(b'\n') for row in rows)
    digest = hashlib.sha256(b''.join(rows)).hexdigest()
    assert digest == load(FRESH / 'STAGE0.json')['benchmark']['runs']['1393']['prefix_sha256']
    return dict(input=pin(source), records=5000, prefix_sha256=digest, native=pin(out))


def known_run(exe, tag):
    packet, source, ties, groups, original, hashes = historical_case(tag)
    out, native = solve(exe, f'b1_{tag}', source, ties, 900)
    if native['status'] == 'ALL' and original['native']['status'] == 'ALL':
        matched = None
    else:
        matched = min(native['expanded'], original['native']['expanded'])
        if matched < original['native']['expanded']:
            # The old format lacks per-certificate node counts. Replay to the exact cutoff.
            base = ROOT / verify(load(OUT / 'B0.json')['build']['binary'])['path']
            replay_out, replay_native = solve(base, f'b1_{tag}_matched', source, ties, 1800, nodes=matched)
            assert replay_native['expanded'] == matched
            hashes = certificates(replay_out, packet, groups)
    actual = certificates(out, packet, groups, cutoff=matched)
    assert actual == hashes, (tag, actual, hashes, matched)
    return dict(case=tag, node_cutoff=matched, certificate_hashes=actual, native=pin(out),
                historical_nodes=original['native']['expanded'], expanded=native['expanded'],
                seconds=native['elapsed_seconds'], status=native['status'],
                early=load(out.with_suffix('.json.ties.json')))


def b1():
    begin('B1_BEGIN', 1000)
    executable = build(True)
    exe = ROOT / executable['binary']['path']
    tiny = toys(exe)
    checkpoint('B1_TOY', status='PASS', fixtures=tiny)
    full = [known_run(exe, tag) for tag in ('fi1', 'en0')]
    checkpoint('B1_TIED', status='PASS', runs=full)
    trace = prefix(exe)
    checkpoint('B1', boundary=True, status='PASS', build=executable, toy=tiny,
               tied_runs=full, empty_prefix=trace)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('b0', 'b1'))
    args = parser.parse_args()
    setup()
    {'b0': b0, 'b1': b1}[args.stage]()
