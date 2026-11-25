"""Replay synthetic measurements and verify the sealed Eye witness coordinates."""
import sys

from ct1761_measure import square_measure, trim
from ct1761_run import OUT, ROOT, WORK, checkpoint, detect, pushed_rule, setup, start_stage
from cz1759_model import physical_windows
from fm1577_common import decrypt, encrypt
from ft1578_runtime import pin, read, verify


def audit(verify_only=False):
    setup()
    rule, commit = pushed_rule()
    if not verify_only:
        start_stage('AUDIT', rule_commit=commit, eye_source_reads=0)
    retained = {WORK / 'bin' / 'detect.dylib'}
    graded = characters = packets = 0
    for stage in ('STAGE1', 'STAGE2'):
        for row in read(OUT / f'{stage}.json')['rows']:
            files = {}
            for label, spec in row['files'].items():
                verify(spec)
                path = ROOT / spec['path']
                retained.add(path)
                files[label] = read(path)
            packet, key, windows = (files[label] for label in ('packet', 'key', 'windows'))
            cipher, sites, text = packet['ciphertext'], packet['sites'], key['plaintext']
            assert encrypt(text, key['q'], key['T'], sites) == cipher
            assert decrypt(cipher, key['q'], key['T'], sites) == text
            assert not physical_windows(packet, key, windows['planted'])
            maximal = detect(cipher)
            assert [list(w) for w in maximal] == windows['maximal']
            for case, saved in zip(row['cases'], windows['cases'], strict=True):
                kept = trim(maximal, *case['trim'])
                result = square_measure(cipher, kept)
                assert [list(w) for w in kept] == saved['windows']
                assert (result['failed'], result['defined']) == (case['failed'], case['defined'])
                graded += 1
            characters += sum(map(len, cipher))
            packets += 1

    eye = read(OUT / 'STAGE3.json')
    assert eye['status'] == 'COMPLETE' and eye['eye_source_reads'] == 1
    assert eye['rule_commit'] == commit and eye['trim'] == rule['trim']
    assert [list(w) for w in trim(eye['maximal'], *rule['trim'])] == eye['trimmed']
    assert len(eye['witnesses']) == eye['failed'] <= eye['defined']
    keys = set()
    for witness in eye['witnesses']:
        a, b = witness['maps']
        x = witness['x']
        (f1, x1, fx), (g1, fx1, gf), (g2, x2, gx), (f2, gx1, fg) = witness['arrows']
        assert f1 == f2 == a and g1 == g2 == b and x1 == x2 == x
        assert fx1 == fx and gx1 == gx and gf == witness['gf'] and fg == witness['fg'] and fg != gf
        evidence = []
        for (index, _, _), observed in zip(witness['arrows'], witness['coordinates'], strict=True):
            i, s, j, t, width = eye['trimmed'][index]
            assert observed
            for (left, u), (right, v) in observed:
                assert (left, right) == (i, j) and 0 <= u - s == v - t < width
            evidence.extend(tuple(map(tuple, pair)) for pair in observed)
        keys.add(frozenset(evidence))

    for book in read(OUT / 'SOURCES.json')['books'].values():
        path = ROOT / book['raw']['path']
        verify(book['raw'])
        retained.update((path, path.with_suffix('.origin.json')))
    manifest = [pin(path) for path in sorted(retained)]
    owned_bytes = sum(p.stat().st_size for p in WORK.rglob('*') if p.is_file())
    assert owned_bytes < 1 << 30
    result = dict(status='PASS', packets_replayed=packets, characters_replayed=characters,
               synthetic_case_arms_recounted=graded, eye_witnesses_checked=len(eye['witnesses']),
               distinct_eye_coordinate_sets=len(keys), eye_source_reads_for_audit=0,
               total_eye_source_reads=eye['eye_source_reads'], ignored_files=manifest,
               ignored_bytes=owned_bytes, trimmed_rule=pin(OUT / 'RULE.json'),
               additional_scratch_deleted_bytes=0, solver_runs=0)
    if verify_only:
        sealed = read(OUT / 'AUDIT.json')
        assert all(sealed[k] == v for k, v in result.items())
        print(f'PASS: {packets} synthetic packets, {graded} arms, {len(keys)} Eye coordinate sets.')
    else:
        checkpoint('AUDIT', **result)


if __name__ == '__main__':
    audit(verify_only=sys.argv[1:] == ['--verify-only'])
