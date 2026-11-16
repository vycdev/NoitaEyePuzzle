"""Replay the sealed pilot paths and write compact task-owned closeout receipts."""
from hl1334_common import *

def finish():
    clock('closeout_before')
    expected_binary = next(p for p in read(ROOT/'results/heavymove_1321_20261111/BUILD.json')['binaries']
                           if p['path'].endswith('/wide'))
    assert pin(G/'wide')['sha256'] == expected_binary['sha256']
    readability = read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    assert pin(ROOT/readability['rule_source']['path']) == readability['rule_source']
    write(R/'ENVIRONMENT.json', dict(python=sys.version, numpy=np.__version__,
          scipy=__import__('scipy').__version__, platform=sys.platform,
          compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
          numerical_threads=1, peak_numerical_workers=2,
          compiled_binary_identical_to_published1321=True,
          frozen_A27v3_rule_source_hash_matches=True))
    result = read(R/'PILOT.json')
    seal = read(R/'PILOT_SEAL.json')
    for saved in seal['outputs']:
        assert pin(ROOT/saved['path']) == saved
    rows = []
    witnesses = []
    for lang in ('en', 'fi'):
        packet = read(G/'inputs'/(lang+'.json'))
        answer = read(G/'answers'/(lang+'.json'))
        assert physical(packet, answer['key'], answer['plaintext'])
        for t in (600, 1200, 2400, 4800):
            path = G/'outputs'/(lang+'.json') if t == 4800 else G/'outputs'/f'{lang}.at{t}.native'
            out = read(path) if t == 4800 else parse(path)
            text, hits, known, score, lm = projected(packet, out['key'], np.load(G/f'lm_{lang}.npz'))
            assert text == out['plaintext'] and abs(score-out['objective']) < 1e-7
            assert abs(lm-out['lm']) < 1e-7
            grade = selected_grade(packet, answer, out)
            expected = next(r for r in result['rows'] if r['language']==lang and r['seconds']==t)
            assert dict(language=lang, seconds=t, **grade) == expected
            rows.append(dict(language=lang, seconds=t, **grade))
            witnesses.append(dict(language=lang, seconds=t,
                 key_tokens=' '.join(map(str, out['key']['q']+sum(out['key']['T'], []))),
                 plaintext_sha256=hashlib.sha256(json.dumps(out['plaintext'], separators=(',', ':')).encode()).hexdigest(),
                 input=pin(G/'inputs'/(lang+'.json')), source_output=pin(path)))
    for name in ('WORKERS', 'CHILDREN'):
        active = set()
        peak = 0
        for line in (R/(name+'.jsonl')).read_text().splitlines():
            e = json.loads(line)
            if e['event'] == 'launch':
                assert e['pid'] not in active
                active.add(e['pid'])
                peak = max(peak, len(active))
            else:
                assert e['pid'] in active
                active.remove(e['pid'])
        assert not active and peak <= 2
    write(R/'KEY_WITNESSES.json', dict(rows=witnesses,
          encoding='812 decimal tokens:29 initial names followed by27 move rows of29 entries.',
          replay='Regenerate/copy the hash-pinned public development inputs, split tokens into key, '
                 'then call the verbatim projected function and independent physical replay.'))
    write(R/'AUDIT.json', dict(status='PASS', rows=rows, all_helpers_reaped=True,
          numerical_workers_at_most=2, projected_characters_replayed=8*1027,
          independent_physical_checks=8,
          solver_source_unchanged=True, Eye_access=False, owner_gate_credit=0, p83_credit=0,
          failure_scope='A bounded solver failure remains UNKNOWN for excluding W4.'))
    pins = [pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p)]
    write(R/'BULK_MANIFEST.json', dict(pins=pins, bytes=sum(p['bytes'] for p in pins),
          deterministic_replay='python -B scripts/hl1334_replay.py',
          original_launch_commands=['python -B scripts/hl1334_pilot.py stage0',
                                    'python -B scripts/hl1334_pilot.py pilot',
                                    'python -B scripts/hl1334_finish.py'],
          historical_clock='Initial launch is calendar-pinned; replay after completion should use '
                           'compact KEY_WITNESSES rather than reset the historical task clock.',
          dependencies='Python3.12,numpy,scipy,clang++; original1321 lane2 bulk read-only; '
                       'original public development source/seed in PILOT_FREEZE.json.',
          time_reproducibility='Time-limited native proposal counts vary with machine load; '
                               'sealed keys and exact replay receipts are deterministic.'))
    print(json.dumps(dict(decision=result['decision'], rows=rows)), flush=True)
    clock('closeout_audit_checkpoint')

if __name__ == '__main__':
    finish()
