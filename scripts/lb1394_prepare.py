"""Assemble exact, separately stored solver packets and revealed synthetic answers."""
import argparse
import shutil
from pathlib import Path

from lb1394_common import (
    ALPHABET, ASSETS, BULK, NAMES, PREFIXES, READERS, RECEIPTS, ROOT,
    awake, evaluate_witness, free_disk, load, parse_packet, pin, prefix_graph,
    rows, utc, validate_framing, verify_pin, write,
)

LANE1 = ROOT.parent / 'NoitaEyePuzzle'
OLD_COPY = ROOT / 'generated/pc1372_copy'
FAIR = ROOT / 'results/fairgate_1386_20261117'
ENGLADDER = ROOT / 'results/engladder_1378_20261117'
FRESH = LANE1 / 'results/freshgate716_1389_20261117'


def stage_assets():
    """Reconstruct the locally staged copy from exact frozen asset pins."""
    freeze = load(FAIR / 'GATE_FREEZE.json')
    free_disk()
    for directory in (ASSETS, BULK / 'tmp', BULK / 'cache'):
        directory.mkdir(parents=True, exist_ok=True)
    (BULK / '.gitignore').write_text('*\n')
    for expected in (freeze['binary'], *freeze['tables']):
        source = ROOT / expected['path']
        if not source.exists():
            source = LANE1 / expected['path']
        verify_pin(expected, source)
        destination = ASSETS / source.name
        if not destination.exists():
            shutil.copy2(source, destination)
        verify_pin(expected, destination)


def copy_checked(expected, source, destination):
    before = verify_pin(expected, source)
    shutil.copyfile(source, destination)
    return before, verify_pin(expected, destination)


def verify_old_copy():
    archives = load(ROOT / 'results/cribrecall_1391_20261117/BULK_MANIFEST.json')['archives']
    archive = next(row for row in archives if ROOT / row['directory'] == OLD_COPY)
    manifest = verify_pin(archive['manifest'])
    files = list(rows(ROOT / manifest['path']))
    assert len(files) == archive['files'] and sum(row['bytes'] for row in files) == archive['bulk_bytes']
    for entry in files:
        assert (ROOT / entry['path']).is_relative_to(OLD_COPY)
        verify_pin(entry)
    return dict(manifest=manifest, verified_files=len(files), verified_bytes=archive['bulk_bytes'])


def convert_portfolio(case, release, inputs, answers, compact):
    expected = release['input']
    raw = inputs / 'source' / f'{case}.json'
    source, raw_pin = copy_checked(expected, ROOT / 'generated/pf1360/inputs' / f'{case}.json', raw)
    transfer = load(OLD_COPY / 'TRANSFER.json')['copied']
    original = next(row for row in transfer if row['path'].endswith('/pf1360/inputs/' + raw.name))
    assert raw_pin['sha256'] == original['sha256'] and raw_pin['bytes'] == original['bytes']
    packet = load(raw)
    assert (packet['n'], packet['a'], tuple(packet['readers']), packet['language']) == (
        NAMES, ALPHABET, READERS, 'en')
    ciphertext = [tuple(body) for body in packet['ciphertext']]
    crib = [tuple(-1 if x is None else x for x in body) for body in packet['crib']]
    validate_framing(ciphertext, crib)
    states, edges, observations = prefix_graph(ciphertext, crib)
    # 1350 is the frozen binary-search packet seed on the historical 1378 dev inputs.
    # This flag-off best-first search uses deterministic order and does not draw it.
    lines = [f'{NAMES} {ALPHABET} 4 1200 0 1350 0', ' '.join(['-1'] * NAMES)]
    lines += [' '.join(map(str, range(NAMES)))] + [' '.join(['-1'] * NAMES)] * (ALPHABET - 1)
    lines.append(f'{states} {len(edges)} {len(observations)}')
    lines.extend(' '.join(map(str, row)) for row in edges + observations)
    lines += ['0', str(len(ciphertext))]
    lines.extend(' '.join(map(str, (len(ct), *ct, *cr))) for ct, cr in zip(ciphertext, crib, strict=True))
    lines += [str(ASSETS / 'lm_en.bin'), '0', '-', str(ASSETS / 'S_en.bin'), '20000', '- 0 frequent']
    target = inputs / f'{case}.txt'
    target.write_text('\n'.join(lines) + '\n')
    parsed = parse_packet(target)
    assert (parsed['ciphertext'], parsed['crib']) == (ciphertext, crib)
    # The two answers were revealed in 1391. Its copy deliberately omitted the
    # answers, so read the same named, pinned source from its original clone.
    answer_source, answer_pin = copy_checked(release['answer'], LANE1 / release['answer']['path'],
                                              answers / f'{case}.json')
    answer = load(ROOT / answer_pin['path'])
    evaluate_witness(dict(answer['key'], plaintext=answer['plaintext']), parsed)
    compact.append(dict(case=case, language='en', input=pin(target), historical_input=source,
                        copied_source=raw_pin, historical_answer=answer_source, answer=answer_pin,
                        checked_messages=9, checked_characters=1027, checked_known=sum(PREFIXES),
                        exact_conversion=True))


