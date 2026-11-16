"""Replay committed pilot keys from read-only public synthetic 1321 inputs.

python -B scripts/hl1334_replay.py
No search, historical task-clock reset, Eye input, or historical-storage writes.
"""
from hl1334_common import *

def replay():
    for p in read(R/'STAGE0.json')['code_pins']:
        assert pin(ROOT/p['path']) == p
    result = read(R/'PILOT.json')
    witnesses = read(R/'KEY_WITNESSES.json')['rows']
    freeze = read(R/'PILOT_FREEZE.json')
    packets = {}
    answers = {}
    for lang in ('en', 'fi'):
        tag = 'w4_'+lang+'0'
        p = read(OLD/'inputs'/(tag+'.json'))
        a = read(OLD/'answers'/(tag+'.json'))
        p['crib'] = [[x if i < len(row)//2 else None for i,x in enumerate(row)]
                     for row in a['plaintext']]
        p.pop('answer_tag', None)
        spec = next(s for s in freeze['specs'] if s['tag']==lang)
        for obj, field in ((p, 'input'), (a, 'answer')):
            raw = (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False,
                              allow_nan=False)+'\n').encode()
            assert hashlib.sha256(raw).hexdigest() == spec[field]['sha256']
        packets[lang], answers[lang] = p, a
    rows = []
    for w in witnesses:
        lang, t = w['language'], w['seconds']
        values = list(map(int, w['key_tokens'].split()))
        assert len(values) == 812
        key = dict(q=values[:29], T=[values[29+j*29:29+(j+1)*29] for j in range(27)])
        p, a = packets[lang], answers[lang]
        text, hits, known, score, lm = projected(p, key, np.load(OLD/f'lm_{lang}.npz'))
        assert hashlib.sha256(json.dumps(text, separators=(',', ':')).encode()).hexdigest() == w['plaintext_sha256']
        expected = next(r for r in result['rows'] if r['language']==lang and r['seconds']==t)
        out = dict(key=key, plaintext=text, objective=score, lm=lm, reader_hits=hits,
                   crib_hits=known, proposals=expected['proposals'])
        actual = dict(language=lang, seconds=t, **selected_grade(p, a, out))
        for k in actual:
            if k in ('objective', 'lm'):
                assert abs(actual[k]-expected[k]) < 1e-7
            else:
                assert actual[k] == expected[k], (lang, t, k)
        rows.append(dict(language=lang, seconds=t, correct=actual['correct'],
                         certificate=actual['certificate']))
    print(json.dumps(dict(status='PASS', rows=rows, search_calls=0,
                          projected_characters_replayed=1027*len(rows))))

if __name__ == '__main__':
    replay()