def prepare():
    start = load(RECEIPTS / 'START.json')
    before = dict(utc=utc(), awake_seconds=awake() - start['start_awake'], free_bytes=free_disk())
    assert before['awake_seconds'] < start['time_limit']
    assert load(RECEIPTS / 'STAGE0.json')['status'] == 'PASS'
    inputs, answers = BULK / 'inputs', BULK / 'answers'
    (inputs / 'source').mkdir(parents=True, exist_ok=True)
    answers.mkdir(mode=0o700, exist_ok=True)
    compact, dropped = [], []
    fresh_pack = {row['case']: row for row in load(FRESH / 'SEALED_INPUTS.json')['rows']}
    for tag in ('en1', 'en0', 'fi1', 'null_en0'):
        case = '1389_' + tag
        original = fresh_pack[tag]
        historical, solver_pin = copy_checked(original['input'], LANE1 / original['input']['path'],
                                               inputs / f'{case}.txt')
        packet = parse_packet(ROOT / solver_pin['path'])
        assert packet['language'] == original['language']
        record = dict(case=case, language=packet['language'], input=solver_pin, historical_input=historical,
                      checked_messages=9, checked_characters=1027, checked_known=sum(PREFIXES))
        if 'answer' in original:
            answer_source, answer_pin = copy_checked(original['answer'], LANE1 / original['answer']['path'],
                                                      answers / f'{case}.json')
            evaluate_witness(load(ROOT / answer_pin['path']), packet)
            record.update(answer=answer_pin, historical_answer=answer_source)
        else:
            plant = parse_packet(inputs / '1389_en0.txt')
            assert packet['crib'] == plant['crib']
            for ct, true_ct, size in zip(packet['ciphertext'], plant['ciphertext'], PREFIXES, strict=True):
                assert ct[:size] == true_ct[:size] and sorted(ct[size:]) == sorted(true_ct[size:])
                assert ct[size:] != true_ct[size:] and all(x != y for x, y in zip(ct, ct[1:]))
            record.update(control='matched prefix and suffix multisets, independently verified')
        compact.append(record)

    portfolio = load(ROOT / 'results/portfolio_1360_20261117/FREEZE.json')['cases']
    for case in ('fresh0_en', 'fresh1_en'):
        release = next(row for row in portfolio if row['tag'] == case)
        try:
            convert_portfolio(case, release, inputs, answers, compact)
        except (OSError, ValueError, AssertionError) as exc:
            dropped.append(dict(case=case, reason=f'{type(exc).__name__}: {exc}'))
            (inputs / f'{case}.txt').unlink(missing_ok=True)
            (answers / f'{case}.json').unlink(missing_ok=True)

    rule = load(ROOT / load(FAIR / 'GATE_FREEZE.json')['rule']['path'])
    dev_source = next(row for row in rule['inputs'] if row['path'].endswith('/DECODE_en1.txt'))
    dev = inputs / '1378_en1.txt'
    historical, solver_pin = copy_checked(dev_source, Path(dev_source['path']), dev)
    dev_answer_source = next(row for row in load(ENGLADDER / 'SEAL_ROUND_en1.json')['files']
                             if row['path'].endswith('.texts.jsonl'))
    original_witness = verify_pin(dev_answer_source)
    copied_witness = answers / '1378_en1.jsonl'
    _, answer_pin = copy_checked(original_witness, ROOT / original_witness['path'], copied_witness)
    witness, = rows(copied_witness)
    evaluate_witness(witness['witness'], parse_packet(dev))
    compact.append(dict(case='1378_en1', language='en', input=solver_pin, historical_input=historical,
                        answer=answer_pin, historical_answer=original_witness, checked_messages=9,
                        checked_characters=1027, checked_known=sum(PREFIXES)))
    write(RECEIPTS / 'STAGE1.json', dict(status='PASS', cases=compact, dropped=dropped, before=before,
                                         utc=utc(), awake_seconds=awake()-start['start_awake']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', action='store_true', help='restore only the pinned executable and tables')
    args = parser.parse_args()
    (stage_assets if args.assets else prepare)()
